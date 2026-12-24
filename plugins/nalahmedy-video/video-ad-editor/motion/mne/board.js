/* NALAHMEDY Motion Engine 1.1 — السبورة الحية (whiteboard)
   كل كلمة تنكتب بخط يد حقيقي لحظة نطقها، وكل رسمة ترتسم بقلم يمشي معها، والكاميرا تقرّب على اللي ينشرح،
   والممسحة تمسح بين الفقرات. التخطيط ينبني تلقائيًا لأي مقاس، والألوان من هوية المشروع نفسه.
   p = { theme:'white|paper|chalk|glass|kraft', layout:'stack|steps|split|flow|hero', enter:true, eraseAt, eraseDur,
         items:[{ words:[{w,at,dur,emph}], num:{text,at,dur}, icon:{name,at,dur}, deco:{type:'underline|circle|box|highlight|strike',word,at,dur}, arrow:{at,dur} }], divider:{at,dur} }
   كل الأوقات بالثواني من بداية المشهد. يبنيها voiceover.py من التفريغ، وتقدر تكتبها بيدك. */
import * as PM from './proc.js';
import { handWord, measure, isAr } from './hand.js';
import { strokes } from './icons.js';
const { clamp, lerp, prog, EASE } = PM;

export const THEMES = {
  white: P => ({ top: '#FDFDFB', bot: '#ECEBE6', frame: ['#D9DBDE', '#8E9398'], ink: '#1C1D20', acc: deep(P.acc), alt: '#2457A6', light: true, gloss: .5 }),
  paper: P => ({ top: '#F7F0E1', bot: '#E9DFCB', frame: null, ink: '#231F1A', acc: deep(P.acc), alt: '#3A6B5C', light: true, gloss: 0, dots: 'rgba(60,45,25,.13)' }),
  chalk: P => ({ top: '#2B3F36', bot: '#1D2C25', frame: ['#9A6B43', '#5E3D22'], ink: '#F3F0E6', acc: P.hi || P.acc, alt: '#F2D27A', light: false, gloss: 0, chalk: true }),
  glass: P => ({ top: PM.withAlpha(P.ink, .10), bot: PM.withAlpha(P.ink, .04), frame: [PM.withAlpha(P.ink, .5), PM.withAlpha(P.ink, .12)], ink: P.ink, acc: P.hi || P.acc, alt: P.acc, light: false, gloss: .16, glow: true }),
  kraft: P => ({ top: '#D2AE7E', bot: '#B98F5B', frame: null, ink: '#201812', acc: '#FFF9EC', alt: deep(P.acc), light: true, gloss: 0, fibers: true }),
};
function deep(c) {                                      // لون الهوية بدرجة تنقرأ على سطح فاتح
  const m = /^#(..)(..)(..)/.exec(c || '#4F8CFF'); let v = m ? [1, 2, 3].map(i => parseInt(m[i], 16)) : [79, 140, 255];
  const lum = .3 * v[0] + .59 * v[1] + .11 * v[2]; if (lum > 118) v = v.map(x => Math.round(x * 118 / lum)); return '#' + v.map(x => x.toString(16).padStart(2, '0')).join('');
}
const jitter = (pts, seed, amp) => { let d = 0; return pts.map((p, i) => { if (i) d += Math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]); return [p[0] + PM.noise(d / 70 + seed * 17, seed) * amp, p[1] + PM.noise(d / 70 + seed * 31, seed + 5) * amp]; }); };   // رجفة يد ناعمة حسب المسافة

