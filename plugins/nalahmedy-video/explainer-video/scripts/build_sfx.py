from nv_env import WORK, SRC, native
import os
# one SFX track for the whole timeline: each event its own sound family (tonal synth plucks for list items)
import sys, json, subprocess, numpy as np, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from tl import E, TOTAL, SHRINK_TL
SR = 48000; N = int(TOTAL / 30 * SR) + SR
base = os.path.join(os.environ.get('NV_SFX_DIR') or sys.exit('Set NV_SFX_DIR to your sound effects folder'), '')
def load(rel, dur=None, gain=1.0, ss=0):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', base + rel, '-ac', '2', '-ar', str(SR)] + (['-t', str(dur)] if dur else []) + ['-f', 'f32le', '-']
    a = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).reshape(-1, 2).copy() * gain
    f = int(0.02 * SR)
    if len(a) > 2 * f: a[-f:] *= np.linspace(1, 0, f)[:, None]
    return a
def pluck(freq, dur=0.35, gain=0.10):
    t = np.arange(int(dur * SR)) / SR
    s = (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(4 * np.pi * freq * t)) * np.exp(-t * 9) * gain
    return np.stack([s, s], 1).astype(np.float32)
S = {'shrink': load('swoosh_whoosh/swoosh_quick_stereo_whoosh.mp3', 1.0, 0.16), 'seg1': load('swoosh_whoosh/swoosh_low_whoosh.mp3', 1.2, 0.14),
     'seg2': load('swoosh_whoosh/whip_swoosh.mp3', 1.0, 0.14), 'seg3': load('swoosh_whoosh/energy_whoosh.mp3', 1.4, 0.13),
     'end': load('riser/riser_impact.mp3', 2.6, 0.16), 'bts': load('record/vinyl_record_scratch_removing_needle.mp3', 1.4, 0.18),
     'icon': load('notifications/pop_high.mp3', None, 0.30), 'chapter': load('swoosh_whoosh/swoosh_tiny_whoosh.mp3', 0.6, 0.12),
     'card': load('magic/magic_item_reward.mp3', 1.2, 0.12), 'react': load('magic/chime_bells_upwards_charm.mp3', 1.4, 0.16),
     'ding': load('notifications/notification_bell.mp3', 1.2, 0.14), 'click': load('mouse/mouse_click.mp3', 0.36, 0.30),
     'phone_in': load('swoosh_whoosh/swoosh_plastic_pole_whoosh.mp3', 1.0, 0.15), 'phone_out': load('swoosh_whoosh/swoosh_throwing_object.mp3', 0.8, 0.12),
     'shutter': load('camera/camera_shutter.mp3', 0.8, 0.16)}
mix = np.zeros((N, 2), np.float32)
def put(a, t):
    i = int(t * SR)
    if i < 0 or i >= N: return
    e = min(i + len(a), N); mix[i:e] += a[:e - i]
put(S['shrink'], SHRINK_TL / 30 - 0.15)
for e, k in zip(E[1:], ['seg1', 'seg2', 'seg3', 'end', 'bts']): put(S[k], e['tl0'] / 30 - (0.35 if k != 'end' else 1.2))
plan = json.load(open(WORK + '/gfx/plan_all.json', encoding='utf-8'))
NOTES = [523.25, 587.33, 659.25, 783.99, 880.0]           # C major pentatonic, rising per list item
for p in plan:
    t, ty = p['t'], p['type']
    if ty == 'icon': put(S['icon'], t + 0.03)
    elif ty == 'lower': put(S['chapter'], t)
    elif ty in ('stat', 'donut', 'compare'): put(S['icon'], t + 0.03); put(S['card'], t + 0.25)
    elif ty == 'features':
        jobs = {o['name']: o for o in json.load(open(WORK + '/gfx/jobs.json', encoding='utf-8'))['overlays']}
        for i in range(len(jobs[p['name']]['items'])): put(pluck(NOTES[i % 5]), t + 0.1 + i * 0.45)
    elif ty == 'claude': put(S['icon'], t + 0.05); put(S['react'], t + 0.7)
    elif ty == 'highlight': put(S['ding'], t + 0.05)
    elif ty == 'cta':
        put(S['icon'], t + 0.02); put(S['click'], t + 0.95); put(S['ding'], t + 1.0)
ip = json.load(open(WORK + '/layers/iphone.json'))
put(S['phone_in'], ip['tl_start'] - 0.1); put(S['shutter'], ip['tl_start'] + 0.3); put(S['phone_out'], ip['tl_start'] + ip['dur'] - 0.3)
print('peak', float(np.abs(mix).max()))
mix = np.clip(mix, -0.9, 0.9)
with wave.open(WORK + '/audio/sfx.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())
print('ok', N / SR)
