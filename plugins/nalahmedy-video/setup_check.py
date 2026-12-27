#!/usr/bin/env python3
"""يفحص متطلبات البلجن، ومع --install يثبت مكتبات بايثون و puppeteer-core داخل مجلد البلجن.

  python setup_check.py             فحص فقط، ويطبع أمر التثبيت لكل ناقص
  python setup_check.py --install   يثبت المكتبات (ما يثبت برامج النظام، يطبع أوامرها لك)
"""
import importlib.util, os, shutil, site, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
WIN, MAC = os.name == 'nt', sys.platform == 'darwin'
INSTALL = {   # البرنامج: (ويندوز, ماك, لينكس)
    'node': ('winget install -e --id OpenJS.NodeJS.LTS', 'brew install node', 'sudo apt install nodejs npm'),
    'ffmpeg': ('winget install -e --id Gyan.FFmpeg', 'brew install ffmpeg', 'sudo apt install ffmpeg'),
    'git': ('winget install -e --id Git.Git', 'brew install git', 'sudo apt install git'),
    'chrome': ('winget install -e --id Google.Chrome', 'brew install --cask google-chrome',
               'wget https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb && sudo apt install ./google-chrome-stable_current_amd64.deb'),
}
PY = 'python' if WIN else 'python3'
MAC_PY = 'brew install python@3.13 && echo \'export PATH="$(brew --prefix python@3.13)/libexec/bin:$PATH"\' >> ~/.zprofile'
MODULES = {'numpy': 'numpy', 'scipy': 'scipy', 'PIL': 'pillow', 'cv2': 'opencv-python', 'faster_whisper': 'faster-whisper'}

def command(name):
    return INSTALL[name][0 if WIN else 1 if MAC else 2]

def chrome():
    if not shutil.which('node'):
        return None
    out = subprocess.run(['node', str(ROOT / 'engine' / 'find_chrome.js')], capture_output=True, text=True, encoding='utf-8')
    return out.stdout.strip() or None

def chrome_runs(path):
    """يشغّل المتصفح فعلًا: وجود الملف ما يكفي (غلاف snap مثلًا ما يشتغل)."""
    if not has_puppeteer():
        return True   # نعيد الفحص بعد تثبيت puppeteer-core
    base = ROOT if (ROOT / 'node_modules' / 'puppeteer-core').is_dir() else ROOT / 'engine'
    js = ("require(process.argv[1]).launch({executablePath:process.argv[2],headless:true,args:process.getuid&&process.getuid()===0?['--no-sandbox']:[],timeout:30000})"
          ".then(b=>b.close()).then(()=>process.exit(0),e=>{console.error(e.message);process.exit(1)})")
    try:
        return subprocess.run(['node', '-e', js, str(base / 'node_modules' / 'puppeteer-core'), path], capture_output=True, timeout=60).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False

def missing_modules():
    if site.ENABLE_USER_SITE and os.path.isdir(site.getusersitepackages()):
        site.addsitedir(site.getusersitepackages())   # مجلد --user قد ينشأ بعد تشغيل هذا الفحص
    importlib.invalidate_caches()
    return [pkg for mod, pkg in MODULES.items() if importlib.util.find_spec(mod) is None]

def has_puppeteer():
    return any((d / 'node_modules' / 'puppeteer-core').is_dir() for d in (ROOT, ROOT / 'engine'))

def report():
    bad = []
    def line(ok, label, fix=''):
        print(f"{'✅' if ok else '❌'} {label}" + ('' if ok else f'\n     {fix}'))
        if not ok:
            bad.append(label)
    # أحدث من 3.14: مكتبات التفريغ (av) قد ما يكون لها نسخة جاهزة، فالتثبيت كله يفشل. نقبله فقط لو المكتبات مثبتة فعلًا
    ok = (3, 10) <= sys.version_info[:2] and (sys.version_info[:2] <= (3, 14) or not missing_modules())
    line(ok, f'Python {sys.version.split()[0]} (المطلوب من 3.10 إلى 3.14)',
         'winget install -e --id Python.Python.3.12' if WIN else MAC_PY if MAC else 'sudo apt install python3')
    for name in ('node', 'ffmpeg', 'git'):
        line(bool(shutil.which(name)), name, command(name))
    line(bool(shutil.which('ffprobe')), 'ffprobe', command('ffmpeg'))
    path = chrome()
    line(bool(path) and chrome_runs(path), 'كروم أو إيدج (يشتغل)' , command('chrome') + '  (أو حدد CHROME_PATH لمتصفح يشتغل)')
    if not (WIN or MAC):
        emoji = subprocess.run(['fc-list', ':lang=und-zsye'], capture_output=True, text=True).stdout if shutil.which('fc-list') else ''
        line(bool(emoji.strip()), 'خط الإيموجي', 'sudo apt install fonts-noto-color-emoji')
    miss = missing_modules()
    if miss and importlib.util.find_spec('pip') is None:
        line(False, 'pip', MAC_PY if MAC else 'sudo apt install python3-pip')
    line(not miss, 'مكتبات بايثون' + (f": ناقص {', '.join(miss)}" if miss else ''), f'{PY} setup_check.py --install')
    line(has_puppeteer(), 'puppeteer-core', f'{PY} setup_check.py --install')
    return bad

def install():
    if missing_modules() and importlib.util.find_spec('pip') is not None:
        cmd = [sys.executable, '-m', 'pip', 'install', '-r', str(ROOT / 'requirements.txt')]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
        print(r.stdout[-2000:], r.stderr[-2000:], sep='\n')
        if r.returncode and 'externally-managed-environment' in r.stderr:
            print('ℹ بايثون النظام محمي، أثبّت لحسابك فقط (--user)')
            subprocess.run(cmd + ['--user', '--break-system-packages'], check=False)
    npm = shutil.which('npm')
    if not has_puppeteer():
        if npm:
            subprocess.run([npm, 'install', '--no-audit', '--no-fund'], cwd=ROOT, check=False)
        else:
            print('❌ npm غير موجود: ثبّت Node أولًا، وافتح نافذة طرفية جديدة')

if __name__ == '__main__':
    if '--install' in sys.argv[1:]:
        install()
    bad = report()
    print('\n✅ البلجن جاهز' if not bad else f'\n⚠ باقي {len(bad)}. ثبّت الناقص، وافتح طرفية جديدة، وأعد الفحص')
    sys.exit(1 if bad else 0)