/* كلمات داخل مستطيل: أكبر حجم يدخل، من اليمين لليسار، واللاتيني المتتالي بترتيبه */
function flow(ctx, words, box, maxSize, maxLines, align) {
  const strs = words.map(w => ctx.text.westernDigits(w.w));
  const fitN = nL => { let best = null; for (let s = maxSize; s >= 34; s *= .94) {
    const sp = s * .3, ws = strs.map(x => measure(x, s)), lines = []; let cur = [], cw = 0, bad = false;
    ws.forEach((w, i) => { if (w > box.w) bad = true; if (cur.length && cw + sp + w > box.w) { lines.push([cur, cw]); cur = []; cw = 0; } cw += (cur.length ? sp : 0) + w; cur.push(i); });
    if (cur.length) lines.push([cur, cw]);
    best = { s, sp, ws, lines, lh: s * 1.34 };
    if (!bad && lines.length <= nL && lines.length * best.lh <= box.h * .9) { best.ok = true; break; }
  } return best; };
  // سطر واحد أوضح: ننزل لسطرين فقط إذا كبّر الخط فعلًا
  let best = fitN(1); for (let n = 2; n <= maxLines; n++) { const b = fitN(n); if (!best.ok || (b.ok && b.s > best.s * (align === 'center' ? 1.22 : 1.5))) best = b; }
  const out = [], { s, sp, ws, lines, lh } = best, y0 = box.y + box.h / 2 - (lines.length - 1) * lh / 2 + s * .28;
  lines.forEach(([idx, lw], li) => { let x = align === 'center' ? box.x + box.w / 2 + lw / 2 : box.x + box.w;
    for (const o of ctx.text.visualOrder(idx.map(i => strs[i]))) { const i = idx[o]; x -= ws[i]; out[i] = { i, str: strs[i], x, y: y0 + li * lh, w: ws[i], s }; x -= sp; } });
  return { pos: out, size: s, x0: Math.min(...out.map(o => o.x)), x1: Math.max(...out.map(o => o.x + o.w)), y0: y0 - s * .8, y1: y0 + (lines.length - 1) * lh + s * .42 };
}

