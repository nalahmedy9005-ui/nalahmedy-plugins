#!/usr/bin/env python3
"""nalahmedy-video · إعلانات المحلات والمنتجات
  python ad.py plan <مجلد_شغل> --info info.json --clips a.mp4 b.mp4 ... --music m.mp3 [--len 15] [--size 9x16|16x9|1x1|4x5] [--capcut "اسم"]
      ← plan.json: قص على الإيقاع، هوك، المنتج يطلع بلمعة، المميزات، السعر، زر الطلب، الشعار بالزاوية، وخاتمة فيها بيانات المحل
  python ad.py beats <music.mp3>         ← الإيقاع (bpm وأوقات الضربات)
بعدها: nv.py overlays ← nv.py preview ← capcut / resolve / preview --full  (نفس باقي البلقن)"""
import json, os, sys, subprocess, argparse
import numpy as np
from pathlib import Path
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass

SIZES = {"9x16": [1080, 1920], "16x9": [1920, 1080], "1x1": [1080, 1080], "4x5": [1080, 1350]}

def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)

def beats(f):
    """فترة الضربة + أول ضربة قوية (من تدفق الطيف)"""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "22050", "-f", "f32le", "-"], capture_output=True).stdout
    y = np.frombuffer(raw, np.float32); sr, hop = 22050, 512; n = len(y) // hop; fr = y[:n * hop].reshape(n, hop)
    S = np.abs(np.fft.rfft(fr * np.hanning(hop), axis=1)); fl = np.r_[0, np.maximum(0, np.diff(np.log1p(S), axis=0)).sum(1)]; t = np.arange(n) * hop / sr
    a = np.correlate(fl - fl.mean(), fl - fl.mean(), "full")[n - 1:]; lags = np.arange(len(a)) * hop / sr; sel = (lags > .3) & (lags < 1.0)
    P = float(lags[sel][np.argmax(a[sel])])
    # الطور: أي إزاحة تجمع أكبر تدفق على الشبكة
    best, ph = -1, 0.0
    for o in np.arange(0, P, 0.01):
        idx = ((np.arange(o, t[-1], P)) * sr / hop).astype(int); sc = fl[idx[idx < n]].sum()
        if sc > best: best, ph = sc, float(o)
    return P, ph, t[-1]

def best_windows(f, seg, n):
    """أوضح وأكثر حركة n مقاطع بطول seg داخل اللقطة، بدون تداخل، بترتيبها الزمني"""
    d = dur(f); step = .25
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", f"fps={1 / step},scale=96:54,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8); m = len(fr) // (96 * 54); w = max(1, int(round(seg / step)))
    if m < w + 1: return [max(0.0, (d - seg) / 2)] * n
    fr = fr[:m * 96 * 54].reshape(m, 54, 96).astype(np.float32)
    shp = np.array([np.abs(np.diff(x, axis=1)).mean() for x in fr]); mot = np.r_[0, np.abs(np.diff(fr, axis=0)).mean((1, 2))]
    sc = shp / (shp.max() + 1e-6) + .6 * mot / (mot.max() + 1e-6)
    cand = sorted(range(0, m - w), key=lambda k: -sc[k:k + w].mean()); taken, out = np.zeros(m, bool), []
    for k in cand:
        if len(out) >= n: break
        if not taken[k:k + w].any() and k * step + seg < d - .1: taken[k:k + w] = True; out.append(round(k * step + .05, 2))
    while len(out) < n: out.append(out[len(out) % max(1, len(out))] if out else 0.0)   # المصدر قصير ← يعيد أحسن المقاطع
    return sorted(out[:n]) if len(set(out)) == len(out) else out[:n]

