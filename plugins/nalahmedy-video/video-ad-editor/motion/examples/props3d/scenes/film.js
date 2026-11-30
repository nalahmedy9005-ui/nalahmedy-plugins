// film.js — «زر التريل في انستقرام»: الشرح 3D فوق، كاركتر كلود تحت، كل عنصر على كلمته.
import { instagramLogo, claudeVoxel, poseClaude, toggle3D, person3D, reelCard3D, bar3D, ringTimer3D, flask3D, bookmark3D, arrow3D } from './props3d.js';
const P = { bg: '#141414', ink: '#F1ECE1', beige: '#E6DED0', acc: '#D97757', mut: '#9A938A' };
const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), lerp = (a, b, k) => a + (b - a) * k;
const eo = k => 1 - Math.pow(1 - cl(k), 4), bk = k => { k = cl(k); const s = 1.4; return 1 + (s + 1) * Math.pow(k - 1, 3) + s * Math.pow(k - 1, 2); };
const env = (t, a, b, i = .4, o = .25) => eo((t - a) / i) * (1 - eo((t - b) / o));        // ظهور/اختفاء
// أوقات الأقسام (ثواني الصوت)
const T = { name: 4.64, on: 5.88, hide: 10.04, h72: 13.38, q: 18.54, same: 19.94, a: 22.66, b: 25.6, mil: 30.06, shock: 33.24, exp: 34.46, zero: 40.74, boss: 41.72, say: 43.38, not: 45.86, lab: 47.36, try: 48.78, cta: 51.78, end: 55.7 };

