# كتابة يد حقيقية: القلم يمشي على هيكل الحرف ويكشف الحرف الأصلي (خط رقعة) ضربة ضربة
import numpy as np,cv2,subprocess,math,os,tempfile
from skimage.morphology import skeletonize
from scipy.spatial import cKDTree
from cfg import WD
from draw import *
import draw
FONTS=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../../../motion/fonts"))
FONTS_TMP=WD+"/fr"
def _prep():
    import shutil
    os.makedirs(WD+"/fonts",exist_ok=True);os.makedirs(FONTS_TMP,exist_ok=True)
    for s,n in((FONTS+"/ArefRuqaa-Bold.ttf","ruqaab.ttf"),("C:/Windows/Fonts/Inkfree.ttf","ink.ttf")):
        if os.path.exists(s) and not os.path.exists(WD+"/fonts/"+n): shutil.copy(s,WD+"/fonts/"+n)
N8=[(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)]
def comp_strokes(sk,rtl):
    P={(y,x) for y,x in zip(*np.nonzero(sk))};nb=lambda p:[(p[0]+a,p[1]+b) for a,b in N8 if (p[0]+a,p[1]+b) in P];left=set(P);res=[]
    ends=[p for p in P if len(nb(p))==1];key=(lambda p:-p[1]+.25*p[0]) if rtl else (lambda p:p[1]+.25*p[0])
    while left:
        c=[p for p in ends if p in left] or list(left);p=min(c,key=key);path=[p];left.discard(p)
        while True:
            q=[z for z in nb(path[-1]) if z in left]
            if not q: break
            if len(path)>6:
                d=np.subtract(path[-1],path[-7]);d=d/(np.hypot(*d)+1e-6);z=max(q,key=lambda z:np.dot(np.subtract(z,path[-1])/np.hypot(*np.subtract(z,path[-1])),d))
            else: z=q[0]
            for w in q:
                if w!=z and abs(w[0]-z[0])+abs(w[1]-z[1])==1: left.discard(w)
            path.append(z);left.discard(z)
        if len(path)>26 or not res: res.append(np.array([(x,y) for y,x in path],float))
    return res
def raster(text,font):
    _prep()
    f=tempfile.NamedTemporaryFile("w",suffix=".ass",dir=FONTS_TMP,delete=False,encoding="utf-8")
    f.write("[Script Info]\nPlayResX: 5200\nPlayResY: 1100\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Italic, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: D,%s,520,&H00FFFFFF,&H00000000,&H00000000,%d,0,1,0,0,5,0,0,0,1\n[Events]\nFormat: Layer, Start, End, Style, Text\nDialogue: 0,0:00:00.00,0:00:09.00,D,%s\n"%(("Aref Ruqaa",-1,text) if font=="ar" else ("Ink Free",0,text)));f.close()
    r=subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=black:s=5200x1100","-vf","ass=%s:fontsdir=../fonts:shaping=complex"%os.path.basename(f.name),"-frames:v","1","-f","rawvideo","-pix_fmt","gray","-"],cwd=FONTS_TMP,capture_output=True);os.remove(f.name)
    if len(r.stdout)<5200*1100: raise RuntimeError(r.stderr[-300:])
    return np.frombuffer(r.stdout,np.uint8).reshape(1100,5200)
