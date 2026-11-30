# tile per beat: source frame at te+0.25 around the target (with a red dot) -> vf_<lid>.jpg
import sys, io, subprocess
from PIL import Image, ImageDraw
import build2 as B, beats as BT
for lid in sys.argv[1:]:
    D, P = B.plan_line(lid); tiles = []
    for b in P:
        p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f"{b['te'] + 0.25:.2f}", '-i', b['src'], '-frames:v', '1', '-vf', 'scale=1456:819', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True)
        im = Image.open(io.BytesIO(p.stdout)).convert('RGB')
        if b.get('t'):
            x, y = b['t']; im = im.crop((max(0, x - 160), max(0, y - 90), max(0, x - 160) + 320, max(0, y - 90) + 180))
            d = ImageDraw.Draw(im); cx, cy = x - max(0, x - 160), y - max(0, y - 90); d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], outline=(255, 0, 0), width=2)
        else: im = im.resize((320, 180))
        d = ImageDraw.Draw(im); d.rectangle([0, 0, 320, 14], fill=0); d.text((2, 1), f"{b.get('w') or '-'} te={b['te']:.1f} oe={b['oe']:.1f}", fill=(255, 200, 0))
        tiles.append(im)
    S = Image.new('RGB', (320 * len(tiles), 180))
    for i, t in enumerate(tiles): S.paste(t, (320 * i, 0))
    S.save(f'vf_{lid}.jpg', quality=85)
