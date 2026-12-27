#!/usr/bin/env python3
"""هوية المشروع النشط. البلقن محايد: ما فيه أي هوية شخصية مدمجة.

ترتيب البحث:
  1. NV_BRAND_FILE (مسار ملف، أو none لتعطيل الهوية)
  2. brand.json أو montag-profile.json في مجلد المشروع أو أحد المجلدات فوقه
  3. ~/.nalahmedy-video/brand.json بشرط أن يشمل المشروع أو المجلد (projects / folders)
  4. ما فيه هوية ← تصميم محايد

الملف: {"palette": {"bg","ink","acc","clay","hi","mut"}, "display_font", "support_font", "caption_font", "body_font", "latin_font",
        "name", "handle", "follow_line", "publish": {"telegram", "socials": [], "person_terms": []}}
  أو "extends": "مسار ملف آخر" ثم تعديلات فوقه. ومقبول ملف فيه motion_engine_brand أو colors.

  python brand.py [--project اسم] [--dir مجلد]   يطبع الهوية المطبّقة
"""
import json, os, re, sys
from pathlib import Path

NEUTRAL = {'palette': {'bg': '#101318', 'ink': '#F4F6FA', 'acc': '#4F8CFF', 'clay': '#2F5FD0', 'hi': '#9CC0FF', 'mut': '#8A93A3'},
           'display_font': None, 'support_font': None, 'caption_font': None, 'body_font': None, 'latin_font': None, 'grain': .03, 'name': '', 'handle': ''}
PROJECT_FILES = ('brand.json', 'montag-profile.json')

_SAID = set()

def _warn(msg):
    if msg in _SAID:
        return
    _SAID.add(msg)
    enc = getattr(sys.stderr, 'encoding', None) or 'utf-8'
    print(msg.encode(enc, 'replace').decode(enc), file=sys.stderr)

def home_file():
    return Path(os.environ.get('NV_HOME_BRAND') or Path.home() / '.nalahmedy-video' / 'brand.json')

def _merge(base, over):
    out = dict(base)
    for k, v in over.items():
        out[k] = {**out[k], **v} if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out

def read(path, _depth=0):
    """يقرأ ملف هوية ويرجعه بالشكل الموحد، أو None لو الملف ما فيه هوية."""
    path = Path(path)
    data = json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(data, dict):
        return None
    base = {}
    if data.get('extends') and _depth < 3:
        target = Path(os.path.expanduser(data['extends']))
        base = read(target if target.is_absolute() else path.parent / target, _depth + 1) or {}
    own = {k: data[k] for k in ('palette', 'display_font', 'support_font', 'caption_font', 'body_font', 'latin_font', 'grain', 'name', 'handle', 'follow_line', 'publish') if k in data}
    if isinstance(data.get('motion_engine_brand'), dict):
        own = _merge(data['motion_engine_brand'], own)
    c = data.get('colors')
    if isinstance(c, dict) and 'palette' not in own:
        pal = {'bg': c.get('bg'), 'ink': c.get('paper') or c.get('accent'), 'acc': c.get('primary') or c.get('highlight'),
               'clay': c.get('secondary'), 'hi': c.get('highlight'), 'mut': c.get('beige')}
        own['palette'] = {k: v for k, v in pal.items() if v}
    if 'colors' in data and 'palette' not in data:
        known = ('bg', 'ink', 'paper', 'accent', 'primary', 'highlight', 'secondary', 'beige')
        bad = [k for k in c if k not in known] if isinstance(c, dict) else ['colors ليست كائنًا']
        if bad:
            _warn(f'⚠ ألوان غير معروفة في {path}: {", ".join(bad)}. المقبول: palette = bg, ink, acc, clay, hi, mut')
    if isinstance(data.get('palette'), dict):
        bad = [k for k in data['palette'] if k not in NEUTRAL['palette']]
        if bad:
            _warn(f'⚠ مفاتيح ألوان غير معروفة في {path}: {", ".join(bad)}. المقبول: bg, ink, acc, clay, hi, mut')
    pal = own.get('palette')
    if pal is not None:
        ok = {k: v for k, v in pal.items() if isinstance(v, str) and re.fullmatch(r'#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})', v.strip())} if isinstance(pal, dict) else {}
        bad = [k for k in pal if k not in ok] if isinstance(pal, dict) else ['palette']
        if bad:
            _warn(f'⚠ قيم ألوان غير صالحة في {path} (المطلوب #RRGGBB): {", ".join(bad)}. أتجاهلها')
        own['palette'] = ok
    merged = _merge(base, own)
    return merged if merged.get('palette') or merged.get('name') or merged.get('publish') else None

