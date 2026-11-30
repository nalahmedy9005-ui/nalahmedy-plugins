from nv_env import WORK, SRC, native
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
plan = json.load(open(WORK + '/gfx/plan.json', encoding='utf-8')) + json.load(open(WORK + '/gfx/plan_hl.json'))
def job(p):
    x, y = p['off']; src = f"{WORK}/gfx/out/{p['name']}.mov"; dst = f"{WORK}/gfx/k4/{p['name']}.mov"
    fc = f"color=c=black@0.0:s=3840x2160:r=30:d={p['dur']},format=yuva444p10le[bg];[0:v]format=yuva444p10le,scale=iw*{p.get('scale',1)}:ih*{p.get('scale',1)}:flags=lanczos[f];[bg][f]overlay={x}:{y}:shortest=1:format=auto[o]"
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-filter_complex', fc, '-map', '[o]', '-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-vendor', 'apl0', dst])
    return p['name'], r.returncode
with ThreadPoolExecutor(6) as ex:
    for n, rc in ex.map(job, plan): print(n, rc)
json.dump(plan, open(WORK + '/gfx/plan_all.json', 'w', encoding='utf-8'), ensure_ascii=False)
