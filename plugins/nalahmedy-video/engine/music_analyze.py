import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8")
for f in sys.argv[1:]:
    raw = subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","22050","-f","f32le","-"],capture_output=True).stdout
    y = np.frombuffer(raw, np.float32); sr = 22050; hop = 512
    n = len(y)//hop; fr = y[:n*hop].reshape(n,hop); rms = np.sqrt((fr**2).mean(1)); db = 20*np.log10(rms+1e-9); t = np.arange(n)*hop/sr
    print("==", f, "dur %.2f" % (len(y)/sr))
    print("dB/sec:", " ".join(f"{s}:{db[(t>=s)&(t<s+1)].mean():.0f}" for s in range(int(len(y)/sr))))
    # onset strength: positive spectral flux
    S = np.abs(np.fft.rfft(fr*np.hanning(hop),axis=1)); fl = np.maximum(0, np.diff(np.log1p(S),axis=0)).sum(1); fl = np.r_[0,fl]
    thr = np.percentile(fl, 96); pk = [i for i in range(5,n-5) if fl[i]>thr and fl[i]==fl[i-5:i+6].max()]
    print("onsets:", " ".join(f"{t[i]:.2f}" for i in pk))
    # tempo via autocorr of flux
    a = np.correlate(fl-fl.mean(), fl-fl.mean(), 'full')[n-1:]; lags = np.arange(len(a))*hop/sr; sel=(lags>0.3)&(lags<1.5)
    L = lags[sel][np.argmax(a[sel])]; print("beat period %.3f -> %.1f bpm" % (L, 60/L))
    segs, _ = m.transcribe(f, vad_filter=True); print("whisper:", [(round(s.start,1), s.text) for s in segs])
