# -*- coding: utf-8 -*-
"""بناء فيديو «فيبل 5.2» الطويل داخل دافنشي بعناصر أصلية (كل لقطة وعنوان وكابشن ومؤثر قطعة لحالها).
الاستخدام:
  python build_long.py prep                 يجهّز اللقطات (ffmpeg) واللوحات والكابشن والخطة build\\plan.json
  python build_long.py resolve <timeline> [limit_seconds]   يبني التايملاين عبر السكربت الخارجي
  python build_long.py stills <timeline> t1 t2 ...          يصدّر صوراً للمراجعة build\\stills
"""
import json, os, sys, subprocess, re, difflib
NAME = os.environ.get("NV_NAME", "اسمك")   # اسم صاحب الفيديو على الشاشة
R = os.environ.get("NV_PROJECT") or os.path.expanduser(r"~\nv_long");   # مجلد مشروعك: عدّله أو عيّن NV_PROJECT
B = R + r"\build"; SH = B + r"\shots"; AS = B + r"\assets"
FPS = 30; TW, TH = 3840, 2160; TOTAL = 462.64; PROJECT = "Fable 5.2 Long"
def F(t): return int(round(t * FPS))
CREAM = [0.953, 0.929, 0.886]; ORANGE = [0.851, 0.467, 0.341]; WHITE = [1, 1, 1]; GRAY = [0.55, 0.55, 0.55]
RED = [0.93, 0.36, 0.30]; GREEN = [0.45, 0.82, 0.52]; DARK = [0.078, 0.078, 0.078]
C, O, W, G, RD, GR, DK = CREAM, ORANGE, WHITE, GRAY, RED, GREEN, DARK

SRC = {
 "GD": (R + r"\tests\davinci\media\game_day.mp4", "full"), "GS": (R + r"\tests\davinci\media\game_sunset.mp4", "full"),
 "MENU": (R + r"\rec\play_menu.mkv", "full"), "RACE": (R + r"\rec\t2_compare_fix.mkv", "screen"),
 "BUILD": (R + r"\rec\t456_build_fix.mkv", "screen"), "GB16": (R + r"\assets\clips\game_build_x16.mp4", "screen"),
 "T4": (R + r"\assets\t4_window.png", "still"), "SITE": (R + r"\rec\b_site.mkv", "screen"), "APPF": (R + r"\rec\b_app.mkv", "screen"),
 "SC_O": (R + r"\rec\b_scene_opus55.mkv", "scene"), "SC_52": (R + r"\rec\b_scene_fable52.mkv", "scene"),
 "FILM": (R + r"\tests\motion\out\film.mp4", "full"), "T7": (R + r"\rec\t7_replay_fix.mkv", "screen"),
 "PROMO": (R + r"\tests\davinci\out\promo.mp4", "full"), "T8": (R + r"\rec\t8_replay_fix.mkv", "screen"), "BG": (AS + r"\bg.png", "still"),
}
def Z(zs, ze, cx, cy, z): return {"zs": zs, "ze": ze, "cx": cx, "cy": cy, "z": z}
# ---------------- V1: اللقطات (بداية، مصدر، بداية المصدر، السرعة، زوم) — كل لقطة تمتد لبداية اللي بعدها
V = [
 (0.0, "GD", 21, 1, None), (3.5, "BG", 0, 1, None), (10.9, "RACE", 60, 4, None), (15.6, "GD", 33, 1, None), (16.2, "SITE", 3.5, 1, None),
 (17.8, "APPF", 3.0, 1, None), (19.1, "FILM", 4.2, 1, None), (20.0, "T7", 6, 1, None), (21.7, "RACE", 200, 2, None), (25.4, "GS", 3, 1, None),
 (32.0, "GB16", 5, 1, None),
 (77.7, "RACE", 30, 2, None), (91.8, "RACE", 60, 6, None), (120.2, "BG", 0, 1, None), (150.6, "RACE", 340, 1, None),
 (151.6, "SC_O", 3, 1, None), (153.8, "SC_52", 3, 1, None), (157.7, "RACE", 222, 1, Z(158.4, 165.2, .836, .30, 2.6)),
 (165.4, "RACE", 180, 1, Z(165.4, 999, .164, .30, 2.6)), (167.7, "BG", 0, 1, None),
 (178.2, "GB16", 3, 0.25, Z(179.2, 190.6, .5, .11, 2.6)), (191.0, "GB16", 10, 2.2, None),
 (198.3, "MENU", 1.0, 0.8, Z(200.0, 202.4, .80, .60, 1.7)), (202.8, "GD", 1, 1, Z(208.4, 213.2, .95, .05, 2.2)),
 (213.6, "GD", 11.8, 1, Z(213.9, 216.8, .05, .05, 2.2)), (217.2, "GD", 38, 1, None), (221.0, "GS", 0.5, 1, Z(223.4, 226.3, .5, .96, 2.2)),
 (226.8, "GD", 15, 1, None), (227.5, "GD", 50, 1, None), (228.3, "GS", 14, 1, None), (230.6, "GS", 8, 1, None),
 (241.8, "BUILD", 46, 1, Z(243.0, 249.6, .164, .28, 2.6)), (250.0, "SITE", 0.3, 1, None),
 (259.2, "T4", 0, 1, Z(262.0, 272.2, .5, .15, 3.0)), (272.6, "T4", 0, 1, Z(274.0, 280.0, .5, .55, 2.6)),
 (280.4, "SITE", 12.8, 1, Z(281.2, 999, .86, .03, 2.6)),
 (284.6, "BUILD", 100, 1, Z(285.6, 999, .5, .28, 2.6)), (289.6, "BG", 0, 1, None),
 (316.0, "BUILD", 150, 1, Z(317.0, 327.5, .836, .28, 2.6)), (327.9, "FILM", 0, 1.44, None),
 (338.5, "T7", 0, 1, None), (345.0, "T7", 1, 1, Z(345.3, 352.7, .164, .13, 2.6)), (353.1, "T7", 2, 1, Z(355.0, 360.5, .47, .12, 2.4)),
 (360.9, "T7", 6, 2.5, Z(361.5, 371.0, .66, .62, 1.7)), (371.4, "PROMO", 0, 1.85, None), (376.1, "T7", 0, 1, None),
 (392.5, "PROMO", 8.7, 1.06, None),
 (403.3, "T8", 2, 1, Z(404.3, 413.6, .5, .30, 2.4)), (414.0, "BG", 0, 1, None),
 (428.6, "RACE", 300, 2, None), (440.6, "GD", 44, 1, None), (448.9, "GB16", 40, 1, None), (459.2, "BG", 0, 1, None),
]
# ---------------- V2: إطار الجوال (فصل التطبيق): بداية، نهاية، بداية المصدر، السرعة (0 = تجميد)
PHONE = {"crop": "crop=1400:1958:1220:130", "w": 1340, "h": 1874, "cx": 2850, "cy": 1030}
INSET = [(289.6, 298.87, 2.4, 1.3), (298.87, 309.9, 14.2, 0), (309.9, 313.75, 10.6, 1), (313.75, 316.0, 14.2, 0)]
# ---------------- V3: تعتيم (بداية، نهاية، نسبة)
DIM = [(10.9, 15.6, 55), (25.4, 32.0, 62), (32.0, 77.7, 78), (91.8, 120.2, 64), (150.6, 151.6, 60), (191.0, 198.3, 45), (230.6, 241.8, 68),
       (376.1, 392.5, 74), (428.6, 459.2, 70)]
