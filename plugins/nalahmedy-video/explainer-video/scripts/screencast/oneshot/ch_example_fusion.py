# Fusion chapters. Coordinates are the 1456x819 screenshot frame. States are frames of the real recording.
import sys
from fe import Ch
LV = (0, 92, 609, 342); RV = (610, 92, 605, 342)
NODES = (0, 548, 1215, 250); RIGHT = (606, 38, 612, 400)

def H():
    c = Ch('H'); c.shot(0, 'c20', 112)
    a = c.T('وهذا'); b = c.T('الفرق'); d = c.T('اليوم')
    c.full(0, a, 'shot_final.mp4', 40)
    c.full(a, b, '../media/road.mp4', 40)
    c.full(d, c.dur + 1, 'shot_final.mp4', 110)
    return c
def C01():
    c = Ch('C01', 0); c.shot(0, 'c01', 3); c.mouse(0, 700, 500)
    i = c.T('أيقونة'); c.box(i, i + 2.0, 738, 800, 42, 20); c.mouse(i - 0.4, 758, 810)
    m = c.T('أضغط'); c.click(m + 0.3, 758, 810); c.shot(m + 0.35, 'c01', 10)
    f = c.T('المجانية'); c.tool(f, f + 3.5, 'Merge')
    return c
def C02():
    c = Ch('C02', 0); c.shot(0, 'c02', 2); c.mouse(0, 700, 500)
    a = c.T('شاشتين'); c.box(a, a + 3.0, *RV); c.box(a, a + 3.0, *LV); c.mouse(a - 0.3, 600, 260)
    r = c.T('الزمني'); c.box(r - 0.1, r + 1.6, 0, 470, 1215, 40); c.mouse(r - 0.3, 600, 490)
    s = c.T('صف'); c.box(s - 0.1, s + 3.0, 275, 522, 670, 22); c.mouse(s - 0.3, 600, 532)
    n = c.T('محرر'); c.box(n - 0.1, n + 3.0, *NODES); c.mouse(n - 0.3, 600, 680)
    i = c.T('Inspector'); c.box(i - 0.1, i + 2.4, 1217, 40, 239, 400); c.mouse(i - 0.3, 1330, 200)
    e = c.T('Effects'); c.click(e, 125, 27); c.shot(e + 0.1, 'c02', 6.5)
    m = c.T('Media'); c.click(m, 125, 27); c.shot(m + 0.05, 'c02', 9.2); c.click(m + 0.45, 67, 27); c.shot(m + 0.5, 'c02', 12)
    w = c.T('وفوق'); c.click(w, 67, 27); c.shot(w + 0.05, 'c02', 15)
    sp = c.T('Spline'); c.click(sp, 1213, 27); c.shot(sp + 0.05, 'c02', 17.8)
    k = c.T('Keyframes'); c.click(k, 1213, 27); c.shot(k + 0.05, 'c02', 20.2); c.click(k + 0.4, 1275, 27); c.shot(k + 0.45, 'c02', 23)
    h = c.T('وهذولا'); c.click(h + 0.8, 1275, 27); c.shot(h + 0.85, 'c02', 26)
    return c
def C03():
    c = Ch('C03', 0); c.shot(0, 'c03', 3); c.mouse(0, 300, 690)
    a = c.T('Media'); c.box(a - 0.2, a + 2.4, 28, 626, 84, 22); c.mouse(a - 0.4, 70, 637)
    b = c.T('Media', 0); c.box(b - 0.2, b + 2.4, 498, 626, 92, 22); c.mouse(b - 0.4, 540, 637)
    l = c.T('والخط'); c.box(l, l + 2.2, 115, 628, 380, 18); c.mouse(l - 0.2, 300, 637)
    p = c.T('أضغط'); c.click(p + 0.3, 70, 637); c.shot(p + 0.35, 'c03', 6)
    o = c.T('واحد'); c.shot(o + 0.1, 'c03', 9); c.box(o + 0.1, o + 2.0, *LV); c.mouse(o, 300, 260)
    r = c.T('اليمين'); c.box(r - 0.2, r + 1.8, *RV); c.mouse(r - 0.2, 900, 260)
    return c
