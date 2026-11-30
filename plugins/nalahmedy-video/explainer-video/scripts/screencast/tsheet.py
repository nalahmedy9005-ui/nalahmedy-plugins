# timed contact sheet: python tsheet.py shot t0 t1 step [crop x,y,w,h in 1456 coords]
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from nv_env import EDIT
import sys, subprocess, io
from PIL import Image, ImageDraw
name, t0, t1, st = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
crop = [float(v) for v in sys.argv[5].split(',')] if len(sys.argv) > 5 else None
tiles = []; t = t0
while t <= t1:
    vf = 'scale=3840:2160'
    if crop: k = 3840/1456; vf += f',crop={int(crop[2]*k)}:{int(crop[3]*k)}:{int(crop[0]*k)}:{int(crop[1]*k)}'
    vf += ',scale=400:-1'
    p = subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.2f}','-i',f'{EDIT}/rec/{name}.ts','-frames:v','1','-vf',vf,'-f','image2pipe','-vcodec','png','-'], capture_output=True)
    im = Image.open(io.BytesIO(p.stdout)).convert('RGB'); d = ImageDraw.Draw(im); d.rectangle([0,0,44,16], fill=0); d.text((3,3), f'{t:.1f}', fill=(255,200,0))
    tiles.append(im); t += st
w, h = tiles[0].size; cols = 6; rows = (len(tiles)+cols-1)//cols
S = Image.new('RGB', (cols*w, rows*h))
for i, im in enumerate(tiles): S.paste(im, ((i%cols)*w, (i//cols)*h))
S.save(f'ts_{name}.jpg', quality=82)