export function whiteboard(p) {
  return { id: p.id, setup(ctx) {
    const W = ctx.W, H = ctx.H, u = Math.min(W, H) / 1080, por = H > W * 1.15, sf = (ctx.project.mne && ctx.project.mne.safe) || { top: .06, bottom: .1, left: .05, right: .05 };
    const T = this.T = (THEMES[p.theme] || THEMES.white)(ctx.P);
    const cap = p.captions === false ? 0 : (por ? .045 : .09);
    const B = this.B = { x: W * .035, y: H * Math.max(.035, sf.top - .02), w: W * .93 }; B.h = H * (por ? Math.min(.9, 1 - sf.bottom + .075) : 1 - sf.bottom - .005) - B.y;
    const pad = 46 * u, IN = this.IN = { x: Math.max(B.x + pad, W * sf.left), y: B.y + pad }; IN.w = Math.min(B.x + B.w - pad, W * (1 - sf.right)) - IN.x; IN.h = H * (1 - sf.bottom - cap) - 14 * u - IN.y;
    const dev = ctx.X ? ctx.X.getTransform().a : 1, items = p.items || [], n = Math.max(1, items.length), lay = p.layout || 'stack', side = p.iconRight ? 1 : 0;
    // مستطيل كل عنصر
    const cols = lay === 'split' && !por && n > 1, rects = items.map((it, i) => {
      if (lay === 'hero' || n === 1) return { ...IN };
      if (cols) { const L = Math.ceil(n / 2), c = i < L ? 0 : 1, r = c ? i - L : i, m = c ? n - L : L, w = IN.w / 2 - 34 * u; return { x: c ? IN.x : IN.x + IN.w - w, y: IN.y + r * IN.h / m, w, h: IN.h / m }; }
      if (lay === 'flow' && !por) { const w = (IN.w - (n - 1) * 110 * u) / n; return { x: IN.x + IN.w - (i + 1) * w - i * 110 * u, y: IN.y + IN.h * .16, w, h: IN.h * .68 }; }
      const gap = lay === 'flow' ? 96 * u : 14 * u, rh = Math.min((IN.h - gap * (n - 1)) / n, (por ? 470 : 330) * u), y0 = IN.y + (IN.h - rh * n - gap * (n - 1)) / 2; return { x: IN.x, y: y0 + i * (rh + gap), w: IN.w, h: rh }; });
    const ops = this.ops = [], focus = this.focus = [];
    const push = (at, dur, start, draw, z = 1) => ops.push({ at, dur: Math.max(.05, dur), start, draw, z });
    const jit = 1.3 * u;
    const path = (pts, { smooth = true, width, color, alpha = 1, z = 1, at, dur, comp }) => push(at, dur, pts[0], (X, k, v) => {
      if (alpha < 1) X.globalAlpha *= alpha; if (comp) X.globalCompositeOperation = comp;
      const tip = ctx.drawPath(X, jitter(pts, v + 1, jit), k, { width, color, cap: comp ? 'butt' : 'round', smooth }); return k >= 1 ? pts[pts.length - 1] : tip; }, z);
    const icon = (ic, box, col) => { const s = Math.min(box.w, box.h) / 100, ox = box.x + box.w / 2 - 50 * s, oy = box.y + box.h / 2 - 50 * s;
      push(ic.at + ic.dur * .55, ic.dur * .8, null, (X, k) => { X.fillStyle = PM.withAlpha(T.acc, T.light ? .17 : .22); X.beginPath(); X.ellipse(ox + 56 * s, oy + 56 * s, 50 * s * EASE.expoOut(k), 46 * s * EASE.expoOut(k), .3, 0, 7); X.fill(); return null; }, 0);
      strokes(ic.name).forEach((q, i) => path(q.pts.map(a => [ox + a[0] * s, oy + a[1] * s]), { smooth: q.smooth, width: Math.max(5 * u, 3.6 * s), color: i ? T.ink : (col || T.ink), at: ic.at + ic.dur * q.a, dur: ic.dur * (q.b - q.a) * .94 })); };
    // الأيقونات بعمود واحد جنب النص (مو بطرف السبورة)، والكتلة كلها بالنص في العرضي
    const rows = lay !== 'hero' && n > 1 && !cols && !(lay === 'flow' && !por), bigRow = (por ? 150 : 172) * u;
    const boxOf = (it, R) => { const iw = it.icon ? Math.min(R.h * .84, R.w * (por ? .27 : .17)) : 0, nw = it.num ? 120 * u : 0, gp = it.icon ? 40 * u : 0; return { iw, nw, gp, tb: { x: R.x + (side ? 0 : iw + gp), y: R.y, w: R.w - iw - gp - nw, h: R.h } }; };
    let colX = null, shift = 0; if (rows) { const ex = items.map((it, i) => { const b = boxOf(it, rects[i]), f = flow(ctx, it.words, b.tb, bigRow, 2, 'right'); return { x0: f.x0, iw: b.iw + b.gp }; }); const l = Math.min(...ex.map(e => e.x0)), iw = Math.max(...ex.map(e => e.iw)); if (!side) { colX = Math.max(IN.x, l - iw); if (!por) shift = -(colX - IN.x) / 2; } }
    items.forEach((it, i) => {
      const R = { ...rects[i], x: rects[i].x + shift }, one = lay === 'hero' || n === 1; let tb, ib = null, align = 'right';
      const narrow = lay === 'flow' && !por || (cols && it.icon);
      if (one || narrow) { align = 'center'; const ih = it.icon ? R.h * (one ? .4 : .42) : 0; ib = it.icon && { x: R.x + R.w / 2 - Math.min(ih, R.w) * .42, y: R.y + R.h * .03, w: Math.min(ih, R.w) * .84, h: ih * .9 }; tb = { x: R.x + R.w * .04, y: R.y + ih, w: R.w * .92, h: R.h - ih }; }
      else { const bx = boxOf(it, R), { iw, nw } = bx; tb = bx.tb;
        if (it.icon) ib = { x: side ? R.x + R.w - nw - iw : (colX != null ? colX + shift : R.x), y: R.y + R.h / 2 - iw / 2, w: iw, h: iw };
        if (it.num) { const cx = R.x + R.w - 52 * u, cy = R.y + R.h / 2, r = 46 * u, c = []; for (let a = -100; a <= 275; a += 12) c.push([cx + Math.cos(a * Math.PI / 180) * r, cy + Math.sin(a * Math.PI / 180) * r]);
          path(c, { width: 6 * u, color: T.acc, at: it.num.at, dur: it.num.dur * .6 }); const hw = handWord(it.num.text, { size: 62 * u, scale: dev });
          push(it.num.at + it.num.dur * .6, it.num.dur * .4, [cx, cy], (X, k) => hw.draw(X, cx - hw.width / 2, cy + 21 * u, k, T.ink)); } }
      const big = one ? (por ? 215 : 230) * u : bigRow, F = flow(ctx, it.words, tb, big, one ? 3 : 2, align);
      it.words.forEach((w, j) => { const q = F.pos[j], hw = handWord(q.str, { size: q.s, scale: dev }), s0 = hw.tipAt(0), col = w.emph ? T.acc : T.ink;
        push(w.at, w.dur, [q.x + s0[0], q.y + s0[1]], (X, k, v) => { X.translate(q.x + q.w / 2, q.y); X.rotate((v - 1) * .0016); X.translate(-q.x - q.w / 2, -q.y); return hw.draw(X, q.x, q.y, k, col); }); });
      const d = it.deco; if (d) { const q = d.word != null ? F.pos[d.word] : null, b = q ? { x0: q.x, x1: q.x + q.w, y0: q.y - q.s * .78, y1: q.y + q.s * .4 } : F, m = 16 * u, w = b.x1 - b.x0, h = b.y1 - b.y0, o = { at: d.at, dur: d.dur, color: T.acc, width: 8 * u };
        if (d.type === 'underline') path([[b.x1 + m * .5, b.y1 + 2 * u], [b.x0 + w * .5, b.y1 + 9 * u], [b.x0 - m, b.y1 - 2 * u], [b.x0 + w * .22, b.y1 + 17 * u], [b.x0 + w * .55, b.y1 + 19 * u]], o);
        else if (d.type === 'circle') { const c = []; for (let a = -70; a <= 312; a += 9) c.push([b.x0 + w / 2 + Math.cos(-a * Math.PI / 180) * (w * .56 + m * 1.6 + a * .02 * u), b.y0 + h / 2 + Math.sin(-a * Math.PI / 180) * (h * .56 + m * .6 + a * .02 * u)]); path(c, o); }
        else if (d.type === 'box') path([[b.x1 + m, b.y0 - m], [b.x0 - m, b.y0 - m * .6], [b.x0 - m * .8, b.y1 + m], [b.x1 + m * 1.1, b.y1 + m * .8], [b.x1 + m, b.y0 - m]], { ...o, smooth: false });
        else if (d.type === 'highlight') path([[b.x1 + m, b.y0 + h * .55], [b.x0 - m, b.y0 + h * .5]], { ...o, smooth: false, width: h * .62, alpha: T.light ? .3 : .34, z: 0, comp: T.light ? 'multiply' : null });
        else if (d.type === 'strike') path([[b.x1 + m, b.y0 + h * .4], [b.x0 - m, b.y0 + h * .62]], { ...o, smooth: false }); }
      if (it.icon) icon(it.icon, ib, T.acc);
      if (it.arrow && i) { const a = rects[i - 1], b = R, o = { at: it.arrow.at, width: 7 * u, color: T.alt };
        if (por) { const x = W * .5, y0 = a.y + a.h + 8 * u, y1 = b.y - 8 * u; path([[x + 18 * u, y0], [x - 14 * u, (y0 + y1) / 2], [x, y1]], { ...o, dur: it.arrow.dur * .6 }); path([[x - 22 * u, y1 - 26 * u], [x, y1], [x + 24 * u, y1 - 24 * u]], { ...o, smooth: false, at: o.at + it.arrow.dur * .6, dur: it.arrow.dur * .4 }); }
        else { const y = a.y + a.h * .5, x0 = a.x - 8 * u, x1 = b.x + b.w + 8 * u; path([[x0, y], [(x0 + x1) / 2, y - 26 * u], [x1, y]], { ...o, dur: it.arrow.dur * .6 }); path([[x1 + 26 * u, y - 24 * u], [x1, y], [x1 + 24 * u, y + 24 * u]], { ...o, smooth: false, at: o.at + it.arrow.dur * .6, dur: it.arrow.dur * .4 }); } }
      const t0 = Math.min(...it.words.map(w => w.at), it.num ? it.num.at : 1e9); focus.push({ at: t0, cx: R.x + R.w / 2, cy: R.y + R.h / 2, z: it.focus ? 1.32 : one ? 1.06 : por ? 1.09 : 1.13 });
    });
    if (p.divider) { const o = { at: p.divider.at, dur: p.divider.dur, width: 6 * u, color: T.alt }; if (cols) path([[W / 2, IN.y + 10 * u], [W / 2 + 4 * u, IN.y + IN.h * .5], [W / 2 - 3 * u, IN.y + IN.h - 10 * u]], o); else { const k = Math.ceil(n / 2), y = rects[k] ? (rects[k - 1].y + rects[k - 1].h + rects[k].y) / 2 : IN.y + IN.h / 2; path([[IN.x + IN.w, y], [IN.x + IN.w / 2, y + 6 * u], [IN.x, y - 3 * u]], o); } }
    ops.sort((a, b) => a.at - b.at); this.penOps = ops.filter(o => o.start).sort((a, b) => a.at - b.at);
    this.u = u; this.por = por; this.c = document.createElement('canvas');
    // كاميرا الشرح: تقرّب على العنصر اللي ينكتب ثم ترجع للسبورة كاملة قبل المسح
    const dur = ctx.scene.dur, ks = [{ at: 0, x: 0, y: 0, zoom: p.enter ? 1.0 : 1.015 }], lim = (p.eraseAt ?? dur) - 1.5;
    for (const f of focus) { const at = Math.max(f.at + .35, ks[ks.length - 1].at + .55); if (at > lim) break; const m = 1 - 1 / f.z; ks.push({ at, x: clamp((f.cx - W / 2) * m * 1.3, -W * m / 2, W * m / 2), y: clamp((f.cy - H / 2) * m * 1.3, -H * m / 2, H * m / 2), zoom: f.z, e: 'cinematic' }); }
    const lk = ks[ks.length - 1]; if (lim > lk.at + .4) ks.push({ ...lk, at: lim, zoom: lk.zoom + .02, e: 'float' });
    ks.push({ at: Math.max(lim + .8, ks[ks.length - 1].at + .5), x: 0, y: 0, zoom: 1.015, e: 'cinematic' }); this.keys = ks;
  }, draw(t, lt, ctx) {
    const X = ctx.X, { T, B, IN, u, por } = this, W = ctx.W, H = ctx.H, P = ctx.P, clear = !!ctx.project.transparent;
    const v = Math.floor(t * 60 / 8) % 3, q = p.q || 'pro', cam = PM.camera(lt, this.keys, { handheld: q === 'fast' ? .2 : .45 });
    // نزول السبورة أول مرة: جاذبية + نطة صغيرة
    const dk = p.enter ? lt / .42 : 9, dropY = dk < 1 ? -(1 - dk * dk) * H * .95 : p.enter ? -Math.abs(Math.sin((lt - .42) * Math.PI / .2)) * Math.exp(-(lt - .42) * 9) * 26 * u : 0, rot = p.enter ? (dk < 1 ? -.05 * (1 - dk) : .012 * Math.exp(-(lt - .42) * 8) * Math.cos((lt - .42) * 22)) : 0;
    if (!clear) { X.fillStyle = P.bg; X.fillRect(0, 0, W, H);
      const gx = W * (.62 + .05 * Math.sin(t * .35)), g = X.createRadialGradient(gx, H * .18, 0, gx, H * .3, Math.max(W, H) * .8); g.addColorStop(0, PM.withAlpha(P.ink, .17)); g.addColorStop(.5, PM.withAlpha(P.acc, .06)); g.addColorStop(1, PM.withAlpha(P.bg, 0)); X.fillStyle = g; X.fillRect(0, 0, W, H); }
    X.save(); PM.applyCam(X, cam, W, H); X.translate(W / 2, B.y); X.rotate(rot); X.translate(-W / 2, -B.y + dropY);
    if (!clear) this.surface(X, t, cam, ctx);
    // طبقة الحبر (لوحدها عشان الممسحة تمسحها وما تمسح السبورة)
    const c = this.c; if (c.width !== X.canvas.width || c.height !== X.canvas.height) { c.width = X.canvas.width; c.height = X.canvas.height; }
    const I = c.getContext('2d'); I.setTransform(1, 0, 0, 1, 0, 0); I.clearRect(0, 0, c.width, c.height); I.setTransform(X.getTransform()); I.lineJoin = 'round';
    let tip = null, lift = 0; const run = z => { for (const o of this.ops) { if (o.z !== z || lt <= o.at) continue; const k = clamp((lt - o.at) / o.dur); I.save(); const r = o.draw(I, o.start ? k : EASE.out(k), v); I.restore(); if (r && o.start) o.tip = r; } }; run(0); run(1);
    // حركة القلم: يمشي مع الضربة، ويتنقل بين الضربات، ويرتاح لو فيه سكتة
    const PO = this.penOps; let cur = -1; for (let i = 0; i < PO.length; i++) if (lt > PO[i].at) cur = i;
    const nxt = PO[cur + 1], o = PO[cur], end = o ? o.at + o.dur : 0, home = [W * .8, H * 1.12];
    if (o && lt <= end) tip = o.tip;
    else if (nxt || o) { const from = o ? (o.tip || o.start) : home, gap = nxt ? nxt.at - end : 9, rest = [from[0] + 54 * u, from[1] + 74 * u];
      if (!o) { const k = EASE.cinematic(prog(lt, nxt.at - .5, nxt.at)); tip = [lerp(home[0], nxt.start[0], k), lerp(home[1], nxt.start[1], k)]; lift = 1 - k; }
      else if (!nxt) { const k = EASE.inOut(prog(lt, end + .25, end + .95)); tip = [lerp(from[0], home[0], k), lerp(from[1], home[1], k)]; lift = Math.min(1, k * 4); if (k >= 1) tip = null; }
      else if (gap < .7) { const k = EASE.inOut(prog(lt, end, nxt.at)); tip = [lerp(from[0], nxt.start[0], k), lerp(from[1], nxt.start[1], k) - Math.sin(k * Math.PI) * 16 * u]; lift = Math.sin(k * Math.PI) * .6; }
      else { const a = EASE.inOut(prog(lt, end, end + .3)), b = EASE.inOut(prog(lt, nxt.at - .35, nxt.at)), h = [lerp(from[0], rest[0], a), lerp(from[1], rest[1], a) + Math.sin(t * 2.4) * 5 * u * a]; tip = [lerp(h[0], nxt.start[0], b), lerp(h[1], nxt.start[1], b)]; lift = a * (1 - b); } }
    // الممسحة
    let er = null; if (p.eraseAt != null && lt > p.eraseAt) { const k = EASE.inOut(prog(lt, p.eraseAt, p.eraseAt + (p.eraseDur || .45))), nS = por ? 5 : 4, pts = []; for (let i = 0; i <= nS; i++) pts.push([i % 2 ? IN.x - 30 * u : IN.x + IN.w + 30 * u, IN.y + IN.h * (i + .1) / nS]);
      I.save(); I.globalCompositeOperation = 'destination-out'; er = ctx.drawPath(I, pts, k, { width: IN.h / nS * 1.9, color: '#000', smooth: false }) || pts[0]; I.restore(); if (k >= 1) { I.save(); I.setTransform(1, 0, 0, 1, 0, 0); I.clearRect(0, 0, c.width, c.height); I.restore(); } tip = null; }
    if (T.chalk) { I.save(); I.globalCompositeOperation = 'destination-out'; I.fillStyle = 'rgba(0,0,0,.34)'; if (!this.gr) { const r = PM.rng(77); this.gr = Array.from({ length: 5200 }, () => [B.x + r() * B.w, B.y + r() * B.h, (.7 + r() * 1.9) * u]); } for (const [x, y, s] of this.gr) I.fillRect(x, y, s * 1.8, s); I.restore(); }
    X.save(); X.setTransform(1, 0, 0, 1, 0, 0); if (T.glow) { X.shadowColor = PM.withAlpha(T.acc, .75); X.shadowBlur = 16 * u; } X.drawImage(c, 0, 0); X.restore();
    if (er) this.eraser(X, er[0], er[1], u); if (tip) pen(X, tip[0], tip[1], u, T, lift);
    X.restore();
  }, surface(X, t, cam, ctx) {
    const { T, B, u } = this, r = T.frame ? 26 * u : 8 * u;
    if (T.frame) { PM.softShadow(X, 70 * u, 34 * u, .55); PM.rrect(X, B.x - 14 * u, B.y - 14 * u, B.w + 28 * u, B.h + 28 * u, r + 8 * u); const g = X.createLinearGradient(B.x, B.y, B.x + B.w * .3, B.y + B.h); g.addColorStop(0, T.frame[0]); g.addColorStop(.5, T.frame[1]); g.addColorStop(1, T.frame[0]); X.fillStyle = g; if (T.glow) { X.strokeStyle = g; X.lineWidth = 4 * u; X.stroke(); } else X.fill(); PM.noShadow(X); }
    else { X.save(); X.translate(W2(ctx), 0); X.rotate(.006); X.translate(-W2(ctx), 0); PM.softShadow(X, 60 * u, 30 * u, .5); PM.tornRect(X, B.x, B.y, B.w, B.h, 5, 3 * u); X.fillStyle = T.bot; X.fill(); PM.noShadow(X); X.restore(); }
    PM.rrect(X, B.x, B.y, B.w, B.h, r); const g = X.createLinearGradient(0, B.y, 0, B.y + B.h); g.addColorStop(0, T.top); g.addColorStop(1, T.bot); X.fillStyle = g; X.fill();
    X.save(); X.clip();
    if (T.dots) { X.fillStyle = T.dots; const s = 46 * u; for (let y = B.y + s; y < B.y + B.h; y += s) for (let x = B.x + s; x < B.x + B.w; x += s) X.fillRect(x, y, 3.4 * u, 3.4 * u); }
    if (T.fibers) { const k = PM.rng(31); X.lineWidth = 1.4 * u; for (let i = 0; i < 260; i++) { X.strokeStyle = `rgba(70,45,20,${.05 + k() * .12})`; const x = B.x + k() * B.w, y = B.y + k() * B.h; X.beginPath(); X.moveTo(x, y); X.lineTo(x + (k() - .5) * 60 * u, y + (k() - .5) * 14 * u); X.stroke(); } }
    if (T.chalk) { const k = PM.rng(12); for (let i = 0; i < 9; i++) { const x = B.x + k() * B.w, y = B.y + k() * B.h, R = (180 + k() * 320) * u, h = X.createRadialGradient(x, y, 0, x, y, R); h.addColorStop(0, 'rgba(240,240,225,.055)'); h.addColorStop(1, 'rgba(240,240,225,0)'); X.fillStyle = h; X.fillRect(x - R, y - R, R * 2, R * 2); } }
    // لمعة تمشي مع الكاميرا والوقت: السطح ما يموت أبدًا
    const lx = B.x + B.w * ((t * .045 + .15) % 1.5 - .25) - cam.x * .8, lg = X.createLinearGradient(lx - B.w * .3, B.y, lx + B.w * .3, B.y + B.h * .35), a = T.gloss || .1; lg.addColorStop(0, 'rgba(255,255,255,0)'); lg.addColorStop(.5, `rgba(255,255,255,${a})`); lg.addColorStop(1, 'rgba(255,255,255,0)'); X.fillStyle = lg; X.fillRect(B.x, B.y, B.w, B.h);
    const vg = X.createRadialGradient(B.x + B.w * .5, B.y + B.h * .4, B.h * .25, B.x + B.w * .5, B.y + B.h * .5, Math.max(B.w, B.h) * .78); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, `rgba(0,0,0,${T.light ? .13 : .3})`); X.fillStyle = vg; X.fillRect(B.x, B.y, B.w, B.h);
    X.restore();
    if (T.frame && !T.glow) { const y = B.y + B.h + 6 * u, w = B.w * .5, x = B.x + B.w * .25; PM.softShadow(X, 18 * u, 12 * u, .4); PM.rrect(X, x, y, w, 20 * u, 8 * u); X.fillStyle = T.frame[0]; X.fill(); PM.noShadow(X); [T.ink, T.acc, T.alt].forEach((c, i) => { PM.rrect(X, x + w * .1 + i * 92 * u, y - 15 * u, 78 * u, 15 * u, 7 * u); X.fillStyle = T.light ? '#F4F4F2' : '#ddd'; X.fill(); PM.rrect(X, x + w * .1 + i * 92 * u, y - 15 * u, 26 * u, 15 * u, 7 * u); X.fillStyle = c; X.fill(); }); }
    else if (!T.frame) for (const s of [0, 1]) { X.save(); X.translate(B.x + (s ? B.w - 40 * u : 40 * u), B.y + 6 * u); X.rotate(s ? .7 : -.7); X.fillStyle = 'rgba(255,250,235,.55)'; X.fillRect(-80 * u, -20 * u, 160 * u, 40 * u); X.restore(); }
  }, eraser(X, x, y, u) { X.save(); X.translate(x, y); X.rotate(-.12); PM.softShadow(X, 26 * u, 16 * u, .45); PM.rrect(X, -105 * u, -58 * u, 210 * u, 116 * u, 18 * u); X.fillStyle = '#3A3D42'; X.fill(); PM.noShadow(X); PM.rrect(X, -105 * u, 26 * u, 210 * u, 34 * u, 10 * u); X.fillStyle = '#CFC9BC'; X.fill(); PM.rrect(X, -80 * u, -40 * u, 160 * u, 12 * u, 6 * u); X.fillStyle = 'rgba(255,255,255,.16)'; X.fill(); X.restore(); } };
}
const W2 = ctx => ctx.W / 2;
/* قلم سبورة (أو طبشورة) بظل يبعد إذا ارتفع */
function pen(X, x, y, u, T, lift = 0) {
  const s = 1.25 * u; X.save(); X.translate(x, y - lift * 14 * u); X.rotate(-.62 + lift * .1); X.shadowColor = 'rgba(0,0,0,.34)'; X.shadowBlur = (10 + lift * 22) * u; X.shadowOffsetX = (10 + lift * 26) * u; X.shadowOffsetY = (14 + lift * 30) * u;
  if (T.chalk) { PM.rrect(X, -13 * s, 0, 26 * s, 120 * s, 9 * s); X.fillStyle = '#F6F3EA'; X.fill(); X.restore(); return; }
  X.beginPath(); X.moveTo(-5 * s, 0); X.lineTo(5 * s, 0); X.lineTo(13 * s, 34 * s); X.lineTo(20 * s, 44 * s); X.lineTo(20 * s, 262 * s); X.quadraticCurveTo(0, 276 * s, -20 * s, 262 * s); X.lineTo(-20 * s, 44 * s); X.lineTo(-13 * s, 34 * s); X.closePath(); X.fillStyle = '#F5F5F3'; X.fill(); PM.noShadow(X);
  X.fillStyle = '#17181A'; X.beginPath(); X.moveTo(-5 * s, 0); X.lineTo(5 * s, 0); X.lineTo(13 * s, 34 * s); X.lineTo(-13 * s, 34 * s); X.closePath(); X.fill();
  X.fillStyle = T.acc; X.fillRect(-20 * s, 150 * s, 40 * s, 80 * s); X.fillStyle = 'rgba(0,0,0,.16)'; X.fillRect(6 * s, 44 * s, 14 * s, 216 * s); X.fillStyle = 'rgba(255,255,255,.75)'; X.fillRect(-13 * s, 50 * s, 6 * s, 196 * s); X.restore();
}