PANELS = []   # (s, e, file, cx, cy, label, fade)
TITLES = []   # dict
SFX = []      # (t, name)
def T(s, e, text, cy, em, color=C, cx=1920, font=None, pop=True, label=None):
    plain = re.fullmatch(r"[\u0621-\u064A\u064B-\u0652 0-9%]+", text) is not None
    if font is None: font = "K" if plain else "T"
    TITLES.append({"s": s, "e": e, "text": text, "cy": cy, "em": em, "color": color, "cx": cx, "font": font, "pop": pop, "label": label or text[:24]})
    if pop and em >= 520: SFX.append((s, "pop"))
def bumper(s, title, sub=None):
    PANELS.append((s, s + 2.4, "band.png", 1920, 1080, "شريط الفصل", 4)); SFX.append((s, "whoosh"))
    T(s + 0.1, s + 2.4, title, 1150 if sub else 1080, 620, C)
    if sub: T(s + 0.1, s + 2.4, sub, 880, 200, O, font="TB", pop=False)
def subscribe(s):
    PANELS.append((s, s + 3.6, "pill.png", 560, 1700, "زر اشترك", 5)); T(s, s + 3.6, "اشترك بالقناة", 1700, 120, DK, cx=560, font="T", label="نص اشترك"); SFX.append((s, "pop"))

# ===== الهوك
T(0.0, 1.4, "جملة وحدة", 700, 760, C); T(1.4, 2.4, "20 دقيقة", 700, 900, O); T(2.4, 3.5, "لعبة كاملة", 700, 760, C)
T(3.6, 5.8, "Fable 5.2", 1000, 620, O)
T(5.9, 9.0, "الشركة اللي سوّته تقول", 760, 330, C); T(9.0, 10.9, "ابدأ بأوبس", 1180, 860, O); T(10.1, 10.9, "مو فيه", 1650, 400, C)
T(12.6, 15.6, "7 تجارب حقيقية", 980, 800, O); T(14.4, 15.6, "والشاشة مسجلة", 1500, 360, C)
T(15.6, 16.2, "لعبة", 1600, 660, O); T(16.2, 17.8, "موقع على النت", 1600, 600, O); T(17.8, 19.1, "تطبيق جوال", 1600, 600, O)
T(19.1, 20.0, "فيلم موشن", 1600, 600, O); T(20.0, 21.7, "مونتاج بدافنشي", 1600, 600, O)
T(22.9, 25.4, "Opus 5.5", 330, 170, W, cx=630); T(23.3, 25.4, "Fable 5.1", 330, 170, W); T(21.9, 25.4, "Fable 5.2", 330, 170, O, cx=3210)
T(24.3, 25.4, "5 تحديات", 1150, 800, O)
T(25.4, 28.3, "معك", 620, 330, O, pop=False); T(25.9, 28.3, NAME, 1020, 760, C)
T(28.5, 31.9, "تستخدمه", 820, 660, C); T(29.4, 31.9, "ولا أوبس يكفيك", 1300, 660, O)
# ===== 1) وش الجديد
bumper(32.0, "وش الجديد")
T(35.5, 38.9, "نزل", 560, 330, C, pop=False); T(35.5, 38.9, "9 نوفمبر", 1050, 950, O)
T(39.0, 41.9, "أسرع", 640, 500, C); T(40.6, 41.9, "حتى 30%", 1220, 1050, O)
T(42.0, 47.8, "أرخص", 480, 500, C); T(44.1, 47.8, "$10 · $50", 900, 300, G); T(45.3, 47.8, "$8 · $40", 1330, 560, O); T(46.7, 47.8, "لكل مليون توكن", 1740, 260, C, pop=False)
T(47.9, 53.8, "حجب أقل", 600, 500, C); T(49.8, 53.8, "55%", 1180, 1250, O); T(51.5, 53.8, "ما يوقفك على طلبات عادية", 1740, 260, C, pop=False)
T(53.9, 57.2, "Claude Code", 700, 300, C); T(56.0, 57.2, "سياق مليون توكن", 1200, 660, O)
T(57.3, 61.1, "5 مستويات جهد", 760, 660, O); T(58.2, 61.1, "Low · Medium · High · Xhigh · Max", 1300, 150, C, pop=False); T(59.3, 61.1, "الافتراضي: Medium", 1600, 170, O)
T(61.2, 63.5, "انتبه لنقطتين", 1050, 660, O)
T(63.6, 66.8, "أرقام الشركة نفسها", 900, 600, C); T(65.5, 66.8, "مو اختبارات مستقلة", 1400, 420, O)
T(66.9, 70.4, "لو اشتراكك برو", 760, 500, C); T(70.5, 73.8, "لين 16 نوفمبر", 1220, 860, O); T(72.2, 73.8, "وبنص حدك الأسبوعي", 1700, 320, C, pop=False)
T(73.9, 75.9, "ما راح أصدق الأرقام", 1000, 600, C); T(76.0, 77.6, "بجربها قدامك", 1080, 860, O)
# ===== 2) السباق
bumper(77.7, "السباق", "التجربة 1 من 7")
T(82.5, 87.4, "Opus 5.5", 330, 170, W, cx=630); T(85.0, 89.9, "Fable 5.1", 330, 170, W); T(86.5, 91.4, "Fable 5.2", 330, 170, O, cx=3210)
T(88.3, 91.7, "نفس الورقة · نفس اللحظة · نفس الجهد", 1750, 170, C, font="TB", pop=False)
for i, (s, e, name) in enumerate([(93.6, 100.9, "كود"), (101.0, 107.9, "كتابة"), (108.0, 113.6, "تحليل"), (113.7, 114.7, "لغز منطق"), (114.8, 120.1, "تصميم")]):
    T(s, e, "%d / 5" % (i + 1), 520, 170, O, pop=False); T(s, e, name, 980, 950, C)
