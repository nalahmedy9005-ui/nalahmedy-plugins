from cfg import WD,SFX,PROJECT
import sys
import subprocess,re
from plan import SEG
from concurrent.futures import ThreadPoolExecutor
def go(n):
    g=[x for x in SEG if x["clip"]==n];s,e=g[0]["s"],g[-1]["e"];C="highpass=f=75,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120:makeup=1"
    o=subprocess.run(["ffmpeg","-hide_banner","-ss",str(s),"-t",str(e-s),"-i",f"{WD}/src/cam_{n}.mp4","-vn","-af",C+",ebur128","-f","null","-"],capture_output=True,text=True,errors="ignore").stderr
    l=float(re.findall(r"I:\s+(-?[\d.]+) LUFS",o)[-1]);g=-15.5-l
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"{WD}/src/cam_{n}.mp4","-vn","-af",f"{C},volume={g}dB,alimiter=limit=0.84:level=0","-ar","48000","-c:a","pcm_s24le",f"{WD}/assets/voice_{n}.wav"],check=True);return n,l
with ThreadPoolExecutor(6) as p: print(list(p.map(go,sorted({x["clip"] for x in SEG}))))
