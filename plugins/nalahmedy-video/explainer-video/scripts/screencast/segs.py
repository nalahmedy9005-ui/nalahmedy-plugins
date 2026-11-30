import json, glob, os, sys
import sys
TH = float(sys.argv[1]) if len(sys.argv)>1 else 0.15
for f in sorted(glob.glob('act_*.json')):
    d = json.load(open(f)); x = d['diff']; g = d['grid']
    segs = []; cur = None
    for i, v in enumerate(x):
        if v > TH:
            if cur and i - cur[1] <= 12: cur[1] = i; cur[2] = max(cur[2], v); cur[3].append(tuple(g[i]))
            else:
                if cur: segs.append(cur)
                cur = [i, i, v, [tuple(g[i])]]
    if cur: segs.append(cur)
    out = []
    for s in segs:
        cells = max(set(s[3]), key=s[3].count)
        out.append(f"{s[0]/30:.1f}-{s[1]/30:.1f}({s[2]:.1f}@{cells[1]},{cells[0]})")
    print(f[4:-5], d['n']/30, ' '.join(out))
