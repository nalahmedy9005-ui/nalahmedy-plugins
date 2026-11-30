# Fusion tutorial engine: screen in a stage, mission rail, tool card, new captions. One chapter = one segment.
import json, os, re, subprocess, sys
import cv2, numpy as np
ROOT = __import__('os').environ.get('NV_EDIT_DIR','.')
REC = ROOT + '/rec/'
OV = ROOT + '/post/ov/'
SEG = ROOT + '/post/seg/'
VO = ROOT + '/post/vo/'
AL = ROOT + '/post/align/'
RENDER = ROOT + '/render/'
SFXD = __import__('os').environ.get('NV_SFX_DIR','sfx/')
FPS = 30; W, H = 3840, 2160
SW, SH, SX, SY = 3302, 1858, 269, 52
K = 3840 / 1456.0
ORANGE = (87, 119, 217); CREAM = (225, 236, 241)
SFX = {'zin': (SFXD + 'Swoosh & Whoosh/Swoosh - Tiny Whoosh.wav', -15), 'zout': (SFXD + 'Swoosh & Whoosh/Swoosh - Quick Low Whoosh.wav', -18),
       'click': (SFXD + 'Mouse/Mouse Click.wav', -11), 'bell': (SFXD + 'Notifications/Notification Bell.wav', -14), 'pop': (SFXD + 'Notifications/Pop High.wav', -12),
       'whip': (SFXD + 'Swoosh & Whoosh/Whip Swoosh.wav', -17)}
AR = str.maketrans('أإآٱىة', 'اااايه')
def norm(s): return re.sub(r'[^\w]', '', re.sub(r'[\u064B-\u0652\u0640]', '', s.translate(AR)).lower())
def ease(p): p = min(max(p, 0.0), 1.0); return p * p * (3 - 2 * p)
capidx = json.load(open(OV + 'capidx.json', encoding='utf8')); capbox = json.load(open(OV + 'capbox.json', encoding='utf8'))
_img = {}
def png(name):
    if name not in _img:
        a = cv2.imread(OV + name + '.png', cv2.IMREAD_UNCHANGED)
        if a.shape[2] == 3: a = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)])
        _img[name] = (a[..., :3].astype(np.float32), a[..., 3:].astype(np.float32) / 255)
    return _img[name]
def blit(img, name, x, y, alpha=1.0):
    c, a = png(name); h, w = c.shape[:2]; x, y = int(x), int(y)
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0: return
    cc = c[y0 - y:y1 - y, x0 - x:x1 - x]; aa = a[y0 - y:y1 - y, x0 - x:x1 - x] * alpha
    roi = img[y0:y1, x0:x1].astype(np.float32)
    img[y0:y1, x0:x1] = (roi * (1 - aa) + cc * aa).astype(np.uint8)
_fr = {}
def frame(src, t):
    key = (src, round(t, 2))
    if key not in _fr:
        if len(_fr) > 60: _fr.clear()
        p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', REC + src + '.ts', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True)
        h = len(p.stdout) // (3840 * 3)
        if h < 2160: raise RuntimeError(f'no frame {src} {t}')
        _fr[key] = np.frombuffer(p.stdout, np.uint8).reshape(h, 3840, 3)[:2160].copy()
    return _fr[key]
class Stream:
    """Reads a clip frame by frame at FPS through ffmpeg (for rendered shots)."""
    def __init__(s, path, f0, fps_src, rate, size=None):
        s.w, s.h = size or (W, H)
        ss = f0 / fps_src
        vf = f'setpts=PTS/{rate},fps={FPS},scale={s.w}:{s.h}'
        s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{ss:.3f}', '-i', path, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
        s.last = None
    def read(s):
        d = s.p.stdout.read(s.w * s.h * 3)
        if len(d) == s.w * s.h * 3: s.last = np.frombuffer(d, np.uint8).reshape(s.h, s.w, 3)
        return s.last
    def close(s):
        try: s.p.kill()
        except Exception: pass
