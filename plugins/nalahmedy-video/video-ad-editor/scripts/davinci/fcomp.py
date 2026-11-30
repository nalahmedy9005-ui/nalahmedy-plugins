# Fusion .comp builder: keyframed Transform(s) injected into Resolve's default MediaIn/MediaOut comp
# Calibrated Fusion Transform model (measured): out = Pivot + (p - Pivot)*Size + (Center - 0.5), coords normalised per axis, y UP.

def _rdp(pts, eps):
    if len(pts) <= 2: return pts
    f0, v0 = pts[0]; f1, v1 = pts[-1]
    worst, wi = 0, 0
    for i in range(1, len(pts) - 1):
        f, v = pts[i]
        e = abs(v - (v0 + (v1 - v0) * (f - f0) / (f1 - f0)))
        if e > worst: worst, wi = e, i
    if worst <= eps: return [pts[0], pts[-1]]
    return _rdp(pts[:wi + 1], eps)[:-1] + _rdp(pts[wi:], eps)

def reduce_keys(pts, eps=1e-5):
    return _rdp(pts, eps)

def spline_text(name, keys, color=(250, 59, 49)):
    out = [f"\t\t{name} = BezierSpline {{", f"\t\t\tSplineColor = {{ Red = {color[0]}, Green = {color[1]}, Blue = {color[2]} }},",
           "\t\t\tCtrlWZoom = false,", "\t\t\tNameSet = true,", "\t\t\tKeyFrames = {"]
    for i, (f, v) in enumerate(keys):
        parts = [f"{v:.6f}"]
        if i < len(keys) - 1:
            nf, nv = keys[i + 1]; parts.append(f"RH = {{ {f + (nf - f) / 3.0:.4f}, {v + (nv - v) / 3.0:.6f} }}")
        if i > 0:
            pf, pv = keys[i - 1]; parts.append(f"LH = {{ {f - (f - pf) / 3.0:.4f}, {v - (v - pv) / 3.0:.6f} }}")
        parts.append("Flags = { Linear = true }")
        out.append(f"\t\t\t\t[{f}] = {{ " + ", ".join(parts) + " },")
    out.append("\t\t\t}"); out.append("\t\t},")
    return "\n".join(out)

def xypath_text(name):
    return (f"\t\t{name} = XYPath {{\n\t\t\tShowKeyPoints = false,\n\t\t\tDrawMode = \"ModifyOnly\",\n\t\t\tCtrlWZoom = false,\n\t\t\tInputs = {{\n"
            f"\t\t\t\tX = Input {{ SourceOp = \"{name}X\", Source = \"Value\", }},\n"
            f"\t\t\t\tY = Input {{ SourceOp = \"{name}Y\", Source = \"Value\", }},\n\t\t\t}},\n\t\t}},")

def anim_point(name, samples, eps=1e-5):
    """samples [(frame,x,y)] per frame (fusion coords) -> XYPath + 2 splines"""
    xs = reduce_keys([(f, x) for f, x, y in samples], eps)
    ys = reduce_keys([(f, y) for f, x, y in samples], eps)
    return xypath_text(name) + "\n" + spline_text(name + "X", xs) + "\n" + spline_text(name + "Y", ys, (59, 250, 49))

def anim_num(name, samples, eps=1e-5):
    return spline_text(name, reduce_keys(samples, eps), (49, 150, 250))

def inject(default_text, tools_text, last_tool):
    t = default_text
    i = t.index("\t\tMediaOut1 = Saver {")
    t = t[:i] + tools_text.rstrip() + "\n" + t[i:]
    j = t.index("MediaOut1 = Saver {")
    k = t.index('SourceOp = "MediaIn1"', j)
    return t[:k] + f'SourceOp = "{last_tool}"' + t[k + len('SourceOp = "MediaIn1"'):]

def window_center_to_fusion(z, cx, cy):
    """window centre (cx,cy image-normalised y-down) at zoom z -> Transform Center (fusion coords, Pivot=0.5)"""
    return 0.5 + z * (0.5 - cx), 0.5 + z * (cy - 0.5)

