# رسم عناصر السبورة: كل عنصر ملف شفاف لحاله (خط ينرسم + قلم يمشي معه)
from cfg import WD,SFX,PROJECT
import cv2,numpy as np,subprocess,os,math,sys,json
from concurrent.futures import ThreadPoolExecutor
FPS=60;A=WD+"/assets/"
INK=(20,20,20);OR=(217,119,87);CR=(241,236,225);GR=(150,143,132);WH=(255,255,255)
def lerp(p,n=40):
    p=np.array(p,float);d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];u=np.linspace(0,d[-1],max(8,int(d[-1]/14)))
    return np.c_[np.interp(u,d,p[:,0]),np.interp(u,d,p[:,1])]
def L(*p): return lerp(p)
def curve(*p):
    p=np.array(p,float);q=np.r_[[2*p[0]-p[1]],p,[2*p[-1]-p[-2]]];o=[]
    for i in range(1,len(q)-2):
        for t in np.linspace(0,1,20,endpoint=False):
            a,b,c,d=q[i-1:i+3];o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    o.append(p[-1]);return lerp(o)
def ell(cx,cy,rx,ry,a0=-110,sweep=375,spiral=.06):
    a=np.radians(np.linspace(a0,a0+sweep,90));k=1+spiral*np.linspace(-.5,.5,90);return lerp(np.c_[cx+rx*k*np.cos(a),cy+ry*k*np.sin(a)])
def rect(x0,y0,x1,y1): return lerp([(x0,y0),(x1,y0+4),(x1-3,y1),(x0+3,y1-3),(x0-2,y0-6)])
def arrow(x0,y0,x1,y1,bend=0,h=60):
    mx,my=(x0+x1)/2-(y1-y0)*bend,(y0+y1)/2+(x1-x0)*bend;c=curve((x0,y0),(mx,my),(x1,y1))
    v=c[-1]-c[-5];g=math.atan2(v[1],v[0]);w=lambda s:(x1-h*math.cos(g+s*.55),y1-h*math.sin(g+s*.55))
    return [c,L(w(1),(x1,y1),w(-1))]
def seq(shapes,color=INK,w=15,t=0,dur=.6):
    ln=[np.hypot(*np.diff(s,axis=0).T).sum()+60 for s in shapes];S=sum(ln);o=[];a=t
    for s,l in zip(shapes,ln): d=dur*l/S;o.append((s,color,w,a,d*.94));a+=d
    return o
class R:
    def __init__(s): s.rng=np.random.RandomState(7);s.n=s.rng.randn(3,600,2)
RR=R()
def smooth(n):
    k=np.ones(9)/9;return np.c_[np.convolve(n[:,0],k,'same'),np.convolve(n[:,1],k,'same')]
NZ=[smooth(RR.n[i])*3.2 for i in range(3)]
def pen(img,al,x,y,col,k):
    g=math.radians(-52);u=np.array([math.cos(g),math.sin(g)]);v=np.array([-u[1],u[0]]);o=np.array([x,y])+u*(1-k)*260
    def q(a,b,wa,wb,c):
        P=np.array([o+u*a+v*wa,o+u*b+v*wb,o+u*b-v*wb,o+u*a-v*wa])*16;m=np.zeros(al.shape,np.uint8);cv2.fillConvexPoly(m,P.astype(np.int32),255,cv2.LINE_AA,4)
        m=m.astype(np.float32)/255*k;img[:]=img*(1-m[...,None])+np.array(c,np.float32)*m[...,None];al[:]=np.maximum(al,m)
    q(0,34,5,13,col);q(30,74,24,34,(60,57,53));q(74,360,36,36,(250,247,240));q(120,300,36.5,36.5,col);q(352,400,36,30,col)
def out(name,w,h): 
    return subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgba","-s",f"{w}x{h}","-r",str(FPS),"-i","-","-c:v","prores_ks","-profile:v","4444","-pix_fmt","yuva444p10le","-alpha_bits","16","-qscale:v","9","-threads","4","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-vf","scale=out_color_matrix=bt709:out_range=tv",A+name+".mov"],stdin=subprocess.PIPE)
