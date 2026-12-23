# بطاقة فيديو تطيح على السبورة (جاذبية + نطة صغيرة + ميلان) بإطار أبيض وظل. تُستخدم للعرضي والشورت
import cv2,numpy as np,subprocess,math
from draw import out
import draw
def drop(t):   # (إزاحة نسبية للأعلى، زاوية)
    if t<.24: return -(1-(t/.24)**2),-5*(1-t/.24)
    u=t-.24;return -.028*abs(math.sin(u*math.pi/.16))*math.exp(-u*9),1.6*math.exp(-u*9)*math.cos(u*24)
def card(name,src,ss,dur,w,h,cx,cy,A_,H,pre=0,rot=0,bd=18):
    pad=70;cw=(w+2*bd+2*pad+90)//2*2;top=0;bot=int(min(H,cy+h/2+bd+pad+60))//2*2;ch=bot-top;N=int(round(dur*60))
    r=subprocess.Popen(["ffmpeg","-v","error","-ss","%.3f"%ss,"-i",src,"-vf","fps=60,scale=%d:%d:force_original_aspect_ratio=increase:flags=lanczos,crop=%d:%d"%(w,h,w,h),"-frames:v",str(N),"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
    draw.A=A_;f=out(name,cw,ch);W_,H_=w+2*bd,h+2*bd;fr=None
    sh=np.zeros((H_+2*pad,W_+2*pad),np.float32);sh[pad+14:pad+14+H_,pad:pad+W_]=.42;sh=cv2.GaussianBlur(sh,(0,0),20)
    for i in range(N):
        b=r.stdout.read(w*h*3)
        if len(b)==w*h*3: fr=np.frombuffer(b,np.uint8).reshape(h,w,3)
        im=np.zeros((H_+2*pad,W_+2*pad,4),np.float32);im[...,:3]=15;im[...,3]=sh
        c=im[pad:pad+H_,pad:pad+W_];c[...,:3]=252;c[...,3]=1;c[bd:bd+h,bd:bd+w,:3]=fr
        y,g=drop(pre+i/60);g+=rot;M=cv2.getRotationMatrix2D(((W_+2*pad)/2,(H_+2*pad)/2),g,1);M[0,2]+=cw/2-(W_+2*pad)/2;M[1,2]+=cy-top-(H_+2*pad)/2+y*(cy+h/2+80)
        im[...,:3]*=im[...,3:];q=cv2.warpAffine(im,M,(cw,ch),flags=cv2.INTER_LINEAR);a=q[...,3:];q[...,:3]=np.where(a>1e-3,q[...,:3]/np.maximum(a,1e-3),0);q[...,3]*=255
        f.stdin.write(q.clip(0,255).astype(np.uint8).tobytes())
    f.stdin.close();f.wait();r.stdout.close();r.wait();return dict(file=name+".mov",cx=cx,cy=top+ch/2)
