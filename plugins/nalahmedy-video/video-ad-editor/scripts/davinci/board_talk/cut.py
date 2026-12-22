from cfg import WD,SFX,PROJECT
import wave,numpy as np,json
P=[("01",7.02,8.57),("01",9.19,13.54),("02",40.68,43.49),("03",31.40,34.35),("04",70.75,73.19),("05",8.74,10.79),("06",22.05,28.27),("07",9.82,13.33),("08",68.20,71.29),("09",27.5,30.1),("10",19.54,22.60),("11",64.54,68.48),("12",16.21,22.82),("13",51.45,57.22),("14",62.57,73.51)]
out=[]
for i,(n,s,e) in enumerate(P):
    f=wave.open(f"{WD}/wav/{n}.wav");a=np.frombuffer(f.readframes(-1),np.int16).astype(float)/32768
    h=160;r=np.array([20*np.log10(np.sqrt((a[k:k+320]**2).mean())+1e-7) for k in range(0,len(a)-320,h)])
    on=np.nonzero(r[int((s-.15)*100):int((e+.3)*100)]>-47)[0]+int((s-.15)*100)
    runs=[];st=on[0];pv=on[0]
    for k in on[1:]:
        if k-pv>22: runs.append((st,pv)); st=k
        pv=k
    runs.append((st,pv)); runs=[(x/100,y/100+.02) for x,y in runs]
    print(n,[(round(x,2),round(y,2)) for x,y in runs])
    out.append([n,runs])
json.dump(out,open(WD+"/runs.json","w"))
