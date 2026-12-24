#!/usr/bin/env python3
"""اتجاهات الموشن الاثنا عشر + سجل آخر 10 فيديوهات لكل مشروع (NALAHMEDY Motion Engine 1.1)

كل اتجاه منظومة كاملة: تكوين، حركة، إيقاع، انتقالات، عرض معلومات، مؤثرات. تغيير الألوان وحده ما ينحسب اتجاهًا جديدًا.
السجل ملف محلي خارج البلقن (~/.nalahmedy-video/style-ledger.json): ما ينرفع لأي مكان وما ينمسح مع التحديث.
  python directions.py list                                  الاتجاهات ومتطلباتها
  python directions.py pick <مشروع> [--text "..."] [--voice] يختار الاتجاه المناسب بلا تكرار (ما يسجّل)
  python directions.py history <مشروع>                       آخر 10 فيديوهات
  python directions.py add <مشروع> <فيديو> <اتجاه> [نسخة]    تسجيل فيديو انعمل خارج المحرك (دافنشي، كاب كت...)
"""
import json, os, re, sys, time, tempfile
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
import brand as NVB
KEEP = 10
def ledger_path(): return os.environ.get('NV_LEDGER') or os.path.join(os.path.expanduser('~'), '.nalahmedy-video', 'style-ledger.json')