T(95.0, 100.9, "تحويل الرقم المكتوب بالعربي إلى رقم", 1480, 280, C, pop=False); T(98.2, 100.9, "60 حالة مخفية", 1760, 360, O)
T(103.1, 107.9, "5 جمل · كل جملة 7 كلمات", 1480, 200, C, font="TB", pop=False); T(106.2, 107.9, "وأول حروفها تكوّن كلمة", 1760, 300, O)
T(108.9, 113.6, "ملف فيه 320 فيديو", 1480, 320, C, pop=False); T(111.0, 113.6, "وفيديو شاذ واحد", 1760, 360, O)
T(116.4, 120.1, "صقر يطير فوق الكثبان وقت الغروب", 1480, 300, C, pop=False); T(119.1, 120.1, "بملف واحد", 1760, 360, O)
T(120.2, 123.0, "النتيجة", 1000, 950, O)
T(123.1, 131.3, "Opus 5.5          Fable 5.1          Fable 5.2", 420, 150, O, cx=1500, font="TB", pop=False)
for (s, y, val, name) in [(125.4, 760, "60/60", "كود"), (127.2, 1050, "4/4", "كتابة"), (128.6, 1340, "4/4", "تحليل"), (130.1, 1630, "5/5", "لغز")]:
    sp = " " * (22 if len(val) == 5 else 26)
    T(s, 131.3, val + sp + val + sp + val, y, 210, W, cx=1500, font="T", label="نتيجة " + name); T(123.1, 131.3, name, y, 330, C, cx=3300, pop=False); SFX.append((s, "tick"))
T(131.4, 132.8, "تعادل", 1050, 1500, O); SFX.append((131.4, "hit"))
T(132.8, 134.2, "الفرق في مكانين", 1050, 660, C); T(134.3, 135.5, "1 الوقت", 1050, 860, O)
for (s, y, name, tm, w, png, col) in [(135.6, 700, "Opus 5.5", "2:41", 1021, "bar_a.png", W), (138.8, 1100, "Fable 5.2", "3:26", 1306, "bar_b.png", O), (141.6, 1500, "Fable 5.1", "5:47", 2200, "bar_c.png", G)]:
    PANELS.append((s, 150.5, png, 2750 - w / 2, y, "عمود " + name, 5)); SFX.append((s, "tick"))
    T(s, 150.5, name, y, 190, col, cx=3250, pop=False); T(s, 150.5, tm, y, 240, col, cx=2750 - w - 260, label="وقت " + name)
