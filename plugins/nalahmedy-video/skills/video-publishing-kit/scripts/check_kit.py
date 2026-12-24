#!/usr/bin/env python3
"""Check the structure and counts of a publishing kit file. Reads text only."""
import io
import os
import re
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3] / "engine"))
import brand as NVB

MISSING_PHOTO = "أحتاج صورتك المرجعية"
GENERIC_TAGS = {"#explore", "#fyp", "#foryou", "#viral", "#اكسبلور", "#ترند"}
ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
TITLE_TYPES = ["للبحث", "متوازن", "للفضول"]
WEIGHTS = [40, 30, 20, 10, 100]
COMPAT = {"متوافق", "جزئي", "متعارض"}
CONFIDENCE = ["تقديرية وغير موثقة", "موثقة جزئيًا", "موثقة"]
RANK_PROMISE = re.compile(r"(مضمون|يضمن|ضمان|مضمونة)\s*(ال)?(تصدر|ترتيب)|(تصدر|ترتيب)\s*(ال)?(مضمون|مضمونة)|سيتصدر|guaranteed rank", re.I)
SEARCH_METRIC = re.compile(r"حجم (ال)?بحث|عمليات (ال)?بحث|بحث شهري|منافسة (منخفضة|عالية|متوسطة|ضعيفة|قليلة)|search volume|keyword difficulty", re.I)


def section(text, heading):
    """Body under a heading, up to the next heading of the same or higher level."""
    m = re.search(rf"^(#+) {re.escape(heading)}[^\n]*$", text, re.M)
    if not m:
        return None
    end = re.compile(rf"^#{{1,{len(m.group(1))}}} ", re.M).search(text, m.end())
    return text[m.end():end.start() if end else len(text)]


def check_titles(text, errors):
    body = section(text, "العناوين")
    if body is None:
        errors.append("قسم «العناوين» غير موجود")
        return
    titles = re.findall(r"^\d+\.\s*(.+)$", body, re.M)
    if len(titles) != 3:
        errors.append(f"عدد العناوين {len(titles)} والمطلوب 3")
    errors.extend(f"عنوان أطول من 100 حرف: {t[:40]}…" for t in titles if len(t) > 100)
    if "**الترشيح:**" not in body or "لأن" not in body:
        errors.append("ترشيح العنوان الأفضل أو سببه غير موجود")


def check_description(text, errors, profile=None):
    body = section(text, "الوصف")
    if body is None:
        errors.append("قسم «الوصف» غير موجود")
        return
    pub = (profile or {}).get("publish") or {}
    telegram, socials = pub.get("telegram"), pub.get("socials") or []
    errors.extend(f"حساب ناقص من الوصف: {s}" for s in socials if s not in body)
    if telegram:
        if telegram not in body:
            errors.append("رابط التيليجرام ناقص من الوصف")
        elif any(s in body and body.index(s) < body.index(telegram) for s in socials):
            errors.append("التيليجرام يجب أن يكون أول الحسابات")


def check_tags(text, errors):
    body = section(text, "التاقات")
    if body is None or not body.strip():
        errors.append("قسم «التاقات» غير موجود أو فارغ")
    elif len(body.strip()) >= 500:
        errors.append(f"التاقات {len(body.strip())} حرفًا والحد أقل من 500")


def check_short_platform(text, name, errors):
    body = section(text, name)
    if body is None:
        errors.append(f"قسم «{name}» غير موجود")
        return
    for field in ("**العنوان:**", "**الوصف:**", "**الهاشتاقات:**"):
        if field not in body:
            errors.append(f"{name}: الحقل {field} ناقص")
    line = re.search(r"\*\*الهاشتاقات:\*\*(.*)", body)
    tags = re.findall(r"#[^\s#]+", line.group(1)) if line else []
    if len(tags) != 3:
        errors.append(f"{name}: عدد الهاشتاقات {len(tags)} والمطلوب 3")
    errors.extend(f"{name}: هاشتاق عام {t}" for t in tags if t.lower() in GENERIC_TAGS)


def check_prompt(text, ratio, size, errors, profile=None):
    body = section(text, f"برومبت {ratio}")
    if body is None:
        errors.append(f"برومبت {ratio} غير موجود")
        return
    if MISSING_PHOTO in body:
        return
    if size not in body:
        errors.append(f"برومبت {ratio}: الدقة {size} غير مذكورة")
    profile = profile or {}
    person = (profile.get("publish") or {}).get("person_terms") or []
    palette = profile.get("palette") or {}
    required = ["safe"] + (["reference photo"] + person if person else [])
    required += [palette[k] for k in ("bg", "acc", "ink") if palette.get(k)]
    for term in required:
        if term.lower() not in body.lower():
            errors.append(f"برومبت {ratio}: «{term}» غير مذكور")
    if not re.search(r"[؀-ۿ]", re.sub(r"^[^`]*```", "", body, flags=re.S)):
        errors.append(f"برومبت {ratio}: النص العربي المكتوب غير موجود داخل البرومبت")


