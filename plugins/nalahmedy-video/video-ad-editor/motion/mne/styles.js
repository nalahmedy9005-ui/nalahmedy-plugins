/* NALAHMEDY Motion Engine 1.1 — مولّدات الأساليب
   كل أسلوب دالة تاخذ محتوى المشهد (p) وترجع تعريف مشهد للمحرّك (setup/draw).
   مو قوالب ثابتة: التخطيط يعيد توزيع نفسه حسب المقاس (9:16 / 3:4 / 1:1 / 16:9)، والحركة تنبني
   من مكتبة proc.js حسب المحتوى والتوقيت ومستوى الجودة (p.q: fast|pro|cinematic).
   مسجّلة كـ  import { make } from '/motion/mne/styles.js';  MOTION.scene(make('collage', {...}))      */
import * as PM from './proc.js';
import { whiteboard } from './board.js';
import { editorial, story } from './voiced.js';
const { clamp, lerp, prog, kf, EASE, LIB } = PM;

/* ── تخطيط مشترك يراعي المقاس والمنطقة الآمنة ── */
// ألوان فاتحة وغامقة ومزج من لوحة الهوية (بدل ألوان ثابتة)
const rgbOf = h => { let x = String(h || '').replace('#', ''); if (x.length === 3) x = [...x].map(c => c + c).join(''); return /^[0-9a-f]{6}/i.test(x) ? [0, 2, 4].map(i => parseInt(x.slice(i, i + 2), 16)) : null; };
const lum = h => { const c = rgbOf(h); return c ? .2126 * c[0] + .7152 * c[1] + .0722 * c[2] : 128; };
const lightC = P => lum(P.ink) >= lum(P.bg) ? P.ink : P.bg;
const darkC = P => lum(P.ink) >= lum(P.bg) ? P.bg : P.ink;
const mix = (a, b, k) => { const x = rgbOf(a), y = rgbOf(b); return x && y ? '#' + x.map((v, i) => Math.round(v + (y[i] - v) * k).toString(16).padStart(2, '0')).join('') : a; };
const onC = (P, c) => lum(c) > 140 ? darkC(P) : lightC(P);
function F(ctx, p = {}) {
  const W = ctx.W, H = ctx.H, u = Math.min(W, H) / 1080, por = H > W * 1.15, land = W > H * 1.15;
  const sf = (ctx.project.mne && ctx.project.mne.safe) || { top: .08, bottom: .16, left: .06, right: .06 };
  const S = { x: W * sf.left, y: H * sf.top, w: W * (1 - sf.left - sf.right), h: H * (1 - sf.top - sf.bottom) };
  S.cx = S.x + S.w / 2; S.cy = S.y + S.h / 2;
  const q = p.q || (ctx.project.mne && ctx.project.mne.quality) || 'pro';
  return { W, H, u, por, land, S, q, P: ctx.P, dur: ctx.scene.dur };
}
const transparent = ctx => !!ctx.project.transparent;
function paintBg(ctx, X, L, { glowAt, tone } = {}) {
  if (transparent(ctx)) return;
  const { W, H, P } = L;
  X.fillStyle = tone || P.bg; X.fillRect(0, 0, W, H);
  const g = X.createRadialGradient(glowAt?.[0] ?? W * .5, glowAt?.[1] ?? H * .42, 0, W * .5, H * .45, Math.max(W, H) * .75);
  g.addColorStop(0, PM.withAlpha(P.acc, .16)); g.addColorStop(.5, PM.withAlpha(P.acc, .04)); g.addColorStop(1, 'rgba(0,0,0,0)');
  X.fillStyle = g; X.fillRect(0, 0, W, H);
}
/* توقيت الكلام الحقيقي: لو المشهد معه p.vt (ثانية كل كلمة من بداية المشهد) فالعنوان المطابق لنصه يطلع كلمة كلمة مع الصوت */
let VT = null;
/* عنوان عربي: كلمة كلمة تطلع من خط مخفي (بدون تقطيع الحروف — الاتصال سليم) */
function headline(ctx, X, str, x, y, { size, color, at = 0, lt, family = 'display', weight = 900, maxWidth, emph = [], align = 'center', exit = null, stagger = .07 } = {}) {
  const L = ctx.text.layout(X, str, { family, weight, size, maxWidth, lineHeight: 1.25 });
  const n = L.words.length, vt = VT && VT.text === str && VT.t.length === n ? VT.t : null;
  return ctx.text.drawLayout(X, L, x, y, { align, color, perWord: (i, w) => {
    const a = vt ? vt[i] : at + PM.stagger(i, n, { budget: Math.min(.5, stagger * n) });
    const k = EASE.expoOut(prog(lt, a, a + .55));
    if (k <= 0) return { skip: true };
    const out = exit != null ? EASE.in(prog(lt, exit + i * .03, exit + .3 + i * .03)) : 0;
    if (out >= 1) return { skip: true };
    return { clipUp: out > 0 ? 'out' : (k < 1 ? 'in' : null), dy: (1 - k) * size * 1.1 - out * size * 1.1, color: emph.includes(w) || emph.includes(i) ? ctx.P.acc : undefined };
  } });
}
const fitSize = (ctx, X, str, family, weight, maxW, maxS) => { let s = maxS; X.save(); for (; s > 18; s -= 4) { X.font = ctx.font(family, weight, s); if (X.measureText(str).width <= maxW) break; } X.restore(); return s; };
/* نص بتباعد حروف متحرك: الحجم والتباعد محسوبين حتى ما يتعدى العرض المتاح */
function trackFit(X, str, weight, maxW, maxS, ratio) {   // أكبر حجم يدخل مع تباعد نهائي = الحجم × ratio
  X.save(); try { X.letterSpacing = '0px'; } catch (e) { }
  X.font = `${weight} 100px Inter`; const per = X.measureText(str).width / 100, n = Math.max(1, str.length); X.restore();
  const size = Math.min(maxS, maxW / Math.max(.01, per + n * ratio));
  return { size, cap: Math.max(0, (maxW - per * size) / n) };   // cap: أقصى تباعد يبقى داخل العرض
}
function chip(ctx, X, str, cx, cy, { size = 40, bg, fg, k = 1, pad = .55 } = {}) {
  if (k <= 0) return;
  X.save(); X.font = ctx.font('body', 700, size); X.direction = 'rtl';
  const w = X.measureText(ctx.text.westernDigits(str)).width + size * pad * 2, h = size * 1.7;
  X.translate(cx, cy); X.scale(k, k); PM.softShadow(X, 24 * k, 10, .35);
  PM.rrect(X, -w / 2, -h / 2, w, h, h / 2); X.fillStyle = bg || ctx.P.acc; X.fill(); PM.noShadow(X);
  X.restore();
  ctx.text(X, str, cx, cy + size * .36 * k, { family: 'body', weight: 700, size: size * k, color: fg || darkC(ctx.P) });
}

