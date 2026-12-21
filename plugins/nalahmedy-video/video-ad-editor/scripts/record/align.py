# -*- coding: utf-8 -*-
"""يفرّغ مقاطع الصوت seg00..seg09 بتوقيت الكلمات (faster-whisper عربي) ويكتب voice\words_XX.json و voice\heard.txt"""
import json, os, sys, glob
import nvidia.cublas, nvidia.cudnn
for p in (nvidia.cublas.__path__[0], nvidia.cudnn.__path__[0]):
    b = os.path.join(p, "bin"); os.add_dll_directory(b); os.environ["PATH"] = b + os.pathsep + os.environ["PATH"]
from faster_whisper import WhisperModel
V = os.path.join(os.environ.get("NV_PROJECT") or os.path.expanduser(r"~\nv_long"), "voice")   # مجلد مشروعك
m = WhisperModel("large-v3", device="cuda", compute_type="float16")
heard = []
for f in sorted(glob.glob(V + r"\seg??.mp3")):
    n = os.path.basename(f)[3:5]
    segs, info = m.transcribe(f, language="ar", word_timestamps=True, vad_filter=False)
    out = [[w.word.strip(), round(w.start, 2), round(w.end, 2)] for s in segs for w in s.words]
    json.dump(out, open(V + r"\words_%s.json" % n, "w", encoding="utf-8"), ensure_ascii=False)
    heard.append("### %s (%.1f ث، %d كلمة)\n%s\n" % (n, info.duration, len(out), " ".join(w for w, _, _ in out)))
open(V + r"\heard.txt", "w", encoding="utf-8").write("\n".join(heard))
print("done", len(heard))
