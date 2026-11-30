# python script_caps.py config.json
# Word-by-word captions when the exact text is known (a script read by a generated voice).
# The text comes from the script, and only the timing comes from the transcript, so a bad transcript cannot put a wrong word on screen.
#
# config.json:
# {"out": "cap",
#  "max_chars": 44,
#  "chapters": [{"name": "N01", "start": 0.0, "dur": 62.5, "words": "vo/N01.words.json", "text": "...",
#                "pauses": [[12.4, 1.5]],   // silence added to the picture edit: [voice time, seconds]
#                "top": [[20.0, 24.0]],     // chapter time ranges where the action sits under the plate
#                "skip": ["..."]}]}         // lines already written on screen
# words.json = [{"w": "...", "s": 0.0, "e": 0.3}, ...]
# Writes out/states.json, out/ev.json ([start, end, state id, on top]) and out/caps.srt.
import json, os, re, sys
from difflib import SequenceMatcher
sys.stdout.reconfigure(encoding='utf-8')


def norm(t):
    t = re.sub(r'[ً-ْـ]', '', t)
    t = re.sub('[أإآ]', 'ا', t).replace('ى', 'ي').replace('ة', 'ه').replace('ؤ', 'و').replace('ئ', 'ي')
    return re.sub(r'[^\w]', '', t, flags=re.U).lower()


def chunks(text, max_chars):
    out = []
    for sent in re.split(r'(?<=[.؟!:])\s+', text):
        cur = []
        for t in sent.split():
            if cur and len(' '.join(cur + [t])) > max_chars:
                k = next((j for j in range(len(cur) - 1, 0, -1) if cur[j].endswith('،') and len(' '.join(cur[:j + 1])) >= 18), None)
                if k is not None: out.append(cur[:k + 1]); cur = cur[k + 1:]
                else: out.append(cur); cur = []
            cur.append(t)
        if cur: out.append(cur)
    fixed = []
    for c in out:
        if fixed and len(' '.join(c)) < 9 and len(' '.join(fixed[-1] + c)) <= max_chars + 8: fixed[-1] = fixed[-1] + c
        else: fixed.append(c)
    return fixed


def load_words(ch):
    ws = json.load(open(ch['words'], encoding='utf-8'))
    ps = ch.get('pauses', [])
    sh = lambda t: sum(d for a, d in ps if t >= a)
    return [{**w, 's': w['s'] + sh(w['s']), 'e': w['e'] + sh(w['s'])} for w in ws]


def timed(ch, max_chars):
    ws = load_words(ch); wc = ''; wi = []
    for i, w in enumerate(ws):
        n = norm(w['w']); wc += n; wi += [i] * len(n)
    cs = chunks(ch['text'], max_chars); tc = ''; tp = []
    for c in cs:
        row = []
        for tk in c: row.append(len(tc)); tc += norm(tk)
        tp.append(row)
    mp = {}
    for a, b, n in SequenceMatcher(None, tc, wc, autojunk=False).get_matching_blocks():
        for k in range(n): mp[a + k] = b + k
    res = []
    for j, c in enumerate(cs):
        st = []
        for q, p in enumerate(tp[j]):
            e = tp[j][q + 1] if q + 1 < len(c) else (tp[j + 1][0] if j + 1 < len(cs) else len(tc))
            x = next((mp[v] for v in range(p, e) if v in mp), None)
            st.append(ws[wi[x]]['s'] if x is not None else None)
        e = tp[j + 1][0] if j + 1 < len(cs) else len(tc)
        r = next((mp[v] for v in range(e - 1, tp[j][0] - 1, -1) if v in mp), None)
        res.append([st, ws[wi[r]]['e'] if r is not None else None, c])
    prev = 0.0
    for r in res:
        st = r[0]
        if st[0] is None: st[0] = prev
        for q in range(1, len(st)):
            if st[q] is None:
                nxt = next((st[z] for z in range(q + 1, len(st)) if st[z] is not None), r[1] if r[1] else st[q - 1] + 0.5)
                st[q] = st[q - 1] + max(0.05, (nxt - st[q - 1]) / 2)
        st.sort()
        if r[1] is None or r[1] < st[-1]: r[1] = st[-1] + 0.4
        prev = r[1]
    return res


def stamp(t):
    return f'{int(t / 3600):02d}:{int(t % 3600 / 60):02d}:{int(t % 60):02d},{int((t % 1) * 1000):03d}'


def main():
    cfg = json.load(open(sys.argv[1], encoding='utf-8'))
    out = cfg.get('out', 'cap'); os.makedirs(out, exist_ok=True)
    max_chars = cfg.get('max_chars', 44)
    states = []; ev = []; srt = []
    for ch in cfg['chapters']:
        rs = timed(ch, max_chars); st0 = ch['start']; d = ch['dur']
        skip = [norm(x) for x in ch.get('skip', [])]
        for j, (s, e, c) in enumerate(rs):
            nxt = rs[j + 1][0][0] if j + 1 < len(rs) else d
            end = min(max(e + 0.25, s[0] + 0.8), nxt - 0.02, d)
            if end <= s[0]: end = s[0] + 0.4
            txt = ' '.join(c)
            srt.append(f'{len(srt) + 1}\n{stamp(st0 + s[0])} --> {stamp(st0 + end)}\n{txt}\n')
            if any(x in norm(txt) for x in skip): continue
            top = any(a < end and s[0] < b for a, b in ch.get('top', []))
            for k, tk in enumerate(c):
                a = s[k]; b = s[k + 1] if k + 1 < len(c) else end
                if b <= a: continue
                sid = f's{len(states):05d}'
                states.append({'id': sid, 'active': k, 'units': [{'t': x, 'lat': bool(re.search('[A-Za-z0-9]', x))} for x in c]})
                ev.append((st0 + a, st0 + b, sid, top))
    json.dump(states, open(f'{out}/states.json', 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(ev, open(f'{out}/ev.json', 'w'))
    open(f'{out}/caps.srt', 'w', encoding='utf-8-sig').write('\n'.join(srt))
    print(len(states), 'states', sum(1 for x in ev if x[3]), 'on top', len(srt), 'lines')


if __name__ == '__main__':
    main()
