/* NALAHMEDY Motion Engine 1.0 — Procedural Motion Generator
   حركات تنبني بالكود حسب المشهد، مو قوالب ثابتة. كل دالة حتمية: القيمة تعتمد على الوقت بس
   (ما فيه Math.random ولا تراكم)، فأي فريم يترسم بأي ترتيب يطلع نفسه.
   الاستيراد من أي مشهد:  import * as PM from '/motion/mne/proc.js'                                   */

export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
export const lerp = (a, b, k) => a + (b - a) * k;
export const prog = (t, a, b) => clamp((t - a) / Math.max(1e-6, b - a));
export const smooth = k => k * k * (3 - 2 * k);
export const mix = (a, b, k) => Array.isArray(a) ? a.map((v, i) => lerp(v, b[i], k)) : lerp(a, b, k);

/* ── منحنيات مخصّصة ── */
export function bezier(x1, y1, x2, y2) {            // cubic-bezier مثل CSS
  const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx, cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
  const sx = t => ((ax * t + bx) * t + cx) * t, sy = t => ((ay * t + by) * t + cy) * t, dx = t => (3 * ax * t + 2 * bx) * t + cx;
  return k => { k = clamp(k); let t = k; for (let i = 0; i < 6; i++) { const d = dx(t); if (Math.abs(d) < 1e-6) break; t -= (sx(t) - k) / d; } return sy(clamp(t)); };
}
export const EASE = {
  linear: k => k, in: k => k * k * k, out: k => 1 - Math.pow(1 - k, 3), inOut: k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2,
  expoOut: k => k >= 1 ? 1 : 1 - Math.pow(2, -10 * k), expoInOut: k => k <= 0 ? 0 : k >= 1 ? 1 : k < .5 ? Math.pow(2, 20 * k - 10) / 2 : (2 - Math.pow(2, -20 * k + 10)) / 2,
  snappy: bezier(.2, .9, .1, 1), cinematic: bezier(.65, 0, .15, 1), whip: bezier(.7, 0, .05, 1), float: bezier(.37, 0, .63, 1),
  overshoot: (k, s = 1.70158) => { k = clamp(k) - 1; return k * k * ((s + 1) * k + s) + 1; },
  anticipate: (k, s = 1.4) => k < .22 ? -Math.sin(k / .22 * Math.PI) * .06 * s : EASE.overshoot(prog(k, .22, 1), s),
};
export const ease = (name) => typeof name === 'function' ? name : (EASE[name] || EASE.out);

/* مسار مفاتيح بمنحنى لكل مقطع: kf(t, [[0,0],[.5,100,'snappy'],[1,80,'float']]) — أرقام أو مصفوفات */
export function kf(t, keys) {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    const [t1, v1, e] = keys[i], [t0, v0] = keys[i - 1];
    if (t <= t1) return mix(v0, v1, ease(e || 'inOut')(prog(t, t0, t1)));
  }
  return keys[keys.length - 1][1];
}

/* ── زنبرك تحليلي (Spring) — بلا محاكاة خطوة بخطوة ── */
export function spring(s, { stiffness = 170, damping = 16, mass = 1, from = 0, to = 1, v0 = 0 } = {}) {
  if (s <= 0) return from;
  const w0 = Math.sqrt(stiffness / mass), z = damping / (2 * Math.sqrt(stiffness * mass)), x0 = from - to;
  let x;
  if (z < 1) { const wd = w0 * Math.sqrt(1 - z * z); x = Math.exp(-z * w0 * s) * (x0 * Math.cos(wd * s) + ((z * w0 * x0 - v0) / wd) * Math.sin(wd * s)); }
  else { x = Math.exp(-w0 * s) * (x0 + (w0 * x0 - v0) * s); }
  return to + x;
}
export const SPRINGS = { soft: { stiffness: 90, damping: 14 }, pop: { stiffness: 320, damping: 15 }, bouncy: { stiffness: 260, damping: 9 }, heavy: { stiffness: 120, damping: 22, mass: 2 }, snap: { stiffness: 520, damping: 30 } };
export const springAt = (t, at, name = 'pop', from = 0, to = 1) => spring(t - at, { ...(SPRINGS[name] || name), from, to });