def screen_comp(default_text, samples):
    """samples [(f, Z, cx, cy)] per frame"""
    cen = [(f,) + window_center_to_fusion(z, cx, cy) for f, z, cx, cy in samples]
    T = []
    T.append(anim_point("ZoomCenter", cen)); T.append(anim_num("ZoomSize", [(f, z) for f, z, cx, cy in samples]))
    T.append('\t\tZoomXf = Transform {\n\t\t\tInputs = {\n'
             '\t\t\t\tCenter = Input { SourceOp = "ZoomCenter", Source = "Value", },\n'
             '\t\t\t\tPivot = Input { Value = { 0.5, 0.5 }, },\n'
             '\t\t\t\tSize = Input { SourceOp = "ZoomSize", Source = "Value", },\n'
             '\t\t\t\tFilterMethod = Input { Value = FuID { "Lanczos" }, },\n'
             '\t\t\t\tInput = Input { SourceOp = "MediaIn1", Source = "Output", },\n'
             '\t\t\t},\n\t\t},\n')
    return inject(default_text, "\n".join(T), "ZoomXf")

def screen_comp_fade(default_text, samples, fade_keys):
    """screen_comp + black fade-in (Merge Blend spline) — hides the OBS flash at the very start"""
    t = screen_comp(default_text, samples)
    tools = spline_text("FadeBlend", fade_keys, (250, 250, 250)) + "\n"
    tools += ('\t\tFadeBG = Background {\n\t\t\tInputs = {\n\t\t\t\tWidth = Input { Value = 3840, },\n\t\t\t\tHeight = Input { Value = 2160, },\n'
              '\t\t\t\tUseFrameFormatSettings = Input { Value = 1, },\n\t\t\t\tTopLeftRed = Input { Value = 0, },\n\t\t\t\tTopLeftGreen = Input { Value = 0, },\n'
              '\t\t\t\tTopLeftBlue = Input { Value = 0, },\n\t\t\t\tTopLeftAlpha = Input { Value = 1, },\n\t\t\t},\n\t\t},\n')
    tools += ('\t\tFadeMerge = Merge {\n\t\t\tInputs = {\n\t\t\t\tBackground = Input { SourceOp = "FadeBG", Source = "Output", },\n'
              '\t\t\t\tForeground = Input { SourceOp = "ZoomXf", Source = "Output", },\n\t\t\t\tBlend = Input { SourceOp = "FadeBlend", Source = "Value", },\n'
              '\t\t\t\tPerformDepthMerge = Input { Value = 0, },\n\t\t\t},\n\t\t},\n')
    i = t.index("\t\tMediaOut1 = Saver {")
    t = t[:i] + tools + t[i:]
    j = t.index("MediaOut1 = Saver {"); k = t.index('SourceOp = "ZoomXf"', j)
    return t[:k] + 'SourceOp = "FadeMerge"' + t[k + len('SourceOp = "ZoomXf"'):]

def _ellipse(name, d_frac, solid=1, border=0.0, w=3840, h=2160):
    s = (f'\t\t{name} = EllipseMask {{\n\t\t\tInputs = {{\n'
         '\t\t\t\tFilter = Input { Value = FuID { "Fast Gaussian" }, },\n'
         f'\t\t\t\tMaskWidth = Input {{ Value = {w}, }},\n\t\t\t\tMaskHeight = Input {{ Value = {h}, }},\n'
         '\t\t\t\tPixelAspect = Input { Value = { 1, 1 }, },\n\t\t\t\tUseFrameFormatSettings = Input { Value = 1, },\n'
         '\t\t\t\tClippingMode = Input { Value = FuID { "None" }, },\n')
    if not solid: s += f'\t\t\t\tSolid = Input {{ Value = 0, }},\n\t\t\t\tBorderWidth = Input {{ Value = {border}, }},\n'
    s += (f'\t\t\t\tCenter = Input {{ Value = {{ 0.5, 0.5 }}, }},\n\t\t\t\tWidth = Input {{ Value = {d_frac}, }},\n'
          f'\t\t\t\tHeight = Input {{ Value = {d_frac}, }},\n\t\t\t}},\n\t\t}},\n')
    return s

