from nv_env import WORK, SRC, native
import sys, subprocess, numpy as np, cv2
scr, k, N = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); FPS = 10
DUR = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"{SRC}/screen{scr}.mkv"],capture_output=True,text=True).stdout)
W, H = 1920, 1080
a = k * DUR / N; b = min(DUR, (k + 1) * DUR / N)
t4 = cv2.imread(WORK + "/cursor_template.png", 0)
ys, xs = np.where(t4 > 200); t4 = t4[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
tm = cv2.resize(t4, (max(4, t4.shape[1] // 2), max(6, t4.shape[0] // 2)), interpolation=cv2.INTER_AREA)
tm = cv2.copyMakeBorder(tm, 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=20)
p = subprocess.Popen(["ffmpeg","-v","error","-ss",f"{a:.3f}","-t",f"{b-a:.3f}","-i",f"{SRC}/screen{scr}.mkv","-vf",f"fps={FPS},scale={W}:{H}:flags=area,format=gray","-f","rawvideo","-"], stdout=subprocess.PIPE, bufsize=W*H*4)
T, CX, CY, SC, GRID = [], [], [], [], []; prev = None; i = 0
while True:
    buf = p.stdout.read(W * H)
    if len(buf) < W * H: break
    f = np.frombuffer(buf, np.uint8).reshape(H, W)
    r = cv2.matchTemplate(f, tm, cv2.TM_CCOEFF_NORMED); _, mx, _, loc = cv2.minMaxLoc(r)
    T.append(a + i / FPS); SC.append(mx); CX.append((loc[0] + 2) * 2); CY.append((loc[1] + 2) * 2)
    if prev is not None:
        d = (cv2.absdiff(f, prev) > 40).astype(np.uint8); g = d.reshape(36, 30, 64, 30).sum(axis=(1, 3)).astype(np.uint16)
    else: g = np.zeros((36, 64), np.uint16)
    GRID.append(g); prev = f.copy(); i += 1
np.savez(f"{WORK}/trk/s{scr}_{k}.npz", t=np.array(T), x=np.array(CX), y=np.array(CY), s=np.array(SC), g=np.array(GRID))
print("screen", scr, "chunk", k, "frames", i)
