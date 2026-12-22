from cfg import WD,SFX,PROJECT
import sys
import cv2,numpy as np,subprocess,json,re
from draw import out,A,OR,INK,WH,CR
im=cv2.imread(WD+"/fr/wall.png").astype(np.float32)
row=im[8:50,840:3000].mean(0);row=cv2.GaussianBlur(row[None],(0,0),60)[0]
bg=np.zeros((3840,2160,3),np.float32);Y=np.arange(3840)[:,None,None].astype(np.float32)
k=np.clip((Y-0)/1700,0,1);k=.28+.72*k*k*(3-2*k);dark=np.array([24,22,24],np.float32)
bg=row[None]*k+dark*(1-k)*.8; bg+=np.random.RandomState(1).randn(3840,2160,1)*1.2
cv2.imwrite(A+"bg.png",bg.clip(0,255).astype(np.uint8))
# تدرّج أعلى الجدار فوق لقطة الكام (من 1750 إلى 1980) عشان تختفي حافة اللقطة
q=np.clip((np.arange(3840)-1750)/230,0,1);al=255*(1-q*q*(3-2*q));cv2.imwrite(A+"wall_top.png",np.dstack([bg.clip(0,255),np.repeat(al[:,None],2160,1)]).astype(np.uint8))
# زر المتابعة (بدون نص: النص عنصر لحاله بدافنشي)
W,H=1180,400
def pill(sc,col,N,name):
    f=out(name,W,H)
    for i in range(N):
        s=sc(i/60);a=np.zeros((H,W),np.uint8);w,h=int(1060*s),int(270*s);x0,y0=(W-w)//2,(H-h)//2;r=h//2
        if h>4: cv2.rectangle(a,(x0+r,y0),(x0+w-r,y0+h),255,-1,cv2.LINE_AA);cv2.circle(a,(x0+r,H//2),r,255,-1,cv2.LINE_AA);cv2.circle(a,(x0+w-r,H//2),r,255,-1,cv2.LINE_AA)
        f.stdin.write(np.dstack([np.ones((H,W,3),np.uint8)*np.array(col,np.uint8),a]).tobytes())
    f.stdin.close();f.wait()
eb=lambda t:0 if t<=0 else 1 if t>.4 else 1+2.2*(t/.4-1)**3+1.2*(t/.4-1)**2
pill(eb,OR,52,"pill_a"); pill(lambda t:1-.09*np.sin(min(1,t/.2)*np.pi),INK,150,"pill_b")
# المؤشر: يدخل ويضغط
f=out("cursor",900,800);P=np.array([(0,0),(0,170),(42,134),(70,200),(100,187),(72,122),(126,118)],float)*1.35
for i in range(100):
    t=i/60;u=min(1,t/.62);u=1-(1-u)**3;x,y=700-u*330,620-u*330;s=1-.16*np.sin(np.clip((t-.68)/.2,0,1)*np.pi);al=min(1,t/.1)*(1 if t<1.35 else max(0,1-(t-1.35)/.25))
    a=np.zeros((800,900),np.uint8);q=((P*s+(x,y))*16).astype(np.int32);cv2.fillPoly(a,[q],255,cv2.LINE_AA,4);b=np.zeros_like(a);cv2.polylines(b,[q],True,255,14,cv2.LINE_AA,4)
    m=b[...,None]/255.;c=np.ones((800,900,3))*255*(1-m)+np.array(INK)*m;f.stdin.write(np.dstack([c,np.maximum(a,b)*al]).astype(np.uint8).tobytes())
f.stdin.close();f.wait()