/* ═════════════ A. كولاج (قصاصات، صحف، تمزيق، ملصقات، قلم) ═════════════ */
function collage(p) {
  return { id: p.id, setup(ctx) {
    const L = F(ctx, p), r = PM.rng(p.seed || 7);
    const items = [
      { kind: 'news', w: .62, h: .34, x: .5, y: .36, rot: -.05, at: .15 },
      { kind: 'photo', w: .4, h: .22, x: .31, y: .6, rot: .07, at: .55 },
      { kind: 'note', w: .32, h: .18, x: .64, y: .63, rot: -.09, at: .85 },
    ];
    if (L.land) { items[0] = { ...items[0], w: .42, h: .62, x: .33, y: .5 }; items[1] = { ...items[1], w: .3, h: .44, x: .7, y: .34 }; items[2] = { ...items[2], w: .26, h: .36, x: .72, y: .76 }; }
    this.items = items.map((it, i) => ({ ...it, seed: 11 + i * 7, jitter: r.range(-.02, .02) }));
    this.L = L;
  }, draw(t, lt, ctx) {
    const X = ctx.X, L = this.L, { W, H, u, P } = L, dur = L.dur;
    if (!transparent(ctx)) { X.fillStyle = mix(P.bg, P.ink, .08); X.fillRect(0, 0, W, H); for (let i = 0; i < 60; i++) { const r = PM.rng(i + 3); X.fillStyle = `rgba(0,0,0,${.05 + r() * .08})`; X.beginPath(); X.arc(r() * W, r() * H, 40 + r() * 160, 0, 7); X.fill(); } }
    // كاميرا تتنقّل بين القصاصات
    const it = this.items, cx = i => (it[i].x - .5) * W, cy = i => (it[i].y - .5) * H;
    // بالعرضي: زوم وانزياح أهدى حتى يبقى عنوان الصحيفة كامل داخل الإطار
    const cam = PM.camera(lt, L.land ? [{ at: 0, x: cx(0) * .6, y: 0, zoom: 1.3 }, { at: 1.2, x: cx(0) * .3, y: 0, zoom: 1.1, e: 'cinematic' },
      { at: 2.8, x: W * .045, y: -H * .01, zoom: 1.08, e: 'cinematic' }, { at: 4.4, x: W * .045, y: H * .02, zoom: 1.08, e: 'cinematic' }, { at: Math.max(5.6, dur - 1.4), x: 0, y: 0, zoom: 1, e: 'cinematic' }]
      : [{ at: 0, x: cx(0) * .6, y: cy(0) * .6, zoom: 1.35 }, { at: 1.2, x: cx(0) * .3, y: cy(0) * .3, zoom: 1.18, e: 'cinematic' },
      { at: 2.8, x: cx(1) * .55, y: cy(1) * .45, zoom: 1.22, e: 'cinematic' }, { at: 4.4, x: cx(2) * .55, y: cy(2) * .45, zoom: 1.22, e: 'cinematic' }, { at: Math.max(5.6, dur - 1.4), x: 0, y: 0, zoom: 1, e: 'cinematic' }], { handheld: L.q === 'fast' ? 0 : .6 });
    X.save(); PM.applyCam(X, cam, W, H);
    it.forEach((o, i) => {
      const w = o.w * W, h = o.h * (L.por ? H * .9 : H), x = o.x * W - w / 2, y = o.y * H - h / 2;
      const tr = i === 0 ? PM.combine(LIB.drop(lt, o.at, { height: H * .6, rest: .25 }), { r: o.rot }) : PM.combine(LIB.whipIn(lt, o.at, { dir: i % 2 ? 1 : -1, dist: W }), { r: o.rot + PM.pendulum(lt, o.at + .45, .06, 7, 3) });
      if (lt < o.at - .2) return;
      X.save(); PM.apply(X, tr, x + w / 2, y + h / 2);
      PM.softShadow(X, 40 * u, 22 * u, .55); PM.tornRect(X, x, y, w, h, o.seed, 10 * u);
      X.fillStyle = o.kind === 'news' ? mix(lightC(P), P.hi, .08) : o.kind === 'note' ? mix(P.hi, lightC(P), .3) : lightC(P); X.fill(); PM.noShadow(X);
      X.save(); PM.tornRect(X, x, y, w, h, o.seed, 10 * u); X.clip();
      if (o.kind === 'news') {               // صحيفة: ترويسة + عنوان + أعمدة رمادية (نص وهمي غير مقروء، مو أخبار مختلقة)
        X.fillStyle = darkC(P); X.fillRect(x + w * .06, y + h * .155, w * .88, 4 * u);
        ctx.text(X, p.masthead || 'الجريدة', x + w / 2, y + h * .06 + 6 * u, { family: 'kufi', weight: 900, size: h * .07, color: darkC(P), baseline: 'top' });
        const hs = Math.min(h * .14, fitSize(ctx, X, p.headline || 'عنوان', 'display', 900, w * .86, h * .14));
        headline(ctx, X, p.headline || 'عنوان الخبر', x + w / 2, y + h * .36, { size: hs, color: darkC(ctx.P), at: o.at + .5, lt, maxWidth: w * .88, emph: p.emph || [] });
        for (let c = 0; c < 3; c++) for (let l = 0; l < 7; l++) { X.fillStyle = PM.withAlpha(darkC(P), .28); X.fillRect(x + w * (.07 + c * .3), y + h * (.56 + l * .055), w * (.26 - (l === 6 ? .1 : 0)), h * .022); }
      } else if (o.kind === 'photo') {       // صورة مولّدة برمجياً (بلا صور أشخاص)
        const g = X.createLinearGradient(x, y, x, y + h); g.addColorStop(0, mix(P.clay, lightC(P), .15)); g.addColorStop(1, P.hi); X.fillStyle = g; X.fillRect(x + w * .05, y + h * .07, w * .9, h * .7);
        X.fillStyle = mix(P.clay, darkC(P), .7); X.beginPath(); X.moveTo(x + w * .05, y + h * .77); for (let k = 0; k <= 10; k++) X.lineTo(x + w * (.05 + k * .09), y + h * (.45 + .18 * Math.abs(Math.sin(k * 1.7)))); X.lineTo(x + w * .95, y + h * .77); X.fill();
        ctx.text(X, p.caption || '', x + w / 2, y + h * .9, { family: 'body', weight: 700, size: h * .08, color: darkC(P) });
      } else {
        ctx.text(X, p.note || '', x + w / 2, y + h * .55, { family: 'display', weight: 900, size: Math.min(h * .2, fitSize(ctx, X, p.note || '', 'display', 900, w * .8, h * .2)), color: darkC(P) });
      }
      X.restore();
      // شريط لاصق
      X.save(); X.translate(x + w * .5, y + 4 * u); X.rotate(-.06 + i * .05); X.fillStyle = PM.withAlpha(lightC(P), .62); X.fillRect(-w * .12, -14 * u, w * .24, 28 * u); X.restore();
      X.restore();
    });
    // تحديد بالقلم حول العنوان
    const n = it[0], nw = n.w * W, nh = n.h * (L.por ? H * .9 : H), ncx = n.x * W, ncy = n.y * H - nh / 2 + nh * .31;
    const k = prog(lt, 1.6, 2.3); if (k > 0) {
      const pts = []; for (let a = 0; a <= 1.08; a += .02) { const ang = -Math.PI * .85 + a * Math.PI * 2; pts.push([ncx + Math.cos(ang) * nw * .47 + PM.noise(a * 8, 3) * 6, ncy + Math.sin(ang) * nh * .14 + PM.noise(a * 8, 4) * 5]); }
      X.globalCompositeOperation = 'multiply'; ctx.drawPath(X, pts, EASE.out(k), { width: 9 * u, color: P.acc, cap: 'round' }); X.globalCompositeOperation = 'source-over';
    }
    // ورقة تغطي ثم تتمزّق (تمزيق الورق)
    const tear = p.tearAt ?? 0, tk = EASE.in(prog(lt, tear + .25, tear + .95));
    if (lt < tear + .95) {
      for (const side of [-1, 1]) {
        X.save(); X.translate(W / 2 + side * tk * W * .7, tk * H * .12); X.rotate(side * tk * .35);
        X.beginPath(); const r = PM.rng(91); X.moveTo(side * -W, -H); X.lineTo(0 - W / 2, -H);
        X.restore(); X.save(); X.translate(side * tk * W * .75, tk * H * .1); X.rotate(side * tk * .18);
        X.beginPath(); X.moveTo(side < 0 ? -10 : W + 10, -10);
        for (let yy = -10; yy <= H + 10; yy += 24) X.lineTo(W / 2 + (r() - .5) * 46 * u, yy);
        X.lineTo(side < 0 ? -10 : W + 10, H + 10); X.closePath();
        PM.softShadow(X, 30, 0, .6); X.fillStyle = mix(lightC(P), darkC(P), .06); X.fill(); PM.noShadow(X);
        X.restore();
      }
    }
    X.restore();
  } };
}

