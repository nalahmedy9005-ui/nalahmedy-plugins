import json, os, subprocess, sys, numpy as np, imageio_ffmpeg, wave
sys.stdout.reconfigure(encoding='utf-8')
SR = 48000; FF = imageio_ffmpeg.get_ffmpeg_exe()
SFX = os.environ.get('NV_SFX_DIR') or sys.exit('Set NV_SFX_DIR to your sound effects folder')
TL = json.load(open('timeline.json', encoding='utf-8')); VO = {L['id']: L for L in TL['vo']}
DUR = TL['duration'] + .3
rng = np.random.default_rng(7)
def load(p):
    r = subprocess.run([FF, '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(float)
def wh(n, maxd=1.2, a=0.0):
    x = load(os.path.join(SFX, n + '.wav'))[int(a * SR):int((a + maxd) * SR)].copy(); k = min(len(x), int(.2 * SR)); x[-k:] *= np.linspace(1, 0, k)[:, None]; return x
tt = lambda d: np.arange(int(d * SR)) / SR
def st(m): return np.stack([m, m], 1)
def pluck(f, d=.35):
    t = tt(d); return st(sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-(6 + 5 * k) * t) for k, a in [(1, 1), (2, .3), (3, .08)]) * np.minimum(1, t / .003))
def ding(): return np.concatenate([pluck(880, .12), pluck(1318.5, .5)])
def err(): return np.concatenate([pluck(784, .13), pluck(523.3, .45)])
def thump(d=.5, f0=48):
    t = tt(d); f = f0 + 70 * np.exp(-t * 18); return st(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7))
def tick(f=2400): return pluck(f, .05)
def clap():                                   # clapperboard: wood crack + body + low knock
    t = tt(.35); n = rng.standard_normal(len(t))
    crack = np.convolve(n, np.ones(3) / 3, 'same') * np.exp(-t * 90)
    body = sum(a * np.sin(2 * np.pi * f * t) for f, a in [(820, 1), (1370, .6), (2310, .35)]) * np.exp(-t * 38)
    knock = np.sin(2 * np.pi * 140 * t) * np.exp(-t * 30)
    m = .9 * crack + .45 * body + .5 * knock; return st(m / np.abs(m).max())
def click():
    return load(os.path.join(SFX, 'mouse_center_click_1.wav'))[int(.30 * SR):int(.40 * SR)].copy()
def shutter():
    return load(os.path.join(SFX, 'camera_shot_1.wav'))[:int(.6 * SR)].copy()
def sparkle(f0=660, n=6, gap=.04):
    A = [f0 * 2 ** (s / 12) for s in [0, 3, 7, 10, 12, 15, 19]]
    return [(i * gap, pluck(A[i % len(A)], .22)) for i in range(n)]
out = np.zeros((int(DUR * SR), 2))
def at(s, x, g):
    if isinstance(x, list):
        for d, y in x: at(s + d, y, g)
        return
    i = int(max(0, s) * SR); n = min(len(x), len(out) - i); out[i:i + n] += x[:n] * g
ws = lambda l, i: VO[l]['words'][i]['s']
ls = lambda l: VO[l]['start']
A = [440, 523.3, 659.3, 784, 880, 1046.5, 1318.5]   # A minor

h2s, tool = ls('h2'), ws('h2', 2)
# ── hook: cheap digital fizz, price tag, pixels resolve, tool ✓, bar
at(0, wh('glith_34', .5), .18); at(0, thump(.5, 40), .55)
at(ws('h1', 4) - .1, wh('small_whoosh_chimes_1', .5), .22); at(ws('h1', 4) - .02, pluck(A[1], .3), .4)
at(h2s - .1, wh('large_whoosh_3', 1.1), .35); at(h2s, sparkle(523.3, 7, .035), .18)
at(tool + .32, ding(), .35)
at(tool + .12, pluck(A[3], .25), .25)
# ── clapperboards: different in-whoosh + clap + different exit
for tin_l, tc, w_in, w_out in [('a1', ws('a1', 1), 'medium_whoosh_design_1', 'cloth_fast_whoosh_2'),
                               ('b1', ws('b1', 1), 'large_whoosh_8', 'medium_whoosh_7'),
                               ('c1', ws('c1', 1), 'medium_whoosh_design_5', 'medium_whoosh_4')]:
    tin = ls(tin_l) - .14
    at(tin - .12, wh(w_in, .7), .32)
    at(tc - .005, clap(), .8); at(tc, thump(.35, 60), .4)
    at(tc + .28, wh(w_out, .6), .28)