def C04():
    c = Ch('C04', 1); c.shot(0, 'c03', 9); c.mouse(0, 400, 690)
    f = c.T('فأسحب'); c.mouse(f - 0.1, 285, 532); c.box(f - 0.1, f + 1.8, 276, 523, 20, 20); c.tool(f, f + 3, 'Background')
    c.click(f + 0.4, 285, 532); c.mouse(f + 0.7, 300, 720); c.shot(f + 1.0, 'c04', 4)
    m = c.T('Merge'); c.mouse(m - 0.2, 480, 532); c.box(m - 0.1, m + 1.6, 470, 523, 20, 20); c.click(m + 0.3, 480, 532); c.mouse(m + 0.6, 428, 699); c.shot(m + 0.9, 'c04', 76.4)
    c.tool(m, m + 3.2, 'Merge')
    y = c.T('الأصفر'); c.box(y - 0.1, y + 2.0, 387, 690, 18, 18)
    g = c.T('والأخضر'); c.box(g - 0.1, g + 1.9, 420, 680, 18, 14)
    b = c.T('والأزرق'); c.box(b - 0.1, b + 2.2, 420, 705, 18, 14)
    a = c.T('بالأصفر'); c.mouse(a - 0.5, 110, 637); c.click(a, 428, 699); c.shot(a + 0.2, 'c04', 78.5)
    gg = c.T('بالأخضر'); c.mouse(gg - 0.5, 338, 719); c.click(gg, 428, 699); c.shot(gg + 0.2, 'c04', 95.5)
    o = c.T('بال', 0) if False else c.T('Media'); c.mouse(o - 0.5, 467, 699); c.click(o, 499, 637); c.shot(o + 0.2, 'c04', 110)
    # before the Merge is live the right viewer still shows the road
    c.pop(m + 0.9, o + 0.2, 'c04', 4, *RIGHT)
    s = c.T('سودا'); c.box(s - 0.2, s + 2.0, *RV); c.mouse(s, 900, 260)
    bl = c.T('Blend'); c.cam(bl - 0.2, 1150, 250, 1.5); c.shot(bl, 'c04b', 9.3); c.box(bl - 0.1, bl + 2.5, 1240, 280, 215, 19); c.mouse(bl - 0.2, 1404, 290)
    ap = c.T('Apply'); c.shot(ap - 0.2, 'c04b', 11.5); c.box(ap - 0.1, ap + 3.0, 1240, 205, 215, 18); c.click(ap + 0.3, 1370, 212); c.pop(ap + 0.3, ap + 3.2, 'c04b_scr', 14.8, 1285, 200, 171, 190)
    k = c.T('كنترول'); c.out(k - 0.7); c.shot(k - 0.5, 'c04b', 17); c.mouse(k - 0.4, 428, 699); c.box(k, k + 2.4, 390, 688, 80, 22); c.click(k + 0.4, 428, 699); c.shot(k + 0.5, 'c04b', 21)
    return c
def C05():
    c = Ch('C05', 1); c.shot(0, 'c04b', 26); c.mouse(0, 428, 690)
    s = c.T('أسحب'); c.mouse(s - 0.1, 598, 532); c.box(s - 0.1, s + 1.7, 590, 523, 20, 20); c.click(s + 0.4, 598, 532); c.mouse(s + 0.7, 428, 759); c.shot(s + 1.0, 'c05', 8); c.tool(s, s + 3.4, 'Rectangle')
    z = c.T('بالأزرق'); c.mouse(z - 0.5, 460, 759); c.click(z, 430, 701); c.shot(z + 0.2, 'c05', 70)
    bl = c.T('الأسود'); c.box(bl, bl + 2.2, *RV); c.mouse(bl, 900, 260)
    iv = c.T('Invert'); c.cam(iv - 0.6, 1330, 220, 1.9); c.shot(iv - 0.5, 'c05', 84); c.box(iv - 0.1, iv + 1.6, 1296, 200, 60, 16); c.click(iv + 0.25, 1305, 207)
    h = c.T('الارتفاع'); c.box(h - 0.1, h + 1.5, 1240, 262, 215, 15); c.mouse(h - 0.2, 1405, 269); c.shot(h + 0.2, 'c05', 106)
    o = c.T('وهذي'); c.out(o - 0.3); c.mouse(o, 900, 260); c.box(o, o + 3, *RV)
    c.sub(o + 2.8, 'bar')
    m = c.T('أربع'); c.box(m, m + 4.0, 590, 523, 95, 20); c.mouse(m - 0.2, 640, 532); c.shot(m, 'c05', 123)
    return c