/* ═════════════ B. 3D (زجاج، معدن، إضاءة، ظلال، شعار، كاميرا) ═════════════ */
function three3d(p) {
  return { id: p.id, setup(ctx) {
    const L = this.L = F(ctx, p), { THREE } = ctx, cin = L.q === 'cinematic';
    const st = this.st = ctx.stage3D({ fov: L.por ? 38 : 30, camera: [0, 0.5, 11], env: 'room', tone: 'agx', exposure: p.exposure ?? 1, bloom: { strength: p.bloom ?? (cin ? .5 : .35), radius: .5, threshold: 1.35 } });
    const root = this.root = new THREE.Group(); root.scale.setScalar(p.scale3d || 1); root.position.set(...(p.offset3d || [0, .55, 0])); st.scene.add(root); const add = o => (root.add(o), o);
    st.renderer.shadowMap.enabled = true; st.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    const key = new THREE.DirectionalLight('#FFE9D6', 2.4); key.position.set(4, 7, 5); key.castShadow = true; key.shadow.mapSize.set(1024, 1024); key.shadow.radius = 6; st.add(key); // fixed-color
    const rim = new THREE.PointLight(L.P.acc, 40, 20); rim.position.set(-4, 2, -3); st.add(rim); this.rim = rim;
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.ShadowMaterial({ opacity: .35 })); floor.rotation.x = -Math.PI / 2; floor.position.y = -2.2; floor.receiveShadow = true; st.add(floor);
    const glass = new THREE.MeshPhysicalMaterial({ color: '#ffffff', roughness: .08, transmission: 1, thickness: .7, ior: 1.4, clearcoat: 1, envMapIntensity: .55, attenuationColor: new THREE.Color(L.P.acc), attenuationDistance: 3 }); // fixed-color
    const metal = new THREE.MeshPhysicalMaterial({ color: L.P.acc, metalness: 1, roughness: .22, envMapIntensity: 1.1, clearcoat: .6 });
    const core = this.core = new THREE.Mesh(new THREE.TorusKnotGeometry(.78, .25, 220, 32), metal); core.castShadow = true; add(core);
    const shell = this.shell = new THREE.Mesh(new ctx.RoundedBoxGeometry(2.3, 2.3, 2.3, 8, .4), glass); add(shell);
    // أيقونات تقنية تدور حوله
    this.icons = (p.icons || ['AI', '3D', 'FX', '60']).map((s, i) => {
      const g = new THREE.Group(), b = new THREE.Mesh(new ctx.RoundedBoxGeometry(.9, .9, .22, 4, .16), new THREE.MeshPhysicalMaterial({ color: i % 2 ? mix(L.P.bg, L.P.ink, .14) : L.P.acc, metalness: .3, roughness: .35, clearcoat: 1 }));
      b.castShadow = true; g.add(b); const tp = ctx.textPlane(s, { family: 'num', weight: 900, size: 120, height: .42, color: i % 2 ? L.P.acc : darkC(L.P) }); tp.position.z = .12; g.add(tp); add(g); return g;
    });
    if (p.title) { const tt = this.logo = ctx.extrudedText(p.title, { family: /[a-z]/i.test(p.title) ? 'num' : 'display', weight: 900, size: 220, height: p.titleH || (L.por ? .9 : .95), depth: .3, color: L.P.ink, sideColor: L.P.acc }); tt.position.set(0, p.titleY ?? (L.por ? -2.55 : -1.95), 1.2); st.add(tt); }
  }, draw(t, lt, ctx) {
    const X = ctx.X, L = this.L, dur = L.dur; paintBg(ctx, X, L);
    const intro = EASE.expoOut(prog(lt, 0, 1.4)), s = PM.springAt(lt, .1, 'soft');
    this.shell.scale.setScalar(Math.max(.001, s)); this.core.scale.setScalar(Math.max(.001, PM.springAt(lt, .35, 'bouncy')));
    this.shell.rotation.set(lt * .35, lt * .5 + (1 - intro) * 2, 0); this.core.rotation.set(lt * .9, lt * 1.2, lt * .3);
    this.icons.forEach((g, i) => { const a = lt * .7 + i * Math.PI / 2, k = PM.springAt(lt, .6 + i * .12, 'pop'), R = L.por ? 2.6 : 3.4;
      g.position.set(Math.cos(a) * R * k, Math.sin(lt * 1.3 + i) * .5 + .3, Math.sin(a) * R * k); g.rotation.y = -a + Math.PI / 2; g.scale.setScalar(Math.max(.001, k)); });
    if (this.logo) { const k = EASE.expoOut(prog(lt, 1.2, 2.2)); this.logo.scale.setScalar(Math.max(.001, k)); this.logo.rotation.y = (1 - k) * -1.2 + Math.sin(lt * .6) * .08; }
    this.rim.intensity = 30 + 30 * Math.sin(lt * 2) ** 2;
    const az = lerp(-.6, .35, EASE.cinematic(prog(lt, 0, dur))), dist = lerp(15, L.por ? 13 : 11, intro);
    this.st.orbit(az, .12 + .06 * Math.sin(lt * .4), dist, [0, L.por ? -.4 : -.15, 0]);
    this.st.draw(X);
    if (p.sub) headline(ctx, X, p.sub, L.W / 2, L.S.y + L.S.h * (L.por ? .1 : .08), { size: 64 * L.u, color: L.P.ink, at: 1.6, lt, family: 'body', weight: 700, maxWidth: L.S.w });
  } };
}

/* ═════════════ C. تايبوغرافي حركي (عربي + إنجليزي، مزامنة، إبراز، كشيدة، وزن ومسافات) ═════════════ */
function kinetic(p) {
  return { id: p.id, setup(ctx) { this.L = F(ctx, p); }, draw(t, lt, ctx) {
    const X = ctx.X, L = this.L, { W, H, u, P, S } = L; paintBg(ctx, X, L);
    const lines = p.lines || [];
    lines.forEach((ln, li) => {
      const at = ln.at ?? li * 1.2, end = ln.hold ? L.dur + 1 : (ln.end ?? (lines[li + 1]?.at ?? L.dur + 1) - .05); let size = (ln.size || 120) * u;
      if (lt < at - .1 || lt > end + .5) return;
      const y = S.y + S.h * (ln.y ?? (.3 + li * .18)), ex = ln.hold ? null : end - .1;
      if (ln.fx === 'kashida') {           // تمطيط بالكشيدة عند الوصلات الشرعية بس
        const k = EASE.expoInOut(prog(lt, at, at + .9)), out = ex != null ? prog(lt, ex, ex + .3) : 0;
        X.save(); X.globalAlpha = (1 - out) * clamp((lt - at) * 6);
        ctx.text.drawKashida(X, ln.text, W / 2, y, Math.min(S.w, ln.width ? ln.width * u : S.w * .95), { family: 'display', size, color: ln.color === 'acc' ? P.acc : P.ink }, k);
        X.restore(); return;
      }
      if (ln.fx === 'weight') {            // الوزن والمسافات يتغيرون (خط Cairo متغيّر 200→1000)
        const k = EASE.cinematic(prog(lt, at, at + 1.1)), wgt = Math.round(lerp(200, 1000, k) / 100) * 100;
        const Ly = ctx.text.layout(X, ln.text, { family: 'Cairo', weight: wgt, size, wordSpacing: lerp(3, 1, k) });
        ctx.text.drawLayout(X, Ly, W / 2, y, { color: P.ink, perWord: (i, w) => ({ alpha: clamp((lt - at) * 4) * (ex != null ? 1 - prog(lt, ex, ex + .3) : 1), color: (ln.emph || []).includes(w) ? P.acc : undefined }) });
        return;
      }
      if (ln.fx === 'letters') {           // لاتيني حرف حرف (العربي ما ينقطّع — يتحرك كلمة كلمة)
        const str = ln.text; X.save(); X.font = `900 ${size}px "Inter"`; X.direction = 'ltr'; X.textBaseline = 'alphabetic';
        try { X.letterSpacing = `${lerp(40, 4, EASE.expoOut(prog(lt, at, at + 1))) * u}px`; } catch (e) { }
        const tw = X.measureText(str).width; let x = W / 2 - tw / 2;
        for (let i = 0; i < str.length; i++) { const ch = str[i], cw = X.measureText(ch).width + (parseFloat(X.letterSpacing) || 0), a = at + i * .03, k = PM.springAt(lt, a, 'pop');
          const out = ex != null ? prog(lt, ex + i * .01, ex + .25 + i * .01) : 0;
          X.save(); X.translate(x + cw / 2, y); X.scale(1, Math.max(0, k)); X.globalAlpha = clamp(k) * (1 - out); X.fillStyle = (ln.color === 'acc') ? P.acc : P.ink; X.textAlign = 'center'; X.fillText(ch, 0, -out * size * .4); X.restore(); x += cw; }
        X.restore(); return;
      }
      if (ln.words) {                      // سطر متزامن مع الصوت: يبقى سطرًا واحدًا داخل منطقة الأمان، بقياس الخط الفعلي مو بعدد الحروف
        const w1 = ctx.text.layout(X, ln.text, { family: ln.family || 'display', weight: 900, size }).width; size *= Math.max(.55, Math.min(1, 1.96 * Math.min(W / 2 - S.x, S.x + S.w - W / 2) / w1));
      }
      const Ly = ctx.text.layout(X, ln.text, { family: ln.family || 'display', weight: 900, size, maxWidth: S.w, lineHeight: 1.2 }), n = Ly.words.length, beat = ln.words;
      ctx.text.drawLayout(X, Ly, W / 2, y, { color: P.ink, perWord: (i, w) => {
        const a = beat ? at + beat[i] : at + PM.stagger(i, n, { budget: Math.min(.6, .12 * n) });
        const isE = (ln.emph || []).includes(w), out = ex != null ? EASE.in(prog(lt, ex + i * .03, ex + .28 + i * .03)) : 0;
        if (lt < a || out >= 1) return { skip: true };
        if (ln.fx === 'slam' || isE) { const tr = LIB.slam(lt, a, { from: isE ? 2.6 : 1.8 }); return { scale: tr.s, alpha: tr.a * (1 - out), color: isE ? P.acc : undefined, blur: (tr.s - 1) * 6 }; }
        const k = EASE.expoOut(prog(lt, a, a + .5));
        return { clipUp: out > 0 ? 'out' : (k < 1 ? 'in' : null), dy: (1 - k) * size - out * size, rot: (1 - k) * -.08 };
      } });
      // خط إبراز تحت الكلمة المهمة
      if (ln.underline) { const ua = at + Math.max(.5, beat ? beat[beat.length - 1] + .2 : 0), k = prog(lt, ua, ua + .4); if (k > 0) { X.fillStyle = P.acc; const w = Ly.width * EASE.expoOut(k); X.fillRect(W / 2 + Ly.width / 2 - w, y + size * .25, w, 10 * u); } }
    });
  } };
}

