# -*- coding: utf-8 -*-
"""دافنشي «عناصر أصلية»: كل عنوان Text+ حقيقي، وكل صورة/أيقونة/صوت كليب لحاله على مساره.
ما فيه ملف مدموج فوق الفيديو: المستخدم يفتح أي قطعة ويعدّل نصها ولونها ومكانها ومدتها بنفسه.

الاستخدام:
    python davinci_native.py plan.json out_dir
يكتب out_dir/native_01.py ... كلها ASCII فقط (العربي \\u) — اقرأ كل ملف ومرّره كما هو لأداة run_script بالترتيب.
(run_script العادي يكفي: ما يحتاج ملفات ولا os.)

plan.json:
{ "timeline": "اسم", "fps": 60, "width": 2160, "height": 3840, "total": 47.5,
  "video_tracks": ["الخلفية", "صور", "أيقونات 1", "أيقونات 2", "عناوين 1", "عناوين 2", "عناوين 3", "عناوين 4", "الكابشن"],
  "title_tracks": [5, 6, 7, 8], "caption_track": 9,
  "audio_tracks": ["الصوت", "مؤثرات 1", "مؤثرات 2"],
  "media": ["C:/work/assets/bg.mp4", "C:/work/voice.wav", ...],
  "audio": [{"file": "voice.wav", "track": 1, "s": 0}],
  "clips": [{"label": "صورة", "file": "naif.png", "track": 2, "s": 0, "e": 5.8, "cx": 1080, "cy": 2800, "zoom": 0.95, "fade": 8, "dynzoom": true}],
  "titles": [{"label": "أذكى", "text": "أذكى", "s": 7.9, "e": 10, "cx": 1080, "cy": 1700, "em": 1000,
              "color": [0.94, 0.91, 0.86], "font": "KOMission", "style": "Black", "pop": true}],
  "captions": [{"s": 0, "e": 1.9, "text": "...", "y": 2740}],
  "caption": {"font": "Tajawal", "style": "Bold", "em": 150, "color": [1, 1, 1], "line_spacing": 1.3} }
cx/cy بالبكسل على مقاس التايملاين (y لتحت). em = حجم الخط بالبكسل (Size = em / العرض).
"""
import json, os, sys

PRELUDE = r'''
import json
P = json.loads(%s)
FPS = P.get("fps", 60); TW = float(P.get("width", 2160)); TH = float(P.get("height", 3840))
def F(t): return int(round(t * FPS))
mp = project.GetMediaPool(); root = mp.GetRootFolder()
log = []
def find_tl(name):
    for i in range(project.GetTimelineCount()):
        t = project.GetTimelineByIndex(i + 1)
        if t.GetName() == name: return t
def textplus(it):
    return [v for v in it.GetFusionCompByIndex(1).GetToolList(False).values() if v.GetAttrs()["TOOLS_RegID"] == "TextPlus"][0]
def park(tl):
    # رأس التشغيل بعد نهاية الفيديو: الإدراج هناك ما يزحزح أي قطعة
    f = F(P["total"] + 15); s = f // FPS
    tl.SetCurrentTimecode("01:%%02d:%%02d:%%02d" %% (s // 60, s %% 60, f %% FPS))
_FONTS = None
def pick_font(font, style):
    # الخط غير مثبت بدافنشي؟ يرجع لخط عربي مثبت بدل ما يطلع النص فاضي
    global _FONTS
    if _FONTS is None:
        try: _FONTS = resolve.Fusion().FontManager.GetFontList() or {}
        except Exception: _FONTS = {}
    if not _FONTS or font in _FONTS: return font, style
    for f in ("Tajawal", "Cairo", "Arial"):
        if f in _FONTS:
            st = _FONTS[f]; return f, next((s for s in (style, "Black", "Bold", "Regular") if s in st), list(st)[0])
    return font, style
def new_title(tl, t0, trk, s, e, text, font, style, col, cx, cy, em, pop, label, spacing=None):
    park(tl)
    it = tl.InsertFusionTitleIntoTimeline("Text+")           # ينزل دائماً على V1 عند الرأس
    it.SetPosition({"trackIndex": trk, "startFrame": t0 + F(s)})   # ثم ينتقل لمساره ووقته
    d = F(e) - F(s); dur = it.GetDuration()
    if d < dur: it.SetRightOffset(dur - d)                   # العنوان ما يطول أكثر من مدة المولّد الافتراضية (5 ث)
    tp = textplus(it)
    font, style = pick_font(font, style)
    tp.SetInput("StyledText", text); tp.SetInput("Font", font); tp.SetInput("Style", style)
    tp.SetInput("Red1", col[0]); tp.SetInput("Green1", col[1]); tp.SetInput("Blue1", col[2])
    tp.SetInput("Center", {1: cx / TW, 2: 1.0 - cy / TH})
    if spacing: tp.SetInput("LineSpacing", spacing)
    S = em / TW
    if pop:                                                  # كي فريمات تتعدّل من صفحة فيوجن
        tp.AddModifier("Size", "BezierSpline")
        tp.SetInput("Size", S * 0.55, 0); tp.SetInput("Size", S * 1.1, 8); tp.SetInput("Size", S, 14)
    else:
        tp.SetInput("Size", S)
    it.SetFades({"FadeIn": 5, "FadeOut": 0}); it.SetName(label)
    return [trk, it.GetStart() - t0, it.GetDuration()]
'''

