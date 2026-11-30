# Audio: VO lines at their segment starts + music bed (ducked) + SFX on rings / chapters / CTA beats -> mix.wav
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from nv_env import EDIT
import json, os, subprocess, sys
import numpy as np
os.chdir(os.path.join(EDIT, 'post'))
from edl import EDL, HL
from edl2 import OV as OV2
SR = 48000
T = json.load(open('timeline.json'))
total = T[-1]['start'] + T[-1]['dur']
N = int(total * SR) + SR
SFXD = os.path.join(os.environ.get('NV_SFX_DIR') or sys.exit('Set NV_SFX_DIR to your sound effects folder'), '')

def load(path):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
    return np.frombuffer(p.stdout, np.float32).reshape(-1, 2).copy()

def put(buf, x, t, g=1.0):
    i = int(t * SR); j = min(len(buf), i + len(x))
    if i < len(buf): buf[i:j] += x[:j - i] * g

vo = np.zeros((N, 2), np.float32); fx = np.zeros((N, 2), np.float32)
for s in T:
    put(vo, load(f"vo/{s['id']}.wav"), s['start'] + 0.15)

click = load(SFXD + 'Mouse/Best Mouse Click.wav'); pop = load(SFXD + 'Notifications/Pop High.wav')
bell = load(SFXD + 'Notifications/Notification Bell.wav'); mclick = load(SFXD + 'Mouse/Mouse Click.wav')
whooshes = [load(SFXD + 'Swoosh & Whoosh/' + f) for f in ['Swoosh - Quick Stereo Whoosh.wav', 'Swoosh - Low Whoosh.wav', 'Whip Swoosh.wav',
            'Swoosh - Quick Low Whoosh.wav', 'Swoosh - Tiny Whoosh.wav', 'Whoosh.wav', 'Swoosh - Plastic Pole Whoosh.wav', 'Energy Whoosh.wav']]
zin = load(SFXD + 'Swoosh & Whoosh/Swoosh - Tiny Whoosh.wav'); zout = load(SFXD + 'Swoosh & Whoosh/Swoosh - Quick Low Whoosh.wav')
for kind, t in json.load(open('events.json')):
    if kind == 'move': put(fx, zin, t, 0.3)        # camera actually moves (zoom / pan)
    elif kind == 'click': put(fx, click, t + 0.65, 0.5)   # the click lands ~0.7s after the word
wi = 0
for s in T:
    e = EDL.get(s['id'], {}) if s['id'] not in OV2 else {}; st = s['start']
    ovs = OV2.get(s['id'], e.get('ov', []))
    if any(o.startswith('ch') or o.startswith('tag') for o in ovs) or e.get('card') in ('title', 'end') or e.get('char'):
        put(fx, whooshes[wi % len(whooshes)], st, 0.35); wi += 1
    if 'claude' in ovs: put(fx, pop, st + 0.1, 0.6)
    if e.get('card') == 'yt':
        put(fx, whooshes[1], st, 0.35); put(fx, pop, st + 2.6, 0.6); put(fx, mclick, st + 4.2, 0.6); put(fx, bell, st + 5.6, 0.5)

mix = vo + fx  # tutorials: voice only, no music (his followers asked)
mix.astype(np.float32).tofile('mix.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', 'mix.f32',
                '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), 'mix.wav'], check=True)
os.remove('mix.f32'); print('mix ok', round(total, 1))
