#!/usr/bin/env python3
"""NALAHMEDY Motion Engine 1.1 — AI-Powered Motion Graphics (محرك الموشن جرافيك الذكي)

الأوامر:
  python mne.py probe                              اكتشاف الجهاز (معالج، كرت، ذاكرة، ترميز مُختبر فعلياً)
  python mne.py direct brief.json -o <مجلد>       المخرج الذكي: يحلل السكربت ويبني مشروع موشن كامل
  python mne.py render <مجلد> [--quality auto|fast|pro|cinematic] [--4k] [--preview]
  python mne.py export <مجلد> --formats mp4,prores,png,webm,sfx,timing
  python mne.py qa <مجلد|فيديو> [--fix]            فاحص الجودة
  python mne.py make brief.json -o <مجلد> [...]    الكل مرة وحدة: direct → render → audio → export → qa
  python mne.py voice صوت.wav -o <مجلد> --project <مشروع> [--direction auto|سبورة|…] [--script نص.txt] [--aspect 16:9] [--plan-only]
                                                   فيديو كامل من تعليق صوتي فقط (بلا مقدّم): تفريغ محلي ← مشاهد متزامنة ← رندر ← صوت ← فحص
  python mne.py finish <مجلد>                      بعد تعديل المشاهد بيدك: رندر ← صوت ← تصدير ← فحص ← تسجيل بالسجل
  python mne.py directions [list|pick|history|add]  الاتجاهات الـ12 وسجل آخر 10 فيديوهات لكل مشروع
  python mne.py motions [list|add <اسم> <ملف.js>]  مكتبة الحركات المحفوظة
كل الرسائل بالعربي. لا يستخدم أي خدمة مدفوعة أو اتصال خارجي.
"""
import argparse, json, os, re, shutil, subprocess, sys, time, platform, math, glob, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import directions as DIR
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
import brand as NVB
import voiceover as VO

HERE = os.path.dirname(os.path.abspath(__file__))
PLUGIN = os.path.dirname(HERE)
HW = os.path.join(os.path.expanduser('~'), '.nalahmedy-video', 'hw.json')   # مواصفات جهاز المستخدم: تنحفظ خارج البلغن وما تنشحن معه
os.makedirs(os.path.dirname(HW), exist_ok=True)
MOTION = os.path.join(PLUGIN, 'video-ad-editor', 'motion')
VERSION = '1.1.0'
sys.stdout.reconfigure(encoding='utf-8', errors='replace') if hasattr(sys.stdout, 'reconfigure') else None

def say(*a): print(*a, flush=True)
def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', **kw)
def jload(p, d=None):
    try: return json.load(open(p, encoding='utf-8'))
    except Exception: return d
