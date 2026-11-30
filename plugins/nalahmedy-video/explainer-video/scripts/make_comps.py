from nv_env import WORK, SRC, native
import os
import json, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import camcomp as CC
from tl import E, SHRINK_TL, SHRINK_LEN
BS = chr(92)
def win(*parts): return BS.join(parts)
def bg_loader(n):
    t = CC.loader('BgLd', native('layers', 'bg.png'), 1)
    return t.replace('Loop = 0,', 'Loop = 1,').replace('GlobalEnd = 0\n', 'GlobalEnd = %d\n' % (n - 1))
Z = json.load(open(WORK + '/zoom.json'))
for k, e in enumerate([x for x in E if x['mode'] != 'full']):
    n = e['fout'] - e['fin']
    d = open(WORK + '/comps/def_cam%d.comp' % (k + 1), encoding='utf-8').read()
    first = native('matte', e['name'], 'm_000000.png')
    c = CC.cam_comp(d, first, n, shrink=(SHRINK_TL, SHRINK_LEN) if e['mode'] == 'intro' else None)
    open(WORK + '/comps/cam%d.comp' % (k + 1), 'w', encoding='utf-8').write(c)
    d = open(WORK + '/comps/def_scr%d.comp' % (k + 1), encoding='utf-8').read()
    s = CC.screen_comp(d, Z[e['name']], fade_in=(SHRINK_TL, SHRINK_LEN) if e['mode'] == 'intro' else None)
    s = s.replace('\t\tCardMerge = Merge {\n\t\t\tInputs = {\n\t\t\t\tBackground = Input { SourceOp = "BGClear", Source = "Output", },',
                  '\t\tCardMerge = Merge {\n\t\t\tInputs = {\n\t\t\t\tBackground = Input { SourceOp = "BgLd", Source = "Output", },')
    i = s.index('\t\tMediaOut1 = Saver {'); s = s[:i] + bg_loader(n) + s[i:]
    open(WORK + '/comps/scr%d.comp' % (k + 1), 'w', encoding='utf-8').write(s)
    print(e['name'], n)
