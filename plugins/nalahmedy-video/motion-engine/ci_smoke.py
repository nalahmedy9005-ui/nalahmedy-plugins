#!/usr/bin/env python3
"""اختبار دخان لجهاز نظيف: فيديو قصير من صوت مولّد (بلا Whisper) وكفر. python motion-engine/ci_smoke.py [مجلد]"""
import json, os, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
out = Path(sys.argv[1] if len(sys.argv) > 1 else 'ci_out').resolve(); out.mkdir(parents=True, exist_ok=True)
env = {**os.environ, 'PYTHONIOENCODING': 'utf-8', 'NV_QA_MODEL': 'none', 'NV_BRAND_FILE': 'none'}
def run(*a): subprocess.run([str(x) for x in a], check=True, env=env)
run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'sine=frequency=220:duration=5', '-ar', '48000', out / 'v.wav')
words = 'هذا اختبار قصير للتثبيت على جهاز جديد'.split()
(out / 'w.json').write_text(json.dumps([{'w': w, 's': round(.3 + i * .55, 2), 'e': round(.75 + i * .55, 2)} for i, w in enumerate(words)], ensure_ascii=False), encoding='utf-8')
run(sys.executable, ROOT / 'motion-engine' / 'mne.py', 'voice', out / 'v.wav', '-o', out / 'video', '--words', out / 'w.json', '--project', 'ci', '--video', 'smoke', '--quality', 'fast')
(out / 'spec.json').write_text(json.dumps({'out': 'cover', 'covers': [{'fmt': '3x4', 'file': 'c.png', 'title1': 'اختبار التثبيت', 'title2': 'جهاز جديد', 'chip': {'emoji': '✅', 'text': 'يشتغل من أول مرة'}}]}, ensure_ascii=False), encoding='utf-8')
run(sys.executable, ROOT / 'engine' / 'cover' / 'cover.py', 'render', out / 'spec.json')
# الخط المساند لازم يغيّر شكل الكفر فعلًا
(out / 'brand.json').write_text(json.dumps({'name': 'ci', 'support_font': str(ROOT / 'video-ad-editor' / 'motion' / 'fonts' / 'Lalezar-Regular.ttf')}), encoding='utf-8')
(out / 'spec2.json').write_text((out / 'spec.json').read_text(encoding='utf-8').replace('"cover"', '"cover2"'), encoding='utf-8')
env['NV_BRAND_FILE'] = str(out / 'brand.json')
run(sys.executable, ROOT / 'engine' / 'cover' / 'cover.py', 'render', out / 'spec2.json')
assert (out / 'cover2' / 'c.png').read_bytes() != (out / 'cover' / 'c.png').read_bytes(), 'support_font not applied on cover'
videos = list((out / 'video').rglob('*.mp4'))
assert videos and max(v.stat().st_size for v in videos) > 20000, 'no video produced'
assert (out / 'cover' / 'c.png').stat().st_size > 20000, 'no cover produced'
print('OK: video and cover rendered')