def render(name,strokes,dur,usepen=True,fills=(),pad=60):
    P=np.vstack([s[0] for s in strokes]);x0,y0=P.min(0)-pad;x1,y1=P.max(0)+pad
    if usepen: x1+=270;y0-=330
    x0,y0=int(x0)//2*2,int(y0)//2*2;w=max(400,int(math.ceil((x1-x0)/2)*2));h=max(400,int(math.ceil((y1-y0)/2)*2))
    f=out(name,w,h);last=None;tend=max(s[3]+s[4] for s in strokes);base=np.array(strokes[0][1],np.float32)
    held={}
    for fr in range(int(round(dur*FPS))):
        t=fr/FPS;b=(fr//8)%3;done=t>tend+.2
        if done and b in held: f.stdin.write(held[b]);continue
        img=np.ones((h,w,3),np.float32)*base;al=np.zeros((h,w),np.float32);tip=None
        for fx in fills: fx(img,al,t,x0,y0)
        for pts,col,wd,t0,d in strokes:
            u=(t-t0)/max(d,.01)
            if u<=0: continue
            u=min(1,u);u=u*u*(3-2*u)*.5+u*.5
            q=pts+NZ[b][(np.arange(len(pts))+int(t0*37))%600]-(x0,y0);n=u*(len(q)-1);k=int(n);z=q[:k+1]
            if k<len(q)-1: z=np.vstack([z,q[k]+(q[k+1]-q[k])*(n-k)])
            m=np.zeros((h,w),np.uint8);cv2.polylines(m,[np.round(z*16).astype(np.int32)],False,255,int(wd),cv2.LINE_AA,4)
            m=m.astype(np.float32)/255;img=img*(1-m[...,None])+np.array(col,np.float32)*m[...,None];al=np.maximum(al,m)
            tip=(z[-1],col,t0+d)
        if usepen and tip is not None:
            k=1 if t<=tend else max(0,1-(t-tend)/.18)
            if k>0: pen(img,al,tip[0][0],tip[0][1],tip[1] if tip[1]!=GR else INK,k)
        raw=np.dstack([img,al*255]).clip(0,255).astype(np.uint8).tobytes()
        if done: held[b]=raw
        f.stdin.write(raw)
    f.stdin.close();f.wait()
    return dict(file=name+".mov",cx=x0+w/2,cy=y0+h/2)
# ---------- السبورة والممسحة
BX=(110,270,2050,1900)
def board():
    im=np.zeros((3840,2160,4),np.float32);Y,X=np.mgrid[0:3840,0:2160].astype(np.float32)
    def rr(x0,y0,x1,y1,r):
        dx=np.maximum(np.maximum(x0+r-X,X-(x1-r)),0);dy=np.maximum(np.maximum(y0+r-Y,Y-(y1-r)),0);return np.clip(r-np.hypot(dx,dy)+.5,0,1)
    def comp(m,c):
        nonlocal im
        c=np.broadcast_to(np.array(c,np.float32),(3840,2160,3));a=im[...,3:];m=m[...,None];na=m+a*(1-m)
        im=np.dstack([np.where(na>0,(c*m+im[...,:3]*a*(1-m))/np.maximum(na,1e-6),0),na])
    comp(cv2.GaussianBlur(rr(80,270,2080,2000,50),(0,0),38)*.55,(8,6,6))
    comp(rr(64,224,2096,1946,46),(34,32,31));comp(rr(76,234,2084,1936,38),(20,20,20));comp(rr(76,234,2084,300,38)*np.clip((250-Y)/14,0,1)*.5,(120,112,105))
    face=np.array(CR,np.float32)*np.ones((3840,2160,1),np.float32)
    comp(rr(110,270,2050,1900,16),face)
    comp(rr(330,1918,1830,1972,16),(46,43,41));comp(rr(330,1918,1830,1930,6),(92,86,80))
    for x,c in ((520,OR),(760,INK)): comp(rr(x,1884,x+200,1920,16),(250,247,240));comp(rr(x+140,1884,x+200,1920,16),c)
    comp(rr(1450,1862,1680,1920,12),(60,57,53));comp(rr(1450,1862,1680,1886,10),OR)
    o=np.dstack([im[...,:3],im[...,3]*255]).clip(0,255).astype(np.uint8);cv2.imwrite(A+"board.png",cv2.cvtColor(o,cv2.COLOR_RGBA2BGRA));return o
def board_in(o):
    f=out("board_in",2160,3840);N=30
    for i in range(N):
        t=i/FPS;y=-2050*(1-min(1,t/.2))**1.0 if t<.2 else -70*abs(math.sin((t-.2)*math.pi/.15))*math.exp(-(t-.2)*9)
        r=1.6*math.exp(-t*9)*math.cos(t*30) if t>=.2 else 1.2
        M=cv2.getRotationMatrix2D((1080,230),r,1);M[1,2]+=y;k=o.astype(np.float32);k[...,:3]*=k[...,3:]/255
        q=cv2.warpAffine(k,M,(2160,3840));a=np.maximum(q[...,3:],1e-3)/255;q[...,:3]=np.where(q[...,3:]>.5,q[...,:3]/a,0);f.stdin.write(q.clip(0,255).astype(np.uint8).tobytes())
    f.stdin.close();f.wait()
def erase(o):
    x0,y0,x1,y1=BX;w,h=x1-x0,y1-y0;f=out("erase",w,h);N=26;m=np.zeros((h,w),np.uint8);K=5
    path=[]
    for i in range(K): yy=h*(i+.5)/K;path+=[(w+120,yy),(-120,yy+40)] if i%2==0 else [(-120,yy),(w+120,yy+40)]
    p=lerp(path);face=o[y0:y1,x0:x1,:3].astype(np.float32);pv=0
    for i in range(N):
        k=int(min(1,(i+1)/(N-2))*(len(p)-1));cv2.polylines(m,[p[pv:k+1].astype(np.int32)],False,255,int(h/K*1.3),cv2.LINE_AA);pv=k
        if i>=N-3: m[:]=255
        img=face.copy();al=m.astype(np.float32)/255
        if i<N-2:
            c=p[k];d=p[k]-p[max(0,k-3)];g=math.degrees(math.atan2(d[1],d[0]))*.15+78
            for (ww,hh,ox,col) in ((400,190,14,(120,112,104)),(400,170,0,(60,57,53)),(400,96,-34,OR)):
                b=cv2.boxPoints(((c[0]+ox,c[1]+ox),(ww,hh),g));mm=np.zeros((h,w),np.uint8);cv2.fillConvexPoly(mm,(b*16).astype(np.int32),255,cv2.LINE_AA,4);mm=mm.astype(np.float32)/255
                img=img*(1-mm[...,None])+np.array(col,np.float32)*mm[...,None];al=np.maximum(al,mm)
        f.stdin.write(np.dstack([img,al*255]).clip(0,255).astype(np.uint8).tobytes())
    f.stdin.close();f.wait()
