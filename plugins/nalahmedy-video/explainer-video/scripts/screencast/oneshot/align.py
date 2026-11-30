# Script text timed from Whisper words. Display text is the script; the transcription only gives the clock.
import json, re, difflib, sys
AR = str.maketrans('أإآٱىة', 'اااايه')
def norm(s): return re.sub(r'[^\w]', '', re.sub(r'[\u064B-\u0652\u0640]', '', s.translate(AR)).lower())
P = json.load(open(__import__('os').environ.get('NV_EDIT_DIR','.')+'/post/vo/prompts.json', encoding='utf8'))
P['C18'] = P['C18'].replace('ونمر على اللي باقي، بسرعة، وكل وحدة تشوف نتيجتها على نفس اللقطة.', 'ونمر على اللي باقي بسرعة.')
BACK = [('ثري دي', '3D'), ('تو دي', '2D'), ('Text plus', 'Text+'), ('P Emitter', 'pEmitter'), ('P Render', 'pRender'), ('S Duplicate', 'sDuplicate'), ('OGraf Loader', 'OGrafLoader'), ('Media In', 'MediaIn'), ('Media Out', 'MediaOut'), ('Fast Noise', 'FastNoise'), ('Spot Light', 'SpotLight'), ('B-Spline', 'BSpline'), ('واحد وعشرين', '21'), ('VR مية وثمانين', 'VR 180')]
def run(k):
    W = json.load(open(f__import__('os').environ.get('NV_EDIT_DIR','.')+'/post/vo/{k}.words.json', encoding='utf8'))
    toks = P[k].split()
    a = ''.join(norm(t) for t in toks); ci = []
    for i, t in enumerate(toks): ci += [i] * len(norm(t))
    b = ''.join(norm(w['w']) for w in W); wi = []
    for i, w in enumerate(W): wi += [i] * len(norm(w['w']))
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    hit = {}
    for m in sm.get_matching_blocks():
        for j in range(m.size):
            t = ci[m.a + j]; w = W[wi[m.b + j]]
            frac = 0.5
            s = w['s'] + (w['e'] - w['s']) * frac
            hit.setdefault(t, []).append(s)
    pts = {t: sum(v) / len(v) for t, v in hit.items()}
    known = sorted(pts)
    T = []
    for i in range(len(toks)):
        if i in pts: T.append(pts[i]); continue
        a1 = max([x for x in known if x < i], default=None); b1 = min([x for x in known if x > i], default=None)
        if a1 is None: T.append(pts[b1] - (b1 - i) * 0.3)
        elif b1 is None: T.append(pts[a1] + (i - a1) * 0.3)
        else: T.append(pts[a1] + (pts[b1] - pts[a1]) * (i - a1) / (b1 - a1))
    # monotonic, and word start = midpoint minus a share of its length
    T2 = [max(0.0, t - 0.12) for t in T]
    for i in range(1, len(T2)): T2[i] = max(T2[i], T2[i - 1] + 0.05)
    out = [{'w': toks[i], 'n': norm(toks[i]), 's': round(T2[i], 3), 'e': round(T2[i + 1] if i + 1 < len(T2) else T2[i] + 0.4, 3)} for i in range(len(toks))]
    head = max(0.0, W[0]['s'] - 0.08); tail = W[-1]['e'] + 0.18
    json.dump({'head': head, 'tail': tail, 'words': out}, open(f__import__('os').environ.get('NV_EDIT_DIR','.')+'/post/align/{k}.json', 'w', encoding='utf8'), ensure_ascii=False)
    return len(toks), round(len(pts) / len(toks), 2)
if __name__ == '__main__':
    r = {k: run(k) for k in P}; print(r)
