/* nalahmedy-video · محرك الكفرات والثمبنيل
   window.render(spec) يرسم كفر واحد ويرجّع PNG (dataURL).
   spec: { fmt: '9x16'|'3x4'|'yt', title1, title2, chip:{emoji,text,emph}, card:{image,caption}, badge:true,
           person:'cutout.png', personSide:'right'|'left', icon:'🎮' (بدل الكارد بالثمبنيل), theme:{acc,bg,cream} } */
const cv = document.getElementById('c'), X = cv.getContext('2d');
let TH = { acc: '#4F8CFF', bg: '#101318', cream: '#F4F6FA' }, W = 1080, H = 1920;
const EMOJI = '"Segoe UI Emoji","Apple Color Emoji","Noto Color Emoji",sans-serif';
const font = (f, s, w = 700) => `${w} ${s}px ${f === 'T' ? 'T, L' : f === 'S' ? 'S, LS' : f}, C`;   // L/LS: لاتيني بديل للحروف الناقصة
let SUP = 'T';                                                // خط الشريحة وتعليق الصورة: المساند لو الهوية حددته
const hexA = (h, a) => { const n = parseInt(h.slice(1), 16); return `rgba(${n >> 16 & 255},${n >> 8 & 255},${n & 255},${a})`; };
function rrect(x, y, w, h, r) { r = Math.max(0, Math.min(r, w / 2, h / 2)); X.beginPath(); X.moveTo(x + r, y); X.arcTo(x + w, y, x + w, y + h, r); X.arcTo(x + w, y + h, x, y + h, r); X.arcTo(x, y + h, x, y, r); X.arcTo(x, y, x + w, y, r); X.closePath(); }
const load = src => new Promise(r => { if (!src) return r(null); const i = new Image(); i.onload = () => r(i); i.onerror = () => r(null); i.src = src; });

/* نص تجارب: كل كلمة لحالها بحدود حبرها (ذيل ق/ل ما يدخل بالكلمة اللي بعده) */
function ink(w) { X.textAlign = 'right'; X.direction = 'rtl'; const m = X.measureText(w); return { L: Math.max(0, m.actualBoundingBoxLeft), R: Math.max(0, m.actualBoundingBoxRight), A: m.actualBoundingBoxAscent, D: m.actualBoundingBoxDescent }; }
function lineW(s, size, f = 'T') { X.font = font(f, size); const ws = s.split(' '); return ws.reduce((a, w) => { const k = ink(w); return a + k.L + k.R; }, 0) + size * .28 * (ws.length - 1); }
/* حدود الصندوق حول السطر من الحبر الفعلي: النقاط والذيول تحت السطر تبقى داخل الصندوق مهما كان الخط */
function vbox(s, size, f, off, half, pad) {
  X.save(); X.font = font(f, size); X.textBaseline = 'middle'; const k = s.split(' ').map(ink), A = Math.max(...k.map(i => i.A)), D = Math.max(...k.map(i => i.D)); X.restore();
  return { top: Math.min(-half, off - A - pad), bot: Math.max(half, off + D + pad), inkTop: off - A, inkBot: off + D };
}
function drawLine(s, cx, y, size, color, opt = {}) {
  const f = opt.f || 'T'; X.save(); X.font = font(f, size); X.textBaseline = 'middle'; X.direction = 'rtl'; X.textAlign = 'right'; X.fillStyle = color;
  if (opt.shadow) { X.shadowColor = opt.shadow; X.shadowBlur = size * .25; X.shadowOffsetY = size * .06; }
  const tw = lineW(s, size, f); let r = cx + tw / 2;
  for (const w of s.split(' ')) { const k = ink(w), x = r - k.R; if (opt.emph && opt.emph.includes(w)) { X.fillStyle = TH.acc; } else X.fillStyle = color; X.fillText(w, x, y); r = x - k.L - size * .28; }
  X.restore(); return tw;
}
/* يكبّر الخط لين يعبّي العرض المسموح (وينزل لسطرين لو لازم) */
function fit(s, maxW, maxSize, minSize = 40, f = 'T') { let size = maxSize; while (size > minSize && lineW(s, size, f) > maxW) size -= 2; return size; }
function wrap2(s, maxW, maxSize) {
  const one = fit(s, maxW, maxSize); if (one >= maxSize * .72 || !s.includes(' ')) return [[s], one];
  const ws = s.split(' '); let best = null;
  for (let i = 1; i < ws.length; i++) { const a = ws.slice(0, i).join(' '), b = ws.slice(i).join(' '); const sz = Math.min(fit(a, maxW, maxSize), fit(b, maxW, maxSize)); if (!best || sz > best[1]) best = [[a, b], sz]; }
  return best;
}

