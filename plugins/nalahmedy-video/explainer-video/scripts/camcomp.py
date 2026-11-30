from nv_env import WORK, SRC, native
import os
# Fusion comps for the lens video: cam box with head pop-out (matte png sequence) + screen card with zoom
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fcomp import anim_point, anim_num, inject, spline_text, reduce_keys, window_center_to_fusion

W, H = 3840, 2160
# source rect of the cam that goes inside the box (px, y-down)
SRC = dict(x0=1410, x1=2930, y0=640, y1=2160)
# box on screen (px, y-down)
BOX = dict(x0=3052, y0=1372, size=740)
# screen card
CARD = dict(x0=48, y0=48, scale=0.78)

def box_transform():
    s = BOX['size'] / (SRC['x1'] - SRC['x0'])
    scx = (SRC['x0'] + SRC['x1']) / 2 / W; scy = 1 - (SRC['y0'] + SRC['y1']) / 2 / H
    dcx = (BOX['x0'] + BOX['size'] / 2) / W; dcy = 1 - (BOX['y0'] + BOX['size'] / 2) / H
    return s, (dcx - (scx - 0.5) * s, dcy - (scy - 0.5) * s)

def rect_full():
    return (0.5, 0.5), 1.0, 1.0
def rect_box():
    cx = (SRC['x0'] + SRC['x1']) / 2 / W; cy = 1 - (SRC['y0'] + SRC['y1']) / 2 / H
    return (cx, cy), (SRC['x1'] - SRC['x0']) / W, (SRC['y1'] - SRC['y0']) / H

def ease(u): return u * u * (3 - 2 * u)

def loader(name, first_png, n):
    fn = first_png.replace('\\', '\\\\')
    return (f'\t\t{name} = Loader {{\n\t\t\tClips = {{\n\t\t\t\tClip {{\n\t\t\t\t\tID = "Clip1",\n\t\t\t\t\tFilename = "{fn}",\n'
            f'\t\t\t\t\tFormatID = "PNGFormat",\n\t\t\t\t\tStartFrame = 0,\n\t\t\t\t\tLength = {n},\n\t\t\t\t\tLengthSetManually = true,\n'
            f'\t\t\t\t\tTrimIn = 0,\n\t\t\t\t\tTrimOut = {n - 1},\n\t\t\t\t\tExtendFirst = 0,\n\t\t\t\t\tExtendLast = 0,\n\t\t\t\t\tLoop = 0,\n'
            f'\t\t\t\t\tAspectMode = 0,\n\t\t\t\t\tDepth = 0,\n\t\t\t\t\tTimeCode = 0,\n\t\t\t\t\tGlobalStart = 0,\n\t\t\t\t\tGlobalEnd = {n - 1}\n'
            '\t\t\t\t}\n\t\t\t},\n\t\t\tInputs = {\n\t\t\t\t["Gamut.SLogVersion"] = Input { Value = FuID { "SLog2" }, },\n\t\t\t},\n\t\t},\n')

def bg_clear(name='BGClear'):
    return (f'\t\t{name} = Background {{\n\t\t\tInputs = {{\n\t\t\t\tWidth = Input {{ Value = {W}, }},\n\t\t\t\tHeight = Input {{ Value = {H}, }},\n'
            '\t\t\t\tUseFrameFormatSettings = Input { Value = 1, },\n\t\t\t\tTopLeftRed = Input { Value = 0, },\n\t\t\t\tTopLeftGreen = Input { Value = 0, },\n'
            '\t\t\t\tTopLeftBlue = Input { Value = 0, },\n\t\t\t\tTopLeftAlpha = Input { Value = 0, },\n\t\t\t},\n\t\t},\n')

def mask_common():
    return ('\t\t\t\tFilter = Input { Value = FuID { "Fast Gaussian" }, },\n'
            f'\t\t\t\tMaskWidth = Input {{ Value = {W}, }},\n\t\t\t\tMaskHeight = Input {{ Value = {H}, }},\n'
            '\t\t\t\tPixelAspect = Input { Value = { 1, 1 }, },\n\t\t\t\tUseFrameFormatSettings = Input { Value = 1, },\n'
            '\t\t\t\tClippingMode = Input { Value = FuID { "None" }, },\n')