STEP_BASE = r'''
project.SetSetting("timelineResolutionWidth", str(int(TW))); project.SetSetting("timelineResolutionHeight", str(int(TH)))
project.SetSetting("timelineFrameRate", str(FPS)); project.SetSetting("timelineInputResMismatchBehavior", "centerCrop")
tl = find_tl(P["timeline"]) or mp.CreateEmptyTimeline(P["timeline"])
project.SetCurrentTimeline(tl); resolve.OpenPage("edit")
have = {c.GetName() for c in root.GetClipList()}
mp.ImportMedia([m for m in P["media"] if m.replace("\\", "/").split("/")[-1] not in have])
by = {c.GetName(): c for c in root.GetClipList()}
while tl.GetTrackCount("video") < len(P["video_tracks"]): tl.AddTrack("video")
while tl.GetTrackCount("audio") < len(P["audio_tracks"]): tl.AddTrack("audio", "stereo")
for i, n in enumerate(P["video_tracks"]): tl.SetTrackName("video", i + 1, n)
for i, n in enumerate(P["audio_tracks"]): tl.SetTrackName("audio", i + 1, n)
t0 = tl.GetStartFrame()
for a in P.get("audio", []):
    r = mp.AppendToTimeline([{"mediaPoolItem": by[a["file"]], "trackIndex": a["track"], "recordFrame": t0 + F(a["s"]), "mediaType": 2}])
    log.append(["audio", a["file"], bool(r and r[0])])
for c in P.get("clips", []):
    item = by[c["file"]]; d = F(c["e"]) - F(c["s"])
    r = mp.AppendToTimeline([{"mediaPoolItem": item, "startFrame": 0, "endFrame": d, "trackIndex": c["track"], "recordFrame": t0 + F(c["s"]), "mediaType": 1}])
    it = r[0]; dur = it.GetDuration()
    if dur != d: it.SetRightOffset(it.GetRightOffset() - (d - dur))   # الصور تنزل 5 ث دائماً، وهذا يضبط مدتها
    w, h = [float(x) for x in item.GetClipProperty("Resolution").split("x")]
    z = c.get("zoom", 1.0); it.SetProperty("ZoomX", z); it.SetProperty("ZoomY", z)
    it.SetProperty("Pan", (c.get("cx", TW / 2) - TW / 2) * TW / w)    # مع centerCrop: الإزاحة بالبكسل = Pan × عرض الكليب ÷ عرض التايملاين
    it.SetProperty("Tilt", -(c.get("cy", TH / 2) - TH / 2) * TH / h)
    if c.get("fade"): it.SetFades({"FadeIn": c["fade"], "FadeOut": 0})
    if c.get("dynzoom"): it.SetProperty("DynamicZoomEnabled", True)
    it.SetName(c.get("label", c["file"]))
    log.append([c["track"], it.GetStart() - t0, it.GetDuration()])
resolve.GetProjectManager().SaveProject()
result = log
'''

