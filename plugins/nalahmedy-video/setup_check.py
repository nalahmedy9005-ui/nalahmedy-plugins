#!/usr/bin/env python3
"""يفحص متطلبات البلجن، ومع --install يثبت مكتبات بايثون و puppeteer-core داخل مجلد البلجن.

  python setup_check.py             فحص فقط، ويطبع أمر التثبيت لكل ناقص
  python setup_check.py --install   يثبت المكتبات (ما يثبت برامج النظام، يطبع أوامرها لك)
"""
import importlib.util, os, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
WIN, MAC = os.name == 'nt', sys.platform == 'darwin'
INSTALL = {   # البرنامج: (ويندوز, ماك, لينكس)
    'node': ('winget install -e --id OpenJS.NodeJS.LTS', 'brew install node', 'sudo apt install nodejs npm'),
    'ffmpeg': ('winget install -e --id Gyan.FFmpeg', 'brew install ffmpeg', 'sudo apt install ffmpeg'),
    'git': ('winget install -e --id Git.Git', 'brew install git', 'sudo apt install git'),
    'chrome': ('winget install -e --id Google.Chrome', 'brew install --cask google-chrome', 'sudo apt install chromium'),
}
MODULES = {'numpy': 'numpy', 'scipy': 'scipy', 'PIL': 'pillow', 'cv2': 'opencv-python', 'faster_whisper': 'faster-whisper'}

def command(name):
    return INSTALL[name][0 if WIN else 1 if MAC else 2]

def chrome():
    if not shutil.which('node'):
        return None
    out = subprocess.run(['node', str(ROOT / 'engine' / 'find_chrome.js')], capture_output=True, text=True, encoding='utf-8')
    return out.stdout.strip() or None

def missing_modules():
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
    line(sys.version_info >= (3, 10), f'Python {sys.version.split()[0]} (المطلوب 3.10 أو أحدث)',
         'winget install -e --id Python.Python.3.12' if WIN else 'brew install python')
    for name in ('node', 'ffmpeg', 'git'):
        line(bool(shutil.which(name)), name, command(name))
    line(bool(shutil.which('ffprobe')), 'ffprobe', command('ffmpeg'))
    line(bool(chrome()), 'كروم أو إيدج', command('chrome') + '  (أو حدد CHROME_PATH)')
    miss = missing_modules()
    line(not miss, 'مكتبات بايثون' + (f": ناقص {', '.join(miss)}" if miss else ''), 'python setup_check.py --install')
    line(has_puppeteer(), 'puppeteer-core', 'python setup_check.py --install')
    return bad

def install():
    if missing_modules():
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', str(ROOT / 'requirements.txt')], check=False)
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
