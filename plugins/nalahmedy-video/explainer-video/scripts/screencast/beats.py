# Beat engine: every visual action is pinned to the spoken word that describes it.
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from nv_env import h264
# A beat = (word, source, lo, hi, roi, target, zoom, ...). The source plays so that its event frame lands on the word;
# the camera eases to the target and STAYS there until the next beat (pans if the next beat is on the same shot,
# cuts if it is another shot). Popup menus that the window capture cannot see are composited from real screenshots.
import json, os, re, subprocess
import numpy as np
K = 3840 / 1456
VO_OFF = 0.15
CACHE = 'detect_cache.json'
_cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}

AR = str.maketrans('أإآٱىة', 'اااايه')
def norm(s):
    s = re.sub(r'[ً-ْـ]', '', s).translate(AR).lower()
    return re.sub(r'[^\w+]', '', s)

def word_time(words, key, after_idx):
    k = norm(key)
    for i in range(after_idx, len(words)):
        if k in norm(words[i]['w']): return words[i]['s'], i
    raise KeyError(f'word {key!r} not found after {after_idx}: {[w["w"] for w in words[after_idx:]]}')

def detect(src, lo, hi, x, y, box=70):
    """time of the biggest visual change near (x, y) between lo and hi (source seconds)."""
    key = f'{os.path.basename(src)}|{lo}|{hi}|{x}|{y}|{box}'
    if key in _cache: return _cache[key]
    W, H = 3840, 2160
    b = int(box * K); cx, cy = int(x * K), int(y * K)
    x0, y0 = max(0, min(W - 2 * b, cx - b)), max(0, min(H - 2 * b, cy - b))
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{lo:.3f}', '-t', f'{hi - lo:.3f}', '-i', src, '-vf',
                        f'fps=15,scale=3840:2160,crop={2 * b}:{2 * b}:{x0}:{y0},scale=48:48,format=gray', '-f', 'rawvideo', '-'],
                       capture_output=True)
    a = np.frombuffer(p.stdout, np.uint8).reshape(-1, 48, 48).astype(np.int16)
    d = np.abs(np.diff(a, axis=0)).mean(axis=(1, 2)) if len(a) > 4 else None
    if d is not None: d[:3] = 0
    t = lo if d is None else lo + (int(d.argmax()) + 1) / 15
    _cache[key] = round(t, 3); json.dump(_cache, open(CACHE, 'w'))
    return _cache[key]

def to_out(roi, x, y):
    rx, ry, rw, _ = roi if roi else (0, 0, 1456, 819)
    return (x - rx) / rw * 3840, (y - ry) / (rw * 9 / 16) * 2160

def view_x0(cx, z): return min(max(cx - 3840 / z / 2, 0), 3840 - 3840 / z)
def view_y0(cy, z): return min(max(cy - 2160 / z / 2, 0), 2160 - 2160 / z)

def plan(beats, words, D):
    """resolve beat timing + camera states. Returns list of dicts with output/source windows."""
    out, wi = [], 0
    for bt in beats:
        if bt.get('w'):
            s, wi = word_time(words, bt['w'], wi); wi += 1
            oe = s + VO_OFF + bt.get('shift', 0)
        else:
            oe = bt.get('at', 0.0)
        ev = bt.get('ev', 'auto' if bt.get('t') and bt.get('click', True) else None)
        if ev == 'auto':
            te = detect(bt['src'], bt['lo'], bt['hi'], *bt['t'])
            if bt.get('t') and bt.get('click', True): te -= 0.7    # show the control (and its open menu) before it is clicked
        elif ev == 'same': te = out[-1]['te'] + 0.3
        elif ev is None: te = bt['lo']
        else: te = ev
        out.append({**bt, 'oe': oe, 'te': te})
    for i, b in enumerate(out):
        lead = b.get('lead', 1.25)    # the camera is already there about a second before the word
        b['o0'] = 0.0 if i == 0 else max(out[i - 1]['oe'] + 0.2, b['oe'] - lead)
    for i, b in enumerate(out):
        b['o1'] = out[i + 1]['o0'] if i + 1 < len(out) else D
        b['oe'] = min(max(b['oe'], b['o0']), b['o1'] - 0.1)
    prev = None
    for b in out:
        same = prev is not None and prev['src'] == b['src'] and prev['roi'] == b['roi']
        s0 = prev['s1'] if same else (1920, 1080, 1.0)
        if b.get('t'):
            tx, ty = to_out(b['roi'], *b['t']); s1 = (tx, ty, b.get('z', 1.8))
            if s1[2] == 1.0: s1 = (1920, 1080, 1.0)
        else:
            s1 = s0 if same else (1920, 1080, 1.0)
        if b.get('full'): s1 = (1920, 1080, 1.0)
        b['s0'], b['s1'] = s0, s1
        b['moves'] = abs(s1[2] - s0[2]) > 0.15 or ((s1[0] - s0[0]) ** 2 + (s1[1] - s0[1]) ** 2) ** 0.5 > 200
        z = s1[2]; b['ring_xy'] = None
        if b.get('t') and b.get('click', True) or b.get('ring'):
            tx, ty = to_out(b['roi'], *b.get('bc', b['t']))
            b['ring_xy'] = ((tx - view_x0(s1[0], z)) * z, (ty - view_y0(s1[1], z)) * z)
            bw, bh = b.get('box', (76, 20)); u = 3840 / (b['roi'][2] if b['roi'] else 1456) * z
            b['rect'] = (int(bw * u), int(bh * u))
        prev = b
    return out

