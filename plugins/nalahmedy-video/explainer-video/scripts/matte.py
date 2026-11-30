from nv_env import WORK, SRC, native
# person matte for the pop-out area above the cam box. output: 1920x1080 gray (0.5 scale of source), aligned to item frames
import sys, subprocess, json, time
from seg_common import *
name = sys.argv[1]
E = {e['name']: e for e in json.load(open(WORK + '/edl.json'))}.get(name) or dict(cam=int(sys.argv[2]), fin=int(sys.argv[3]), fout=int(sys.argv[4]))
cam, fi, fo = E['cam'], E['fin'], E['fout']
N = fo - fi
CX0, CS = 1170, 2000          # source crop x0, size (y 0..2000)
BOX_X0, BOX_X1, BOX_TOP = 1410, 2930, 640
S = 1000                      # crop decoded at 0.5 scale
s = session("u2net_human_seg")
def u2(rgb):
    x = cv2.resize(rgb, (320, 320), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    y = s.run(None, {s.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype(np.float32)})[0][0, 0]
    return np.clip(y, 0, 1)
def guided(I, p, r, eps):
    m = lambda a: cv2.boxFilter(a, -1, (r, r))
    mI, mp = m(I), m(p); a = (m(I * p) - mI * mp) / (m(I * I) - mI * mI + eps); b = mp - a * mI
    return m(a) * I + m(b)
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{fi/30:.6f}", "-i", f"{SRC}/cam{cam}.mkv", "-frames:v", str(N),
                        "-vf", f"crop={CS}:{CS}:{CX0}:0,scale={S}:{S}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       stdout=subprocess.PIPE, bufsize=S * S * 3 * 2)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", "1920x1080", "-r", "30", "-i", "-",
                        "-c:v", "prores_ks", "-profile:v", "0", "-pix_fmt", "yuv422p10le", f"{WORK}/matte/{name}.mov"], stdin=subprocess.PIPE)
# region in canvas (half scale)
cx0 = CX0 // 2; bx0, bx1, top = BOX_X0 // 2, BOX_X1 // 2, BOX_TOP // 2
colmask = np.zeros(S, np.float32); colmask[bx0 - cx0: bx1 - cx0] = 1
rowramp = np.clip((top + 40 - np.arange(S)) / 20.0, 0, 1)       # keep rows above top+20, fade to 0 at top+40 (half px)
reg = (rowramp[:, None] * colmask[None, :]).astype(np.float32)
prev = None; t0 = time.time(); n = 0; buf = []
def emit(m):
    can = np.zeros((1080, 1920), np.uint8)
    can[:S, cx0:cx0 + S] = (np.clip(m * reg, 0, 1) * 255).astype(np.uint8)[:1080]
    enc.stdin.write(can.tobytes())
while n < N:
    b = dec.stdout.read(S * S * 3)
    if len(b) < S * S * 3: break
    f = np.frombuffer(b, np.uint8).reshape(S, S, 3)
    p = cv2.resize(u2(f), (S, S), interpolation=cv2.INTER_LINEAR)
    g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    m = np.clip(guided(g, p, 9, 2e-3), 0, 1)
    m = np.clip((m - 0.35) / 0.4, 0, 1)
    buf.append(m)
    if len(buf) == 3: emit((buf[0] + 2 * buf[1] + buf[2]) / 4); buf.pop(0)
    elif n == 1: emit(buf[0])
    n += 1
    if n % 900 == 0: print(name, n, N, f"{n/(time.time()-t0):.1f} fps", flush=True)
emit(buf[-1]) if len(buf) else None
written = n  # frames read
# pad if decoder returned fewer frames
for _ in range(N - n): emit(buf[-1])
enc.stdin.close(); enc.wait()
print(name, "done", n, N, f"{(time.time()-t0)/60:.1f} min", flush=True)