def table_rows(body):
    """Data rows of a markdown table, as lists of stripped cells."""
    rows = [[c.strip() for c in l.strip().strip("|").split("|")]
            for l in (body or "").splitlines() if l.strip().startswith("|")]
    return [r for r in rows[1:] if not all(re.fullmatch(r":?-+:?", c) for c in r)]


def numbers(s):
    return re.findall(r"\d+(?:[.,]\d+)?", s.translate(ARABIC_DIGITS))


def delivered_titles(text):
    return re.findall(r"^\d+\.\s*(.+)$", section(text, "العناوين") or "", re.M)


def recommended(text):
    m = re.search(r"\*\*الترشيح:\*\*\s*رقم\s*(\d)", (section(text, "العناوين") or "").translate(ARABIC_DIGITS))
    return m.group(1) if m else None


def check_evidence(text, titles, errors):
    rows = [r for r in table_rows(section(text, "الأدلة")) if len(r) >= 5]
    if not rows:
        errors.append("جدول الأدلة غير موجود أو فارغ")
        return
    for i, title in enumerate(titles, 1):
        mine = [r for r in rows if r[0].translate(ARABIC_DIGITS) == str(i)]
        if not mine:
            errors.append(f"العنوان {i}: لا يوجد له دليل")
        proven = " ".join(f"{r[1]} {r[2]}" for r in mine if "❌" not in r[4])
        have = numbers(proven)
        errors.extend(f"العنوان {i}: الرقم {n} بلا دليل" for n in numbers(title) if n not in have)
    best = recommended(text)
    for r in rows:
        if "❌" in r[4]:
            errors.append(f"العنوان {r[0]}{' المرشح' if r[0].translate(ARABIC_DIGITS) == best else ''} فيه وعد مرفوض: {r[1]}")
        elif not r[2] or r[2] in ("—", "-", "لا يوجد"):
            errors.append(f"العنوان {r[0]}: وعد بلا دليل: {r[1]}")
        elif not re.search(r"\d+:\d\d|سطر \d+", r[3].translate(ARABIC_DIGITS)):
            errors.append(f"العنوان {r[0]}: وعد بلا توقيت: {r[1]}")
        elif not any(s in r[4] for s in "✅⚠"):
            errors.append(f"العنوان {r[0]}: حالة الوعد غير محددة: {r[1]}")


def check_scores(text, no_thumbnail, errors):
    rows = [r for r in table_rows(section(text, "التقييم")) if len(r) >= 9]
    if [r[1] for r in rows] != TITLE_TYPES:
        errors.append("جدول التقييم يجب أن يحتوي الأنواع بالترتيب: للبحث، متوازن، للفضول")
        return
    best = recommended(text)
    for r in rows:
        try:
            scores = [int(c.translate(ARABIC_DIGITS)) for c in r[2:7]]
        except ValueError:
            errors.append(f"العنوان {r[0]}: درجات غير رقمية")
            continue
        errors.extend(f"العنوان {r[0]}: الدرجة {s} تتجاوز الوزن {w}"
                      for s, w in zip(scores, WEIGHTS) if not 0 <= s <= w)
        if sum(scores[:4]) != scores[4]:
            errors.append(f"العنوان {r[0]}: المجموع {scores[4]} خاطئ، والصحيح {sum(scores[:4])}")
        allowed = COMPAT
        errors.extend(f"العنوان {r[0]}: نتيجة التوافق «{c}» غير صحيحة" for c in r[7:8] if c not in allowed)
        pic = COMPAT | {"—"} if no_thumbnail else COMPAT
        if r[8] not in pic:
            errors.append(f"العنوان {r[0]}: توافق الصورة «{r[8]}» غير صحيح")
        if r[0].translate(ARABIC_DIGITS) == best:
            if scores[0] < 36 or scores[4] < 75:
                errors.append(f"العنوان المرشح {best} دون الشرط: الدقة {scores[0]} والمجموع {scores[4]}")
            if "متعارض" in r[7:9]:
                errors.append(f"العنوان المرشح {best} متعارض في فحص التوافق")


