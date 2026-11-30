# -*- coding: utf-8 -*-
"""davinci_motion.py: كي فريمات حركة لقطع «العناصر الأصلية» (بوب، انزلاق، قزحية، شرائح، أبواب، اهتزاز، خروج مع دوران).
الاستخدام (بعد davinci_native.py وتشغيل كل native_XX.py): NV_WORK=<مجلد العمل> python davinci_motion.py [أسماء قطع اختيارية]
كل كليب بالخطة plan.json يقدر يحمل "move": {"k": "pop"} | {"k":"slide","dx":900,"dy":0,"d":12} | {"k":"pop_out","dx":-1500,"ang":-18} | {"k":"shake"}
 | {"k":"iris","peak":3.5} | {"k":"blind_v","dir":1} | {"k":"blind_h","dir":-1} | {"k":"door","side":-1}   (dx/dy بالبكسل، dy موجب = لتحت).
يطلع Fusion comp (Transform بكي فريمات) لكل قطعة ويسميه mv_<نوع>؛ القطعة تظل مستقلة والمستخدم يعدّل الحركة من صفحة فيوجن.
"""
# -*- coding: utf-8 -*-
# يضيف حركة (كي فريمات Transform: بوب، انزلاق، قزحية، شرائح، أبواب، اهتزاز) لكل كليب فيه "move" بالخطة. كل كليب يظل قطعة مستقلة قابلة للتعديل.
import os, sys, json, math, time
os.environ.setdefault("RESOLVE_SCRIPT_API", r"C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting")
os.environ.setdefault("RESOLVE_SCRIPT_LIB", r"C:\Program Files\Blackmagic Design\DaVinci Resolve\fusionscript.dll")
sys.path.append(os.environ["RESOLVE_SCRIPT_API"] + r"\Modules")
import DaVinciResolveScript as dvr
sys.stdout.reconfigure(encoding="utf-8")
W = os.environ.get("NV_WORK", os.getcwd()); TW, TH = 2160.0, 3840.0
PLAN = json.load(open(os.path.join(W, "plan.json"), encoding="utf-8"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fcomp import anim_point, anim_num, inject

def eo(u): return 1 - (1 - u) ** 3
def eio(u): return 3 * u * u - 2 * u ** 3
def eb(u):
    c1 = 1.70158; c3 = c1 + 1; return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2
def clamp(u): return max(0.0, min(1.0, u))

def samples(mv, d):
    """-> [(frame, size, cx, cy, angle)] (إحداثيات فيوجن: y لفوق، 0.5 = المنتصف)"""
    k = mv["k"]; out = []
    for f in range(d + 1):
        size, cx, cy, ang = 1.0, 0.5, 0.5, 0.0
        if k == "pop":
            u = clamp(f / 10.0); size = 0.35 + 0.65 * eb(u)
        elif k == "slide":
            u = clamp(f / float(mv.get("d", 12))); r = 1 - eo(u)
            cx = 0.5 + mv.get("dx", 0) / TW * r; cy = 0.5 - mv.get("dy", 0) / TH * r; size = 0.94 + 0.06 * eo(u)
        elif k == "pop_out":
            u = clamp(f / 8.0); size = 0.85 + 0.15 * eb(u)
            v = clamp((f - (d - 14)) / 14.0)
            cx = 0.5 + mv["dx"] / TW * eio(v); ang = mv.get("ang", 0) * eio(v)
        elif k == "shake":
            u = clamp(f / 10.0); size = 0.35 + 0.65 * eb(u); ang = 9 * math.sin(2 * math.pi * f / 14.0) * math.exp(-f / 22.0)
        elif k == "iris":
            half = d // 2; u = clamp(f / float(half)) if f <= half else clamp((d - f) / float(d - half))
            size = 0.004 + (mv["peak"] - 0.004) * eio(u)
        elif k == "blind_v":
            dr = mv["dir"]; a = clamp(f / 9.0); b = clamp((f - (d - 10)) / 10.0)
            cy = 0.5 + dr * (1 - eio(a)) * 1.02 - dr * eio(b) * 1.02
        elif k == "blind_h":
            dr = mv["dir"]; a = clamp(f / 9.0); b = clamp((f - (d - 10)) / 10.0)
            cx = 0.5 + dr * (1 - eio(a)) * 1.05 - dr * eio(b) * 1.05
        elif k == "door":
            s = mv["side"]; a = clamp(f / 7.0); b = clamp((f - (d - 8)) / 8.0)
            cx = 0.5 + s * 0.62 * (1 - eio(a)) + s * 0.62 * eio(b)
        out.append((f, size, cx, cy, ang))
    return out

def comp_text(default_text, sm):
    T = [anim_point("MvC", [(f, cx, cy) for f, s, cx, cy, a in sm], 4e-4), anim_num("MvS", [(f, s) for f, s, cx, cy, a in sm], 4e-4),
         anim_num("MvA", [(f, a) for f, s, cx, cy, a in sm], 4e-3),
         '\t\tMvXf = Transform {\n\t\t\tInputs = {\n\t\t\t\tCenter = Input { SourceOp = "MvC", Source = "Value", },\n'
         '\t\t\t\tPivot = Input { Value = { 0.5, 0.5 }, },\n\t\t\t\tSize = Input { SourceOp = "MvS", Source = "Value", },\n'
         '\t\t\t\tAngle = Input { SourceOp = "MvA", Source = "Value", },\n\t\t\t\tFilterMethod = Input { Value = FuID { "Lanczos" }, },\n'
         '\t\t\t\tInput = Input { SourceOp = "MediaIn1", Source = "Output", },\n\t\t\t},\n\t\t},\n']
    return inject(default_text, "\n".join(T), "MvXf")

resolve = dvr.scriptapp("Resolve"); project = resolve.GetProjectManager().GetCurrentProject()
tl = project.GetCurrentTimeline(); only = set(sys.argv[1:]) if len(sys.argv) > 1 else None
tmp = os.path.join(W, "tmpcomp"); os.makedirs(tmp, exist_ok=True)
want = {}
for c in PLAN["clips"]:
    if c.get("move"): want[(c["track"], c["label"])] = c["move"]
done = bad = 0; t0 = time.time()
for trk in range(1, tl.GetTrackCount("video") + 1):
    for it in tl.GetItemListInTrack("video", trk) or []:
        mv = want.get((trk, it.GetName()))
        if not mv: continue
        if only and it.GetName() not in only: continue
        try:
            names = it.GetFusionCompNameList() or []
            if names and names[0].startswith("mv_"): continue          # مكتمل قبل
            it.AddFusionComp(); p = os.path.join(tmp, "d.comp")
            if not it.ExportFusionComp(p, 1): raise RuntimeError("export")
            default = open(p, encoding="utf-8").read()
            sm = samples(mv, it.GetDuration())
            open(os.path.join(tmp, "n.comp"), "w", encoding="utf-8").write(comp_text(default, sm))
            for nm in it.GetFusionCompNameList(): it.DeleteFusionCompByName(nm)
            r = it.ImportFusionComp(os.path.join(tmp, "n.comp"))
            if not r: raise RuntimeError("import")
            it.RenameFusionCompByName(it.GetFusionCompNameList()[0], "mv_" + mv["k"])
            done += 1
        except Exception as e:
            bad += 1; print("FAIL", trk, it.GetName(), e)
    print("track", trk, "done", done, "bad", bad, "%.0fs" % (time.time() - t0), flush=True)
resolve.GetProjectManager().SaveProject(); print("DONE", done, bad)
