#!/usr/bin/env python3
"""يفشل لو دخل لون ثابت في مشاهد الموشن بدل ألوان الهوية. اللون المقصود يتعلّم بتعليق fixed-color في نفس السطر."""
import re, sys
from pathlib import Path
MNE = Path(__file__).resolve().parent.parent / 'video-ad-editor' / 'motion' / 'mne'
COLOR = re.compile(r"""['"`]#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})['"`]|rgba?\(\s*\d+\s*,[^)]*\)""")
SHADOW = re.compile(r'rgba?\(\s*0\s*,\s*0\s*,\s*0\b')
bad = [f'{name}:{n}: {m}' for name in ('styles.js', 'voiced.js')
       for n, line in enumerate((MNE / name).read_text(encoding='utf-8').splitlines(), 1) if 'fixed-color' not in line
       for m in COLOR.findall(line) if not SHADOW.match(m)]
print('\n'.join(bad) if bad else 'OK: no fixed colors')
sys.exit(1 if bad else 0)
