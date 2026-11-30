# -*- coding: utf-8 -*-
"""فيديو الكلام (فلوق / شرح / كلام للكاميرا): تفريغ ← قص السكتات والتأتأة ← صوت نظيف ← خطة مونتاج فيها كابشن
  python talk.py prep <video> <work> [--clean light|strong|deep]  ← تفريغ بتوقيت الكلمات + صوت منظّف (voice_clean.wav)
  python talk.py clean <in> <out.wav> [--level light|strong|deep] ← تنظيف صوت لحاله (ويطبع الخلفية قبل/بعد)
  python talk.py cut  <work> [--gap 0.45] [--pad 0.10] [--keep-fillers]
                                                           ← يحدد المقاطع اللي تنقص ويطبع ملخص (المدة قبل/بعد)
  python talk.py plan <work> [--size 1920x1080] [--name اسم] [--capcut اسم_المشروع] [--zoom alt|none] [--words 3] [--no-icons]
                                                           ← plan.json جاهز لـnv.py (لقطات + صوت نظيف + كابشن)
بعدها نفس خطوات nv.py: overlays (لو فيه عناصر) ← preview ← capcut / resolve / preview --full
"""
import sys, os, json, subprocess, re
from pathlib import Path
try: sys.stdout.reconfigure(encoding="utf-8")
except Exception: pass
ENGINE = Path(__file__).resolve().parent

FILLERS = {"اه", "آه", "اا", "ااا", "امم", "اممم", "مم", "ممم", "ام", "أأ", "اأ", "ايه ايه", "eh", "uh", "um", "umm", "hmm"}

def flag(a, n, d=None):
    return a[a.index(n) + 1] if n in a else d

def ffprobe_dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)

# ─────────── prep ───────────
TAIL = "acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2,loudnorm=I=-16:TP=-1.5:LRA=11"   # ضاغط خفيف + معايرة -16 LUFS
CLEAN = {
    "light":  "highpass=f=80,afftdn=nf=-25:tn=1," + TAIL,                                                  # غرفة هادية
    "strong": "highpass=f=90,lowpass=f=12000,afftdn=nr=18:nf=-30:tn=1,afwtdn=sigma=0.02:percent=85,afftdn=nr=10:nf=-40:tn=1,agate=threshold=0.012:ratio=3:attack=5:release=180,deesser=i=0.3," + TAIL,   # مكيف/شارع/صدى خفيف
}
def find_rnnn():
    for d in (ENGINE / "models", Path.home() / ".nalahmedy" / "models"):
        for f in (sorted(d.glob("*.rnnn")) if d.exists() else []): return f
def noise_floor(f):
    """أهدأ 10% من الصوت بالـdB (كل ما نزل = خلفية أنظف)"""
    import numpy as np
    y = energy(f); n = len(y) // 1600
    if n < 10: return 0.0
    r = np.sqrt((y[:n * 1600].reshape(n, 1600) ** 2).mean(1)); return float(20 * np.log10(np.percentile(r, 10) + 1e-9))
def clean(src, out, level="light"):
    """تنظيف الصوت: light · strong · deep (ذكاء اصطناعي: DeepFilterNet لو مثبت، أو RNNoise لو فيه موديل .rnnn)"""
    out = str(out); af = CLEAN.get(level, CLEAN["light"]); orig = src
    if level == "deep":
        import shutil, tempfile
        import importlib.util; has_df = importlib.util.find_spec("df") is not None
        if has_df:
            tmp = Path(tempfile.mkdtemp()); w = tmp / "deep.wav"
            r = subprocess.run([sys.executable, str(ENGINE / "deepclean.py"), src, str(w)], capture_output=True, text=True)
            if r.returncode == 0 and w.exists(): src = str(w); af = "highpass=f=70," + TAIL; print("  🧠 DeepFilterNet")
            else: af = CLEAN["strong"]; print("  ⚠️ DeepFilterNet فشل — استخدمت القوي:", (r.stderr or "").strip().splitlines()[-1:] )
        elif find_rnnn():
            m = find_rnnn(); shutil.copy2(m, Path(out).parent / "_m.rnnn")
            af = "highpass=f=80,arnndn=m=_m.rnnn:mix=0.9,afftdn=nf=-35:tn=1," + TAIL; print("  🧠 RNNoise:", m.name)
        else:
            af = CLEAN["strong"]; print("  ⚠️ التنظيف العميق يحتاج موديل (DeepFilterNet أو ملف .rnnn) — استخدمت القوي. قل للمستخدم ويقرر يثبته (pip install deepfilternet torchaudio)")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(Path(src).resolve()), "-vn", "-af", af, "-ar", "48000", "-ac", "2", Path(out).name], cwd=str(Path(out).parent), check=True)
    (Path(out).parent / "_m.rnnn").unlink(missing_ok=True)
    print(f"✓ صوت نظيف ({level}): الخلفية {noise_floor(orig):.0f}dB ← {noise_floor(out):.0f}dB")

