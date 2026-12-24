from cfg import WD,SFX,PROJECT
import sys,time
from rs import *
from scene import *
import json,glob
LIM=float(sys.argv[2]) if len(sys.argv)>2 else 999
NAME=sys.argv[1]
p=pm.GetCurrentProject();assert p.GetName()==PROJECT,p.GetName()
mp=p.GetMediaPool();root=mp.GetRootFolder();resolve.OpenPage("edit")
POS=json.load(open(WD+"/pos.json"));SF=json.load(open(WD+"/sfx.json"));TW,TH=2160.,3840.
F=lambda t:int(round(t*60))
have={c.GetName():c for c in root.GetClipList()}
CH=["arrow_s","arrow_o","under7","num1","num2","num3","eye","lens","codevid","ok3","stamp","spark","under14"]
if "swap" in sys.argv:
    for i in range(p.GetTimelineCount(),0,-1): mp.DeleteTimelines([p.GetTimelineByIndex(i)])
    print("del",mp.DeleteClips([have[n+".mov"] for n in CH if n+".mov" in have]));have={c.GetName():c for c in root.GetClipList()}
files=[f.replace("\\","/") for f in glob.glob(WD+"/assets/*.*")+glob.glob(WD+"/src/*.mp4")]
new=[f for f in files if f.split("/")[-1] not in have]
for i in range(0,len(new),20): mp.ImportMedia(new[i:i+20])
by={c.GetName():c for c in root.GetClipList()};print("media",len(by),[f for f in files if f.split("/")[-1] not in by])
for n in [x["name"] for x in E]+["board_in","erase","pill_a","pill_b","cursor"]: by[n+".mov"].SetClipProperty("Alpha mode","Straight")
by["wall_top.png"].SetClipProperty("Alpha mode","Straight")
for i in range(p.GetTimelineCount(),0,-1):
    t=p.GetTimelineByIndex(i)
    if t.GetName() in (NAME,"TEST"): mp.DeleteTimelines([t])
tl=mp.CreateEmptyTimeline(NAME);p.SetCurrentTimeline(tl);t0=tl.GetStartFrame()
NV=["الجدار","المقدّم","تدرّج","السبورة"]+["رسم %d"%i for i in range(1,13)]+["نص %d"%i for i in range(1,17)]+["الممسحة","الكابشن","المؤشر"]
NA=["صوت المقدّم","قلم","مؤثرات 1","مؤثرات 2","مؤثرات 3"]
while tl.GetTrackCount("video")<len(NV): tl.AddTrack("video")
while tl.GetTrackCount("audio")<len(NA): tl.AddTrack("audio","stereo")
for i,n in enumerate(NV): tl.SetTrackName("video",i+1,n)
for i,n in enumerate(NA): tl.SetTrackName("audio",i+1,n)
busy={};bad=[]
def free(rng,a,b,typ="v"):
    for k in rng:
        if all(b<=x or a>=y for x,y in busy.get((typ,k),[])): busy.setdefault((typ,k),[]).append((a,b));return k
def clip(f,trk,s,e,cx=1080,cy=1920,z=1.0,label=None,src=0,fps=60):
    it=by[f];a=F(s);d=F(e)-a
    r=mp.AppendToTimeline([{"mediaPoolItem":it,"startFrame":int(round(src*fps)),"endFrame":int(round(src*fps+d*fps/60)),"trackIndex":trk,"recordFrame":t0+a,"mediaType":1}])
    if not r or not r[0]: bad.append(("append",f,s));return None
    r=r[0]
    if r.GetDuration() is None: bad.append(('none',f,s,trk));print('NONE',f,s,trk);return r
    if r.GetDuration()!=d: r.SetEnd(t0+a+d)
    if r.GetDuration()!=d: bad.append(("dur",f,s,d,r.GetDuration()))
    w,h=[float(x) for x in it.GetClipProperty("Resolution").split("x")]
    r.SetProperty("ZoomX",z);r.SetProperty("ZoomY",z);r.SetProperty("Pan",(cx-TW/2)*TW/w);r.SetProperty("Tilt",-(cy-TH/2)*TH/h);r.SetName(label or f);return r
def aud(f,trk,s,src=0,d=None):
    q={"mediaPoolItem":by[f],"trackIndex":trk,"recordFrame":t0+F(s),"mediaType":2}
    if d is not None: q.update(startFrame=F(src),endFrame=F(src+d))
    r=mp.AppendToTimeline([q])
    if not r or not r[0]: bad.append(("aud",f,s))
    elif d is not None and abs(r[0].GetDuration()-F(d))>1: bad.append(("adur",f,s,F(d),r[0].GetDuration()))