def cam_comp(default_text, matte_first_png, n, shrink=None, mode='box'):
    """mode 'box': static box layout.  shrink=(f0, length): full -> box animation (intro).
    matte_first_png None -> no pop-out."""
    T = []
    s_box, c_box = box_transform()
    (rcx, rcy), rw, rh = rect_box()
    (fcx, fcy), fw, fh = rect_full()
    if matte_first_png:
        T.append(loader('MatteLd', matte_first_png, n))
        T.append('\t\tPopMask = BitmapMask {\n\t\t\tInputs = {\n' + mask_common() +
                 '\t\t\t\tImage = Input { SourceOp = "MatteLd", Source = "Output", },\n'
                 '\t\t\t\tChannel = Input { Value = FuID { "Luminance" }, },\n'
                 '\t\t\t\tFitInput = Input { Value = FuID { "Stretch" }, },\n\t\t\t},\n\t\t},\n')
    if shrink:
        f0, L = shrink
        fr = [0, f0] + [f0 + k for k in range(1, L + 1)]
        us = [0, 0] + [ease(k / L) for k in range(1, L + 1)]
        lerp = lambda a, b, u: a + (b - a) * u
        T.append(anim_point('BoxC', [(f, lerp(fcx, rcx, u), lerp(fcy, rcy, u)) for f, u in zip(fr, us)]))
        T.append(anim_num('BoxW', [(f, lerp(fw, rw, u)) for f, u in zip(fr, us)]))
        T.append(anim_num('BoxH', [(f, lerp(fh, rh, u)) for f, u in zip(fr, us)]))
        T.append(anim_num('BoxR', [(f, lerp(0.0, 0.035, u)) for f, u in zip(fr, us)]))
        T.append(anim_point('CamC', [(f, lerp(0.5, c_box[0], u), lerp(0.5, c_box[1], u)) for f, u in zip(fr, us)]))
        T.append(anim_num('CamS', [(f, lerp(1.0, s_box, u)) for f, u in zip(fr, us)]))
        cen = 'Input { SourceOp = "BoxC", Source = "Value", }'; wid = 'Input { SourceOp = "BoxW", Source = "Value", }'
        hei = 'Input { SourceOp = "BoxH", Source = "Value", }'; rad = 'Input { SourceOp = "BoxR", Source = "Value", }'
        ccen = 'Input { SourceOp = "CamC", Source = "Value", }'; csz = 'Input { SourceOp = "CamS", Source = "Value", }'
    else:
        cen = f'Input {{ Value = {{ {rcx:.6f}, {rcy:.6f} }}, }}'; wid = f'Input {{ Value = {rw:.6f}, }}'
        hei = f'Input {{ Value = {rh:.6f}, }}'; rad = 'Input { Value = 0.035, }'
        ccen = f'Input {{ Value = {{ {c_box[0]:.6f}, {c_box[1]:.6f} }}, }}'; csz = f'Input {{ Value = {s_box:.6f}, }}'
    T.append('\t\tBoxMask = RectangleMask {\n\t\t\tInputs = {\n' + mask_common() +
             f'\t\t\t\tCenter = {cen},\n\t\t\t\tWidth = {wid},\n\t\t\t\tHeight = {hei},\n\t\t\t\tCornerRadius = {rad},\n' +
             ('\t\t\t\tEffectMask = Input { SourceOp = "PopMask", Source = "Mask", },\n' if matte_first_png else '') +
             '\t\t\t},\n\t\t},\n')
    T.append(bg_clear())
    T.append('\t\tCutCam = Merge {\n\t\t\tInputs = {\n\t\t\t\tBackground = Input { SourceOp = "BGClear", Source = "Output", },\n'
             '\t\t\t\tForeground = Input { SourceOp = "MediaIn1", Source = "Output", },\n'
             '\t\t\t\tEffectMask = Input { SourceOp = "BoxMask", Source = "Mask", },\n\t\t\t\tPerformDepthMerge = Input { Value = 0, },\n\t\t\t},\n\t\t},\n')
    T.append('\t\tCamXf = Transform {\n\t\t\tInputs = {\n'
             f'\t\t\t\tCenter = {ccen},\n\t\t\t\tPivot = Input {{ Value = {{ 0.5, 0.5 }}, }},\n\t\t\t\tSize = {csz},\n'
             '\t\t\t\tFilterMethod = Input { Value = FuID { "Catmull-Rom" }, },\n'
             '\t\t\t\tInput = Input { SourceOp = "CutCam", Source = "Output", },\n\t\t\t},\n\t\t},\n')
    return inject(default_text, ''.join(T), 'CamXf')