T(146.7, 148.0, "أسرع من القديم بحوالي 40%", 1790, 330, O); T(148.1, 150.5, "بس أوبس أسرع من الاثنين", 1790, 330, C)
T(150.6, 151.6, "2 التفاصيل", 1050, 860, O)
T(151.6, 153.8, "Opus 5.5", 260, 200, W, cx=600); T(153.8, 157.7, "Fable 5.2", 260, 200, O, cx=600)
T(155.4, 157.7, "ريش", 1750, 420, C, cx=3100); T(155.9, 157.7, "غيوم", 1750, 420, C); T(156.6, 157.7, "كثبان بظلال", 1750, 420, C, cx=800)
T(160.3, 165.3, "جرّب كوده على كل الأعداد", 1480, 330, C); T(162.2, 165.3, "0 → 999,999", 1760, 300, O)
T(165.9, 167.6, "أوبس اكتفى بـ 24 حالة", 1700, 300, C, font="TB")
T(167.8, 169.0, "الخلاصة الصادقة", 1000, 660, O); T(169.1, 173.7, "للمهام الصغيرة اليومية", 760, 500, C); T(170.7, 173.7, "أوبس يكفيك وأسرع", 1280, 860, O)
T(173.8, 175.1, "طيب وين يبان فيبل", 1000, 660, C); T(175.2, 178.1, "في الشغل الكبير", 1050, 950, O)
subscribe(100.0)
# ===== 3) اللعبة
bumper(178.2, "لعبة من جملة وحدة", "التجربة 2 من 7")
T(191.8, 196.4, "20 دقيقة لحاله", 900, 800, O); T(193.2, 196.4, "يكتب", 1500, 400, C, cx=2900); T(194.1, 196.4, "يجرّب", 1500, 400, C); T(194.7, 196.4, "يصلّح", 1500, 400, C, cx=940)
T(196.5, 198.2, "وما سألني ولا سؤال", 1080, 660, C)
T(206.6, 208.5, "يمين ويسار بالأسهم", 1740, 360, C); T(209.0, 213.4, "كل تمرة تزيد نقاطك", 1740, 360, C); T(214.2, 217.0, "3 قلوب", 1740, 500, O)
T(218.8, 220.9, "مرحلة أصعب وأسرع", 1740, 420, C); T(221.6, 223.3, "مرحلة الغروب", 600, 600, O); T(224.1, 226.7, "اللعبة تلعب نفسها", 600, 500, C)
T(226.8, 227.5, "الرسم", 1650, 660, C); T(227.5, 228.3, "الأصوات", 1650, 660, C); T(228.3, 229.1, "المراحل", 1650, 660, C); T(229.1, 230.5, "من جملة وحدة", 1650, 660, O)
T(231.1, 234.2, "خلني أكون صريح معك", 1000, 600, C); T(234.3, 239.1, "70%", 950, 1500, O); T(235.2, 239.1, "من حد الخمس ساعات في اشتراك برو", 1720, 320, C, pop=False)
T(239.2, 241.7, "يحرق الحد حرق", 1050, 860, O); SFX.append((234.3, "hit"))
subscribe(207.0)
# ===== 4) الموقع
bumper(241.8, "موقع على النت", "التجربة 3 من 7")
T(251.1, 253.6, "أقل من 4 دقايق", 1740, 500, O)
T(259.5, 261.9, "وقت الرفع", 1000, 800, O)
T(264.2, 267.3, "الرابط ما يفتح", 1700, 600, O); T(267.4, 272.3, "ما قال تمام وهو مو تمام", 1700, 480, C)
T(275.4, 277.0, "نظام الحماية وقّفه", 1700, 600, O); T(277.1, 280.3, "يبي موافقتك أنت", 1700, 600, C)
T(281.7, 284.5, "nalahmedy-site.vercel.app", 1300, 230, O); T(282.1, 284.5, "شغّال الآن", 1700, 600, C)
# ===== 5) التطبيق
bumper(284.6, "تطبيق جوال", "التجربة 4 من 7")
L = 1250
T(289.7, 295.0, "قائمة تصوير", 560, 700, O, cx=L)
T(289.9, 291.3, "تكتب لقطاتك", 1050, 420, C, cx=L); T(291.4, 292.9, "تعلّم على اللي صوّرته", 1050, 420, C, cx=L); T(293.0, 295.0, "وتشوف نسبة الإنجاز", 1050, 420, C, cx=L)
T(297.0, 301.3, "تطبيق ويب", 700, 760, O, cx=L); T(298.4, 301.3, "ينثبّت على شاشة الجوال", 1150, 360, C, cx=L, pop=False); T(300.2, 301.3, "ويشتغل بدون نت", 1500, 360, C, cx=L, pop=False)
T(301.4, 307.4, "مو من المتجر", 760, 660, RD, cx=L); T(303.3, 307.4, "المتجر يبي أدوات أندرويد أو آيفون", 1200, 270, C, cx=L, pop=False)
T(307.5, 310.5, "يفتح مثل أي تطبيق", 900, 480, C, cx=L); T(310.6, 313.7, "وقائمتك محفوظة", 900, 600, O, cx=L); T(313.8, 315.9, "أقل من 4 دقايق", 900, 600, O, cx=L)
for ev in (4.83, 6.33, 7.66, 9.17): SFX.append((289.6 + (ev - 2.4) / 1.3, "click"))
# ===== 6) الفيلم
bumper(316.0, "فيلم موشن بالكود", "التجربة 5 من 7")
T(321.5, 324.6, "ما فتح برنامج مونتاج", 1650, 420, C); T(324.7, 327.8, "كتب كود", 1650, 760, O)
# ===== 7) دافنشي
bumper(338.5, "مونتاج بدافنشي", "التجربة 6 من 7")
T(342.7, 344.9, "Fable 5.2 + DaVinci Resolve", 1750, 230, O)
T(347.1, 352.9, "برومو 20 ثانية", 1700, 660, O)
T(355.2, 357.0, "مشروع جديد", 1700, 500, C); T(357.1, 360.8, "يختار اللقطات من صور مصغرة", 1700, 340, C)
T(361.6, 365.3, "8 لقطات", 330, 660, O); T(365.9, 367.5, "زوم", 330, 660, O); T(367.6, 371.3, "4 عناوين قابلة للتعديل", 330, 480, O)
T(374.4, 376.0, "أقل من 4 دقايق", 1740, 500, O)
T(378.1, 380.8, "العنوان العربي طلع مخربط", 800, 480, RD); T(380.9, 382.2, "فانتبه وصلّحه", 1300, 600, GR)
T(382.3, 385.0, "نص راكب على نص", 800, 480, RD); T(385.1, 386.8, "عدّله وصدّر من جديد", 1300, 480, GR)
T(386.9, 388.8, "وفي تقريره كتب بصراحة", 700, 340, C, pop=False); T(388.9, 392.4, "ما شفت الفيديو وهو يتحرك", 1150, 600, O)
T(393.2, 397.7, "برومو بسيط", 250, 480, C); T(397.8, 399.0, "مو مونتاج محترف", 250, 480, RD); T(399.1, 403.2, "تايملاين جاهز تكمّل عليه", 250, 480, O)
subscribe(362.0)
# ===== 8) الهوك
bumper(403.3, "الهوك", "التجربة 7 من 7")
T(408.5, 410.5, "10 هوكات", 1700, 660, O); T(411.3, 413.9, "قيّم كل واحد من 10", 1700, 420, C)
T(415.0, 420.5, "جملة وحدة وبعد عشرين دقيقة", 760, 420, C); T(417.8, 420.5, "طلعت لي هاللعبة", 1150, 600, C); T(419.0, 420.5, "9.5 / 10", 1650, 420, O); SFX.append((419.0, "chime"))
T(420.6, 424.2, "الجملة اللي خلتك تكمل", 800, 500, C); T(423.3, 424.2, "هو اللي كتبها", 1250, 660, O)
T(424.3, 428.5, "والسكربت كتبه فيبل", 850, 600, C); T(427.1, 428.5, "وأنا راجعته", 1300, 660, O)
# ===== الخلاصة
T(428.9, 432.4, "تستخدمه ولا أوبس يكفيك", 1050, 660, C)
T(432.5, 437.4, "مهام صغيرة وسريعة", 600, 500, C); T(434.7, 437.4, "سؤال · كود قصير · تحليل ملف", 1050, 200, C, font="TB", pop=False); T(437.5, 440.5, "أوبس يكفيك وأسرع", 1500, 800, O)
T(440.6, 447.0, "شغل كبير يشتغل لحاله", 600, 500, C); T(443.9, 447.0, "لعبة · مشروع كامل · تدقيق", 1050, 200, C, font="TB", pop=False); T(447.1, 448.8, "هنا فيبل يستاهل", 1500, 800, O)
T(448.9, 453.2, "لا تشغّله على أعلى جهد إلا لما تحتاج", 800, 360, C); T(453.3, 454.7, "جرّب المتوسط أول", 1300, 800, O)
T(454.8, 459.1, "تبي تجربة ثانية", 850, 600, C); T(457.9, 459.1, "اكتبها في التعليقات", 1350, 660, O)
T(459.3, 462.6, "تابعني للمزيد من الشروحات", 880, 560, C); PANELS.append((459.9, 462.6, "button.png", 1920, 1420, "زر متابعة", 5))
T(459.9, 462.6, "+ متابعة", 1420, 190, DK, font="T", label="نص متابعة"); SFX.append((459.3, "chime"))
for (s, src, ss, sp, z) in V:
    if z and z["zs"] - 0.5 > s: SFX.append((z["zs"] - 0.5, "whoosh_tiny"))

