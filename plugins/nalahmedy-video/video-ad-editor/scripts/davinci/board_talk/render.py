from cfg import WD,SFX,PROJECT
from rs import *;import time
from plan import TOTAL
p=pm.GetCurrentProject();assert p.GetName()==PROJECT;tl=p.GetCurrentTimeline();resolve.OpenPage("deliver")
print(p.LoadRenderPreset("H.265 Master"),p.SetCurrentRenderFormatAndCodec("mp4","H265_NVIDIA"))
print(p.SetRenderSettings({"SelectAllFrames":False,"MarkIn":tl.GetStartFrame(),"MarkOut":tl.GetStartFrame()+int(round(TOTAL*60))-1,"TargetDir":WD+"/out","CustomName":"raw","ExportVideo":True,"ExportAudio":True,"AudioCodec":"aac","AudioBitRate":320}))
j=p.AddRenderJob();p.StartRendering(j);t=time.time()
while p.IsRenderingInProgress() and time.time()-t<560: time.sleep(3)
print(p.GetRenderJobStatus(j));pm.SaveProject();resolve.OpenPage("edit")
