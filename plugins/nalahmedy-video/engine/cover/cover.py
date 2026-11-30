# -*- coding: utf-8 -*-
"""الكفرات والثمبنيل (nalahmedy-video)
  python cover.py frames <video> <out_dir> [--n 12]      ← أوضح الفريمات (بدون ضبابية) + ورقة مرقّمة تختار منها اللقطة
  python cover.py cutout <image> <out.png>               ← يقص الشخص من الخلفية (birefnet-portrait)
  python cover.py render <spec.json>                     ← يرسم الكفرات (9x16 · 3x4 · yt) + ورقة معاينة بحجم الجوال
صيغة spec بـ references/covers.md"""
import sys, os, json, subprocess
from pathlib import Path
try: sys.stdout.reconfigure(encoding="utf-8")
except Exception: pass
HERE = Path(__file__).resolve().parent

def flag(a, n, d=None): return a[a.index(n) + 1] if n in a else d

def frames(video, out, n=12):
    import numpy as np
    from PIL import Image, ImageDraw
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video], capture_output=True, text=True).stdout)
    cands = []
    for i in range(n * 4):                                         # 4 أضعاف المطلوب، ونختار الأوضح من كل مجموعة
        t = dur * (0.03 + 0.94 * i / (n * 4 - 1)); f = out / f"_c{i:03d}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", "-q:v", "2", str(f)], check=True)
        g = np.asarray(Image.open(f).convert("L").resize((480, 270)), dtype=np.float32)
        lap = g[1:-1, 1:-1] * 4 - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]
        cands.append((t, f, float(lap.var())))
    pick = [max(cands[k:k + 4], key=lambda c: c[2]) for k in range(0, len(cands), 4)]
    tiles = []
    for j, (t, f, s) in enumerate(pick, 1):
        dst = out / f"frame_{j:02d}.jpg"; os.replace(f, dst)
        im = Image.open(dst).convert("RGB"); im.thumbnail((480, 480)); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 120, 34), fill=(217, 119, 87)); d.text((8, 8), f"#{j}  {t:.1f}s", fill=(255, 255, 255)); tiles.append(im)
    for c in cands:
        if c[1].exists(): c[1].unlink()
    w, h = tiles[0].size; cols = 4; S = Image.new("RGB", (cols * w, ((len(tiles) + cols - 1) // cols) * h), (20, 20, 20))
    for i, im in enumerate(tiles): S.paste(im, ((i % cols) * w, (i // cols) * h))
    S.save(out / "frames_sheet.jpg", quality=88)
    print("✓", len(pick), "فريم ←", out / "frames_sheet.jpg")

_session = None
def cutout(img, out):
    global _session
    from rembg import remove, new_session
    from PIL import Image
    if _session is None:
        for m in ("birefnet-portrait", "u2net_human_seg", "isnet-general-use"):
            try: _session = new_session(m); break
            except Exception: continue
    im = remove(Image.open(img).convert("RGB"), session=_session, post_process_mask=True)
    bb = im.getbbox(); im = im.crop(bb) if bb else im
    im.save(out); print("✓ قص الشخص ←", out, im.size)

def render(spec):
    spec = Path(spec).resolve(); S = json.load(open(spec, encoding="utf-8"))
    r = subprocess.run(["node", str(HERE / "render_cover.js"), str(spec)])
    if r.returncode: sys.exit("⛔ الرسم فشل")
    from PIL import Image, ImageDraw
    out = Path(S["out"]) if os.path.isabs(S["out"]) else spec.parent / S["out"]
    # ورقة بحجم شاشة الجوال: الكفر مثل ما يبان بشبكة البروفايل/نتايج يوتيوب — لو ما يتقرا هنا، كبّر النص
    ims = []
    for c in S["covers"]:
        im = Image.open(out / c["file"]).convert("RGB"); tw = 360 if c["fmt"] == "yt" else 180
        im = im.resize((tw, int(im.height * tw / im.width))); ims.append(im)
    W = sum(i.width for i in ims) + 20 * (len(ims) + 1); Hh = max(i.height for i in ims) + 40
    sh = Image.new("RGB", (W, Hh), (245, 245, 245)); x = 20
    for i in ims: sh.paste(i, (x, 20)); x += i.width + 20
    sh.save(out / "_mobile_check.jpg", quality=90); print("✓ معاينة الجوال ←", out / "_mobile_check.jpg")

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(0)
    if a[0] == "frames": frames(a[1], a[2], int(flag(a, "--n", 12)))
    elif a[0] == "cutout": cutout(a[1], a[2])
    elif a[0] == "render": render(a[1])
    else: print(__doc__)