def C06():
    c = Ch('C06', 2); c.shot(0, 'c05', 124); c.mouse(0, 700, 690)
    s = c.T('أسحب'); c.mouse(s - 0.1, 332, 532); c.box(s - 0.1, s + 1.7, 322, 523, 20, 20); c.click(s + 0.4, 332, 532); c.mouse(s + 0.7, 569, 759); c.shot(s + 1.0, 'c06', 34); c.tool(s, s + 3.2, 'Text')
    w = c.T('وأكتب'); c.cam(w - 0.3, 1000, 240, 1.6); c.mouse(w, 1320, 200); c.shot(w + 0.3, 'c06', 56)
    b = c.T('مربعات'); c.box(b, b + 2.4, 980, 200, 180, 50)
    f = c.T('الخط', 0) if False else c.T('أغير'); c.box(f, f + 2.2, 1240, 258, 215, 16); c.mouse(f - 0.2, 1365, 265); c.shot(f + 1.2, 'c06', 84)
    z = c.T('Size'); c.box(z - 0.1, z + 1.5, 1240, 300, 215, 15); c.mouse(z - 0.2, 1405, 307); c.shot(z + 0.3, 'c06', 87)
    t = c.T('Tracking'); c.box(t - 0.1, t + 2.4, 1240, 315, 215, 15); c.mouse(t - 0.2, 1405, 322); c.shot(t + 0.25, 'c06', 90)
    o = c.T('واحد'); c.shot(o + 0.15, 'c06', 114)
    sh = c.T('Shading'); c.click(sh, 1353, 147); c.shot(sh + 0.1, 'c06', 93.5)
    e = c.T('ثماني'); c.box(e, e + 3.0, 1285, 158, 140, 12)
    m = c.T('وأدمجه'); c.pop(sh + 0.1, m, 'c06', 114, *RIGHT); c.out(m - 0.3); c.shot(m, 'c06', 114); c.box(m, m + 2.2, 545, 684, 90, 20); c.mouse(m, 569, 688)
    return c
def C07():
    c = Ch('C07', 2); c.shot(0, 'c06', 114); c.mouse(0, 569, 688)
    s = c.T('أسحب'); c.mouse(s - 0.1, 571, 532); c.box(s - 0.1, s + 1.7, 561, 523, 20, 20); c.click(s + 0.4, 571, 532); c.mouse(s + 0.7, 640, 724); c.shot(s + 1.0, 'c06', 119); c.tool(s, s + 3.2, 'Transform')
    c.shot(s + 2.2, 'c07', 11); c.mouse(s + 2.0, 640, 724); c.sfx.append(('click', s + 2.2))
    a = c.T('أروح'); c.shot(a + 0.3, 'c07', 40); c.cam(a + 0.1, 1300, 210, 1.9)
    d = c.T('معين'); c.box(d - 0.1, d + 1.9, 1427, 183, 20, 16); c.mouse(d - 0.2, 1437, 190)
    p = c.T('أضغط'); c.click(p + 0.3, 1437, 190); c.shot(p + 0.35, 'c07', 43)
    v = c.T('أتقدم'); c.shot(v + 0.2, 'c07', 49); c.mouse(v, 1185, 507)
    g = c.T('وأغير'); c.mouse(g - 0.2, 1405, 190); c.click(g + 0.2, 1405, 190); c.shot(g + 0.3, 'c07', 52)
    b = c.T('وبس'); c.out(b - 0.2)
    pl = c.T('أشغل'); e = c.T('الحركة'); c.mouse(pl - 0.2, 900, 260); c.play(pl, e, 'stage_linear.mp4', 30, 96)
    c.shot(e, 'c07', 60)
    return c