# ── mistake 1: pill words, fly, send, chips, shutter + orbit
for i in (1, 2): at(ws('a2', i) - .03, pluck(A[2 + i], .25), .3)
flyA = ws('a2', 3) + .12; landA = flyA + .38
at(flyA, wh('small_whoosh_chimes_2', .6), .22); at(landA + .1, click(), .6)
for i in range(3): at(landA + .25 + i * .06, tick(1800 + i * 300), .18)
camK, movK = ws('a3', 4), ws('a3', 5)
at(camK - .02, shutter(), .5); at(camK + .1, ding(), .28)
at(movK - .05, wh('medium_whoosh_sci-fi_1', 1.0), .25); at(movK + .1, pluck(A[5], .4), .3)
# ── mistake 2: unlit word, gold per word, fly, split
at(ws('b2', 2) - .02, err(), .25)
l1, l2, l3 = ws('b3', 1), ws('b3', 2), ws('b3', 3)
at(l1 - .03, click(), .35); at(l1, pluck(A[2], .3), .3)
at(l2 - .03, wh('small_whoosh_chimes_3', .8), .25); at(l2, pluck(A[4], .35), .3)
at(l3 - .03, ding(), .35)
flyB = l3 + .42; at(flyB, wh('small_whoosh_chimes_fast_2', .5), .2); at(flyB + .46, click(), .55)
diff = ws('b3', 4); at(diff - .05, wh('medium_whoosh_design_3', .8), .32); at(diff + .55, pluck(A[6], .3), .22)
# ── mistake 3: ten drops, counter ticks, warning, scan, kufi tiles, idea ✓
c2s = ls('c2')
for i in range(10):
    tl = c2s + .02 + i * .052 + .3
    at(tl, thump(.3, 55 + 9 * (i % 4)), .32); at(tl, tick(1500 + 90 * i), .14)
at(ws('c2', 1) + .2, err(), .3)
c3s = ls('c3'); at(c3s - .05, wh('medium_whoosh_design_6', 1.0), .35); at(c3s + .1, sparkle(440, 5, .07), .14)
idea = ws('c3', 2)
for k in range(9): at(idea + .25 + k * .045, tick(1200 + 140 * k), .12)
at(idea + .55, ding(), .4); at(ws('c3', 1) + .05, pluck(A[4], .3), .3)
# ── CTA: phone shrink, save tap, comment, send, plane, card checks, end
cta = ls('k1') - .12
at(cta - .05, wh('large_whoosh_1', 1.0), .3)
save = ws('k1', 0); at(save + .3, click(), .6); at(save + .36, ding(), .35)
write = ws('k1', 2); at(write - .05, wh('small_whoosh_chimes_1', .6), .2)
vidw = ws('k1', 3); at(vidw - .03, pluck(A[3], .3), .3); at(vidw + .2, wh('small_whoosh_chimes_fast_2', .5), .18)
at(vidw + .7, click(), .55); at(vidw + .78, pluck(A[5], .35), .3)
k2s = ls('k2'); at(k2s - .08, wh('medium_whoosh_chimes_3', .9), .26)
tmpl = ws('k2', 2); at(tmpl - .03, thump(.4, 50), .4)
for i in range(4): at(tmpl + .38 + i * .2 + .12, pluck(A[2 + i], .3), .3)
at(tmpl + .38 + 3 * .2 + .35, ding(), .35)
peak = np.abs(out).max(); out /= max(1, peak / 0.9)
with wave.open('sfx_track.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out, -1, 1) * 32767).astype('<i2').tobytes())
print('ok', round(DUR, 2), 'peak', round(peak, 2))