# scenes: أساليب المشاهد (تتناوب بالترتيب) · variants: نسخ داخل الاتجاه تغيّر التكوين والسطح لو اضطرينا نرجع له
# rhythm: كلمات المشهد الواحد (أقصى) وأقل مدة · needs: مادة لازم تتوفر · stems: كلمات ترجّح الاتجاه
DIRECTIONS = {
 'live-whiteboard': dict(ar='سبورة حية', scenes=['whiteboard'], variants=['white', 'chalk', 'paper', 'glass', 'kraft'], transitions=[None], rhythm=(9, 3.2), sfx='pen',
    composition='سطح كتابة كامل بصفوف وخطوات ومقارنات', motion='قلم يكتب ويرسم مع الصوت وكاميرا تقرّب على العنصر', rhythm_ar='فقرات 6–14 ث تنتهي بممسحة', info='كلمات مفتاحية بخط اليد + رسمات', trans='ممسحة السبورة',
    stems=['شرح', 'كيف', 'شلون', 'خطو', 'ليش', 'فرق', 'مقارن', 'طريق', 'تعلم', 'درس', 'معلوم', 'يعني']),
 'cinematic-motion': dict(ar='موشن سينمائي', scenes=['cinematic', 'parallax'], variants=['embers', 'valley'], transitions=[{'type': 'crossfade', 'dur': .5}, {'type': 'zoom', 'dur': .6}], rhythm=(7, 3.0), sfx='deep',
    composition='عنوان بالمنتصف بأشرطة سينمائية وعمق ضباب', motion='دفع كاميرا بطيء ووهج عدسة', rhythm_ar='هادئ 3–6 ث', info='جملة وحدة بكل لقطة + كابشن', trans='ذوبان ودفع للداخل', stems=['قصة', 'حلم', 'مستقبل', 'رحل', 'تخيل', 'لحظ', 'ذكرى']),
 '3d-motion': dict(ar='موشن ثلاثي الأبعاد', scenes=['three3d'], variants=['orbit', 'low'], transitions=[{'type': 'zoom', 'dur': .4}, {'type': 'push', 'dir': 'up', 'dur': .4}], rhythm=(6, 3.2), sfx='tech',
    composition='مجسم زجاج ومعدن بالمركز وعنوان مجسّم', motion='كاميرا تدور حول المجسم بإضاءة وظل', rhythm_ar='متوسط 3–5 ث', info='كلمات قصيرة مجسمة + كابشن', trans='زوم داخل المشهد', stems=['3d', 'مجسم', 'تقني', 'معالج', 'جهاز', 'شريح', 'روبوت']),
 'kinetic-typography': dict(ar='تايبوغرافي حركي', scenes=['kinetic'], variants=['stack', 'slam', 'offset'], transitions=[{'type': 'push', 'dir': 'up', 'dur': .28}, {'type': 'push', 'dir': 'rtl', 'dur': .28}, {'type': 'wipe', 'dir': 'rtl', 'dur': .32}], rhythm=(8, 1.8), sfx='hits',
    composition='النص يملى الإطار بأحجام متفاوتة', motion='كل كلمة تضرب لحظة نطقها', rhythm_ar='سريع 2–3.5 ث', info='الكلام كله نص متحرك', trans='دفع سريع', stems=['لا', 'أبدا', 'اسمع', 'ركز', 'أقوى', 'سر', 'خطأ', 'غلط', 'توقف']),
 'ui-animation': dict(ar='أنيميشن واجهات', scenes=['ui'], variants=['device'], transitions=[{'type': 'push', 'dir': 'rtl', 'dur': .4}], rhythm=(8, 4.0), sfx='ui', needs='ui',
    composition='جهاز افتراضي بالمركز', motion='مؤشر ونقر وتقريب على الزر', rhythm_ar='خطوة خطوة 4–6 ث', info='واجهة تفاعلية + كابشن', trans='سحب شاشات', stems=['تطبيق', 'زر', 'اضغط', 'واجه', 'إعداد', 'اعداد']),
 'paper-cutout': dict(ar='قصاصات ورق', scenes=['collage'], variants=['news', 'wall'], transitions=[{'type': 'push', 'dir': 'rtl', 'dur': .4}, {'type': 'blinds', 'n': 6, 'dur': .45}], rhythm=(7, 3.4), sfx='paper',
    composition='قصاصات وصحف متراكبة بشريط لاصق', motion='أوراق تطيح وتتمزق وكاميرا تتنقل بينها', rhythm_ar='متوسط 3.5–6 ث', info='ترويسة وملاحظات ورقية + كابشن', trans='تمزيق وستائر', stems=['خبر', 'اخبار', 'أخبار', 'عاجل', 'أعلن', 'اعلن', 'صحيف', 'تقرير']),
 'parallax': dict(ar='بارالاكس بعمق', scenes=['parallax'], variants=['layers'], transitions=[{'type': 'crossfade', 'dur': .6}], rhythm=(7, 3.4), sfx='air',
    composition='طبقات منظر والعنوان خلف المقدمة', motion='كاميرا تعبر الطبقات بسرعات مختلفة', rhythm_ar='هادئ 4–6 ث', info='عنوان داخل المشهد + كابشن', trans='ذوبان طويل', stems=['مكان', 'سفر', 'جبل', 'بحر', 'صحراء', 'طبيع', 'مدين']),
 'editorial-motion': dict(ar='موشن تحريري', scenes=['editorial'], variants=['numbers', 'panel', 'quote'], transitions=[{'type': 'push', 'dir': 'up', 'dur': .42}, {'type': 'wipe', 'dir': 'ltr', 'dur': .4}], rhythm=(11, 2.4), sfx='print',
    composition='شبكة مجلة بأرقام ضخمة ولوح لون يعيد تقسيم الصفحة', motion='خطوط ترتسم وكلمات تطلع من خط مخفي', rhythm_ar='متزن 2.5–5 ث', info='جمل كاملة مرقّمة ومقتبسة', trans='قلب صفحات', stems=['رأي', 'سبب', 'أسباب', 'اسباب', 'حقيق', 'نصيح', 'تجرب', 'أهم', 'اهم']),
 'product-animation': dict(ar='أنيميشن منتج', scenes=['product'], variants=['hero'], transitions=[{'type': 'zoom', 'dur': .4}], rhythm=(8, 5.0), sfx='tech', needs='product',
    composition='المنتج بطل المشهد والمميزات حوله', motion='دوران وإضاءة وقبل/بعد', rhythm_ar='إعلاني 5–9 ث', info='مميزات وسعر ودعوة', trans='زوم', stems=['منتج', 'اشتر', 'خصم', 'سعر', 'متجر']),
 'visual-storytelling': dict(ar='قصة مصورة', scenes=['story'], variants=['dusk', 'day', 'night'], transitions=[None], rhythm=(10, 2.8), sfx='travel',
    composition='عالم أفقي وكل فكرة محطة عليه', motion='كاميرا وحدة ما تنقطع تمشي بين المحطات', rhythm_ar='سردي 3–5 ث', info='رسمة كبيرة + جملة تحتها', trans='بلا قطع: سير مستمر', stems=['كان', 'بديت', 'بدأ', 'رحل', 'قصة', 'يوم', 'بعدها', 'صار', 'مشوار']),
 'screen-demonstration': dict(ar='شرح شاشة', scenes=['ui'], variants=['shots'], transitions=[{'type': 'push', 'dir': 'rtl', 'dur': .4}], rhythm=(9, 4.0), sfx='ui', needs='shots',
    composition='لقطات شاشة حقيقية داخل جهاز', motion='تقريب تعليمي على مكان الشرح', rhythm_ar='خطوة خطوة', info='الشاشة نفسها + كابشن', trans='سحب شاشات', stems=['موقع', 'شاشة', 'افتح', 'نافذ']),
 'hybrid-motion': dict(ar='موشن هجين', scenes=['kinetic', 'editorial', 'whiteboard', 'three3d'], variants=['type-board', 'board-3d'], transitions=[{'type': 'zoom', 'dur': .35}, {'type': 'flash', 'dur': .25}, {'type': 'iris', 'dur': .45}, {'type': 'push', 'dir': 'up', 'dur': .3}], rhythm=(8, 2.4), sfx='hits',
    composition='يتبدل بالكامل كل مشهد', motion='كل مشهد بتقنية مختلفة', rhythm_ar='متفاوت مقصود 2–6 ث', info='نص وسبورة ومجسم', trans='زوم وفلاش وعدسة', stems=['أدوات', 'ادوات', 'كل', 'مجموع', 'أفضل', 'افضل']),
}
ALIASES = {'whiteboard': 'live-whiteboard', 'board': 'live-whiteboard', 'سبورة': 'live-whiteboard', 'cinematic': 'cinematic-motion', '3d': '3d-motion', 'three3d': '3d-motion', 'kinetic': 'kinetic-typography', 'typography': 'kinetic-typography',
 'ui': 'ui-animation', 'paper': 'paper-cutout', 'collage': 'paper-cutout', 'كولاج': 'paper-cutout', 'editorial': 'editorial-motion', 'product': 'product-animation', 'story': 'visual-storytelling', 'storytelling': 'visual-storytelling', 'screen': 'screen-demonstration', 'hybrid': 'hybrid-motion'}