def C08():
    c = Ch('C08', 2); c.shot(0, 'c07', 60); c.mouse(0, 900, 260)
    o = c.T('أفتح'); c.click(o + 0.2, 1213, 27); c.shot(o + 0.3, 'c07', 90); c.tool(o, o + 3, 'Spline')
    c.cam(o + 0.5, 1000, 665, 1.8)
    p = c.T('أحدد'); c.shot(p, 'c08', 4); c.mouse(p, 1000, 720); c.box(p, p + 1.8, 720, 590, 495, 150)
    s = c.T('وأضغط'); c.click(s + 0.3, 1000, 720); c.shot(s + 0.35, 'c08', 9); c.mouse(s + 0.4, 1000, 700)
    pl = c.T('أشغل'); e = c.T('وعندك'); c.out(pl - 0.3); c.play(pl, e, 'stage_smooth.mp4', 30, 96); c.mouse(pl, 900, 260)
    k = c.T('Keyframes'); c.click(k, 1275, 27); c.shot(k + 0.1, 'c08', 16); c.cam(k + 0.3, 1000, 660, 1.7)
    t = c.T('وهذا'); c.out(t - 0.2)
    return c
def C09():
    c = Ch('C09', 3); c.shot(0, 'c08', 30); c.mouse(0, 900, 260)
    d = c.T('حدد'); c.click(d + 0.2, 568, 757); c.shot(d + 0.3, 'c09', 10)
    s = c.T('شفت'); c.pop(s, s + 2.8, 'c09_scr', 11.6, 655, 255, 145, 290); c.box(s, s + 2.8, 655, 255, 145, 290)
    a = c.T('وبهذي'); cc = c.T('Color'); c.shot(cc + 0.2, 'c09', 15.5); c.tool(cc, cc + 3.2, 'CC')
    l = c.T('لون'); c.shot(l + 0.1, 'c09', 36.5); c.box(l, l + 2.0, *RV); c.mouse(l, 900, 260)
    r = c.T('الصوره'); c.box(r, r + 2.8, 480, 660, 280, 110); c.mouse(r, 620, 720)
    g = c.T('Glow'); c.pop(g + 0.6, g + 2.4, 'c09_scr', 19.5, 655, 255, 145, 290); c.shot(g + 2.5, 'c09', 24); c.tool(g, g + 4, 'Glow')
    z = c.T('Size'); c.cam(z - 0.3, 1300, 200, 1.8); c.shot(z, 'c09', 39.8); c.box(z - 0.1, z + 2.0, 1240, 170, 215, 14)
    y = c.T('يضوي'); c.out(y - 0.2); c.shot(y, 'c09', 72); c.box(y, y + 2.2, *RV)
    p = c.T('كنترول'); c.shot(p + 0.7, 'c09', 46); o = c.T('ويرجع'); c.shot(o, 'c09', 72); c.sfx.append(('click', o))
    return c
def C10():
    c = Ch('C10', 4); c.shot(0, 'c09', 72); c.mouse(0, 900, 260)
    d = c.T('Delta'); c.shot(d, 'c10', 13.5); c.tool(d, d + 4.2, 'Delta')
    s = c.T('وأسحب'); c.mouse(s - 0.1, 1375, 157); c.click(s + 0.2, 1375, 157); c.mouse(s + 0.6, 300, 185); c.shot(s + 1.0, 'c10', 26.5)
    a = c.T('أضغط'); c.click(a + 0.35, 300, 300); c.shot(a + 0.4, 'c10', 33)
    m = c.T('Matte'); c.click(m - 0.1, 1320, 133); c.shot(m, 'c10', 44)
    t = c.T('Threshold'); c.cam(t - 0.2, 1330, 200, 1.8); c.box(t - 0.1, t + 3.0, 1296, 160, 150, 16); c.mouse(t - 0.2, 1322, 168); c.shot(t + 0.5, 'c10', 52); h = c.T('High'); c.mouse(h - 0.2, 1405, 168); c.shot(h + 0.3, 'c10', 56)
    n = c.T('سودا'); c.out(n + 0.3)
    f = c.T('Fast'); c.shot(f + 0.2, 'c10', 130); c.tool(f, f + 3.4, 'FastNoise'); c.box(f + 0.2, f + 2.4, *RV); c.mouse(f, 900, 260)
    k = c.T('كنترول'); c.click(k + 0.4, 257, 656); c.shot(k + 0.5, 'c10', 136)
    v = c.T('شف'); c.box(v, v + 3.0, *RV); c.mouse(v, 900, 260)
    c.sub(v + 1.6, 'like')
    m2 = c.T('Magic'); c.tool(m2, m2 + 5, 'MagicMask')
    return c
