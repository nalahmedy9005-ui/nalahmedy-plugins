# -*- coding: utf-8 -*-
"""تنظيف عميق للصوت بـDeepFilterNet (ذكاء اصطناعي) — python deepclean.py <in> <out.wav> [--atten 30]
القراءة والكتابة بـffmpeg (مو torchaudio) عشان يشتغل مع نسخ torch الجديدة."""
import sys, types, subprocess
import numpy as np
# DeepFilterNet يستورد واجهة قديمة من torchaudio ما يحتاجها هنا ← بديل فاضي
for m in ("torchaudio.backend", "torchaudio.backend.common"):
    mod = types.ModuleType(m); mod.AudioMetaData = object; sys.modules.setdefault(m, mod)
import torch
from df.enhance import enhance, init_df

def main(src, out, atten=None):
    model, st, _ = init_df(log_level="ERROR")
    sr = st.sr()
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = torch.from_numpy(np.frombuffer(raw, np.float32).copy())[None]
    y = enhance(model, st, x, atten_lim_db=atten).squeeze(0).numpy().astype(np.float32)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", out], input=y.tobytes(), check=True)

if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], float(a[a.index("--atten") + 1]) if "--atten" in a else None)
