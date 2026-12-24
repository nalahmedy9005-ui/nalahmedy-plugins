# -*- coding: utf-8 -*-
"""nalahmedy-video — خطة مونتاج وحدة ← ثلاث وجهات: كاب كت · دافنشي · كود (MP4 مباشر)

  python nv.py grade    <plan.json>              ← نسخ ملوّنة من المصادر (تمهيد + لوت) — اللقطات تستخدمها تلقائياً
  python nv.py check    <plan.json>              ← يحسب الخط الزمني ويطبع اللقطات والعناصر
  python nv.py stills   <plan.json> [اسم]        ← لقطات PNG من عناصر الموشن (اعرضها قبل الرسم الكامل)
  python nv.py overlays <plan.json> [اسم]        ← يرسم عناصر الموشن ProRes 4444 شفاف
  python nv.py preview  <plan.json> [--full]     ← MP4 من الخطة (720p للمعاينة، --full = الدقة الكاملة) — هذا هو هدف «الكود»
  python nv.py capcut-list                       ← مشاريع كاب كت الموجودة
  python nv.py capcut   <plan.json>              ← يكتب مشروع كاب كت (ينشئه لو مو موجود — كاب كت لازم يكون مسكّر)
  python nv.py resolve  <plan.json>              ← يطلع سكربت بايثون لدافنشي (يتشغّل عبر run_script بأداة DaVinci)

صيغة الخطة ← references/plan-format.md
قالب حقول كاب كت (capcut_template.json) مأخوذ من مشروع كاب كت 9.6 حفظه كاب كت نفسه (نسخة 189).
"""
import sys as _sys, builtins as _bi
try:
    _sys.stdout.reconfigure(encoding="utf-8", errors="replace"); _sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
_real_open = _bi.open
def _utf8_open(f, mode="r", *a, **k):
    if "b" not in mode: k.setdefault("encoding", "utf-8")
    return _real_open(f, mode, *a, **k)
_bi.open = _utf8_open
import json, os, re, sys, copy, uuid, shutil, subprocess, time, platform
from pathlib import Path

ENGINE = Path(__file__).resolve().parent
sys.path.append(str(ENGINE))
import brand as NVB
REF = json.load(open(ENGINE / "capcut_template.json"))
IS_WIN = platform.system() == "Windows"

def die(m): print("⛔ " + m); sys.exit(1)
us = lambda s: int(round(s * 1_000_000))
uid = lambda: str(uuid.uuid4()).upper()

# ═══════════════════════ 1) الخطة → خط زمني ═══════════════════════
def load(p):
    p = Path(p).resolve(); P = json.load(open(p)); P["_dir"] = str(p.parent)
    P["theme"] = {**NVB.theme(str(p.parent)), **(P.get("theme") or {})}   # هوية المشروع، وإلا محايد
    return P

def absp(P, f):
    f = os.path.expanduser(str(f)); return f if os.path.isabs(f) else os.path.normpath(os.path.join(P["_dir"], f))

def srcp(P, f):
    """يحل أسماء المصادر: "H1" أو "SFX/whoosh.wav" (مفتاح sources + مسار داخله)"""
    S = P.get("sources", {}); k, _, rest = str(f).partition("/")
    if f in S: return absp(P, S[f])
    if rest and k in S: return absp(P, os.path.join(S[k], rest))
    return absp(P, f)

def work(P):
    w = Path(absp(P, P.get("work", "."))); w.mkdir(parents=True, exist_ok=True); return w

def norm_zoom(z):
    """zoom: null | [s0,s1] | [[frac,scale],...] → قائمة نقاط (frac 0..1)"""
    if not z: return [(0.0, 1.0), (1.0, 1.0)]
    if isinstance(z[0], (int, float)): return [(0.0, float(z[0])), (1.0, float(z[1]))]
    return [(float(a), float(b)) for a, b in z]

# ═══════════════════════ التلوين: نسخ ملوّنة من المصادر (تشتغل لكل الوجهات) ═══════════════════════
# "grade": {"lut": "nalahmedy Contrast Cold", "sources": {"H1": "day", "H2": "night"}}  — lut = اسم من engine/luts أو مسار .cube أو null
GRADE_PRE = {
    "day":     "eq=gamma=0.82:contrast=1.22:brightness=-0.03:saturation=1.05,curves=master='0/0 0.25/0.18 0.75/0.80 1/0.97'",   # نهار مغسول/ضبابي: نزّل الإضاءة وزد التباين
    "night":   "eq=gamma=1.2:contrast=1.08:saturation=1.1,curves=master='0/0.015 0.5/0.53 1/1'",                                # ليل: ارفع الظلال شوي
    "bright":  "eq=gamma=0.9:contrast=1.12:saturation=1.0",
    "neutral": "",
    "hlg":     "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,eq=saturation=1.08",   # آيفون HDR (HLG/Dolby Vision) ← SDR
    "pq":      "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,eq=saturation=1.08",
    "dlog":    "curves=master='0/0 0.12/0.05 0.35/0.30 0.6/0.66 0.85/0.93 1/1',eq=saturation=1.38:contrast=1.06",                        # درون/أوزمو D-Log M ← Rec.709 تقريبي
}
def lut_file(P, name):
    if not name: return None
    for c in (ENGINE / "luts" / (name if name.endswith(".cube") else name + ".cube"), Path(srcp(P, name))):
        if c.exists(): return c
    die("ما لقيت اللوت: " + name)

def grade_key(P, key):
    G = P.get("grade") or {}; pre = (G.get("sources") or {}).get(key)
    if pre is None: return None
    pre = pre if isinstance(pre, dict) else {"pre": pre}
    lut = lut_file(P, pre.get("lut", G.get("lut")))
    import hashlib
    h = hashlib.md5(json.dumps([GRADE_PRE.get(pre.get("pre", "neutral"), pre.get("pre")), bool(pre.get("stab")), str(lut), lut.stat().st_mtime if lut else 0, srcp(P, key)]).encode()).hexdigest()[:8]
    return pre, lut, work(P) / "graded" / f"{re.sub(r'[^A-Za-z0-9_-]', '_', key)}_{h}.mp4"

def graded_path(P, key):
    g = grade_key(P, key)
    return str(g[2]) if g and g[2].exists() else None

