from nv_env import WORK, SRC, native, font
# «كواليس» screen overlay: viewfinder brackets, blinking orange REC, running timer, card border (4K RGBA frames -> ProRes 4444)
import sys, os, math, subprocess
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ProcessPoolExecutor
W, H, FPS = 3840, 2160, 30
CARD = dict(cx=1920, cy=1130, w=3072, h=1728)          # cam scaled 0.8 inside this card
N = int(sys.argv[1]) if len(sys.argv) > 1 else 667
OUT = WORK + '/gfx/bts'
ACC, CREAM = (217, 119, 87), (241, 236, 225)
F_MONO = font('mono')
def frame(i):
    t = i / FPS
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, y0 = CARD['cx'] - CARD['w'] // 2, CARD['cy'] - CARD['h'] // 2; x1, y1 = x0 + CARD['w'], y0 + CARD['h']
    k = min(1, t / 0.5); k = 1 - (1 - k) ** 3
    d.rounded_rectangle([x0 - 6, y0 - 6, x1 + 6, y1 + 6], radius=40, outline=ACC + (int(255 * k),), width=6)
    L, pad, th = 150, 70, 10
    for (cx, cy, sx, sy) in ((x0 + pad, y0 + pad, 1, 1), (x1 - pad, y0 + pad, -1, 1), (x0 + pad, y1 - pad, 1, -1), (x1 - pad, y1 - pad, -1, -1)):
        l = L * k
        d.line([(cx, cy), (cx + sx * l, cy)], fill=CREAM + (230,), width=th); d.line([(cx, cy), (cx, cy + sy * l)], fill=CREAM + (230,), width=th)
    f = ImageFont.truetype(F_MONO, 78)
    if (t % 1.0) < 0.62:
        d.ellipse([x0 + pad + 40, y0 + pad + 40, x0 + pad + 100, y0 + pad + 100], fill=ACC + (255,))
    d.text((x0 + pad + 125, y0 + pad + 26), 'REC', font=f, fill=CREAM + (240,))
    s = int(t); tc = '00:%02d:%02d' % (s // 60, s % 60)
    tw = d.textlength(tc, font=f); d.text((x1 - pad - 40 - tw, y0 + pad + 26), tc, font=f, fill=CREAM + (240,))
    im.save(f'{OUT}/{i:05d}.png', compress_level=1)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    with ProcessPoolExecutor(8) as ex: list(ex.map(frame, range(N), chunksize=20))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', f'{OUT}/%05d.png', '-c:v', 'prores_ks', '-profile:v', '4444',
                    '-pix_fmt', 'yuva444p10le', '-vendor', 'apl0', WORK + '/gfx/k4/bts_frame.mov'])
    print('ok', N)
