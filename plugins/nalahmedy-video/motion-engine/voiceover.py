"""من صوت (أو نص) إلى مشاهد متزامنة مع الكلمات — NALAHMEDY Motion Engine 1.1
يشتغل بلا مقدّم على الشاشة: ملف صوت → تفريغ محلي بتوقيت الكلمات → فقرات → مشاهد → مؤثرات بنفس لحظات القلم.
ما يخترع كلامًا: كل نص على الشاشة مأخوذ من كلام الملف نفسه (أو من السكربت المصحح اللي تعطيه)."""
import difflib, json, os, re, shutil, subprocess, sys
import directions as D

HERE = os.path.dirname(os.path.abspath(__file__)); PLUGIN = os.path.dirname(HERE)
HOLD, HOLD_Q, ERASE = 1.6, 2.5, .42                 # أقل بقاء للجملة بعد ما يخلص القلم (وأول سؤال)، ومدة المسح
DIAC = re.compile(r'[ً-ٰٟـ]')
def norm(w):
    w = DIAC.sub('', w).translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')); w = re.sub(r'[إأآٱ]', 'ا', w).replace('ة', 'ه').replace('ى', 'ي').replace('ؤ', 'و').replace('ئ', 'ي')
    return re.sub(r'[^\w]', '', w).lower()
def clean(w): return re.sub(r'^[^\w؟!%+#@]+|[^\w؟!%+ً-ْ]+$', '', w)
STOP = {norm(w) for w in 'في من على الى إلى عن مع هذا هذي هذه ذا ذي اللي الذي التي ما لا لو اذا إذا ان أن إن انه إنه انها كان كانت يكون هو هي هم انا أنا انت أنت احنا نحن و ف ب ل يا قد كل بعض ثم بس لكن او أو يعني عشان علشان حتى لين وش ايش هل كم كيف شلون ليش اليوم الحين راح بـ له لها لك لي فيه فيها عليه منه عنه بعد قبل غير مثل زي هنا هناك جدا مرة واحد وهو وهي وما ولا وكل وفي ومن وعلى اني إني انك لكم معك معي وانت وأنت اول أول ثاني ثالث'.split()}
JOIN_END = {norm(w) for w in 'في من على الى إلى عن مع و يا ما لا لو اذا إذا ان أن إن كل ثم او أو هذا هذي هذه اللي عشان غير مثل زي بدون بلا حتى هو هي لكن بس'.split()}
ICONS = [('robot', ['كلود', 'claude', 'ذكاء', 'اصطناع', 'روبوت', 'ai', 'gpt', 'نموذج', 'موديل', 'opus', 'sonnet']), ('mic', ['صوت', 'مايك', 'تسجيل', 'سجل', 'سجّل', 'تعليق', 'اتكلم', 'تكلم']), ('scissors', ['مونتاج', 'قص', 'اقص', 'يقص', 'حذف']),
 ('video', ['فيديو', 'مقطع', 'مقاطع', 'يوتيوب', 'ريل', 'شورت', 'فيلم']), ('camera', ['كاميرا', 'تصوير', 'صور', 'عدس', 'لقط']), ('clock', ['وقت', 'ساع', 'دقيق', 'دقايق', 'دقائق', 'ثاني', 'ثواني', 'سرع', 'أسرع', 'اسرع', 'موعد']),
 ('idea', ['فكر', 'أفكار', 'افكار', 'ابداع', 'إبداع', 'سر', 'حيل']), ('money', ['سعر', 'فلوس', 'ريال', 'دولار', 'مال', 'ربح', 'دخل', 'مجان', 'اشتراك', 'تكلف', 'بيع', 'مبيع']), ('up', ['زياد', 'نمو', 'يزيد', 'ارتف', 'كبر', 'تطور', 'تطوير', 'نتيج', 'نتائج']), ('down', ['نقص', 'انخفض', 'خسار', 'يقل', 'نزل']),
 ('bars', ['أرقام', 'ارقام', 'رقم', 'احصائ', 'إحصائ', 'نسب', 'تحليل']), ('laptop', ['كمبيوتر', 'لابتوب', 'جهاز', 'برنامج', 'برمج', 'كود', 'code']), ('phone', ['جوال', 'هاتف', 'تطبيق', 'ايفون', 'آيفون']), ('screen', ['شاش', 'موقع', 'صفح', 'سبور', 'عرض']),
 ('pen', ['اكتب', 'كتاب', 'تكتب', 'يكتب', 'قلم', 'رسم', 'يرسم', 'سكربت', 'نص']), ('gear', ['اعداد', 'إعداد', 'ضبط', 'نظام', 'أدا', 'ادا', 'محرك', 'يشتغل', 'شغل', 'تلقائ']), ('check', ['صح', 'جاهز', 'خلاص', 'تمام', 'نجح', 'نجاح', 'أكيد', 'اكيد', 'فحص', 'يفحص']), ('cross', ['غلط', 'خطأ', 'أخطاء', 'اخطاء', 'فشل', 'ممنوع']),
 ('warning', ['انتبه', 'تحذير', 'خطر', 'خطير', 'مشكل', 'مشاكل']), ('target', ['هدف', 'اهداف', 'أهداف', 'ركز', 'تركيز', 'دقه', 'دقة', 'مهم', 'أهم', 'اهم']), ('book', ['شرح', 'درس', 'تعلم', 'تعليم', 'دور', 'كتب', 'معلوم', 'قصه', 'قصة']), ('chat', ['تعليقات', 'كومنت', 'سؤال', 'رد', 'كلام', 'محادث', 'قول', 'جمل']),
 ('rocket', ['انطلق', 'بدا', 'ابدأ', 'ابدا', 'إطلاق', 'اطلاق', 'قوي', 'أقوى', 'مستقبل']), ('lock', ['أمان', 'امان', 'حماي', 'سري', 'خصوصي', 'خاص']), ('search', ['بحث', 'ابحث', 'يبحث', 'دور', 'اكتشف', 'يحلل', 'يختار', 'شوف']), ('cloud', ['سحاب', 'cloud']), ('file', ['ملف', 'مستند', 'تقرير', 'ورق']), ('link', ['رابط', 'ربط']),
 ('mail', ['ايميل', 'إيميل', 'بريد', 'رسال']), ('cart', ['متجر', 'شراء', 'اشتر', 'منتج', 'طلب']), ('globe', ['عالم', 'انترنت', 'إنترنت', 'لغ', 'ناس']), ('key', ['مفتاح', 'حل', 'الحل']), ('fire', ['ترند', 'حار', 'نار', 'حماس']), ('car', ['سيار']), ('home', ['بيت', 'منزل', 'عقار']), ('cup', ['قهو', 'مقهى', 'كافيه', 'راح']),
 ('heart', ['حب', 'أحب', 'احب', 'جمهور', 'متابع']), ('star', ['أفضل', 'افضل', 'مميز', 'تقييم', 'احتراف']), ('calendar', ['يوم', 'أسبوع', 'اسبوع', 'شهر', 'جدول', 'خطه', 'خطة']), ('layers', ['طبق', 'مشاهد', 'مشهد', 'مراحل']), ('cube', ['مجسم', '3d', 'ابعاد', 'أبعاد']), ('wave', ['موسيق', 'مؤثر', 'مزامن', 'متزامن', 'ايقاع', 'إيقاع'])]