function background() {
  X.fillStyle = TH.bg; X.fillRect(0, 0, W, H);
  const g = X.createRadialGradient(W * .5, -H * .05, 0, W * .5, -H * .05, Math.max(W, H) * .75);
  g.addColorStop(0, hexA(TH.acc, .42)); g.addColorStop(.45, hexA(TH.acc, .10)); g.addColorStop(1, 'rgba(0,0,0,0)'); X.fillStyle = g; X.fillRect(0, 0, W, H);
  X.fillStyle = 'rgba(241,236,225,.07)'; const s = Math.round(Math.min(W, H) / 28);           // شبكة نقاط خفيفة
  for (let y = s / 2; y < H; y += s) for (let x = s / 2; x < W; x += s) X.fillRect(x, y, 2, 2);
  const v = X.createRadialGradient(W / 2, H / 2, Math.min(W, H) * .3, W / 2, H / 2, Math.max(W, H) * .8); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,.55)'); X.fillStyle = v; X.fillRect(0, 0, W, H);
}
// نص فوق لون التمييز: داكن إذا اللون فاتح (أصفر مثلًا)، وإلا أبيض
const lum = h => { const n = parseInt(String(h).slice(1), 16); return (.299 * (n >> 16 & 255) + .587 * (n >> 8 & 255) + .114 * (n & 255)) / 255; };
const onAcc = () => lum(TH.acc) > .62 ? (lum(TH.bg) < .3 ? TH.bg : '#111418') : '#FFFFFF';
const LAST = window.LAST = {};                                // حدود آخر صندوق وشريحة (للاختبار)
function titleBox(s, cx, cy, size, rot = -.035) {             // السطر المهم: أبيض على صندوق برتقالي مائل بحد أبيض
  X.font = font('T', size); const tw = lineW(s, size), padX = size * .35, bh = size * 1.56;
  const V = vbox(s, size, 'T', size * .04, bh / 2, size * .12), h = V.bot - V.top; cy += -bh / 2 - V.top; LAST.title = { ...V, size };
  X.save(); X.translate(cx, cy); X.rotate(rot); X.shadowColor = 'rgba(0,0,0,.45)'; X.shadowBlur = size * .4; X.shadowOffsetY = size * .12;
  X.fillStyle = TH.acc; rrect(-tw / 2 - padX, V.top, tw + padX * 2, h, size * .12); X.fill(); X.shadowColor = 'transparent';
  X.lineWidth = Math.max(4, size * .07); X.strokeStyle = '#FFFFFF'; X.stroke(); X.restore();
  X.save(); X.translate(cx, cy); X.rotate(rot); drawLine(s, 0, size * .04, size, onAcc()); X.restore();
  return { w: tw + padX * 2, h };
}
function asterisk(cx, cy, r, color) { X.save(); X.translate(cx, cy); X.strokeStyle = color; X.lineCap = 'round'; X.lineWidth = r * .22; for (let i = 0; i < 8; i++) { X.rotate(Math.PI / 4); X.beginPath(); X.moveTo(0, r * .2); X.lineTo(0, r); X.stroke(); } X.restore(); }
function badge(cx, cy, s) {
  X.save(); X.translate(cx, cy); X.rotate(.08); X.shadowColor = 'rgba(0,0,0,.4)'; X.shadowBlur = s * .3; X.fillStyle = TH.acc; rrect(-s / 2, -s / 2, s, s, s * .22); X.fill();
  X.shadowColor = 'transparent'; X.lineWidth = s * .07; X.strokeStyle = '#FFF'; X.stroke(); X.restore(); asterisk(cx, cy, s * .32, onAcc());
}
function card(img, caption, cx, cy, w, rot = -.06, withBadge = true) {   // صورة بإطار بولارويد مائل
  const ih = img ? w * .92 * img.height / img.width : w * .6, h = w * .08 + ih + (caption ? w * .2 : w * .06);
  X.save(); X.translate(cx, cy); X.rotate(rot); X.shadowColor = 'rgba(0,0,0,.5)'; X.shadowBlur = w * .08; X.shadowOffsetY = w * .03;
  X.fillStyle = TH.cream; rrect(-w / 2, -h / 2, w, h, w * .03); X.fill(); X.shadowColor = 'transparent';
  if (img) { X.save(); rrect(-w * .46, -h / 2 + w * .04, w * .92, ih, w * .02); X.clip(); X.drawImage(img, -w * .46, -h / 2 + w * .04, w * .92, ih); X.restore(); }
  if (caption) drawLine(caption, 0, -h / 2 + w * .04 + ih + w * .1, fit(caption, w * .85, w * .085, 20, SUP), TH.bg, { f: SUP });
  X.restore();
  if (withBadge) badge(cx + w * .46, cy - h / 2 + w * .02, w * .2);
  return h;
}
function chip(c, cx, cy, size) {
  const width = () => lineW(c.text, size, SUP) + (c.emoji ? size * 1.15 : 0) + size * .9;
  while (size > 20 && width() > W * .92) size -= 2;            // النص الطويل يصغر بدل ما ينقص
  const ew = c.emoji ? size * 1.15 : 0, w = width(), h0 = size * 1.55;
  const V = vbox(c.text, size, SUP, size * .05, h0 / 2, size * .14), h = V.bot - V.top;
  cy = Math.min(cy - h0 / 2 - V.top, H - H * .02 - w * .015 - V.bot); LAST.chip = { ...V, size };   // يكبر لتحت، ويبقى داخل الإطار
  cx = Math.min(Math.max(cx, w / 2 + W * .03), W - w / 2 - W * .03);   // ويبقى داخل الإطار
  X.save(); X.translate(cx, cy); X.rotate(-.03); X.shadowColor = 'rgba(0,0,0,.4)'; X.shadowBlur = size * .4; X.fillStyle = TH.cream; rrect(-w / 2, V.top, w, h, size * .2); X.fill(); X.restore();
  X.save(); X.translate(cx, cy); X.rotate(-.03);
  drawLine(c.text, -ew / 2 + size * .05, size * .05, size, TH.bg, { emph: c.emph ? c.emph.split(' ') : [], f: SUP });
  if (c.emoji) { X.font = `${size}px ${EMOJI}`; X.textAlign = 'center'; X.textBaseline = 'middle'; X.fillText(c.emoji, w / 2 - size * .75, size * .02); }
  X.restore(); return w;
}
/* يلقى الراس من الشفافية (أعلى بكسلات معتمة) ويقص حوله (راس + صدر) — القص الواسع (يد ممدودة) ما يغطي الكفر */
function bust(img, ratio = .95) {
  const s = 300 / img.height, c = document.createElement('canvas'); c.width = Math.max(1, Math.round(img.width * s)); c.height = 300;
  const x = c.getContext('2d'); x.drawImage(img, 0, 0, c.width, c.height); const d = x.getImageData(0, 0, c.width, c.height).data;
  let top = 0; for (let y = 0; y < c.height; y++) { let n = 0; for (let i = 0; i < c.width; i++) if (d[(y * c.width + i) * 4 + 3] > 128) n++; if (n > c.width * .02) { top = y; break; } }
  let sx = 0, n = 0; for (let y = top; y < Math.min(c.height, top + 45); y++) for (let i = 0; i < c.width; i++) if (d[(y * c.width + i) * 4 + 3] > 128) { sx += i; n++; }
  const hx = n ? sx / n / s : img.width / 2, cw = Math.min(img.width, img.height * ratio), x0 = Math.max(0, Math.min(img.width - cw, hx - cw / 2));
  const o = document.createElement('canvas'); o.width = Math.round(cw); o.height = Math.round(img.height - top / s); o.getContext('2d').drawImage(img, x0, top / s, cw, o.height, 0, 0, cw, o.height);
  o.headX = (hx - x0) / cw; return o;
}
/* الشخص: قص بحد برتقالي + توهج (قاعدة الهوية رقم 5) */
function person(img, x, bottom, h, flip = false) {
  const w = h * img.width / img.height, y = bottom - h, r = Math.max(6, h * .011);
  const c = document.createElement('canvas'); c.width = Math.ceil(w + r * 4); c.height = Math.ceil(h + r * 4); const cx = c.getContext('2d');
  const m = document.createElement('canvas'); m.width = c.width; m.height = c.height; const mx = m.getContext('2d');
  if (flip) { mx.translate(m.width, 0); mx.scale(-1, 1); } mx.drawImage(img, r * 2, r * 2, w, h); mx.setTransform(1, 0, 0, 1, 0, 0);
  mx.globalCompositeOperation = 'source-in'; mx.fillStyle = TH.acc; mx.fillRect(0, 0, m.width, m.height);
  for (let a = 0; a < 6.283; a += .35) cx.drawImage(m, Math.cos(a) * r, Math.sin(a) * r);
  if (flip) { cx.save(); cx.translate(c.width, 0); cx.scale(-1, 1); cx.drawImage(img, r * 2, r * 2, w, h); cx.restore(); } else cx.drawImage(img, r * 2, r * 2, w, h);
  X.save(); X.shadowColor = hexA(TH.acc, .75); X.shadowBlur = h * .06; X.drawImage(c, x - r * 2, y - r * 2); X.restore();
  X.drawImage(c, x - r * 2, y - r * 2);
  return { x, y, w, h };
}
function bigIcon(e, cx, cy, s, rot = .12) {
  X.save(); X.translate(cx, cy); X.rotate(rot); X.font = `${s}px ${EMOJI}`; X.textAlign = 'center'; X.textBaseline = 'middle';
  X.shadowColor = 'rgba(0,0,0,.5)'; X.shadowBlur = s * .15; X.shadowOffsetY = s * .05; X.fillText(e, 0, 0); X.restore();
}

