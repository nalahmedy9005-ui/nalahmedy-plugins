from cfg import WD,SFX,PROJECT
import sys;from rs import *
from PIL import Image
p=pm.GetCurrentProject();tl=p.GetCurrentTimeline();T=[float(x) for x in sys.argv[2:]];n=len(T);s=Image.new("RGB",(n*400 if n<=5 else 2000,711*((n+4)//5)))
for i,t in enumerate(T):
    f=int(round(t*60));q=f//60;tl.SetCurrentTimecode("01:%02d:%02d:%02d"%(q//60,q%60,f%60));p.ExportCurrentFrameAsStill(WD+"/fr/s.png");s.paste(Image.open(WD+"/fr/s.png").convert("RGB").resize((400,711)),(i%5*400,i//5*711))
s.save(sys.argv[1],quality=90)
