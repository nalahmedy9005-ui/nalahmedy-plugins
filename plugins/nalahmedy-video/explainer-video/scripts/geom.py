from nv_env import WORK, SRC, native
import subprocess, json, sys
from seg_common import *
s = session("u2net_human_seg")
def run_u2(rgb, size=320):
    x = cv2.resize(rgb, (size, size), interpolation=cv2.INTER_AREA).astype(np.float32)/255.0
    x = (x - [0.485,0.456,0.406])/[0.229,0.224,0.225]
    y = s.run(None, {s.get_inputs()[0].name: x.transpose(2,0,1)[None].astype(np.float32)})[0][0,0]
    y = (y-y.min())/(y.max()-y.min()+1e-6)
    return cv2.resize(y, (rgb.shape[1], rgb.shape[0]), interpolation=cv2.INTER_LINEAR)
W,H=960,540
out={}
for i in (1,2,3,4):
    p = subprocess.run(["ffmpeg","-v","error","-i",f"{SRC}/cam{i}.mkv","-vf",f"fps=0.5,scale={W}:{H}","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    fr = np.frombuffer(p,np.uint8).reshape(-1,H,W,3)
    rows=[]
    for k,f in enumerate(fr):
        m = run_u2(f) > 0.5
        ys,xs = np.where(m)
        if len(ys)==0: continue
        top = ys.min()
        # head = region from top to top+0.45*H ; columns of mask in band top..top+60
        band = m[top:top+int(0.12*H)]
        cx = np.where(band.any(0))[0]
        # head width at top+0.2H
        r = m[min(H-1,top+int(0.2*H))]; hx=np.where(r)[0]
        rows.append([k*2, int(top*4), int(cx.mean()*4), int(hx.min()*4) if len(hx) else -1, int(hx.max()*4) if len(hx) else -1])
    out[i]=rows
    a=np.array(rows); print(i, "n",len(a), "top med",np.median(a[:,1]), "p10",np.percentile(a[:,1],10), "cx med",np.median(a[:,2]), "hx",np.median(a[:,3]),np.median(a[:,4]))
json.dump(out,open("geom.json","w"))
