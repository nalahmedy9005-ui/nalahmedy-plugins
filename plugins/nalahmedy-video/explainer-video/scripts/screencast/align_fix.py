# Split vo_src/fix.wav into its lines with word timings (faster-whisper + the motion engine aligner) and update words.json
import json, os, sys
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.environ.get('NV_MOTION_DIR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'video-ad-editor', 'motion'))
import voice as V
from faster_whisper import WhisperModel
SR = V.SR
LINES = [l.split('|', 1) for l in open(sys.argv[2] if len(sys.argv) > 2 else 'fix_lines.txt', encoding='utf-8').read().strip().split('\n')]
m = WhisperModel('large-v3', device='cpu', compute_type='int8', cpu_threads=24)
src = sys.argv[1] if len(sys.argv) > 1 else 'vo_src/fix.wav'; x = V.decode(src)
segs, _ = m.transcribe(src, language='ar', word_timestamps=True)
heard = [{'w': w.word.strip(), 's': float(w.start), 'e': float(w.end)} for sg in segs for w in sg.words if V.norm(w.word)]
allw, owner = [], []
for li, (lid, t) in enumerate(LINES):
    for w in V.split_words(t): allw.append(w); owner.append(li)
T = V.align(allw, heard)
W = json.load(open('vo/words.json', encoding='utf-8')); byid = {l['id']: l for l in W['lines']}
spans = []
for li in range(len(LINES)):
    idx = [i for i, o in enumerate(owner) if o == li]
    spans.append([max(0, T[idx[0]][0] - 0.06), T[idx[-1]][1] + 0.12, idx])
for a, b in zip(spans, spans[1:]):
    if a[1] > b[0]: mid = (T[a[2][-1]][1] + T[b[2][0]][0]) / 2; a[1] = mid; b[0] = mid
for li, (lid, t) in enumerate(LINES):
    s0, e0, idx = spans[li]
    seg = x[int(s0 * SR):int(e0 * SR)].copy(); f = int(0.004 * SR); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    V.write_wav(f'vo/{lid}.wav', seg)
    words = [{'w': allw[i], 's': round(T[i][0] - s0, 4), 'e': round(T[i][1] - s0, 4)} for i in idx]
    entry = {'id': lid, 'text': t, 'file': f'vo/{lid}.wav', 'dur': round(len(seg) / SR, 4), 'words': words, 'gap_after': 0.12}
    if lid in byid: byid[lid].update(entry)
    else: W['lines'].append(entry)
    print(lid, round(e0 - s0, 2))
json.dump(W, open('vo/words.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