def _cursor(sc=1.9):
    from PIL import Image, ImageDraw
    pts = [(0, 0), (0, 34), (9, 26), (15, 40), (21, 37), (15, 24), (27, 24)]; S = 4
    im = Image.new('RGBA', (int(40 * sc * S), int(50 * sc * S))); d = ImageDraw.Draw(im)
    d.polygon([((x + 4) * sc * S, (y + 3) * sc * S) for x, y in pts], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=int(2 * sc * S))
    im = im.resize((int(40 * sc), int(50 * sc)), Image.LANCZOS)
    a = np.array(im).astype(np.float32); return a[..., [2, 1, 0]], a[..., 3:] / 255
CUR_C, CUR_A = _cursor()
def rrect(img, x, y, w, h, r, col):
    pts = []; x, y, w, h = float(x), float(y), float(w), float(h)
    for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        for a in range(a0, a0 + 91, 15):
            pts.append((cx + r * np.cos(np.radians(a)), cy + r * np.sin(np.radians(a))))
    cv2.fillPoly(img, [np.array(pts, np.int32)], col, cv2.LINE_AA)
BG = None
def base_canvas(stage):
    c = np.zeros((H, W, 3), np.uint8); c[:] = (20, 20, 20)
    return c
class Ch:
    def __init__(s, name, stage=None, tail=0.0):
        a = json.load(open(AL + name + '.json', encoding='utf8'))
        s.name, s.head, s.tail0 = name, a['head'], a['tail']
        s.ws = [{'n': w['n'], 's': w['s'] - s.head, 'e': w['e'] - s.head} for w in a['words']]
        s.dur = s.tail0 - s.head + tail
        s.p = 0; s.stage = stage
        s.caps = capidx[name]
        s.shots, s.cams, s.boxes, s.mice, s.clicks, s.pops, s.sfx, s.fulls, s.plays, s.runs, s.tools, s.subs, s.ends = [], [], [], [], [], [], [], [], [], [], [], [], []
        s.m0 = (700, 620); s.cam0 = (728, 409.5, 1.0)
    def T(s, key, off=0.0):
        k = norm(key)
        for i in range(s.p, len(s.ws)):
            if k in s.ws[i]['n']:
                s.p = i + 1; return s.ws[i]['s'] + off
        raise KeyError((s.name, key))
    def shot(s, t, src, st): s.shots.append((t, src, st))
    def run(s, a, b, src, s0, s1):
        s.runs.append((a, b, src, s0, s1))
    def cam(s, t, x=728, y=409.5, z=1.0):
        s.cams.append((t, x, y, z)); s.sfx.append(('zin' if z > 1.01 else 'zout', t))
    def out(s, t): s.cam(t)
    def box(s, a, b, x, y, w, h): s.boxes.append((a, b, x, y, w, h))
    def mouse(s, t, x, y): s.mice.append((t, x, y))
    def click(s, t, x, y):
        s.mouse(t - 0.5, x, y); s.clicks.append((t, x, y)); s.sfx.append(('click', t))
    def pop(s, a, b, src, st, x, y, w, h): s.pops.append((a, b, src, st, (x, y, w, h)))
    def play(s, a, b, clip, f0, f1, rect=(610, 92, 605, 340), rate=None):
        rate = rate or ((f1 - f0) / 23.976) / max(b - a, 0.1)
        s.plays.append((a, b, clip, f0, f1, rect, rate))
    def full(s, a, b, clip, f0=30):
        s.fulls.append((a, b, clip, f0))
    def tool(s, a, b, id, slot=0): s.tools.append((a, b, id, slot)); s.sfx.append(('pop', a))
    def sub(s, a, kind='bar'):
        s.subs.append((a, kind)); s.sfx += [('pop', a + 0.1), ('click', a + 1.2), ('bell', a + 2.3)]
    def _cam(s, t):
        cur = s.cam0
        for c in s.cams:
            if c[0] > t: break
            p = ease((t - c[0]) / 0.5); cur = tuple(cur[i] + (c[i + 1] - cur[i]) * p for i in range(3))
        return cur
    def _mouse(s, t):
        x, y = s.m0
        for a, mx, my in s.mice:
            if a > t: break
            p = ease((t - a) / 0.45); x, y = x + (mx - x) * p, y + (my - y) * p
        return x, y
    def draw_caption(s, img, t, full=False):
        pg = None
        for c in s.caps:
            if c['words'][0]['s'] - s.head - 0.15 <= t: pg = c
            else: break
        if pg is None: return
        y0 = 1920
        words = pg['words']; bx = capbox[pg['id']]
        if t > words[-1]['e'] - s.head + 0.7: return
        cur = 0
        for i, w in enumerate(words):
            if w['s'] - s.head <= t: cur = i
        if full: img[y0 - 30:H - 8] = (img[y0 - 30:H - 8].astype(np.float32) * 0.4).astype(np.uint8)
        b = next((r for r in bx if r[0] == cur), bx[0])
        prev = next((r for r in bx if r[0] == max(cur - 1, 0)), b)
        p = ease((t - (words[cur]['s'] - s.head)) / 0.12)
        x = prev[1] + (b[1] - prev[1]) * p; w = prev[3] + (b[3] - prev[3]) * p
        rrect(img, SX + x - 4, y0 + b[2] + 8, w + 8, b[4] - 16, 34, ORANGE)
        blit(img, 'cap_' + pg['id'], SX, y0)
    def build(s):
        s.shots.sort(key=lambda a: a[0]); s.cams.sort(key=lambda a: a[0]); s.mice.sort(key=lambda a: a[0])
        s.plays.sort(key=lambda a: a[0]); s.fulls.sort(key=lambda a: a[0])
        out = SEG + s.name + '.mp4'
        N = int(round(s.dur * FPS))
        pipe = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'hevc_nvenc', '-preset', 'p5', '-cq', '20', '-pix_fmt', 'yuv420p', '-tag:v', 'hvc1', out], stdin=subprocess.PIPE)
        streams = {}
        sk = None; stage = None
        rail = None
        if s.stage is not None:
            rail = base_canvas(None); blit(rail, f'rail_{s.stage}', 0, SY)
        run_img = None; run_stream = None; run_id = None
        for fi in range(N):
            t = fi / FPS
            fu = next((x for x in s.fulls if x[0] <= t < x[1]), None)
            if fu:
                key = ('f', fu[0])
                if key not in streams: streams[key] = Stream(RENDER + fu[2], fu[3], 23.976, 1.0)
                img = streams[key].read().copy()
                s.draw_caption(img, t, full=True)
                pipe.stdin.write(img.tobytes()); continue
            if s.ends and t >= s.ends[0]:
                end = 'end1' if t >= s.ends[0] + 1.6 else 'end0'
                img = np.zeros((H, W, 3), np.uint8); blit(img, end, 0, 0); s.draw_caption(img, t, full=True); pipe.stdin.write(img.tobytes()); continue
            # stage image at full resolution
            cur = s.shots[0]
            for x in s.shots:
                if x[0] <= t: cur = x
                else: break
            r = next((x for x in s.runs if x[0] <= t < x[1]), None)
            base = None
            if r:
                if run_id != r[0]:
                    if run_stream: run_stream.close()
                    rate = (r[4] - r[3]) / max(r[1] - r[0], 0.1)
                    run_stream = Stream(REC + r[2] + '.ts', r[3] * 30, 30, rate); run_id = r[0]
                base = run_stream.read().copy()
            else:
                base = frame(cur[1], cur[2]).copy()
            pl = next((x for x in s.plays if x[0] <= t < x[1]), None)
            for a, b, src, st, (x, y, w, h) in s.pops:
                if a <= t < b:
                    pf = frame(src, st); X, Y, W2, H2 = [int(v * K) for v in (x, y, w, h)]
                    base[Y:Y + H2, X:X + W2] = pf[Y:Y + H2, X:X + W2]
            if pl:
                key = ('p', pl[0])
                X, Y, W2, H2 = [int(v * K) for v in pl[5]]
                if key not in streams: streams[key] = Stream(RENDER + pl[2], pl[3], 23.976, pl[6], (W2, H2))
                base[Y:Y + H2, X:X + W2] = streams[key].read()
            for a, b, x, y, w, h in s.boxes:
                if a <= t < b:
                    al = min(1.0, (t - a) / 0.15)
                    ov = base.copy(); cv2.rectangle(ov, (int(x * K), int(y * K)), (int((x + w) * K), int((y + h) * K)), ORANGE, 8, cv2.LINE_AA)
                    base = cv2.addWeighted(ov, al, base, 1 - al, 0)
            cx, cy, z = s._cam(t)
            vw, vh = 1456 / z, 819 / z
            x0 = min(max(cx - vw / 2, 0), 1456 - vw); y0 = min(max(cy - vh / 2, 0), 819 - vh)
            sc = SW / 3840.0
            M = np.float32([[z * sc, 0, -x0 * K * z * sc], [0, z * sc, -y0 * K * z * sc]])
            st = cv2.warpAffine(base, M, (SW, SH), flags=cv2.INTER_AREA if z <= 1.01 else cv2.INTER_LINEAR)
            img = rail.copy() if rail is not None else base_canvas(None)
            img[SY:SY + SH, SX:SX + SW] = st
            cv2.rectangle(img, (SX - 3, SY - 3), (SX + SW + 3, SY + SH + 3), (60, 60, 62), 4, cv2.LINE_AA)
            mx, my = s._mouse(t)
            px, py = int((mx - x0) * K * z * sc) + SX, int((my - y0) * K * z * sc) + SY
            for ct, ax, ay in s.clicks:
                d = t - ct
                if 0 <= d < 0.45:
                    ov = img.copy(); cv2.circle(ov, (int((ax - x0) * K * z * sc) + SX, int((ay - y0) * K * z * sc) + SY), int(24 + 80 * d / 0.45), ORANGE, 6, cv2.LINE_AA)
                    img = cv2.addWeighted(ov, 1 - d / 0.45, img, d / 0.45, 0)
            ch, cw = CUR_C.shape[:2]
            if 0 <= px and 0 <= py and px + cw < W and py + ch < H:
                roi = img[py:py + ch, px:px + cw].astype(np.float32)
                img[py:py + ch, px:px + cw] = (roi * (1 - CUR_A) + CUR_C * CUR_A).astype(np.uint8)
            for a, b, id, slot in s.tools:
                if a <= t < b: blit(img, 'tool_' + id, 3571, 200 + 300 * slot, min(1.0, min(t - a, b - t) / 0.18))
            for a, kind in s.subs:
                d = t - a
                if 0 <= d < 4.4:
                    fade = min(1.0, min(d, 4.4 - d) / 0.25)
                    if kind == 'bar':
                        name = 'sub2' if d > 2.3 else 'sub1' if d > 1.2 else 'sub0'
                        blit(img, name, SX + (SW - 1460) // 2, SY + SH - 280, fade)
                    elif kind == 'like':
                        name = 'like1' if d > 1.4 else 'like0'
                        blit(img, name, SX + (SW - 900) // 2, SY + 60, fade)
                    else:
                        name = 'vcard1' if d > 1.6 else 'vcard0'
                        blit(img, name, 3571, 820, fade)
            s.draw_caption(img, t)
            pipe.stdin.write(img.tobytes())
        pipe.stdin.close(); pipe.wait()
        for v in streams.values(): v.close()
        if run_stream: run_stream.close()
        s.mix()
        json.dump({'name': s.name, 'dur': s.dur}, open(SEG + s.name + '.json', 'w'))
        print(s.name, round(s.dur, 1), flush=True)
    def mix(s):
        ins = ['-i', VO + s.name + '.mp3']; fc = [f'[0:a]aresample=48000,aformat=channel_layouts=stereo,atrim={s.head:.3f}:{s.tail0:.3f},asetpts=PTS-STARTPTS[v]']; lab = ['[v]']; k = 1
        for kind, t in sorted(s.sfx, key=lambda a: a[1]):
            if t < 0 or t >= s.dur: continue
            f, g = SFX[kind]; ins += ['-i', f]; d = max(0, int(t * 1000))
            fc.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g}dB,adelay={d}|{d}[e{k}]'); lab.append(f'[e{k}]'); k += 1
        fc.append(''.join(lab) + f'amix=inputs={len(lab)}:normalize=0:dropout_transition=0,apad,atrim=0:{s.dur:.3f}[m]')
        r = subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[m]', '-c:a', 'pcm_s16le', SEG + s.name + '.wav'], capture_output=True, text=True)
        if r.returncode: raise RuntimeError(r.stderr[-600:])
