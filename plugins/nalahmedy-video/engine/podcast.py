# -*- coding: utf-8 -*-
"""البودكاست والمقابلات (كاميرتين أو أكثر لنفس الجلسة)
  python podcast.py sync  <work> <cam1> <cam2> [cam3...] [--names "المقدم,الضيف"] [--wide 3] [--audio ملف_المايك]
        ← يزامن الكاميرات بالصوت (cross-correlation) ويحفظ sync.json. --wide = رقم الكاميرا الواسعة (اختياري)
  python podcast.py prep  <work>                          ← تفريغ + صوت نظيف من أوضح مايك + قص سكتات خفيف (gap 0.8)
  python podcast.py episode <work> [--size 1920x1080] [--name اسم] [--capcut اسم] [--no-cut]
        ← الحلقة كاملة: الكاميرا تتبدل على اللي يتكلم (أقل لقطة 2ث، الواسعة كل فترة)، كابشن، رسمات الأشياء
  python podcast.py reel <work> --from 120.5 --to 168 [--hook "سطر1|سطر2"] [--name اسم] [--capcut اسم] [--size 1080x1920]
        ← ريل 9:16 من مقطع: قص على وجه اللي يتكلم، كابشن، وهوك مكتوب أول 4 ثواني
  python podcast.py transcript <work>                     ← يطبع التفريغ بالأوقات والمتكلم (عشان تختار مقاطع الريلز)
كل الأوقات (--from/--to) بوقت التفريغ (الكاميرا الأولى)."""
import sys, os, json, subprocess
from pathlib import Path
try: sys.stdout.reconfigure(encoding="utf-8")
except Exception: pass
ENGINE = Path(__file__).resolve().parent
sys.path.insert(0, str(ENGINE))
import talk  # noqa: E402

def flag(a, n, d=None): return a[a.index(n) + 1] if n in a else d
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)