def cmd_grade(P):
    G = P.get("grade") or {}
    if not G.get("sources"): die("الخطة ما فيها grade.sources")
    gd = work(P) / "graded"; gd.mkdir(exist_ok=True)
    # NVENC لازم يشتغل فعلاً (درايفر قديم = يرفض) — نجرب فريم وحد قبل
    nv = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=black:s=256x256", "-frames:v", "1", "-c:v", "hevc_nvenc", "-f", "null", "-"], capture_output=True).returncode == 0
    print("  المرمّز:", "hevc_nvenc (كرت الشاشة)" if nv else "libx265 (المعالج — أبطأ)")
    for key in G["sources"]:
        pre, lut, out = grade_key(P, key)
        if out.exists() and out.stat().st_size > 10000: print("  ✓ موجود:", key); continue
        chain = []
        if pre.get("stab"):          # تثبيت الهزة (جوال باليد): مرحلتين vidstab، يقص الأطراف شوي
            trf = "_stab.trf"; print(f"  … تثبيت {key}")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", srcp(P, key), "-vf", "vidstabdetect=shakiness=6:accuracy=12:result=" + trf, "-f", "null", "-"], cwd=str(gd), check=True)
            chain.append(f"vidstabtransform=input={trf}:smoothing=24:zoom=4:optzoom=0:interpol=bicubic,unsharp=5:5:0.5")
        chain.append(GRADE_PRE.get(pre.get("pre", "neutral"), pre.get("pre", "")))
        if lut: shutil.copy2(lut, gd / "_lut.cube"); chain.append("lut3d=_lut.cube")       # مسار نسبي (cwd) يتفادى مشاكل الهروب بويندوز
        vf = ",".join([c for c in chain if c] + ["format=p010le" if nv else "format=yuv420p10le"])
        enc = ["-c:v", "hevc_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "15", "-b:v", "0", "-profile:v", "main10"] if nv else ["-c:v", "libx265", "-crf", "16", "-preset", "fast", "-x265-params", "log-level=error"]
        t0 = time.time()
        subprocess.run(["ffmpeg", "-v", "error", "-stats", "-y", "-i", srcp(P, key), "-map", "0:v:0", "-map", "0:a:0?", "-vf", vf] + enc +
                       ["-tag:v", "hvc1", "-c:a", "copy", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", out.name],
                       cwd=str(gd), check=True)
        print(f"  ✓ {key} ← {out.name} ({time.time() - t0:.0f}ث)")
    (gd / "_lut.cube").unlink(missing_ok=True); (gd / "_stab.trf").unlink(missing_ok=True)

def still_uri(P, spec, ow):
    """صورة للعنصر: مسار صورة، أو "H1@3.2" = فريم من المصدر H1 عند 3.2ث ← file:// للكيت"""
    from pathlib import Path as _P
    if "@" in spec and not os.path.exists(srcp(P, spec)):
        k, t = spec.rsplit("@", 1); f = graded_path(P, k) or srcp(P, k); ow.mkdir(parents=True, exist_ok=True)
        out = ow / f"_still_{k}_{float(t):.2f}.jpg"
        if not out.exists(): subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", t, "-i", f, "-frames:v", "1", "-q:v", "2", str(out)], check=True)
        return out.as_uri()
    return _P(srcp(P, spec)).resolve().as_uri()

def clip_vf(c, W, H, fps, N):
    fx, fy = (c.get("focus") or [0.5, 0.5])[:2]                     # focus = مكان الوجه بالمصدر (للقص العمودي)
    cropx = f"'min(max(iw*{fx}-ow/2,0),iw-ow)'"; cropy = f"'min(max(ih*{fy}-oh/2,0),ih-oh)'"
    return (f"setpts=(PTS-STARTPTS)/{c['speed']},fps={fps},scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,crop={W * 2}:{H * 2}:{cropx}:{cropy},"
            f"zoompan=z='{zexpr(c['zoom'], N)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={fps},setsar=1")

def cmd_matte(P, R, o):
    """«الكلام ورا الشخص»: يقص الشخص من اللقطة اللي تحت العنصر فريم فريم (نفس الزوم) ← mov شفاف يتحط فوق الكلام"""
    import tempfile, shutil, numpy as np
    from PIL import Image
    from rembg import remove, new_session
    c = next((c for c in R["clips"] if c["at"] - 0.01 <= o["at"] < c["at"] + c["dur"]), None)
    if not c: die(f"{o['name']}: ما فيه لقطة تحت هالوقت")
    W, H, fps = R["W"], R["H"], R["fps"]; N = max(1, round(c["dur"] * fps)); f0 = round((o["at"] - c["at"]) * fps); n = round(o["dur"] * fps)
    tmp = Path(tempfile.mkdtemp(prefix="nv_matte_")); t0 = time.time()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{c['src']:.4f}", "-t", f"{c['dur'] * c['speed'] + 0.2:.4f}", "-i", c["file"], "-an",
                    "-vf", clip_vf(c, W, H, fps, N) + f",trim=start_frame={f0}:end_frame={f0 + n}", "-frames:v", str(n), str(tmp / "f%05d.png")], check=True)
    ss = new_session(o.get("model", "u2net_human_seg")); fr = sorted(tmp.glob("f*.png"))
    for i, fp in enumerate(fr):
        im = Image.open(fp).convert("RGB"); sm = im.resize((W // 2, H // 2))
        m = remove(sm, session=ss, only_mask=True, post_process_mask=True).resize((W, H), Image.BILINEAR)
        im.putalpha(m); im.save(tmp / f"m{i:05d}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", str(tmp / "m%05d.png"), "-c:v", "prores_ks", "-profile:v", "4444",
                    "-pix_fmt", "yuva444p10le", "-vendor", "apl0", "-alpha_bits", "16", o["file"]], check=True)
    shutil.rmtree(tmp, ignore_errors=True); print(f"✓ {o['name']}.mov  قص الشخص {len(fr)} فريم  {time.time() - t0:.0f}ث")

def resolve(P):
    W, H = P.get("size", [1920, 1080]); fps = P.get("fps", 30)
    R = dict(W=W, H=H, fps=fps, clips=[], overlays=[], audio=[])
    cur = float(P.get("start", 0.0)); srcs = P.get("sources", {})
    for i, c in enumerate(P["clips"]):
        f = graded_path(P, c["file"]) or srcp(P, c["file"])
        if not os.path.exists(f): die("الملف مو موجود: " + f)
        if "at" in c: cur = float(c["at"])
        sp = float(c.get("speed", 1.0)); d = float(c["dur"]) if "dur" in c else float(c["to"]) - cur
        R["clips"].append(dict(file=f, at=round(cur, 4), dur=round(d, 4), src=float(c.get("src", 0)), speed=sp, zoom=norm_zoom(c.get("zoom")),
                               vol=float(c.get("vol", 0)), label=c.get("label", os.path.basename(f)), track=int(c.get("track", 1)), focus=c.get("focus")))
        cur += d
    R["total"] = max([c["at"] + c["dur"] for c in R["clips"]] + [o["at"] + o["dur"] for o in P.get("overlays", [])] + [0])
    if P.get("total"): R["total"] = float(P["total"])
    ow = work(P) / "overlays"
    for j, o in enumerate(P.get("overlays", [])):
        o = dict(o); o.setdefault("name", f"{j + 1:02d}_{o['type']}"); o["file"] = str(ow / (o["name"] + ".mov"))
        if o["type"] == "neg": R.setdefault("fx", []).append(o); continue      # فلاش سالب = فلتر على اللقطة (الكود بس)
        if o.get("images"): o["images"] = [still_uri(P, x, ow) for x in o["images"]]
        for k in ("image", "logo"):
            if o.get(k) and not str(o[k]).startswith(("file:", "http", "data:")): o[k] = still_uri(P, o[k], ow)
        R["overlays"].append(o)
    for a in P.get("audio", []):
        a = dict(a); a["file"] = srcp(P, a["file"])
        if not os.path.exists(a["file"]): die("الصوت مو موجود: " + a["file"])
        a.setdefault("src", 0.0); a.setdefault("vol", 1.0)
        if "dur" not in a: a["dur"] = min(adur(a["file"]) - a["src"], R["total"] - a["at"]) if "trim" not in a else a["trim"]
        R["audio"].append(a)
    R["captions"] = P.get("captions") if (P.get("captions") or {}).get("groups") else None
    return R

# ═══════════════════════ الكابشن (فيديو الكلام) ═══════════════════════
def caption_states(R):
    """كل كلمة = حالة (المجموعة كاملة والكلمة الحالية مميزة) بوقت بدايتها ونهايتها بالتايملاين"""
    st = []
    for g in R["captions"]["groups"]:
        ws = g["words"]; end = g["at"] + g["dur"]
        for i, w in enumerate(ws):
            a = g["at"] if i == 0 else w["s"]; b = ws[i + 1]["s"] if i + 1 < len(ws) else end
            if b - a >= 0.04: st.append(dict(a=round(a, 3), b=round(b, 3), words=[x["w"] for x in ws], active=i))
    st.sort(key=lambda x: x["a"])
    for x, y in zip(st, st[1:]): x["b"] = min(x["b"], y["a"])            # بلا تداخل
    return st

def cmd_captions(P, R):
    """يرسم صورة شفافة لكل حالة + قائمة concat بالتوقيت ← طبقة كابشن واحدة (للكود ودافنشي)"""
    import hashlib
    st = caption_states(R); sty = R["captions"].get("style", {})
    key = hashlib.md5(json.dumps([st, sty, R["W"], R["H"], P.get("theme")], ensure_ascii=False).encode()).hexdigest()[:10]
    cd = work(P) / "captions" / key; lst = cd / "list.ffconcat"
    if lst.exists(): return lst, st
    cd.mkdir(parents=True, exist_ok=True)
    jobs = dict(W=R["W"], H=R["H"], fps=R["fps"], theme=P.get("theme"),
                overlays=[dict(name=f"s{i:05d}", type="caption", dur=0.1, words=x["words"], active=x["active"], y=sty.get("y", .86), size=sty.get("size", 64), fx=sty.get("fx", "box"), emph=sty.get("emph", []), stills=[0]) for i, x in enumerate(st)])
    jf = cd / "_jobs.json"; json.dump(jobs, open(jf, "w"), ensure_ascii=False)
    if subprocess.run(["node", str(ENGINE / "render_overlays.js"), str(jf), str(cd), "stills"], capture_output=True).returncode: die("رسم الكابشن فشل")
    from PIL import Image
    Image.new("RGBA", (R["W"], R["H"]), (0, 0, 0, 0)).save(cd / "blank.png")
    L, t = ["ffconcat version 1.0"], 0.0
    for i, x in enumerate(st):
        if x["a"] > t + 0.001: L += ["file 'blank.png'", f"duration {x['a'] - t:.3f}"]
        L += [f"file 's{i:05d}_0.png'", f"duration {x['b'] - x['a']:.3f}"]; t = x["b"]
    L += ["file 'blank.png'", f"duration {max(0.1, R['total'] - t):.3f}", "file 'blank.png'"]
    lst.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"  ✓ كابشن: {len(st)} حالة")
    return lst, st

