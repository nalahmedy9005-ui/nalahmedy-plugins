# Caption pages for the new look. Punctuation is dropped; pairs that were spelled for the voice are merged back.
import json, re, glob, os
PAIRS = [(('ثري', 'دي'), '3D'), (('تو', 'دي'), '2D'), (('Text', 'plus'), 'Text+'), (('P', 'Emitter'), 'pEmitter'), (('P', 'Render'), 'pRender'), (('S', 'Duplicate'), 'sDuplicate'), (('OGraf', 'Loader'), 'OGrafLoader'), (('Media', 'In'), 'MediaIn'), (('Media', 'Out'), 'MediaOut'), (('Fast', 'Noise'), 'FastNoise'), (('Spot', 'Light'), 'SpotLight'), (('واحد', 'وعشرين'), '21'), (('VR', 'مية', 'وثمانين'), 'VR 180')]
def clean(t): return re.sub(r'[،.:؛,]', '', t).strip()
def merge(ws):
    out = []; i = 0
    while i < len(ws):
        done = False
        for p, r in PAIRS:
            ct = [clean(x['w']) for x in ws[i:i + len(p)]]
            if len(ct) == len(p) and ct[-1].startswith(p[-1]) and ct[0].endswith(p[0]) and all(ct[j] == p[j] for j in range(1, len(p) - 1)):
                nw = {'t': ct[0][:-len(p[0])] + r, 's': ws[i]['s'], 'e': ws[i + len(p) - 1]['e'], 'end': ws[i + len(p) - 1]['w'][-1] in '.؟!،'}
                out.append(nw); i += len(p); done = True; break
        if not done:
            w = ws[i]; t = clean(w['w']).replace('B-Spline', 'BSpline')
            if t: out.append({'t': t, 's': w['s'], 'e': w['e'], 'end': w['w'][-1] in '.؟!،'})
            i += 1

    # Arabic prefix + Latin, followed by Latin words: one span so the Latin keeps its order
    m2 = []
    for w in out:
        if m2 and re.fullmatch(r'[A-Za-z0-9+\-]+', w['t']) and re.search(r'[؀-ۿـ][A-Za-z0-9+\-]+( [A-Za-z0-9+\-]+)*$', m2[-1]['t']):
            m2[-1]['t'] += ' ' + w['t']; m2[-1]['e'] = w['e']; m2[-1]['end'] = w['end']
        else: m2.append(w)
    return m2
def pages(ws):
    P = []; cur = []; n = 0
    for w in ws:
        if cur and (n + len(w['t']) > 34 or len(cur) >= 7): P.append(cur); cur = []; n = 0
        cur.append(w); n += len(w['t']) + 1
        if w['end'] and n >= 14: P.append(cur); cur = []; n = 0
    if cur: P.append(cur)
    return P
S = []; idx = {}
for f in sorted(glob.glob(__import__('os').environ.get('NV_EDIT_DIR','.')+'/post/align/*.json')):
    k = os.path.basename(f)[:-5]
    a = json.load(open(f, encoding='utf8'))
    pg = pages(merge(a['words']))
    idx[k] = []
    for i, p in enumerate(pg):
        pid = f'{k}_{i:03d}'
        S.append({'id': pid, 'words': [w['t'] for w in p]})
        idx[k].append({'id': pid, 'words': [{'s': w['s'], 'e': w['e'], 't': w['t']} for w in p]})
json.dump(S, open(__import__('os').environ.get('NV_EDIT_DIR','.')+'/post/ov/caps.json', 'w', encoding='utf8'), ensure_ascii=False)
json.dump(idx, open(__import__('os').environ.get('NV_EDIT_DIR','.')+'/post/ov/capidx.json', 'w', encoding='utf8'), ensure_ascii=False)
print(len(S), 'pages')
