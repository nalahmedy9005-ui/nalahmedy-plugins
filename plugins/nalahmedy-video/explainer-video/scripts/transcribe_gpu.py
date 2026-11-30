from nv_env import whisper_opts
# Long transcribe method (20s chunks cut at quiet points) with faster-whisper large-v3
import json, os, sys, time, subprocess, numpy as np
sys.stdout.reconfigure(encoding='utf-8')
import gpu_env
from faster_whisper import WhisperModel
SR = 16000
src, out = sys.argv[1], sys.argv[2]
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.float32).copy(); dur = len(x) / SR
m = WhisperModel('large-v3', **whisper_opts())
BAD = ["اشتركوا في القناة", "ترجمة نانسي قنقر", "شكرا للمشاهدة"]
hop = SR // 100
db = 20 * np.log10(np.sqrt(np.convolve(x[:len(x)//hop*hop].reshape(-1, hop).var(1) + 1e-12, np.ones(25) / 25, "same")) + 1e-9)
def cut_near(t):
    a, b = int((t - 6) * 100), int(min(t + 6, dur) * 100); return (a + int(db[a:b].argmin())) / 100
cuts = [0.0]
while cuts[-1] < dur - 25: cuts.append(cut_near(cuts[-1] + 20))
cuts.append(dur)
def run(a, b, tag=0):
    try:
        segs = list(m.transcribe(x[int(a * SR):int(b * SR)], language='ar', word_timestamps=True, condition_on_previous_text=False, beam_size=5, initial_prompt=os.environ.get('PROMPT'))[0])
    except Exception as ex:
        print("chunk failed", a, b, ex, flush=True)
        if b - a < 1.5: return []
        mid = cut_near((a + b) / 2) if b - a > 13 else (a + b) / 2
        return run(a, mid, tag) + run(mid, b, tag)
    o = []
    for s in segs:
        t = s.text.strip()
        if not t or any(k in t for k in BAD): continue
        o.append(dict(start=round(s.start + a, 2), end=round(s.end + a, 2), text=t, gap=tag,
                      words=[dict(w=w.word.strip(), s=round(w.start + a, 2), e=round(w.end + a, 2)) for w in (s.words or [])]))
    return o
t0 = time.time(); res = []
for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
    res += run(a, b)
    print(f"{i+1}/{len(cuts)-1} {b/60:.1f}m {time.time()-t0:.0f}s", flush=True)
gaps = [(p["end"], q["start"]) for p, q in zip(res, res[1:]) if q["start"] - p["end"] > 7]
for a, b in gaps:
    t = a
    while t < b - 1:
        e = min(t + 10, b + 0.3); res += run(t, e, 1); t = e
res.sort(key=lambda s: s["start"])
os.makedirs(out, exist_ok=True)
json.dump(res, open(os.path.join(out, "words.json"), "w", encoding='utf-8'), ensure_ascii=False)
open(os.path.join(out, "transcript.txt"), "w", encoding='utf-8').write("\n".join(f"{s['start']:7.2f}-{s['end']:7.2f} {s['text']}" for s in res))
print("done", len(res), f"{(time.time()-t0)/60:.1f} min")