for _k, _v in DIRECTIONS.items(): ALIASES[_v['ar']] = _k

def resolve(name):
    k = re.sub(r'[\s_]+', '-', str(name).strip().lower()); k = k if k in DIRECTIONS else ALIASES.get(k, ALIASES.get(str(name).strip()))
    if not k: raise SystemExit(f'❌ اتجاه غير معروف: {name}\nالمتاح: ' + '، '.join(DIRECTIONS))
    return k
def slug(p): return re.sub(r'\s+', '-', str(p or '').strip().lower())

def load():
    p = ledger_path()
    if not os.path.exists(p): return {'version': 1, 'projects': {}}
    try:
        with open(p, encoding='utf-8') as f: d = json.load(f)
        if isinstance(d.get('projects'), dict): return d
        raise ValueError('projects')
    except (ValueError, AttributeError):                                            # سجل تالف: ننقله جنب وما نمسحه
        bad = p + time.strftime('.bad-%Y%m%d-%H%M%S'); os.replace(p, bad); print(f'⚠ سجل الأساليب كان تالفًا، انحفظ في {bad} وبدأنا سجلًا جديدًا'); return {'version': 1, 'projects': {}}
def save(d):
    p = ledger_path(); os.makedirs(os.path.dirname(p), exist_ok=True); fd, t = tempfile.mkstemp(dir=os.path.dirname(p), suffix='.tmp')
    with os.fdopen(fd, 'w', encoding='utf-8') as f: json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(t, p)
def history(project): return load()['projects'].get(slug(project), {}).get('videos', [])[-KEEP:]

def eligible(ctx):
    have = {k for k in ('ui', 'product', 'shots') if ctx.get(k)}
    return [k for k, d in DIRECTIONS.items() if not d.get('needs') or d['needs'] in have]
def fit(k, text):
    d = DIRECTIONS[k]; tk = re.findall(r'\w+', (text or '').lower()); n = 0
    for w in tk:
        c = [w] + [w[len(p):] for p in ('وال', 'بال', 'ال', 'و', 'ب', 'ل', 'ف') if w.startswith(p) and len(w) - len(p) >= 2]
        if any(x == s or (len(s) >= 3 and x.startswith(s)) for x in c for s in d['stems']): n += 1
    return n