def env(f, sr=8000, hop=0.01):
    """غلاف الصوت (RMS كل 10ms) — كافي للمزامنة ولمعرفة مين يتكلم"""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-map", "0:a:0", "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True).stdout
    y = np.frombuffer(raw, np.int16).astype("float32") / 32768.0; n = int(sr * hop)
    return np.sqrt((y[: len(y) // n * n].reshape(-1, n) ** 2).mean(1) + 1e-12)

def offset(a, b, hop=0.01, maxs=120.0):
    """كم ثانية الكاميرا b متأخرة عن a (موجب = b بدأت تسجل بعد a)"""
    import numpy as np
    A = np.log(a + 1e-4); B = np.log(b + 1e-4); A = (A - A.mean()) / (A.std() + 1e-9); B = (B - B.mean()) / (B.std() + 1e-9)
    n = 1 << int(np.ceil(np.log2(len(A) + len(B))))
    c = np.fft.irfft(np.fft.rfft(A, n) * np.conj(np.fft.rfft(B, n)), n)
    lags = np.concatenate([np.arange(0, len(A)), np.arange(-len(B) + 1, 0)])
    vals = np.concatenate([c[: len(A)], c[n - len(B) + 1:]])
    m = np.abs(lags) * hop <= maxs; i = np.argmax(np.where(m, vals, -1e18))
    conf = float(vals[i] / (np.sqrt((A ** 2).sum() * (B ** 2).sum()) + 1e-9))
    return lags[i] * hop, conf

def sync(work, cams, names=None, wide=None, audio=None):
    W = Path(work); W.mkdir(parents=True, exist_ok=True)
    cams = [str(Path(c).resolve()) for c in cams]; E = [env(c) for c in cams]
    out = [dict(file=cams[0], offset=0.0, conf=1.0)]
    for c, e in zip(cams[1:], E[1:]):
        o, cf = offset(E[0], e); out.append(dict(file=c, offset=round(float(o), 3), conf=round(cf, 3)))
    names = (names.split(",") if names else []) + [f"كام {i + 1}" for i in range(len(cams))]
    for i, c in enumerate(out): c["name"] = names[i].strip(); c["dur"] = dur(c["file"]); c["wide"] = (wide is not None and int(wide) == i + 1)
    # أوضح مايك = أعلى نسبة كلام/هدوء (لو ما حدد ملف صوت)
    import numpy as np
    def snr(e): return float(np.percentile(e, 95) / (np.percentile(e, 15) + 1e-6))
    best = audio or max(range(len(cams)), key=lambda i: snr(E[i]) if not out[i]["wide"] else 0)
    S = dict(cams=out, audio=str(Path(audio).resolve()) if isinstance(audio, str) else out[best]["file"],
             audio_offset=0.0 if isinstance(audio, str) else out[best]["offset"])
    if isinstance(audio, str): S["audio_offset"], _ = offset(E[0], env(audio)); S["audio_offset"] = round(float(S["audio_offset"]), 3)
    json.dump(S, open(W / "sync.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for c in out: print(f"✓ {c['name']}: إزاحة {c['offset']:+.2f}ث (ثقة {c['conf']:.2f}){' · واسعة' if c['wide'] else ''}  {Path(c['file']).name}")
    print("🎙 الصوت من:", Path(S["audio"]).name)
    if any(c["conf"] < 0.15 for c in out[1:]): print("⚠️ ثقة المزامنة ضعيفة لكاميرا — تأكد إنها نفس الجلسة وفيها صوت")

def prep(work, gap=0.8):
    W = Path(work); S = json.load(open(W / "sync.json", encoding="utf-8"))
    talk.prep(S["audio"], work)                                   # تفريغ + voice_clean.wav (بوقت ملف الصوت)
    talk.cut(work, gap=gap, pad=0.15)

def speaker_track(W, S, keep, hop=0.25, min_shot=2.0, wide_every=14.0):
    """مين يتكلم: كل كاميرا قريبة من صاحبها، فمستوى صوتها (مطبّع على مستوى كلامها العادي) أعلى لما هو يتكلم"""
    import numpy as np
    cams = [c for c in S["cams"]]; E = [env(c["file"]) for c in cams]
    norm = [e / (np.percentile(e, 90) + 1e-9) for e in E]
    talkers = [i for i, c in enumerate(cams) if not c["wide"]]; wide = next((i for i, c in enumerate(cams) if c["wide"]), None)
    # الكاميرات تسمع نفس الصوت (مايك واحد مشترك)؟ ← ما نقدر نعرف المتكلم من الصوت، فنبدّل بالتناوب عند وقفات الكلام
    same = False
    if len(talkers) > 1:
        i0, i1 = talkers[0], talkers[1]; sh = int(round((cams[i1]["offset"] - cams[i0]["offset"]) / 0.01))
        A = np.log(norm[i0] + 1e-4); B = np.log(norm[i1] + 1e-4)
        if sh >= 0: A = A[sh:]
        else: B = B[-sh:]
        n = min(len(A), len(B))
        if n > 100: same = float(np.corrcoef(A[:n], B[:n])[0, 1]) > 0.8
    if same:
        print("⚠️ الكاميرات تسمع نفس الصوت — أبدّل بينها بالتناوب عند وقفات الكلام (حدد المتكلم يدوياً لو تبي غير كذا)")
        out, cur, last_sw = [], 0, None
        for k in keep:
            a0 = k["a"] + S["audio_offset"]; b0 = k["b"] + S["audio_offset"]
            ends = [(w["e"] + S["audio_offset"], nx["s"] - w["e"] > 0.12) for w, nx in zip(k["words"], k["words"][1:])]
            t = a0
            if last_sw is None: last_sw = a0
            for pnt, is_pause in ends + [(b0, True)]:
                if (pnt - last_sw >= 5.0 and is_pause) or pnt - last_sw >= 7.0 or pnt == b0:   # وقفة بعد 5ث، أو أي نهاية كلمة بعد 7ث
                    out.append([t, pnt, talkers[cur]]); t = pnt
                    if pnt - last_sw >= 5.0: cur = (cur + 1) % len(talkers); last_sw = pnt
        return [s for s in out if s[1] - s[0] > 0.05]
    def level(i, t0, t1):           # t بوقت الكاميرا الأولى
        a = int(max(0, (t0 - cams[i]["offset"]) / 0.01)); b = int(max(a + 1, (t1 - cams[i]["offset"]) / 0.01))
        seg = norm[i][a:b]; return float(seg.mean()) if len(seg) else 0.0
    shots = []
    for k in keep:                    # k بوقت ملف الصوت ← حوّل لوقت الكاميرا الأولى
        a0 = k["a"] + S["audio_offset"]; b0 = k["b"] + S["audio_offset"]; t = a0
        while t < b0 - 1e-3:
            t1 = min(b0, t + hop); lv = [level(i, t, t1) for i in talkers]
            who = talkers[int(np.argmax(lv))] if len(talkers) > 1 else talkers[0]
            shots.append([t, t1, who]); t = t1
    # تنعيم: لقطة أقصر من min_shot تنضم للي قبلها، والواسعة تدخل لو لقطة وحدة طولت
    merged = []
    for s in shots:
        if merged and merged[-1][2] == s[2] and abs(merged[-1][1] - s[0]) < 1e-3: merged[-1][1] = s[1]
        else: merged.append(list(s))
    out = []
    for s in merged:
        if out and (s[1] - s[0] < min_shot) and abs(out[-1][1] - s[0]) < 1e-3: out[-1][1] = s[1]
        else: out.append(s)
    if wide is not None:
        final = []
        for s in out:
            if s[1] - s[0] > wide_every * 1.5:
                m = s[0] + (s[1] - s[0]) * .5; final += [[s[0], m, s[2]], [m, min(s[1], m + 3.0), wide]] + ([[m + 3.0, s[1], s[2]]] if s[1] > m + 3.0 else [])
            else: final.append(s)
        out = final
    return out

def face_x(cam_file, at=None):
    """مكان الوجه بالعرض (0..1) — من قص الشخص (rembg) على 3 فريمات؛ للقص العمودي 9:16"""
    from PIL import Image
    import numpy as np, tempfile
    from rembg import remove, new_session
    s = new_session("birefnet-portrait"); d = dur(cam_file); xs = []
    for f in ([at] if at else [d * .25, d * .5, d * .75]):
        p = os.path.join(tempfile.gettempdir(), "nv_fx.jpg")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{f:.2f}", "-i", cam_file, "-frames:v", "1", "-vf", "scale=640:-2", p], check=True)
        a = np.asarray(remove(Image.open(p).convert("RGB"), session=s))[..., 3] > 128
        rows = np.where(a.any(1))[0]
        if len(rows): top = rows[0]; band = a[top: top + max(5, a.shape[0] // 8)]; cols = np.where(band.any(0))[0]; xs.append(float(cols.mean() / a.shape[1]))
    return round(float(np.median(xs)), 3) if xs else 0.5

def build(work, mode, size, name, capcut, t_from=None, t_to=None, hook=None, cut=True):
    W = Path(work); S = json.load(open(W / "sync.json", encoding="utf-8")); C = json.load(open(W / "cut.json", encoding="utf-8"))
    keep = C["keep"] if cut else [dict(a=0.0, b=dur(S["audio"]), words=[w for s in json.load(open(W / "transcript.json", encoding="utf-8"))["segments"] for w in s["words"]])]
    if t_from is not None:                                       # مقطع الريل (بوقت الكاميرا الأولى ← وقت الصوت)
        f, t = t_from - S["audio_offset"], t_to - S["audio_offset"]
        keep = [dict(a=max(k["a"], f), b=min(k["b"], t), words=[w for w in k["words"] if f <= (w["s"] + w["e"]) / 2 <= t]) for k in keep if k["b"] > f and k["a"] < t]
        keep = [k for k in keep if k["b"] - k["a"] > 0.2 and k["words"]]
    w, h = map(int, size.lower().split("x")); vertical = h > w
    shots = speaker_track(W, S, keep)
    fx = {}
    if vertical:
        for i, c in enumerate(S["cams"]): fx[i] = face_x(c["file"])
    clips, t, sources = [], 0.0, {}
    for i, c in enumerate(S["cams"]): sources[f"CAM{i + 1}"] = c["file"]
    sources["VOICE"] = str((W / "voice_clean.wav").resolve())
    # كل لقطة: من كاميرا المتكلم بنفس اللحظة (وقت الكاميرا = وقت الأولى - إزاحتها)
    for n, (a, b, who) in enumerate(shots):
        c = S["cams"][who]; d = round(b - a, 3)
        z = [1.0, 1.04] if n % 2 == 0 else [1.08, 1.12]
        clip = dict(file=f"CAM{who + 1}", at=round(t, 3), dur=d, src=round(a - c["offset"], 3), speed=1.0, zoom=z, vol=0.0, label=c["name"])
        if vertical: clip["focus"] = [fx[who], 0.4]
        clips.append(clip); t += d
    audio, t = [], 0.0
    for k in keep:
        d = round(k["b"] - k["a"], 3); audio.append(dict(group="الصوت", file="VOICE", at=round(t, 3), src=round(k["a"], 3), dur=d, vol=1.0)); t += d
    P = dict(name=name, capcut=capcut or name, size=[w, h], fps=30, work="." if mode == "episode" else f"reel_{int(t_from or 0)}", total=round(t, 3), sources=sources, clips=clips, overlays=[], audio=audio,
             captions=dict(style={"y": 0.86 if not vertical else 0.66, "size": 60 if not vertical else 74}, groups=talk.caption_groups(keep, 3)))
    P["overlays"] = talk.find_icons(P["captions"]["groups"], w, h)
    if hook:
        l1, _, l2 = hook.partition("|"); P["overlays"].insert(0, dict(name="hook", type="hook", at=0.0, dur=min(4.5, t), title1=l1.strip(), title2=l2.strip()))
    out = W / ("plan.json" if mode == "episode" else f"plan_reel_{int(t_from or 0)}.json")
    json.dump(P, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    who_t = {}
    for a, b, wi in shots: who_t[S["cams"][wi]["name"]] = who_t.get(S["cams"][wi]["name"], 0) + b - a
    print(f"✓ {out.name} — {len(clips)} لقطة، المدة {t:.1f}ث، {len(P['overlays'])} عنصر · " + " · ".join(f"{k} {v:.0f}ث" for k, v in who_t.items()))

def transcript(work):
    W = Path(work); S = json.load(open(W / "sync.json", encoding="utf-8")); C = json.load(open(W / "cut.json", encoding="utf-8"))
    shots = speaker_track(W, S, C["keep"])
    for k in C["keep"]:
        a = k["a"] + S["audio_offset"]; who = next((S["cams"][s[2]]["name"] for s in shots if s[0] <= a + .3 < s[1]), "؟")
        print(f"{a:8.1f}  [{who}]  {' '.join(w['w'] for w in k['words'])}")

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(0)
    cmd, work = a[0], a[1] if len(a) > 1 else None
    if cmd == "sync":
        cams = [x for i, x in enumerate(a[2:]) if not x.startswith("--") and (i == 0 or not a[2:][i - 1].startswith("--"))]
        sync(work, cams, flag(a, "--names"), flag(a, "--wide"), flag(a, "--audio"))
    elif cmd == "prep": prep(work, float(flag(a, "--gap", 0.8)))
    elif cmd == "episode": build(work, "episode", flag(a, "--size", "1920x1080"), flag(a, "--name", "بودكاست"), flag(a, "--capcut"), cut="--no-cut" not in a)
    elif cmd == "reel": build(work, "reel", flag(a, "--size", "1080x1920"), flag(a, "--name", "ريل"), flag(a, "--capcut"), float(flag(a, "--from")), float(flag(a, "--to")), flag(a, "--hook"))
    elif cmd == "transcript": transcript(work)
    else: print(__doc__)