# =================================================================== prep
def run(cmd): subprocess.run(cmd, check=True)
def ff(args): run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"] + args)
def scene_bbox(path):
    from PIL import Image
    tmp = B + r"\_bbox.png"; ff(["-ss", "7", "-i", path, "-frames:v", "1", tmp]); im = Image.open(tmp).convert("RGB"); px = im.load()
    bg = px[120, 600]; diff = lambda p: max(abs(p[i] - bg[i]) for i in range(3)) > 14
    y = 1100; xs = [x for x in range(0, 3840, 2) if diff(px[x, y])]; x0, x1 = min(xs), max(xs)
    xm = (x0 + x1) // 2; ys = [yy for yy in range(150, 2080, 2) if diff(px[xm, yy])]; y0, y1 = min(ys), max(ys)
    w = (x1 - x0) - 8; h = int(w * 9 / 16); cyy = (y0 + y1) // 2
    return "crop=%d:%d:%d:%d" % (w // 2 * 2, h // 2 * 2, x0 + 4, cyy - h // 2)
def make_assets():
    from PIL import Image, ImageDraw, ImageFilter
    os.makedirs(AS, exist_ok=True)
    bg = Image.new("RGB", (TW, TH), (20, 20, 20)); glow = Image.new("RGB", (TW, TH), (20, 20, 20)); d = ImageDraw.Draw(glow)
    d.ellipse((2300, -900, 4700, 1100), fill=(92, 46, 30)); d.ellipse((-900, 1400, 1300, 3100), fill=(52, 30, 22))
    bg = Image.blend(bg, glow.filter(ImageFilter.GaussianBlur(420)), 0.9); bg.save(AS + r"\bg.png")
    Image.new("RGBA", (TW, TH), (0, 0, 0, 255)).save(AS + r"\black.png")
    band = Image.new("RGBA", (TW, 640), (16, 16, 16, 225)); d = ImageDraw.Draw(band); d.rectangle((0, 0, TW, 8), fill=(217, 119, 87, 255)); d.rectangle((0, 632, TW, 640), fill=(217, 119, 87, 255)); band.save(AS + r"\band.png")
    def rr(name, w, h, col, rad):
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), rad, fill=col); im.save(AS + "\\" + name)
    rr("pill.png", 760, 200, (217, 119, 87, 255), 100); rr("button.png", 820, 240, (217, 119, 87, 255), 120)
    rr("bar_a.png", 1021, 150, (243, 237, 226, 255), 40); rr("bar_b.png", 1306, 150, (217, 119, 87, 255), 40); rr("bar_c.png", 2200, 150, (110, 104, 96, 255), 40)
def make_sfx():
    S = os.environ.get("NV_SFX") or R + r"\sfx_src"; os.makedirs(B + r"\sfx", exist_ok=True)
    for n, vol in [("pop", 0.35), ("whoosh", 0.45), ("whoosh_tiny", 0.45), ("click", 0.55), ("tick", 0.4), ("chime", 0.32), ("hit", 0.45)]:
        ff(["-i", S + "\\%s.wav" % n, "-af", "volume=%s" % vol, "-ar", "48000", B + r"\sfx\%s.wav" % n])
def cut(src, kind, ss, speed, n, out, crop=None, size=(TW, TH)):
    path = SRC[src][0] if src in SRC else src
    vf = []
    if kind == "screen": vf.append("crop=3712:2088:64:0")
    if crop: vf.append(crop)
    if kind == "still":
        ff(["-loop", "1", "-framerate", "30", "-i", path, "-vf", "scale=%d:%d:flags=lanczos,format=yuv420p" % size, "-frames:v", str(n), "-c:v", "h264_nvenc", "-preset", "p4", "-rc", "vbr", "-cq", "18", "-b:v", "0", "-g", "15", out]); return
    dur = n / FPS
    if speed == 0: vf += ["tpad=stop_mode=clone:stop_duration=%d" % (dur + 5)]; t_in = 0.1
    else: vf += ["setpts=(PTS-STARTPTS)/%s" % speed, "tpad=stop_mode=clone:stop_duration=20"]; t_in = dur * speed + 0.5
    vf += ["fps=30", "scale=%d:%d:flags=lanczos" % size, "format=yuv420p"]
    ff(["-ss", str(ss), "-t", "%.3f" % t_in, "-i", path, "-vf", ",".join(vf), "-an", "-frames:v", str(n), "-c:v", "h264_nvenc", "-preset", "p4", "-rc", "vbr", "-cq", "19", "-b:v", "0", "-g", "15", out])
def norm(w):
    w = re.sub(r"[\u064B-\u0652\u0640]", "", w); w = re.sub(r"[^\w]", "", w)
    return w.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ى", "ي").replace("ة", "ه")