def variants(w):
    n = norm(w); return [n] + [n[len(p):] for p in ('وال', 'بال', 'لل', 'فال', 'ال', 'و', 'ب', 'ل', 'ف') if n.startswith(p) and len(n) - len(p) >= 2]
def icon_for(words, used=()):
    best = None
    for w in words:
        if any(v in ORD for v in variants(w)): continue
        for name, stems in ICONS:
            for s in stems:
                s2 = norm(s)
                if any(v == s2 or (len(s2) >= 3 and v.startswith(s2)) for v in variants(w)):
                    sc = len(s2) + (0 if name in used else 10)
                    if name not in used and (best is None or sc > best[0]): best = (sc, name)
    return best[1] if best else None

# ───────── الصوت والتفريغ ─────────
def prepare_audio(src, out, lead=.5, tail=.9):
    os.makedirs(os.path.join(out, 'vo'), exist_ok=True); dst = os.path.join(out, 'vo', 'vo_full.wav')
    r = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-vn', '-ac', '1', '-ar', '48000', '-af', f'adelay={int(lead * 1000)}:all=1,apad=pad_dur={tail}', '-c:a', 'pcm_s16le', dst], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode or not os.path.exists(dst): raise SystemExit('❌ ما قدرت أقرأ الصوت: ' + r.stderr[-300:])
    import wave
    with wave.open(dst) as w: dur = w.getnframes() / w.getframerate()
    return dst, dur
