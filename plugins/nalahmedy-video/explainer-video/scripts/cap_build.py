from nv_env import WORK, SRC, native
import os
import json, re, difflib, sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from tl import E, TOTAL, to_tl, mode_at
FPS = 30
fix = {}
for ln in open(WORK + '/cap/caps_fix.txt', encoding='utf-8'):
    ln = ln.rstrip('\n')
    if '|' in ln:
        k, t = ln.split('|', 1); c, i = k.split(':'); fix[(int(c), int(i))] = t.strip()
def norm(t):
    t = re.sub(r'[\u064B-\u0652\u0640]', '', t)
    t = re.sub('[أإآ]', 'ا', t).replace('ى', 'ي').replace('ة', 'ه').replace('ؤ', 'و').replace('ئ', 'ي')
    return re.sub(r'[^\w]', '', t, flags=re.U).lower()
def sim(a, b):
    a, b = norm(a), norm(b)
    return difflib.SequenceMatcher(None, a, b).ratio() if a and b else 0.0
def align(wh, toks):
    n, m = len(wh), len(toks); GAP = 0.65
    D = [[0.0] * (m + 1) for _ in range(n + 1)]; B = [[None] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1): D[i][0] = i * GAP; B[i][0] = 'u'
    for j in range(1, m + 1): D[0][j] = j * GAP; B[0][j] = 'l'
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            best = (D[i-1][j-1] + (1 - sim(wh[i-1]['w'], toks[j-1])) * 1.4, 'd')
            if D[i-1][j] + GAP < best[0]: best = (D[i-1][j] + GAP, 'u')
            if D[i][j-1] + GAP < best[0]: best = (D[i][j-1] + GAP, 'l')
            D[i][j], B[i][j] = best
    i, j = n, m; mp = {}
    while i > 0 or j > 0:
        b = B[i][j]
        if b == 'd':
            if sim(wh[i-1]['w'], toks[j-1]) > 0.34: mp[j-1] = i-1
            i -= 1; j -= 1
        elif b == 'u': i -= 1
        else: j -= 1
    return mp
words = []
for c in (1, 2, 3, 4):
    segs = json.load(open(f'{WORK}/tr/cam{c}/words.json', encoding='utf-8'))
    for si, sg in enumerate(segs):
        key = (c, si + 1)
        if key not in fix: continue
        toks = fix[key].split(); wh = sg['words']
        if not toks or not wh: continue
        t0, t1 = wh[0]['s'], wh[-1]['e']
        mp = align(wh, toks); ts = [None] * len(toks)
        for j, i in mp.items(): ts[j] = (wh[i]['s'], wh[i]['e'])
        j = 0
        while j < len(toks):
            if ts[j] is not None: j += 1; continue
            k = j
            while k < len(toks) and ts[k] is None: k += 1
            a = ts[j-1][1] if j > 0 else t0; b = ts[k][0] if k < len(toks) else t1
            if b < a: b = a + 0.1 * (k - j)
            wts = [max(len(norm(toks[q])), 1) for q in range(j, k)]; tot = sum(wts); cc = a
            for q, w in zip(range(j, k), wts): ts[q] = (cc, cc + (b - a) * w / tot); cc += (b - a) * w / tot
            j = k
        for j, tk in enumerate(toks):
            s, e = ts[j]
            tls, it = to_tl(c, s)
            if tls is None: continue
            words.append(dict(w=tk, s=round(tls, 3), e=round(tls + (e - s), 3), item=it['name'], last=(j == len(toks) - 1)))
words.sort(key=lambda w: w['s'])
prev = 0
for w in words:
    if w['s'] < prev - 0.02: w['s'] = prev
    if w['e'] < w['s'] + 0.06: w['e'] = w['s'] + 0.06
    prev = w['e'] if w['e'] < w['s'] + 1.2 else w['s'] + 0.4
json.dump(words, open(WORK + '/cap/words_tl.json', 'w', encoding='utf-8'), ensure_ascii=False)
# ---- phrases
LAT = re.compile(r'^[A-Za-z0-9%:+\-\.\$]+$')
def disp(w):
    t = w.replace('،', '').replace('.', '').replace('…', '').replace('"', '')
    t = t.replace(':', '') if not re.search(r'\d', t) else t
    return t.strip()