def write(text,cx,cy,k,col=INK,t=0,d=.6,font="ar"):
    """k = حجم الخط بالبكسل (em)"""
    im=raster(text,font)
    if font!="ar": im=cv2.dilate(im,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)))
    rtl=font=="ar";a=(im>110).astype(np.uint8);n,l,st,ce=cv2.connectedComponentsWithStats(a,8);C=[(i,*st[i]) for i in range(1,n) if st[i][4]>40]
    big=max(c[5] for c in C);main=[c for c in C if max(c[3],c[4])>150 or c[5]>.35*big];main=main or C;dots=[c for c in C if c not in main]
    main.sort(key=lambda c:-(c[1]+c[3]) if rtl else c[1]);S=[]
    for m in main:
        S+=comp_strokes(skeletonize(l==m[0]),rtl)
        for c in dots:
            x,y=ce[c[0]]
            if m is min(main,key=lambda q:max(q[1]-x,x-q[1]-q[3],0)*4+abs(x-q[1]-q[3]/2)*.01):
                w=max(8,c[3]*.3);S.append(np.array([(x+w,y-w*.3),(x,y),(x-w,y+w*.3)]) if c[3]<90 else comp_strokes(skeletonize(l==c[0]),rtl)[0])
    x0=min(c[1] for c in C);x1=max(c[1]+c[3] for c in C);y0=min(c[2] for c in C);y1=max(c[2]+c[4] for c in C);s=k/520;w,h=int((x1-x0)*s)+4,int((y1-y0)*s)+4
    g=cv2.resize(im[y0:y1,x0:x1],(w-4,h-4),interpolation=cv2.INTER_AREA);g=cv2.copyMakeBorder(g,2,2,2,2,cv2.BORDER_CONSTANT)
    S=[lerp((p-(x0,y0))*s+2) for p in S];ln=[np.hypot(*np.diff(p,axis=0).T).sum()+70*s*2 for p in S];tot=sum(ln);pts=[];tm=[];u=t
    for p,q in zip(S,ln): e=d*q/tot;pts.append(p);tm.append(np.linspace(u+e*.12,u+e*.95,len(p)));u+=e
    A=np.vstack(pts);B=np.concatenate(tm);T=np.full((h,w),1e9,np.float32);yy,xx=np.nonzero(g>0);T[yy,xx]=B[cKDTree(A).query(np.c_[xx,yy])[1]]
    return dict(x=cx-w/2,y=cy-h/2,w=w,h=h,g=g.astype(np.float32)/255,T=T,A=A,B=B,col=col,t=t,e=t+d)
def bbox(I): return min(i["x"] for i in I),min(i["y"] for i in I),max(i["x"]+i["w"] for i in I),max(i["y"]+i["h"] for i in I)
def frame(I,t,x0,y0,w,h,usepen=True):
    im=np.ones((h,w,3),np.float32)*np.array(I[0]["col"],np.float32);al=np.zeros((h,w),np.float32);tip=None;end=max(i["e"] for i in I)
    for i in I:
        if t<=i["t"]: continue
        a=i["g"]*np.clip((t-i["T"])/.03,0,1);X,Y=int(i["x"]-x0),int(i["y"]-y0);s=np.s_[Y:Y+i["h"],X:X+i["w"]];al[s]=np.maximum(al[s],a);im[s][a>0]=i["col"]
        k=min(len(i["B"])-1,int(np.searchsorted(i["B"],t)));tip=(i["A"][k]+(X,Y),i["col"])
    if usepen and tip is not None:
        k=1 if t<=end else max(0,1-(t-end)/.18)
        if k>0: pen(im,al,tip[0][0],tip[0][1],tip[1],k)
    return np.dstack([im,al*255]).clip(0,255).astype(np.uint8)
def render_hand(name,I,A_,pre=0):
    """يصدّر <name>.mov (الكتابة + القلم) و<name>_h.png (بعد ما يخلص). pre = يبدأ والقلم ماشي من قبل"""
    x0,y0,x1,y1=bbox(I);x0-=40;y0-=330;x1+=290;y1+=40;x0,y0=int(x0)//2*2,int(y0)//2*2;w,h=int((x1-x0)/2)*2+2,int((y1-y0)/2)*2+2;end=max(i["e"] for i in I);N=int(round((end-pre+.25)*60))
    draw.A=A_;f=out(name,w,h)
    for q in range(N): f.stdin.write(frame(I,pre+q/60,x0,y0,w,h).tobytes())
    f.stdin.close();f.wait();z=frame(I,1e8,x0,y0,w,h,False);cv2.imwrite(A_+name+"_h.png",cv2.cvtColor(z,cv2.COLOR_RGBA2BGRA));return dict(file=name+".mov",cx=x0+w/2,cy=y0+h/2,split=N/60)