/* ── مبادئ التحريك: تمهيد ← حركة ← تجاوز ← استقرار، وتتابع وتداخل ── */
export function move(t, { at = 0, dur = .6, antic = .12, over = .08, from = 0, to = 1, curve = 'snappy' } = {}) {
  const a0 = at - antic;
  if (t < a0) return from;
  if (t < at) return lerp(from, from - (to - from) * .08, Math.sin(prog(t, a0, at) * Math.PI / 2));   // تمهيد عكس الاتجاه
  const k = prog(t, at, at + dur), base = ease(curve)(k);
  const settle = over ? Math.sin(prog(t, at + dur * .7, at + dur * 1.6) * Math.PI) * over * (1 - prog(t, at + dur, at + dur * 1.8)) : 0;
  return lerp(from, to, base + settle);
}
/* تتابع: تأخير العنصر i من n بميزانية زمنية كلية (افتراضي ≤ 0.5 ث) ومن أي اتجاه */
export function stagger(i, n, { budget = .45, from = 'start', curve = 'out' } = {}) {
  if (n <= 1) return 0;
  let k = i / (n - 1);
  if (from === 'end') k = 1 - k; else if (from === 'center') k = Math.abs(k - .5) * 2; else if (from === 'edges') k = 1 - Math.abs(k - .5) * 2;
  return ease(curve)(k) * budget;
}
/* متابعة/تداخل: جزء تابع يتأخر ويهتز بعد ما يوقف الأصل */
export const follow = (t, at, lag = .07, amp = 1, f = 9, decay = 5) => { const s = t - at - lag; return s <= 0 ? 0 : amp * Math.sin(s * f) * Math.exp(-s * decay); };
/* سكواش وستريتش يحافظ على الحجم */
export const squash = (amount) => ({ sx: 1 + amount, sy: 1 / (1 + amount) });

/* ── فيزياء تحليلية حتمية ── */
export function projectile(t, { at = 0, p0 = [0, 0], v0 = [0, -900], g = 2400, floor = Infinity, rest = .45, friction = .8 } = {}) {
  let s = t - at; if (s <= 0) return { x: p0[0], y: p0[1], vy: 0, hits: [] };
  let [x, y] = p0, [vx, vy] = v0, tt = 0; const hits = [];
  for (let b = 0; b < 12; b++) {                         // ارتدادات حتى تهدأ
    const a = .5 * g, bb = vy, c = y - floor;            // متى يوصل الأرض
    const disc = bb * bb - 4 * a * c, th = disc < 0 ? Infinity : (-bb + Math.sqrt(disc)) / (2 * a);
    if (!(th > 1e-4) || tt + th > s) { const d = s - tt; return { x: x + vx * d, y: y + vy * d + a * d * d, vy: vy + g * d, hits }; }
    tt += th; x += vx * th; y = floor; hits.push(at + tt); vy = -(vy + g * th) * rest; vx *= friction;
    if (Math.abs(vy) < 40) return { x, y: floor, vy: 0, hits };
  }
  return { x, y, vy: 0, hits };
}
/* بندول/تأرجح (ملصق معلّق، لافتة) */
export const pendulum = (t, at, amp = .25, f = 5, decay = 1.6) => t < at ? amp : amp * Math.cos((t - at) * f) * Math.exp(-(t - at) * decay);

/* ── ضوضاء حتمية للكاميرا والاهتزاز ── */
const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
export const noise = (x, seed = 0) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return lerp(hash(i + seed * 57), hash(i + 1 + seed * 57), u) * 2 - 1; };
export function rng(seed) { let s = (seed * 9301 + 49297) % 233280 || 1; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; r.range = (a, b) => a + (b - a) * r(); r.pick = a => a[Math.floor(r() * a.length)]; r.sign = () => r() < .5 ? -1 : 1; return r; }

/* ── حركة كاميرا 2.5D: مفاتيح {at,x,y,zoom,rot} + تنفّس يدوي + اهتزاز صدمة ── */
export function camera(t, keys, { handheld = 0, shakeAt = [], shakeAmp = 14 } = {}) {
  const x = kf(t, keys.map(k => [k.at, k.x ?? 0, k.e])), y = kf(t, keys.map(k => [k.at, k.y ?? 0, k.e]));
  const zoom = kf(t, keys.map(k => [k.at, k.zoom ?? 1, k.e])), rot = kf(t, keys.map(k => [k.at, k.rot ?? 0, k.e]));
  let sx = handheld * noise(t * .7, 1) * 10, sy = handheld * noise(t * .6, 2) * 10, sr = handheld * noise(t * .5, 3) * .004;
  for (const a of shakeAt) { const s = t - a; if (s > 0 && s < .5) { const d = Math.exp(-s * 9); sx += noise(t * 40, 4) * shakeAmp * d; sy += noise(t * 40, 5) * shakeAmp * d; } }
  return { x: x + sx, y: y + sy, zoom, rot: rot + sr };
}
export function applyCam(X, cam, W, H) {           // كاميرا حول وسط الإطار
  X.translate(W / 2, H / 2); X.scale(cam.zoom, cam.zoom); X.rotate(cam.rot); X.translate(-W / 2 - cam.x, -H / 2 - cam.y);
}