def card_geom():
    s = CARD['scale']; w, h = W * s, H * s
    cx = (CARD['x0'] + w / 2) / W; cy = 1 - (CARD['y0'] + h / 2) / H
    return s, (cx, cy), w / W, h / H

def screen_comp(default_text, zoom_samples=None, fade_in=None):
    """zoom_samples [(f, Z, cx, cy)] window (y-down norm) inside the screen; card placement static.
    fade_in=(f0, L): card scales 0.9->1 + fades in."""
    T = []
    if zoom_samples:
        cen = [(f,) + window_center_to_fusion(z, cx, cy) for f, z, cx, cy in zoom_samples]
        T.append(anim_point('ZC', cen, 2e-5)); T.append(anim_num('ZS', [(f, z) for f, z, cx, cy in zoom_samples], 2e-4))
        T.append('\t\tZoomXf = Transform {\n\t\t\tInputs = {\n\t\t\t\tCenter = Input { SourceOp = "ZC", Source = "Value", },\n'
                 '\t\t\t\tPivot = Input { Value = { 0.5, 0.5 }, },\n\t\t\t\tSize = Input { SourceOp = "ZS", Source = "Value", },\n'
                 '\t\t\t\tFilterMethod = Input { Value = FuID { "Catmull-Rom" }, },\n'
                 '\t\t\t\tInput = Input { SourceOp = "MediaIn1", Source = "Output", },\n\t\t\t},\n\t\t},\n')
        src = 'ZoomXf'
    else:
        src = 'MediaIn1'
    s, (cx, cy), mw, mh = card_geom()
    T.append('\t\tCardMask = RectangleMask {\n\t\t\tInputs = {\n' + mask_common() +
             f'\t\t\t\tCenter = Input {{ Value = {{ {cx:.6f}, {cy:.6f} }}, }},\n\t\t\t\tWidth = Input {{ Value = {mw:.6f}, }},\n'
             f'\t\t\t\tHeight = Input {{ Value = {mh:.6f}, }},\n\t\t\t\tCornerRadius = Input {{ Value = 0.012, }},\n\t\t\t}},\n\t\t}},\n')
    T.append('\t\tCardXf = Transform {\n\t\t\tInputs = {\n'
             f'\t\t\t\tCenter = Input {{ Value = {{ {cx:.6f}, {cy:.6f} }}, }},\n\t\t\t\tPivot = Input {{ Value = {{ 0.5, 0.5 }}, }},\n'
             f'\t\t\t\tSize = Input {{ Value = {s}, }},\n\t\t\t\tFilterMethod = Input {{ Value = FuID {{ "Catmull-Rom" }}, }},\n'
             f'\t\t\t\tInput = Input {{ SourceOp = "{src}", Source = "Output", }},\n\t\t\t}},\n\t\t}},\n')
    T.append(bg_clear())
    blend = ''
    if fade_in:
        f0, L = fade_in
        T.append(anim_num('CardA', [(0, 0.0), (f0, 0.0)] + [(f0 + k, ease(k / L)) for k in range(1, L + 1)]))
        blend = '\t\t\t\tBlend = Input { SourceOp = "CardA", Source = "Value", },\n'
    T.append('\t\tCardMerge = Merge {\n\t\t\tInputs = {\n\t\t\t\tBackground = Input { SourceOp = "BGClear", Source = "Output", },\n'
             '\t\t\t\tForeground = Input { SourceOp = "CardXf", Source = "Output", },\n' + blend +
             '\t\t\t\tEffectMask = Input { SourceOp = "CardMask", Source = "Mask", },\n\t\t\t\tPerformDepthMerge = Input { Value = 0, },\n\t\t\t},\n\t\t},\n')
    return inject(default_text, ''.join(T), 'CardMerge')

if __name__ == '__main__':
    d = open(WORK + '/test_loader.comp', encoding='utf-8').read()
    a = d.index('\t\tLoader1 = Loader {'); b = d.index('\t\tMediaIn1 = Loader {'); d = d[:a] + d[b:]
    open(WORK + '/test_cam.comp', 'w', encoding='utf-8').write(cam_comp(d, native('matte', 'TEST2', 'm_000000.png'), 150, shrink=(20, 18)))
    print(box_transform(), rect_box())