def cam_comp(default_text, face_c, face_zoom, d_frac, ring_frac, place, size_samples, ring_rgb=(0.851, 0.467, 0.341)):
    """face_c=(cx,cy) y-down norm centre of the face crop; face_zoom = static Size of the cam frame inside the circle;
    d_frac = circle diameter as mask Width/Height value; place [(f,tx,ty)] target circle centre y-down norm; size_samples [(f,s)] pop scale"""
    fx, fy = window_center_to_fusion(face_zoom, face_c[0], face_c[1])
    T = []
    T.append(_ellipse("CamMask", d_frac))
    T.append(_ellipse("RingMask", d_frac + ring_frac, solid=0, border=ring_frac * 0.5))
    T.append('\t\tFaceXf = Transform {\n\t\t\tInputs = {\n'
             f'\t\t\t\tCenter = Input {{ Value = {{ {fx:.6f}, {fy:.6f} }}, }},\n'
             '\t\t\t\tPivot = Input { Value = { 0.5, 0.5 }, },\n'
             f'\t\t\t\tSize = Input {{ Value = {face_zoom}, }},\n'
             '\t\t\t\tFilterMethod = Input { Value = FuID { "Catmull-Rom" }, },\n'
             '\t\t\t\tInput = Input { SourceOp = "MediaIn1", Source = "Output", },\n\t\t\t},\n\t\t},\n')
    T.append('\t\tBGClear = Background {\n\t\t\tInputs = {\n\t\t\t\tWidth = Input { Value = 3840, },\n\t\t\t\tHeight = Input { Value = 2160, },\n'
             '\t\t\t\tUseFrameFormatSettings = Input { Value = 1, },\n\t\t\t\tTopLeftRed = Input { Value = 0, },\n\t\t\t\tTopLeftGreen = Input { Value = 0, },\n'
             '\t\t\t\tTopLeftBlue = Input { Value = 0, },\n\t\t\t\tTopLeftAlpha = Input { Value = 0, },\n\t\t\t},\n\t\t},\n')
    r, g, b = ring_rgb
    T.append('\t\tBGRing = Background {\n\t\t\tInputs = {\n\t\t\t\tWidth = Input { Value = 3840, },\n\t\t\t\tHeight = Input { Value = 2160, },\n'
             f'\t\t\t\tUseFrameFormatSettings = Input {{ Value = 1, }},\n\t\t\t\tTopLeftRed = Input {{ Value = {r}, }},\n\t\t\t\tTopLeftGreen = Input {{ Value = {g}, }},\n'
             f'\t\t\t\tTopLeftBlue = Input {{ Value = {b}, }},\n\t\t\t\tTopLeftAlpha = Input {{ Value = 1, }},\n'
             '\t\t\t\tEffectMask = Input { SourceOp = "RingMask", Source = "Mask", },\n\t\t\t},\n\t\t},\n')
    T.append('\t\tMergeCam = Merge {\n\t\t\tInputs = {\n\t\t\t\tBackground = Input { SourceOp = "BGClear", Source = "Output", },\n'
             '\t\t\t\tForeground = Input { SourceOp = "FaceXf", Source = "Output", },\n'
             '\t\t\t\tEffectMask = Input { SourceOp = "CamMask", Source = "Mask", },\n\t\t\t\tPerformDepthMerge = Input { Value = 0, },\n\t\t\t},\n\t\t},\n')
    T.append('\t\tMergeRing = Merge {\n\t\t\tInputs = {\n\t\t\t\tBackground = Input { SourceOp = "MergeCam", Source = "Output", },\n'
             '\t\t\t\tForeground = Input { SourceOp = "BGRing", Source = "Output", },\n\t\t\t\tPerformDepthMerge = Input { Value = 0, },\n\t\t\t},\n\t\t},\n')
    cen = [(f, tx, 1 - ty) for f, tx, ty in place]
    T.append(anim_point("CamPos", cen)); T.append(anim_num("CamSize", size_samples))
    T.append('\t\tCamPlace = Transform {\n\t\t\tInputs = {\n'
             '\t\t\t\tCenter = Input { SourceOp = "CamPos", Source = "Value", },\n'
             '\t\t\t\tPivot = Input { Value = { 0.5, 0.5 }, },\n'
             '\t\t\t\tSize = Input { SourceOp = "CamSize", Source = "Value", },\n'
             '\t\t\t\tInput = Input { SourceOp = "MergeRing", Source = "Output", },\n\t\t\t},\n\t\t},\n')
    return inject(default_text, "\n".join(T), "CamPlace")
