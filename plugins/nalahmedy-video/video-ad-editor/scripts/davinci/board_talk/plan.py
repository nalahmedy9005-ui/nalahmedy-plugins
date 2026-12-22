from cfg import WD,SFX,PROJECT
import json
FPS=60
R=json.load(open(WD+"/runs.json")); W=json.load(open(WD+"/segs.json",encoding="utf-8"))
SEG=[];t=0.0
sn=lambda x:round(x*30)/30
for i,(n,runs) in enumerate(R):
    m=[list(runs[0])]
    for a,b in runs[1:]:
        if a-m[-1][1]>.33: m.append([a,b])
        else: m[-1][1]=b
    for j,(a,b) in enumerate(m):
        s=sn(a-.07);e=sn(b+.12); 
        if i==len(R)-1 and j==len(m)-1: e=sn(b+1.0)
        SEG.append(dict(clip=n,s=s,e=e,T=round(t,4),line=i)); t=round(t+e-s,4)
TOTAL=t
def at(n,x):
    for g in SEG:
        if g["clip"]==n and g["s"]-.05<=x<=g["e"]+.05: return round(g["T"]+x-g["s"],3)
    raise Exception((n,x))
if __name__=="__main__":
    for g in SEG: print(g)
    print(TOTAL)
    for n in W:
        for s in W[n]:
            for w,a,b in s["w"]:
                try: print(n,at(n,a),w,end=" | ")
                except Exception: pass
        print()