def pick(project, text='', ctx=None, want=None, video=None):
    """يرجع (اتجاه، نسخة، سبب). الفيديو نفسه لو انعاد رندره ياخذ نفس اختياره وما ينحسب تكرارًا."""
    hist = [h for h in history(project)]; same = next((h for h in hist if video and h.get('video') == video), None)
    if same and not want: return same['direction'], same.get('variant'), 'نفس الفيديو (إعادة رندر): نثبت على اتجاهه المسجّل'
    hist = [h for h in hist if h.get('video') != video]
    def variant(k):
        used = [h.get('variant') for h in hist if h['direction'] == k]; vs = DIRECTIONS[k]['variants']
        return next((v for v in vs if v not in used), min(vs, key=lambda v: max((i for i, u in enumerate(used) if u == v), default=-1)))
    if want and want != 'auto':
        k = resolve(want); rep = any(h['direction'] == k for h in hist); return k, variant(k), 'محدد يدويًا' + ('، وهو مستخدم في آخر 10 فيديوهات فتغيّرت نسخته' if rep else '')
    ok = eligible(ctx or {}); last = {h['direction']: i for i, h in enumerate(hist)}; fresh = [k for k in ok if k not in last]
    if fresh:
        k = max(fresh, key=lambda q: (fit(q, text), -list(DIRECTIONS).index(q))); skipped = [q for q in ok if q in last and fit(q, text) > fit(k, text)]
        return k, variant(k), (f'ما انستخدم في آخر {len(hist)} فيديو' if hist else 'أول فيديو مسجّل للمشروع') + f'، ملاءمة النص {fit(k, text)}' + (f'، وتجاوزنا {"، ".join(DIRECTIONS[q]["ar"] for q in skipped)} لأنه مستخدم قريب' if skipped else '')
    k = min(ok, key=lambda q: last[q]); return k, variant(k), 'كل الاتجاهات المناسبة مستخدمة في آخر 10، فاخترنا الأقدم بنسخة مختلفة'
def record(project, video, direction, variant=None, **meta):
    if not project: return
    k = resolve(direction); d = load(); P = d['projects'].setdefault(slug(project), {'videos': []}); D = DIRECTIONS[k]
    P['videos'] = [v for v in P['videos'] if v.get('video') != video]
    P['videos'].append({'video': video, 'date': time.strftime('%Y-%m-%d'), 'direction': k, 'variant': variant, 'composition': D['composition'], 'motion': D['motion'], 'rhythm': D['rhythm_ar'], 'transitions': D['trans'], 'info': D['info'], **meta})
    P['videos'] = P['videos'][-KEEP:]; save(d)

def brand_for(project, brand, start=None):
    """هوية كل مشروع مستقلة. ترجع dict (هوية) أو 'neutral'. ما فيه هوية شخصية مدمجة."""
    s = slug(project); d = load(); P = d['projects'].get(s, {})
    if isinstance(brand, dict):
        if s and P.get('brand') != brand: d['projects'].setdefault(s, {'videos': []})['brand'] = brand; save(d)
        return brand
    want = str(brand or '').strip()
    if want == 'neutral': return 'neutral'
    if want.lower().endswith('.json'):
        b = NVB.read(want)
        if not b: raise SystemExit(f'❌ ملف الهوية ما فيه هوية: {want}')
        return b
    if not want and isinstance(P.get('brand'), dict): return P['brand']       # هوية العميل المحفوظة
    found = NVB.find(start, project)
    if found: return found
    if want and want != 'auto':
        raise SystemExit(f'❌ ما فيه ملف هوية يشمل المشروع «{project}».\nاكتب الهوية في brand (palette واسم)، أو ضع brand.json في مجلد المشروع، أو استخدم "neutral".')
    return 'neutral'

def main(a):
    if not a or a[0] == 'list':
        for k, d in DIRECTIONS.items(): print(f"• {k} ({d['ar']}){'  [يحتاج: ' + d['needs'] + ']' if d.get('needs') else ''}\n    تكوين: {d['composition']} | حركة: {d['motion']} | إيقاع: {d['rhythm_ar']} | عرض: {d['info']} | انتقال: {d['trans']}")
    elif a[0] == 'pick' and len(a) > 1:
        text = a[a.index('--text') + 1] if '--text' in a else ''; k, v, w = pick(a[1], text, {x: '--' + x in a for x in ('ui', 'product', 'shots')}); print(f'{k} / {v}\n{w}')
    elif a[0] == 'history' and len(a) > 1:
        h = history(a[1]); print('\n'.join(f"{x['date']}  {x['video']}: {x['direction']} / {x.get('variant')}" for x in h) or 'ما فيه فيديوهات مسجّلة')
    elif a[0] == 'add' and len(a) > 3: record(a[1], a[2], a[3], a[4] if len(a) > 4 else None); print('✅ انسجّل')
    else: print(__doc__)
if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    main(sys.argv[1:])