/* ═════════════ D. UI (نوافذ، مؤشر، نقر، تكبير، قوائم، جهاز افتراضي) ═════════════ */
function ui(p) {
  return { id: p.id, setup(ctx) { this.L = F(ctx, p); }, draw(t, lt, ctx) {
    const X = ctx.X, L = this.L, { W, H, u, P, S } = L; paintBg(ctx, X, L);
    const phone = L.por, dw = phone ? Math.min(S.w * .78, S.h * .42) : S.w * .8, dh = phone ? dw * 2.05 : dw * .62;
    const dx = W / 2 - dw / 2, dy = phone ? S.y + S.h * .1 : H / 2 - dh / 2 + 20 * u;
    const btn = { x: dx + dw * .1, y: dy + dh * (phone ? .78 : .74), w: dw * .8, h: dh * (phone ? .075 : .1) };
    const clickAt = 2.2, zk = EASE.cinematic(prog(lt, 1.3, 2.0)) * (1 - EASE.cinematic(prog(lt, 4.2, 5.0)));
    const cam = { x: (btn.x + btn.w / 2 - W / 2) * zk * .8, y: (btn.y - btn.h * 2 - H / 2) * zk * .8, zoom: 1 + zk * .45, rot: 0 };
    const enter = EASE.expoOut(prog(lt, 0, .9));
    X.save(); PM.applyCam(X, cam, W, H); X.translate(0, (1 - enter) * H * .3); X.globalAlpha = enter;
    // الجهاز
    PM.softShadow(X, 60 * u, 30 * u, .6); PM.rrect(X, dx - 14 * u, dy - 14 * u, dw + 28 * u, dh + 28 * u, phone ? 70 * u : 26 * u); X.fillStyle = '#0B0B0B'; X.fill(); PM.noShadow(X); // fixed-color
    X.strokeStyle = '#3A3A3A'; X.lineWidth = 3 * u; X.stroke(); // fixed-color
    X.save(); PM.rrect(X, dx, dy, dw, dh, phone ? 56 * u : 14 * u); X.clip();
    const img = p.shot && ctx.img(p.shot);
    if (img) X.drawImage(img, dx, dy, dw, dh);          // لقطة حقيقية لو متوفرة
    else {                                             // واجهة توضيحية (تطبيق وهمي معلن)
      X.fillStyle = mix(P.bg, P.ink, .05); X.fillRect(dx, dy, dw, dh);
      X.fillStyle = mix(P.bg, P.ink, .09); X.fillRect(dx, dy, dw, dh * .1);
      ctx.text(X, p.appName || 'تطبيق تجريبي', dx + dw / 2, dy + dh * .068, { family: 'body', weight: 700, size: dh * .032, color: P.ink });
      const rows = p.rows || ['مشروع جديد', 'الإعدادات', 'القوالب', 'التصدير'];
      rows.forEach((r, i) => { const k = EASE.expoOut(prog(lt, .5 + i * .08, 1 + i * .08)), y = dy + dh * (.15 + i * .135);
        X.save(); X.globalAlpha *= k; X.translate((1 - k) * 60 * u, 0); PM.rrect(X, dx + dw * .06, y, dw * .88, dh * .11, 18 * u); X.fillStyle = mix(P.bg, P.ink, .12); X.fill();
        X.fillStyle = i === 0 ? P.acc : mix(P.bg, P.ink, .3); X.beginPath(); X.arc(dx + dw * .84, y + dh * .055, dh * .025, 0, 7); X.fill();
        ctx.text(X, r, dx + dw * .76, y + dh * .068, { family: 'body', weight: 700, size: dh * .03, color: P.ink, align: 'right' }); X.restore(); });
      // الزر يُضغط
      const press = 1 - .06 * Math.sin(clamp(prog(lt, clickAt, clickAt + .22)) * Math.PI);
      X.save(); X.translate(btn.x + btn.w / 2, btn.y + btn.h / 2); X.scale(press, press); PM.rrect(X, -btn.w / 2, -btn.h / 2, btn.w, btn.h, btn.h / 2); X.fillStyle = P.acc; X.fill(); X.restore();
      ctx.text(X, p.button || 'إنشاء', btn.x + btn.w / 2, btn.y + btn.h * .64, { family: 'body', weight: 700, size: btn.h * .42, color: darkC(ctx.P) });
      // قائمة تنفتح بعد النقر
      const mk = EASE.expoOut(prog(lt, clickAt + .2, clickAt + .7)), menu = p.menu || ['فيديو 9:16', 'فيديو 16:9', 'خلفية شفافة'];
      if (mk > 0) { const mh = dh * .07 * menu.length + dh * .02, mx = btn.x, my = btn.y - mh - dh * .02;
        X.save(); X.globalAlpha *= mk; X.translate(0, (1 - mk) * 40 * u); PM.softShadow(X, 30, 12, .5); PM.rrect(X, mx, my, btn.w, mh, 22 * u); X.fillStyle = mix(P.bg, P.ink, .16); X.fill(); PM.noShadow(X);
        menu.forEach((m, i) => { const k = EASE.out(prog(lt, clickAt + .35 + i * .07, clickAt + .7 + i * .07)); ctx.text(X, m, mx + btn.w * .9, my + dh * (.055 + i * .07), { family: 'body', weight: 700, size: dh * .028, color: i === 1 ? P.acc : P.ink, align: 'right', alpha: k }); });
        X.restore(); }
    }
    X.restore();
    // مؤشر الماوس على مسار منحني + تموّج النقرة
    const path = [[dx + dw * 1.1, dy + dh * 1.05], [dx + dw * .9, dy + dh * .6], [btn.x + btn.w * .6, btn.y + btn.h * .55]];
    const ck = EASE.cinematic(prog(lt, .9, clickAt - .05)), seg = ck < .5 ? 0 : 1, sk = ck < .5 ? ck * 2 : (ck - .5) * 2;
    const mx = lerp(path[seg][0], path[seg + 1][0], sk), my = lerp(path[seg][1], path[seg + 1][1], sk) + Math.sin(ck * Math.PI) * -30 * u;
    const rp = prog(lt, clickAt, clickAt + .6); if (rp > 0 && rp < 1) { X.strokeStyle = PM.withAlpha(P.acc, 1 - rp); X.lineWidth = 6 * u; X.beginPath(); X.arc(mx, my, 20 * u + rp * 90 * u, 0, 7); X.stroke(); }
    X.save(); X.translate(mx, my); const cs = 1 - .15 * Math.sin(clamp(prog(lt, clickAt, clickAt + .2)) * Math.PI); X.scale(cs * 1.4 * u, cs * 1.4 * u);
    X.beginPath(); X.moveTo(0, 0); X.lineTo(0, 34); X.lineTo(9, 26); X.lineTo(16, 40); X.lineTo(22, 37); X.lineTo(15, 23); X.lineTo(27, 23); X.closePath(); X.fillStyle = '#fff'; X.fill(); X.strokeStyle = '#000'; X.lineWidth = 2; X.stroke(); X.restore(); // fixed-color
    X.restore();
    // إبراز الميزة
    const hk = prog(lt, 2.6, 3.2); if (hk > 0) chip(ctx, X, p.feature || 'ميزة جديدة', W / 2, S.y + S.h * (phone ? .03 : .04), { size: 44 * u, k: PM.springAt(lt, 2.6, 'pop') });
    if (!p.shot) ctx.text(X, 'واجهة توضيحية', W / 2, S.y + S.h - 6 * u, { family: 'body', weight: 400, size: 24 * u, color: P.mut });
  } };
}

