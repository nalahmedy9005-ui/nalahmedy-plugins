# python cap_burn.py video.mp4 ev.json pngDir out.mp4 [voice.wav]
# Burns the caption plates from script_caps.py and cap_render.js into a 4K video.
# Each state lasts exactly its word, on two layers: the bottom, and the top when the action sits under the plate.
# With a voice file it also mixes the final audio. True peak -2.5 stays near -1.5 after AAC, because -1.0 went above 0 dBTP.
import json, os, re, subprocess, sys
import cv2
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nv_env import h264

video, evf, png, out = sys.argv[1:5]
voice = sys.argv[5] if len(sys.argv) > 5 else None
ev = json.load(open(evf))
total = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', video], capture_output=True, text=True).stdout)
png = os.path.abspath(png).replace('\\', '/')
cv2.imwrite(f'{png}/blank.png', np.zeros((300, 3000, 4), np.uint8))


def concat(top, name):
    t = 0.0; rows = []
    for a, b, sid, on_top in ev:
        if bool(on_top) != top: continue
        if a > t + 0.001: rows.append(('blank', a - t))
        rows.append((sid, b - a)); t = b
    if total > t: rows.append(('blank', total - t))
    with open(name, 'w') as f:
        for s, d in rows: f.write(f"file '{png}/{s}.png'\nduration {d:.4f}\n")
        f.write(f"file '{png}/{rows[-1][0]}.png'\n")


base = os.path.splitext(out)[0]
concat(False, base + '_bottom.txt'); concat(True, base + '_top.txt')
fc = '[0:v][1:v]overlay=x=420:y=1900:format=auto:repeatlast=1[a];[a][2:v]overlay=x=420:y=-20:format=auto:repeatlast=1,format=yuv420p[v]'
silent = base + '_silent.mp4' if voice else out
r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-f', 'concat', '-safe', '0', '-i', base + '_bottom.txt', '-f', 'concat', '-safe', '0', '-i', base + '_top.txt',
                    '-filter_complex', fc, '-map', '[v]', '-map', '0:a?', '-c:a', 'copy', '-r', '30', '-t', f'{total:.3f}'] + h264() + ['-pix_fmt', 'yuv420p', silent], capture_output=True, text=True)
if r.returncode: sys.exit(r.stderr[-600:])
if voice:
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', voice, '-af', 'loudnorm=I=-14:TP=-2.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    J = json.loads(re.findall(r'\{[^{}]*\}', m)[-1])
    af = (f"loudnorm=I=-14:TP=-2.5:LRA=11:linear=true:measured_I={J['input_i']}:measured_TP={J['input_tp']}:measured_LRA={J['input_lra']}"
          f":measured_thresh={J['input_thresh']}:offset={J['target_offset']},aresample=48000")
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', silent, '-i', voice, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', af, '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[-600:])
print('done', out)
