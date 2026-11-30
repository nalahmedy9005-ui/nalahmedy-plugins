# Round 3 assets: transitions demo (real speed + slow replay), drag animation on a real frame, retimed r3 voice, new i1 opening.
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from nv_env import EDIT, h264, font
import subprocess, json, os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.environ.get('NV_MOTION_DIR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'video-ad-editor', 'motion'))
import voice as V
F = font('bold'); OR = (217, 119, 87, 255); AF4 = EDIT + '/render/after4.mp4'

def pill(d, cx, y, txt, size):
    f = ImageFont.truetype(F, size); w = d.textlength(txt, font=f)
    d.rounded_rectangle((cx - w / 2 - size * .6, y, cx + w / 2 + size * .6, y + size * 1.6), radius=size * .4, fill=OR, outline=(255, 255, 255, 255), width=6)
    d.text((cx - w / 2, y + size * .16), txt, font=f, fill=(255, 255, 255, 255))

NAMES = [('Crash Zoom', 2.95), ('Block Glitch', 5.92), ('Camera Shake', 8.88)]
SLOW = '\uFE80\uFEF2\uFEC4\uFE91'   # the word for "slow" in visual order
ins, fc = [], []
for i, (n, t) in enumerate(NAMES):
    im = Image.new('RGBA', (3840, 2160)); pill(ImageDraw.Draw(im), 1920, 110, n, 150); im.save(f'ov/tn{i}.png')
    im2 = im.copy(); pill(ImageDraw.Draw(im2), 1920, 400, SLOW, 90); im2.save(f'ov/tn{i}s.png')
    ins += ['-ss', f'{t - .8:.3f}', '-t', '1.6', '-i', AF4, '-ss', f'{t - .25:.3f}', '-t', '0.6', '-i', AF4, '-loop', '1', '-t', '1.6', '-i', f'ov/tn{i}.png', '-loop', '1', '-t', '2.4', '-i', f'ov/tn{i}s.png']
    k = i * 4
    fc += [f'[{k}:v]fps=30,scale=3840:2160,setsar=1,setpts=PTS-STARTPTS[a{i}]', f'[a{i}][{k + 2}:v]overlay=0:0:shortest=1,format=yuv420p[r{i}]',
           f'[{k + 1}:v]setpts=4*(PTS-STARTPTS),fps=30,scale=3840:2160,setsar=1[b{i}]', f'[b{i}][{k + 3}:v]overlay=0:0:shortest=1,format=yuv420p[s{i}]']
fc.append(''.join(f'[r{i}][s{i}]' for i in range(3)) + 'concat=n=6:v=1[o]')
subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[o]', *h264(19), '-pix_fmt', 'yuv420p', '-r', '30', EDIT + '/render/demo_trans.mp4'], check=True)

# drag: real frame, animated cursor + chip from the Block Glitch row to the cut
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '17', '-i', EDIT + '/rec/r21b_trans.ts', '-frames:v', '1', '-vf', 'crop=2637:1483:0:53,scale=3840:2160:flags=lanczos', 'ov/drag_bg.png'], check=True)
bg = Image.open('ov/drag_bg.png').convert('RGBA')
P0, P1, P2 = (1700, 1000), (690, 544), (3260, 1874); fnt = ImageFont.truetype(F, 58)
ss = lambda u: (lambda p: p * p * (3 - 2 * p))(min(max(u, 0), 1))
lerp = lambda a, b, u: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)

def cursor(d, x, y):
    s = 3.4; pts = [(0, 0), (0, 24), (6, 18), (11, 29), (15, 27), (10, 17), (18, 17)]
    d.polygon([(x + a * s, y + c * s) for a, c in pts], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=5)