/* ── طبقات (Layered Animation) بعمق: كل طبقة تتحرك بسرعة حسب z (Parallax) ── */
export function parallax(X, W, H, cam, layers) {     // layers: [{z, draw(X)}] — z كبير = أبعد
  for (const L of [...layers].sort((a, b) => b.z - a.z)) {
    const f = 1 / (1 + L.z);
    X.save(); X.translate(W / 2, H / 2); X.scale(1 + (cam.zoom - 1) * f, 1 + (cam.zoom - 1) * f); X.translate(-W / 2 - cam.x * f, -H / 2 - cam.y * f);
    L.draw(X, f); X.restore();
  }
}

/* ── أقنعة (Masking) ── */
export function maskReveal(X, kind, k, box, drawFn) {   // kind: wipe-rtl | wipe-up | circle | diag | bars
  X.save(); X.beginPath(); const { x, y, w, h } = box;
  if (kind === 'wipe-rtl') X.rect(x + w * (1 - k), y, w * k, h);
  else if (kind === 'wipe-ltr') X.rect(x, y, w * k, h);
  else if (kind === 'wipe-up') X.rect(x, y + h * (1 - k), w, h * k);
  else if (kind === 'circle') X.arc(x + w / 2, y + h / 2, Math.hypot(w, h) / 2 * k, 0, Math.PI * 2);
  else if (kind === 'diag') { X.moveTo(x - h, y + h); X.lineTo(x - h + (w + h * 2) * k, y + h); X.lineTo(x + (w + h * 2) * k - h + h, y); X.lineTo(x - h, y); }
  else if (kind === 'bars') { const n = 7; for (let i = 0; i < n; i++) { const kk = clamp(k * 1.6 - i / n * .6); X.rect(x, y + h / n * i, w * kk, h / n + 1); } }
  X.clip(); drawFn(X); X.restore();
}

/* ── تحوّل أشكال (Morphing): نقاط موحّدة العدد بين شكلين ── */
export function shapePoints(kind, cx, cy, r, n = 96, opts = {}) {
  const pts = [];
  for (let i = 0; i < n; i++) {
    const a = i / n * Math.PI * 2 - Math.PI / 2;
    let rr = r;
    if (kind === 'square') { const c = Math.cos(a), s = Math.sin(a); rr = r / Math.max(Math.abs(c), Math.abs(s)) * .82; }
    else if (kind === 'star') { const p = opts.points || 5; rr = r * (.55 + .45 * Math.pow(Math.abs(Math.cos(a * p / 2)), 2)); }
    else if (kind === 'blob') rr = r * (1 + .12 * Math.sin(a * 3 + (opts.phase || 0)) + .06 * Math.sin(a * 5 - (opts.phase || 0) * 1.3));
    else if (kind === 'tri') { const k = Math.PI * 2 / 3, m = ((a + Math.PI / 2) % k + k) % k - k / 2; rr = r * .5 / Math.cos(m); }
    pts.push([cx + Math.cos(a) * rr, cy + Math.sin(a) * rr]);
  }
  return pts;
}
export function morph(A, B, k) { return A.map((p, i) => [lerp(p[0], B[i][0], k), lerp(p[1], B[i][1], k)]); }
export function polyPath(X, pts) { X.beginPath(); pts.forEach((p, i) => i ? X.lineTo(p[0], p[1]) : X.moveTo(p[0], p[1])); X.closePath(); }

