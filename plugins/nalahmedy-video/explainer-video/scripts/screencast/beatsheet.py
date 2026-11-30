# one tile per beat at the moment its word is spoken (+0.3s), from the rendered segments
import json, subprocess, io, sys
from PIL import Image, ImageDraw
import build2 as B
from edl2 import BEATS
ids = sys.argv[1:]
tiles = []
for lid in ids:
    D, P = B.plan_line(lid)
    for b in P:
        t = min(D - 0.05, b['oe'] + 0.3)
        p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', f'seg/{lid}.mp4', '-frames:v', '1', '-vf', 'scale=384:216', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True)
        im = Image.open(io.BytesIO(p.stdout)).convert('RGB'); d = ImageDraw.Draw(im); d.rectangle([0, 0, 120, 14], fill=0); d.text((2, 1), f"{lid}:{b.get('w') or '-'}", fill=(255, 200, 0)); tiles.append(im)
cols = 6; rows = (len(tiles) + cols - 1) // cols
S = Image.new('RGB', (cols * 384, rows * 216))
for i, im in enumerate(tiles): S.paste(im, ((i % cols) * 384, (i // cols) * 216))
S.save('beatsheet_' + ids[0] + '.jpg', quality=82)