CDL={"NodeIndex":"1","Slope":"1.28 1.25 1.23","Offset":"-0.012 -0.012 -0.010","Power":"0.94 0.95 0.96","Saturation":"1.12"}
END=min(TOTAL,LIM)
b=clip("bg.png",1,0,END,label="الجدار");b.SetCDL(CDL)
HX=[308,317,322,317,319,313,312,312,312,316,320,318,327,315,315,315,306,321,320,316,314];HT=[85,52,60,62,60,63,60,62,62,60,58,58,63,56,56,56,63,62,62,63,64]
clipstart={}
for i,g in enumerate(SEG):
    if g["T"]>=LIM: break
    e=SEG[i+1]["T"] if i+1<len(SEG) else TOTAL
    z=1.78 if i==0 else (1.0 if i%2 else 1.1)
    cx=1080+(1920-HX[i]*6)*z;cy=1920 if i==0 else 2070+(1080-HT[i]*6)*z
    r=clip("cam_%s.mp4"%g["clip"],2,g["T"],min(e,END),cx,cy,z,"المقدّم %02d"%(i+1),g["s"],30);r.SetCDL(CDL)
    s0=min(x["s"] for x in SEG if x["clip"]==g["clip"]);aud("voice_%s.wav"%g["clip"],1,g["T"],g["s"],min(e,END)-g["T"])
r=clip("wall_top.png",3,SEG[1]["T"],END,label="تدرّج الجدار");r.SetCDL(CDL)
clip("board_in.mov",4,1.6,2.1,label="السبورة تنزل");clip("board.png",4,2.1,END,label="السبورة")
for x in PH:
    if x["s"]<LIM: k=free(range(5,17),F(x["s"]),F(x["e"]));r=clip(x["n"]+".png",k,x["s"],x["e"],x["cx"],x["cy"],1,"محاولة");r.SetFades({"FadeIn":8,"FadeOut":0})
for x in CL:
    if x["s"]<LIM: k=free(range(5,17),F(x["s"]),F(x["e"]));r=clip(x["n"]+".mov",k,x["s"],x["e"],x["cx"],x["cy"],1,x["n"]);r.SetFades({"FadeIn":6,"FadeOut":0})
for x in sorted(E,key=lambda q:q["s"]):
    if x["s"]>=LIM: continue
    k=free(range(5,17),F(x["s"]),F(x["e"]))
    if k is None: bad.append(("NO TRACK",x["name"]));continue
    q=POS[x["name"]];clip(q["file"],k,x["s"],x["e"],q["cx"],q["cy"],1,"رسم "+x["name"])
for t in ER:
    if t<LIM: clip("erase.mov",33,t,t+26/60,1080,1085,1,"ممسحة")
if LIM>63:
    clip("pill_a.mov",14,B,PR+.05,1080,1430,1,"زر المتابعة");clip("pill_b.mov",14,PR+.05,TOTAL,1080,1430,1,"زر بعد الضغط");clip("cursor.mov",35,PR-.72,min(TOTAL,PR-.72+100/60),1410,1600,1,"المؤشر")
for x in SF:
    if x["s"]<LIM:
        k=2 if "_pen" in x["f"] and free([2],F(x["s"]),F(x["s"]+x["d"])+1,"a") else free([3,4,5],F(x["s"]),F(x["s"]+x["d"])+1,"a")
        if k is None: bad.append(("NO ATRACK",x["f"]));continue
        aud(x["f"],k,x["s"])
print("clips done",bad,flush=True)
def park():
    f=F(TOTAL+20);s=f//60;tl.SetCurrentTimecode("01:%02d:%02d:%02d"%(s//60,s%60,f%60))
_FONTS = None
def pick_font(font, style):
    # الخط غير مثبت بدافنشي؟ يرجع لخط عربي مثبت بدل ما يطلع النص فاضي
    global _FONTS
    if _FONTS is None:
        try: _FONTS = resolve.Fusion().FontManager.GetFontList() or {}
        except Exception: _FONTS = {}
    if not _FONTS or font in _FONTS: return font, style
    for f in ("Tajawal", "Cairo", "Arial"):
        if f in _FONTS:
            st = _FONTS[f]; return f, next((s for s in (style, "Black", "Bold", "Regular") if s in st), list(st)[0])
    return font, style