/* ── إضاءة ديناميكية: بقعة ضوء/توهج/مسح ضوئي ── */
export function glow(X, x, y, r, color, a = 1) {
  const g = X.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, withAlpha(color, a)); g.addColorStop(1, withAlpha(color, 0));
  X.save(); X.globalCompositeOperation = 'lighter'; X.fillStyle = g; X.fillRect(x - r, y - r, r * 2, r * 2); X.restore();
}
export function lightSweep(X, box, k, color = '#ffffff', a = .55, width = .18) {   // لمعة تمسح فوق عنصر (استدعها بعد رسمه داخل clip)
  const { x, y, w, h } = box, cx = lerp(x - w * .4, x + w * 1.4, k);
  const g = X.createLinearGradient(cx - w * width, y, cx + w * width, y + h * .3);
  g.addColorStop(0, withAlpha(color, 0)); g.addColorStop(.5, withAlpha(color, a)); g.addColorStop(1, withAlpha(color, 0));
  X.save(); X.globalCompositeOperation = 'source-atop'; X.fillStyle = g; X.fillRect(x, y, w, h); X.restore();
}
export function lensFlare(X, x, y, W, H, k, color = '#FFD7B8') {
  if (k <= 0) return;
  glow(X, x, y, 260 * k, color, .55 * k); glow(X, x, y, 60, '#ffffff', .9 * k);
  const cx = W / 2, cy = H / 2;
  [[.35, 40, .25], [.7, 90, .12], [1.25, 30, .3], [1.6, 140, .08]].forEach(([f, r, a]) => glow(X, x + (cx - x) * f * 2, y + (cy - y) * f * 2, r, color, a * k));
  X.save(); X.globalCompositeOperation = 'lighter'; X.globalAlpha = .35 * k;
  const g = X.createLinearGradient(x - W, y, x + W, y); g.addColorStop(0, 'rgba(255,200,160,0)'); g.addColorStop(.5, color); g.addColorStop(1, 'rgba(255,200,160,0)');
  X.fillStyle = g; X.fillRect(x - W, y - 2, W * 2, 4); X.restore();
}
export function withAlpha(c, a) {
  if (c.startsWith('rgba')) return c.replace(/[\d.]+\)$/, a + ')');
  if (c.startsWith('rgb(')) return c.replace('rgb(', 'rgba(').replace(')', `,${a})`);
  const h = c.replace('#', ''), n = parseInt(h.length === 3 ? h.split('').map(x => x + x).join('') : h, 16);
  return `rgba(${n >> 16 & 255},${n >> 8 & 255},${n & 255},${a})`;
}

/* ── أنظمة جزيئات تحليلية (غبار، جمر، بوكيه، شرر انفجار) ── */
export function particles(X, t, { seed = 1, n = 80, W = 1080, H = 1920, kind = 'dust', color = '#F1ECE1', at = 0, alpha = 1, origin = null } = {}) {
  const r = rng(seed);
  X.save(); X.globalCompositeOperation = 'lighter';
  for (let i = 0; i < n; i++) {
    const px = r() * W, py = r() * H, sz = r(), ph = r() * 10, sp = r();
    let x, y, rad, a;
    if (kind === 'dust') { x = px + noise(t * .2 + ph, i) * 40; y = (py - t * (12 + sp * 30)) % H; if (y < 0) y += H; rad = 1 + sz * 3; a = .15 + .35 * (.5 + .5 * Math.sin(t * 1.5 + ph)); }
    else if (kind === 'embers') { const life = 3 + sp * 3, lt = ((t + ph) % life) / life; x = px + noise(t * .5 + ph, i) * 60; y = H * (1.05 - lt * (.7 + sz * .5)); rad = 1.5 + sz * 3.5; a = Math.sin(lt * Math.PI) * .9; }
    else if (kind === 'bokeh') { x = px + Math.sin(t * .15 + ph) * 30; y = py + Math.cos(t * .12 + ph) * 24; rad = 18 + sz * 70; a = .05 + .09 * (.5 + .5 * Math.sin(t * .8 + ph)); }
    else if (kind === 'burst') { const s = t - at; if (s < 0 || s > 1.4) continue; const ang = r() * Math.PI * 2, v = 300 + sp * 900, o = origin || [W / 2, H / 2]; x = o[0] + Math.cos(ang) * v * s * (1 - s * .35); y = o[1] + Math.sin(ang) * v * s * (1 - s * .35) + 500 * s * s; rad = 2 + sz * 5; a = 1 - s / 1.4; }
    a *= alpha; if (a <= 0.003) continue;
    if (kind === 'bokeh') { const g = X.createRadialGradient(x, y, 0, x, y, rad); g.addColorStop(0, withAlpha(color, a)); g.addColorStop(.8, withAlpha(color, a * .7)); g.addColorStop(1, withAlpha(color, 0)); X.fillStyle = g; }
    else X.fillStyle = withAlpha(color, a);
    X.beginPath(); X.arc(x, y, rad, 0, Math.PI * 2); X.fill();
  }
  X.restore();
}

