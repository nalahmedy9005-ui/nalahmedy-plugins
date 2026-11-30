from nv_env import WORK, SRC, native
import subprocess, numpy as np, sys
SR=8000
def load(f, stream, t0=0, dur=120):
    r=subprocess.run(["ffmpeg","-v","error","-ss",str(t0),"-t",str(dur),"-i",f,"-map",stream,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(r,np.float32)
def env(x):
    h=SR//200; x=x[:len(x)//h*h].reshape(-1,h); return np.sqrt((x**2).mean(1))
for i in (1,2,3,4):
    c=env(load(f"{SRC}/cam{i}.mkv","0:a:0",10,90))
    for s in range(3):
        sc=env(load(f"{SRC}/screen{i}.mkv",f"0:a:{s}",10,90))
        n=min(len(c),len(sc)); a=c[:n]-c[:n].mean(); b=sc[:n]-sc[:n].mean()
        if b.std()<1e-6: print(i,s,"silent"); continue
        cc=np.fft.irfft(np.fft.rfft(a,2*n)*np.conj(np.fft.rfft(b,2*n)))
        lag=int(np.argmax(cc)); lag = lag if lag<n else lag-2*n
        print(i,s,"lag_s",lag/200,"corr",cc.max()/(np.linalg.norm(a)*np.linalg.norm(b)))