/* ═════════════ E. إنفوجرافيك (عداد، نسب، أعمدة، دائرة، مصدر) ═════════════ */
function infographic(p) {
  return { id: p.id, setup(ctx) { this.L = F(ctx, p); }, draw(t, lt, ctx) {
    const X = ctx.X, L = this.L, { W, H, u, P, S } = L; paintBg(ctx, X, L);
    const d = p.data || {}, land = !L.por;
    headline(ctx, X, p.title || '', W / 2, S.y + 80 * u, { size: 70 * u, color: P.ink, at: 0, lt, maxWidth: S.w });
    // العداد
    if (d.counter) { const c = d.counter, k = EASE.expoOut(prog(lt, .4, 2)), v = c.value * k, solo = !d.bars && !d.donut, cx = land && !solo ? S.x + S.w * .8 : W / 2, cy = solo ? S.y + S.h * .45 : land ? S.y + S.h * .36 : S.y + S.h * .23;
      ctx.text(X, (c.prefix || '') + ctx.num(v, c.decimals || 0) + (c.suffix || ''), cx, cy, { family: 'num', weight: 900, size: (solo ? 260 : 170) * u, color: P.acc, dir: 'ltr', shadow: { blur: 40, y: 0, color: PM.withAlpha(P.acc, .45) } });
      if (c.label) headline(ctx, X, c.label, cx, cy + 90 * u, { size: fitSize(ctx, X, c.label, 'body', 700, (land ? S.w * .36 : S.w * .9) * .92, 50 * u), color: P.ink, at: .8, lt, family: 'body', weight: 700, maxWidth: land ? S.w * .36 : S.w * .9 }); }
    // دائرة نسبة
    if (d.donut) { const dn = d.donut, cx = land ? S.x + S.w * .8 : S.x + S.w * .27, cy = land ? S.y + S.h * .66 : S.y + S.h * .5, R = (land ? 92 : 120) * u, k = EASE.cinematic(prog(lt, 1, 2.6)) * dn.value / 100;
      X.lineWidth = 34 * u; X.lineCap = 'round'; X.strokeStyle = PM.withAlpha(P.ink, .12); X.beginPath(); X.arc(cx, cy, R, 0, 7); X.stroke();
      X.strokeStyle = P.acc; X.beginPath(); X.arc(cx, cy, R, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * k); X.stroke();
      ctx.text(X, Math.round(k * 100) + '%', cx, cy + R * .2, { family: 'num', weight: 900, size: R * .56, color: P.ink, dir: 'ltr' });
      ctx.text(X, dn.label || '', cx, cy + R + 62 * u, { family: 'body', weight: 700, size: 34 * u, color: P.ink, alpha: clamp((lt - 1.4) * 3), maxWidth: R * 2.6 }); }
    // أعمدة مقارنة (تكبر بزنبرك + تتابع)
    if (d.bars) { const bs = d.bars, mx = Math.max(...bs.map(b => b.value)), bx = land ? S.x : S.x + S.w * .5, bw = land ? S.w * .55 : S.w * .5, by = land ? S.y + S.h * .2 : S.y + S.h * .36, gh = (land ? S.h * .58 : S.h * .3) / bs.length;
      bs.forEach((b, i) => { const k = Math.max(0, PM.springAt(lt, 1.2 + i * .12, 'soft')), y = by + i * gh, w = (bw * .62) * b.value / mx * k;
        X.fillStyle = PM.withAlpha(P.ink, .08); PM.rrect(X, bx, y + gh * .45, bw * .62, gh * .32, gh * .16); X.fill();
        X.fillStyle = i === bs.findIndex(z => z.value === mx) ? P.acc : P.mut; PM.rrect(X, bx + bw * .62 - w, y + gh * .45, w, gh * .32, gh * .16); X.fill();
        ctx.text(X, b.label, bx + bw, y + gh * .7, { family: 'body', weight: 700, size: Math.min(36 * u, gh * .3), color: P.ink, align: 'right', alpha: clamp((lt - 1.1 - i * .1) * 4) });
        const inside = w > bw * .3; ctx.text(X, ctx.num(b.value * clamp(k)) + (b.suffix || ''), inside ? bx + bw * .62 - w + 18 * u : bx + bw * .62 - w - 12 * u, y + gh * .7, { family: 'num', weight: 900, size: Math.min(32 * u, gh * .28), color: inside ? darkC(ctx.P) : P.ink, align: inside ? 'left' : 'right', dir: 'ltr', alpha: clamp(k) }); }); }
    // خط زمني
    if (d.timeline) { const tl = d.timeline, y = land ? S.y + S.h * .95 : S.y + S.h * .86, k = EASE.cinematic(prog(lt, 2, 3.6));
      X.strokeStyle = P.acc; X.lineWidth = 6 * u; X.beginPath(); X.moveTo(S.x + S.w * .95, y); X.lineTo(S.x + S.w * .95 - S.w * .9 * k, y); X.stroke();
      tl.forEach((e, i) => { const x = S.x + S.w * .95 - S.w * .9 * (i / Math.max(1, tl.length - 1)), kk = PM.springAt(lt, 2 + i * .4, 'pop');
        X.fillStyle = P.acc; X.beginPath(); X.arc(x, y, 14 * u * Math.max(0, kk), 0, 7); X.fill();
        ctx.text(X, e, x, y - 34 * u, { family: 'body', weight: 700, size: 30 * u, color: P.ink, alpha: clamp(kk) }); }); }
    if (p.source) ctx.text(X, p.source, W / 2, S.y + S.h + 42 * u, { family: 'body', weight: 400, size: 26 * u, color: P.mut, alpha: clamp((lt - 1) * 2) });
  } };
}