def title(x,s,e,first,trk):
    park();it=tl.InsertFusionTitleIntoTimeline("Text+");it.SetPosition({"trackIndex":trk,"startFrame":t0+F(s)});d=F(e)-F(s)
    it.SetEnd(t0+F(e))
    c=it.GetFusionCompByIndex(1);tp=[v for v in c.GetToolList(False).values() if v.GetAttrs()["TOOLS_RegID"]=="TextPlus"][0]
    lat=x["lat"];S=x["em"]/TW;fn,st=pick_font("Tajawal" if lat else "KOMission",x.get("style","Black"))
    for k,v in dict(StyledText=x["text"],Font=fn,Style=st,Red1=x["col"][0]/255,Green1=x["col"][1]/255,Blue1=x["col"][2]/255,Size=S,Center={1:x["cx"]/TW,2:1-x["cy"]/TH}).items(): tp.SetInput(k,v)
    if x.get("anchor",1)!=1: tp.SetInput("HorizontalLeftCenterRight",1 if x["anchor"]==2 else -1)
    if x.get("shadow"): tp.SetInput("Enabled3",1);tp.SetInput("Softness3",1);tp.SetInput("SoftnessX3",6);tp.SetInput("SoftnessY3",6);tp.SetInput("Offset3",{1:.008,2:-.008})
    if first and x["pop"]:
        tp.AddModifier("Size","BezierSpline");tp.SetInput("Size",S*.4,0);tp.SetInput("Size",S*1.12,7);tp.SetInput("Size",S,13)
    elif first and x["rev"]:
        m=c.AddTool("RectangleMask");m.SetInput("Width",3.0);m.SetInput("Height",1.0);m.SetInput("SoftEdge",.004);tp.ConnectInput("EffectMask",m);m.AddModifier("Center","XYPath");pa=m.Center.GetConnectedOutput().GetTool();pa.SetInput("Y",.5);pa.AddModifier("X","BezierSpline")
        n=len(x["text"]);hw=(n*.31 if lat else n*.16)*x["em"]/TW+.02;c0=x["cx"]/TW
        if x.get("anchor",1)==2: a,b=c0+.02,c0-2*hw
        else: a,b=(c0-hw,c0+hw) if lat else (c0+hw,c0-hw)
        o=-1.5 if lat else 1.5;pa.SetInput("X",a+o,0);pa.SetInput("X",b+o,max(6,F(x["rev"])))
    it.SetName(x["label"])
    if it.GetStart()-t0!=F(s) or it.GetDuration()!=d: bad.append(("title",x["label"],F(s),it.GetStart()-t0,d,it.GetDuration()))
CP=[(0,.88,"وقف وقف"),(.9,1.6,"خلنا نشمّر"),(6.35,8.42,"بس أول، وش الفرق بين موديلات كلود؟"),(36.35,37.95,"عطيتهم لقطة أعيد الكلام"),(38.0,40.1,"والاثنين اختاروا المحاولة الصح"),(40.5,42.55,"بس 5.5 كتب الكابشن"),(43.3,45.0,"و5.6 كتبه"),(45.95,46.7,"وشوف الفرق"),(51.65,52.4,"في لقطاتي"),(53.2,54.3,"لمزيد من المحتوى"),(55.6,57.6,"راح أشرح لك كيف تمنتج فيديو"),(57.65,58.7,"عن طريق كلود"),(61.05,61.45,"كان معكم"),(62.15,63.3,"ونشوفكم على خير")]
XX=[dict(label="هوك 1",text="Opus 5.6",s=0,e=1.68,cx=1080,cy=330,em=400,col=CR,lat=True,rev=0,pop=False,shadow=1),dict(label="هوك 2",text="يمنتج أفضل من 5.5؟",s=0,e=1.68,cx=1080,cy=690,em=440,col=CR,lat=False,rev=0,pop=False,shadow=1)]+X
XX+=[dict(label="+ متابعة",text="+ متابعة",s=B+.12,e=PR+.05,cx=1080,cy=1432,em=170,col=WH,lat=True,rev=0,pop=True),dict(label="تمت المتابعة",text="تمت المتابعة",s=PR+.05,e=TOTAL,cx=1080,cy=1432,em=160,col=WH,lat=True,rev=0,pop=False)]
n=0;T1=time.time()
for x in sorted(XX,key=lambda q:q["s"]):
    if x["s"]>=LIM: continue
    e=min(x["e"],END);k=free(range(17,33),F(x["s"]),F(e))
    if k is None: bad.append(("NO TTRACK",x["label"]));continue
    a=x["s"];fst=True
    while F(e)-F(a)>0:
        b_=e;title(x,a,b_,fst,k);a=b_;fst=False;n+=1
for s,e,t in CP:
    if s<LIM: title(dict(label=t,text=t,cx=1080,cy=3270,em=210 if s<1.6 else 150,col=WH,lat=True,style="Bold",rev=0,pop=False,shadow=1),s,min(e,END),True,34);n+=1
pm.SaveProject();print("titles",n,"%.0fs"%(time.time()-T1),bad)