def captions():
    txt = open(R + r"\scripts\voice_text.md", encoding="utf-8").read(); words = json.load(open(R + r"\voice\words_all.json", encoding="utf-8"))
    ch = json.load(open(R + r"\voice\chapters.json", encoding="utf-8")); caps = []
    parts = re.split(r"^### (\d\d) .*$", txt, flags=re.M)
    for k in range(1, len(parts), 2):
        seg = int(parts[k]); body = parts[k + 1].replace("Claude Code", "كلود كود"); tok = body.split()
        ww = [w for w in words if w[3] == seg]; a = [norm(t) for t in tok]; b = [norm(w[0]) for w in ww]
        tm = [None] * len(tok)
        for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
            for j in range(blk.size): tm[blk.a + j] = ww[blk.b + j][1]
        known = [(i, t) for i, t in enumerate(tm) if t is not None]; known = [(-1, ch[seg]["start"])] + known + [(len(tok), ch[seg]["end"])]
        for (i0, t0), (i1, t1) in zip(known, known[1:]):
            for i in range(i0 + 1, i1): tm[i] = t0 + (t1 - t0) * (i - i0) / (i1 - i0)
        line = []; lines = []
        for i, w in enumerate(tok):
            line.append(i); s = " ".join(tok[j] for j in line); endp = w.rstrip("»")[-1:] in ".؟:،…!"
            nxt_end = i + 1 < len(tok) and tok[i + 1].rstrip("»")[-1:] in ".؟:،…!"
            if (endp and len(line) >= 2) or (len(s) >= 24 and not nxt_end) or len(s) >= 34 or (endp and w[-1] in ".؟"):
                lines.append(line); line = []
        if line: lines.append(line)
        for li, ln in enumerate(lines):
            s = max(0, tm[ln[0]] - 0.08); e = (tm[lines[li + 1][0]] - 0.08) if li + 1 < len(lines) else ch[seg]["end"] + 0.15
            text = " ".join(tok[j] for j in ln).rstrip("،.:").replace("«", "").replace("»", "")
            caps.append({"s": round(s, 2), "e": round(min(e, s + 4.9), 2), "text": text})
    return caps