/* ═════════════ F. إعلان منتج (3D، مميزات، قبل/بعد، سعر، دعوة) ═════════════ */
function product(p) {
  return { id: p.id, setup(ctx) {
    const L = this.L = F(ctx, p), { THREE } = ctx;
    const st = this.st = ctx.stage3D({ fov: 30, camera: [0, 0, 12], env: 'room', tone: 'agx', bloom: { strength: .5, radius: .6, threshold: 1.1 } });
    const face = document.createElement('canvas'); face.width = 640; face.height = 860; const F2 = face.getContext('2d');
    F2.fillStyle = darkC(L.P); F2.fillRect(0, 0, 640, 860); const g = F2.createLinearGradient(0, 0, 640, 860); g.addColorStop(0, PM.withAlpha(L.P.acc, .9)); g.addColorStop(1, PM.withAlpha(L.P.acc, .2)); F2.fillStyle = g; F2.fillRect(0, 520, 640, 340);
    F2.fillStyle = lightC(L.P); F2.font = '900 64px Inter'; F2.textAlign = 'center'; F2.fillText(p.boxTitle || 'PRODUCT', 320, 300); F2.font = '600 34px Inter'; F2.fillStyle = L.P.acc; F2.fillText(p.boxSub || '', 320, 360);
    const tex = new THREE.CanvasTexture(face); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
    const side = new THREE.MeshPhysicalMaterial({ color: mix(L.P.bg, L.P.ink, .1), roughness: .35, metalness: .4, clearcoat: 1 });
    const mats = [side, side, side, side, new THREE.MeshPhysicalMaterial({ map: tex, roughness: .3, clearcoat: 1 }), side];
    const box = this.box = new THREE.Mesh(new ctx.RoundedBoxGeometry(2.1, 2.85, .7, 6, .1), mats); st.add(box);
    const ring = this.ring = new THREE.Mesh(new THREE.TorusGeometry(2.6, .03, 16, 160), new THREE.MeshBasicMaterial({ color: new THREE.Color(L.P.acc).multiplyScalar(3), toneMapped: false })); ring.rotation.x = Math.PI / 2.2; st.add(ring);
    const pl = new THREE.Mesh(new THREE.CylinderGeometry(1.9, 2.05, .26, 96), new THREE.MeshPhysicalMaterial({ color: mix(L.P.bg, L.P.ink, .07), roughness: .2, metalness: .6, clearcoat: 1 })); pl.position.y = -1.85; st.add(pl); this.pl = pl;
  }, draw(t, lt, ctx) {
    const X = ctx.X, L = this.L, { W, H, u, P, S } = L; paintBg(ctx, X, L, { glowAt: [W / 2, H * .5] });
    const T1 = p.featAt ?? 1.2, T2 = p.baAt ?? 4, T3 = p.priceAt ?? 6.3;
    const vis = 1 - EASE.inOut(prog(lt, T2 - .3, T2 + .2)) + EASE.inOut(prog(lt, T3 - .3, T3 + .2));
    const k = PM.springAt(lt, 0, 'soft');
    this.box.rotation.set(.08, -1.4 + EASE.cinematic(prog(lt, 0, 2)) * 1.4 + Math.sin(lt * .8) * .25 + (lt > T3 ? (lt - T3) * .2 : 0), 0);
    this.box.position.y = .2 + Math.sin(lt * 1.6) * .08; this.box.scale.setScalar(Math.max(.001, k * vis));
    this.ring.scale.setScalar(Math.max(.001, EASE.expoOut(prog(lt, .3, 1.3)) * vis)); this.ring.rotation.z = lt * .6;
    this.st.orbit(0, .1, lerp(18, L.por ? 15.5 : 12.5, EASE.expoOut(prog(lt, 0, 1.5))), [0, -.2, 0]); this.pl.scale.setScalar(Math.max(.001, vis));
    this.st.draw(X);
    // لمعة ضوء على المنتج
    if (lt < T2) PM.glow(X, W / 2 + Math.sin(lt * 2) * 120 * u, H * .45, 260 * u, P.acc, .25);
    // المميزات
    (p.features || []).forEach((f, i) => { const n = p.features.length, a = T1 + i * .35, kk = PM.springAt(lt, a, 'pop') * (1 - EASE.in(prog(lt, T2 - .4, T2 - .1)));
      const side = i % 2 ? 1 : -1, row = (i + .5) / n;
      chip(ctx, X, f, W / 2 + side * S.w * .3 + Math.sin(lt * 1.3 + i) * 8 * u, S.y + S.h * (.2 + row * .6), { size: 38 * u, k: kk, bg: i % 2 ? P.acc : lightC(ctx.P) }); });
    // قبل / بعد بشريحة تمسح
    const bk = prog(lt, T2, T3); if (bk > 0 && bk < 1) {
      const a = EASE.expoOut(prog(lt, T2, T2 + .4)) * (1 - EASE.in(prog(lt, T3 - .35, T3))), split = W * (1 - EASE.cinematic(prog(lt, T2 + .5, T3 - .6)));
      X.save(); X.globalAlpha = a; const bx = S.x, by = H / 2 - S.h * .22, bw = S.w, bh = S.h * .44;
      PM.rrect(X, bx, by, bw, bh, 30 * u); X.fillStyle = mix(P.bg, P.ink, .12); X.fill();
      ctx.text(X, p.before || 'قبل', bx + bw / 2, by + bh / 2 + 20 * u, { family: 'body', weight: 700, size: 60 * u, color: P.mut });
      X.save(); X.beginPath(); X.rect(split, by, W - split, bh); X.clip(); PM.rrect(X, bx, by, bw, bh, 30 * u); const g = X.createLinearGradient(bx, by, bx + bw, by + bh); g.addColorStop(0, P.acc); g.addColorStop(1, lightC(P)); X.fillStyle = g; X.fill();
      headline(ctx, X, p.after || 'بعد', bx + bw / 2, by + bh / 2 + 24 * u, { size: 76 * u, color: darkC(ctx.P), at: T2 + .6, lt }); X.restore();
      X.fillStyle = lightC(P); X.fillRect(split - 3 * u, by - 10 * u, 6 * u, bh + 20 * u); X.restore();
      ctx.text(X, 'قبل', bx + bw * .12, by - 24 * u, { family: 'body', weight: 700, size: 34 * u, color: P.mut, alpha: a }); ctx.text(X, 'بعد', bx + bw * .88, by - 24 * u, { family: 'body', weight: 700, size: 34 * u, color: P.acc, alpha: a });
    }
    // السعر والدعوة
    if (lt > T3) { chip(ctx, X, p.price || '', W / 2, S.y + S.h * (L.por ? .1 : .1), { size: 64 * u, k: PM.springAt(lt, T3 + .1, 'bouncy'), bg: P.acc });
      const ck = PM.springAt(lt, T3 + .5, 'pop'), press = 1 - .07 * Math.sin(clamp(prog(lt, T3 + 1.3, T3 + 1.5)) * Math.PI);
      chip(ctx, X, p.cta || 'جرّبه الآن', W / 2, S.y + S.h * .93, { size: 48 * u, k: ck * press, bg: lightC(ctx.P) });
      if (lt > T3 + 1.3) PM.particles(X, lt, { kind: 'burst', at: T3 + 1.3, origin: [W / 2, S.y + S.h * .93], W, H, n: 40, color: P.acc, seed: 5 }); }
  } };
}

