from cfg import WD,SFX,PROJECT
import sys
from scene import *
import json,time
t0=time.time();only=sys.argv[1:]
if not only or "board" in only:
    o=board();
    with ThreadPoolExecutor(2) as p: list(p.map(lambda f:f(o),(board_in,erase)))
print("board",time.time()-t0,flush=True)
def go(x):
    r=render(x["name"],x["strokes"],x["e"]-x["s"],**x["k"]);return x["name"],r
S=[x for x in E if not only or x["name"] in only]
with ThreadPoolExecutor(8) as p: res=dict(p.map(go,S))
P=WD+"/pos.json"
try: old=json.load(open(P))
except Exception: old={}
old.update(res);json.dump(old,open(P,"w"));print(len(S),time.time()-t0)
