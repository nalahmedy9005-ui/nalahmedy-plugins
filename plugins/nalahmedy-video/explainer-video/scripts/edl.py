from nv_env import WORK, SRC, native
# EDL in cam-source seconds -> frames; refine edges to quiet points
import subprocess, numpy as np, json
SR=16000
def env(i):
    r=subprocess.run(["ffmpeg","-v","error","-i",f"{SRC}/cam{i}.mkv","-vn","-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
    x=np.frombuffer(r,np.float32); h=SR//100
    return 20*np.log10(np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1))+1e-9)
E={i:env(i) for i in (1,2,3,4)}
# (name, cam, start_word, end_word, mode)
SEG=[("C1",1,2.84,294.99,"intro"),("C2",2,5.48,517.45,"box"),("C3",3,3.46,243.11,"box"),
     ("C4",4,21.48,238.89,"box"),("END",4,414.26,511.26,"full"),("BTS",4,512.12,534.13,"full")]
out=[]
for n,c,a,b,mode in SEG:
    e=E[c]; floor=np.percentile(e,10); thr=floor+10
    # in: walk back from a-0.1 to find speech onset, then pad 0.25
    k=int(a*100)
    lo=max(0,k-120); seg=e[lo:k+30]
    # earliest frame in window after which energy stays above thr = onset
    on=k-40
    for j in range(k-5, k-120, -1):
        if j>10 and all(e[j-10:j]<thr): on=j; break
    tin=max(0,on/100-0.20)
    k=int(b*100); hi=min(len(e)-1,k+150)
    off=k
    for j in range(k-30,hi):
        if e[j]<thr and all(e[j:j+20]<thr): off=j; break
    tout=min(len(e)/100-0.05, off/100+0.45)
    fi,fo=round(tin*30),round(tout*30)
    out.append(dict(name=n,cam=c,fin=fi,fout=fo,mode=mode))
    print(n,c,f"{a:.2f}->{tin:.2f}  {b:.2f}->{tout:.2f}  frames {fi}-{fo} dur {(fo-fi)/30:.1f}")
json.dump(out,open("edl.json","w"),indent=1)
print("total", sum(o['fout']-o['fin'] for o in out)/30/60, "min")