def C11():
    c = Ch('C11', 5); c.shot(0, 'c10', 150); c.mouse(0, 900, 260)
    def cover(a, b):
        c.pop(a, b, 'c10', 150, *RIGHT); c.pop(a, b, 'c10', 150, *NODES)
    t = c.T('Tracker'); c.shot(t, 'c11a', 50); c.tool(t, t + 3.4, 'Tracker')
    b = c.T('المربع'); c.mouse(b - 0.2, 153, 178); c.mouse(b + 0.3, 475, 200); c.shot(b + 0.8, 'c11a', 64)
    tf = c.T('Track'); c.click(tf + 0.2, 1403, 135); c.cam(tf + 0.1, 620, 250, 1.4)
    d = c.T('التحليل'); c.shot(d, 'c11a', 114); c.box(d + 0.3, d + 2.6, 280, 140, 300, 110)
    o = c.T('Operation'); c.out(o - 0.2); c.shot(o, 'c11a', 136.6); c.click(o + 0.1, 1320, 108)
    p = c.T('Planar'); cover(t, p - 0.05)
    c.shot(p, 'c10', 150); c.tool(p, p + 3.2, 'Planar')
    pp = c.T('Planar'); c.shot(pp, 'c11b', 15)
    r = c.T('وأرسم'); c.mouse(r - 0.2, 150, 247); c.mouse(r + 0.8, 258, 247); c.mouse(r + 1.5, 258, 267); c.mouse(r + 2.2, 150, 267); c.shot(r + 2.3, 'c11b', 34)
    st = c.T('Set'); c.click(st, 1380, 148); c.shot(st + 0.1, 'c11b', 40)
    g = c.T('وأتتبع'); w = c.T('وانتبه'); c.run(g + 0.2, w, 'c11b', 43.3, 80); c.shot(w, 'c11b', 82); c.click(g + 0.1, 1408, 245)
    m = c.T('Motion'); c.cam(m - 0.3, 1330, 230, 1.8); c.box(m - 0.1, m + 2.2, 1240, 190, 215, 18); c.mouse(m - 0.2, 1320, 197)
    pl = c.T('Create'); c.out(pl - 0.2); c.click(pl + 0.1, 1337, 318); c.shot(pl + 0.3, 'c11b', 89)
    h = c.T('وأحطه'); c.shot(h, 'c11b', 100); c.box(h + 0.2, h + 2.0, 660, 170, 240, 70); c.mouse(h, 800, 210)
    s = c.T('شغل'); e = c.T('ولاحظ'); c.play(s, e, 'stage_c11.mp4', 272, 378, RV); c.shot(e, 'c11b', 148); c.mouse(s, 900, 260)
    i = c.T('IntelliTrack'); c.shot(i - 0.2, 'c11a', 52); c.tool(i, i + 3.8, 'Intelli'); c.box(i, i + 3.0, 1228, 250, 225, 16); c.pop(i - 0.2, c.dur, 'c11b', 148, *RIGHT); c.pop(i - 0.2, c.dur, 'c11b', 148, *NODES)
    sf = c.T('Surface'); c.tool(sf, sf + 4, 'Surface')
    return c
def C12():
    c = Ch('C12', 6); c.shot(0, 'c12', 3); c.mouse(0, 300, 300)
    b = c.T('الحافله'); c.box(b, b + 2.2, 90, 240, 72, 34); c.mouse(b, 120, 260)
    p = c.T('Paint'); c.shot(p + 0.1, 'c12', 17); c.tool(p, p + 3.2, 'Paint')
    cl = c.T('Clone'); c.click(cl + 0.1, 1328, 166); c.shot(cl + 0.2, 'c12', 33.5)
    a = c.T('Alt'); c.cam(a - 0.3, 150, 260, 2.2); c.click(a + 0.2, 168, 255)
    r = c.T('وأرسم'); c.mouse(r, 103, 257); c.mouse(r + 0.6, 140, 258); c.shot(r + 0.8, 'c12', 38.5); c.mouse(r + 1.1, 103, 248); c.mouse(r + 1.7, 140, 249); c.shot(r + 1.8, 'c12', 42)
    m = c.T('والـMultistroke'); c.out(m + 0.2)
    return c
