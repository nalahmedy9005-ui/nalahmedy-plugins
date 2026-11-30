# per-frame activity of each shot: mean abs diff of 320x180 gray frames -> post/act_<shot>.json
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from nv_env import EDIT
import subprocess, json, sys, glob, os
import numpy as np
W, H = 320, 176
for f in sorted(glob.glob(EDIT + '/rec/[sr]*.ts')):
    name = os.path.basename(f)[:-3]
    out = f'{EDIT}/post/act_{name}.json'
    if os.path.exists(out): continue
    p = subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','gray','-'], capture_output=True)
    a = np.frombuffer(p.stdout, np.uint8).reshape(-1, H, W).astype(np.int16)
    d = np.abs(np.diff(a, axis=0)).mean(axis=(1,2))
    # where on screen (coarse 8x8 grid) the change happens, for click alignment
    g = np.abs(np.diff(a, axis=0)).reshape(len(d), 8, H//8, 8, W//8).mean(axis=(2,4))
    json.dump({'n': int(len(a)), 'diff': [round(float(x),3) for x in d],
               'grid': [[int(i) for i in np.unravel_index(int(m.argmax()), m.shape)] for m in g]}, open(out,'w'))
    print(name, len(a), flush=True)
