# python end_card.py config.json
# End card chapter: subscribe bar reacts on the spoken words, then the next video title.
# config.json:
# {"out": "end",
#  "name": "...", "handle": "@...", "photo": "channel.jpg",
#  "next_line": "انتظروني في المقطع الجاي", "next_title": "...",
#  "voice": "vo/E01.mp3", "words": "vo/E01.words.json",
#  "keys": {"subscribe": "القناة", "bell": "الجرس", "next": "انتظروني"},
#  "tail": 2.5}
# Without words, set "times": {"subscribe": 1.2, "bell": 2.4, "next": 4.0}. Without voice, set "dur".
# Writes out/end_card.mp4, out/end_card.wav and out/end_card.json. Sound effects come from NV_SFX_DIR when it is set.
import json, os, re, subprocess, sys
import cv2
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from nv_env import h264
W, H, FPS = 3840, 2160, 30
cfg = json.load(open(sys.argv[1], encoding='utf-8'))
out = cfg.get('out', 'end'); os.makedirs(out, exist_ok=True)


def norm(t):
    t = re.sub(r'[ً-ْـ]', '', t)
    t = re.sub('[أإآ]', 'ا', t).replace('ى', 'ي').replace('ة', 'ه')
    return re.sub(r'[^\w]', '', t, flags=re.U).lower()


if 'times' in cfg:
    times = cfg['times']
else:
    ws = json.load(open(cfg['words'], encoding='utf-8'))
    times = {k: next(w['s'] for w in ws if norm(v) in norm(w['w'])) for k, v in cfg['keys'].items()}
voice = cfg.get('voice')
if voice:
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', voice], capture_output=True, text=True).stdout)
    total = d + cfg.get('tail', 2.5)
else:
    total = cfg['dur']
r = subprocess.run(['node', os.path.join(HERE, 'end_card.js'), sys.argv[1], out], capture_output=True, text=True)
if r.returncode: sys.exit(r.stderr[-600:])
ims = [cv2.imread(f'{out}/e{i}.png') for i in range(4)]
sw = [(times['subscribe'], 1), (times['bell'], 2), (times['next'], 3)]
pipe = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-'] + h264() + ['-pix_fmt', 'yuv420p', f'{out}/end_card.mp4'], stdin=subprocess.PIPE)
N = int(total * FPS)
for f in range(N):
    t = f / FPS; cur = prev = 0; ts = 0
    for a, i in sw:
        if t >= a: prev, cur, ts = cur, i, a
    k = min(1.0, (t - ts) / 0.2) if cur else 1.0
    img = cv2.addWeighted(ims[cur], k, ims[prev], 1 - k, 0) if k < 1 else ims[cur]
    pipe.stdin.write(img.tobytes())
pipe.stdin.close(); pipe.wait()
ins = []; fc = []; lab = []
if voice:
    ins += ['-i', voice]; fc.append('[0:a]aresample=48000,aformat=channel_layouts=stereo[v]'); lab.append('[v]')
sd = os.environ.get('NV_SFX_DIR')
ev = []
if sd:
    ev = [('Mouse/Mouse Click.wav', -10, times['subscribe']), ('Notifications/Pop High.wav', -14, times['subscribe'] + 0.03),
          ('Notifications/Notification Bell.wav', -12, times['bell']), ('Swoosh & Whoosh/Swoosh - Tiny Whoosh.wav', -14, times['next'])]
    ev = [(os.path.join(sd, f), g, t) for f, g, t in ev if os.path.exists(os.path.join(sd, f))]
else:
    print('NV_SFX_DIR is not set, so the card has no sound effects')
for f, g, t in ev:
    i = len(ins) // 2; ins += ['-i', f]; m = int(max(0, t - 0.03) * 1000)
    fc.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g}dB,adelay={m}|{m}[e{i}]'); lab.append(f'[e{i}]')
if lab:
    fc.append(''.join(lab) + f'amix=inputs={len(lab)}:normalize=0:dropout_transition=0,apad,atrim=0:{N / FPS:.3f}[m]')
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[m]', '-c:a', 'pcm_s16le', f'{out}/end_card.wav'], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[-400:])
json.dump({'dur': N / FPS, 'times': times}, open(f'{out}/end_card.json', 'w', encoding='utf-8'))
print('end card', round(N / FPS, 2), 's', {k: round(v, 2) for k, v in times.items()})
