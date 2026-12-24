# Renders one 4K segment per VO line: screen pieces fitted to the line, smooth zoom in/out onto the control
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from nv_env import EDIT, h264
from pathlib import Path as _P
import sys as _sys
_sys.path.append(str(_P(__file__).resolve().parents[3] / 'engine'))
import brand as _NVB
TH = _NVB.theme()
# being explained (with a ring on it), callout placed away from the action, cards. Writes events.json for mix.py.
# python build.py [line ids...]   (no ids = all)
import json, os, subprocess, sys
from edl import EDL, HL
os.chdir(EDIT + '/post')
SEC = json.load(open('sections.json', encoding='utf-8'))
VO = {l['id']: l for l in json.load(open('vo/words.json', encoding='utf-8'))['lines']}
ORDER = [l[0] for s in SEC for l in s['lines']]
SEC_END = {s['lines'][-1][0] for s in SEC}
K = 3840 / 1456
OV = 'ov/'
ZM, ZIN = 1.8, 0.5           # zoom factor, zoom in/out duration
os.makedirs('seg', exist_ok=True)

def dur_of(lid):
    e = EDL[lid]; d = VO[lid]['dur'] + (0.6 if lid in SEC_END else 0.3)
    src = sum(p[2] - p[1] for p in e['p'])
    d = max(d, e.get('minvis', 0), src / e.get('maxspeed', 2.6) if src else 0)
    if lid == 'h4': d = max(d, 3.6)
    return round(d, 3)

def crop(roi):
    if roi is None: return 'scale=3840:2160:flags=lanczos'
    x, y, w, h = roi
    cw, ch = int(w * K) // 2 * 2, int(w * K * 9 / 16) // 2 * 2
    return f'scale=3840:2160,crop={cw}:{ch}:{int(x * K)}:{int(y * K)},scale=3840:2160:flags=lanczos'

def to_screen(roi, x, y):
    rx, ry, rw, _ = roi if roi else (0, 0, 1456, 819)
    return (x - rx) / rw * 3840, (y - ry) / (rw * 9 / 16) * 2160

def plan(lid):
    """piece timing + zoom/ring events for a line (shared by build and mix)."""
    e = EDL[lid]; D = dur_of(lid); pieces = e['p']
    total = sum(p[2] - p[1] for p in pieces)
    speed = max(1.0, total / D) if total else 1
    out, acc = [], 0.0
    for i, (src, t0, t1, roi) in enumerate(pieces):
        pd = (t1 - t0) / speed
        z = None
        if i in HL.get(lid, {}):
            sx, sy = to_screen(roi, *HL[lid][i])
            if 0 < sx < 3840 and 0 < sy < 2160:
                if pd >= 1.7:
                    A, B = 0.12, pd - 0.12
                    w, h = 3840 / ZM, 2160 / ZM
                    x0 = min(max(sx - w / 2, 0), 3840 - w); y0 = min(max(sy - h / 2, 0), 2160 - h)
                    z = {'sx': sx, 'sy': sy, 'A': A, 'B': B, 'x0': x0, 'y0': y0,
                         'rx': (sx - x0) * ZM, 'ry': (sy - y0) * ZM, 'zin': acc + A, 'zout': acc + B - ZIN,
                         'ring': (acc + A + ZIN, acc + B - ZIN)}
                else:
                    z = {'rx': sx, 'ry': sy, 'ring': (acc + 0.1, acc + max(pd, 1.2)), 'static': True}
        out.append({'pd': pd, 'z': z}); acc += pd
    return D, speed, out

