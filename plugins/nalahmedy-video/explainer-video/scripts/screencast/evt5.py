# activity ranges near a point (1456 frame) for the round 5 shots + moments when the Claude panel is hidden
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from nv_env import EDIT
import subprocess, numpy as np
K=3840/1456
def series(n,x,y,b=40):
    cx,cy=int(x*K),int(y*K); B=int(b*K); x0,y0=max(0,cx-B),max(0,cy-B)
    p=subprocess.run(['ffmpeg','-v','quiet','-i',f'{EDIT}/rec/{n}.ts','-vf',f'fps=10,crop={2*B}:{2*B}:{x0}:{y0},scale=32:32,format=gray','-f','rawvideo','-'],capture_output=True)
    return np.frombuffer(p.stdout,np.uint8).reshape(-1,32,32).astype(np.int16)
def act(n,x,y,b=40,th=1.5):
    a=series(n,x,y,b); d=np.abs(np.diff(a,axis=0)).mean(axis=(1,2)); ev=[];last=-9
    for i,v in enumerate(d):
        if v>th:
            if i-last>4: ev.append([i/10,i/10])
            else: ev[-1][1]=i/10
            last=i
    return ' '.join(f'{p:.1f}-{q:.1f}' if q>p else f'{p:.1f}' for p,q in ev)
def hidden(n):
    a=series(n,1300,60,30); m=np.median(a,axis=0); d=np.abs(a-m).mean(axis=(1,2)); ev=[];last=-9
    for i,v in enumerate(d):
        if v>6:
            if i-last>2: ev.append([i/10,i/10])
            else: ev[-1][1]=i/10
            last=i
    return ' '.join(f'{p:.1f}-{q:.1f}' for p,q in ev)
Q={'n1_drag':[(166,92),(370,540),(216,92)],'n2_jkl':[(73,337,25,1)],'n4_silence':[(500,540),(193,8),(212,201),(421,212),(730,400),(786,362,15),(786,406,15),(802,445,20),(850,540)],
'n5_trim':[(1316,540),(1170,540),(516,310,15),(727,540),(610,540)],'n6_audio':[(925,514),(925,579),(881,531),(920,595)],'n7_insert':[(166,92),(830,160),(800,270,30),(591,310,15),(365,540),(392,345,12),(666,310,15)],'n8_export':[(720,400),(633,372),(558,424),(892,496,20)]}
for n,ps in Q.items():
    for p in ps:
        print(n,p[:2],act(n,p[0],p[1],*(p[2:3] or [40]),th=(p[3] if len(p)>3 else 1.5)))
for n in ('n1_drag','n2_jkl','n4_silence','n5_trim','n6_audio','n7_insert','n8_export','n9_dzoom','n10_preset'): print('hidden',n,hidden(n))