def plan(a):
    info = json.load(open(a.info, encoding="utf-8")); W, H = SIZES[a.size]; L = float(a.len); wd = Path(a.work).resolve(); wd.mkdir(parents=True, exist_ok=True)
    P_, ph, mlen = beats(a.music); step = P_ * (2 if P_ >= .4 else 4)          # قصة كل ضربتين (أو أربع لو سريعة)
    while step < .7: step *= 2
    print(f"🎵 {60 / P_:.0f} bpm · قصة كل {step:.2f}ث · أول ضربة {ph:.2f}ث")
    end_d = 3.5 if info.get("store") or info.get("logo") else 0
    srcs = {f"C{i + 1}": str(Path(c).resolve()) for i, c in enumerate(a.clips)}; srcs["MUSIC"] = str(Path(a.music).resolve())
    # اللقطات على شبكة الإيقاع (أول لقطة تبدأ عند أول ضربة عشان الهوك ينزل مع الضربة)
    cuts = [0.0] + [round(ph + k * step, 3) for k in range(1, 200) if ph + k * step < L - .5] + [L]
    keys = list(srcs)[:-1]; clips = []; segs = list(zip(cuts, cuts[1:]))
    need = {k: [i for i in range(len(segs)) if keys[i % len(keys)] == k] for k in keys}
    wins = {k: best_windows(srcs[k], max(segs[i][1] - segs[i][0] for i in ix) * 1.0, len(ix)) for k, ix in need.items() if ix}
    for i, (s_, e) in enumerate(segs):
        k = keys[i % len(keys)]; d = e - s_; sp = 1.0 if i else .8                    # الهوك أبطأ شوي
        st = wins[k][need[k].index(i)]; z = [[0, 1.18], [.25, 1.0], [1, 1.04]] if i == 0 else ([1.0, 1.08] if i % 2 else [1.1, 1.02])
        clips.append({"file": k, "dur": round(d, 3), "src": st, "speed": sp, "zoom": z})
    ov, au = [], [{"group": "موسيقى", "file": "MUSIC", "at": 0, "src": float(a.music_from), "vol": .9, "fade": [0.05, 1.2], "dur": L}]
    ends = L - end_d; want = []                                                         # العناصر ورا بعض بدون تداخل، كل واحد يبدأ على قصة
    if info.get("hook"): want.append(("hook", 2.6))
    if info.get("product"): want.append(("product", 3.0))
    if info.get("features"): want.append(("features", 1.3 + .5 * len(info["features"][:4])))
    if info.get("price"): want.append(("price", 2.4))
    if info.get("cta"): want.append(("cta", 2.0))
    k_ = min(1.0, (ends - .15) / max(.1, sum(d for _, d in want))); slot, t_ = {}, .15
    for nm, d in want:
        d = round(max(1.5, d * k_), 2); t_ = min(t_, ends - d)
        nx = [c for c in cuts if t_ - .05 <= c <= t_ + .35 and c + d <= ends + .01]     # يلقط القصة لو قريبة، وإلا يبدأ مباشرة
        st = nx[0] if nx and nm != "hook" else t_; slot[nm] = (round(st, 3), d); t_ = st + d
    if "hook" in slot:
        h = info["hook"] if isinstance(info["hook"], list) else [info["hook"], ""]
        ov.append({"type": "hook", "at": slot["hook"][0], "dur": slot["hook"][1], "title1": h[0], "title2": h[1], "y": .16 if H > W else .14})
    if "product" in slot:
        ov.append({"type": "product", "at": slot["product"][0], "dur": slot["product"][1], "image": str(Path(info["product"]).resolve()), "name": info.get("product_name", ""), "y": .45 if H > W else .5, "h": .36 if H > W else .62})
    if "features" in slot:
        ov.append({"type": "features", "at": slot["features"][0], "dur": slot["features"][1], "items": info["features"][:4], "y": .32 if H > W else .3, "gap": .4})
    if "price" in slot:
        p = info["price"]; ov.append({"type": "price", "at": slot["price"][0], "dur": slot["price"][1], "old": p.get("old"), "now": p.get("now"), "cur": p.get("cur", "ر.س"), "badge": p.get("badge"), "y": .5 if H > W else .55, "x": .5 if H > W else .7, "size": 1.35 if H > W else 1.1})
    if "cta" in slot: ov.append({"type": "cta", "at": slot["cta"][0], "dur": slot["cta"][1], "text": info["cta"], "sub": info.get("cta_sub"), "y": .74 if H > W else .8})
    for c in cuts[3:-1:4]:                                                               # وميض على كل رابع قصة
        if c < L - end_d - .5: ov.append({"type": "flash", "at": round(c - .2, 3), "dur": .4, "peak": .7})
    if info.get("logo"): ov.insert(0, {"type": "logo", "at": 0, "dur": round(L - end_d, 3), "logo": str(Path(info["logo"]).resolve()), "corner": info.get("logo_corner", "tr")})
    if end_d:
        rows = [[e, info[k]] for e, k in (("📍", "location"), ("📞", "phone"), ("🕒", "hours"), ("📱", "handle")) if info.get(k)]
        ov.append({"type": "endcard", "at": round(L - end_d, 3), "dur": end_d, "store": info.get("store", ""), "logo": str(Path(info["logo"]).resolve()) if info.get("logo") else None, "rows": rows, "cta": info.get("end_cta", info.get("cta"))})
    P = {"name": info.get("name", "إعلان " + info.get("store", "")), "capcut": a.capcut or ("إعلان - " + info.get("store", "")), "size": [W, H], "fps": 30, "work": ".", "total": L,
         "sources": srcs, "clips": clips, "overlays": ov, "audio": au}
    if info.get("theme"): P["theme"] = info["theme"]
    out = wd / "plan.json"; json.dump(P, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"✓ {out} · {len(clips)} لقطة · {len(ov)} عنصر · {L:.0f}ث {a.size}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="c")
    p = sp.add_parser("plan"); p.add_argument("work"); p.add_argument("--info", required=True); p.add_argument("--clips", nargs="+", required=True); p.add_argument("--music", required=True)
    p.add_argument("--music-from", default=0.0, type=float); p.add_argument("--len", default=15); p.add_argument("--size", default="9x16", choices=list(SIZES)); p.add_argument("--capcut")
    b = sp.add_parser("beats"); b.add_argument("music")
    a = ap.parse_args()
    if a.c == "plan": plan(a)
    elif a.c == "beats": P_, ph, m = beats(a.music); print(f"{60 / P_:.1f} bpm · ضربة كل {P_:.3f}ث · أول {ph:.2f}ث · المدة {m:.1f}ث")
    else: print(__doc__)