def rect_png(w, h):
    """selection box: clear of the control it marks, orange with a dark edge so it reads on any background."""
    from PIL import Image, ImageDraw
    p = f'ov/rc_{w}_{h}.png'
    if not os.path.exists(p):
        P = 34; im = Image.new('RGBA', (w + 2 * P, h + 2 * P)); d = ImageDraw.Draw(im); R = min(18, h // 3 + 4)
        d.rounded_rectangle([P - 15, P - 15, w + P + 14, h + P + 14], R + 8, outline=(20, 20, 20, 210), width=18)
        d.rounded_rectangle([P - 10, P - 10, w + P + 9, h + P + 9], R + 4, outline=(217, 119, 87, 255), width=9)
        im.save(p)
    return p, P if False else 34

def crop(roi):
    if roi is None: return 'scale=3840:2160:flags=lanczos'
    x, y, w, _ = roi
    cw, ch = int(w * K) // 2 * 2, int(w * K * 9 / 16) // 2 * 2
    return f'scale=3840:2160,crop={cw}:{ch}:{int(x * K)}:{int(y * K)},scale=3840:2160:flags=lanczos'

def lerp_expr(a, b, T):
    """smoothstep from a to b over [0, T] seconds of beat-local time (zoompan 'on' frames)."""
    if abs(a - b) < 1e-3 or T <= 0: return f'{b:.3f}'
    p = f'min(max(on/30/{T:.3f},0),1)'
    return f'({a:.3f}+({b - a:.3f})*({p})*({p})*(3-2*({p})))'

def render_beat(b, out, pops_dir='pop/'):
    dur = b['o1'] - b['o0']
    pre = b['oe'] - b['o0']; post = b['o1'] - b['oe']
    lo_lim = b.get('min', max(0.0, b['lo'] - 1.5)); hi_lim = b.get('max', b['hi'] + 2.5)
    s_start = b['te'] - pre; hold_a = 0.0
    if s_start < lo_lim: hold_a = lo_lim - s_start; s_start = lo_lim
    s_end = min(b['te'] + post, hi_lim)
    length = max(0.05, s_end - s_start)
    ins = ['-ss', f'{s_start:.3f}', '-t', f'{length:.3f}', '-i', b['src']]
    n = 1; head = '[0:v]fps=30,'
    if b.get('patch'):   # hides the Claude panel with the same corner from a frame where the panel is gone
        ins += ['-loop', '1', '-i', b['patch']]; n = 2
        head = f"[0:v]fps=30,scale=3840:2160[pb];[1:v]fps=30[pp];[pb][pp]overlay={int(1140 * K)}:0:shortest=1,"
    if b.get('hide'): head += f"drawbox=x={int(640 * K)}:y={int(660 * K)}:w={int(180 * K)}:h={int(90 * K)}:color=0x1f1f24:t=fill,"
    fc = [f'{head}{crop(b["roi"])},setpts=PTS-STARTPTS,tpad=start_duration={hold_a:.3f}:start_mode=clone,'
          f'tpad=stop_mode=clone:stop_duration={dur:.3f},trim=duration={dur:.3f},setsar=1[v0]']
    cur = 'v0'
    for img, rx, ry, rw, rh in b.get('pop', []):
        px, py = to_out(b['roi'], rx, ry); pw = rw / (b['roi'][2] if b['roi'] else 1456) * 3840
        ins += ['-loop', '1', '-t', f'{dur:.3f}', '-i', pops_dir + img]
        fc.append(f'[{n}:v]scale={int(pw)}:-1[pp{n}]')
        fc.append(f"[{cur}][pp{n}]overlay={px:.0f}:{py:.0f}:enable='gte(t,{max(0, pre - 0.05):.2f})'[pv{n}]"); cur = f'pv{n}'; n += 1
    (x0_, y0_, z0), (x1_, y1_, z1) = b['s0'], b['s1']
    T = min(0.4, max(0.25, pre - 0.05))
    Z = lerp_expr(z0, z1, T); CX = lerp_expr(x0_, x1_, T); CY = lerp_expr(y0_, y1_, T)
    if not (z0 == 1.0 and z1 == 1.0 and x0_ == x1_ == 1920):
        fc.append(f"[{cur}]zoompan=z='{Z}':x='min(max({CX}-iw/zoom/2,0),iw-iw/zoom)':y='min(max({CY}-ih/zoom/2,0),ih-ih/zoom)'"
                  f":d=1:s=3840x2160:fps=30[zp]"); cur = 'zp'
    if b['ring_xy']:
        rx_, ry_ = b['ring_xy']
        bw, bh = b['rect']; png, P = rect_png(bw, bh)
        ins += ['-loop', '1', '-t', f'{dur:.3f}', '-i', png]
        fc.append(f'[{n}:v]format=rgba,fade=in:st={max(0, min(T, pre - 0.15)):.2f}:d=0.15:alpha=1[rg]')
        r_end = (pre + 0.9) if b.get('click', True) else dur      # a click box leaves with the menu it marks
        fc.append(f"[{cur}][rg]overlay={rx_ - bw / 2 - P:.0f}:{ry_ - bh / 2 - P:.0f}:enable='between(t,{max(0, min(T, pre - 0.15)):.2f},{r_end:.2f})'[rgo]"); cur = 'rgo'; n += 1
    cmd = ['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', f'[{cur}]', '-t', f'{dur:.3f}',
           *h264(19), '-pix_fmt', 'yuv420p', '-r', '30', out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr[-800:])