def jsave(p, o): os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True); json.dump(o, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ═══════════════════ 1. اكتشاف الجهاز (حقيقي، بالاختبار مو بالافتراض) ═══════════════════
def find_chrome():
    for v in ('CHROME_PATH', 'CHROME'):
        if os.environ.get(v) and os.path.exists(os.environ[v]): return os.environ[v]
    c = [r'C:\Program Files\Google\Chrome\Application\chrome.exe', r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
         os.path.expanduser(r'~\AppData\Local\Google\Chrome\Application\chrome.exe'), r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
         '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/opt/pw-browsers/chromium']
    return next((p for p in c if os.path.exists(p)), None) or next((w for w in map(shutil.which, ('google-chrome-stable', 'google-chrome', 'chromium', 'chrome')) if w), None)

def find_node_modules():
    for p in [*[x for x in os.environ.get('NODE_PATH', '').split(os.pathsep) if x], os.path.join(PLUGIN, 'node_modules'), os.path.join(PLUGIN, 'engine', 'node_modules'), os.path.join(PLUGIN, 'video-ad-editor', 'node_modules'),
              os.path.expanduser('~/nalahmedy-video/engine/node_modules'), os.path.expanduser('~/.video-ad-editor/node_modules')]:
        if os.path.isdir(os.path.join(p, 'puppeteer-core')): return p
    return None

def ram_gb():
    try:
        if sys.platform == 'win32':
            import ctypes
            class M(ctypes.Structure): _fields_ = [('l', ctypes.c_ulong), ('m', ctypes.c_ulong), ('t', ctypes.c_ulonglong), ('a', ctypes.c_ulonglong)] + [(f'x{i}', ctypes.c_ulonglong) for i in range(5)]
            m = M(); m.l = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return round(m.t / 2**30, 1)
        if sys.platform == 'darwin': return round(int(run(['sysctl', '-n', 'hw.memsize']).stdout) / 2**30, 1)
        return round(int(open('/proc/meminfo').read().split()[1]) / 2**20, 1)
    except Exception: return None

def gpu_info():
    r = run(['nvidia-smi', '--query-gpu=name,memory.total,driver_version', '--format=csv,noheader']) if shutil.which('nvidia-smi') else None
    if r and r.returncode == 0 and r.stdout.strip(): n, m, d = [x.strip() for x in r.stdout.strip().split('\n')[0].split(',')]; return {'vendor': 'nvidia', 'name': n, 'vram': m, 'driver': d}
    if sys.platform == 'darwin':
        o = run(['system_profiler', 'SPDisplaysDataType']).stdout; m = re.search(r'Chipset Model: (.+)', o)
        return {'vendor': 'apple', 'name': m.group(1).strip() if m else 'Apple GPU', 'metal': 'Metal' in o}
    return {'vendor': 'unknown', 'name': None}

def test_encoder(args, pix='yuv420p', ext='mp4', inp='testsrc2=s=256x256:d=0.2'):
    out = os.path.join(os.environ.get('TEMP', '/tmp'), f'mne_enc_test.{ext}')
    r = run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', inp, *args, '-pix_fmt', pix, out])
    ok = r.returncode == 0 and os.path.exists(out) and os.path.getsize(out) > 500
    try: os.remove(out)
    except Exception: pass
    return ok

def probe(save=True):
    say('🔎 أكتشف إمكانيات جهازك (اختبار فعلي لكل مُرمّز)…')
    hw = {'engine': VERSION, 'os': f'{platform.system()} {platform.release()}', 'arch': platform.machine(), 'cpu': platform.processor() or platform.machine(),
          'cores': os.cpu_count(), 'ram_gb': ram_gb(), 'gpu': gpu_info(), 'ffmpeg': bool(shutil.which('ffmpeg')), 'node': bool(shutil.which('node')),
          'chrome': find_chrome(), 'node_modules': find_node_modules()}
    enc = {}
    if hw['ffmpeg']:
        enc['libx264'] = test_encoder(['-c:v', 'libx264'])
        enc['h264_nvenc'] = test_encoder(['-c:v', 'h264_nvenc'])
        enc['hevc_nvenc'] = test_encoder(['-c:v', 'hevc_nvenc'])
        enc['h264_videotoolbox'] = sys.platform == 'darwin' and test_encoder(['-c:v', 'h264_videotoolbox'])
        enc['prores_4444_alpha'] = test_encoder(['-c:v', 'prores_ks', '-profile:v', '4444'], 'yuva444p10le', 'mov', 'testsrc2=s=256x256:d=0.2,format=rgba')
        enc['webm_vp9_alpha'] = test_encoder(['-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '40'], 'yuva420p', 'webm', 'testsrc2=s=256x256:d=0.2,format=rgba')
    hw['encoders'] = enc
    g = hw['gpu']; strong = g.get('vendor') in ('nvidia', 'apple')
    hw['tier'] = 'high' if strong and (hw['ram_gb'] or 0) >= 16 else 'mid' if (hw['ram_gb'] or 0) >= 8 else 'low'
    hw['mp4_encoder'] = 'h264_nvenc' if enc.get('h264_nvenc') else 'h264_videotoolbox' if enc.get('h264_videotoolbox') else 'libx264'
    hw['webgl_gpu'] = None   # يتعبّى بعد أول رندر (من تقرير المتصفح نفسه) — ما ندّعي تسريع قبل ما نشوفه
    if save: jsave(HW, hw)
    say(f"  النظام: {hw['os']} · المعالج: {hw['cores']} نواة · الذاكرة: {hw['ram_gb']} GB · كرت الشاشة: {g.get('name') or 'غير معروف'}")
    say('  المُرمّزات المُختبرة: ' + ' · '.join(f"{k} {'✅' if v else '❌'}" for k, v in enc.items()))
    say(f"  كروم: {'✅' if hw['chrome'] else '❌ غير موجود'} · puppeteer-core: {'✅' if hw['node_modules'] else '❌ (شغّل npm i puppeteer-core بمجلد البلقن)'} · المستوى: {hw['tier']}")
    return hw

def hwinfo(): return jload(HW) or probe()

# ═══════════════════ 2. المخرج الذكي (Intelligent Motion Director) ═══════════════════
ASPECTS = {'9:16': (1080, 1920), '3:4': (1080, 1440), '16:9': (1920, 1080), '1:1': (1080, 1080), '4:5': (1080, 1350)}
# المناطق الآمنة (نِسَب من الإطار) — بعيد عن أزرار واجهة كل منصة
SAFE = {'reels':   {'top': .08, 'bottom': .2, 'left': .06, 'right': .12}, 'tiktok': {'top': .09, 'bottom': .2, 'left': .06, 'right': .13},
        'shorts':  {'top': .08, 'bottom': .17, 'left': .06, 'right': .1}, 'youtube': {'top': .06, 'bottom': .1, 'left': .05, 'right': .05},
        'x':       {'top': .06, 'bottom': .1, 'left': .05, 'right': .05}, 'feed': {'top': .06, 'bottom': .08, 'left': .06, 'right': .06}, 'none': {'top': .05, 'bottom': .05, 'left': .05, 'right': .05}}
# لا هوية شخصية مدمجة: الهوية تجي من الموجز أو من ملف هوية المشروع (engine/brand.py)
BRANDS = {'neutral': NVB.NEUTRAL}
# كلمات مفتاحية → أسلوب (تحليل المعنى، مع أسباب مكتوبة بالخطة)
RULES = [   # (أسلوب، جذوع كلمات تُطابق بداية الكلمة بعد حذف السوابق ال/و/ب/ل، السبب)
    ('infographic', ['نسب', 'إحصائ', 'احصائ', 'مقارن', 'أرقام', 'ارقام', 'رقم', 'عدد', 'مليون', 'مليار', 'ألف', 'آلاف', 'الاف', 'زياد', 'نمو', 'ريال', 'دولار', 'بالمية', 'بالمئة'], 'فيه أرقام أو مقارنة → إنفوجرافيك يوضّح الرقم'),
    ('ui', ['تطبيق', 'موقع', 'اضغط', 'زر', 'واجه', 'قائمة', 'إعدادات', 'اعدادات', 'نافذ', 'شاشة', 'app', 'click', 'website', 'ui', 'button'], 'شرح واجهة أو أداة → حركة واجهة بمؤشر ونقرة'),
    ('product', ['منتج', 'اشتر', 'خصم', 'إعلان', 'اعلان', 'متجر', 'توصيل', 'سعر', 'عرض'], 'سياق إعلاني → إعلان منتج'),
    ('collage', ['خبر', 'أخبار', 'اخبار', 'عاجل', 'صحيف', 'جريد', 'أعلن', 'اعلن', 'تقرير', 'ترند', 'news'], 'خبر أو حدث → كولاج قصاصات صحف'),
    ('explainer', ['خطو', 'مراحل', 'مرحل', 'كيف', 'شلون', 'يشتغل', 'طريق', 'أول', 'ثاني', 'ثالث', 'بعدين', 'نظام', 'عملي', 'ثم'], 'خطوات أو عملية → مخطط شرح بأسهم'),
    ('three3d', ['3d', 'ثلاثي', 'تقني', 'ذكاء', 'اصطناعي', 'ai', 'مستقبل', 'روبوت', 'معالج', 'شريح'], 'موضوع تقني → مشهد ثلاثي الأبعاد'),
    ('parallax', ['مكان', 'طبيع', 'رحل', 'سفر', 'ذكرى', 'جبل', 'بحر', 'صحراء', 'مدين', 'صور'], 'مكان أو ذكرى → بارالاكس بعمق'),
]
PREFIXES = ('وال', 'بال', 'لل', 'فال', 'كال', 'ال', 'و', 'ب', 'ل', 'ف')
def tokens(text):
    out = []
    for w in re.findall(r'[\w%٪]+', text.lower()):
        out.append(w)
        for pf in PREFIXES:
            if w.startswith(pf) and len(w) - len(pf) >= 2: out.append(w[len(pf):])
    return out
ENERGY_HI = r'!|مذهل|خطير|صدمة|انفجار|أقوى|اقوى|سريع|فجأة|واو|حصري|عاجل'
ENERGY_LO = r'هدوء|بهدوء|تأمل|ببساطة|راحة|خفيف'
TRANSITIONS = [{'type': 'push', 'dir': 'up'}, {'type': 'zoom'}, {'type': 'wipe', 'dir': 'rtl'}, {'type': 'iris'}, {'type': 'glitch'}, {'type': 'blinds', 'n': 6}, {'type': 'flash'}, {'type': 'push', 'dir': 'rtl'}, {'type': 'crossfade'}]
# توقيت أحداث كل أسلوب (ثواني من بداية المشهد) — للمؤثرات الصوتية: ووش دخول وخروج مختلفين، قلم لأي شي يترسم
STYLE_CUES = {
    'collage': [('swoosh-pass', .25), ('impact', .3), ('slide', .55), ('slide', .85), ('scratch', 1.6)],
    'three3d': [('riser', .9), ('shimmer', 1.2), ('impact', 1.25)],
    'kinetic': [('pop', 0)],
    'ui': [('slide', .1), ('tick', 2.2), ('pop', 2.6)],
    'infographic': [('tick', .45), ('riser', 1.9), ('pop', 1.2)],
    'product': [('riser', 1.0), ('shimmer', 1.2), ('slide', 4.0), ('impact', 6.4), ('tick', 7.6)],
    'parallax': [('shimmer', .6)],
    'cinematic': [('boom', .5), ('shimmer', 2.2)],
    'explainer': [('pop', .4), ('scratch', 1.2)],
    'hybrid': [('swoosh-pass', .25), ('riser', 2.0), ('impact', 2.3), ('pop', 3.4)],
    'endcard': [('pop', 1.0), ('tick', 1.85)],
}

def analyze_line(text, i, n, goal=''):
    tk = tokens(text); why = []; style = None
    if re.search(r'[0-9٠-٩]', text) or '%' in text or '٪' in text: style = 'infographic'; why.append('فيه رقم صريح بالنص → إنفوجرافيك يوضّحه')
    else:
        for st, stems, reason in RULES:
            if any(t.startswith(k) for t in tk for k in stems): style = st; why.append(reason); break
    if style is None:
        if i == 0 and n > 2: style, r = 'cinematic', 'افتتاحية الفيديو → عنوان سينمائي'
        else: style, r = 'kinetic', 'جملة مفتاحية بلا أرقام ولا واجهة → تايبوغرافي حركي متزامن'
        why.append(r)
    if goal in ('ad', 'إعلان') and style in ('kinetic', 'three3d'): style = 'product'; why.append('هدف الفيديو إعلان → منتج')
    energy = 'high' if re.search(ENERGY_HI, text) else 'low' if re.search(ENERGY_LO, text) else 'mid'
    return style, energy, why

def words_dur(text, wps=2.6): return max(3.0, min(10.0, len(text.split()) / wps + 1.4))

def auto_quality(brief, hw, total):
    q = brief.get('quality', 'auto')
    if q != 'auto': return q, 'محدد من المستخدم'
    if hw.get('tier') == 'low': return 'fast', 'جهاز محدود الإمكانيات'
    if total > 90: return 'fast' if hw.get('tier') != 'high' else 'pro', 'فيديو طويل'
    if brief.get('goal') in ('ad', 'إعلان', 'launch', 'إطلاق') or brief.get('important'): return 'cinematic', 'إعلان أو مشروع مهم'
    if brief.get('deadline') == 'now': return 'fast', 'مطلوب بسرعة'
    return 'pro', 'شرح أو محتوى تقني بجهاز قوي'

def params_for(style, text, sc):
    """يبني محتوى المشهد من نص السطر نفسه فقط — ما يخترع أرقام ولا معلومات."""
    p = dict(sc.get('params') or {})
    text = text.strip().rstrip('.!؟?،,')
    words = text.split()
    nums = re.findall(r'\d+(?:[.,]\d+)?', text.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')))
    longest = max(words, key=len) if words else ''
    if style == 'kinetic' and 'lines' not in p:
        half = (len(words) + 1) // 2; ln = [' '.join(words[:half]), ' '.join(words[half:])] if len(words) > 4 else [text]
        p['lines'] = [{'text': l, 'at': .1 + k * 1.1, 'y': .38 + k * .2, 'size': 118, 'emph': [longest] if longest in l.split() else []} for k, l in enumerate(ln) if l]
    elif style == 'infographic' and 'data' not in p:
        if nums:
            ws, drop = list(words), next((k for k, w in enumerate(words) if re.fullmatch(r'[\d٠-٩.,%٪]+', w)), None)   # نشيل الرقم اللي صار عداد بس
            lab = ' '.join(w for k, w in enumerate(ws) if k != drop)
            p['data'] = {'counter': {'value': float(nums[0].replace(',', '')), 'label': lab, 'suffix': '%' if '%' in text or '٪' in text else ''}}; p.setdefault('title', '')
        else: p['data'] = {}; p.setdefault('title', text)
    elif style in ('cinematic',): p.setdefault('arabic', text)
    elif style in ('parallax', 'three3d', 'collage'): p.setdefault('title' if style != 'collage' else 'headline', text if len(words) <= 6 else ' '.join(words[:6]))
    elif style == 'explainer' and 'steps' not in p:
        parts = [s.strip() for s in re.split(r'\s*(?:،|,|→|\bثم\b|\bبعدين\b)\s*', text) if s.strip()][:5]
        p['steps'] = [{'label': s, 'icon': str(k + 1)} for k, s in enumerate(parts or [text])]
    elif style == 'ui': p.setdefault('feature', ' '.join(words[:3]))
    elif style == 'product': p.setdefault('features', words[:3])
    return p

def direct(brief, out):
    hw = jload(HW) or {}
    aspect = brief.get('aspect', '9:16'); W, H = ASPECTS.get(aspect, ASPECTS['9:16'])
    platform_ = brief.get('platform', 'reels' if H > W else 'youtube')
    brand_key = DIR.brand_for(brief.get('project'), brief.get('brand'), os.path.dirname(os.path.abspath(out)))
    brand = dict(NVB.NEUTRAL) if isinstance(brand_key, str) else {**NVB.NEUTRAL, **brand_key, 'palette': {**NVB.NEUTRAL['palette'], **(brand_key.get('palette') or {})}}
    os.makedirs(os.path.join(out, 'scenes'), exist_ok=True)
    voiced = bool(brief.get('voice') or brief.get('direction')) and not brief.get('scenes')
    if voiced: return finish_project(brief, out, *voiced_plan(brief, out, hw, H > W * 1.15, brand), hw, aspect, W, H, platform_, brand_key, brand)
    # المشاهد: إما مكتوبة من المستخدم (scenes) أو تُستخرج من السكربت سطر سطر
    if brief.get('scenes'): raw = brief['scenes']
    else:
        lines = [l.strip() for l in re.split(r'[\n]+|(?<=[.!؟?])\s+', brief.get('script', '')) if l.strip()]
        raw = [{'text': l} for l in lines]
    plan, t, last_tr, hist = [], 0.0, None, []
    total_est = sum(s.get('dur') or words_dur(s.get('text', '')) for s in raw)
    quality, qwhy = auto_quality(brief, hw, total_est)
    for i, sc in enumerate(raw):
        text = sc.get('text', '')
        style, energy, why = (sc['style'], sc.get('energy', 'mid'), ['محدد يدوياً']) if sc.get('style') else analyze_line(text, i, len(raw), brief.get('goal', ''))
        if len(hist) >= 2 and hist[-1] == hist[-2] == style and not sc.get('style'):
            style = 'hybrid' if style in ('collage', 'three3d', 'kinetic') else 'kinetic'; why.append('نفس الأسلوب تكرر مرتين → تنويع')
        hist.append(style)
        dur = float(sc.get('dur') or words_dur(text))
        # الانتقال: يعتمد على الطاقة، وما يتكرر ورا بعض
        if i == 0: tr = None
        else:
            pool = [x for x in TRANSITIONS if x != last_tr]
            if energy == 'high': pool = [x for x in pool if x['type'] in ('glitch', 'flash', 'zoom', 'push')] or pool
            elif energy == 'low': pool = [x for x in pool if x['type'] in ('crossfade', 'iris', 'wipe')] or pool
            tr = dict(sc.get('transition') or pool[(i * 5 + len(text)) % len(pool)]); tr.setdefault('dur', .35 if energy == 'high' else .5); last_tr = {k: v for k, v in tr.items() if k != 'dur'}
        params = params_for(style, text, sc); params['q'] = quality; params['id'] = sc.get('id') or f's{i + 1}'
        plan.append({'id': params['id'], 'style': style, 'text': text, 'start': round(t, 3), 'end': round(t + dur, 3), 'dur': dur, 'energy': energy, 'transition': tr, 'why': why, 'params': params})
        t += dur
    return finish_project(brief, out, plan, t, quality, qwhy, None, hw, aspect, W, H, platform_, brand_key, brand)

def voiced_plan(brief, out, hw, por, brand):
    """تعليق صوتي (أو نص) ← اتجاه غير مكرر ← مشاهد على توقيت الكلمات."""
    voice = brief.get('voice'); script = brief.get('script', ''); os.makedirs(os.path.join(out, 'vo'), exist_ok=True)
    if voice:
        if not os.path.exists(voice): raise SystemExit(f'❌ ملف الصوت غير موجود: {voice}')
        lead = float(brief.get('lead', .5)); wav, total = VO.prepare_audio(voice, out, lead)
        if brief.get('words'):
            words = VO.load_words(jload(brief['words']) or [])
            for w in words: w['s'] = round(w['s'] + lead, 3); w['e'] = round(w['e'] + lead, 3)
        else: say('📝 تفريغ محلي بتوقيت الكلمات (بلا إنترنت ولا رصيد)…'); words = VO.transcribe(wav, os.path.join(out, 'vo', 'transcript.json'), brief.get('model', 'large-v3'))
        if not words: raise SystemExit('❌ ما طلع كلام من الملف. تأكد إن فيه صوت واضح')
        words = VO.snap(words, VO.silences(wav))
        if script: words = VO.align_script(script, words)
        jsave(os.path.join(out, 'vo', 'words.json'), {'source': 'own' if brief.get('voice_source', 'own') == 'own' else 'tts', 'words': words})
    else:
        words = VO.synth_words(script)
        if not words: raise SystemExit('❌ الموجز يحتاج voice أو script')
        total = words[-1]['e'] + 1.8
        for n in ('vo_full.wav', 'words.json'):                                  # مشروع انبنى قبل بصوت ثم صار بلا صوت
            if os.path.exists(os.path.join(out, 'vo', n)): os.replace(os.path.join(out, 'vo', n), os.path.join(out, 'vo', n + '.old'))
    video = brief.get('video') or brief.get('title') or os.path.basename(os.path.abspath(out)); text = ' '.join(w['w'] for w in words)
    d, v, why = DIR.pick(brief.get('project'), text, {k: brief.get(k) for k in ('ui', 'product', 'shots')}, brief.get('direction', 'auto'), video)
    need = DIR.DIRECTIONS[d].get('needs')
    if need and not brief.get(need):
        msg = {'shots': 'لقطات شاشة حقيقية (shots)', 'product': 'بيانات المنتج (product)', 'ui': 'وصف الواجهة (ui)'}[need]
        if need == 'ui': say('⚠ ما عطيتني ' + msg + '، فالواجهة توضيحية مو حقيقية')
        else: raise SystemExit(f"❌ اتجاه «{DIR.DIRECTIONS[d]['ar']}» يحتاج {msg} في الموجز. ما نخترع محتوى بدالها.")
    v = brief.get('variant') or v; D = DIR.DIRECTIONS[d]; say(f"🧭 الاتجاه: {D['ar']} ({d}) · النسخة: {v}\n   السبب: {why}\n   {D['composition']} | {D['motion']} | {D['rhythm_ar']}")
    total = VO.fit_total(words, total, {**brief, '_por': por}, d, v); quality, qwhy = auto_quality(brief, hw, total); scenes, cues, vo, caps, met = VO.plan(words, total, {**brief, '_por': por}, d, v, brand.get('name', ''))
    shots = []
    for i, f in enumerate(brief.get('shots') or []):
        if not os.path.exists(f): raise SystemExit(f'❌ لقطة الشاشة غير موجودة: {f}')
        ext = os.path.splitext(f)[1]; os.makedirs(os.path.join(out, 'assets'), exist_ok=True); dst = os.path.join(out, 'assets', f'shot{i + 1}{ext}'); shutil.copy(f, dst); brief.setdefault('assets', {})[f'shot{i + 1}'] = os.path.abspath(dst); shots.append(f'shot{i + 1}')
    plan = []
    for i, sc in enumerate(scenes):
        prm = {**sc['params'], 'id': sc['id'], 'q': quality}
        if d == 'screen-demonstration' and shots: prm['shot'] = shots[i % len(shots)]
        if d in ('ui-animation', 'product-animation') and isinstance(brief.get('ui' if d == 'ui-animation' else 'product'), dict): prm = {**brief['ui' if d == 'ui-animation' else 'product'], **prm}
        plan.append({**{k: sc[k] for k in ('id', 'style', 'text', 'start', 'end', 'transition')}, 'dur': round(sc['end'] - sc['start'], 3), 'energy': 'mid', 'why': [D['ar']], 'params': prm})
    return plan, total, quality, qwhy, {'direction': d, 'variant': v, 'why': why, 'video': video, 'project': brief.get('project'), 'cues': cues, 'vo': vo, 'caps': caps, 'metrics': met, 'has_voice': bool(voice)}

def finish_project(brief, out, plan, t, quality, qwhy, vd, hw, aspect, W, H, platform_, brand_key, brand):
    if brief.get('endcard', True) and brand.get('name'):
        plan.append({'id': 'end', 'style': 'endcard', 'text': '', 'start': round(t, 3), 'end': round(t + 3.2, 3), 'dur': 3.2, 'energy': 'mid', 'transition': {'type': 'iris', 'dur': .5},
                     'why': ['بطاقة المتابعة الختامية (هوية + اسم + دعوة للمتابعة)'], 'params': {'id': 'end', 'name': brand['name'], 'handle': brand.get('handle', ''), 'line': brief.get('follow_line') or brand.get('follow_line') or brand.get('line') or 'تابعنا للمزيد'}})
        t += 3.2
    total = round(t, 3)
    # خط العناوين من هوية المشروع لو متوفر بجهاز المستخدم (الخطوط التجارية ما تنشحن مع البلقن)
    fonts = {'display': 'Cairo', 'body': 'IBM Plex Sans Arabic', 'num': 'Inter'}; extra = []
    if brand.get('body_font') == 'Cairo': fonts['body'] = 'Cairo'
    for role, slot, family, weight, ar in (('display_font', 'display', 'BrandDisplay', '900', 'العناوين'), ('support_font', 'body', 'BrandSupport', '400', 'المساند')):
        name = brand.get(role)
        if not name: continue
        dirs = [os.environ.get('NV_FONTS_DIR'), '~/.nalahmedy/fonts', '~/AppData/Local/Microsoft/Windows/Fonts', 'C:/Windows/Fonts', '~/Library/Fonts', os.path.join(MOTION, 'fonts')]
        cand = [os.path.expanduser(name)] + [os.path.join(os.path.expanduser(d), name + e) for d in dirs if d for e in ('.otf', '.ttf')] + [os.environ.get('NV_FONT', '') if slot == 'display' else '']
        f = next((c for c in cand if c and os.path.isfile(c)), None)
        if f:
            fn = slot + os.path.splitext(f)[1].lower(); os.makedirs(os.path.join(out, 'fonts'), exist_ok=True); shutil.copy(f, os.path.join(out, 'fonts', fn))
            with open(f, 'rb') as h: head = h.read(1024)
            if b'fvar' in head: weight = '100 1000'   # خط متغير: نسجل كل الأوزان
            extra.append({'family': family, 'file': 'fonts/' + fn, 'weight': weight}); fonts[slot] = family
            lat = NVB.locate_font(brand.get('latin_font')) or os.path.join(MOTION, 'fonts', 'Inter-VF.ttf')   # الحروف اللاتينية الناقصة من خط الهوية
            ln = 'latin' + os.path.splitext(lat)[1].lower(); shutil.copy(lat, os.path.join(out, 'fonts', ln))
            extra.append({'family': family + 'Latin', 'file': 'fonts/' + ln, 'weight': '900' if slot == 'display' else '700', 'match': family})
        else: say(f'⚠ خط {ar} «{name}» غير موجود على هذا الجهاز، أستخدم الافتراضي')
    images = {}
    for k, v in (brief.get('assets') or {}).items():
        src = v if os.path.isabs(v) else os.path.join(os.getcwd(), v)
        if os.path.exists(src):
            os.makedirs(os.path.join(out, 'assets'), exist_ok=True); dst = os.path.join(out, 'assets', os.path.basename(src))
            if os.path.abspath(src) != os.path.abspath(dst): shutil.copy(src, dst)
            images[k] = 'assets/' + os.path.basename(src)
        else: say(f'⚠ ملف مفقود: {v}')
    mb = {'fast': None, 'pro': {'samples': 6, 'shutter': .5, 'transitions': True}, 'cinematic': {'samples': 10, 'shutter': .6, 'transitions': True}}[quality]
    project = {'name': brief.get('title', 'NALAHMEDY Motion'), 'fps': int(brief.get('fps', 60 if quality != 'fast' else 30)), 'width': W, 'height': H, 'bpm': int(brief.get('bpm', 110)),
               'palette': brand['palette'], 'fonts': fonts, 'extraFonts': extra, 'images': images,
               'post': {'grain': brand.get('grain', .03) if quality != 'fast' else 0, 'vignette': .22 if quality == 'cinematic' else .12},
               'transparent': bool(brief.get('transparent')), 'music': {'key': 'D', 'scale': 'minor', 'progression': [0, 5, 3, 4], 'level': -16 if brief.get('music', not vd) else -60, 'duck': -6},
               'mne': {'version': VERSION, 'quality': quality, 'aspect': aspect, 'platform': platform_, 'safe': SAFE.get(platform_, SAFE['none']), 'brand': 'neutral' if isinstance(brand_key, str) else 'custom'},
               'scenes': [{'id': s['id'], 'file': f"scenes/{s['id']}.js", **({'transition': s['transition']} if s['transition'] else {})} for s in plan]}
    if mb: project['motionBlur'] = mb
    if vd:
        project['mne'].update({k: vd[k] for k in ('direction', 'variant', 'video', 'project')}); project['mne']['metrics'] = vd['metrics']; project['name'] = brief.get('title') or vd['video']
        if vd['caps']:
            open(os.path.join(out, 'scenes', '_captions.js'), 'w', encoding='utf-8').write("// كابشن الجمل اللي ما انكتبت على الشاشة (معرفات أسطر vo في timeline.json)\nimport { captionStage } from '/motion/mne/voiced.js';\nMOTION.stage(captionStage(" + json.dumps(vd['caps']) + "));\n"); project['stage'] = 'scenes/_captions.js'
    jsave(os.path.join(out, 'project.json'), project)
    for s in plan:
        open(os.path.join(out, 'scenes', s['id'] + '.js'), 'w', encoding='utf-8').write(
            f"// {s['style']} — مولّد من NALAHMEDY Motion Engine (عدّل المحتوى من params)\nimport {{ make }} from '/motion/mne/styles.js';\nMOTION.scene(make('{s['style']}', {json.dumps(s['params'], ensure_ascii=False)}));\n")
    secs = [{'name': 'intro', 'start': 0, 'end': plan[0]['end']}] + ([{'name': 'drop', 'start': plan[0]['end'], 'end': plan[-1]['start']}] if len(plan) > 2 else []) + [{'name': 'outro', 'start': plan[-1]['start'], 'end': total}]
    tl = {'duration': total, 'bpm': project['bpm'], 'beatsPerBar': 4, 'beatOffset': 0, 'sections': secs, 'vo': vd['vo'] if vd else [],
          'scenes': [{'id': s['id'], 'file': f"scenes/{s['id']}.js", 'start': s['start'], 'end': s['end'], 'lines': [], 'transition': s['transition']} for s in plan]}
    jsave(os.path.join(out, 'timeline.json'), tl)
    # مؤثرات صوتية متزامنة مع أحداث الحركة + ووش دخول/خروج مختلفين بالانتقالات
    cues = []
    if vd: cues = list(vd['cues']) + [{'type': ty, 'at': round(s['start'] + off, 3), 'gain': .4} for s in plan if s['style'] == 'endcard' for ty, off in STYLE_CUES['endcard']]
    else:
      for i, s in enumerate(plan):
        for typ, off in STYLE_CUES.get(s['style'], []): cues.append({'type': typ, 'at': round(s['start'] + off, 3), 'gain': .55})
        if s['transition']: cues.append({'type': 'whoosh' if i % 2 else 'reverse-whoosh', 'at': s['start'], 'gain': .6})
    jsave(os.path.join(out, 'sfx.json'), sorted(cues, key=lambda c: c['at']))
    jsave(os.path.join(out, 'plan.json'), {'engine': f'NALAHMEDY Motion Engine {VERSION}', 'title': brief.get('title'), 'audience': brief.get('audience'), 'goal': brief.get('goal'),
           'aspect': aspect, 'platform': platform_, 'quality': quality, 'quality_why': qwhy, 'duration': total, 'scenes': plan})
    write_timing(out, plan)
    say(f'🎬 المخرج الذكي: {len(plan)} مشهد · {total:.1f} ث · {aspect} ({W}×{H}) · المستوى: {quality} ({qwhy})')
    for s in plan: say(f"  {s['id']:>4}  {s['start']:5.1f}–{s['end']:5.1f}  {s['style']:<12} {'← ' + s['transition']['type'] if s['transition'] else ''}  | {' ؛ '.join(s['why'])}")
    return project

def write_timing(out, plan):
    jsave(os.path.join(out, 'timing.json'), [{k: s[k] for k in ('id', 'style', 'start', 'end', 'text')} for s in plan])
    with open(os.path.join(out, 'timing.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['scene', 'style', 'start_s', 'end_s', 'start_tc@60', 'text'])
        for s in plan: w.writerow([s['id'], s['style'], s['start'], s['end'], tc(s['start']), s['text']])
def tc(t, fps=60): f = int(round(t * fps)); return f'{f // (3600 * fps):02d}:{f // (60 * fps) % 60:02d}:{f // fps % 60:02d}:{f % fps:02d}'

# ═══════════════════ 3. الرندر ═══════════════════
def env_for_render():
    e = dict(os.environ); c = find_chrome(); nm = find_node_modules()
    if not c: raise SystemExit('❌ ما لقيت Google Chrome — ثبّته أو حدد مساره بـ CHROME')
    if not nm: raise SystemExit('❌ ما لقيت puppeteer-core — شغّل: npm i puppeteer-core (داخل مجلد البلقن)')
    e['CHROME'] = c; e['NODE_PATH'] = nm; return e

def render(proj, quality=None, k4=False, preview=False, workers=None):
    pj = jload(os.path.join(proj, 'project.json')); q = quality or pj.get('mne', {}).get('quality', 'pro')
    hw = hwinfo(); w = workers or (4 if hw.get('tier') == 'high' else 2)
    args = ['node', os.path.join(MOTION, 'render.js'), os.path.abspath(proj)]
    if preview:
        dur = (jload(os.path.join(proj, 'timeline.json')) or {}).get('duration', 6.6)
        args += ['preview'] + ([f'{dur * (k + .6) / 10:.2f}' for k in range(10)] if pj.get('mne', {}).get('direction') else ['0.6', '1.6', '2.8', '4.2', '6.0']) + ['--safe']
    else:
        args += ['all', '--fresh', '--workers', str(w)]
        if k4: args += ['--scale', '2']
        if q == 'fast': args += ['--no-blur']
    say(f"🎞  رندر ({'معاينة' if preview else q}{' · 4K' if k4 else ''}) …")
    t0 = time.time(); r = subprocess.run(args, env=env_for_render(), capture_output=True, text=True, encoding='utf-8', errors='replace')
    dt = time.time() - t0; log = (r.stdout or '') + (r.stderr or '')
    open(os.path.join(proj, 'render.log'), 'w', encoding='utf-8').write(log)
    if '[gl-fallback]' in log: log = log.split('[gl-fallback]', 1)[1]; say('⚠ كرت الشاشة ما فتح WebGL، والرندر انعاد برسم المعالج (أبطأ)')   # أخطاء المحاولة الأولى ما تُحسب على الثانية
    gpu = re.search(r'GPU: ([^\n·]+)', log); fpsm = re.search(r'([\d.]+) fps', log)
    if r.returncode != 0 or '[page error]' in log:
        say(log[-2500:]); raise SystemExit('❌ فشل الرندر — التفاصيل بـ render.log (يكمل من وين وقف لو أعدت بدون --fresh)')
    stats = {'seconds': round(dt, 1), 'gpu': gpu.group(1).strip() if gpu else None, 'fps': float(fpsm.group(1)) if fpsm else None, 'quality': q, '4k': k4}
    if gpu and not preview:
        h = jload(HW) or {}; h['webgl_gpu'] = stats['gpu']; jsave(HW, h)
    jsave(os.path.join(proj, 'renders', 'render_stats.json'), stats)
    say(f"✅ خلص الرندر بـ {dt:.0f} ث · سرعة {stats['fps'] or '?'} فريم/ث · كرت الرسم بالمتصفح: {stats['gpu'] or '—'}")
    return stats

def audio(proj):
    r = run([sys.executable, os.path.join(MOTION, 'audio.py'), os.path.abspath(proj)])
    if r.returncode != 0: say('⚠ الصوت ما تركّب: ' + (r.stderr or r.stdout)[-600:]); return None
    return os.path.join(proj, 'renders', 'final.mp4')

# ═══════════════════ 4. التصدير ═══════════════════
NLE = """# توافق المخرجات مع برامج المونتاج (مختبر على ويندوز: DaVinci Resolve 21، CapCut 9.6)
| الملف | DaVinci Resolve | Premiere Pro | Final Cut Pro | CapCut |
|---|---|---|---|---|
| video.mp4 (H.264) | ✅ | ✅ | ✅ | ✅ |
| motion_alpha.mov (ProRes 4444 + شفافية) | ✅ | ✅ | ✅ | ✅ (ويندوز 9.6 مُختبر سابقاً) |
| png/ (تسلسل PNG بشفافية) | ✅ (استيراد كتسلسل) | ✅ | ✅ | ⚠️ يحتاج تحويل لفيديو |
| motion_alpha.webm (VP9 + شفافية) | ⚠️ الشفافية غير مضمونة | ❌ بدون إضافة | ❌ | ⚠️ |
| sfx/*.wav و sfx.wav | ✅ | ✅ | ✅ | ✅ |
| timing.csv / timing.json | مرجع توقيت المشاهد (علامات يدوية) | | | |
- **الأنسب للشفافية:** ProRes 4444 لكل البرامج، وPNG كبديل مضمون. WebM للمتصفح والويب بس.
"""
def export(proj, formats):
    R = os.path.join(proj, 'renders'); X = os.path.join(proj, 'export'); os.makedirs(X, exist_ok=True)
    pj = jload(os.path.join(proj, 'project.json')); fps = pj.get('fps', 60); hw = hwinfo(); done = []
    png_dir = next((d for d in sorted(glob.glob(os.path.join(R, 'frames*_png'))) if os.path.isdir(d)), None)
    jpg_dir = next((d for d in sorted(glob.glob(os.path.join(R, 'frames*'))) if os.path.isdir(d) and not d.endswith('_png')), None)
    src = png_dir or jpg_dir; pat = os.path.join(src, 'f_%06d.' + ('png' if png_dir else 'jpg')) if src else None
    def ff(args, out, label):
        r = run(['ffmpeg', '-y', '-v', 'error', *args, out])
        if r.returncode == 0 and os.path.exists(out): done.append(out); say(f'  ✅ {label}: {os.path.relpath(out, proj)}')
        else: say(f'  ❌ {label}: ' + r.stderr[-300:])
    for f in formats:
        if f == 'mp4':
            final = os.path.join(R, 'final.mp4') if os.path.exists(os.path.join(R, 'final.mp4')) else os.path.join(R, 'video.mp4')
            if os.path.exists(final): shutil.copy(final, os.path.join(X, 'video.mp4')); done.append(final); say('  ✅ MP4: export/video.mp4')
            elif pat: ff(['-framerate', str(fps), '-i', pat, '-c:v', hw.get('mp4_encoder', 'libx264'), '-pix_fmt', 'yuv420p', '-b:v', '40M', '-movflags', '+faststart'], os.path.join(X, 'video.mp4'), 'MP4')
        elif f == 'prores':
            if not png_dir: say('  ⚠ ProRes 4444 بشفافية يحتاج رندر شفاف ("transparent": true)'); continue
            ff(['-framerate', str(fps), '-i', pat, '-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-alpha_bits', '16', '-vendor', 'apl0'], os.path.join(X, 'motion_alpha.mov'), 'ProRes 4444 + Alpha')
        elif f == 'webm':
            if not png_dir: say('  ⚠ WebM Alpha يحتاج رندر شفاف'); continue
            ff(['-framerate', str(fps), '-i', pat, '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '0', '-crf', '24', '-row-mt', '1', '-auto-alt-ref', '0'], os.path.join(X, 'motion_alpha.webm'), 'WebM VP9 + Alpha')
        elif f == 'png':
            if not src: continue
            d = os.path.join(X, 'png'); os.makedirs(d, exist_ok=True)
            if png_dir:
                for p in glob.glob(os.path.join(png_dir, '*.png')): shutil.copy(p, d)
            else: run(['ffmpeg', '-y', '-v', 'error', '-i', os.path.join(pat), '-start_number', '0', os.path.join(d, 'f_%06d.png')])
            done.append(d); say(f'  ✅ PNG Sequence: export/png ({len(os.listdir(d))} فريم)')
        elif f == 'sfx':
            a = os.path.join(R, 'audio')
            if os.path.isdir(a):
                for n in ('sfx.wav', 'bed.wav', 'master.wav'):
                    if os.path.exists(os.path.join(a, n)): shutil.copy(os.path.join(a, n), os.path.join(X, n))
                r = run([sys.executable, os.path.join(MOTION, 'audio.py'), os.path.abspath(proj), '--audition'])
                os.makedirs(os.path.join(X, 'sfx'), exist_ok=True)
                for p in glob.glob(os.path.join(a, 'sfx_*.wav')): shutil.copy(p, os.path.join(X, 'sfx'))
                shutil.copy(os.path.join(proj, 'sfx.json'), os.path.join(X, 'sfx_cues.json')); done.append('sfx'); say('  ✅ المؤثرات منفصلة: export/sfx.wav + export/sfx/ + sfx_cues.json')
        elif f == 'timing':
            for n in ('timing.json', 'timing.csv', 'plan.json'): shutil.copy(os.path.join(proj, n), os.path.join(X, n))
            done.append('timing'); say('  ✅ ملف التوقيت: export/timing.csv + timing.json')
        elif f == 'source':
            d = os.path.join(X, 'source'); shutil.rmtree(d, ignore_errors=True)
            shutil.copytree(proj, d, ignore=shutil.ignore_patterns('renders', 'export', '*.log')); done.append(d); say('  ✅ المشروع المصدري القابل للتعديل: export/source')
        elif f == 'layers':   # كل مشهد كعنصر منفصل (يحتاج رندر شفاف)
            if not png_dir: say('  ⚠ العناصر المنفصلة تحتاج رندر شفاف'); continue
            d = os.path.join(X, 'layers'); os.makedirs(d, exist_ok=True)
            for s in jload(os.path.join(proj, 'timing.json')):
                a, b = int(round(s['start'] * fps)), int(round(s['end'] * fps))
                ff(['-framerate', str(fps), '-start_number', str(a), '-i', pat, '-frames:v', str(b - a), '-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le'], os.path.join(d, f"{s['id']}_{s['style']}.mov"), f"عنصر {s['id']}")
    open(os.path.join(X, 'IMPORT_NOTES.md'), 'w', encoding='utf-8').write(NLE)
    return done

# ═══════════════════ 5. فاحص الجودة (Motion Quality Inspector) ═══════════════════
def ffprobe(path):
    r = run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt,nb_frames:stream_tags=alpha_mode:format=duration', '-of', 'json', path])
    return json.loads(r.stdout or '{}')

def qa(target, fix=False):
    proj = target if os.path.isdir(target) else None
    vids = []
    if proj:
        for n in ('export/video.mp4', 'renders/final.mp4', 'renders/video.mp4', 'export/motion_alpha.mov', 'export/motion_alpha.webm'):
            p = os.path.join(proj, n)
            if os.path.exists(p) and not (n in ('renders/video.mp4', 'renders/final.mp4') and os.path.exists(os.path.join(proj, 'export/video.mp4'))): vids.append(p)
    else: vids = [target]
    pj = jload(os.path.join(proj, 'project.json')) if proj else None
    rep = {'checks': [], 'ok': True}
    def chk(name, ok, detail='', warn=False):
        rep['checks'].append({'check': name, 'ok': bool(ok), 'warn': warn and not ok, 'detail': detail})
        if not ok and not warn: rep['ok'] = False
        say(f"  {'✅' if ok else ('⚠️ ' if warn else '❌')} {name}{' — ' + detail if detail else ''}")
    say(f'🔬 فاحص الجودة: {os.path.basename(os.path.abspath(target))}')
    if proj:   # ملفات مفقودة + خطوط + أخطاء صفحة
        miss = [v for v in (pj.get('images') or {}).values() if not os.path.exists(os.path.join(proj, v))] + [f['file'] for f in pj.get('extraFonts', []) if not os.path.exists(os.path.join(proj, f['file']))]
        miss += [s['file'] for s in pj['scenes'] if not os.path.exists(os.path.join(proj, s['file']))]
        chk('لا ملفات مفقودة', not miss, ', '.join(miss))
        log = open(os.path.join(proj, 'render.log'), encoding='utf-8').read() if os.path.exists(os.path.join(proj, 'render.log')) else ''
        bad = re.findall(r'\[(?:page error|404)\][^\n]*', log)
        chk('الرندر بلا أخطاء صفحة أو خطوط مفقودة (النص العربي يتشكّل بخط صحيح)', not bad, ' | '.join(bad[:3]))
    for v in vids:
        info = ffprobe(v); vs = next((s for s in info.get('streams', []) if s['codec_type'] == 'video'), {}); dur = float(info.get('format', {}).get('duration', 0))
        name = os.path.relpath(v, proj) if proj else v
        say(f'  ▸ {name}: {vs.get("codec_name")} {vs.get("width")}x{vs.get("height")} {vs.get("pix_fmt")} {dur:.2f}s')
        if pj:
            sc = 2 if (vs.get('width', 0) == pj['width'] * 2) else 1
            chk(f'[{name}] المقاس مطابق', (vs.get('width'), vs.get('height')) == (pj['width'] * sc, pj['height'] * sc), f"{vs.get('width')}x{vs.get('height')}")
            fr = eval(vs.get('r_frame_rate', '0/1').replace('/', '/1.0/')) if '/' in vs.get('r_frame_rate', '') else 0
            chk(f'[{name}] معدل الفريمات {pj["fps"]}', abs(fr - pj['fps']) < .5, f'{fr:.2f}')
            tl = jload(os.path.join(proj, 'timeline.json')) or {}
            chk(f'[{name}] المدة', abs(dur - tl.get('duration', dur)) < .2, f"{dur:.2f} / {tl.get('duration')}")
        alpha = 'a' in (vs.get('pix_fmt') or '').replace('yuv', '').replace('gbr', '')
        if v.endswith(('.mov', '.webm')):
            chk(f'[{name}] قناة شفافية موجودة', alpha or 'alpha_mode' in json.dumps(info) or (vs.get('tags') or {}).get('alpha_mode') == '1', vs.get('pix_fmt', '') + (' + alpha_mode=1' if (vs.get('tags') or {}).get('alpha_mode') == '1' else ''))
            dec = ['-c:v', 'libvpx-vp9'] if v.endswith('.webm') else []
            r = run(['ffmpeg', '-v', 'error', *dec, '-i', v, '-vf', 'alphaextract,format=gray,signalstats,metadata=print:key=lavfi.signalstats.YMIN:file=-', '-frames:v', '30', '-f', 'null', '-'])
            ymins = [float(x) for x in re.findall(r'YMIN=([\d.]+)', r.stdout)]
            chk(f'[{name}] الخلفية فعلاً شفافة (ألفا = 0 بالأطراف)', bool(ymins) and min(ymins) <= 1, f'أقل ألفا {min(ymins) if ymins else "?"}')
            continue
        # فريمات سوداء غير مقصودة
        r = run(['ffmpeg', '-v', 'info', '-i', v, '-vf', 'blackdetect=d=0.08:pic_th=0.985:pix_th=0.03', '-an', '-f', 'null', '-'])
        blacks = re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', r.stderr)
        if pj and pj.get('transparent'): blacks = []  # نسخة MP4 لمشروع شفاف = معاينة فوق أسود، السواد مقصود
        chk(f'[{name}] لا فريمات سوداء غير مقصودة', not blacks, ', '.join(f'{a}–{b}' for a, b in blacks[:4]))
        # تجمّد/تقطيع واهتزاز: فرق الفريمات المتتالية
        r = run(['ffmpeg', '-v', 'error', '-i', v, '-vf', 'scale=270:-2,signalstats,metadata=print:key=lavfi.signalstats.YDIF:file=-', '-an', '-f', 'null', '-'])
        yd = [float(x) for x in re.findall(r'YDIF=([\d.]+)', r.stdout)]
        if yd:
            import statistics
            med = statistics.median(yd) or .01
            frozen = longest_run([d < .02 for d in yd]) / (pj['fps'] if pj else 60)
            spikes = [i for i in range(1, len(yd) - 1) if yd[i] > max(12, med * 10) and yd[i - 1] < med * 3 and yd[i + 1] < med * 3]
            chk(f'[{name}] لا تجمّد طويل غير مقصود', frozen < 2.5, f'أطول ثبات {frozen:.1f} ث', warn=True)
            chk(f'[{name}] لا قفزات/اهتزاز مفاجئ (فريم شاذ)', len(spikes) <= 2, f'{len(spikes)} فريم شاذ' + (f' عند {[round(i / (pj["fps"] if pj else 60), 2) for i in spikes[:5]]}' if spikes else ''), warn=True)
        # العناصر داخل الإطار: محتوى عالي التباين ملاصق للحافة = عنصر مقصوص
        cut = edge_check(v, dur)
        chk(f'[{name}] النصوص والعناصر داخل الإطار (فحص الحواف)', cut < .1, f'{cut * 100:.0f}% من الفريمات فيها تفاصيل حادة ملاصقة للحافة', warn=True)
        # الصوت
        a = next((s for s in info.get('streams', []) if s['codec_type'] == 'audio'), None)
        if a:
            r = run(['ffmpeg', '-v', 'info', '-i', v, '-af', 'ebur128=peak=true', '-f', 'null', '-'])
            I = re.findall(r'I:\s+(-?[\d.]+) LUFS', r.stderr); TP = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r.stderr)
            chk(f'[{name}] مستوى الصوت', bool(I) and -20 <= float(I[-1]) <= -12, f'{I[-1] if I else "?"} LUFS · قمة {TP[-1] if TP else "?"} dBTP')
    if proj and os.path.exists(os.path.join(proj, 'vo', 'words.json')): voice_checks(proj, pj, next((v for v in vids if v.endswith('.mp4')), None), chk)
    elif proj and (pj.get('mne', {}).get('metrics') or {}).get('hold_min') is not None: board_checks(pj, chk)
    # تقرير + محاولة إصلاح تلقائي للمشاكل الآلية
    if proj:
        jsave(os.path.join(proj, 'qa_report.json'), rep)
        if fix and not rep['ok']:
            say('🛠  إصلاح تلقائي: إعادة تصدير MP4 بالمقاس والفريمات الصحيحة ثم إعادة الفحص')
            export(proj, ['mp4']); return qa(target, fix=False)
    say('✅ الفحص نجح' if rep['ok'] else '❌ فيه مشاكل — شوف qa_report.json')
    return rep

def board_checks(pj, chk):
    m = pj['mne'].get('metrics') or {}
    if not m: return
    chk('كل جملة تبقى مكتملة على السبورة قبل المسح (1.6 ث على الأقل)', m['hold_min'] >= VO.HOLD - .05, f"أقل بقاء {m['hold_min']:.2f} ث")
    chk('القلم يكتب الكلمة لحظة نطقها', m['pen_late_max'] <= .6 and m['pen_late_avg'] <= .15, f"متوسط التأخير {m['pen_late_avg'] * 1000:.0f} مللي · أقصاه {m['pen_late_max'] * 1000:.0f} مللي", warn=m['pen_late_max'] <= 1)
def voice_checks(proj, pj, mp4, chk):
    """الصوت: نفرّغ الملف المصدَّر نفسه ونقارنه بالخطة. مرة طلع فيديو بلا كلام والصورة سليمة."""
    if pj.get('mne', {}).get('direction') == 'live-whiteboard': board_checks(pj, chk)
    if not mp4: chk('الملف المصدَّر موجود لفحص الصوت', False); return
    def sync(): off, r = VO.av_offset(os.path.join(proj, 'vo', 'vo_full.wav'), mp4); chk('الصوت متزامن مع الصورة (مطابقة الموجة)', abs(off) <= .04 and r > .5, f'فرق {off * 1000:.0f} مللي · تطابق الموجة {r:.2f}')
    if os.environ.get('NV_QA_MODEL', '').lower() == 'none': sync()
    if os.environ.get('NV_QA_MODEL', '').lower() == 'none': chk('الصوت في الملف النهائي ما انفحص بالتفريغ (NV_QA_MODEL=none): اسمعه بنفسك', False, warn=True); return
    planned = VO.load_words(jload(os.path.join(proj, 'vo', 'words.json')))
    try: heard = VO.transcribe(mp4, os.path.join(proj, 'renders', 'export_transcript.json'), os.environ.get('NV_QA_MODEL', 'medium'))
    except SystemExit as e: sync(); chk('تفريغ الملف المصدَّر', False, str(e)[:200]); return
    c = VO.compare(planned, heard); chk('الكلام كله موجود في الملف النهائي (تفريغ المصدَّر)', c['match'] >= .75, f"تطابق {c['match'] * 100:.0f}%")
    sync()

def longest_run(bs):
    m = c = 0
    for b in bs: c = c + 1 if b else 0; m = max(m, c)
    return m

def edge_check(v, dur):
    """نسبة الفريمات اللي فيها تفاصيل حادة (حواف نص/عناصر) ملاصقة لحافة الإطار — مساحة لون كاملة (خلفية، ورقة) ما تنحسب."""
    try:
        import numpy as np
        info = ffprobe(v); vs = next(s for s in info['streams'] if s['codec_type'] == 'video'); w = 360; h = int(round(vs['height'] * w / vs['width'] / 2) * 2)
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', v, '-vf', f'fps={min(4, 40 / max(dur, 1)):.3f},scale={w}:{h},format=gray', '-f', 'rawvideo', '-'], capture_output=True)
        a = np.frombuffer(r.stdout, np.uint8); n = len(a) // (w * h); a = a[:n * w * h].reshape(n, h, w).astype(np.float32)
        bad = 0
        for f in a:
            lines = [f[1, :], f[-2, :], f[:, 1], f[:, -2]]
            sharp = sum(int((np.abs(np.diff(L)) > 70).sum()) for L in lines)
            if sharp >= 6: bad += 1
        return bad / max(1, n)
    except Exception:
        return 0.0

# ═══════════════════ 6. مكتبة الحركات المحفوظة ═══════════════════
def motions(args):
    lib = os.path.join(HERE, 'library', 'motions.json'); L = jload(lib, {'motions': []})
    if not args or args[0] == 'list':
        builtin = ['pop', 'slam', 'rise', 'drop', 'swing', 'whipIn', 'float', 'flip', 'out']
        say('🧰 حركات مدمجة (proc.js LIB): ' + ' · '.join(builtin))
        for m in L['motions']: say(f"  ⭐ {m['name']}: {m.get('desc', '')}  ← {m['file']}")
    elif args[0] == 'add' and len(args) >= 3:
        name, src = args[1], args[2]; os.makedirs(os.path.join(HERE, 'library'), exist_ok=True)
        dst = os.path.join(HERE, 'library', f'{name}.js'); shutil.copy(src, dst)
        L['motions'] = [m for m in L['motions'] if m['name'] != name] + [{'name': name, 'file': f'library/{name}.js', 'desc': ' '.join(args[3:]), 'added': time.strftime('%Y-%m-%d')}]
        jsave(lib, L); say(f'⭐ انحفظت الحركة «{name}» بالمكتبة')

def finish(out, a):
    pj = jload(os.path.join(out, 'project.json')); transparent = pj.get('transparent')
    render(out, a.quality, a.k4, False, a.workers)
    if not transparent and not a.no_audio: audio(out)
    fm = a.formats.split(',') + (['prores', 'webm', 'png', 'layers'] if transparent else [])
    export(out, [f for f in fm if not (transparent and f == 'mp4')]); rep = qa(out, fix=True); m = pj.get('mne', {})
    if rep['ok'] and m.get('direction') and m.get('project'):
        DIR.record(m['project'], m['video'], m['direction'], m.get('variant'), aspect=m.get('aspect')); say(f"🗂 انسجّل «{m['video']}» بسجل «{m['project']}»: {DIR.DIRECTIONS[m['direction']]['ar']} / {m.get('variant')}")
    return 0 if rep['ok'] else 1

# ═══════════════════ CLI ═══════════════════
def main():
    ap = argparse.ArgumentParser(description='NALAHMEDY Motion Engine 1.1'); ap.add_argument('cmd'); ap.add_argument('target', nargs='?'); ap.add_argument('rest', nargs='*')
    ap.add_argument('-o', '--out'); ap.add_argument('--quality'); ap.add_argument('--4k', dest='k4', action='store_true'); ap.add_argument('--preview', action='store_true')
    ap.add_argument('--formats', default='mp4,sfx,timing,source'); ap.add_argument('--fix', action='store_true'); ap.add_argument('--no-audio', action='store_true'); ap.add_argument('--workers', type=int)
    ap.add_argument('--project'); ap.add_argument('--video'); ap.add_argument('--direction', default='auto'); ap.add_argument('--variant'); ap.add_argument('--script'); ap.add_argument('--words'); ap.add_argument('--brand'); ap.add_argument('--aspect', default='9:16'); ap.add_argument('--platform')
    ap.add_argument('--captions', choices=['auto', 'all', 'off'], default='auto'); ap.add_argument('--music', action='store_true'); ap.add_argument('--voice-source', choices=['own', 'tts'], default='own'); ap.add_argument('--model', default='large-v3'); ap.add_argument('--plan-only', action='store_true'); ap.add_argument('--no-endcard', action='store_true')
    if len(sys.argv) > 1 and sys.argv[1] == 'directions': return DIR.main(sys.argv[2:])
    a = ap.parse_args()
    if a.cmd == 'probe': probe()
    elif a.cmd == 'direct': direct(jload(a.target), a.out or os.path.splitext(a.target)[0] + '_motion')
    elif a.cmd == 'render': render(a.target, a.quality, a.k4, a.preview, a.workers)
    elif a.cmd == 'export': export(a.target, a.formats.split(','))
    elif a.cmd == 'qa': qa(a.target, a.fix)
    elif a.cmd == 'motions': motions([a.target] + a.rest if a.target else [])
    elif a.cmd == 'audio': say(audio(a.target) or '❌')
    elif a.cmd == 'finish': return finish(a.target, a)
    elif a.cmd in ('make', 'voice'):
        if a.cmd == 'voice':
            b = {k: v for k, v in dict(voice=a.target, project=a.project, video=a.video, direction=a.direction, variant=a.variant, words=a.words, brand=a.brand, aspect=a.aspect, platform=a.platform, captions=a.captions, music=a.music, voice_source=a.voice_source, model=a.model, quality=a.quality, endcard=not a.no_endcard).items() if v is not None}
            if a.script: b['script'] = open(a.script, encoding='utf-8').read()
        else: b = jload(a.target)
        if not b: raise SystemExit(f'❌ ما قدرت أقرأ الموجز: {a.target}')
        out = a.out or os.path.splitext(a.target)[0] + '_motion'
        if not os.path.exists(HW): probe()
        direct(b, out)
        if a.plan_only: say(f'📋 الخطة جاهزة: عدّل {out}/scenes ثم شغّل: mne.py finish "{out}"'); return 0
        return finish(out, a)
    else: say(__doc__)

if __name__ == '__main__': sys.exit(main())
