from nv_env import WORK, SRC, native, whisper_opts
import sys, subprocess, numpy as np, json
sys.stdout.reconfigure(encoding='utf-8')
import gpu_env
from faster_whisper import WhisperModel
m = WhisperModel('large-v3', **whisper_opts())
SPANS = {1:[(2.5,11.5),(180,190),(234,247),(247,280)],
         2:[(25,33),(64,88),(192,216),(216,226),(315,335),(352,371),(375,385),(470,483)],
         3:[(20,34),(84,130),(135,139),(149,162),(178,190),(200,236)],
         4:[(73,82),(99,137)]}
for c, sp in SPANS.items():
    raw = subprocess.run(["ffmpeg","-v","error","-i",f"{SRC}/cam{c}.mkv","-vn","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    for a,b in sp:
        y = x[int(a*16000):int(b*16000)]
        r = []
        for kw in (dict(beam_size=10, temperature=0), dict(beam_size=5, temperature=0.4, best_of=5)):
            segs,_ = m.transcribe(y, language='ar', condition_on_previous_text=False, vad_filter=False, **kw)
            r.append(' '.join(s.text.strip() for s in segs))
        print(f"cam{c} {a}-{b}\n  A: {r[0]}\n  B: {r[1]}", flush=True)