def C13():
    c = Ch('C13', 6); c.shot(0, 'c12', 56); c.mouse(0, 900, 260)
    e = c.T('Emitter'); c.shot(e + 0.2, 'c13', 13); c.tool(e, e + 5, 'Particles')
    r = c.T('Render'); c.shot(r + 0.2, 'c13', 20.5)
    n = c.T('تضيفهم'); c.shot(n, 'c13', 53)
    b = c.T('Blob'); c.shot(b + 0.2, 'c13', 257); c.box(b + 0.2, b + 2.0, *RV); c.mouse(b, 900, 260)
    g = c.T('Region'); c.click(g, 1370, 108); c.shot(g + 0.1, 'c13b', 6.5)
    v = c.T('Velocity'); c.click(v, 1268, 108); c.shot(v + 0.1, 'c13b', 12.5)
    s = c.T('Style'); c.click(s, 1337, 108); c.shot(s + 0.1, 'c13b', 9.5)
    m = c.T('أدمجها'); c.shot(m, 'c13b', 2.5); c.box(m, m + 3.0, 1240, 205, 215, 18)
    f = c.T('شف'); c.play(f, f + 3.0, 'stage_c13.mp4', 210, 300, RV); c.box(f, f + 3.0, *RV); c.mouse(f, 900, 260)
    return c
def C14():
    c = Ch('C14', 7); c.shot(0, 'c13b', 2.5); c.mouse(0, 900, 260)
    a = c.T('عالم'); c.tool(a, a + 4, 'T3D')
    t = c.T('Text'); c.shot(t + 0.2, 'c13b', 23)
    m = c.T('Merge'); c.shot(m + 0.2, 'c13b', 47)
    r = c.T('Renderer'); c.shot(r + 0.2, 'c13b', 59)
    cam = c.T('Camera'); c.shot(cam + 0.2, 'c13b', 100)
    wr = c.T('أكتب'); c.shot(wr, 'c14', 23); c.mouse(wr, 1320, 200); c.cam(wr + 0.2, 1000, 260, 1.45)
    ex = c.T('Extrusion'); c.shot(ex, 'c14', 26.5); c.box(ex, ex + 2.6, 1240, 478, 215, 18); c.mouse(ex - 0.2, 1253, 489)
    s = c.T('الشاشة'); c.out(s - 0.3); c.box(s, s + 2.8, *LV); c.mouse(s, 300, 260)
    cm = c.T('أحرك'); c.shot(cm, 'c14', 29.5); c.mouse(cm, 1048, 726); c.click(cm + 0.3, 1048, 726)
    sp = c.T('Spot'); c.shot(sp, 'c14', 33); c.click(sp + 0.2, 782, 756)
    lg = c.T('Lighting'); c.shot(lg - 0.1, 'c14', 36.5); c.click(lg, 968, 726); c.tool(lg, lg + 3.2, 'Renderer')
    d = c.T('أدمجها'); c.shot(d, 'c14', 40); c.box(d, d + 2.6, *RV); c.mouse(d, 900, 260)
    c.sub(d + 0.3, 'card')
    return c
def C15():
    c = Ch('C15', 8); c.shot(0, 'c15', 4); c.mouse(0, 1300, 200)
    t = c.T('Track'); c.click(t, 1252, 108)
    s = c.T('Solve'); c.click(s, 1318, 108); c.shot(s + 0.1, 'c15', 16)
    e = c.T('Export'); c.click(e, 1353, 108); c.shot(e + 0.1, 'c15', 19.5)
    return c
def C16():
    c = Ch('C16', 8); c.shot(0, 'c15', 26); c.mouse(0, 1300, 240)
    r = c.T('كلك'); c.click(r + 0.3, 436, 652); c.shot(r + 0.4, 'c16', 7); c.mouse(r + 0.8, 1290, 218)
    m = c.T('Modify'); c.pop(m - 0.1, m + 3.4, 'c16_scr', 41.0, 1140, 200, 316, 245); c.click(m + 0.1, 1325, 263); c.tool(m, m + 3, 'Modifiers')
    p = c.T('Perturb'); c.click(p + 0.2, 1209, 435); c.shot(p + 0.4, 'c16', 46); c.box(p + 0.4, p + 2.5, 1240, 212, 215, 14)
    e = c.T('Expression'); c.mouse(e, 1325, 363); c.shot(e + 0.5, 'c16', 53)
    t = c.T('time'); c.shot(t + 0.3, 'c16', 86.5); c.box(t + 0.3, t + 3.0, 1240, 226, 215, 14); c.mouse(t + 0.2, 1325, 232); c.box(t + 0.5, t + 3.0, *RV)
    return c