def transcribe(wav, out_json, model='large-v3'):
    r = subprocess.run([sys.executable, os.path.join(PLUGIN, 'engine', 'transcribe.py'), wav, out_json, '--model', model], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode or not os.path.exists(out_json): raise SystemExit('❌ فشل التفريغ المحلي: ' + (r.stderr or r.stdout)[-600:])
    return load_words(json.load(open(out_json, encoding='utf-8')))
def silences(wav, win=.02, least=.14):
    import numpy as np, wave
    with wave.open(wav) as f: sr = f.getframerate(); x = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768
    n = int(sr * win); k = len(x) // n; db = 20 * np.log10(np.sqrt((x[:k * n].reshape(k, n) ** 2).mean(1)) + 1e-6); act = db[db > -70]
    if not len(act): return []
    thr = max(-55., min(np.percentile(act, 90) - 30, np.percentile(act, 5) + 14 if np.percentile(act, 5) > -60 else -40)); q = db < thr; out, a = [], None
    for i in range(k + 1):
        if i < k and q[i]:
            if a is None: a = i
        elif a is not None:
            if (i - a) * win >= least: out.append((a * win, i * win))
            a = None
    return out
def snap(words, sil):
    """وِسبر يمدّد الكلمة فوق السكتة. نرجّع حدودها لمكان الصوت الفعلي عشان القلم يبدأ مع النطق والفقرات تنقسم صح."""
    for w in words:
        for a, b in sil:
            if b <= w['s'] or a >= w['e']: continue
            if a <= w['s'] + .06 and b < w['e'] - .04: w['s'] = round(b, 3)
            elif a > w['s'] + .06 and b >= w['e'] - .06: w['e'] = round(a, 3)
            elif a > w['s'] + .06 and b - a >= .22: w['s'], w['e'] = (round(b, 3), w['e']) if w['e'] - b > a - w['s'] else (w['s'], round(a, 3))
        w['e'] = max(w['e'], w['s'] + .05)
    for p, w in zip(words, words[1:]):
        if w['s'] <= p['s']: w['s'] = round(p['s'] + .02, 3); w['e'] = max(w['e'], w['s'] + .05)
        p['e'] = min(p['e'], max(w['s'], p['s'] + .02))
    return words
def load_words(d):
    if isinstance(d, dict) and 'segments' in d: ws = [w for s in d['segments'] for w in s.get('words', [])]
    elif isinstance(d, dict): ws = d.get('words') or [w for l in d.get('lines', []) for w in l.get('words', [])]
    else: ws = d
    out = []
    for w in ws:
        t = str(w.get('w', w.get('word', ''))).strip()
        if not norm(t):                                     # علامة لحالها («؟») تلتصق باللي قبلها
            if out and t: out[-1]['w'] += t
            continue
        s, e = float(w.get('s', w.get('start'))), float(w.get('e', w.get('end'))); s = max(s, out[-1]['s'] + .02) if out else s; out.append({'w': t, 's': round(s, 3), 'e': round(max(e, s + .05), 3)})
    return out
def align_script(script, heard):
    """السكربت المصحح يعطي الإملاء، والتفريغ يعطي التوقيت."""
    W = [w for w in script.split() if norm(w)]; A = [norm(w) for w in W]; B = [norm(h['w']) for h in heard]; T = [None] * len(W); hit = 0
    for tag, a0, a1, b0, b1 in difflib.SequenceMatcher(a=A, b=B, autojunk=False).get_opcodes():
        if b1 == b0 or a1 == a0: continue
        if tag == 'equal': hit += a1 - a0
        s0, e0, n = heard[b0]['s'], heard[b1 - 1]['e'], a1 - a0
        for k in range(n): T[a0 + k] = (heard[b0 + k]['s'], heard[b0 + k]['e']) if a1 - a0 == b1 - b0 else (s0 + (e0 - s0) * k / n, s0 + (e0 - s0) * (k + 1) / n)
    if not W or hit / len(W) < .5: raise SystemExit(f'❌ السكربت ما يطابق الصوت (تطابق {100 * hit // max(1, len(W))}%). راجع الملفين.')
    i = 0
    while i < len(T):
        if T[i]: i += 1; continue
        j = i
        while j < len(T) and not T[j]: j += 1
        a = T[i - 1][1] if i else max(0, T[j][0] - .25 * (j - i)); b = T[j][0] if j < len(T) else a + .25 * (j - i); b = max(b, a + .06 * (j - i))
        for k in range(i, j): T[k] = (a + (b - a) * (k - i) / (j - i), a + (b - a) * (k - i + 1) / (j - i))
        i = j
    out = []
    for w, (s, e) in zip(W, T): s = max(s, out[-1]['s'] + .02) if out else s; out.append({'w': w, 's': round(s, 3), 'e': round(max(e, s + .05), 3)})
    return out
def synth_words(text, lead=.5, wps=2.5):
    """نص بلا صوت: توقيت قراءة مريح عشان نفس المشاهد تشتغل بلا تعليق."""
    t, out = lead, []
    for line in [l for l in re.split(r'\n+', text) if l.strip()]:
        for w in line.split():
            if not norm(w): continue
            d = max(.2, min(.62, .1 + .055 * len(norm(w)))) * 2.5 / wps; out.append({'w': w, 's': round(t, 3), 'e': round(t + d, 3)}); t += d + .04
            if re.search(r'[.؟?!]$', w): t += .55
            elif re.search(r'[،,؛:]$', w): t += .22
        t += .5
    return out

# ───────── الفقرات ─────────
def beats(words, maxw=9):
    """يقسم الكلام عند النهايات والسكتات، وما يقطع بعد حرف جر أو أداة."""
    out, cur = [], []
    def flush():
        if cur: out.append(list(cur)); cur.clear()
    for i, w in enumerate(words):
        cur.append(w); nx = words[i + 1] if i + 1 < len(words) else None
        if not nx: break
        gap = nx['s'] - w['e']; bind = norm(w['w']) in JOIN_END; fresh = any(v in ORD for v in variants(nx['w'])) or norm(nx['w']) in OPEN
        if re.search(r'[.؟?!]$', w['w']) or gap > .75: flush()
        elif len(cur) >= 3 and not bind and (re.search(r'[،,؛:]$', w['w']) or gap > .24 or fresh): flush()
        elif len(cur) >= maxw and not bind or len(cur) >= maxw + 3: flush()
    flush(); res = []
    for b in out:                                           # كلمة أو كلمتين يتيمة تنضم لجارتها إذا ما بينهم نهاية جملة
        tail = len(b) <= 3 and ordinal(b) is None and not is_q(b) and norm(b[0]['w']) not in OPEN and not re.search(r'[.؟?!]$', res[-1][-1]['w']) if res else False
        if res and tail and len(res[-1]) + len(b) <= maxw + 1 and not re.search(r'[؟?!]$', res[-1][-1]['w']) and b[0]['s'] - res[-1][-1]['e'] < .9: res[-1] += b
        else: res.append(b)
    return res
def is_q(b): return bool(re.search(r'[؟?]$', b[-1]['w'])) or norm(b[0]['w']) in {norm(x) for x in ('هل', 'كم', 'ليش', 'وش', 'ايش', 'كيف', 'شلون')}
def weight(w):
    n = norm(w); return 6 if re.search(r'\d', n) else 5 if re.search(r'[a-z]', n) else 0 if n in STOP else 1 if n in OPEN or n in ORD else 2 + min(3, len(n) * .35)
CUT = {norm(x) for x in 'في من على إلى عن مع بدون بلا غير إلا و'.split()}
def phrase(b, maxw=5, lead=False):
    """أهم مقطع متصل من الجملة (نفس كلامه بالترتيب) بلا أدوات معلقة بالأطراف. القصيرة والسؤال ينكتبون كاملين."""
    if len(b) <= maxw + 1 or (is_q(b) and len(b) <= maxw + 3): return list(b)
    end = lambda i: i == len(b) or bool(re.search(r'[،,؛:.؟?!]$', b[i - 1]['w'])) or b[i]['s'] - b[i - 1]['e'] > .24
    def score(a, z):
        s = sum(weight(w['w']) for w in b[a:z]) - .45 * (z - a) - .12 * a + (2.5 if end(z) else 0) + (1.5 if a == 0 or end(a) else 0)
        if norm(b[z - 1]['w']) in JOIN_END: s -= 5
        if norm(b[a]['w']) in STOP: s -= 1.5
        if z < len(b) and norm(b[z]['w']) in CUT: s -= 2.5
        if a and norm(b[a - 1]['w']) in {'لا', 'ما', 'بدون', 'بلا', 'غير', 'مو'}: s -= 6          # ما نقطع النفي: المعنى ينقلب
        return s - sum(1.5 for i in range(a + 1, z) if end(i))
    a, z = max(((a, z) for a in range(1 if lead else len(b)) for z in range(a + 2, min(len(b), a + maxw) + 1)), key=lambda r: score(*r)); return b[a:z]
def emph(ws):
    k = max(range(len(ws)), key=lambda i: (weight(ws[i]['w']), i)); return k if weight(ws[k]['w']) > 2.5 else None
ORD = {norm(a): n for n, l in ((1, 'أول أولا أولاً الأول الأولى أولى'), (2, 'ثاني ثانيا ثانياً الثاني الثانية'), (3, 'ثالث ثالثا ثالثاً الثالث الثالثة'), (4, 'رابع رابعا رابعاً الرابع الرابعة'), (5, 'خامس خامسا الخامس الخامسة')) for a in l.split()}
OPEN = {norm(x) for x in 'والنتيجة فالنتيجة وأخيرا أخيرا وبعدين بعدين وبعدها لكن والحين وكذا'.split()}
def ordinal(b): return next((ORD[v] for w in b[:2] for v in variants(w['w']) if v in ORD), None)
def has(b, *xs): s = {v for w in b for v in variants(w['w'])}; return any(norm(x) in s for x in xs)

# ───────── السبورة ─────────
def board_sections(B, por, total):
    """يجمع الجمل بفقرات سبورة، ويضمن إن كل جملة تبقى مكتملة قبل المسح. الجملة اللي ما يكفيها الوقت تروح كابشن."""
    S, i, cap = [], 0, (3 if por else 4)
    def start(k): return B[k][0]['s']
    while i < len(B):
        sec = [i]; j = i + 1; q = is_q(B[i])
        while j < len(B) and len(sec) < cap and not q:
            o, op = ordinal(B[j]), any(ordinal(B[k]) for k in sec)
            if is_q(B[j]) or start(j) - start(i) > 13 or (o == 1) or (op and not o and len(sec) >= 2 and has(B[j], 'النتيجة', 'أخيرا', 'لكن', 'والحين', 'كذا')): break
            sec.append(j); j += 1
        nums = [k for k in sec if ordinal(B[k]) is not None]; shown = nums if len(nums) >= 2 else list(sec)
        def hold(end): nx = start(end) if end < len(B) else total; ph = phrase(B[shown[-1]], 5 if len(shown) > 1 else 7, not S and len(shown) == 1); return nx - ERASE - .02 - (ph[-1]['s'] + .4)
        need = HOLD_Q if q and not S else HOLD
        while hold(j) < need:
            if j < len(B) and start(j) - start(i) < (22 if len(nums) >= 2 else 15): j += 1                     # نكمّل على نفس السبورة والجملة التالية كابشن
            elif len(shown) > 1: shown.pop()
            else: break
        S.append({'beats': list(range(i, j)), 'shown': shown}); i = j
    return S
def word_ops(ws, t_min, t_max):
    ops, t = [], t_min
    for k, w in enumerate(ws):
        at = max(w['s'] - .05, t); nx = ws[k + 1]['s'] - .05 if k + 1 < len(ws) else t_max; d = min(max(.16, .1 + .055 * len(norm(w['w']))), .55, max(.14, nx - at)); ops.append([round(at, 3), round(d, 3)]); t = at + d
    return ops, t
def board_scene(sec, B, a, b, idx, last, theme, first, used):
    """عناصر الفقرة بأوقات مطلقة ثم تتحول لأوقات المشهد. ترتيب القلم: رقم، كلمات، إبراز، رسمة — كلها قبل ما تبدأ الجملة التالية."""
    shown, items, sfx, local = sec['shown'], [], [], []
    ords = [ordinal(B[k]) for k in shown]; steps = sum(o is not None for o in ords) >= 2; split = len(shown) == 2 and (has(B[shown[1]], 'لكن', 'بينما', 'بدل', 'مقابل', 'بعد') and has(B[shown[0]], 'قبل', 'الناس', 'العادي', 'القديم', 'أغلب'))
    flow = not steps and not split and len(shown) >= 2 and sum(norm(B[k][0]['w']) in {norm(x) for x in ('ثم', 'بعدين', 'وبعدين', 'بعدها', 'وبعدها', 'وأخيرا', 'فالنتيجة')} for k in shown[1:]) >= 1
    lay = 'steps' if steps else 'split' if split else 'flow' if flow else 'hero' if len(shown) == 1 else 'stack'
    erase = None if last else b - ERASE; stop = (erase if erase is not None else b) ; t = a + (.5 if first else .02)
    div = None
    for n, k in enumerate(shown):
        ws = phrase(B[k], 5 if len(shown) > 1 else 7, first and not n)      # أول جملة بالفيديو تبدأ من أول كلمة: ما نفتح بسبورة فاضية
        if ords[n] and len(ws) > 2 and any(v in ORD for v in variants(ws[0]['w'])) and steps: ws = ws[1:]
        nxt = B[shown[n + 1]][0]['s'] - .08 if n + 1 < len(shown) else stop - .9
        it = {}
        if split and n == 1: div = [t + .02, .3]; t += .34
        if steps: d = .3; at = max(t, ws[0]['s'] - .05 - d); it['num'] = {'text': str(ords[n] or n + 1), 'at': at, 'dur': d}; t = at + d
        if flow and n: at = max(t, ws[0]['s'] - .4); it['arrow'] = {'at': at, 'dur': .32}; t = at + .32
        ops, end = word_ops(ws, t, max(nxt, ws[-1]['s'] + .3)); e = emph(ws)
        it['words'] = [{'w': clean(w['w']), 'at': o[0], 'dur': o[1], **({'emph': True} if i == e else {})} for i, (w, o) in enumerate(zip(ws, ops))]; it['spoken'] = [w['s'] for w in ws]
        sfx += [('scratch', o[0], .17, min(.3, o[1])) for o in ops]; t = end; free = nxt - t
        q = is_q(B[k]); ic = icon_for([w['w'] for w in ws], used) or icon_for([w['w'] for w in B[k]], used) or ('question' if q else None)
        idur = min(.85, free * .62) if ic else 0
        if ic and idur >= .34: used.append(ic)
        else: ic, idur = None, 0
        ddur = min(.38, free - idur - .08)
        if e is not None and ddur >= .18:
            typ = 'circle' if re.search(r'\d', ws[e]['w']) or (len(ws) > 1 and q) else ['underline', 'highlight', 'circle', 'box'][(idx + n) % 4]
            if typ == 'box' and len(ws) > 3: typ = 'underline'
            it['deco'] = {'type': typ, 'word': e, 'at': t + .03, 'dur': ddur}; sfx.append(('scratch', t + .03, .24, ddur)); t += .03 + ddur
        if ic: it['icon'] = {'name': ic, 'at': t + .04, 'dur': idur}; sfx += [('scratch', t + .04 + idur * f, .2, .16) for f in (0, .3, .62)]; t += .04 + idur
        it['done'] = max(ops[-1][0] + ops[-1][1], 0); items.append(it)
    if first: sfx.append(('impact', a + .42, .34, None))
    if erase is not None: sfx.append(('slide', erase, .5, ERASE))
    hold = (stop - items[-1]['done']); rel = lambda x: round(x - a, 3)
    for it in items:
        for w in it['words']: w['at'] = rel(w['at'])
        for q in ('num', 'icon', 'deco', 'arrow'):
            if q in it: it[q]['at'] = rel(it[q]['at']); it[q]['dur'] = round(it[q]['dur'], 3)
        it['late'] = [round(w['at'] + a - s, 3) for w, s in zip(it['words'], it.pop('spoken'))]; it['done'] = rel(it['done'])
    p = {'theme': theme, 'layout': lay, 'enter': first, 'items': items, 'iconRight': False, **({'divider': {'at': rel(div[0]), 'dur': div[1]}} if div else {}), **({'eraseAt': rel(erase), 'eraseDur': ERASE} if erase is not None else {})}
    return p, sfx, round(hold, 3)

# ───────── مشهد لكل أسلوب آخر ─────────
def scene_params(style, ws, full, a, n, variant, label, used, brand, por=True):
    W = [{'w': clean(w['w']), 'at': round(max(.02, w['s'] - a - .04), 3)} for w in ws]; e = emph(ws); txt = ' '.join(w['w'] for w in W)
    if e is not None: W[e]['emph'] = True
    p = {'vt': [w['at'] for w in W], 'vtText': txt}; ic = icon_for([w['w'] for w in ws], used) or icon_for([w['w'] for w in full], used)
    if ic: used.append(ic)
    if style in ('editorial', 'story'):
        return {'words': W, 'n': n, 'lay': (n - 1 + {'numbers': 0, 'panel': 1, 'quote': 2}.get(variant, 0)), 'tod': {'dusk': 0, 'day': 1, 'night': 2}.get(variant, 0), 'label': label, 'icon': ic or ('question' if is_q(full) else 'star' if style == 'story' else None)}
    if style == 'kinetic':
        L = 1 if len(W) <= 2 else 2 if len(W) <= 5 else 3; k = -(-len(W) // L); rows = [W[i:i + k] for i in range(0, len(W), k)]; ys = {1: [.5], 2: [.4, .6], 3: [.3, .5, .7]}[len(rows)]
        big = {'stack': 0, 'slam': 1, 'offset': 2}.get(variant, 0); out = []
        for i, r in enumerate(rows):
            em = [w['w'] for w in r if w.get('emph')]; tx = ' '.join(w['w'] for w in r); fit = int((880 if por else 1500) / max(1, .5 * len(tx))); out.append({'text': ' '.join(w['w'] for w in r), 'at': r[0]['at'], 'words': [round(w['at'] - r[0]['at'], 3) for w in r], 'y': ys[i] + (.03 if (i + n) % 2 and big == 2 else 0), 'size': min(fit, 176 if em else (128 if big != 1 else 150)), 'emph': em, 'hold': True, **({'fx': 'slam'} if big == 1 and (i + n) % 2 else {}), **({'underline': True} if em and n % 2 else {})})
        return {'lines': out}
    if style == 'cinematic': return {**p, 'arabic': txt, 'emph': [W[e]['w']] if e is not None else []}
    if style == 'parallax': return {**p, 'title': txt}
    if style == 'three3d': T = re.sub(r'[؟!?.]', '', W[e]['w'] if e is not None else txt); return {**p, 'title': T, 'titleH': round(min(1.5, 11 / max(1, len(T))), 2), 'titleY': -1.75 if por else -1.8, 'scale3d': 1 if por else .8, 'offset3d': [0, .55 if por else .3, 0], 'sub': txt, 'icons': [w['w'][:6] for w in W if re.fullmatch(r'[A-Za-z0-9.%+]{1,6}', w['w'])][:4]}
    if style == 'collage': return {**p, 'headline': txt, 'masthead': brand or label or 'الفكرة', 'note': W[e]['w'] if e is not None else '', 'caption': '', 'emph': [W[e]['w']] if e is not None else []}
    if style == 'ui': return {'feature': txt}
    return p
SFX = {'pen': [], 'deep': [('boom', 0, .3)], 'tech': [('whoosh', 0, .3), ('shimmer', .9, .2)], 'hits': [], 'ui': [('slide', .1, .35), ('tick', 2.2, .4)], 'paper': [('swoosh-pass', .1, .35), ('slide', .55, .3), ('slide', .85, .3)], 'air': [('swoosh-pass', 0, .22)], 'print': [('slide', .02, .42)], 'travel': [('swoosh-pass', .3, .32)]}

def fit_total(words, total, brief, direction, variant):
    """يمدد آخر سبورة لين تكمل آخر جملة HOLD قبل النهاية أو بطاقة الختام، بدون ما يحتاج المستخدم يضيف صمت بصوته."""
    for _ in range(4):
        holds = plan(words, total, brief, direction, variant)[4].get('holds')
        if not holds or holds[-1] >= HOLD: break
        total = round(total + HOLD - holds[-1] + .01, 3)
    return total
def plan(words, total, brief, direction, variant, brand_name=''):
    """يرجع (مشاهد، مؤثرات، أسطر الصوت، معرفات الكابشن، مقاييس التزامن)."""
    dr = D.DIRECTIONS[direction]; por = brief['_por']; scenes, cues, used = [], [], []; styles = dr['scenes']; label = brief.get('label', '')
    B = beats(words, 9 if direction in ('live-whiteboard', 'hybrid-motion') else dr['rhythm'][0]); capt = set(); themes = D.DIRECTIONS['live-whiteboard']['variants']
    if direction == 'live-whiteboard' or styles == ['whiteboard']:
        secs = board_sections(B, por, total); lates, holds = [], []
        for i, s in enumerate(secs):
            a = 0 if i == 0 else B[s['beats'][0]][0]['s'] - .02; b = total if i == len(secs) - 1 else B[secs[i + 1]['beats'][0]][0]['s'] - .02; prm, fx, hold = board_scene(s, B, a, b, i, i == len(secs) - 1, variant, i == 0, used)
            used[:] = used[-4:]; capt |= {k for k in s['beats'] if k not in s['shown']}; cues += fx; holds.append(hold); lates += [x for it in prm['items'] for x in it['late']]
            scenes.append(dict(style='whiteboard', start=a, end=b, params=prm, transition=None, beats=s['beats']))
        met = {'pen_late_max': max(lates), 'pen_late_avg': round(sum(lates) / len(lates), 3), 'hold_min': min(holds), 'holds': holds}
    else:
        mind = dr['rhythm'][1]; G = []
        for k, b in enumerate(B):                            # نضم الجمل القصيرة عشان المشهد يتنفس
            if G and (B[k][0]['s'] - B[G[-1][0]][0]['s']) < mind: G[-1].append(k)
            else: G.append([k])
        if len(G) > 1 and total - B[G[-1][0]][0]['s'] < mind: last = G.pop(); G[-1] += last
        wb = 0
        for i, g in enumerate(G):
            st = styles[(i + (1 if variant == 'board-3d' else 0)) % len(styles)]; a = 0 if i == 0 else B[g[0]][0]['s'] - .14; b = total if i == len(G) - 1 else B[G[i + 1][0]][0]['s'] - .14; ws = [w for k in g for w in B[k]]
            tr = dr['transitions'][(i - 1) % len(dr['transitions'])] if i else None
            if st == 'whiteboard':                           # سبورة داخل الهجين: لوح جديد كل مرة
                prm, fx, _ = board_scene({'shown': g[:3 if por else 4]}, B, a, b, i, True, themes[wb % len(themes)], False, used); wb += 1; cues += fx; capt |= set(g[3 if por else 4:])
            else:
                lim = {'kinetic': 10, 'editorial': 16, 'story': 13}.get(st, 7); sh = ws if len(ws) <= lim else phrase(ws, lim) if st not in ('editorial', 'story', 'kinetic') else ws[:lim]
                if len(sh) < len(ws): capt |= {k for k in g if any(w not in sh for w in B[k])}
                prm = scene_params(st, sh, ws, a, i + 1, variant, label, used, brand_name, por); used[:] = used[-3:]; cues += [(t, a + o, gn, None) for t, o, gn in SFX[dr['sfx']] if a + o < b]
                if st == 'kinetic': cues += [('pop', a + w['at'], .3, None) for ln in prm['lines'] for w in [{'at': ln['at'] + o} for o, x in zip(ln['words'], ln['text'].split()) if x in ln['emph']]]
            if tr: cues.append(('whoosh' if i % 2 else 'reverse-whoosh', a, .3, None))
            scenes.append(dict(style=st, start=a, end=b, params=prm, transition=dict(tr) if tr else None, beats=g))
        met = {}
    vo = [{'id': f'L{k + 1}', 'text': ' '.join(w['w'] for w in b), 'start': b[0]['s'], 'end': b[-1]['e'], 'dur': round(b[-1]['e'] - b[0]['s'], 3), 'words': b} for k, b in enumerate(B)]
    mode = brief.get('captions', 'auto'); caps = [] if mode == 'off' else [v['id'] for v in vo] if mode == 'all' else [f'L{k + 1}' for k in sorted(capt)]
    for i, s in enumerate(scenes): s.update(id=f's{i + 1}', start=round(s['start'], 3), end=round(s['end'], 3), text=' '.join(w['w'] for k in s['beats'] for w in B[k]))
    return scenes, sorted([{'type': t, 'at': round(max(0, at), 3), 'gain': g, **({'dur': round(d, 3)} if d else {})} for t, at, g, d in cues], key=lambda c: c['at']), vo, caps, met

def av_offset(vo_wav, mp4, maxlag=1.5):
    """إزاحة الصوت بالملف المصدَّر عن ملف التعليق اللي انبنت عليه المشاهد (ث) + قوة التطابق. قياس مباشر للموجة، ما يعتمد على تقدير وِسبر."""
    import numpy as np
    def env(p):
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vn', '-ac', '1', '-ar', '8000', '-af', 'highpass=f=150,lowpass=f=3000', '-f', 's16le', '-'], capture_output=True)
        x = np.frombuffer(r.stdout, np.int16).astype(np.float64); n = len(x) // 40; e = np.log1p(np.sqrt((x[:n * 40].reshape(n, 40) ** 2).mean(1))); return e
    a, b = env(vo_wav), env(mp4); n = min(len(a), len(b)); L = int(maxlag / .005)
    if n < 4 * L // 3: L = n // 3
    best = (-2, 0)
    for k in range(-L, L + 1):
        x, y = (a[:n - k], b[k:n]) if k >= 0 else (a[-k:n], b[:n + k]); c = float(np.corrcoef(x, y)[0, 1])
        if c > best[0]: best = (c, k)
    return round(best[1] * .005, 3), round(best[0], 3)
def compare(planned, heard):
    """تزامن الملف المصدَّر: نسبة الكلام الموجود وفرق توقيته عن الخطة."""
    A, B = [norm(w['w']) for w in planned], [norm(w['w']) for w in heard]; off = []
    for tag, a0, a1, b0, b1 in difflib.SequenceMatcher(a=A, b=B, autojunk=False).get_opcodes():
        if tag == 'equal': off += [heard[b0 + k]['s'] - planned[a0 + k]['s'] for k in range(a1 - a0)]
    off.sort(); return {'match': round(len(off) / max(1, len(A)), 3), 'offset': round(off[len(off) // 2], 3) if off else None}
