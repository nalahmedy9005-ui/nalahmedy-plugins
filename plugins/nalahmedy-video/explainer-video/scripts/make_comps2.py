from nv_env import WORK, SRC, native
import os
# comps for the hook pieces (cam box + screen card, sliced zoom) and the «كواليس» screen
import json, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import camcomp as CC
BS = chr(92)
BGNAME = 'bg.png'
def win(*p): return BS.join(p)
def bg_loader(n):
    t = CC.loader('BgLd', native('layers', BGNAME), 1)
    return t.replace('Loop = 0,', 'Loop = 1,').replace('GlobalEnd = 0\n', 'GlobalEnd = %d\n' % (n - 1))
def with_bg(s, n, merge='CardMerge'):
    s = s.replace('\t\t%s = Merge {\n\t\t\tInputs = {\n\t\t\t\tBackground = Input { SourceOp = "BGClear", Source = "Output", },' % merge,
                  '\t\t%s = Merge {\n\t\t\tInputs = {\n\t\t\t\tBackground = Input { SourceOp = "BgLd", Source = "Output", },' % merge)
    i = s.index('\t\tMediaOut1 = Saver {'); return s[:i] + bg_loader(n) + s[i:]
def bts_comp(d, n, scale=0.8, cy_px=1130):
    cy = 1 - cy_px / CC.H
    T = ('\t\tBtsXf = Transform {\n\t\t\tInputs = {\n'
         f'\t\t\t\tCenter = Input {{ Value = {{ 0.5, {cy:.6f} }}, }},\n\t\t\t\tPivot = Input {{ Value = {{ 0.5, 0.5 }}, }},\n\t\t\t\tSize = Input {{ Value = {scale}, }},\n'
         '\t\t\t\tFilterMethod = Input { Value = FuID { "Catmull-Rom" }, },\n\t\t\t\tInput = Input { SourceOp = "MediaIn1", Source = "Output", },\n\t\t\t},\n\t\t},\n'
         '\t\tBtsMask = RectangleMask {\n\t\t\tInputs = {\n' + CC.mask_common() +
         f'\t\t\t\tCenter = Input {{ Value = {{ 0.5, {cy:.6f} }}, }},\n\t\t\t\tWidth = Input {{ Value = {scale}, }},\n\t\t\t\tHeight = Input {{ Value = {scale}, }},\n'
         '\t\t\t\tCornerRadius = Input { Value = 0.02, },\n\t\t\t},\n\t\t},\n' + CC.bg_clear() +
         '\t\tBtsMerge = Merge {\n\t\t\tInputs = {\n\t\t\t\tBackground = Input { SourceOp = "BGClear", Source = "Output", },\n'
         '\t\t\t\tForeground = Input { SourceOp = "BtsXf", Source = "Output", },\n'
         '\t\t\t\tEffectMask = Input { SourceOp = "BtsMask", Source = "Mask", },\n\t\t\t\tPerformDepthMerge = Input { Value = 0, },\n\t\t\t},\n\t\t},\n')
    return with_bg(CC.inject(d, T, 'BtsMerge'), n, 'BtsMerge')
if __name__ == '__main__':
    M = json.load(open(WORK + '/hook_meta.json'))
    Z = json.load(open(WORK + '/zoom.json'))
    for p in M['pieces']:
        k, L, o = p['k'], p['L'], p['o']
        d = open(WORK + '/comps/def_hc%d.comp' % k, encoding='utf-8').read()
        open(WORK + '/comps/hc%d.comp' % k, 'w', encoding='utf-8').write(CC.cam_comp(d, native('matte', 'H%d' % k, 'm_000000.png'), L))
        zs = [(f - o, z, cx, cy) for f, z, cx, cy in Z[p['item']][o:o + L]]
        d = open(WORK + '/comps/def_hs%d.comp' % k, encoding='utf-8').read()
        open(WORK + '/comps/hs%d.comp' % k, 'w', encoding='utf-8').write(with_bg(CC.screen_comp(d, zs), L))
    d = open(WORK + '/comps/def_bts.comp', encoding='utf-8').read()
    open(WORK + '/comps/bts.comp', 'w', encoding='utf-8').write(bts_comp(d, 667))
    print('ok')