def C17():
    c = Ch('C17', 8); c.shot(0, 'c16', 89); c.mouse(0, 900, 260)
    g = c.T('كنترول'); c.click(g - 0.8, 782, 726); c.click(g - 0.5, 876, 726); c.click(g - 0.2, 968, 726); c.shot(g + 0.3, 'c17', 20); c.sfx.append(('click', g + 0.3))
    m = c.T('Macro'); c.shot(m, 'c17', 32); c.tool(m, m + 3.6, 'Macro')
    cr = c.T('Create'); c.pop(cr - 0.8, cr + 0.3, 'c17_scr', 33.8, 880, 360, 380, 370); c.click(cr, 1043, 527); c.shot(cr + 0.3, 'c17', 45)
    o = c.T('الخيارات'); c.mouse(o - 0.3, 742, 47); c.pop(o, o + 2.6, 'c17_scr', 66.5, 610, 45, 260, 170); c.sfx.append(('click', o))
    return c
def C18():
    c = Ch('C18', 9); c.shot(0, 'c18', 10); c.mouse(0, 700, 300)
    for key, st in (('Effect', 24.5), ('Film', 26.8), ('Filter', 29), ('Warp', 40), ('Position', 37.8), ('Generator', 31), ('Krokodove', 33.5), ('Shape', 35.5)):
        t = c.T(key); c.shot(t, 'c18', st); c.mouse(t - 0.2, 60, {'Effect': 139, 'Film': 150, 'Filter': 161, 'Warp': 420, 'Position': 342, 'Generator': 184, 'Krokodove': 206, 'Shape': 353}[key]); c.sfx.append(('click', t))
    k = c.T('OGraf'); c.pop(k, k + 3.8, 'c11a_scr', 155.6, 655, 255, 145, 290); c.box(k, k + 3.8, 655, 255, 145, 290)
    u = c.T('USD'); c.box(u - 0.1, u + 2.8, 24, 366, 72, 58); c.mouse(u - 0.2, 60, 395)
    return c
def C19():
    c = Ch('C19', 10); c.shot(0, 'c18', 42); c.mouse(0, 700, 300)
    m = c.T('Magic'); c.pop(m - 0.1, m + 1.4, 'c18_scr', 47.7, 655, 255, 145, 290); c.tool(m, m + 2.2, 'MagicMask')
    cr = c.T('Cryptomatte'); c.pop(cr - 0.1, cr + 1.4, 'c18_scr', 51.4, 655, 255, 145, 290); c.tool(cr, cr + 2.2, 'Crypto')
    d = c.T('Deep'); c.tool(d, d + 2, 'Deep')
    v = c.T('Vector'); c.tool(v, v + 2, 'Vector')
    r = c.T('Relight'); c.pop(r - 0.1, r + 1.4, 'c18_scr', 55, 655, 255, 145, 290); c.tool(r, r + 2, 'Relight')
    s = c.T('Surface'); c.pop(s - 0.1, s + 1.4, 'c18_scr', 58.4, 655, 255, 145, 290); c.tool(s, s + 2.2, 'Surface')
    return c
def C20():
    c = Ch('C20', 11, tail=2.6); c.shot(0, 'c20', 112); c.mouse(0, 700, 700)
    a = c.T('نشوفها'); b = c.T('قبل'); d = c.T('وبعد'); e = c.T('وكل')
    c.full(a + 0.3, b, 'shot_final.mp4', 90)
    c.full(b, d, '../media/road.mp4', 200)
    y = c.T('وإذا'); c.full(d, y - 0.2, 'shot_final.mp4', 110); c.ends.append(y - 0.2); c.sfx += [('whip', y - 0.2), ('click', y + 1.4), ('bell', y + 2.2)]
    return c
ALL = {k: globals()[k] for k in ('H C01 C02 C03 C04 C05 C06 C07 C08 C09 C10 C11 C12 C13 C14 C15 C16 C17 C18 C19 C20').split()}
if __name__ == '__main__':
    for k in sys.argv[1:]:
        ALL[k]().build()