units = []
for w in words:
    d = disp(w['w'])
    if not d:
        if units: units[-1]['brk'] = True
        continue
    brk = bool(re.search(r'[،.:؟?!]$', w['w'])) or w.get('last', False)
    if LAT.match(d) and units and units[-1]['lat'] and not units[-1]['brk'] and w['s'] - units[-1]['e'] < 0.5 and units[-1]['item'] == w['item']:
        u = units[-1]; u['t'] += ' ' + d; u['e'] = w['e']; u['brk'] = brk; u['hard'] = w.get('last', False); continue
    units.append(dict(t=d, s=w['s'], e=w['e'], lat=bool(LAT.match(d)), brk=brk, hard=w.get('last', False), item=w['item']))
import math
sent = []; cur = []
for u in units:
    if cur and (u['s'] - cur[-1]['e'] > 0.7 or u['item'] != cur[-1]['item'] or cur[-1].get('hard') or cur[-1]['brk']):
        sent.append(cur); cur = []
    cur.append(u)
if cur: sent.append(cur)
phr = []
for st in sent:
    ch = sum(len(x['t']) for x in st) + len(st) - 1
    n = max(math.ceil(len(st) / 4), math.ceil(ch / 26))
    while True:
        size = math.ceil(len(st) / n); parts = [st[i:i + size] for i in range(0, len(st), size)]
        if all(sum(len(x['t']) for x in p) + len(p) - 1 <= 28 for p in parts) or size == 1: break
        n += 1
    phr += parts
out = [dict(s=p[0]['s'], e=p[-1]['e'], item=p[0]['item'], units=[dict(t=u['t'], s=u['s'], e=u['e']) for u in p]) for p in phr]
for i, p in enumerate(out):
    nxt = out[i+1]['s'] if i + 1 < len(out) else 1e9
    p['end'] = min(p['e'] + 0.3, nxt - 0.02) if nxt - p['e'] > 0.3 else nxt - 0.02
    p['start'] = max(p['s'] - 0.04, out[i-1]['end'] if i > 0 else 0)
    if p['end'] < p['e']: p['end'] = p['e']
json.dump(out, open(WORK + '/cap/phrases.json', 'w', encoding='utf-8'), ensure_ascii=False)
open(WORK + '/cap/caption_text.txt', 'w', encoding='utf-8').write('\n'.join('%d:%02d  %s' % (p['s'] // 60, p['s'] % 60, ' '.join(u['t'] for u in p['units'])) for p in out))
print('words', len(words), 'phrases', len(out))
# ---- states + concat
states = {}; seq = []
def add(id_, us, active, alpha, dy):
    if id_ not in states: states[id_] = dict(id=id_, units=us, active=active, alpha=alpha, dy=dy)
for i, p in enumerate(out):
    us = [dict(t=u['t'], lat=bool(LAT.match(u['t']))) for u in p['units']]
    f0 = int(round(p['start'] * FPS)); f1 = int(round(p['end'] * FPS))
    if i + 1 < len(out): f1 = min(f1, int(round(out[i+1]['start'] * FPS)))
    if f1 <= f0 + 1: f1 = f0 + 2
    add(f'p{i}_e1', us, 0, 0.5, 14); add(f'p{i}_e2', us, 0, 0.85, 6)
    seq.append((f0, f'p{i}_e1')); seq.append((f0 + 1, f'p{i}_e2'))
    starts = [max(f0 + 2, int(round(u['s'] * FPS))) for u in p['units']]
    for k in range(len(us)):
        a = f0 + 2 if k == 0 else starts[k]
        b = starts[k+1] if k + 1 < len(us) else f1
        if b <= a: continue
        add(f'p{i}_a{k}', us, k, 1.0, 0); seq.append((a, f'p{i}_a{k}'))
    seq.append((max(f1, f0 + 3), 'blank'))
states['blank'] = dict(id='blank', units=[], active=0, alpha=0, dy=0)
seq.sort(key=lambda x: x[0]); clean = []
for f, id_ in seq:
    if clean and clean[-1][0] == f: clean[-1] = (f, id_)
    else: clean.append((f, id_))
if clean[0][0] > 0: clean.insert(0, (0, 'blank'))
lines = ['ffconcat version 1.0']
for k, (f, id_) in enumerate(clean):
    nf = clean[k+1][0] if k + 1 < len(clean) else TOTAL
    if nf <= f: continue
    lines += [f"file 'png/{id_}.png'", f'duration {(nf - f) / FPS:.6f}']
lines.append("file 'png/blank.png'")
open(WORK + '/cap/cap_concat.txt', 'w').write('\n'.join(lines))
json.dump(list(states.values()), open(WORK + '/cap/cap_states.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('states', len(states))