/* ════════ التخطيطات ════════ */
async function layoutVertical(S, IMG) {                      // 9:16 و 3:4 — كل المهم داخل مربع 3:4 بالنص (شبكة البروفايل)
  const tall = S.fmt === '9x16', top = tall ? (H - W * 4 / 3) / 2 : 0, safeH = tall ? W * 4 / 3 : H, m = W * .07;
  let y = top + safeH * .1;
  if (S.title1) { const [L, sz] = wrap2(S.title1, W - m * 2, W * .12); for (const l of L) { drawLine(l, W / 2, y, sz, '#FFFFFF', { shadow: 'rgba(0,0,0,.6)' }); y += sz * 1.15; } y += W * .015; }
  if (S.title2) { const [L, sz] = wrap2(S.title2, W - m * 2.6, W * .11); for (const l of L) { const b = titleBox(l, W / 2, y + sz * .55, sz); y += b.h * 1.05; } }
  const side = S.personSide || 'right', titleEnd = y + W * .03;
  if (IMG.person) {
    const P = bust(IMG.person), pH = Math.max(H - titleEnd, H * .45), pw = pH * P.width / P.height;
    const faceX = side === 'right' ? W * .67 : W * .33; let px = faceX - P.headX * pw;
    person(P, px, titleEnd + pH, pH);
  }
  const colX = side === 'right' ? W * .23 : W * .77, cw = W * .34;  // عمود الكارد والشريحة عكس جهة الوجه
  let cy = titleEnd + W * .06;
  if (IMG.card) { const h = card(IMG.card, S.card.caption, colX, cy + cw * .45, cw, side === 'right' ? -.06 : .06, S.badge !== false); cy += h + W * .1; }
  else if (S.icon) { bigIcon(S.icon, colX, cy + W * .14, W * .28); cy += W * .36; }
  if (S.chip) chip(S.chip, colX, cy, W * .055);
}
async function layoutYT(S, IMG) {                            // ثمبنيل 16:9: نص ضخم جهة، الشخص الجهة الثانية
  const side = S.personSide || 'right', textCx = side === 'right' ? W * .33 : W * .67, colW = W * .58;
  if (IMG.person) { const P = bust(IMG.person, 1.0), pH = H * .98, pw = pH * P.width / P.height, faceX = side === 'right' ? W * .76 : W * .24; person(P, faceX - P.headX * pw, H + 4 + H * .06, pH); }
  let y = H * .2;
  if (S.title1) { const [L, sz] = wrap2(S.title1, colW, H * .17); for (const l of L) { drawLine(l, textCx, y, sz, '#FFFFFF', { shadow: 'rgba(0,0,0,.7)' }); y += sz * 1.12; } y += H * .02; }
  if (S.title2) { const [L, sz] = wrap2(S.title2, colW * .92, H * .16); for (const l of L) { const b = titleBox(l, textCx, y + sz * .6, sz); y += b.h * 1.08; } }
  const bx = side === 'right' ? W * .58 : W * .42;
  const below = y + H * .04, cornerX = side === 'right' ? W * .1 : W * .9;          // تحت العنوان: الكارد/الرسمة بالزاوية، والشريحة جنبها
  if (IMG.card) card(IMG.card, S.card.caption, cornerX + (side === 'right' ? W * .02 : -W * .02), Math.max(below + H * .14, H * .82), W * .17, -.07, S.badge !== false);
  else if (S.icon) bigIcon(S.icon, cornerX, Math.max(below + H * .1, H * .83), H * .22);
  if (S.chip) chip(S.chip, textCx + (side === 'right' ? W * .07 : -W * .07), Math.min(H * .92, below + H * .08), H * .062);
}

window.render = async S => {
  if (S.theme) TH = Object.assign({}, TH, S.theme);
  SUP = S.support ? 'S' : 'T';
  [W, H] = S.fmt === '9x16' ? [1080, 1920] : S.fmt === '3x4' ? [1080, 1440] : [1920, 1080];
  cv.width = W; cv.height = H;
  for (const f of [font('T', 60), font('C', 60, 700), font(SUP, 60)]) { try { await document.fonts.load(f, 'أب ab 5'); } catch (e) { } }
  try { await document.fonts.ready; } catch (e) { }
  const IMG = { person: await load(S.person), card: S.card ? await load(S.card.image) : null };
  X.setTransform(1, 0, 0, 1, 0, 0); X.globalAlpha = 1; background();
  if (S.fmt === 'yt') await layoutYT(S, IMG); else await layoutVertical(S, IMG);
  return cv.toDataURL('image/png');
};