def _try(path):
    try:
        return read(path)
    except (OSError, ValueError) as e:
        _warn(f'⚠ ملف هوية غير مقروء {path}: {e}')
        return None

def _norm(p):
    return os.path.normcase(os.path.realpath(os.path.expanduser(str(p))))

def _covers(data, start, project):
    slug = re.sub(r'\s+', '-', str(project or '').strip().lower())
    for pre in data.get('projects') or []:
        pre = str(pre).lower()
        if slug and (slug == pre.rstrip('-') or slug.startswith(pre)):
            return True
    if slug:                      # مشروع مسمّى وما هو من مشاريع صاحب الهوية: ما نطبقها عليه
        return False
    here = [_norm(d) for d in (start, os.getcwd()) if d]
    for folder in data.get('folders') or []:
        root = _norm(folder)
        if any(h == root or h.startswith(root + os.sep) for h in here):
            return True
    return False

def find(start=None, project=None):
    """الهوية المطبقة على هذا المشروع، أو None (محايد)."""
    env = os.environ.get('NV_BRAND_FILE')
    if env:
        if env.strip().lower() == 'none':
            return None
        b = read(env)          # ملف محدد صراحة: الخطأ فيه يوقف ولا يتحول لمحايد بصمت
        return b
    for d in (start, os.getcwd()):
        if not d:
            continue
        p = Path(d).resolve()
        for folder in (p, *p.parents):
            for name in PROJECT_FILES:
                if (folder / name).is_file():
                    b = _try(folder / name)
                    if b:
                        return b
    h = home_file()
    if h.is_file():
        try:
            raw = json.loads(h.read_text(encoding='utf-8-sig'))
        except (OSError, ValueError) as e:
            _warn(f'⚠ ملف هوية غير مقروء {h}: {e}')
            return None
        if _covers(raw, start, project):
            return _try(h)
    return None

def active(start=None, project=None):
    return _merge(NEUTRAL, find(start, project) or {})

def locate_font(name):
    """مسار ملف خط بالاسم أو المسار، أو None لو غير مثبت."""
    if not name:
        return None
    if os.path.isfile(os.path.expanduser(name)):
        return os.path.expanduser(name)
    here = Path(__file__).resolve().parent
    local = os.environ.get('LOCALAPPDATA')
    dirs = [os.environ.get('NV_FONTS_DIR'), '~/.nalahmedy/fonts', here / 'kit' / 'fonts',
            local and Path(local) / 'Microsoft' / 'Windows' / 'Fonts', Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts',
            '~/Library/Fonts', '/Library/Fonts', '~/.local/share/fonts', '/usr/share/fonts']
    for d in dirs:
        if not d:
            continue
        for ext in ('.otf', '.ttf'):
            p = Path(os.path.expanduser(str(d))) / (name + ext)
            if p.is_file():
                return str(p)
    return None

def font_file(role='display', start=None, project=None):
    """ملف خط الهوية النشطة (display / support / caption / latin)، أو None لو ما فيه هوية أو الخط غير مثبت."""
    cur = active(start, project)
    name = cur.get(role + '_font') or (cur.get('support_font') if role == 'caption' else None)
    if not name:
        return None
    f = locate_font(name)
    if f:
        return f
    _warn(f'⚠ خط الهوية «{name}» غير موجود على الجهاز، أستخدم البديل')
    return None

def theme(start=None, project=None):
    """ألوان عناصر الموشن (kit / cover / overlays)."""
    p = active(start, project)['palette']
    return {'acc': p['acc'], 'bg': p['bg'], 'cream': p['ink'], 'beige': p['mut']}

if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    a = sys.argv[1:]
    opt = lambda n: a[a.index(n) + 1] if n in a else None
    out = active(opt('--dir'), opt('--project'))
    for role in ('display', 'support', 'caption', 'latin'):
        out[role + '_font_file'] = font_file(role, opt('--dir'), opt('--project'))
    print(json.dumps(out, ensure_ascii=False, indent=1))
