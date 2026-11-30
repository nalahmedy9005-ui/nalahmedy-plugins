# -*- coding: utf-8 -*-
"""تفريغ عربي بتوقيت الكلمات — faster-whisper large-v3 (كرت الشاشة لو متاح، وإلا المعالج)
  python transcribe.py <video_or_audio> <out.json> [--model large-v3]
الناتج: {"segments":[{"start","end","text","words":[{"w","s","e"}]}]}
ملاحظة: بدون initial_prompt (البرومبت يتهلوس بالأجزاء الهادية)."""
import sys, os, json, subprocess, tempfile
try: sys.stdout.reconfigure(encoding="utf-8")
except Exception: pass

def gpu_env():
    try:
        import nvidia.cublas, nvidia.cudnn
        for p in (nvidia.cublas.__path__[0], nvidia.cudnn.__path__[0]):
            b = os.path.join(p, "bin")
            if os.path.isdir(b): os.add_dll_directory(b); os.environ["PATH"] = b + os.pathsep + os.environ["PATH"]
        return True
    except Exception:
        return False

def main():
    src, out = sys.argv[1], sys.argv[2]
    model = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else "large-v3"
    wav = os.path.join(tempfile.gettempdir(), "nv_tr_%d.wav" % os.getpid())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
    from faster_whisper import WhisperModel
    m = None
    if gpu_env():
        try: m = WhisperModel(model, device="cuda", compute_type="float16"); print("GPU")
        except Exception as e: print("GPU فشل، المعالج:", e)
    if m is None: m = WhisperModel(model, device="cpu", compute_type="int8")
    segs, _ = m.transcribe(wav, language="ar", word_timestamps=True, vad_filter=True, beam_size=5)
    R = []
    for s in segs:
        R.append(dict(start=round(s.start, 3), end=round(s.end, 3), text=s.text.strip(),
                      words=[dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3)) for w in (s.words or [])]))
        print(f"{s.start:7.2f} {s.text.strip()}")
    json.dump(dict(segments=R), open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.remove(wav)

if __name__ == "__main__": main()