/* ═════════════ G. بارالاكس 2.5D (طبقات بعمق، كاميرا، ضباب، جزيئات) ═════════════ */
function parallax(p) {
  return { id: p.id, setup(ctx) { this.L = F(ctx, p); }, draw(t, lt, ctx) {
    const X = ctx.X, L = this.L, { W, H, u, P, dur } = L;
    const cam = PM.camera(lt, [{ at: 0, x: -W * .08, y: 0, zoom: 1.02 }, { at: dur, x: W * .08, y: -H * .03, zoom: 1.22, e: 'float' }], { handheld: L.q === 'fast' ? 0 : .3 });
    const ridge = (seed, base, amp, col, z, fog) => ({ z, draw: X2 => {
      X2.fillStyle = col; X2.beginPath(); X2.moveTo(-W * .5, H * 1.5); for (let x = -W * .5; x <= W * 1.5; x += 12) { const n = PM.noise(x / (300 * u), seed) * .6 + PM.noise(x / (90 * u), seed + 9) * .25; X2.lineTo(x, H * base - n * H * amp); } X2.lineTo(W * 1.5, H * 1.5); X2.fill();
      if (fog) { const g = X2.createLinearGradient(0, H * (base - amp), 0, H * (base + .1)); g.addColorStop(0, PM.withAlpha(lightC(P), 0)); g.addColorStop(1, PM.withAlpha(lightC(P), fog)); X2.fillStyle = g; X2.fillRect(-W, H * (base - amp), W * 3, H * .5); } } });
    const img = p.layers && p.layers.map(n => ctx.img(n));
    const layers = img && img.every(Boolean) ? img.map((im, i) => ({ z: (img.length - 1 - i) * 1.4, draw: X2 => { const s = Math.max(W / im.width, H / im.height) * 1.12; X2.drawImage(im, W / 2 - im.width * s / 2, H / 2 - im.height * s / 2, im.width * s, im.height * s); } })) : [
      { z: 8, draw: X2 => { const g = X2.createLinearGradient(0, 0, 0, H); g.addColorStop(0, darkC(P)); g.addColorStop(.55, P.clay); g.addColorStop(.75, P.hi); X2.fillStyle = g; X2.fillRect(-W, -H, W * 3, H * 3); } },
      { z: 6, draw: X2 => { const sy = H * (.5 + .05 * Math.sin(lt * .2)); PM.glow(X2, W * .62, sy, 420 * u, mix(P.hi, lightC(P), .5), .5); X2.fillStyle = mix(P.hi, lightC(P), .75); X2.beginPath(); X2.arc(W * .62, sy, 90 * u, 0, 7); X2.fill(); } },
      ridge(1, .58, .16, mix(P.clay, darkC(P), .45), 4, .25), ridge(2, .66, .14, mix(P.clay, darkC(P), .65), 2.4, .2), ridge(3, .76, .12, mix(P.clay, darkC(P), .8), 1.2, .12),
      { z: 0, draw: X2 => { X2.fillStyle = mix(P.clay, darkC(P), .93); X2.beginPath(); X2.moveTo(-W * .2, H * 1.2); for (let x = -W * .2; x <= W * 1.2; x += 10) X2.lineTo(x, H * .88 - Math.abs(PM.noise(x / (60 * u), 21)) * H * .08 - (x < W * .25 ? (W * .25 - x) * .6 : 0)); X2.lineTo(W * 1.2, H * 1.2); X2.fill(); } },
    ];
    // العنوان بين الطبقات (خلف المقدمة) — عمق حقيقي
    const titleZ = 1.8; const tLayer = { z: titleZ, draw: () => headline(ctx, X, p.title || '', W / 2, H * (L.por ? .36 : .34), { size: (L.por ? 130 : 120) * u, color: lightC(ctx.P), at: .6, lt, maxWidth: L.S.w }) };
    if (!transparent(ctx)) { X.fillStyle = darkC(P); X.fillRect(0, 0, W, H); }
    PM.parallax(X, W, H, cam, [...layers, tLayer]);
    PM.particles(X, lt, { kind: 'dust', n: L.q === 'fast' ? 30 : 90, W, H, color: mix(P.hi, lightC(P), .6), seed: 4 });
    if (p.sub) ctx.text(X, p.sub, W / 2, H * (L.por ? .36 : .34) + 115 * u, { family: 'body', weight: 700, size: 52 * u, color: lightC(ctx.P), alpha: clamp((lt - 1.4) * 2), shadow: { blur: 18, y: 4, color: 'rgba(0,0,0,.5)' } });
  } };
}

/* ═════════════ H. سينمائي (عنوان، توهج، ضباب، جمر، عدسة، أشرطة) ═════════════ */
function cinematic(p) {
  return { id: p.id, setup(ctx) { this.L = F(ctx, p); }, draw(t, lt, ctx) {
    const X = ctx.X, L = this.L, { W, H, u, P, S, dur } = L;
    if (!transparent(ctx)) { X.fillStyle = mix(darkC(P), '#000000', .45); X.fillRect(0, 0, W, H); } // fixed-color
    const push = 1 + .08 * EASE.float(prog(lt, 0, dur));
    X.save(); X.translate(W / 2, H / 2); X.scale(push, push); X.translate(-W / 2, -H / 2);
    // ضباب طبقات fbm
    for (let i = 0; i < (L.q === 'fast' ? 5 : 12); i++) { const r = PM.rng(i + 40), x = (r() * W * 1.4 - W * .2 + lt * (20 + r() * 40) * u) % (W * 1.4) - W * .2, y = H * (.35 + r() * .45);
      const g = X.createRadialGradient(x, y, 0, x, y, (300 + r() * 400) * u); g.addColorStop(0, PM.withAlpha(P.acc, .05 + r() * .05)); g.addColorStop(1, 'rgba(0,0,0,0)'); X.fillStyle = g; X.fillRect(0, 0, W, H); }
    PM.particles(X, lt, { kind: 'embers', n: L.q === 'fast' ? 25 : 70, W, H, color: P.hi || P.hi, seed: 9 });
    // العنوان: يظهر من الضوء مع لمعة
    const tk = EASE.cinematic(prog(lt, .5, 2.2)), TF = trackFit(X, p.title || '', 900, S.w / 1.08, (L.por ? 120 : 150) * u, .015), size = TF.size;   // 1.08 = أقصى زوم للكاميرا
    X.save(); X.font = `900 ${size}px Inter`; X.textAlign = 'center'; X.direction = 'ltr';
    try { X.letterSpacing = `${Math.min(TF.cap, lerp(30, 2, tk) * u)}px`; } catch (e) { }
    X.globalAlpha = tk; X.shadowColor = PM.withAlpha(P.acc, .9); X.shadowBlur = 50 * u * (1 - tk * .5);
    const g = X.createLinearGradient(0, H * .45 - size, 0, H * .45); g.addColorStop(0, mix(lightC(P), '#ffffff', .5)); g.addColorStop(1, lightC(P)); X.fillStyle = g; // fixed-color
    X.fillText(p.title || '', W / 2, H * .47); X.shadowBlur = 0;
    const tw = X.measureText(p.title || '').width, lk = prog(lt, 2.2, 3.4);
    if (lk > 0 && lk < 1) {                               // لمعة داخل الحروف نفسها (مو مستطيل فوقها)
      const lx = lerp(W / 2 - tw * .9, W / 2 + tw * .9, lk), lg = X.createLinearGradient(lx - tw * .18, 0, lx + tw * .18, 0);
      lg.addColorStop(0, PM.withAlpha(P.acc, 0)); lg.addColorStop(.5, P.acc); lg.addColorStop(1, PM.withAlpha(P.acc, 0)); X.fillStyle = lg; X.fillText(p.title || '', W / 2, H * .47);
    }
    X.restore();
    if (p.sub) { const sk = EASE.expoOut(prog(lt, 2, 3)); const sub = p.sub.toUpperCase(), SF = trackFit(X, sub, 600, S.w * .94 / 1.08, 44 * u, .27); X.save(); X.font = `600 ${SF.size}px Inter`; X.textAlign = 'center'; try { X.letterSpacing = `${Math.min(SF.cap, lerp(.9, .27, sk) * SF.size)}px`; } catch (e) { } X.globalAlpha = sk; X.fillStyle = P.acc; X.fillText(sub, W / 2, H * .47 + 90 * u); X.restore(); }
    if (p.arabic) headline(ctx, X, p.arabic, W / 2, p.title ? H * .47 + (L.por ? 200 : 180) * u : H * .5, { size: (p.title ? 58 : 104) * u, color: lightC(ctx.P), at: p.title ? 2.6 : .5, lt, family: p.title ? 'body' : 'display', weight: p.title ? 700 : 900, maxWidth: S.w, emph: p.emph || [] });
    X.restore();
    // وهج عدسة يعبر
    PM.lensFlare(X, lerp(-W * .1, W * 1.1, EASE.float(prog(lt, 1.6, 4.2))), H * .43, W, H, Math.sin(clamp(prog(lt, 1.6, 4.2)) * Math.PI) * .8);
    // أشرطة سينمائية
    if (!transparent(ctx)) { const bh = (L.por ? H * .07 : H * .1) * EASE.expoOut(prog(lt, 0, 1)); X.fillStyle = '#000'; X.fillRect(0, 0, W, bh); X.fillRect(0, H - bh, W, bh); } // fixed-color
  } };
}