def build(lid):
    e = EDL[lid]; D, speed, P = plan(lid); out = f'seg/{lid}.mp4'
    ins, fc, labels = [], [], []
    pieces = e['p']
    for i, (src, t0, t1, roi) in enumerate(pieces):
        ins += ['-ss', f'{t0:.3f}', '-t', f'{t1 - t0:.3f}', '-i', src]
        chain = f'[{i}:v]fps=30,{crop(roi)},setpts=(PTS-STARTPTS)/{speed:.4f},setsar=1'
        z = P[i]['z']
        if z and not z.get('static'):
            A, B = z['A'], z['B']; T = 'on/30'
            ein = f'min(max(({T}-{A})/{ZIN},0),1)'; eout = f'min(max(({B}-{T})/{ZIN},0),1)'
            ramp = f'min({ein},{eout})'; s = f'({ramp})*({ramp})*(3-2*({ramp}))'
            Z = f'(1+{ZM - 1}*{s})'
            chain += (f",zoompan=z='{Z}':x='min(max({z['sx']:.1f}-iw/zoom/2,0),iw-iw/zoom)'"
                      f":y='min(max({z['sy']:.1f}-ih/zoom/2,0),ih-ih/zoom)':d=1:s=3840x2160:fps=30")
        fc.append(chain + f'[p{i}]'); labels.append(f'[p{i}]')
    n = len(pieces)
    if n:
        fc.append(f'{"".join(labels)}concat=n={n}:v=1:a=0,tpad=stop_mode=clone:stop_duration={D:.3f},trim=duration={D:.3f},format=yuv420p[base]')
    elif not e.get('char'):
        fc.append(f'color=c=0x{TH["bg"][1:]}:s=3840x2160:r=30:d={D:.3f},format=yuv420p[base]')
    cur = 'base'; idx = n
    if e.get('char'):   # talking character fills the frame; the screen pieces float in a frame on its left
        ins += ['-i', e['char']]
        fc.append(f'[{idx}:v]fps=30,scale=3840:2160:flags=lanczos,setpts=PTS-STARTPTS,tpad=start_duration=0.15:start_mode=clone,'
                  f'tpad=stop_mode=clone:stop_duration={D:.3f},trim=duration={D:.3f},format=yuv420p[cb]'); idx += 1
        if n:
            fc.append('[base]scale=1220:686,pad=1252:718:16:16:color=0x{TH["acc"][1:]}[mb]')
            fc.append("[cb][mb]overlay=60:760:enable='gte(t,0.3)'[nb]"); cur = 'nb'
        else: cur = 'cb'
    def ov(png, a, b, fade=0.25, x=0, y=0):
        nonlocal cur, idx
        ins.extend(['-loop', '1', '-t', f'{D:.3f}', '-i', OV + png + '.png'])
        fc.append(f'[{idx}:v]format=rgba,fade=in:st={a:.2f}:d={fade}:alpha=1,fade=out:st={max(a, b - 0.25):.2f}:d=0.25:alpha=1[o{idx}]')
        fc.append(f"[{cur}][o{idx}]overlay={x:.0f}:{y:.0f}:enable='between(t,{a:.2f},{b:.2f})'[v{idx}]"); cur = f'v{idx}'; idx += 1
    low = False
    for p in P:
        z = p['z']
        if z:
            ov('ring', z['ring'][0], z['ring'][1], 0.2, z['rx'] - 130, z['ry'] - 130)
            low = low or z['ry'] > 1250
    card = e.get('card')
    if card == 'title': ov('title', 0, D + 1, 0.15)
    if card == 'end': ov('end', 0, D + 1, 0.4)
    if card == 'yt':
        fc.append(f"[{cur}]scale=w='if(lt(t,0.6),3840-1440*t/0.6,2400)':h='if(lt(t,0.6),2160-810*t/0.6,1350)':eval=frame[sm]")
        fc.append(f"color=c=0x0f0f0f:s=3840x2160:r=30:d={D:.3f}[bg]")
        fc.append(f"[bg][sm]overlay=x='if(lt(t,0.6),240*t/0.6,240)':y='if(lt(t,0.6),150*t/0.6,150)':shortest=1,format=yuv420p[yb]"); cur = 'yb'
        for png, a, b in (('yt0', 0.0, 2.6), ('yt1', 2.6, 4.2), ('yt2', 4.2, 5.6), ('yt3', 5.6, D + 1)):
            ov(png, a, b, 0.5 if png == 'yt0' else 0.08)
    top = e.get('cotop', low)
    for o in e.get('ov', []):
        if o.startswith('ch'): ov(o, 0.15, min(D, 3.8))
        elif o.startswith('co_'): ov(o + ('_top' if top else ''), 0.35, D + 1)
        else: ov(o, 0.1, D + 1)
    cmd = ['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', f'[{cur}]', '-t', f'{D:.3f}',
           *h264(19), '-pix_fmt', 'yuv420p', '-r', '30', out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    print(lid, D, 'speed', round(speed, 2), 'top' if top else '', 'ERR ' + r.stderr[-500:] if r.returncode else 'ok', flush=True)

if __name__ == '__main__':
    ids = sys.argv[1:] or ORDER
    for lid in ids: build(lid)
    T, ev, t = [], [], 0.0
    for lid in ORDER:
        D, _, P = plan(lid); T.append({'id': lid, 'start': round(t, 3), 'dur': D})
        for p in P:
            z = p['z']
            if z and not z.get('static'): ev += [('zin', t + z['zin']), ('zout', t + z['zout'])]
            if z: ev.append(('ring', t + z['ring'][0]))
        t += D
    json.dump(T, open('timeline.json', 'w'), indent=0); json.dump(ev, open('events.json', 'w'))
    print('total', round(t, 1))
