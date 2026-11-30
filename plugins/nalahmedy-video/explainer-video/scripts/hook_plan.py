from nv_env import WORK, SRC, native
import os
# v2 = hook (3 pieces cut from the body) + body shifted by the hook length; writes tl2_items.json + hook audio
import json, subprocess, sys, numpy as np, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from tl import E
T0 = 108000
PIECES = [(603.95, 609.57), (590.26, 594.17), (907.20, 914.32)]
P = [(round(a * 30), round(b * 30)) for a, b in PIECES]
HF = sum(b - a for a, b in P)
items = []
# ---- hook pieces
pos = 0; hook_meta = []
plan = json.load(open(WORK + '/gfx/plan_all.json', encoding='utf-8'))
ip = json.load(open(WORK + '/layers/iphone.json'))
ovs = [dict(clip=p['name'] + '.mov', t0=round(p['t'] * 30), n=round(p['dur'] * 30), tr={'icon': 4, 'stat': 4, 'donut': 4, 'compare': 4, 'features': 4, 'highlight': 4, 'lower': 5, 'cta': 5, 'claude': 6}[p['type']]) for p in plan if p['name'] != 'bts']
ovs.append(dict(clip='iphone.mov', t0=round(ip['tl_start'] * 30), n=round(ip['dur'] * 30), tr=3))
for k, (a, b) in enumerate(P):
    e = [x for x in E if x['tl0'] <= a < x['tl1']][0]; o = a - e['tl0']; L = b - a
    items.append(dict(clip=f"screen{e['cam']}.mkv", s=e['fin'] + 5 + o, e=e['fin'] + 5 + o + L, track=1, rec=T0 + pos, mt=1, tag=f'HS{k}'))
    items.append(dict(clip=f"cam{e['cam']}.mkv", s=e['fin'] + o, e=e['fin'] + o + L, track=2, rec=T0 + pos, mt=1, tag=f'HC{k}'))
    hook_meta.append(dict(k=k, item=e['name'], o=o, L=L, pos=pos))
    for ov in ovs:
        s0, s1 = max(a, ov['t0']), min(b, ov['t0'] + ov['n'])
        if s1 - s0 >= 3 and not ov['clip'].startswith(('ch', 'p_')):
            items.append(dict(clip=ov['clip'], s=s0 - ov['t0'], e=s1 - ov['t0'], track=ov['tr'], rec=T0 + pos + s0 - a, mt=1, tag='HG_' + ov['clip']))
    items.append(dict(clip='captions.mov', s=a, e=b, track=7, rec=T0 + pos, mt=1, tag=f'HCAP{k}'))
    pos += L
items.append(dict(clip='hook_title.mov', s=0, e=102, track=8, rec=T0, mt=1, tag='HTITLE'))
cuts = [sum(b - a for a, b in P[:i + 1]) for i in range(len(P))]   # piece ends (last = HF)
for c in cuts:
    items.append(dict(clip='flash.mov', s=0, e=12, track=8, rec=T0 + c - 5, mt=1, tag='FLASH'))
# ---- body shifted
body = json.load(open(WORK + '/tl_items.json'))
for it in body:
    if it['clip'] == 'bts.mov': continue
    it = dict(it); it['rec'] += HF
    if it['clip'] in ('voice2.wav', 'sfx.wav'): it['rec'] = T0 + HF
    items.append(it)
bts = [x for x in E if x['name'] == 'BTS'][0]; nb = bts['tl1'] - bts['tl0']
items.append(dict(clip='bts_frame.mov', s=0, e=nb, track=8, rec=T0 + HF + bts['tl0'], mt=1, tag='BTSFRAME'))
items.append(dict(clip='bts_title.mov', s=0, e=min(nb, 666), track=5, rec=T0 + HF + bts['tl0'], mt=1, tag='BTSTITLE'))
items.append(dict(clip='hook_voice.wav', s=0, e=HF, track=1, rec=T0, mt=2, tag='HVOICE'))
items.append(dict(clip='hook_sfx.wav', s=0, e=HF, track=2, rec=T0, mt=2, tag='HSFX'))
json.dump(items, open(WORK + '/tl2_items.json', 'w'))
json.dump(dict(HF=HF, pieces=hook_meta), open(WORK + '/hook_meta.json', 'w'))
# ---- hook audio: voice pieces with 40 ms fades
SR = 48000
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', WORK + '/audio/voice2.wav', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2)
out = []
for a, b in P:
    seg = x[int(a / 30 * SR):int(b / 30 * SR)].copy(); f = int(0.04 * SR)
    seg[:f] *= np.linspace(0, 1, f)[:, None]; seg[-f:] *= np.linspace(1, 0, f)[:, None]; out.append(seg)
hv = np.concatenate(out); N = int(HF / 30 * SR); hv = np.pad(hv, ((0, max(0, N - len(hv))), (0, 0)))[:N]
def wav(path, a):
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a, -1, 1) * 32767).astype('<i2').tobytes())
wav(WORK + '/audio/hook_voice.wav', hv)
base = os.path.join(os.environ.get('NV_SFX_DIR') or sys.exit('Set NV_SFX_DIR to your sound effects folder'), '')
def load(rel, dur, g):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', base + rel, '-t', str(dur), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2) * g
sx = np.zeros((N, 2), np.float32)
def put(a, t):
    i = max(0, int(t * SR)); e = min(N, i + len(a)); sx[i:e] += a[:e - i]
put(load('swoosh_whoosh/whoosh_crackling.mp3', 1.0, 0.14), 0.0)
put(load('notifications/pop_high.mp3', 0.5, 0.25), 0.1)
for c, rel in zip(cuts[:-1], ('swoosh_whoosh/whoosh.mp3', 'swoosh_whoosh/swoosh_quick_low_whoosh.mp3')):
    put(load(rel, 0.9, 0.16), c / 30 - 0.25)
put(load('riser/riser_impact.mp3', 2.2, 0.14), HF / 30 - 1.6)
wav(WORK + '/audio/hook_sfx.wav', sx)
print('HF', HF, HF / 30, 'items', len(items))