/* ═════════════ I. شرح (مخطط، أسهم، روابط، تتبع الخطوة) ═════════════ */
function explainer(p) {
  return { id: p.id, setup(ctx) { this.L = F(ctx, p); }, draw(t, lt, ctx) {
    const X = ctx.X, L = this.L, { W, H, u, P, S } = L; paintBg(ctx, X, L);
    const steps = p.steps || [], n = steps.length, step = p.stepDur || Math.max(.9, (L.dur - 1.6) / n);
    // تخطيط: عمودي متعرّج بالطولي، أفقي بالعرضي (من اليمين لليسار)
    const pos = steps.map((_, i) => L.por ? [S.x + S.w * (i % 2 ? .3 : .7), S.y + S.h * (.27 + i * (.46 / Math.max(1, n - 1)))] : [S.x + S.w * (.9 - i * (.8 / Math.max(1, n - 1))), S.y + S.h * (i % 2 ? .62 : .44)]);
    const active = clamp(Math.floor((lt - .4) / step), 0, n - 1), fk = EASE.cinematic(prog(lt, .4 + active * step, .4 + active * step + .5));
    const cx = pos[active][0], cy = pos[active][1], pz = L.q === 'fast' ? 1 : 1.12;
    const cam = { x: (cx - W / 2) * .2, y: (cy - H / 2) * (L.por ? .08 : .2), zoom: L.por ? 1 + (pz - 1) * .5 : pz, rot: 0 };
    headline(ctx, X, p.title || '', W / 2, S.y + 75 * u, { size: 62 * u, color: P.ink, at: 0, lt, maxWidth: S.w });
    X.save(); PM.applyCam(X, cam, W, H);
    for (let i = 0; i < n - 1; i++) {                     // أسهم ترتسم + نبضة بيانات تمشي عليها
      const a = pos[i], b = pos[i + 1], s0 = .4 + (i + 1) * step - .45, k = EASE.inOut(prog(lt, s0, s0 + .45));
      if (k <= 0) continue;
      const mid = [(a[0] + b[0]) / 2 + (L.por ? 0 : 0), (a[1] + b[1]) / 2 + (L.por ? 0 : -60 * u)];
      const pts = []; for (let j = 0; j <= 30; j++) { const s = j / 30; pts.push([(1 - s) ** 2 * a[0] + 2 * (1 - s) * s * mid[0] + s * s * b[0], (1 - s) ** 2 * a[1] + 2 * (1 - s) * s * mid[1] + s * s * b[1]]); }
      ctx.drawPath(X, pts, k, { width: 6 * u, color: PM.withAlpha(P.acc, .8), cap: 'round', tip: { r: 8 * u, color: P.acc } });
      const pk = ((lt - s0) * .8) % 1; if (k >= 1) { const idx = Math.floor(pk * 30); PM.glow(X, pts[idx][0], pts[idx][1], 30 * u, P.acc, .9); }
    }
    steps.forEach((s, i) => {
      const a = .4 + i * step, k = PM.springAt(lt, a, 'pop'); if (k <= .001) return;
      const [x, y] = pos[i], R = (L.por ? 82 : 74) * u * Math.min(1, 4 / Math.max(4, n)), on = i === active;
      X.save(); X.translate(x, y); X.scale(Math.max(0, k), Math.max(0, k));
      if (on) PM.glow(X, 0, 0, R * 2.2, P.acc, .35 * fk);
      X.fillStyle = on ? P.acc : mix(P.bg, P.ink, .12); X.beginPath(); X.arc(0, 0, R, 0, 7); X.fill(); X.strokeStyle = PM.withAlpha(P.acc, .6); X.lineWidth = 4 * u; X.stroke();
      X.restore();
      ctx.text(X, s.icon || String(i + 1), x, y + R * .32 * k, { family: 'num', weight: 900, size: R * .9 * k, color: on ? darkC(ctx.P) : P.ink, dir: 'ltr' });
      ctx.text(X, s.label, x, y + R + 52 * u, { family: 'body', weight: 700, size: 40 * u, color: on ? P.acc : P.ink, alpha: clamp((lt - a - .15) * 4), maxWidth: L.por ? S.w * .5 : S.w * .26 });
    });
    X.restore();
    if (steps[active]?.note) { const nk = fk; ctx.text(X, steps[active].note, W / 2, S.y + S.h - 20 * u, { family: 'body', weight: 400, size: 36 * u, color: P.ink, alpha: nk, maxWidth: S.w }); }
  } };
}

/* ═════════════ J. هجين (كولاج + 3D + تايبوغرافي + UI بمشهد واحد) ═════════════ */
function hybrid(p) {
  const C = collage({ ...p, tearAt: -5 }), T = three3d({ ...p, title: null, sub: null, scale3d: .62, offset3d: [0, .1, 0], bloom: 0, exposure: .8 }), K = kinetic({ ...p });
  return { id: p.id, async setup(ctx) { C.setup.call(this.c = {}, ctx); T.setup.call(this.t = {}, ctx); K.setup.call(this.k = {}, ctx); this.L = F(ctx, p); }, draw(t, lt, ctx) {
    const X = ctx.X, L = this.L, { W, H, u, P, S } = L;
    C.draw.call(this.c, t, lt, ctx);                                 // خلفية كولاج
    X.fillStyle = PM.withAlpha(darkC(P), .55 * EASE.out(prog(lt, 2.4, 3.2))); X.fillRect(0, 0, W, H);
    const over = new Proxy(ctx, { get: (o, k) => k === 'project' ? { ...o.project, transparent: true } : o[k] });   // نفس اللوحة، بس بلا خلفية
    if (lt > 2.2) T.draw.call(this.t, t, lt - 2.2, over);   // 3D فوقه
    K.draw.call(this.k, t, lt, over);                         // نص حركي فوق الكل
    if (lt > 3.4 && p.chip !== '') chip(ctx, X, p.chip || 'Collage + 3D + Type', W / 2, S.y + S.h * .95, { size: 36 * u, k: PM.springAt(lt, 3.4, 'pop') });
  } };
}

/* ═════════════ إضافات: افتتاحية العرض وبطاقة المتابعة ═════════════ */
function endcard(p) {
  return { id: p.id, setup(ctx) { this.L = F(ctx, p); }, draw(t, lt, ctx) {
    const X = ctx.X, L = this.L, { W, H, u, P, S } = L; paintBg(ctx, X, L, { glowAt: [W / 2, H * .45] });
    const rk = EASE.expoOut(prog(lt, 0, .8));
    X.save(); X.strokeStyle = PM.withAlpha(P.acc, .35); X.lineWidth = 3 * u; X.beginPath(); X.arc(W / 2, H * .42 + 40 * u, Math.min(L.S.w * .48, 360 * u) * rk, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * rk); X.stroke(); X.restore();
    PM.particles(X, lt, { kind: 'bokeh', n: 16, W, H, color: P.acc, seed: 12 });
    headline(ctx, X, p.name || '', W / 2, H * .42, { size: (L.por ? 120 : 110) * u, color: P.ink, at: .2, lt, maxWidth: S.w });
    headline(ctx, X, p.line || 'تابعني للمزيد من الشروحات', W / 2, H * .42 + 110 * u, { size: 52 * u, color: P.acc, at: .6, lt, family: 'body', weight: 700, maxWidth: S.w });
    const bk = PM.springAt(lt, 1, 'bouncy'), press = 1 - .08 * Math.sin(clamp(prog(lt, 1.8, 2.05)) * Math.PI), done = lt > 1.95;
    if (bk > 0) { X.save(); X.translate(W / 2, H * .62); X.scale(bk * press, bk * press); PM.softShadow(X, 30, 10, .5); PM.rrect(X, -190 * u, -48 * u, 380 * u, 96 * u, 48 * u); X.fillStyle = done ? mix(P.bg, P.ink, .14) : P.acc; X.fill(); PM.noShadow(X); X.restore();
      ctx.text(X, done ? '✓ متابَع' : '+ متابعة', W / 2, H * .62 + 16 * u * bk, { family: 'body', weight: 700, size: 44 * u * bk, color: done ? P.ink : onC(P, P.acc) }); }
    ctx.text(X, p.handle || '', W / 2, H * .62 + 120 * u, { family: 'num', weight: 600, size: 36 * u, color: P.ink, dir: 'ltr', alpha: clamp((lt - 1.2) * 2) });
  } };
}

export const STYLES = { collage, three3d, kinetic, ui, infographic, product, parallax, cinematic, explainer, hybrid, endcard, whiteboard, editorial, story };
export function make(style, p) { const f = STYLES[style]; if (!f) throw new Error('أسلوب غير معروف: ' + style); const sc = f(p); if (!p.vt) return sc;
  const d = sc.draw; sc.draw = function (...a) { VT = { t: p.vt, text: p.vtText }; try { return d.apply(this, a); } finally { VT = null; } }; return sc; }
