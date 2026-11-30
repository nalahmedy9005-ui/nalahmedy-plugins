from nv_env import WORK, SRC, native
import os
# gentle cursor-driven zoom inside the screen card. output: zoom.json {item: [(f, Z, cx, cy), ...]} item-relative frames
import numpy as np, glob, json, math, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from tl import E, SHRINK_TL, SHRINK_LEN
W, H, FPS = 3840, 2160, 30
SCR_OFF = 5                      # screen src frame = cam src frame + 5
Z_IN, R_STOP, T_MIN = 1.55, 320, 2.2
IN_L, OUT_L = 15, 10             # frames
def load(s):
    fs = sorted(glob.glob(f'{WORK}/trk/s{s}_*.npz'), key=lambda f: int(f.split('_')[-1][:-4]))
    d = [np.load(f) for f in fs]
    return {k: np.concatenate([x[k] for x in d]) for k in ('t', 'x', 'y', 's', 'g')}
def stops(D):
    t, x, y, ok = D['t'], D['x'].astype(float), D['y'].astype(float), D['s'] > 0.78
    frac = (D['g'] >= 150).reshape(len(t), -1).mean(1)
    out = []; i = 0; N = len(t)
    while i < N:
        if not ok[i]: i += 1; continue
        j = i; cx, cy, n = x[i], y[i], 1; miss = 0
        while j + 1 < N:
            k = j + 1
            if frac[k] > 0.10: break                         # page change ends the stop
            if ok[k]:
                if math.hypot(x[k] - cx, y[k] - cy) > R_STOP: break
                n += 1; cx += (x[k] - cx) / n; cy += (y[k] - cy) / n; miss = 0
            else:
                miss += 1
                if miss > 15: break
            j = k
        if t[j] - t[i] >= T_MIN: out.append((t[i], t[j], cx, cy)); i = j + 1
        else: i += 1
    return out
def ease(u): return u * u * (3 - 2 * u)
res = {}
for e in E:
    if e['mode'] == 'full': continue
    D = load(e['cam'])
    st = stops(D)
    n = e['fout'] - e['fin']
    z = np.ones(n); cx = np.full(n, 0.5); cy = np.full(n, 0.5)
    first = SHRINK_TL + SHRINK_LEN + 30 if e['mode'] == 'intro' else 20
    wins = []
    for a, b, px, py in st:
        fa = int(round(a * FPS)) - SCR_OFF - e['fin']; fb = int(round(b * FPS)) - SCR_OFF - e['fin']
        fa, fb = max(fa, first), min(fb, n - 15)
        if fb - fa < 45: continue
        ww, hh = W / Z_IN, H / Z_IN
        wx = min(max(px, ww / 2), W - ww / 2) / W; wy = min(max(py, hh / 2), H - hh / 2) / H
        wins.append([fa, fb, wx, wy])
    # merge close windows (pan instead of out/in)
    merged = []
    for w in wins:
        if merged and w[0] - merged[-1][1] < 36: merged[-1].append(w)
        else: merged.append([w[0], w[1], w[2], w[3], w])
    for m in merged:
        segs = [x for x in m[4:]]
        fa, fb = segs[0][0], segs[-1][1]
        for f in range(max(0, fa - IN_L), min(n, fb + OUT_L)):
            if f < fa: u = ease((f - (fa - IN_L)) / IN_L)
            elif f > fb: u = ease(1 - (f - fb) / OUT_L)
            else: u = 1.0
            # target centre: current segment (pan 12 frames between segments)
            tx, ty = segs[0][2], segs[0][3]
            for k, sg in enumerate(segs):
                if f >= sg[0] - (12 if k else 0): tx, ty = sg[2], sg[3]
            z[f] = 1 + (Z_IN - 1) * u
            cx[f] = 0.5 + (tx - 0.5) * u; cy[f] = 0.5 + (ty - 0.5) * u
    # smooth pans (moving average 9) where zoomed
    k = np.ones(9) / 9
    cx = np.convolve(np.pad(cx, 4, 'edge'), k, 'valid'); cy = np.convolve(np.pad(cy, 4, 'edge'), k, 'valid')
    # window must stay inside the frame
    half_w = 0.5 / z; half_h = 0.5 / z
    cx = np.clip(cx, half_w, 1 - half_w); cy = np.clip(cy, half_h, 1 - half_h)
    res[e['name']] = [(int(f), round(float(z[f]), 5), round(float(cx[f]), 5), round(float(cy[f]), 5)) for f in range(n)]
    zt = (z > 1.01).mean()
    print(e['name'], 'stops', len(st), 'windows', len(wins), 'zoomed %.0f%%' % (zt * 100))
json.dump(res, open(WORK + '/zoom.json', 'w'))
