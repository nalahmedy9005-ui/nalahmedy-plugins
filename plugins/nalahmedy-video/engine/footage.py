#!/usr/bin/env python3
"""nalahmedy-video · مونتاج التصوير الخام (درون · جوال · كاميرا · أوزمو)
  python footage.py scan <مجلد_شغل> <ملفات أو مجلد...>
      ← scan.json + جدول: الجهاز، الدقة/الفريمات، اللون (HDR/لوق/عادي)، نهار/ليل/غروب، الهزة، نوع الحركة، أحسن مقطع
  python footage.py plan <مجلد_شغل> --music m.mp3 [--len 30] [--size 16x9|9x16|1x1|4x5] [--title "اسم"] [--sub "سطر"] [--intro signal|strips|title]
                    [--lut "nalahmedy Contrast Cold"] [--order time|energy] [--capcut "اسم"] [--music-from 0]
      ← plan.json: افتتاحية هادية ← قصة بترتيب التصوير ← أسرع قصات وأقوى لقطات على أعلى جزء بالموسيقى ← نهاية بطيئة
بعدها: nv.py grade (لو فيه HDR/لوق/هزة) ← overlays ← preview ← capcut / resolve / preview --full"""
import json, os, re, sys, subprocess, argparse
import numpy as np
from pathlib import Path
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ad import beats, SIZES

VID = (".mp4", ".mov", ".mkv", ".m4v", ".mts", ".avi")

def probe(f):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", f], capture_output=True, text=True, encoding="utf-8").stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video"); tags = {k.lower(): str(x) for k, x in {**j["format"].get("tags", {}), **v.get("tags", {})}.items()}
    fps = eval(v.get("avg_frame_rate", "30/1").replace("/0", "/1")) or 30; w, h = int(v["width"]), int(v["height"])
    rot = abs(int(float(tags.get("rotate", 0)) or next((int(d.get("rotation", 0)) for d in v.get("side_data_list", []) if "rotation" in d), 0)))
    if rot in (90, 270): w, h = h, w
    make = (tags.get("com.apple.quicktime.make") or tags.get("make") or "").strip(); model = (tags.get("com.apple.quicktime.model") or tags.get("model") or "").strip()
    name = os.path.basename(f).upper(); enc = tags.get("encoder", "")
    dev = ("آيفون " + model.replace("iPhone", "").strip()) if "apple" in make.lower() else ("درون/أوزمو DJI" if name.startswith("DJI") or "dji" in (make + enc).lower() else (make + " " + model).strip() or "كاميرا")
    trc = v.get("color_transfer", ""); hdr = "hlg" if trc == "arib-std-b67" else "pq" if trc == "smpte2084" else None
    ct = tags.get("creation_time") or tags.get("com.apple.quicktime.creationdate") or ""
    m = re.search(r"(20\d{6})(\d{6})", name)
    if m and not ct: ct = f"{m.group(1)}T{m.group(2)}"
    return dict(w=w, h=h, fps=round(fps, 2), dur=float(j["format"]["duration"]), dev=dev, hdr=hdr, bits=10 if "10" in v.get("pix_fmt", "") else 8, created=ct, audio=any(s["codec_type"] == "audio" for s in j["streams"]))

