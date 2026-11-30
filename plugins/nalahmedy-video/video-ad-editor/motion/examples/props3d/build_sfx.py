import json,os,subprocess,sys,numpy as np
SR=48000
SFX = os.environ.get('NV_SFX_DIR') or sys.exit('Set NV_SFX_DIR to your sound effects folder')
TL=json.load(open('timeline.json',encoding='utf-8'));DUR=TL['duration']+.3
def load(p):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True)
    return np.frombuffer(r.stdout,np.float32).reshape(-1,2).astype(float)
def wh(n,d=.8):
    x=load(os.path.join(SFX,n+'.wav'))[:int(d*SR)].copy();k=min(len(x),int(.15*SR));x[-k:]*=np.linspace(1,0,k)[:,None];return x
tt=lambda d:np.arange(int(d*SR))/SR
st=lambda m:np.stack([m,m],1)
def pluck(f,d=.3):
    t=tt(d);return st(sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-(6+5*k)*t) for k,a in [(1,1),(2,.3),(3,.08)])*np.minimum(1,t/.003))
def thump(d=.5,f0=48):
    t=tt(d);f=f0+70*np.exp(-t*18);return st(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*7))
ding=lambda:np.concatenate([pluck(880,.12),pluck(1318.5,.5)])
err=lambda:np.concatenate([pluck(784,.13),pluck(523.3,.45)])
out=np.zeros((int(DUR*SR),2))
def at(s,x,g):
    i=int(max(0,s)*SR);n=min(len(x),len(out)-i);out[i:i+n]+=x[:n]*g
click=load(os.path.join(SFX,'mouse_center_click_1.wav'))[int(.30*SR):int(.40*SR)]
at(.05,thump(.4,50),.45);at(.2,click,.7)
at(.8,wh('large_whoosh_3',1),.35);at(1.1,ding(),.28)
for i in range(6):at(2.92+i*.09,pluck(660*2**(i/6),.15),.16)
at(4.55,wh('medium_whoosh_2',.5),.28);at(5.32,pluck(880,.25),.3)
at(5.94,click,.8);at(6.0,ding(),.32)
at(7.4,wh('medium_whoosh_design_1',.7),.3);at(8.1,wh('cloth_fast_whoosh_2',.6),.28)
at(10.0,wh('medium_whoosh_4',.5),.25);at(11.5,err(),.2)
at(14.2,wh('small_whoosh_chimes_1',.5),.25);at(15.45,ding(),.3)
at(17.2,wh('medium_whoosh_chimes_3',.6),.25)
at(18.5,wh('medium_whoosh_7',.5),.25)
at(21.45,pluck(660,.2),.3);at(22.13,pluck(880,.2),.3)
at(23.05,wh('medium_whoosh_design_5',.7),.25);at(26.0,wh('large_whoosh_8',.9),.38);at(26.9,thump(.35,70),.45)
at(29.3,ding(),.3)
at(31.7,wh('large_whoosh_sci-fi_1',1),.4);at(32.5,thump(.5,45),.55)
at(33.24,wh('glith_34',.5),.3);at(33.24,thump(.7,38),.7)
at(36.35,wh('medium_whoosh_5',.6),.22);at(38.65,wh('medium_whoosh_6',.6),.22)
at(40.74,err(),.3)
at(42.25,wh('medium_whoosh_chimes_1',.6),.22);at(45.15,wh('medium_whoosh_3',.5),.3);at(45.5,thump(.35,55),.45)
at(46.7,err(),.22)
at(47.7,wh('small_whoosh_chimes_2',.5),.25)
for i in range(5):at(49.26+i*.05,pluck(523*2**(i/5),.15),.2)
at(50.42,ding(),.32)
at(51.85,wh('medium_whoosh_8',.5),.25);at(52.0,click,.7);at(52.1,ding(),.28)
import wave
pcm=(np.clip(out,-1,1)*32767).astype(np.int16)
with wave.open('sfx_track.wav','wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(pcm.tobytes())
