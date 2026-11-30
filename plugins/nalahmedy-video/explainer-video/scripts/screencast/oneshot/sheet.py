import sys, subprocess
name, step = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 4
d = float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'seg/{name}.mp4'],capture_output=True,text=True).stdout)
n = int(d/step)+1; c = 4; r = n//c + (1 if n%c else 0)
subprocess.run(['ffmpeg','-v','error','-y','-i',f'seg/{name}.mp4','-vf',f"fps=1/{step},scale=480:-1,tile={c}x{r}",'-frames:v','1',f'../tmp/sh_{name}.jpg'])
print(d)
