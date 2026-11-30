# Concatenates the rendered segments, muxes mix.wav, writes the final 4K MP4 into the delivery folder.
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from nv_env import EDIT
import json, os, subprocess
os.chdir(os.path.join(EDIT, 'post'))
T = json.load(open('timeline.json'))
with open('concat.txt', 'w') as f:
    for s in T: f.write(f"file 'seg/{s['id']}.mp4'\n")
OUT = os.environ.get('NV_FINAL_OUT') or os.path.abspath('final_4K.mp4')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'concat.txt', '-i', 'mix.wav',
                '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '320k', '-shortest', '-movflags', '+faststart', OUT], check=True)
print('final ok')
