from cfg import WD,SFX,PROJECT
import sys
from scene import *
import soundfile as sf
import subprocess,glob,json,os
L0=SFX;AP=L0+"مكتبة_App_FX/SFX/";SK=L0+"سكل_المونتاج/SFX/"
SR=48000
def load(p):
    r=subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar","48000","-f","f32le","-"],capture_output=True,check=True).stdout;x=np.frombuffer(r,np.float32).astype(float)
    h=480;e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x),h)]);on=np.nonzero(e>e.max()*.03)[0];return x[on[0]*h:(on[-1]+1)*h]
def g(d,*n): return [load(d+f) for f in n]
pens=g(AP,"MarkerWrite_AP1.1247.mp3","MarkerWrite_AP1.1248.mp3","MarkerWrite_AP1.1249.mp3","MarkerWrite_AP1.1250.mp3","MarkerWrite_AP1.1251.mp3","MarkerWrite_AP1.1252.mp3","DryEraseMarker_AP1.1234.mp3","DryEraseMarker_AP1.1235.mp3")
ers=g(AP,"DryEraseBoard_AP1.1233.mp3","ChalkboardErase_S011OF.10.mp3","EraserErase_AP1.1239.mp3")
pops=g(AP,"MouthPop_AP1.1188.mp3","MouthPop_AP1.1189.mp3")+g(SK,"notifications/pop_high.mp3")
wh=g(SK,"swoosh_whoosh/swoosh_quick_low_whoosh.mp3","swoosh_whoosh/swoosh_tiny_whoosh.mp3","swoosh_whoosh/whip_swoosh.mp3")
ding=load(SK+"notifications/notification_bell.mp3");click=load(SK+"mouse/mouse_click.mp3");thud=load(AP+"BookHardCover_AP1.1227.mp3");imp=load(SK+"dramatic/heavy_dramatic_impact.mp3");chime=load(SK+"magic/chime_bells_upwards_charm.mp3");buzz=load(AP+"BuzzerButton_S08TE.315.mp3")
v=np.concatenate([sf.read(f)[0] for f in glob.glob(WD+"/assets/voice_0[1-9].wav")]);v=v.mean(1) if v.ndim>1 else v
e=np.array([np.sqrt((v[i:i+2400]**2).mean()) for i in range(0,len(v)-2400,2400)]);VR=np.median(e[e>e.max()*.06]);print("VREF",20*np.log10(VR))
OUT=[];n=[0]
def loud(x):
    w=4800
    if len(x)<w: return np.sqrt((x**2).mean())
    c=np.r_[0,np.cumsum(x**2)];return np.sqrt((c[w:]-c[:-w]).max()/w)
def put(kind,x,t,under,dur=None,what=""):
    x=np.array(x)
    if dur:
        k=int(dur*SR);x=np.resize(x,k) if len(x)<k else x[:k]
    x=x[:int(1.6*SR)].copy();a=min(len(x)//3,int(.05*SR));x[-a:]*=np.linspace(1,0,a);x[:96]*=np.linspace(0,1,96)
    x*=VR*10**(-under/20)/loud(x);x=np.clip(x,-.6,.6);n[0]+=1;f="sfx_%s_%s.wav"%("".join(chr(97+int(c)) for c in "%03d"%n[0]),kind)
    sf.write(WD+"/assets/"+f,np.c_[x,x],SR,subtype="PCM_24");OUT.append(dict(f=f,s=round(max(0,t),3),d=len(x)/SR,what=what))
put("whoosh",wh[0],0,12);put("whoosh",wh[2],1.5,8,what="board");put("thud",thud,1.79,6);put("impact",imp,1.79,12)
for i,t in enumerate(ER): put("erase",ers[i%3],t,9,.42,"erase");
ev=[(x["s"]+x["strokes"][0][3],max(a[3]+a[4] for a in x["strokes"]),x["name"],10) for x in E]+[(x["s"],x["s"]+x["rev"],x["label"],12) for x in X if not x["pop"]]
ev.sort();last=-1;i=0
for a,b,w,u in ev:
    if a<last-.08: continue
    put("pen",pens[i%8],a,u,max(.16,b-a if b-a>.0 and b>a and w not in[x["name"] for x in E] else b if b<2 else .5),w);last=a+OUT[-1]["d"];i+=1
for j,x in enumerate(x for x in X if x["pop"]): put("pop",pops[j%3],x["s"],11,what=x["label"])
S={x["name"]:x["s"] for x in E}
for j,p in enumerate(PH): put("shutter",wh[1],p["s"],12,what="take")
put("thud",thud,46.99,6,what="stamp");put("ding",ding,S["ok3"]+.3,10);put("ding",ding,S["good56"]+.15,9);put("buzz",buzz,S["bad55"],15,.25);put("chime",chime,S["spark"],14)
put("pop",pops[2],B,9,what="pill");put("click",click,PR,7);put("ding",ding,PR+.1,8)
json.dump(OUT,open(WD+"/sfx.json","w"));print(len(OUT))
