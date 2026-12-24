/* NALAHMEDY Motion Engine 1.1 — أساليب مبنية على توقيت الكلام: تحريري (editorial) وقصة مصورة (story) + كابشن موحّد
   p.words = [{w, at, emph}] بالثواني من بداية المشهد. */
import * as PM from './proc.js';
import { strokes } from './icons.js';
const { clamp, lerp, prog, EASE } = PM;
const lum = c => { const m = /^#(..)(..)(..)/.exec(c); return m ? .3 * parseInt(m[1], 16) + .59 * parseInt(m[2], 16) + .11 * parseInt(m[3], 16) : 128; };
function base(ctx) { const W = ctx.W, H = ctx.H, u = Math.min(W, H) / 1080, por = H > W * 1.15, sf = (ctx.project.mne && ctx.project.mne.safe) || { top: .08, bottom: .16, left: .06, right: .06 }; return { W, H, u, por, S: { x: W * sf.left, y: H * sf.top, w: W * (1 - sf.left - sf.right), h: H * (1 - sf.top - sf.bottom) } }; }
/* نص الجملة كامل بأكبر حجم يدخل المستطيل، وكل كلمة تطلع لحظة نطقها */
function speech(ctx, X, words, box, lt, { max = 150, color, acc, align = 'right', mode = 'clip', family = 'display' }) {
  const str = words.map(w => w.w).join(' '), nW = words.length; let L, s = max;
  for (; s > 30; s *= .94) { L = ctx.text.layout(X, str, { family, weight: 900, size: s, maxWidth: box.w, lineHeight: 1.26 }); if (L.width <= box.w * 1.01 && L.lines.length * s * 1.26 <= box.h && L.lines.length <= 5) break; }
  const n = L.lines.length, y = box.y + box.h / 2 - (n - 1) * s * .63 + s * .32, x = align === 'right' ? box.x + box.w : box.x + box.w / 2;
  ctx.text.drawLayout(X, L, x, y, { align, color, perWord: i => { const w = words[Math.min(i, nW - 1)], k = prog(lt, w.at, w.at + .42); if (k <= 0) return { skip: true }; const c = w.emph ? acc : undefined;
    if (mode === 'pop') { const q = PM.springAt(lt, w.at, 'pop'); return { scale: Math.max(.01, q), dy: (1 - q) * s * .3, color: c }; }
    const e = EASE.expoOut(k); return { clipUp: k < 1 ? 'in' : null, dy: (1 - e) * s, color: c }; } });
  return { s, top: y - s, bot: y + (n - 1) * s * 1.26 + s * .4 };
}
function drawIcon(ctx, X, name, cx, cy, size, lt, at, dur, ink, acc, width) { const s = size / 100; X.save(); X.lineJoin = 'round'; strokes(name).forEach((q, i) => ctx.drawPath(X, q.pts.map(a => [cx + (a[0] - 50) * s, cy + (a[1] - 50) * s]), EASE.inOut(prog(lt, at + dur * q.a, at + dur * q.b)), { width, color: i ? ink : acc, cap: 'round', smooth: q.smooth })); X.restore(); }

/* ═════ تحريري: شبكة مجلة، أرقام ضخمة، خطوط شعرية، ولوح لون يعيد تقسيم الصفحة ═════ */
export function editorial(p) {
  return { id: p.id, setup(ctx) { this.L = base(ctx); }, draw(t, lt, ctx) {
    const X = ctx.X, { W, H, u, por, S } = this.L, P = ctx.P, inv = lum(P.bg) < lum(P.ink), paper = inv ? P.ink : P.bg, ink = inv ? P.bg : P.ink, lay = (p.lay || 0) % 3, dur = ctx.scene.dur, words = p.words || [];
    const pan = lay === 1 ? 1 : 0, on = pan ? ink : paper;
    if (!ctx.project.transparent) { X.fillStyle = paper; X.fillRect(0, 0, W, H); }
    const push = 1 + .025 * prog(lt, 0, dur); X.save(); X.translate(W / 2, H / 2); X.scale(push, push); X.translate(-W / 2, -H / 2);
    const g = EASE.expoOut(prog(lt, 0, .9)), cols = por ? 4 : 8; X.strokeStyle = PM.withAlpha(ink, .13); X.lineWidth = 1.5 * u; for (let i = 0; i <= cols; i++) { const x = S.x + S.w * i / cols; X.beginPath(); X.moveTo(x, 0); X.lineTo(x, H * EASE.expoOut(prog(lt, i * .03, .8 + i * .03))); X.stroke(); }
    const num = String(p.n || 1).padStart(2, '0'), aw = PM.withAlpha;
    let box;
    if (lay === 0) {                                     // رقم ضخم مفرّغ + عنوان تحت
      X.save(); X.font = `900 ${(por ? 620 : 560) * u}px Inter`; X.textAlign = 'left'; X.direction = 'ltr'; X.beginPath(); X.rect(0, S.y, W, por ? S.h * .36 : S.h); X.clip(); X.fillStyle = P.acc; const ny = S.y + (por ? S.h * .345 : S.h * .86); X.fillText(num, S.x - 14 * u - lt * 5 * u, ny + (1 - g) * 600 * u); X.restore();
      box = por ? { x: S.x, y: S.y + S.h * .42, w: S.w, h: S.h * .5 } : { x: S.x + S.w * .4, y: S.y + S.h * .16, w: S.w * .6, h: S.h * .76 };
    } else if (lay === 1) {                              // لوح لون يدخل ويقسم الصفحة، والرسمة داخله
      const k = EASE.cinematic(prog(lt, 0, .65)); X.fillStyle = P.acc; if (por) X.fillRect(0, 0, W, H * .43 * k); else X.fillRect(0, 0, W * .37 * k, H);
      const cx = por ? S.x + S.w * .5 : W * .185, cy = por ? S.y + (H * .43 - S.y) * .5 : H * .5; if (p.icon) drawIcon(ctx, X, p.icon, cx, cy, (por ? 390 : 400) * u, lt, .35, 1.1, ink, paper, 15 * u); else { X.font = `900 ${430 * u}px Inter`; X.textAlign = 'center'; X.direction = 'ltr'; X.fillStyle = paper; X.globalAlpha = g; X.fillText(num, cx, cy + 150 * u); X.globalAlpha = 1; }
      box = por ? { x: S.x, y: H * .46, w: S.w, h: S.y + S.h - H * .46 } : { x: W * .43, y: S.y + S.h * .1, w: S.x + S.w - W * .43, h: S.h * .8 };
    } else {                                             // اقتباس بين خطين
      const y0 = S.y + S.h * .2, y1 = S.y + S.h * .84; X.fillStyle = P.acc; X.fillRect(S.x + S.w - S.w * g, y0, S.w * g, 14 * u); X.fillStyle = ink; X.fillRect(S.x, y1, S.w * EASE.expoOut(prog(lt, .15, 1.05)), 5 * u);
      X.save(); X.beginPath(); X.rect(0, 0, W, y0); X.clip(); ctx.text(X, num, S.x, y0 - 26 * u + (1 - g) * 120 * u, { family: 'num', weight: 900, size: 110 * u, color: ink, align: 'left', dir: 'ltr' }); X.restore();
      box = { x: S.x, y: y0 + 34 * u, w: S.w, h: y1 - y0 - 68 * u };
    }
    if (p.label) { ctx.text(X, p.label, S.x + S.w, S.y + 34 * u, { family: 'body', weight: 700, size: 32 * u, color: ink, align: 'right', alpha: g }); }
    const pr = S.w * prog(t, 0, ctx.timeline.duration || dur); X.fillStyle = aw(ink, .85); X.fillRect(S.x + S.w - pr, S.y + 54 * u, pr, 4 * u);
    speech(ctx, X, words, box, lt, { max: (por ? 158 : 150) * u, color: ink, acc: lum(P.acc) > 150 && lum(paper) > 150 ? (P.clay || P.acc) : P.acc });
    X.restore();
  } };
}

/* ═════ قصة مصورة: لقطة وحدة مستمرة تمشي بعالم من طبقات، وكل فكرة محطة على الطريق ═════ */
export function story(p) {
  return { id: p.id, setup(ctx) { this.L = base(ctx); }, draw(t, lt, ctx) {
    const X = ctx.X, { W, H, u, por, S } = this.L, P = ctx.P, dur = ctx.scene.dur, tod = (p.tod || 0) % 3, words = p.words || [];
    const jump = W * .9, trav = (p.n - 1) * jump - jump * (1 - EASE.cinematic(prog(lt, 0, .8))) + (p.n > 1 ? 0 : jump) + t * 26 * u;     // نفس الكاميرا عبر المشاهد كلها
    const sky = [[P.bg, P.clay || P.acc, P.hi || P.acc], [PM.withAlpha(P.acc, 1), P.hi || P.acc, P.ink], [P.bg, P.bg, P.clay || P.acc]][tod], dark = tod !== 1;
    if (!ctx.project.transparent) { const g = X.createLinearGradient(0, 0, 0, H * .9); g.addColorStop(0, sky[0]); g.addColorStop(.62, sky[1]); g.addColorStop(1, sky[2]); X.fillStyle = g; X.fillRect(0, 0, W, H); }
    const sx = por ? W * .78 + trav * .015 % (W * .3) : W * (.42 - (p.n || 1) * .004 % .1), sy = H * (por ? .17 : .13); PM.glow(X, sx, sy, 300 * u, P.hi || P.acc, .55); X.fillStyle = P.ink; X.globalAlpha = .92; X.beginPath(); X.arc(sx, sy, 58 * u, 0, 7); X.fill(); X.globalAlpha = 1;
    const base0 = por ? .66 : .8, hill = (f, b, amp, seed, a, parallaxF) => { X.fillStyle = PM.withAlpha(P.bg, a); X.beginPath(); X.moveTo(0, H); for (let x = 0; x <= W + 16; x += 14) { const q = (x - trav * parallaxF) / (f * u); X.lineTo(x, H * b - (PM.noise(q, seed) * .7 + PM.noise(q * 2.7, seed + 3) * .3) * amp * H); } X.lineTo(W + 20, H); X.fill(); };
    hill(420, base0 - .1, .07, 3, .34, .12); hill(300, base0 - .03, .055, 8, .55, .3);
    // المحطة: الرسمة على قرص فوق الأرض
    const off = (1 - EASE.cinematic(prog(lt, 0, .8))) * -jump, out = EASE.cinematic(prog(lt, dur - .01, dur + .5)) * jump, ix = (por ? W * .5 : W * .235) + off + out, iy = por ? H * .345 : H * .45, R = (por ? 250 : 235) * u, bob = Math.sin(t * 1.5) * 7 * u;
    X.save(); X.fillStyle = 'rgba(0,0,0,.28)'; X.beginPath(); X.ellipse(ix, H * base0 + 8 * u, R * .8, 22 * u, 0, 0, 7); X.fill(); X.strokeStyle = PM.withAlpha(P.bg, .9); X.lineWidth = 12 * u; X.beginPath(); X.moveTo(ix, iy + R * .9); X.lineTo(ix, H * base0 + 30 * u); X.stroke();
    PM.softShadow(X, 50 * u, 26 * u, .4); X.fillStyle = P.ink; X.beginPath(); X.arc(ix, iy + bob, R, 0, 7); X.fill(); PM.noShadow(X); X.strokeStyle = P.acc; X.lineWidth = 14 * u; X.beginPath(); X.arc(ix, iy + bob, R - 20 * u, -Math.PI / 2, -Math.PI / 2 + 6.283 * EASE.inOut(prog(lt, .3, 1.2))); X.stroke();
    if (p.icon) drawIcon(ctx, X, p.icon, ix, iy + bob, R * 1.06, lt, .55, 1, lum(P.bg) < lum(P.ink) ? P.bg : P.ink, P.acc, 12 * u); X.restore();
    hill(210, base0 + .035, .035, 15, .97, 1); X.fillStyle = P.bg; X.fillRect(0, H * (base0 + .09), W, H);
    PM.particles(X, t, { kind: 'dust', n: 40, W, H: H * base0, color: P.ink, seed: 6 });
    const box = por ? { x: S.x, y: H * (base0 + .045), w: S.w, h: S.y + S.h - H * (base0 + .045) + 30 * u } : { x: W * .43, y: S.y + S.h * .12, w: S.x + S.w - W * .43, h: S.h * .56 };
    if (!por) { X.save(); PM.softShadow(X, 24 * u, 6 * u, .5); }
    speech(ctx, X, words, box, lt, { max: (por ? 92 : 124) * u, color: P.ink, acc: P.hi || P.acc, align: por ? 'center' : 'right', mode: 'pop' });
    if (!por) X.restore();
  } };
}

/* كابشن للجمل اللي ما انكتبت على الشاشة: شريط هادئ داخل المنطقة الآمنة، والكلمة المنطوقة تتلوّن */
export function captionStage(ids) {
  const set = new Set(ids);
  return { id: 'cap', over(t, lt, ctx) {
    const L = (ctx.timeline.vo || []).find(l => set.has(l.id) && t >= l.start - .05 && t < l.end + .22); if (!L) return;
    const X = ctx.X, { W, H, u, por, S } = base(ctx), P = ctx.P, k = EASE.expoOut(prog(t, L.start - .05, L.start + .2)) * (1 - prog(t, L.end + .1, L.end + .22)), str = L.words.map(w => w.w).join(' ');
    let s = (por ? 50 : 46) * u, Y; for (; s > 24; s *= .95) { Y = ctx.text.layout(X, str, { family: 'body', weight: 700, size: s, maxWidth: S.w * .94, lineHeight: 1.35 }); if (Y.lines.length <= 2 && Y.width <= S.w) break; }
    const n = Y.lines.length, h = n * s * 1.35 + s * .7, w = Y.width + s * 1.3, cx = S.x + S.w / 2, y0 = S.y + S.h - h + (por ? 10 : 20) * u;
    X.save(); X.globalAlpha = k; PM.softShadow(X, 22 * u, 8 * u, .35); PM.rrect(X, cx - w / 2, y0 + (1 - k) * 20 * u, w, h, 22 * u); X.fillStyle = 'rgba(16,16,18,.88)'; X.fill(); PM.noShadow(X); // fixed-color
    ctx.text.drawLayout(X, Y, cx, y0 + s * 1.16 + (1 - k) * 20 * u, { align: 'center', color: '#F7F5F0', perWord: i => { const q = L.words[i]; return q && t >= q.s && t < q.e + .08 ? { color: P.hi || P.acc } : {}; } }); X.restore(); // fixed-color
  } };
}