def motion(f, d):
    """عينات 4 فريم/ث بدقة صغيرة: وضوح، حركة، إزاحة الكاميرا (phase correlation) ← الهزة ونوع الحركة"""
    fps = 4; raw = subprocess.run(["ffmpeg", "-v", "error", "-hwaccel", "auto", "-i", f, "-vf", f"fps={fps},scale=160:90,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    n = len(raw) // (160 * 90); fr = np.frombuffer(raw, np.uint8)[:n * 160 * 90].reshape(n, 90, 160).astype(np.float32)
    if n < 3: return dict(shake=0, pan=0, tilt=0, move=0, scores=[0.0] * max(1, n), fps=fps)
    shp = np.array([np.abs(np.diff(x, axis=1)).mean() for x in fr]); dif = np.r_[0, np.abs(np.diff(fr, axis=0)).mean((1, 2))]
    win = np.outer(np.hanning(90), np.hanning(160)); sh = []
    for a, b in zip(fr, fr[1:]):
        A, B = np.fft.fft2((a - a.mean()) * win), np.fft.fft2((b - b.mean()) * win); R = A * np.conj(B); R /= np.abs(R) + 1e-6
        c = np.abs(np.fft.ifft2(R)); y, x = np.unravel_index(np.argmax(c), c.shape); sh.append((x if x < 80 else x - 160, y if y < 45 else y - 90))
    sh = np.array(sh, np.float32); k = np.ones(5) / 5
    sm = np.c_[np.convolve(sh[:, 0], k, "same"), np.convolve(sh[:, 1], k, "same")]; jit = float(np.abs(sh - sm).mean())
    sc = shp / (shp.max() + 1e-6) + .6 * dif / (dif.max() + 1e-6)
    return dict(shake=round(jit, 2), pan=round(float(sh[:, 0].mean()), 2), tilt=round(float(sh[:, 1].mean()), 2), move=round(float(dif.mean()), 2), sharp=round(float(shp.mean()), 2), scores=[round(float(x), 3) for x in sc], fps=fps)

def look(f, d):
    """إضاءة/تشبع/دفء من 3 فريمات ← نهار · ليل · غروب · لوق (باهت جداً)"""
    vals = []
    for t in (d * .2, d * .5, d * .8):
        o = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", f, "-frames:v", "1", "-vf", "scale=320:-2,format=rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
        a = np.frombuffer(o, np.uint8).reshape(-1, 3).astype(np.float32)
        if len(a): mx, mn = a.max(1), a.min(1); vals.append((a.mean(), ((mx - mn) / (mx + 1e-6)).mean(), (a[:, 0] - a[:, 2]).mean(), np.percentile(a.mean(1), 98) - np.percentile(a.mean(1), 2)))
    Y, S, warm, rng = np.mean(vals, 0)
    tag = "ليل" if Y < 55 else "غروب" if warm > 18 and Y < 150 else "نهار"
    return dict(Y=round(float(Y), 1), sat=round(float(S), 3), warm=round(float(warm), 1), range=round(float(rng), 1), tag=tag)

_wm = None
def speech(f, d, P):
    """فيه كلام قدام الكاميرا؟ (عينة 25ث بـwhisper صغير) ← لقطات الكلام تروح لـtalking-video مو المونتاج"""
    global _wm
    if not P["audio"]: return 0
    try:
        from faster_whisper import WhisperModel
        if _wm is None: _wm = WhisperModel("tiny", device="cpu", compute_type="int8")
        import tempfile; w = os.path.join(tempfile.gettempdir(), "nv_sp.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, d / 2 - 12):.1f}", "-t", "25", "-i", f, "-ac", "1", "-ar", "16000", w], check=True)
        segs, _ = _wm.transcribe(w, vad_filter=True, language="ar"); return sum(len(x.text.split()) for x in segs)
    except Exception: return 0

def cmd_scan(a):
    wd = Path(a.work).resolve(); wd.mkdir(parents=True, exist_ok=True); files = []
    for x in a.inputs:
        p = Path(x); files += sorted(q for q in p.iterdir() if q.suffix.lower() in VID) if p.is_dir() else [p]
    out = []
    for i, f in enumerate(files):
        f = str(f.resolve()); P = probe(f); M = motion(f, P["dur"]); L = look(f, P["dur"]); words = speech(f, P["dur"], P)
        log = P["bits"] == 10 and not P["hdr"] and L["sat"] < .16 and L["range"] < 150            # باهت + 10 بت = غالباً D-Log
        color = P["hdr"] or ("dlog" if log else None)
        kind = "ثابتة" if M["move"] < 2 else "تحريك يمين/يسار" if abs(M["pan"]) > max(.6, abs(M["tilt"])) else "تحريك فوق/تحت" if abs(M["tilt"]) > .6 else "حركة/مشي"
        shaky = M["shake"] > 1.1 and "DJI" not in P["dev"]                                            # الأوزمو والدرون فيها جيمبل
        out.append(dict(key=f"V{i + 1}", file=f, **P, color=color, stab=shaky, kind=kind, talk=words >= 18, words=words, light=L["tag"], look=L, **{k: M[k] for k in ("shake", "pan", "tilt", "move", "scores")}, sfps=M["fps"]))
        c = {"hlg": "HDR آيفون", "pq": "HDR", "dlog": "لوق (باهت)"}.get(color, "عادي")
        print(f"  {i + 1:>2}. {os.path.basename(f)[:34]:<34} {P['dur']:5.1f}ث {P['w']}x{P['h']}@{P['fps']:.0f} · {P['dev']} · {c} · {L['tag']} · {kind}{' · ⚠️ مهزوز' if shaky else ''}{' · 🗣 كلام (يتشال)' if words >= 18 else ''}")
    json.dump(out, open(wd / "scan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"✓ {wd / 'scan.json'} · {len(out)} لقطة · {sum(c['dur'] for c in out) / 60:.1f} دقيقة")

def windows(c, seg):
    """أحسن بداية لمقطع بطول seg (من درجات الوضوح والحركة)"""
    sc, fps = np.array(c["scores"]), c["sfps"]; w = max(1, int(seg * fps))
    if len(sc) <= w + 1: return [max(0.0, (c["dur"] - seg) / 2)]
    m = np.convolve(sc, np.ones(w) / w, "valid"); order = np.argsort(-m)
    return [round(min(i / fps + .05, c["dur"] - seg - .05), 2) for i in order if i / fps + seg < c["dur"] - .05]

def energy(music, start, L):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(L), "-i", music, "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True).stdout
    y = np.frombuffer(raw, np.int16).astype(np.float32); n = len(y) // 4000; e = np.sqrt((y[:n * 4000].reshape(n, 4000) ** 2).mean(1)) if n else np.ones(1)
    return e / (e.max() + 1e-6)                                                                 # كل نص ثانية

def cmd_plan(a):
    wd = Path(a.work).resolve(); S = json.load(open(wd / "scan.json", encoding="utf-8")); W, H = SIZES[a.size]; L = float(a.len); vert = H > W
    if not a.with_talk: S = [c for c in S if not c.get("talk")]                                           # لقطات الكلام ← talking-video
    if not S: sys.exit("⛔ ما فيه لقطات تصوير (كلها كلام؟ جرّب --with-talk)")
    Pb, ph, _ = beats(a.music); ph = (ph - a.music_from) % Pb; E = energy(a.music, a.music_from, L)
    thr = float(np.percentile(E, 55)) * 1.05; hi = lambda t: E[min(len(E) - 1, int(t * 2))] > thr               # الجزء القوي بالموسيقى (نسبي للأغنية نفسها)
    # الشبكة: الجزء الهادي كل 4 ضربات، والقوي كل ضربتين (أو ضربة لو الإيقاع بطيء)
    t = ph + Pb * 2
    while a.intro != "none" and t < (2.4 if a.intro == "textmask" else 3.0): t += Pb                                                         # المقدمة تاخذ وقتها
    cuts = [0.0]
    while t < L - .6:
        cuts.append(round(t, 3)); fast = a.pace == "fast"
        t += Pb * (((1 if Pb >= .5 else 2) if fast else (2 if Pb >= .5 else 4)) if hi(t) else ((2 if Pb >= .5 else 4) if fast else (4 if Pb >= .5 else 8)))
    if L - cuts[-1] < 1.6 and len(cuts) > 1: cuts.pop()                                                  # آخر لقطة لا تكون قصيرة
    cuts.append(L); segs = list(zip(cuts, cuts[1:])); n = len(segs)
    # ترتيب اللقطات: افتتاحية = أوضح لقطة ثابتة/هادية، والوسط بترتيب التصوير، والأقوى حركة على الجزء القوي، والنهاية هادية
    pool = sorted(S, key=lambda c: c["created"] or c["file"]) if a.order == "time" else sorted(S, key=lambda c: -c["move"])
    calm = sorted(S, key=lambda c: (c["move"], -np.mean(c["scores"])))
    seq = []
    opener = max(S, key=lambda c: c["look"]["Y"]) if a.intro == "textmask" else calm[0]               # الكلام نافذة ← أفتح لقطة عشان تبان من الحروف
    ender = calm[1] if len(calm) > 1 else calm[0]; mid = [c for c in pool if c is not opener and c is not ender] or [opener]
    strong = sorted(mid, key=lambda c: -c["move"]); k1 = k2 = 0
    for i, (s, e) in enumerate(segs):
        if i == 0: seq.append(opener)
        elif i == n - 1: seq.append(ender)
        elif hi(s): seq.append(strong[k1 % len(strong)]); k1 += 1
        else: seq.append(mid[k2 % len(mid)]); k2 += 1
    used, clips, srcs = {}, [], {}
    for i, ((s, e), c) in enumerate(zip(segs, seq)):
        d = e - s; slow = c["fps"] >= 48 and not hi(s); sp = .5 if slow else 1.0                   # 60 فريم ← تبطيء ناعم بالأجزاء الهادية
        if i == 0 and c["fps"] >= 48: sp = .5
        need = d * sp; ws = [w for w in windows(c, need) if all(abs(w - u_) > need for u_ in used.get(c["key"], []))] or windows(c, need) or [0.0]
        st = ws[0]; used.setdefault(c["key"], []).append(st); srcs[c["key"]] = c["file"]
        z = [[0, 1.12], [1, 1.0]] if i == 0 else [[0, 1.0], [1, 1.06]] if i == n - 1 else ([1.0, 1.07] if i % 2 else [1.08, 1.0])
        if hi(s) and i % 3 == 0: z = [[0, 1.0], [.9, 1.05], [1, 1.25]]                              # غطسة قبل القصة
        clip = {"file": c["key"], "dur": round(d, 3), "src": st, "speed": sp, "zoom": z, "label": f"{os.path.basename(c['file'])} · {c['kind']}"}
        if vert and c["w"] > c["h"]: clip["focus"] = [.5 - max(-.25, min(.25, c["pan"] * .02)), .5]     # عرضي ← عمودي: يميل باتجاه الحركة
        clips.append(clip)
    srcs["MUSIC"] = str(Path(a.music).resolve())
    ov = []
    if a.intro == "textmask": ov.append({"type": "textmask", "at": 0, "dur": round(max(2.2, cuts[1] + .4), 2), "text": a.title or "شكراً", "hold": round(max(1.4, cuts[1] - .5), 2)})
    elif a.intro == "signal": ov.append({"type": "signal", "at": 0, "dur": round(min(3.1, cuts[1] + .3), 2)})
    elif a.intro == "strips": ov.append({"type": "strips", "at": 0, "dur": round(min(2.6, cuts[1]), 2), "images": [f"{c['key']}@{max(.5, c['dur'] / 2):.1f}" for c in S[:4]]})
    if a.title and a.intro != "textmask":
        t0 = cuts[1] if len(cuts) > 2 else .3                                                             # بعد المقدمة على أول قصة
        ov.append({"type": "title", "at": round(t0, 3), "dur": 2.8, "text": a.title, "top": a.sub or "", "bottom": ""})
    for (s, _), c in zip(segs, seq):
        if c["light"] == "غروب" and not any(o["type"] == "leak" and abs(o["at"] - s) < 6 for o in ov): ov.append({"type": "leak", "at": round(s, 3), "dur": 2.0, "strength": .55})
    for s, _ in segs[1:]:
        if hi(s) and not any(abs(o["at"] - s) < 1.2 for o in ov): ov.append({"type": "flash", "at": round(s - .15, 3), "dur": .35, "peak": .55})
    grade = {k["key"]: ({"pre": k["color"] or ("night" if k["light"] == "ليل" else "neutral"), "stab": True} if k["stab"] else (k["color"] or ("night" if k["light"] == "ليل" else "neutral")))
             for k in S if k["key"] in srcs and (k["color"] or k["stab"] or a.lut)}
    P = {"name": a.title or "مونتاج", "capcut": a.capcut or (a.title or "مونتاج") + " - nalahmedy", "size": [W, H], "fps": 30, "work": ".", "total": L, "sources": srcs,
         "clips": clips, "overlays": ov, "audio": [{"group": "موسيقى", "file": "MUSIC", "at": 0, "src": a.music_from, "vol": .9, "fade": [.3, 2.0], "dur": L}]}
    if grade: P["grade"] = {"lut": a.lut, "sources": grade}
    json.dump(P, open(wd / "plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"🎵 {60 / Pb:.0f} bpm · {n} قصة · الجزء القوي {sum(hi(s) for s, _ in segs)} قصة" + (f" · تلوين/تثبيت {len(grade)} لقطة ← شغّل nv.py grade أول" if grade else ""))
    print("✓", wd / "plan.json")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="c")
    s = sp.add_parser("scan"); s.add_argument("work"); s.add_argument("inputs", nargs="+")
    p = sp.add_parser("plan"); p.add_argument("work"); p.add_argument("--music", required=True); p.add_argument("--music-from", type=float, default=0.0); p.add_argument("--len", default=30)
    p.add_argument("--size", default="16x9", choices=list(SIZES)); p.add_argument("--title"); p.add_argument("--sub"); p.add_argument("--intro", choices=["signal", "strips", "textmask", "none"], default="none")
    p.add_argument("--lut"); p.add_argument("--order", choices=["time", "energy"], default="time"); p.add_argument("--capcut"); p.add_argument("--with-talk", action="store_true"); p.add_argument("--pace", choices=["normal", "fast"], default="normal")
    a = ap.parse_args()
    if a.c == "scan": cmd_scan(a)
    elif a.c == "plan": cmd_plan(a)
    else: print(__doc__)