def write_srt(P, R):
    def ts(x): h, r = divmod(x, 3600); m, s = divmod(r, 60); return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)):03d}"
    out = work(P) / "_captions_for_davinci.srt"; L = []
    for i, g in enumerate(R["captions"]["groups"], 1):
        L += [str(i), f"{ts(g['at'])} --> {ts(g['at'] + g['dur'])}", " ".join(w["w"] for w in g["words"]), ""]
    out.write_text("\n".join(L), encoding="utf-8"); return out

def adur(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True).stdout)

def cmd_check(P):
    R = resolve(P)
    print(f"🎬 {P.get('name')} · {R['W']}x{R['H']} · {R['fps']}fps · {R['total']:.2f}ث")
    for c in R["clips"]:
        z = c["zoom"]; print(f"  🎞 {c['at']:6.2f}→{c['at'] + c['dur']:6.2f}  src {c['src']:6.2f}  ×{c['speed']:.2f}  زوم {z[0][1]:.2f}→{z[-1][1]:.2f}  {c['label']}")
        if c["src"] + c["dur"] * c["speed"] > adur(c["file"]) + 0.02: print("     ⚠️ المصدر أقصر من المطلوب!")
    for o in R["overlays"]: print(f"  ✨ {o['at']:6.2f}→{o['at'] + o['dur']:6.2f}  {o['type']:<9} {o.get('text', '')}")
    for a in R["audio"]: print(f"  🔊 {a['at']:6.2f}→{a['at'] + a['dur']:6.2f}  vol {a['vol']:.2f}  {os.path.basename(a['file'])}")
    if R["captions"]: print(f"  💬 كابشن: {len(R['captions']['groups'])} مجموعة")
    return R