def prep(video, work, level="light"):
    W = Path(work); W.mkdir(parents=True, exist_ok=True)
    video = str(Path(video).resolve())
    json.dump({"video": video}, open(W / "talk.json", "w", encoding="utf-8"), ensure_ascii=False)
    if not (W / "transcript.json").exists():
        subprocess.run([sys.executable, str(ENGINE / "transcribe.py"), video, str(W / "transcript.json")], check=True)
    clean(video, (W / "voice_clean.wav").resolve(), level)
    print("✓ تفريغ + صوت نظيف:", W)

# ─────────── cut ───────────
def energy(wav16, sr=16000):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", wav16, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype("float32") / 32768.0

def quietest(y, sr, a, b):
    """أهدأ نقطة (نافذة 5ms) بين a و b بالثواني — عشان القص ما يجي نص كلمة"""
    import numpy as np
    i0, i1 = max(0, int(a * sr)), min(len(y), int(b * sr))
    if i1 - i0 < int(0.01 * sr): return (a + b) / 2
    win = int(0.005 * sr); seg = y[i0:i1] ** 2
    if len(seg) < win: return (a + b) / 2
    c = np.convolve(seg, np.ones(win), "valid")
    return (i0 + int(np.argmin(c)) + win // 2) / sr

def silences(y, sr, gap, hop=0.01):
    """مناطق السكوت من مستوى الصوت الفعلي (وِسبر يمدّ الكلمات فوق الوقفات فما ينفع لحاله)"""
    import numpy as np
    n = int(hop * sr); fr = y[: len(y) // n * n].reshape(-1, n)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    db = np.convolve(db, np.ones(5) / 5, "same")                       # تنعيم 50ms
    floor, speech = np.percentile(db, 10), np.percentile(db, 90)
    thr = max(floor + 8, speech - 28)                                   # فوق ضجيج المكان وتحت الكلام بوضوح
    quiet = db < thr; out, i = [], 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]: j += 1
            if (j - i) * hop >= gap: out.append((i * hop, j * hop))
            i = j
        else: i += 1
    return out, thr

def cut(work, gap=0.45, pad=0.10, keep_fillers=False):
    W = Path(work); T = json.load(open(W / "transcript.json", encoding="utf-8")); video = json.load(open(W / "talk.json", encoding="utf-8"))["video"]
    words = [w for s in T["segments"] for w in s["words"] if w["w"].strip()]
    clean = lambda w: re.sub(r"[^\w؀-ۿ]", "", w)
    fillers = [w for w in words if clean(w["w"]) in FILLERS] if not keep_fillers else []
    words = [w for w in words if w not in fillers]
    if not words: sys.exit("⛔ ما فيه كلام بالتفريغ")
    y = energy(str(W / "voice_clean.wav")); sr = 16000; dur = ffprobe_dur(video)
    sil, thr = silences(y, sr, gap)
    sil += [(f["s"], f["e"]) for f in fillers]                          # التأتأة (اه، امم) تنشال مثل السكتة
    sil = sorted(sil)
    # المقاطع المحفوظة = عكس السكتات، مع هامش pad، والقص على أهدأ نقطة
    keep, t = [], 0.0
    edges = [(0.0, 0.0)] + sil + [(dur, dur)]
    for (s0, e0), (s1, e1) in zip(edges, edges[1:]):
        a, b = e0, s1                                                     # كلام بين سكتتين
        if b - a < 0.15: continue
        a = quietest(y, sr, max(s0, a - pad - 0.06), a - pad + 0.06) if a > 0 else 0.0
        b = quietest(y, sr, b + pad - 0.06, min(e1, b + pad + 0.06)) if b < dur else dur
        keep.append(dict(a=round(max(0, a), 3), b=round(min(dur, b), 3), words=[]))
    # كل كلمة للمقطع اللي يتداخل معها أكثر (توقيت وِسبر يسبق الصوت أحياناً)
    for w in words:
        ov = [max(0, min(w["e"], k["b"]) - max(w["s"], k["a"])) for k in keep]
        if ov and max(ov) > 0: keep[ov.index(max(ov))]["words"].append(w)
    keep = [k for k in keep if k["words"]]                               # صوت بدون كلام (نفس، حركة) ← ينشال
    new = sum(k["b"] - k["a"] for k in keep)
    json.dump(dict(video=video, gap=gap, pad=pad, threshold_db=round(float(thr), 1), keep=keep), open(W / "cut.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"✓ قص السكتات: {dur:.1f}ث ← {new:.1f}ث (شال {dur - new:.1f}ث، {len(keep)} مقطع، تأتأة {len(fillers)}، حد السكوت {thr:.0f}dB)")
    for k in keep[:200]: print(f"   {k['a']:7.2f}→{k['b']:7.2f}  {' '.join(w['w'] for w in k['words'])[:70]}")

# ─────────── plan ───────────
def caption_groups(keep, maxw=3, maxc=20):
    """يقسم الكلام لكابشنات قصيرة (≤3 كلمات أو 20 حرف، وينكسر عند أي وقفة) ويحوّل الأوقات لوقت التايملاين"""
    out, t = [], 0.0
    for k in keep:
        off = t - k["a"]; cur = []
        for w in k["words"]:
            ww = dict(w=w["w"].strip(), s=round(max(w["s"], k["a"]) + off, 3), e=round(min(w["e"], k["b"]) + off, 3))
            txt = " ".join(x["w"] for x in cur + [ww])
            if cur and (len(cur) >= maxw or len(txt) > maxc): out.append(cur); cur = []
            cur.append(ww)
        if cur: out.append(cur)
        t += k["b"] - k["a"]
    G = []
    for i, g in enumerate(out):
        a = g[0]["s"]; b = g[-1]["e"]
        nxt = out[i + 1][0]["s"] if i + 1 < len(out) else b + 0.4
        G.append(dict(at=round(a, 3), dur=round(max(0.3, min(nxt, b + 0.35) - a), 3), words=g))
    return G

# ─────────── أيقونات الأشياء: كلمة معروفة تنقال ← رسمتها تطلع ───────────
def norm_ar(w):
    w = re.sub(r"[ً-ْـ]", "", w.strip().lower())            # تشكيل وتطويل
    w = re.sub(r"[^\w؀-ۿ ]", "", w)
    return w.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ى", "ي").replace("ة", "ه")

def icon_index():
    D = json.load(open(ENGINE / "icons.json", encoding="utf-8")); idx = {}
    for emo, words in D.items():
        if emo.startswith("_"): continue
        for w in words: idx.setdefault(norm_ar(w), (emo, words[0]))     # الملصق = الكلمة الأساسية
    return idx

def word_keys(w):
    """الكلمة وأشكالها بدون السوابق: والسيارة، بالسيارة، فسيارتي ← سياره"""
    w = norm_ar(w); out = [w]
    for pre in ("وبال", "فبال", "وال", "بال", "فال", "كال", "لل", "ال", "و", "ف", "ب", "ك", "ل"):
        if w.startswith(pre) and len(w) - len(pre) >= 2: out.append(w[len(pre):])
    for k in list(out):
        for suf in ("ي", "ك", "نا", "هم", "ها", "ه", "ات"):
            if k.endswith(suf) and len(k) - len(suf) >= 3: out.append(k[: -len(suf)]); out.append(k[: -len(suf)] + "ه")
    return out

def find_icons(groups, W, H, every=5.0, same=30.0):
    """يلقط الكلمات المعروفة من الكابشن (بوقت التايملاين) ← عناصر icon؛ ≥5ث بين الرسمات، ونفس الرسمة ما تتكرر خلال 30ث"""
    idx = icon_index(); out, last, seen, side = [], -99.0, {}, 0
    words = [w for g in groups for w in g["words"]]
    for i, w in enumerate(words):
        two = norm_ar(w["w"] + " " + words[i + 1]["w"]) if i + 1 < len(words) else None
        hit = idx.get(two) if two else None
        if not hit:
            for k in word_keys(w["w"]):
                if k in idx: hit = idx[k]; break
        if not hit or w["s"] - last < every or w["s"] - seen.get(hit[0], -99) < same: continue
        emo, base = hit; last = seen[emo] = w["s"]
        x, y = ((0.18, 0.36) if side % 2 == 0 else (0.82, 0.36)) if W >= H else ((0.24, 0.47) if side % 2 == 0 else (0.76, 0.47)); side += 1   # العمودي: تحت منطقة الهوك وفوق الكابشن
        out.append(dict(name=f"ic{len(out) + 1:02d}", type="icon", at=round(max(0, w["s"] - 0.05), 3), dur=1.8, emoji=emo, label=base, x=x, y=y))
    return out

def plan(work, size="1920x1080", name=None, capcut=None, zoom="alt", maxw=3, icons=True):
    W = Path(work); C = json.load(open(W / "cut.json", encoding="utf-8")); video = C["video"]
    w, h = map(int, size.lower().split("x")); name = name or Path(video).stem
    clips, audio, t = [], [], 0.0
    for i, k in enumerate(C["keep"]):
        d = round(k["b"] - k["a"], 3)
        z = [1.0, 1.0] if zoom == "none" else ([1.0, 1.03] if i % 2 == 0 else [1.12, 1.15])   # زوم متناوب يخفي قفزة القص
        clips.append(dict(file="V", at=round(t, 3), dur=d, src=k["a"], speed=1.0, zoom=z, vol=0.0, label=" ".join(x["w"] for x in k["words"])[:40]))
        audio.append(dict(group="الصوت", file="VOICE", at=round(t, 3), src=k["a"], dur=d, vol=1.0, label=f"كلام {i + 1}"))
        t += d
    P = dict(name=name, capcut=capcut or (name + " - مونتاج"), size=[w, h], fps=30, work=".", total=round(t, 3),
             sources={"V": video, "VOICE": str((W / "voice_clean.wav").resolve())},
             clips=clips, overlays=[], audio=audio,
             captions=dict(style={"y": 0.86 if w >= h else 0.70, "size": 64 if w >= h else 78}, groups=caption_groups(C["keep"], maxw)))
    if icons:
        P["overlays"] = find_icons(P["captions"]["groups"], w, h)
        for o in P["overlays"]: print(f"   🖼  {o['at']:6.2f}  {o['emoji']}  {o['label']}")
    json.dump(P, open(W / "plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"✓ plan.json — {len(clips)} لقطة، {len(P['captions']['groups'])} كابشن، {len(P['overlays'])} رسمة، المدة {t:.1f}ث، {w}x{h}")

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(0)
    if a[0] == "prep": prep(a[1], a[2], flag(a, "--clean", "light"))
    elif a[0] == "clean": clean(a[1], a[2], flag(a, "--level", "strong"))
    elif a[0] == "cut": cut(a[1], float(flag(a, "--gap", 0.45)), float(flag(a, "--pad", 0.10)), "--keep-fillers" in a)
    elif a[0] == "plan": plan(a[1], flag(a, "--size", "1920x1080"), flag(a, "--name"), flag(a, "--capcut"), flag(a, "--zoom", "alt"), int(flag(a, "--words", 3)), "--no-icons" not in a)
    else: print(__doc__)