def check_search_data(text, errors):
    conf = section(text, "الثقة في بيانات البحث") or ""
    level = re.search(r"\*\*المستوى:\*\*\s*(.+)", conf)
    source = re.search(r"\*\*المصدر:\*\*\s*(.+)", conf)
    if not level or level.group(1).strip() not in CONFIDENCE:
        errors.append("مستوى الثقة في بيانات البحث غير موجود أو غير صحيح")
        return
    rows = [r for r in table_rows(section(text, "الكلمات المفتاحية")) if len(r) >= 3]
    if not rows:
        errors.append("جدول الكلمات المفتاحية غير موجود أو فارغ")
    for r in rows:
        if not any(c in r[1] for c in "🟢🔵🟡"):
            errors.append(f"كلمة بلا تصنيف: {r[0]}")
        elif "🟢" in r[1] and not re.search(r"\d+:\d\d|سطر \d+", r[2].translate(ARABIC_DIGITS)):
            errors.append(f"كلمة من المحتوى بلا توقيت: {r[0]}")
        elif "🔵" in r[1] and not re.search(r"20\d\d", r[2].translate(ARABIC_DIGITS)):
            errors.append(f"كلمة مدعومة بلا مصدر وتاريخ: {r[0]}")
    has_blue = any("🔵" in r[1] for r in rows)
    documented = level.group(1).strip() != CONFIDENCE[0]
    if documented and (not has_blue or not source or "لا يوجد" in source.group(1)):
        errors.append("مستوى الثقة موثق بلا مصدر أو بلا كلمة 🔵")
    if not documented and has_blue:
        errors.append("توجد كلمة 🔵 ومستوى الثقة «تقديرية»")
    classified = {r[0] for r in rows}
    tags = re.split(r"[،,]", (section(text, "التاقات") or "").strip())
    errors.extend(f"تاق بلا تصنيف: {t.strip()}" for t in tags if t.strip() and t.strip() not in classified)
    for line in text.splitlines():
        if RANK_PROMISE.search(line):
            errors.append(f"وعد بالتصدر: {line.strip()[:50]}")
        elif SEARCH_METRIC.search(line) and "🔵" not in line:
            errors.append(f"رقم بحث أو منافسة بلا مصدر: {line.strip()[:50]}")


def check_titles_audit(text, kit, no_thumbnail, errors):
    if section(text, "فحص العناوين") is None:
        errors.append("قسم «فحص العناوين» غير موجود")
        return
    for field in ("**مصدر المحتوى:**", "**الموضوع الرئيسي:**", "**النقاط المشروحة:**", "**أول 15 ثانية:**"):
        if field not in text:
            errors.append(f"فحص العناوين: الحقل {field} ناقص")
    titles = delivered_titles(text)
    check_evidence(text, titles, errors)
    check_scores(text, no_thumbnail, errors)
    check_search_data(text, errors)
    if kit == "vertical" and titles:
        seo = (section(text, "عنوان السيو") or "").strip()
        if seo != titles[0].strip():
            errors.append("عنوان السيو يجب أن يطابق عنوان البحث رقم 1")


def check(text, profile=None):
    first = text.lstrip("﻿").split("\n", 1)[0]
    m = re.match(r"<!-- kit: (vertical|horizontal)( no-thumbnail)? -->", first)
    if not m:
        return ["السطر الأول لا يحدد نوع الحزمة"]
    errors = []
    check_titles(text, errors)
    check_description(text, errors, profile)
    check_tags(text, errors)
    if m.group(1) == "vertical":
        if section(text, "عنوان السيو") is None:
            errors.append("قسم «عنوان السيو» غير موجود")
        check_short_platform(text, "إنستقرام", errors)
        check_short_platform(text, "تيك توك", errors)
        check_prompt(text, "9:16", "1080x1920", errors, profile)
        check_prompt(text, "3:4", "1080x1440", errors, profile)
    elif not m.group(2):
        check_prompt(text, "16:9", "3840x2160", errors, profile)
    check_titles_audit(text, m.group(1), bool(m.group(2)), errors)
    return errors


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: check_kit.py <kit.md>")
    out = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    with open(sys.argv[1], encoding="utf-8") as f:
        profile = NVB.find(os.path.dirname(os.path.abspath(sys.argv[1])))
        errors = check(f.read(), profile)
    print("الهوية المطبقة:", (profile or {}).get("name") or ("ملف هوية" if profile else "لا يوجد (فحص عام)"), file=out)
    for e in errors:
        print("❌", e, file=out)
    print("✅ البنية سليمة" if not errors else f"{len(errors)} ملاحظة", file=out)
    out.flush()
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