# ═══════════════════════ 2) عناصر الموشن ═══════════════════════
def matte_top(f, R, size):
    """مكان الكلام ورا الشخص: فوق الراس لو فيه مساحة (الراس يغطي أسفل الحروف بس)، وإلا بالجهة الفاضية والشخص يغطي طرفها بس — الكلام لازم يبقى مقروء"""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", "0.5", "-i", f, "-frames:v", "1", "-vf", "alphaextract,scale=480:-2", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    h = int(480 * R["H"] / R["W"]) // 2 * 2; a = np.frombuffer(raw, np.uint8)[:480 * h].reshape(h, 480) > 128
    rows = np.where(a.sum(1) > 4)[0]; top = rows[0] / h if len(rows) else 1.0
    if top * R["H"] > size * 1.1:
        y = (top * R["H"] - size * .15) / R["H"]; print(f"  ↕ الكلام فوق الراس y={y:.2f}"); return dict(y=round(y, 3))
    cols = np.where(a[: int(h * .45)].sum(0) > 2)[0]; l, r = (cols[0] / 480, cols[-1] / 480) if len(cols) else (.5, .5)
    side = "l" if l >= 1 - r else "r"; free = l if side == "l" else 1 - r; ov = .06       # الشخص يغطي 6% من طرف الكلام
    x = (free + ov) / 2 if side == "l" else 1 - (free + ov) / 2
    print(f"  ↔ الكلام بالجهة الفاضية ({'يسار' if side == 'l' else 'يمين'}) x={x:.2f} عرض {free + ov:.2f}")
    return dict(y=.3, x=round(x, 3), maxw=round((free + ov) * .95, 3))

def cmd_overlays(P, only=None, mode="video"):
    R = resolve(P); w = work(P); (w / "overlays").mkdir(exist_ok=True)
    for o in R["overlays"]:
        if o["type"] == "matte" and mode == "video" and (not only or only == o["name"]): cmd_matte(P, R, o)
    for o in R["overlays"]:      # الكلام ورا الشخص: يتحط فوق الراس عشان الشخص يغطي أسفل الحروف بس (الكلام يبقى مقروء)
        m = next((m for m in R["overlays"] if m["type"] == "matte" and abs(m["at"] - o["at"]) < 0.5 and os.path.exists(m["file"])), None)
        if o["type"] == "bigtext" and "y" not in o and m: o.update(matte_top(m["file"], R, (o.get("size", 230)) * min(R["W"], R["H"]) / 1080))
    jobs = dict(W=R["W"], H=R["H"], fps=R["fps"], theme=P.get("theme"), overlays=[{k: v for k, v in o.items() if k not in ("at", "file")} for o in R["overlays"] if o["type"] != "matte"])
    if not jobs["overlays"]: return
    jf = w / "_overlays.json"; json.dump(jobs, open(jf, "w"), ensure_ascii=False)
    out = w / ("stills" if mode == "stills" else "overlays")
    r = subprocess.run(["node", str(ENGINE / "render_overlays.js"), str(jf), str(out), mode] + ([only] if only else []))
    if r.returncode: die("رسم الموشن فشل")

# ═══════════════════════ 3) هدف «الكود»: MP4 مباشر بـffmpeg ═══════════════════════
def zexpr(pts, N):
    """نقاط الزوم → تعبير zoompan على رقم الفريم (on) مع تنعيم cos"""
    e = f"{pts[-1][1]}"
    for (a, za), (b, zb) in reversed(list(zip(pts, pts[1:]))):
        fa, fb = a * N, max(b * N, a * N + 1)
        k = f"(1-cos(PI*(on-{fa:.2f})/{fb - fa:.2f}))/2"
        e = f"if(lt(on,{fb:.2f}),{za}+({zb - za})*{k},{e})"
    return f"if(lt(on,{pts[0][0] * N:.2f}),{pts[0][1]},{e})"

def cmd_preview(P, full=False):
    R = resolve(P); w = work(P); fps = R["fps"]
    W, H = (R["W"], R["H"]) if full else (1280, int(1280 * R["H"] / R["W"]) // 2 * 2)
    seg = w / ("_seg_full" if full else "_seg"); seg.mkdir(exist_ok=True)
    for c in P.get("overlays", []): pass
    missing = [o["name"] for o in R["overlays"] if not os.path.exists(o["file"])]
    if missing: die("ارسم الموشن أول (overlays): " + " ".join(missing))
    # ١) كل لقطة لحالها: قص + سرعة + زوم
    lst = []; t = 0.0; tl = sorted(R["clips"], key=lambda c: c["at"])
    for i, c in enumerate(tl):
        if c["at"] > t + 0.01:      # فراغ = أسود
            g = seg / f"gap_{i:02d}.mp4"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=black:s={W}x{H}:r={fps}", "-t", f"{c['at'] - t:.4f}",
                                                         "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(g)], check=True); lst.append(g)
        N = max(1, round(c["dur"] * fps)); import hashlib
        o = seg / f"c_{i:02d}_{hashlib.md5(json.dumps([c, W, H, fps]).encode()).hexdigest()[:8]}.mp4"   # كاش: لقطة ما تغيّرت ما تنعاد
        if o.exists() and o.stat().st_size > 1000: lst.append(o); t = c["at"] + c["dur"]; continue
        vf = clip_vf(c, W, H, fps, N) + ",format=yuv420p"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{c['src']:.4f}", "-t", f"{c['dur'] * c['speed'] + 0.2:.4f}", "-i", c["file"], "-an", "-vf", vf,
                        "-frames:v", str(N), "-c:v", "libx264", "-preset", "veryfast", "-crf", "16" if full else "20", str(o)], check=True)
        lst.append(o); t = c["at"] + c["dur"]; print(f"  ✓ {i + 1}/{len(tl)} {c['label']}")
    (seg / "list.txt").write_text("".join(f"file '{p.as_posix()}'\n" for p in lst), encoding="utf-8")
    base = seg / "base.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(seg / "list.txt"), "-c", "copy", str(base)], check=True)
    # ٢) الصوت لحاله (خلطه مع الفيديو بنفس الأمر يعلّق ffmpeg لما المصدر 4K) ← mix.wav
    mix = w / "mix.wav"; am, fc = [], []; ain = []
    for k, a in enumerate(R["audio"]):
        ain += ["-i", a["file"]]; fi, fo = a.get("fade", [0, 0])
        ch = f"[{k}:a]atrim=start={a['src']}:duration={a['dur']},asetpts=PTS-STARTPTS,volume={a['vol']}"
        if fi: ch += f",afade=t=in:d={fi}"
        if fo: ch += f",afade=t=out:st={max(0, a['dur'] - fo):.3f}:d={fo}"
        ch += f",adelay={int(a['at'] * 1000)}:all=1,aformat=sample_rates=48000:channel_layouts=stereo[a{k}]"; fc.append(ch); am.append(f"[a{k}]")
    if am:
        fc.append("".join(am) + f"amix=inputs={len(am)}:normalize=0:duration=longest,alimiter=limit=0.89,atrim=duration={R['total']}[aout]")
        subprocess.run(["ffmpeg", "-v", "error", "-y"] + ain + ["-filter_complex", ";".join(fc), "-map", "[aout]", "-c:a", "pcm_s16le", str(mix)], check=True)
    # ٣) الموشن فوق اللقطات + الصوت المخلوط
    args = ["ffmpeg", "-v", "error", "-stats", "-y", "-i", str(base)]
    for o in R["overlays"]: args += ["-itsoffset", f"{o['at']:.4f}", "-i", o["file"]]   # الإزاحة عند القراءة = بلا تخزين فريمات بالذاكرة
    capi = None
    if R["captions"]:
        lst, _ = cmd_captions(P, R); args += ["-f", "concat", "-safe", "0", "-i", str(lst)]; capi = 1 + len(R["overlays"])
    if am: args += ["-i", str(mix)]
    fc, last = [], "0:v"
    for k, o in enumerate(R["overlays"]):
        fc.append(f"[{k + 1}:v]scale={W}:{H}[o{k}]")
        fc.append(f"[{last}][o{k}]overlay=eof_action=pass:format=auto[v{k}]"); last = f"v{k}"
    if capi is not None:
        fc.append(f"[{capi}:v]format=rgba,fps={fps},scale={W}:{H}[cap]"); fc.append(f"[{last}][cap]overlay=eof_action=pass:format=auto[vc]"); last = "vc"
    for k, x in enumerate(R.get("fx", [])):      # فلاش سالب (يقلب الألوان لحظة الضربة)
        fc.append(f"[{last}]negate=enable='between(t,{x['at']:.3f},{x['at'] + x['dur']:.3f})'[fx{k}]"); last = f"fx{k}"
    fc.append(f"[{last}]format=yuv420p[vout]")
    out = w / ("final.mp4" if full else "preview.mp4")
    args += ["-filter_complex", ";".join(fc), "-map", "[vout]"] + (["-map", f"{1 + len(R['overlays']) + (1 if capi is not None else 0)}:a"] if am else []) + ["-t", f"{R['total']:.3f}",
             "-c:v", "libx264", "-preset", "medium", "-crf", "17" if full else "22", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(out)]
    subprocess.run(args, check=True); print("✅", out)