/* ── ملمس وظلال: ورق ممزّق، شريط لاصق، ظل ناعم ── */
export function tornRect(X, x, y, w, h, seed = 1, rough = 9) {
  const r = rng(seed), pts = [], step = 18;
  for (let i = 0; i <= w; i += step) pts.push([x + i, y + (r() - .5) * rough]);
  for (let i = 0; i <= h; i += step) pts.push([x + w + (r() - .5) * rough * .6, y + i]);
  for (let i = w; i >= 0; i -= step) pts.push([x + i, y + h + (r() - .5) * rough]);
  for (let i = h; i >= 0; i -= step) pts.push([x + (r() - .5) * rough * .6, y + i]);
  polyPath(X, pts);
}
export function softShadow(X, blur = 30, y = 14, a = .45) { X.shadowColor = `rgba(0,0,0,${a})`; X.shadowBlur = blur; X.shadowOffsetY = y; X.shadowOffsetX = 0; }
export function noShadow(X) { X.shadowColor = 'transparent'; X.shadowBlur = 0; X.shadowOffsetY = 0; X.shadowOffsetX = 0; }
export function rrect(X, x, y, w, h, r) { r = Math.max(0, Math.min(r, w / 2, h / 2)); if (w <= 0 || h <= 0) return; X.beginPath(); X.roundRect(x, y, w, h, r); }

/* ── مكتبة الحركات المحفوظة: حركات ناجحة باسم، تنعاد وتتعدّل ──
   كل حركة: (t, at, opts) → {x, y, s, r, a} تحويل نسبي يطبّق على العنصر بـ apply() */
export const LIB = {
  pop: (t, at, o = {}) => { const s = springAt(t, at, o.spring || 'pop'); return { s: Math.max(0, s), a: clamp((t - at) * 8) }; },
  slam: (t, at, o = {}) => { const k = prog(t, at, at + (o.dur || .22)); return { s: lerp(o.from || 2.4, 1, EASE.in(k)) + (k >= 1 ? follow(t, at + (o.dur || .22), 0, .05, 30, 10) : 0), a: k > 0 ? 1 : 0 }; },
  rise: (t, at, o = {}) => { const k = EASE.expoOut(prog(t, at, at + (o.dur || .6))); return { y: (1 - k) * (o.dist || 120), a: k }; },
  drop: (t, at, o = {}) => { const p = projectile(t, { at, p0: [0, -(o.height || 900)], v0: [0, 0], floor: 0, rest: o.rest ?? .35 }); return { y: p.y, a: t >= at ? 1 : 0 }; },
  swing: (t, at, o = {}) => ({ r: pendulum(t, at, o.amp || .3), a: t >= at ? 1 : 0 }),
  whipIn: (t, at, o = {}) => { const k = EASE.whip(prog(t, at, at + (o.dur || .45))); return { x: (1 - k) * (o.dist || 1200) * (o.dir || 1), r: (1 - k) * .2 * (o.dir || 1), a: k > 0 ? 1 : 0 }; },
  float: (t, at, o = {}) => ({ y: Math.sin((t - at) * (o.f || 1.4)) * (o.amp || 10), r: Math.sin((t - at) * (o.f || 1.4) * .7) * .015 }),
  flip: (t, at, o = {}) => { const k = EASE.overshoot(prog(t, at, at + (o.dur || .55))); return { sx: Math.cos((1 - k) * Math.PI / 2), a: k > 0 ? 1 : 0 }; },
  out: (t, at, o = {}) => { const k = EASE.in(prog(t, at, at + (o.dur || .3))); return { y: -k * (o.dist || 80), a: 1 - k, s: 1 - k * .08 }; },
};
export function apply(X, tr, cx, cy) {   // يطبّق نتيجة حركة من LIB حول نقطة
  X.translate(cx + (tr.x || 0), cy + (tr.y || 0)); X.rotate(tr.r || 0);
  X.scale((tr.s ?? 1) * (tr.sx ?? 1), (tr.s ?? 1) * (tr.sy ?? 1)); X.translate(-cx, -cy);
  X.globalAlpha *= clamp(tr.a ?? 1);
}
export function combine(...trs) { const o = { x: 0, y: 0, r: 0, s: 1, sx: 1, sy: 1, a: 1 }; for (const t of trs) { o.x += t.x || 0; o.y += t.y || 0; o.r += t.r || 0; o.s *= t.s ?? 1; o.sx *= t.sx ?? 1; o.sy *= t.sy ?? 1; o.a *= t.a ?? 1; } return o; }
/* تسجيل حركة جديدة في المكتبة وقت التشغيل (والحفظ الدائم عبر mne.py motions add) */
export function register(name, fn) { LIB[name] = fn; return fn; }