MOTION.scene({ id: 'film',
  setup(ctx) {
    const { THREE } = ctx, R = ctx.renderer(); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
    // ── المسرح العلوي (الشرح)
    const st = this.st = ctx.stage3D({ fov: 30, camera: [0, 0, 22], lookAt: [0, 0, 0], env: 'room', tone: 'neutral', exposure: .62, bloom: { strength: .32, radius: .5, threshold: 2.5 }, samples: 4 });
    const key = new THREE.DirectionalLight('#FFF3E6', 1.3); key.position.set(-4, 7, 8); st.add(key);
    const rim = new THREE.DirectionalLight('#D97757', 1); rim.position.set(5, 1, -5); st.add(rim);
    const S = this.S = {};
    S.ig = st.add(instagramLogo(ctx, 3.5));
    S.ig2 = st.add(instagramLogo(ctx, 1.7));
    S.tog = st.add(toggle3D(ctx, 4.2));
    S.reel = st.add(reelCard3D(ctx, 'ريلك', 1.5));
    S.non = Array.from({ length: 15 }, () => st.add(person3D(ctx, P.acc, .95)));
    S.fol = Array.from({ length: 10 }, () => st.add(person3D(ctx, '#6E6963', .85)));
    S.ring = st.add(ringTimer3D(ctx, 2.1));
    S.barA = st.add(bar3D(ctx, '#7C766F', 2)); S.barB = st.add(bar3D(ctx, P.acc, 2));
    S.barC = st.add(bar3D(ctx, '#7C766F', 2)); S.barD = st.add(bar3D(ctx, P.acc, 2));
    S.barM = st.add(bar3D(ctx, P.acc, 2.5));
    S.twin = [st.add(reelCard3D(ctx, 'عادي', 1.7, '#6E6963')), st.add(reelCard3D(ctx, 'Trial', 1.7))];
    S.arrow = st.add(arrow3D(ctx, P.acc, 1.3));
    S.flask = st.add(flask3D(ctx, P.acc, 1.45));
    S.hooks = [1, 2, 3, 4, 5].map(n => st.add(reelCard3D(ctx, 'هوك ' + n, 1.08, n === 3 ? P.acc : '#6E6963')));
    S.mark = st.add(bookmark3D(ctx, P.acc, 1.5));
    this.sparks = ctx.particles2D({ count: 46, seed: 4, spawn: (i, r) => ({ x: 540 + r.gauss() * 120, y: 700 + r.gauss() * 80, vx: r.gauss() * 480, vy: -r.range(180, 900), r: r.range(4, 10), color: r.pick([P.acc, P.ink, '#EBA98F']), delay: 0, life: r.range(.5, 1.1) }), gravity: 900 });
    // ── مسرح الكاركتر (تحت)
    const sc = this.sc = ctx.stage3D({ fov: 26, camera: [0, 3.2, 12.5], lookAt: [0, 2.0, 0], env: 'room', tone: 'neutral', exposure: .68, bloom: { strength: .3, radius: .4, threshold: 2.6 }, samples: 4 });
    const kk = new THREE.DirectionalLight('#FFF3E6', 1.5); kk.position.set(-3, 6, 6); kk.castShadow = true; kk.shadow.mapSize.set(2048, 2048); Object.assign(kk.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5 }); sc.add(kk);
    this.C = sc.add(claudeVoxel(ctx, P.acc, .155));
    const fl = new THREE.Mesh(new THREE.CircleGeometry(1.25, 96), new THREE.MeshStandardMaterial({ color: '#211E1C', roughness: .75 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; sc.add(fl);
    const glow = new THREE.Mesh(new THREE.TorusGeometry(1.25, .016, 8, 160), new THREE.MeshBasicMaterial({ color: new THREE.Color(P.acc).multiplyScalar(3.2) })); glow.rotation.x = Math.PI / 2; sc.add(glow);
    this.vec = new THREE.Vector3();
  },
  scr(o, cam) { const v = this.vec; o.getWorldPosition(v); v.project(cam); return [(v.x + 1) * 540, (1 - v.y) * 960]; },
  // عنوان: سطر أبيض + كلمة ببوكس برتقالي مايل بإطار أبيض (هوية نايف)
  title(ctx, X, t, a, b, line, box, y = 300) {
    const k = env(t, a, b, .28, .18); if (k <= 0) return; X.save(); X.globalAlpha = k; const dy = (1 - k) * 34;
    if (line) ctx.text(X, line, 540, y + dy, { family: 'display', size: 86, color: P.ink, maxWidth: 880 });
    if (box) { const yb = y + (line ? 128 : 0) + dy, fs = 92; X.font = ctx.font('display', 700, fs); const w = Math.min(860, X.measureText(box).width + 80), s = .92 + .08 * bk((t - a - .08) / .25);
      X.save(); X.translate(540, yb - 28); X.rotate(-.032); X.scale(s, s);
      X.beginPath(); X.roundRect(-w / 2, -66, w, 124, 16); X.fillStyle = P.acc; X.fill(); X.lineWidth = 5; X.strokeStyle = '#FFF'; X.stroke();
      ctx.text(X, box, 0, 28, { family: 'display', size: fs, color: '#FFF', maxWidth: w - 40 }); X.restore(); }
    X.restore();
  },
  num(ctx, X, v, x, y, size, color, alpha = 1) { ctx.text(X, ctx.num(Math.round(v)), x, y, { family: 'num', weight: 900, size, color, dir: 'ltr', alpha }); },
  draw(t, lt, ctx) {
    const { X } = ctx, S = this.S, st = this.st, cam = st.camera;
    // خلفية دافية + بقعة ضوء تتنفس
    X.fillStyle = P.bg; X.fillRect(0, 0, 1080, 1920);
    const g = X.createRadialGradient(540, 760, 40, 540, 760, 780); g.addColorStop(0, `rgba(217,119,87,${.17 + .03 * Math.sin(t * 1.4)})`); g.addColorStop(1, 'rgba(217,119,87,0)'); X.fillStyle = g; X.fillRect(0, 0, 1080, 1920);
    const shake = env(t, T.shock, T.shock + .45, .02, .3) * 14; X.save(); X.translate(Math.sin(t * 61) * shake, Math.cos(t * 47) * shake);
    Object.values(S).flat().forEach(o => { o.visible = false; });
    const show = (o, k, x, y, z = 0, rx = 0, ry = 0, rz = 0) => { o.visible = k > .002; if (!o.visible) return; o.position.set(x, y, z); o.rotation.set(rx, ry, rz); o.scale.setScalar(Math.max(.001, k)); };
    const CY = 1.3;   // مركز منطقة الشرح في الفضاء
    // ─ الهوك: شعار عملاق يلف
    if (t < T.name) { const k = bk((t - .9) / .42) * (1 - eo((t - 2.75) / .22)); show(S.ig, k, 0, CY + .2 + Math.sin(t * 2) * .05, 0, -.1 + Math.sin(t * 1.3) * .07, (1 - eo((t - .9) / .9)) * 6.28 + Math.sin(t * 1.1) * .22); }
    // زر البداية قبل الشعار
    if (t < 1.0) { show(S.tog, bk((t + .3) / .2) * (1 - eo((t - .85) / .15)), 0, CY, 0, -.2, Math.sin(t) * .18); S.tog.set(0); }
    // ناس غير متابعين على «لناس ما يتابعونك»
    const crowd = (from, to, cx, cy, stag = .04) => S.non.forEach((p, i) => { const col = i % 5, row = Math.floor(i / 5), k = bk((t - from - i * stag) / .3) * (1 - eo((t - to) / .2)); show(p, k, cx + (col - 2) * 1.05 + (row % 2) * .3, cy - row * .85 + Math.sin(t * 5 + i) * .03, -row * .3); });
    if (t < T.name) crowd(2.9, T.name - .1, 0, CY + .55, .03);
    // ─ اسمه Trial + التفعيل
    if (t >= T.name - .05 && t < T.on + 1.6) { show(S.tog, bk((t - T.name) / .3) * (1 - eo((t - T.on - 1.25) / .25)), 0, CY, 0, -.2 + Math.sin(t * 1.4) * .05, Math.sin(t * .9) * .18); S.tog.set(eo((t - T.on - .08) / .22)); }
    // الريل يطير لغير المتابعين
    if (t >= 7.2 && t < T.hide) { const f = eo((t - 8.14) / .55); crowd(8.5, T.hide - .05, 0, CY - .6, .02); show(S.reel, bk((t - 7.46) / .3) * (1 - .35 * f), 0, lerp(CY, CY + 1.25, f), 0, -.1, f * 6.28 + Math.sin(t) * .2); }
    // ─ المتابعين رماديين
    if (t < T.h72) S.fol.forEach(p => p.mat.color.set('#6E6963'));
    if (t >= T.hide - .05 && t < T.h72) S.fol.forEach((p, i) => { const col = i % 5, row = Math.floor(i / 5), k = bk((t - T.hide - i * .025) / .3) * (1 - eo((t - T.h72 + .1) / .2)); show(p, k, (col - 2) * 1.2, CY - row * 1.1, -row * .3); });
    // ─ 72 ساعة
    if (t >= T.h72 - .05 && t < T.q) { const k = bk((t - 14.26) / .3) * (1 - eo((t - T.q + .12) / .2)), fill = eo((t - 14.6) / .9); show(S.ring, k, 0, CY + .15, 0, 0, Math.sin(t * .9) * .22); S.ring.set(fill);
      S.fol.slice(0, 5).forEach((p, i) => { p.mat.color.set(P.beige); show(p, bk((t - 17.26 - i * .04) / .25) * (1 - eo((t - T.q + .1) / .2)), (i - 2) * 1.05, CY - 2.4, 0); }); }
    // ─ وش الأرقام + نفس الريل مرتين
    if (t >= T.q && t < T.same) show(S.ig2, bk((t - T.q) / .3) * (1 - eo((t - T.same + .1) / .15)) * 1.5, 0, CY, 0, 0, Math.sin(t * 2) * .4);
    if (t >= T.same && t < T.a) { const a = bk((t - 21.48) / .3), b = bk((t - 22.16) / .3), o = 1 - eo((t - T.a + .08) / .16); show(S.twin[0], a * o, 1.7, CY, 0, -.05, -.22 - Math.sin(t) * .05); show(S.twin[1], b * o, -1.7, CY, 0, -.05, .22 + Math.sin(t) * .05); }
    // ─ الأعمدة 1 (949 مقابل 2258) — الارتفاع بنفس النسبة الحقيقية
    const base = CY - 2.4, unit = 4.0 / 2258, barsOn = t >= T.a && t < T.mil;
    if (barsOn) { const o = 1 - eo((t - T.mil + .12) / .2); show(S.barA, t > 23.1 ? o : 0, 1.5, base, 0, .06, -.14); show(S.barB, t > 26.05 ? o : 0, -1.5, base, 0, .06, .14);
      S.barA.set(unit * 949 * eo((t - 23.1) / .7)); S.barB.set(unit * 2258 * eo((t - 26.05) / .85)); }
    // ─ أكثر من مليون: عمود يخترق السقف
    if (t >= T.mil && t < T.shock) { show(S.barM, 1 - eo((t - T.shock + .08) / .14), 0, base, 0, .06, Math.sin(t) * .12); S.barM.set(lerp(.1, 12, eo((t - 31.76) / .8))); }
    // ─ الأعمدة 2 (836 مقابل 802)
    const bar2 = t >= T.exp && t < T.boss;
    if (bar2) { const o = 1 - eo((t - T.boss + .12) / .2), u2 = unit * 2.2; show(S.barC, t > 36.4 ? o : 0, 1.5, base, 0, .06, -.14); show(S.barD, t > 38.7 ? o : 0, -1.5, base, 0, .06, .14);
      S.barC.set(u2 * 836 * eo((t - 36.4) / .7)); S.barD.set(u2 * 802 * eo((t - 38.7) / .7)); }
    // ─ مدير انستقرام: الشعار + سهم نازل
    if (t >= T.boss && t < T.not) { show(S.ig2, bk((t - 42.3) / .35) * (1 - eo((t - T.not + .1) / .18)) * 1.1, 1.25, CY, 0, 0, -.3 + Math.sin(t) * .1); show(S.arrow, bk((t - 45.16) / .3) * (1 - eo((t - T.not + .1) / .18)), -1.45, CY - eo((t - 45.16) / .5) * .5 + Math.sin(t * 4) * .06, 0, 0, Math.sin(t * 1.3) * .3); }
    // ─ مو زر: الزر مشطوب
    if (t >= T.not && t < T.lab) { show(S.tog, bk((t - T.not) / .25) * (1 - eo((t - T.lab + .1) / .15)), 0, CY, 0, -.2, Math.sin(t) * .15); S.tog.set(1); }
    // ─ حقل تجارب: دورق ثم 5 هوكات، الفائز يرتفع ويكبر
    if (t >= T.lab && t < T.try + .25) show(S.flask, bk((t - 47.72) / .3) * (1 - eo((t - T.try) / .2)), 0, CY - 1.7, 0, 0, t * .5);
    if (t >= T.try && t < T.cta) S.hooks.forEach((h, i) => { const pick = eo((t - 50.42) / .35), w = i === 2, k = bk((t - 49.26 - i * .05) / .25) * (1 - eo((t - T.cta + .12) / .18)) * (w ? 1 + pick * .5 : 1 - pick * .5), x = (2 - i) * 1.32 * (w ? 1 - pick : 1), y = (w ? -pick * .25 : -pick * 1.5) + CY; show(h, k, x, y, w ? 1 : 0, 0, (i - 2) * .14 * (1 - pick)); });
    // ─ حفظ
    if (t >= T.cta) show(S.mark, bk((t - 51.9) / .35), 0, CY - .35, 0, 0, Math.sin(t * 1.5) * .3);
    st.draw(X);
    // ─ طبقة النصوص فوق 3D
    this.title(ctx, X, t, -.4, 1.0, 'فيه زر واحد', 'في انستقرام', 300);
    this.title(ctx, X, t, 2.85, T.name - .05, 'يودي ريلك', 'لناس ما يتابعونك', 300);
    this.title(ctx, X, t, T.name + .55, T.on, 'اسمه', 'Trial', 300);
    this.title(ctx, X, t, T.on, 7.3, 'تفعّله', 'قبل النشر', 300);
    this.title(ctx, X, t, 8.1, T.hide - .05, 'يروح أول شي', 'لغير المتابعين', 270);
    this.title(ctx, X, t, T.hide, T.h72 - .1, 'متابعينك', 'غالبًا ما يشوفونه', 300);
    this.title(ctx, X, t, 13.5, 16.3, 'إذا نجح خلال', null, 300);
    if (t >= 14.45 && t < T.q) { const k = env(t, 14.45, T.q - .12, .2, .18); this.num(ctx, X, 72 * eo((t - 14.6) / .9), 540, 790, 180, P.ink, k); ctx.text(X, 'ساعة', 540, 875, { family: 'display', size: 62, color: P.beige, alpha: k }); }
    this.title(ctx, X, t, 16.4, T.q - .1, null, 'ينشره لمتابعينك', 330);
    this.title(ctx, X, t, T.q, T.same - .05, 'طيب', 'وش الأرقام؟', 300);
    this.title(ctx, X, t, T.same - .02, T.a - .05, 'Kapwing', 'نفس الريل مرتين', 270);
    const lb = 1095;
    if (barsOn) { const o = 1 - eo((t - T.mil + .12) / .2), a = this.scr(S.barA.top, cam), b = this.scr(S.barB.top, cam);
      if (t > 23.1) this.num(ctx, X, 949 * eo((t - 23.1) / .7), a[0], a[1] - 34, 92, P.ink, o);
      ctx.text(X, 'عادي', 540 + 225, lb, { family: 'display', size: 60, color: P.beige, alpha: o * cl((t - T.a) / .2) });
      if (t > 26.05) this.num(ctx, X, 2258 * eo((t - 26.05) / .85), b[0], b[1] - 34, 104, P.acc, o);
      if (t > T.b) ctx.text(X, 'Trial', 540 - 225, lb, { family: 'num', weight: 900, size: 54, color: P.ink, dir: 'ltr', alpha: o * cl((t - T.b) / .2) }); }
    this.title(ctx, X, t, 29.3, T.mil - .1, null, 'أكثر من الضعف', 230);
    this.title(ctx, X, t, T.mil + .2, 31.7, 'وريل Trial ثاني', null, 300);
    if (t > 31.7 && t < T.shock) { const k = eo((t - 31.76) / .8), o = 1 - eo((t - T.shock + .08) / .14); X.save(); X.globalAlpha = o; X.shadowColor = 'rgba(0,0,0,.65)'; X.shadowBlur = 22; this.num(ctx, X, 1300000 * k, 540, 620, 138, '#FFF'); ctx.text(X, 'مشاهدة وأكثر', 540, 750, { family: 'display', size: 76, color: '#FFF' }); X.restore(); if (t > 32.5) this.sparks.draw(X, t - 32.5); }
    this.title(ctx, X, t, T.shock + .35, T.exp, null, 'بس هنا الصدمة', 640);
    this.title(ctx, X, t, T.exp, 38.6, 'نفس التجربة', 'الريل الثاني', 230);
    if (bar2) { const o = 1 - eo((t - T.boss + .12) / .2), a = this.scr(S.barC.top, cam), b = this.scr(S.barD.top, cam);
      if (t > 36.4) { this.num(ctx, X, 836 * eo((t - 36.4) / .7), a[0], a[1] - 34, 96, P.ink, o); ctx.text(X, 'عادي', 540 + 225, lb, { family: 'display', size: 60, color: P.beige, alpha: o }); }
      if (t > 38.7) { this.num(ctx, X, 802 * eo((t - 38.7) / .7), b[0], b[1] - 34, 96, P.acc, o); ctx.text(X, 'Trial', 540 - 225, lb, { family: 'num', weight: 900, size: 54, color: P.ink, dir: 'ltr', alpha: o }); } }
    this.title(ctx, X, t, T.zero, T.boss - .08, null, 'ولا فرق', 250);
    this.title(ctx, X, t, T.boss, T.say + .05, 'مدير انستقرام نفسه', null, 300);
    if (t >= T.say && t < T.not) { const k = env(t, T.say, T.not - .1, .25, .15); X.save(); X.globalAlpha = k; ctx.text(X, '«غالبًا وصول أقل»', 540, 310, { family: 'display', size: 96, color: P.ink, maxWidth: 900 }); ctx.text(X, 'Adam Mosseri', 540, 400, { family: 'num', weight: 700, size: 46, color: P.mut, dir: 'ltr' }); X.restore(); }
    this.title(ctx, X, t, T.not, T.lab - .05, 'يعني هو', 'مو زر انتشار', 300);
    if (t >= T.not + .84 && t < T.lab) { const k = eo((t - T.not - .84) / .18), y = 720; X.save(); X.strokeStyle = '#FFF'; X.lineWidth = 20; X.lineCap = 'round'; X.beginPath(); X.moveTo(290, y + 110); X.lineTo(290 + 500 * k, y + 110 - 240 * k); X.stroke(); X.restore(); }
    this.title(ctx, X, t, T.lab, T.try - .03, 'هو', 'حقل تجارب', 300);
    this.title(ctx, X, t, T.try, 50.3, 'جرّب', '5 هوكات', 300);
    this.title(ctx, X, t, 50.42, T.cta - .08, 'واللي يكسب', 'انشره للكل', 270);
    this.title(ctx, X, t, T.cta + .05, 52.84, null, 'احفظ المقطع', 320);
    this.title(ctx, X, t, 52.84, T.end, 'وجرّب اليوم', 'ريل واحد', 280);
    X.restore();
    // ─ الكاركتر تحت (يتكلم مع الصوت، يأشر لفوق على كل مفاجأة، ينصدم، يحزن عند «ولا فرق»)
    const talk = ctx.timeline.vo.some(l => t >= l.start && t <= l.end) ? 1 : 0;
    const pulse = (a, d = .6) => env(t, a, a + d, .12, .22);
    const armUp = Math.max(pulse(1.0, 3.3), pulse(5.9, 1.2), pulse(14.5, 1.1), pulse(26.1, 2), pulse(31.7, 1.4), pulse(49.2, 2.4), pulse(51.9, 3.5));
    const shock = Math.max(env(t, T.shock, T.exp + .1, .08, .25), env(t, 29.3, 30.1, .1, .2)), sad = env(t, T.zero - .05, T.boss, .15, .3), jump = Math.max(env(t, T.shock, T.shock + .28, .1, .16), env(t, 26.5, 26.85, .1, .16), env(t, 32.04, 32.4, .1, .16)) * .9;
    poseClaude(this.C, t, { talk, armUp, shock, sad, jump, look: [Math.sin(t * .7) * .25, armUp * .8 + shock * .4] });
    this.sc.draw(X);
  } });