# ═══════════════════════ 4) هدف «كاب كت» ═══════════════════════
def capcut_root():
    for r in ([Path(os.environ["LOCALAPPDATA"]) / "CapCut/User Data/Projects/com.lveditor.draft"] if os.environ.get("LOCALAPPDATA") else []) + \
             [Path.home() / "Movies/CapCut/User Data/Projects/com.lveditor.draft", Path.home() / "Library/Containers/com.lemon.lvoverseas/Data/Movies/CapCut/User Data/Projects/com.lveditor.draft"]:
        if r.exists(): return r
    die("ما لقيت مجلد مشاريع كاب كت — افتح كاب كت مرة وسوّ مشروع فاضي")

def capcut_running():
    try:
        if IS_WIN: return "CapCut.exe" in subprocess.run(["tasklist"], capture_output=True, text=True).stdout
        return subprocess.run(["pgrep", "-x", "CapCut"], capture_output=True).returncode == 0
    except Exception: return False

def draft_json(D):
    for n in ("draft_content.json", "draft_info.json"):
        if (D / n).exists(): return D / n
    return None

def cmd_capcut_list():
    r = capcut_root(); print("📁", r)
    for d in sorted([x for x in r.iterdir() if x.is_dir()], key=lambda x: -x.stat().st_mtime):
        j = draft_json(d)
        if j:
            v = json.load(open(j)); print(f"   {d.name:<28} نسخة {v.get('new_version', '?')}  مدة {v.get('duration', 0) / 1e6:.1f}ث")