def prep():
    os.makedirs(SH, exist_ok=True); make_assets(); make_sfx()
    plan = {"v1": [], "v2": [], "dim": DIM, "panels": [], "titles": TITLES, "sfx": sorted(SFX), "caps": captions()}
    crops = {k: scene_bbox(SRC[k][0]) for k in ("SC_O", "SC_52")}; print("scene crops", crops, flush=True)
    for i, (s, src, ss, sp, z) in enumerate(V):
        e = V[i + 1][0] if i + 1 < len(V) else TOTAL; n = F(e) - F(s); out = SH + r"\v%03d_%s.mp4" % (i, src); kind = SRC[src][1]
        cut(src, "full" if kind == "scene" else kind, ss, sp, n, out, crop=crops.get(src))
        plan["v1"].append({"file": out, "s": s, "n": n, "zoom": z, "label": "%s %d" % (src, i)}); print("shot", i, src, n, flush=True)
    for i, (s, e, ss, sp) in enumerate(INSET):
        n = F(e) - F(s); out = SH + r"\phone%d.mp4" % i
        cut(SRC["APPF"][0], "full", ss, sp, n, out, crop=PHONE["crop"], size=(PHONE["w"], PHONE["h"]))
        plan["v2"].append({"file": out, "s": s, "n": n, "cx": PHONE["cx"], "cy": PHONE["cy"], "label": "جوال %d" % i})
    for (s, e, f, cx, cy, label, fade) in PANELS: plan["panels"].append({"file": AS + "\\" + f, "s": s, "e": e, "cx": cx, "cy": cy, "label": label, "fade": fade})
    json.dump(plan, open(B + r"\plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("titles", len(TITLES), "caps", len(plan["caps"]), "sfx", len(SFX), "panels", len(PANELS))
    open(B + r"\caps.txt", "w", encoding="utf-8").write("\n".join("%7.2f %7.2f  %s" % (c["s"], c["e"], c["text"]) for c in plan["caps"]))

# =================================================================== resolve
def connect():
    os.environ.setdefault("RESOLVE_SCRIPT_API", r"C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting")
    os.environ.setdefault("RESOLVE_SCRIPT_LIB", r"C:\Program Files\Blackmagic Design\DaVinci Resolve\fusionscript.dll")
    sys.path.append(os.environ["RESOLVE_SCRIPT_API"] + r"\Modules")
    import DaVinciResolveScript as dvr
    return dvr.scriptapp("Resolve")
NV = 17; PT = [4, 5, 6]; TT = list(range(7, 17)); CAPT = 17
VNAMES = ["اللقطات", "الجوال", "تعتيم", "لوحات 1", "لوحات 2", "لوحات 3"] + ["عناوين %d" % i for i in range(1, 11)] + ["الكابشن"]
FONTS = {"K": ("KOMission", "Black"), "T": ("Tajawal", "Black"), "TB": ("Tajawal", "Bold")}
def tc(f): s = f // FPS; return "01:%02d:%02d:%02d" % (s // 60, s % 60, f % FPS)
def find_tl(project, name):
    for i in range(project.GetTimelineCount()):
        t = project.GetTimelineByIndex(i + 1)
        if t.GetName() == name: return t
def zoom_keys(n, s, z):
    Zm = z["z"]; a0 = F(z["zs"] - 0.5) - F(s); a1 = F(z["zs"]) - F(s); b0 = F(z["ze"]) - F(s); b1 = b0 + F(0.45); k = {}
    def ramp(f0, f1, v0, v1):
        m = max(1, f1 - f0)
        for i in list(range(0, m, 2)) + [m]:
            u = i / m; u = u * u * (3 - 2 * u); k[f0 + i] = v0 + (v1 - v0) * u
    if a1 <= 1: k[0] = Zm
    else: k[0] = 1.0; ramp(max(0, a0), a1, 1.0, Zm)
    if b0 >= n - 2: k[n - 1] = Zm
    else: k[b0] = Zm; ramp(b0, min(n - 1, b1), Zm, 1.0); k[n - 1] = 1.0
    return sorted(k.items())
def pivot(c, Zm): a = min(max(c - 0.5 / Zm, 0.0), 1 - 1 / Zm); return a / (1 - 1 / Zm)
def add_zoom(it, x, z):
    # بدون comp.Lock(): القفل يمنع دافنشي من ملاحظة التعديل فيبقى الكليب بلا زوم
    comp = it.AddFusionComp(); mi = comp.FindTool("MediaIn1"); mo = comp.FindTool("MediaOut1")
    xf = comp.AddTool("Transform"); xf.Input = mi.Output; mo.Input = xf.Output
    xf.SetInput("Pivot", {1: pivot(z["cx"], z["z"]), 2: 1 - pivot(z["cy"], z["z"]), 3: 0}); xf.AddModifier("Size", "BezierSpline")
    for f, v in zoom_keys(x["n"], x["s"], z): xf.SetInput("Size", v, f)
    return comp
def fix_zooms(tlname):
    resolve = connect(); project = resolve.GetProjectManager().GetCurrentProject(); tl = find_tl(project, tlname); project.SetCurrentTimeline(tl)
    P = json.load(open(B + r"\plan.json", encoding="utf-8")); zz = {x["label"]: x for x in P["v1"] if x["zoom"]}
    for it in tl.GetItemListInTrack("video", 1):
        x = zz.get(it.GetName())
        if not x: continue
        old = it.GetFusionCompNameList() or []; c = add_zoom(it, x, x["zoom"]); new = [n for n in it.GetFusionCompNameList() if n not in old]
        dels = [it.DeleteFusionCompByName(n) for n in old]
        print(it.GetName(), "old", old, "new", new, "deleted", dels, "now", it.GetFusionCompNameList(), flush=True)
    resolve.GetProjectManager().SaveProject()
def build(tlname, limit=None):
    resolve = connect(); pm = resolve.GetProjectManager(); pm.SaveProject()
    project = pm.LoadProject(PROJECT) if (pm.GetCurrentProject().GetName() != PROJECT) else pm.GetCurrentProject()
    if not project:
        project = pm.CreateProject(PROJECT)
        project.SetSetting("timelineResolutionWidth", str(TW)); project.SetSetting("timelineResolutionHeight", str(TH))
        project.SetSetting("timelineFrameRate", str(FPS)); project.SetSetting("timelinePlaybackFrameRate", str(FPS))
        project.SetSetting("timelineInputResMismatchBehavior", "centerCrop")
    P = json.load(open(B + r"\plan.json", encoding="utf-8")); lim = float(limit) if limit else 1e9
    mp = project.GetMediaPool(); root = mp.GetRootFolder()
    files = [x["file"] for x in P["v1"] + P["v2"]] + sorted({p["file"] for p in P["panels"]}) + [AS + r"\black.png", R + r"\voice\voice_full.wav"] + [B + r"\sfx\%s.wav" % n for n in sorted({n for _, n in P["sfx"]})]
    have = {c.GetName() for c in root.GetClipList()}
    mp.ImportMedia([f for f in files if os.path.basename(f) not in have]); by = {c.GetName(): c for c in root.GetClipList()}
    for nm in ("TEST hook", tlname):
        old = find_tl(project, nm)
        if old: mp.DeleteTimelines([old])
    tl = mp.CreateEmptyTimeline(tlname); project.SetCurrentTimeline(tl); resolve.OpenPage("edit")
    while tl.GetTrackCount("video") < NV: tl.AddTrack("video")
    while tl.GetTrackCount("audio") < 3: tl.AddTrack("audio", "stereo")
    for i, n in enumerate(VNAMES): tl.SetTrackName("video", i + 1, n)
    for i, n in enumerate(["الصوت", "مؤثرات 1", "مؤثرات 2"]): tl.SetTrackName("audio", i + 1, n)
    t0 = tl.GetStartFrame(); log = open(B + r"\build.log", "w", encoding="utf-8")
    def L(*a): print(*a, flush=True); log.write(" ".join(str(x) for x in a) + "\n"); log.flush()
    L("fps", tl.GetSetting("timelineFrameRate"), "res", tl.GetSetting("timelineResolutionWidth"), "t0", t0)
    r = mp.AppendToTimeline([{"mediaPoolItem": by["voice_full.wav"], "trackIndex": 1, "recordFrame": t0, "mediaType": 2}]); L("voice", bool(r and r[0]))
    # ---- V1 + زوم
    for x in P["v1"]:
        if x["s"] >= lim: continue
        it = mp.AppendToTimeline([{"mediaPoolItem": by[os.path.basename(x["file"])], "startFrame": 0, "endFrame": x["n"], "trackIndex": 1, "recordFrame": t0 + F(x["s"]), "mediaType": 1}])[0]
        it.SetName(x["label"]); z = x["zoom"]
        if it.GetDuration() != x["n"]: L("DUR MISMATCH", x["label"], it.GetDuration(), x["n"])
        if z:
            add_zoom(it, x, z); L("zoom", x["label"])
    L("v1 done")
    def place_still(p, trk, s, e, cx=TW / 2, cy=TH / 2, opacity=None, fade=0, label=None, zoom=1.0):
        item = by[os.path.basename(p)]; d = F(e) - F(s)
        it = mp.AppendToTimeline([{"mediaPoolItem": item, "startFrame": 0, "endFrame": d, "trackIndex": trk, "recordFrame": t0 + F(s), "mediaType": 1}])[0]
        dur = it.GetDuration()
        if dur != d: it.SetRightOffset(it.GetRightOffset() - (d - dur))
        w, h = [float(v) for v in item.GetClipProperty("Resolution").split("x")]
        it.SetProperty("ZoomX", zoom); it.SetProperty("ZoomY", zoom); it.SetProperty("Pan", (cx - TW / 2) * TW / w); it.SetProperty("Tilt", -(cy - TH / 2) * TH / h)
        if opacity is not None: it.SetProperty("Opacity", float(opacity))
        if fade: it.SetFades({"FadeIn": fade, "FadeOut": fade})
        if label: it.SetName(label)
        if it.GetDuration() != d: L("STILL DUR", label, it.GetDuration(), d)
        return it
    for x in P["v2"]:
        if x["s"] >= lim: continue
        it = place_still(x["file"], 2, x["s"], x["s"] + x["n"] / FPS, x["cx"], x["cy"], label=x["label"])
    for (s, e, op) in P["dim"]:
        if s < lim: place_still(AS + r"\black.png", 3, s, min(e, lim), opacity=op, fade=4, label="تعتيم")
    pbusy = {k: [] for k in PT}
    for p in sorted(P["panels"], key=lambda q: q["s"]):
        if p["s"] >= lim: continue
        trk = [k for k in PT if all(p["e"] <= a or p["s"] >= b for a, b in pbusy[k])][0]; pbusy[trk].append((p["s"], p["e"]))
        place_still(p["file"], trk, p["s"], p["e"], p["cx"], p["cy"], fade=p["fade"], label=p["label"])
    L("stills done")
    # ---- مؤثرات
    last = {2: -1, 3: -1}; prev = -9
    for t, n in P["sfx"]:
        if t >= lim or t - prev < 0.3: continue
        prev = t; trk = 2 if last[2] <= t else 3; item = by[n + ".wav"]
        r = mp.AppendToTimeline([{"mediaPoolItem": item, "trackIndex": trk, "recordFrame": t0 + F(t), "mediaType": 2}])
        if r and r[0]: last[trk] = t + r[0].GetDuration() / FPS
        else: L("SFX FAIL", t, n)
    L("sfx done")
    # ---- عناوين وكابشن
    park_tc = tc(F(TOTAL + 20))
    def textplus(it): return [v for v in it.GetFusionCompByIndex(1).GetToolList(False).values() if v.GetAttrs()["TOOLS_RegID"] == "TextPlus"][0]
    _FONTS = None
    def pick_font(font, style):
        # الخط غير مثبت بدافنشي؟ يرجع لخط عربي مثبت بدل ما يطلع النص فاضي
        nonlocal _FONTS
        if _FONTS is None:
            try: _FONTS = resolve.Fusion().FontManager.GetFontList() or {}
            except Exception: _FONTS = {}
        if not _FONTS or font in _FONTS: return font, style
        for f in ("Tajawal", "Cairo", "Arial"):
            if f in _FONTS:
                st = _FONTS[f]; return f, next((s for s in (style, "Black", "Bold", "Regular") if s in st), list(st)[0])
        return font, style
    def new_title(trk, s, e, text, font, col, cx, cy, em, pop, label, outline=0.05, fade=3):
        tl.SetCurrentTimecode(park_tc); it = tl.InsertFusionTitleIntoTimeline("Text+")
        it.SetPosition({"trackIndex": trk, "startFrame": t0 + F(s)}); d = F(e) - F(s); dur = it.GetDuration()
        if d < dur: it.SetRightOffset(dur - d)
        tp = textplus(it); fn, st = pick_font(*FONTS[font])
        tp.SetInput("StyledText", text); tp.SetInput("Font", fn); tp.SetInput("Style", st)
        tp.SetInput("Red1", col[0]); tp.SetInput("Green1", col[1]); tp.SetInput("Blue1", col[2]); tp.SetInput("Center", {1: cx / TW, 2: 1.0 - cy / TH})
        if outline:
            tp.SetInput("Enabled2", 1); tp.SetInput("Thickness2", outline); tp.SetInput("Red2", 0.05); tp.SetInput("Green2", 0.05); tp.SetInput("Blue2", 0.05)
        S = em / TW
        if pop:
            tp.AddModifier("Size", "BezierSpline"); tp.SetInput("Size", S * 0.55, 0); tp.SetInput("Size", S * 1.1, 4); tp.SetInput("Size", S, 7)
        else: tp.SetInput("Size", S)
        if fade: it.SetFades({"FadeIn": fade, "FadeOut": 0})
        it.SetName(label); return it
    busy = {k: [] for k in TT}; nt = 0
    for x in sorted(P["titles"], key=lambda q: q["s"]):
        if x["s"] >= lim: continue
        s = x["s"]; e = min(x["e"], lim); pieces = []
        while e - s > 4.95: pieces.append((s, s + 4.9)); s += 4.9
        pieces.append((s, e)); fs, fe = F(x["s"]), F(e); trk = None
        for k in TT:
            if all(fe <= a or fs >= b for a, b in busy[k]): trk = k; break
        if trk is None: L("NO FREE TRACK", x["label"]); continue
        busy[trk].append((fs, fe))
        for j, (a, b) in enumerate(pieces):
            new_title(trk, a, b, x["text"], x["font"], x["color"], x["cx"], x["cy"], x["em"], x["pop"] and j == 0, x["label"], outline=0 if x["color"] == DARK else 0.05, fade=3 if j == 0 else 0); nt += 1
        if nt % 25 < len(pieces): L("titles", nt)
    L("titles done", nt); nc = 0; skipped = 0
    def nw(q): return [norm(w) for w in q.split() if norm(w)]
    for c in P["caps"]:
        if c["s"] >= lim: continue
        cw = nw(c["text"]); tw = set()
        for x in P["titles"]:
            if min(c["e"], x["e"]) - max(c["s"], x["s"]) >= 0.5 * (c["e"] - c["s"]): tw |= set(nw(x["text"]))
        if cw and sum(w in tw for w in cw) / len(cw) >= 0.7: skipped += 1; continue   # لا يتكرر الكابشن مع عنوان ظاهر
        new_title(CAPT, c["s"], min(c["e"], lim), c["text"], "TB", WHITE, TW / 2, 2000, 132, False, "كابشن %03d" % nc, outline=0.09, fade=0); nc += 1
        if nc % 40 == 0: L("caps", nc)
    L("caps done", nc, "skipped", skipped); pm.SaveProject(); L("SAVED")
def stills(tlname, times):
    resolve = connect(); project = resolve.GetProjectManager().GetCurrentProject(); tl = find_tl(project, tlname); project.SetCurrentTimeline(tl); resolve.OpenPage("edit")
    os.makedirs(B + r"\stills", exist_ok=True); outs = []
    for t in times:
        tl.SetCurrentTimecode(tc(F(float(t)))); p = B + r"\stills\s_%07.2f.png" % float(t); ok = project.ExportCurrentFrameAsStill(p); outs.append(p); print(t, ok, flush=True)
    n = len(outs); cols = 4 if n > 6 else 3; rows = -(-n // cols)
    lst = B + r"\stills\list.txt"; open(lst, "w").write("".join("file '%s'\n" % o.replace("\\", "/") for o in outs))
    ff(["-f", "concat", "-safe", "0", "-i", lst, "-vf", "scale=720:-1,tile=%dx%d" % (cols, rows), "-frames:v", "1", B + r"\stills\sheet.png"])
if __name__ == "__main__":
    a = sys.argv[1]
    if a == "prep": prep()
    elif a == "caps": print(len(captions()))
    elif a == "resolve": build(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    elif a == "stills": stills(sys.argv[2], sys.argv[3:])
    elif a == "fixzoom": fix_zooms(sys.argv[2])
