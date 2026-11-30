# Lists every visible change in a take: time, box (in 1456x819 coords), magnitude.
import subprocess, sys, numpy as np, json
W, H = 364, 205
SC = 1456 / W
def scan(name, fps=6):
    p = subprocess.run(['ffmpeg','-v','error','-i',__import__('os').environ.get('NV_EDIT_DIR','.')+f'/rec/{name}.ts','-vf',f'fps={fps},scale={W}:{H},format=gray','-f','rawvideo','-'],capture_output=True)
    a = np.frombuffer(p.stdout, np.uint8); n = len(a)//(W*H); a = a[:n*W*H].reshape(n,H,W).astype(np.int16)
    ev=[]; 
    for i in range(1,n):
        d = np.abs(a[i]-a[i-1])>18
        d[:6]=False
        c = int(d.sum())
        if c>=6:
            ys,xs=np.where(d)
            ev.append((round(i/fps,1),int(xs.min()*SC),int(ys.min()*SC),int(xs.max()*SC),int(ys.max()*SC),c))
    # merge adjacent
    out=[]
    for e in ev:
        if out and e[0]-out[-1][1]<=0.5:
            o=out[-1]; o[1]=e[0]; o[2]=min(o[2],e[1]);o[3]=min(o[3],e[2]);o[4]=max(o[4],e[3]);o[5]=max(o[5],e[4]);o[6]+=e[5]
        else: out.append([e[0],e[0],e[1],e[2],e[3],e[4],e[5]])
    return out, n/fps
for name in sys.argv[1:]:
    ev,d = scan(name)
    print(f'== {name} dur {d:.1f}')
    for e in ev: print(f'{e[0]:6.1f}-{e[1]:6.1f} box {e[2]:4d},{e[3]:3d} {e[4]:4d},{e[5]:3d} n{e[6]}')