p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '3840x2160', '-r', '30', '-i', '-', *h264(19), '-pix_fmt', 'yuv420p', EDIT + '/render/drag_sim.mp4'], stdin=subprocess.PIPE)
for fr in range(int(4.2 * 30)):
    t = fr / 30; ov = Image.new('RGBA', bg.size); d = ImageDraw.Draw(ov)
    if t >= .45: d.rounded_rectangle((357, 511, 1010, 576), radius=10, outline=OR, width=8)
    if t < .5: x, y = lerp(P0, P1, ss(t / .5))
    elif t < 2.35: x, y = lerp(P1, P2, ss((t - .6) / 1.75))
    else: x, y = P2
    if t >= 2.35:   # dropped: transition block on the cut + ring
        d.rectangle((3185, 1759, 3335, 1989), fill=(235, 235, 235, 190), outline=(255, 255, 255, 255), width=5)
        d.line((3185, 1989, 3335, 1759), fill=(90, 90, 90, 255), width=5)
        r = 170 + 60 * ss((t - 2.35) / .35); d.ellipse((3260 - r, 1874 - r, 3260 + r, 1874 + r), outline=OR, width=14)
    if .6 <= t < 2.35:
        w = d.textlength('Block Glitch', font=fnt)
        d.rounded_rectangle((x - w / 2 - 34, y - 110, x + w / 2 + 34, y - 18), radius=16, fill=(217, 119, 87, 235))
        d.text((x - w / 2, y - 104), 'Block Glitch', font=fnt, fill=(255, 255, 255, 255))
    cursor(d, x, y); p.stdin.write(Image.alpha_composite(bg, ov).convert('RGB').tobytes())
p.stdin.close(); p.wait()

# voice: always rebuilt from the v2 originals
W = json.load(open('vo/words_v2.json', encoding='utf-8')); SR = V.SR
LN = {l['id']: l for l in W['lines']}
L = LN['r3']; x = V.decode('vo/r3_v2.wav'); ws = L['words']; new = [dict(w) for w in ws]
parts, a, shift = [], 0.0, 0.0
for cut, gap in [(2.62, 3.28), (3.54, 3.08), (4.48, 3.06), (7.06, 1.25), (len(x) / SR, 0)]:
    parts += [x[int(a * SR):int(cut * SR)], np.zeros(int(gap * SR), x.dtype)]
    for w, o in zip(new, ws):
        if a <= o['s'] < cut: w['s'] = o['s'] + shift; w['e'] = o['e'] + shift
    a = cut; shift += gap
y = np.concatenate(parts); V.write_wav('vo/r3.wav', y); L['words'] = new; L['dur'] = round(len(y) / SR, 3)

# i1: new opening sentence in his cloned voice + the old list of topics
L = LN['i1']; old = V.decode('vo/i1_v2.wav'); head = V.trim(V.decode('vo_src/i1_new.mp3'))[0]
tail = old[int(5.57 * SR):]
head = head * (np.sqrt((tail.astype(float) ** 2).mean()) / np.sqrt((head.astype(float) ** 2).mean()))
gap = np.zeros(int(.18 * SR), old.dtype); y = np.concatenate([head.astype(old.dtype), gap, tail])
TXT = 'في الفيديو اللي فات مرّينا على كل شي في دافنشي بسرعة، وقلت لكم بنشرح كل نقطة لحالها. واليوم الإيديت بالتفصيل:'
hw = TXT.split(); hd = len(head) / SR; delta = hd + .18 - 5.57
L['words'] = [{'w': w, 's': hd * i / len(hw), 'e': hd * (i + 1) / len(hw)} for i, w in enumerate(hw)] + \
             [{**w, 's': w['s'] + delta, 'e': w['e'] + delta} for w in L['words'] if w['s'] >= 5.57]
L['text'] = TXT + ' القص، السبيد رامب الناعم، الكيفريم، الكتابة بالعربي، الكابشن التلقائي، والانتقالات. وكل جديد نسخة واحد وعشرين.'
L['dur'] = round(len(y) / SR, 3); V.write_wav('vo/i1.wav', y)
json.dump(W, open('vo/words.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('r3', LN['r3']['dur'], 'i1', L['dur'], 'head', round(hd, 2))