def new_draft(name):
    """ينسخ مشروع فاضي موجود (مدته 0) لمشروع جديد باسم name ويسجّله بقائمة كاب كت"""
    root = capcut_root(); D = root / name
    if draft_json(D): return D
    empty = next((d for d in root.iterdir() if d.is_dir() and draft_json(d) and json.load(open(draft_json(d))).get("duration", 1) == 0
                  and not json.load(open(draft_json(d)))["tracks"]), None)
    if not empty: die("ما لقيت مشروع فاضي أنسخ منه — افتح كاب كت، سوّ مشروع جديد فاضي بالاسم «" + name + "»، وسكّره")
    shutil.copytree(empty, D)
    old_tl = json.load(open(draft_json(D)))["id"]; new_tl = uid(); did = uid(); now = int(time.time() * 1e6); fold = D.as_posix()
    tdir = D / "Timelines"
    if (tdir / old_tl).is_dir(): (tdir / old_tl).rename(tdir / new_tl)
    for f in [D / "draft_content.json", D / "draft_content.json.bak", D / "template-2.tmp", tdir / new_tl / "draft_content.json", tdir / new_tl / "draft_content.json.bak"]:
        if f.exists():
            try: j = json.load(open(f)); j["id"] = new_tl; f.write_text(json.dumps(j, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
            except Exception: pass
    if (tdir / "project.json").exists():
        pj = json.load(open(tdir / "project.json")); pj["id"] = uid(); pj["main_timeline_id"] = new_tl
        for t in pj.get("timelines", []): t["id"] = new_tl
        (tdir / "project.json").write_text(json.dumps(pj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    mp = D / "draft_meta_info.json"; m = json.load(open(mp))
    m.update(draft_name=name, draft_fold_path=fold, draft_id=did, tm_draft_create=now, tm_draft_modified=now, tm_duration=0)
    mp.write_text(json.dumps(m, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    rp = root / "root_meta_info.json"
    if rp.exists():
        shutil.copy2(rp, root / f"root_meta_info.backup-{time.strftime('%Y%m%d-%H%M%S')}.json")
        r = json.load(open(rp)); src = next((e for e in r["all_draft_store"] if e.get("draft_fold_path", "").rstrip("/").endswith("/" + empty.name)), r["all_draft_store"][0] if r["all_draft_store"] else {})
        e = copy.deepcopy(src); e.update(draft_name=name, draft_fold_path=fold, draft_id=did, draft_cover=fold + "\\draft_cover.jpg", draft_json_file=fold + "\\draft_content.json",
                                         tm_draft_create=now, tm_draft_modified=now, tm_duration=0)
        r["all_draft_store"].insert(0, e); r["draft_ids"] = r.get("draft_ids", 0) + 1
        rp.write_text(json.dumps(r, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("✓ أنشأت مشروع كاب كت جديد:", name); return D

def probe(path):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data=rotation:format=duration",
                                   "-of", "json", path], capture_output=True, text=True).stdout)
    s = j["streams"][0]; w, h = s["width"], s["height"]
    if any(abs(int(float(sd.get("rotation", 0)))) in (90, 270) for sd in s.get("side_data_list", [])): w, h = h, w
    ha = bool(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip())
    return w, h, us(float(j["format"]["duration"])), ha

def black_clip(P, R):
    f = work(P) / f"_black_{R['W']}x{R['H']}.mp4"
    if not f.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=black:s={R['W']}x{R['H']}:r={R['fps']}", "-t", "60",
                        "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(f)], check=True)
    return str(f)

def build_capcut(P, R, base):
    CW, CH, FPS = R["W"], R["H"], R["fps"]
    M = {k: [] for k in ["videos", "audios", "texts", "speeds", "canvases", "placeholder_infos", "sound_channel_mappings", "vocal_separations",
                         "material_colors", "material_animations", "beats", "audio_fades"]}
    for k, v in base.get("materials", {}).items():
        if k not in M: M[k] = v
    def mk(kind, **kw): o = copy.deepcopy(REF[kind]); o["id"] = uid(); o.update(kw); return o
    def add(kind, o): M[kind].append(o); return o["id"]
    def kf(prop, pts):
        return {"id": uid(), "keyframe_list": [{"curveType": "Line", "graphID": "", "id": uid(), "left_control": {"x": 0.0, "y": 0.0}, "right_control": {"x": 0.0, "y": 0.0},
                 "string_value": "", "time_offset": us(t), "values": [v]} for t, v in pts], "material_id": "", "property_type": prop}
    def vrefs(): return [add(k, mk(k)) for k in ("speeds", "placeholder_infos", "canvases", "material_animations", "sound_channel_mappings", "material_colors", "vocal_separations")]
    cache = {}
    def video_seg(path, at, dur, src, speed=1.0, zoom=None, vol=0.0, ri=0, tri=0, focus=None):
        if path not in cache: cache[path] = probe(path)
        w, h, d, ha = cache[path]
        fill = max(CW / w, CH / h) / min(CW / w, CH / h)          # 1.0 بكاب كت = داخل الإطار (contain)
        mat = mk("video_mat", path=path, material_name=os.path.basename(path), width=w, height=h, duration=d, type="video", has_audio=ha)
        mat["video_algorithm"]["time_range"] = {"duration": us(dur * speed), "start": us(src)}
        add("videos", mat); refs = vrefs(); M["speeds"][-1]["speed"] = speed
        seg = copy.deepcopy(REF["video_seg"])
        seg.update(id=uid(), material_id=mat["id"], extra_material_refs=refs, source_timerange={"duration": us(dur * speed), "start": us(src)},
                   target_timerange={"duration": us(dur), "start": us(at)}, speed=speed, volume=vol, last_nonzero_volume=vol or 1.0, render_index=ri, track_render_index=tri)
        z = zoom or [(0, 1.0), (1, 1.0)]
        seg["clip"]["scale"] = {"x": fill * z[0][1], "y": fill * z[0][1]}; tx = ty = 0.0
        if focus:                                   # نقل الصورة عشان الوجه يجي بالنص (وحدة كاب كت = نص عرض/ارتفاع الإطار)
            sc = fill * min(b for _, b in z); fx, fy = (list(focus) + [0.5])[:2]; wider = w / h > CW / CH
            # الصورة المعروضة بوحدة «نص الإطار»: الأعرض يعبّي العرض عند sc=1 (contain)
            kx = 1.0 if wider else (w / h) / (CW / CH); ky = (CW / CH) / (w / h) if wider else 1.0
            mx = max(0.0, sc * kx - 1); my = max(0.0, sc * ky - 1)
            tx = max(-mx, min(mx, (0.5 - fx) * 2 * sc * kx)); ty = max(-my, min(my, -(0.5 - fy) * 2 * sc * ky))
        seg["clip"]["transform"] = {"x": round(tx, 4), "y": round(ty, 4)}
        # ⚠️ كاب كت يقيس وقت الكيفريم من بداية ملف المصدر (وقت المادة)، مو من بداية المقطع بالتايملاين
        seg["common_keyframes"] = [] if all(abs(b - z[0][1]) < 1e-4 for _, b in z) else [kf("KFTypeScaleX", [(src + min(a * dur, dur - 0.001) * speed, fill * b) for a, b in z])]
        return seg
    def audio_seg(path, at, dur, src, vol=1.0, fade=None, tri=0, name=None):
        mat = mk("audio_mat", path=path, name=name or os.path.basename(path), duration=us(adur(path)), type="extract_music", category_name="local"); add("audios", mat)
        refs = [add(k, mk(k)) for k in ("speeds", "placeholder_infos", "beats", "sound_channel_mappings", "vocal_separations")]; M["speeds"][-1]["speed"] = 1.0
        if fade and any(fade): refs.append(add("audio_fades", mk("audio_fades", fade_in_duration=us(fade[0]), fade_out_duration=us(fade[1]))))
        seg = copy.deepcopy(REF["audio_track"]["segments"][0])
        seg.update(id=uid(), material_id=mat["id"], extra_material_refs=refs, source_timerange={"duration": us(dur), "start": us(src)},
                   target_timerange={"duration": us(dur), "start": us(at)}, volume=vol, last_nonzero_volume=vol, track_render_index=tri)
        return seg
    def track(kind, segs, name=""): return {"attribute": 0, "flag": 0, "id": uid(), "is_default_name": not name, "name": name, "segments": segs, "type": kind}
    def lanes(items, end):        # يوزع العناصر على مسارات بلا تداخل
        L = []
        for it in sorted(items, key=lambda x: x["at"]):
            l = next((l for l in L if it["at"] >= l[0] - 1e-3), None)
            if l is None: l = [0.0, []]; L.append(l)
            l[1].append(it); l[0] = it["at"] + end(it)
        return [l[1] for l in L]
    tracks, tri = [], 0
    # المسار الرئيسي بكاب كت مغناطيسي: أي فراغ ينسحب وتنزاح كل اللقطات ← نعبّي الفراغات بمقطع أسود
    main = sorted([c for c in R["clips"] if c["track"] == 1], key=lambda c: c["at"]); fill, t = [], 0.0
    for c in main:
        if c["at"] > t + 0.005: fill.append(dict(file=black_clip(P, R), at=t, dur=round(c["at"] - t, 4), src=0.0, speed=1.0, zoom=None, vol=0.0, track=1))
        t = c["at"] + c["dur"]
    if t < R["total"] - 0.005: fill.append(dict(file=black_clip(P, R), at=t, dur=round(R["total"] - t, 4), src=0.0, speed=1.0, zoom=None, vol=0.0, track=1))
    allc = sorted(R["clips"] + fill, key=lambda c: (c["track"], c["at"]))
    for tn in sorted({c["track"] for c in allc}):
        tracks.append(track("video", [video_seg(c["file"], c["at"], c["dur"], c["src"], c["speed"], c["zoom"], c["vol"], tri, tri, c.get("focus")) for c in allc if c["track"] == tn],
                            "لقطات" + ("" if tn == 1 else f" {tn}"))); tri += 1
    miss = [o["name"] for o in R["overlays"] if not os.path.exists(o["file"])]
    if miss: die("الموشن ما انرسم: " + " ".join(miss) + " — شغّل overlays أول")
    for n, lane in enumerate(lanes(R["overlays"], lambda o: o["dur"])):
        tracks.append(track("video", [video_seg(o["file"], o["at"], round(o["dur"] * FPS) / FPS - 0.001, 0.0, 1.0, None, 0.0, tri, tri) for o in lane], f"موشن {n + 1}")); tri += 1
    if R.get("captions"):                       # كابشن = نصوص كاب كت حقيقية؛ كل كلمة مقطع والكلمة الحالية برتقالية وأكبر
        fp = NVB.font_file("support", P.get("_dir")) or NVB.font_file("display", P.get("_dir")) or str(ENGINE / "kit" / "fonts" / "Cairo-VF.ttf"); fp = Path(fp).as_posix()
        th = P.get("theme") or {}; acc = th.get("acc", "#4F8CFF"); A = [int(acc[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        sty = R["captions"].get("style", {}); size = float(sty.get("capcut_size", sty.get("size", 64) * 0.14)); ty = (0.5 - float(sty.get("y", .86))) * 2
        segs = []
        for x in caption_states(R):
            words = x["words"]; text = " ".join(words); styles, pos = [], 0
            for i, w in enumerate(words):
                act = i == x["active"]; end = pos + len(w) + (1 if i < len(words) - 1 else 0)
                styles.append({"fill": {"alpha": 1.0, "content": {"render_type": "solid", "solid": {"alpha": 1.0, "color": A if act else [1.0, 1.0, 1.0]}}},
                               "font": {"id": "", "path": fp}, "range": [pos, end], "size": size * (1.12 if act else 1.0),
                               "strokes": [{"content": {"render_type": "solid", "solid": {"alpha": 1.0, "color": [0.06, 0.06, 0.06]}}, "width": 0.08}]})
                pos = end
            mat = mk("text_mat", content=json.dumps({"styles": styles, "text": text}, ensure_ascii=False), font_path=fp, font_size=size,
                     text_color="#FFFFFF", border_color="#101010", border_width=0.08, alignment=1, type="text")
            add("texts", mat)
            seg = copy.deepcopy(REF["text_seg"])
            seg.update(id=uid(), material_id=mat["id"], extra_material_refs=[add("material_animations", mk("material_animations"))],
                       target_timerange={"duration": us(x["b"] - x["a"]), "start": us(x["a"])}, render_index=14000 + tri, track_render_index=tri)
            seg["clip"]["transform"] = {"x": 0.0, "y": ty}; segs.append(seg)
        tracks.append({"attribute": 0, "flag": 0, "id": uid(), "is_default_name": False, "name": "كابشن", "segments": segs, "type": "text"}); tri += 1
    groups = {}
    for a in R["audio"]: groups.setdefault(a.get("group", "مؤثرات"), []).append(a)
    for g, items in groups.items():
        for n, lane in enumerate(lanes(items, lambda a: a["dur"])):
            tracks.append(track("audio", [audio_seg(a["file"], a["at"], a["dur"], a["src"], a["vol"], a.get("fade"), tri, a.get("label")) for a in lane], g + (f" {n + 1}" if n else ""))); tri += 1
    d = base; d["materials"] = M; d["tracks"] = tracks; d["duration"] = us(R["total"]); d["fps"] = float(FPS)
    d["canvas_config"] = {"background": None, "height": CH, "ratio": "original", "width": CW}
    return d, tracks

def cmd_capcut(P):
    R = resolve(P); name = P.get("capcut") or P["name"]
    if R.get("fx"): print("  ⚠️ الفلاش السالب (neg) بالكود بس — هنا حط مؤثر Invert يدوي عند:", ", ".join(f"{x['at']:.2f}" for x in R["fx"]))
    if capcut_running(): die("كاب كت شغّال — سكّره كامل قبل الكتابة، وإلا يكتب فوق شغلنا")
    D = new_draft(name); dj = draft_json(D); base = json.load(open(dj))
    d, tracks = build_capcut(P, R, base); out = json.dumps(d, ensure_ascii=False, separators=(",", ":")); json.loads(out)
    targets = [dj, dj.with_name(dj.name + ".bak")]
    pj = D / "Timelines" / "project.json"
    if pj.exists():
        tl = json.load(open(pj)).get("main_timeline_id")
        if tl and (D / "Timelines" / tl).is_dir(): targets += [D / "Timelines" / tl / dj.name, D / "Timelines" / tl / (dj.name + ".bak")]
    bk = work(P) / "capcut_backup" / time.strftime("%Y%m%d-%H%M%S"); bk.mkdir(parents=True)
    for p in targets + [D / "draft_meta_info.json"]:
        if p.exists(): (bk / p.relative_to(D)).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(p, bk / p.relative_to(D))
    for p in targets: p.write_text(out, encoding="utf-8")
    mp = D / "draft_meta_info.json"
    if mp.exists(): mi = json.load(open(mp)); mi["tm_duration"] = us(R["total"]); mi["tm_draft_modified"] = int(time.time() * 1e6); mp.write_text(json.dumps(mi, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("✓ كتبت مشروع كاب كت «%s» — %s · المدة %.2fث" % (name, {t["name"]: len(t["segments"]) for t in tracks}, R["total"]))
    print("↩︎ نسخة احتياطية:", bk)

# ═══════════════════════ 5) هدف «دافنشي» ═══════════════════════
RESOLVE_TPL = r'''# nalahmedy-video -> DaVinci Resolve timeline builder (run_script or Workspace > Scripts). ASCII only on purpose.
import json
PLAN = json.loads(r"""__PLAN__""")
R = globals().get("resolve") or (app.GetResolve() if "app" in globals() else bmd.scriptapp("Resolve"))
pm = R.GetProjectManager()
pm.SaveProject()                                            # save the user open project first
name = PLAN["name"]; proj = pm.CreateProject(name); n = 2
while not proj and n < 20: proj = pm.CreateProject(f"{name} {n}"); n += 1
fps = PLAN["fps"]
proj.SetSetting("timelineFrameRate", str(fps)); proj.SetSetting("timelineResolutionWidth", str(PLAN["W"])); proj.SetSetting("timelineResolutionHeight", str(PLAN["H"]))
mp = proj.GetMediaPool()
files = sorted({c["file"] for c in PLAN["clips"]} | {o["file"] for o in PLAN["overlays"]} | {a["file"] for a in PLAN["audio"]})
items = {}
for it in mp.ImportMedia(files) or []: items[it.GetClipProperty("File Path").replace("\\", "/").lower()] = it
item = lambda f: items.get(f.replace("\\", "/").lower())
tl = mp.CreateEmptyTimeline(name + " - nalahmedy"); proj.SetCurrentTimeline(tl)
base_v = max([c["track"] for c in PLAN["clips"]] + [1])
while tl.GetTrackCount("video") < base_v + max(1, len(PLAN["ov_lanes"])): tl.AddTrack("video")
while tl.GetTrackCount("audio") < max(1, len(PLAN["au_lanes"])): tl.AddTrack("audio", "stereo")
F = lambda s: int(round(s * fps)); start = tl.GetStartFrame(); placed = {"clips": 0, "overlays": 0, "audio": 0, "missing": []}
for c in PLAN["clips"]:
    mi = item(c["file"])
    if not mi: placed["missing"].append(c["file"]); continue
    sfps = float(mi.GetClipProperty("FPS") or fps)
    n_tl = F(c["at"] + c["dur"]) - F(c["at"]); s0 = int(round(c["src"] * sfps))      # طول المقطع من فرق فريمات التايملاين = بلا فراغ فريم بين اللقطات
    r = mp.AppendToTimeline([{"mediaPoolItem": mi, "startFrame": s0, "endFrame": s0 + int(round(n_tl * sfps / fps * c["speed"])) - 1,
                              "trackIndex": c["track"], "recordFrame": start + F(c["at"]), "mediaType": 1}])
    if r:
        placed["clips"] += 1; z = c["zoom"][0][1]
        r[0].SetProperty("ZoomX", z); r[0].SetProperty("ZoomY", z)
for n_, lane in enumerate(PLAN["ov_lanes"]):
    for o in lane:
        mi = item(o["file"])
        if not mi: placed["missing"].append(o["file"]); continue
        if mp.AppendToTimeline([{"mediaPoolItem": mi, "startFrame": 0, "endFrame": F(o["dur"]) - 1, "trackIndex": base_v + 1 + n_, "recordFrame": start + F(o["at"]), "mediaType": 1}]): placed["overlays"] += 1
for n_, lane in enumerate(PLAN["au_lanes"]):
    for a in lane:
        mi = item(a["file"])
        if not mi: placed["missing"].append(a["file"]); continue
        afps = float(mi.GetClipProperty("FPS") or fps) if mi.GetClipProperty("Type") != "Audio" else fps
        a0 = int(round(a["src"] * fps))
        if mp.AppendToTimeline([{"mediaPoolItem": mi, "startFrame": a0, "endFrame": a0 + F(a["at"] + a["dur"]) - F(a["at"]) - 1,
                                 "trackIndex": n_ + 1, "recordFrame": start + F(a["at"]), "mediaType": 2}]): placed["audio"] += 1
if PLAN.get("srt"):
    try:
        sub = mp.ImportMedia([PLAN["srt"]])
        if sub:
            if tl.GetTrackCount("subtitle") < 1: tl.AddTrack("subtitle")
            mp.AppendToTimeline([{"mediaPoolItem": sub[0], "recordFrame": start, "trackIndex": 1}]); placed["captions"] = "srt"
    except Exception as e: placed["captions"] = "srt failed: " + str(e)
pm.SaveProject()
print("OK project:", proj.GetName(), "| timeline:", tl.GetName(), placed)
result = placed
'''

def cmd_resolve(P):
    R = resolve(P)
    if R.get("fx"): print("  ⚠️ الفلاش السالب (neg) بالكود بس — هنا حط مؤثر Invert يدوي عند:", ", ".join(f"{x['at']:.2f}" for x in R["fx"]))
    def lanes(items):
        L = []
        for it in sorted(items, key=lambda x: x["at"]):
            l = next((l for l in L if it["at"] >= l[0] - 1e-3), None)
            if l is None: l = [0.0, []]; L.append(l)
            l[1].append(it); l[0] = it["at"] + it["dur"]
        return [l[1] for l in L]
    plan = dict(name=P["name"], W=R["W"], H=R["H"], fps=R["fps"], clips=R["clips"], overlays=R["overlays"], audio=R["audio"],
                ov_lanes=lanes(R["overlays"]), au_lanes=lanes(R["audio"]), srt=str(write_srt(P, R)) if R["captions"] else None)
    out = work(P) / "resolve_build.py"; out.write_text(RESOLVE_TPL.replace("__PLAN__", json.dumps(plan, ensure_ascii=True)), encoding="utf-8")   # ASCII: run_script tool garbles raw Arabic (Windows codepage)
    if R["captions"]: print("  💬 الكابشن لدافنشي: مسار ترجمة (srt) يندمج بالتايملاين تلقائياً")
    print("✓", out, "— شغّله بدافنشي (أداة run_script) بعد ما تستأذن المستخدم يفتح مشروعه")

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(0)
    c = a[0]
    if c == "capcut-list": cmd_capcut_list(); sys.exit(0)
    P = load(a[1]); rest = a[2:]
    if c == "check": cmd_check(P)
    elif c == "stills": cmd_overlays(P, rest[0] if rest else None, "stills")
    elif c == "overlays": cmd_overlays(P, rest[0] if rest else None)
    elif c == "preview": cmd_preview(P, "--full" in rest)
    elif c == "capcut": cmd_capcut(P)
    elif c == "resolve": cmd_resolve(P)
    elif c == "grade": cmd_grade(P)
    else: print(__doc__)