STEP_TITLES = r'''
tl = find_tl(P["timeline"]); project.SetCurrentTimeline(tl); t0 = tl.GetStartFrame()
TR = P["title_tracks"]
busy = {k: [(it.GetStart() - t0, it.GetEnd() - t0) for it in (tl.GetItemListInTrack("video", k) or [])] for k in TR}
for x in P["batch"]:
    fs, fe = F(x["s"]), F(x["e"]); trk = None
    for k in TR:                                             # أول مسار عناوين فاضي بهالوقت (التراكب يقص القطعة اللي تحته)
        if all(fe <= a or fs >= b for a, b in busy[k]): trk = k; break
    if trk is None: log.append([x["label"], "NO FREE TRACK"]); continue
    busy[trk].append((fs, fe))
    log.append(new_title(tl, t0, trk, x["s"], x["e"], x["text"], x.get("font", "Tajawal"), x.get("style", "Black"),
                         x.get("color", [1, 1, 1]), x.get("cx", TW / 2), x["cy"], x["em"], x.get("pop", True), x["label"]))
resolve.GetProjectManager().SaveProject()
result = log
'''

STEP_CAPS = r'''
tl = find_tl(P["timeline"]); project.SetCurrentTimeline(tl); t0 = tl.GetStartFrame()
C = P.get("caption", {})
for i, x in enumerate(P["batch"]):
    log.append(new_title(tl, t0, P["caption_track"], x["s"], x["e"], x["text"], C.get("font", "Tajawal"), C.get("style", "Bold"),
                         C.get("color", [1, 1, 1]), TW / 2, x["y"], C.get("em", 150), False, "cap %02d" % (P["first"] + i + 1), C.get("line_spacing", 1.3)))
resolve.GetProjectManager().SaveProject()
result = log
'''


def emit(path, plan, body):
    blob = json.dumps(json.dumps(plan, ensure_ascii=True))   # نص ASCII داخل نص: العربي يوصل سليم
    src = PRELUDE % blob + body
    src = "\n".join(l for l in src.split("\n") if not l.strip().startswith("#"))
    src = "\n".join(l.split("  #")[0].rstrip() if any(ord(ch) > 127 for ch in l) else l for l in src.split("\n"))   # التعليقات العربية ما تنرسل لدافنشي
    open(path, "w", encoding="ascii").write(src)


def main(plan_path, out_dir, per=12):
    plan = json.load(open(plan_path, encoding="utf-8")); os.makedirs(out_dir, exist_ok=True)
    for t in plan.get("titles", []) + plan.get("captions", []):
        if t["e"] - t["s"] > 5.0: sys.exit("عنوان أطول من 5 ثواني (قسّمه لقطعتين): %s" % t.get("label", t.get("text")))
    core = {k: v for k, v in plan.items() if k not in ("titles", "captions")}
    n = 1; emit(os.path.join(out_dir, "native_%02d.py" % n), core, STEP_BASE)
    light = {k: core[k] for k in ("timeline", "fps", "width", "height", "total", "title_tracks", "caption_track", "caption") if k in core}
    T = plan.get("titles", [])
    for i in range(0, len(T), per):
        n += 1; emit(os.path.join(out_dir, "native_%02d.py" % n), dict(light, batch=T[i:i + per]), STEP_TITLES)
    C = plan.get("captions", [])
    for i in range(0, len(C), per + 6):
        n += 1; emit(os.path.join(out_dir, "native_%02d.py" % n), dict(light, batch=C[i:i + per + 6], first=i), STEP_CAPS)
    print("كتبت %d سكربت في %s — مرّرها لـ run_script بالترتيب، وكل واحد يرجّع [المسار، البداية، المدة] لكل قطعة." % (n, out_dir))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
