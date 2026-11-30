# Builds every line: beat lines (word-synced, sticky zoom) via beats.py, the rest (hook, cards, character) via build.py.
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from nv_env import EDIT, h264
# Writes timeline.json + events.json (move / click) for mix.py.   python build2.py [ids...]
import json, os, subprocess, sys
os.chdir(EDIT + '/post')
import build as OLD
import beats as BT
from edl2 import BEATS, OV, EXTRA, OV_FROM
SEC = json.load(open('sections.json', encoding='utf-8'))
VO = {l['id']: l for l in json.load(open('vo/words.json', encoding='utf-8'))['lines']}
ORDER = [l[0] for s in SEC for l in s['lines']]
SEC_END = {s['lines'][-1][0] for s in SEC}

def dur_beats(lid):
    return round(VO[lid]['dur'] + (0.6 if lid in SEC_END else 0.35) + EXTRA.get(lid, 0), 3)

def plan_line(lid):
    D = dur_beats(lid)
    P = BT.plan(BEATS[lid], VO[lid]['words'], D)
    return D, P

def callout_top(P):
    ys = [b['ring_xy'][1] for b in P if b['ring_xy']] + [b['s1'][1] if b['s1'][2] > 1.05 else 1080 for b in P]
    low = [y for y in ys if y > 1250]; high = [y for y in ys if y < 800]
    if any(b['roi'] in (BT_TL,) for b in P) and not high: return True
    return len(low) > len(high)

BT_TL = (14, 173, 1135, 638)

def build_beats(lid):
    D, P = plan_line(lid)
    parts = []
    for i, b in enumerate(P):
        f = f'seg/{lid}_b{i}.mp4'; BT.render_beat(b, f); parts.append(f)
    with open(f'seg/{lid}_list.txt', 'w') as fh:
        for f in parts: fh.write(f"file '{os.path.basename(f)}'\n")
    ins, fc = [], []
    for i, f in enumerate(parts):   # concat filter: the concat demuxer dropped frames when zoompan and plain beats were mixed
        ins += ['-i', f]; fc.append(f'[{i}:v]fps=30,format=yuv420p,setsar=1,setpts=PTS-STARTPTS[p{i}]')
    fc.append(''.join(f'[p{i}]' for i in range(len(parts))) + f'concat=n={len(parts)}:v=1[v0]'); cur = 'v0'; n = len(parts)
    def low_view(bb):   # timeline / tray fills the lower part of this shot -> keep text at the top
        if bb.get('patch'): return False   # full window shots: the empty tray at the bottom is free
        if bb['s1'][2] > 1.05 and bb.get('t'): return bb['t'][1] > 290   # zoomed on something in the timeline area
        return bb['roi'] != (640, 20, 816, 459)                          # wide shots show the timeline at the bottom
    for o in OV.get(lid, []):
        if o.startswith('ch'):
            spans = [(o, 0.15, min(D, 3.8))]
        else:
            spans = []
            for i, bb in enumerate(P):
                if i < OV_FROM.get(lid, 0): continue
                a = max(0.35, bb['o0']); z = bb['o1'] if i + 1 < len(P) else D + 1
                if z > a: spans.append((o + ('_top' if low_view(bb) else ''), a, z))
        for png, a, z in spans:
            ins += ['-loop', '1', '-t', f'{D:.3f}', '-i', f'ov/{png}.png']
            fade = 0.25 if a <= 0.4 else 0.01
            fc.append(f'[{n}:v]format=rgba,fade=in:st={a:.2f}:d={fade}:alpha=1[o{n}]')
            fc.append(f"[{cur}][o{n}]overlay=0:0:enable='between(t,{a:.2f},{z:.2f})'[v{n}]"); cur = f'v{n}'; n += 1
    top = None
    cmd = ['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', f'[{cur}]', '-t', f'{D:.3f}',
           *h264(19), '-pix_fmt', 'yuv420p', '-r', '30', f'seg/{lid}.mp4']
    r = subprocess.run(cmd, capture_output=True, text=True)
    print(lid, D, 'beats', len(P), 'ERR ' + r.stderr[-400:] if r.returncode else 'ok', flush=True)

def line_dur(lid):
    return plan_line(lid)[0] if lid in BEATS else OLD.dur_of(lid)

if __name__ == '__main__':
    ids = sys.argv[1:] or ORDER
    for lid in ids:
        if lid in BEATS: build_beats(lid)
        else: OLD.build(lid)
    T, ev, t = [], [], 0.0
    for lid in ORDER:
        if lid in BEATS:
            D, P = plan_line(lid)
            for b in P:
                if b['moves']: ev.append(('move', round(t + b['o0'], 3)))
                for kind, off in b.get('sfx', ()): ev.append((kind, round(t + b['o0'] + off, 3)))
                if b['ring_xy'] and b.get('click', True): ev.append(('click', round(t + b['oe'], 3)))
        else:
            D, _, PP = OLD.plan(lid)
        T.append({'id': lid, 'start': round(t, 3), 'dur': D}); t += D
    json.dump(T, open('timeline.json', 'w'), indent=0); json.dump(ev, open('events.json', 'w'))
    print('total', round(t, 1))
