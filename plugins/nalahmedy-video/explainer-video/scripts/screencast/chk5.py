# contact sheet of segment frames:  python chk5.py out.jpg cols width id:t id:t ...
import subprocess, io, sys
from PIL import Image, ImageDraw
out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); h = w * 9 // 16
items = [a.split(':') for a in sys.argv[4:]]
S = Image.new('RGB', (w * cols, h * ((len(items) + cols - 1) // cols)))
for k, (l, t) in enumerate(items):
    p = subprocess.run(['ffmpeg', '-v', 'quiet', '-ss', t, '-i', f'seg/{l}.mp4', '-frames:v', '1', '-vf', f'scale={w}:{h}', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True)
    im = Image.open(io.BytesIO(p.stdout)).convert('RGB'); d = ImageDraw.Draw(im); d.rectangle([0, 0, 70, 14], fill=(0, 0, 0)); d.text((3, 2), f'{l} {t}', fill=(255, 220, 0))
    S.paste(im, ((k % cols) * w, (k // cols) * h))
S.save(out, quality=75)
