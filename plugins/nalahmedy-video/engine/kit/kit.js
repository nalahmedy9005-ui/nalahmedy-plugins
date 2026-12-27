/* nalahmedy-video · motion kit
   كل عنصر = دالة رسم حتمية: الفريم t يعتمد على t بس (بلا Math.random ولا وقت حقيقي).
   window.setup(o) ثم window.render(t) — الخلفية شفافة، والراسم يحوّلها ProRes 4444 بقناة شفافية.
   الأنواع: searchbar · spaced · particles · ring · glitch · flash · claude · glass · lower  (التفاصيل بـ references/motion-kit.md) */
const cv = document.getElementById('c'), X = cv.getContext('2d');
const TH = { acc: '#4F8CFF', bg: '#101318', cream: '#F4F6FA', beige: '#8A93A3' };   // محايد، وتغطيه هوية المشروع عبر theme
// نص فوق لون التمييز: داكن إذا اللون فاتح (أصفر مثلًا)، وإلا أبيض
const lum = h => { const n = parseInt(String(h).slice(1), 16); return (.299 * (n >> 16 & 255) + .587 * (n >> 8 & 255) + .114 * (n & 255)) / 255; };
const onAcc = () => lum(TH.acc) > .62 ? (lum(TH.bg) < .3 ? TH.bg : '#111418') : '#FFFFFF';
const CLAUDE_ORANGE = '#D97757';   // لون أيقونة كلود الأصلي (ليس لون هوية)
let O = {}, W = 1920, H = 1080, u = 1, ST = {};

/* ── math ── */
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const prog = (t, a, d) => cl((t - a) / d);
const lerp = (a, b, k) => a + (b - a) * k;
const eo = x => 1 - Math.pow(1 - cl(x), 3);
const ei = x => Math.pow(cl(x), 3);
const eio = x => { x = cl(x); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const expo = x => { x = cl(x); return x === 1 ? 1 : 1 - Math.pow(2, -10 * x); };
const back = (x, s = 1.7) => { x = cl(x); return 1 + (s + 1) * Math.pow(x - 1, 3) + s * Math.pow(x - 1, 2); };
const elastic = x => { x = cl(x); return x === 0 || x === 1 ? x : Math.pow(2, -9 * x) * Math.sin((x * 10 - .75) * 2.094) + 1; };
function rng(seed) { let a = seed >>> 0; const r = () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; }; r.range = (x, y) => x + (y - x) * r(); return r; }
const hexA = (h, a) => { const n = parseInt(h.slice(1), 16); return `rgba(${n >> 16 & 255},${n >> 8 & 255},${n & 255},${a})`; };

/* ── Arabic helpers ── */
const NOLEFT = new Set('اأإآدذرزوؤةىءـ'.split(''));
const isAr = c => /[ؠ-يٱ-ۓ]/.test(c);
/* كشيدة: n تطويلة موزعة على وصلات شرعية بس (يحافظ على لام-ألف) — نسخة عربية من تباعد الحروف */
function joins(s) { const j = []; for (let i = 0; i < s.length - 1; i++) { const a = s[i], b = s[i + 1]; if (isAr(a) && isAr(b) && !NOLEFT.has(a) && !(a === 'ل' && 'اأإآ'.includes(b))) j.push(i); } return j; }
function kashida(s, n) { const j = joins(s); if (!j.length || n <= 0) return s; const per = new Array(j.length).fill(0); for (let i = 0; i < n; i++) per[(i * 7) % j.length]++; let out = '', k = 0; for (let i = 0; i < s.length; i++) { out += s[i]; if (k < j.length && j[k] === i) { out += 'ـ'.repeat(per[k]); k++; } } return out; }
/* كتابة حرف حرف مع الحفاظ على شكل الوصل (ZWJ) */
function typeSub(s, k) { const n = Math.round(cl(k) * s.length); let r = s.slice(0, n); if (n > 0 && n < s.length && isAr(r[n - 1]) && isAr(s[n]) && !NOLEFT.has(r[n - 1])) r += '‍'; return r; }
function font(f, size, w = 700) { return `${w} ${size}px ${f === 'T' ? 'T, L' : f}, C`; }   // تجارب مو موجود؟ يرجع لـCairo
function wrap(s, maxW, size) { const words = s.split(' '), lines = []; let cur = ''; for (const w of words) { const t = cur ? cur + ' ' + w : w; if (measureT(t, 'T', size) > maxW && cur) { lines.push(cur); cur = w; } else cur = t; } if (cur) lines.push(cur); return lines; }
/* خط تجارب: ذيل ق/ل/ف الأخير يمتد يسار الكلمة ← نرسم كل كلمة لحالها ونقيس بحدود الحبر الفعلية (مو عرض الحرف)
   عشان الذيل ما يدخل بالكلمة اللي بعده مهما تقلص السطر */
const GAP = .30;
function ink(w) { X.textAlign = 'right'; X.direction = 'rtl'; const m = X.measureText(w); return { L: Math.max(0, m.actualBoundingBoxLeft), R: Math.max(0, m.actualBoundingBoxRight) }; }
function measureT(s, f, size) { X.font = font(f, size); if (f !== 'T' || !s.includes(' ')) return X.measureText(s).width; const ws = s.split(' '); return ws.reduce((a, w) => { const k = ink(w); return a + k.L + k.R; }, 0) + GAP * size * (ws.length - 1); }
function txt(s, x, y, o = {}) {
  const f = o.f || 'T', size = o.size || 80 * u;
  X.save(); X.font = font(f, size, o.w || 700); X.direction = o.dir || 'rtl'; X.textBaseline = 'middle';
  X.globalAlpha *= o.alpha ?? 1; if (o.shadow) { X.shadowColor = o.shadow; X.shadowBlur = o.blur ?? 30 * u; }
  const draw = (str, xx, al) => { X.textAlign = al; if (o.stroke) { X.lineWidth = o.stroke; X.strokeStyle = o.strokeColor || TH.bg; X.lineJoin = 'round'; X.strokeText(str, xx, y); } X.fillStyle = o.color || TH.cream; X.fillText(str, xx, y); };
  if (f === 'T' && s.includes(' ') && (o.dir || 'rtl') === 'rtl') {
    const tw = measureT(s, f, size), al = o.align || 'center'; X.font = font(f, size, o.w || 700);
    let r = al === 'center' ? x + tw / 2 : al === 'right' ? x : x + tw;     // حافة الحبر اليمنى للسطر
    for (const w of s.split(' ')) { const k = ink(w), xx = r - k.R; draw(w, xx, 'right'); r = xx - k.L - GAP * size; }
  } else draw(s, x, o.align || 'center');
  X.restore();
}
function rrect(x, y, w, h, r) { r = Math.max(0, Math.min(r, w / 2, h / 2)); X.beginPath(); X.moveTo(x + r, y); X.arcTo(x + w, y, x + w, y + h, r); X.arcTo(x + w, y + h, x, y + h, r); X.arcTo(x, y + h, x, y, r); X.arcTo(x, y, x + w, y, r); X.closePath(); }
function dim(a, r = .75) { if (a <= 0) return; const g = X.createRadialGradient(W / 2, H / 2, 0, W / 2, H / 2, Math.max(W, H) * r); g.addColorStop(0, `rgba(10,10,10,${a})`); g.addColorStop(1, `rgba(10,10,10,${a * .35})`); X.fillStyle = g; X.fillRect(0, 0, W, H); }
/* إدخال/إخراج قياسي: تمويه + شفافية */
function inout(t, d, inD = .6, outD = .5) { return { k: eo(prog(t, 0, inD)), q: ei(prog(t, d - outD, outD)) }; }

/* ════════════ searchbar — مربع أسود يدور ← شريط بحث ← كتابة ← ضغطة ← زوم للداخل ════════════
   o: text, bg:'light'|'dark', typeSpeed(ث/حرف) — النهاية شفافة (تكشف اللقطة تحتها بآخر 0.35ث) */
function searchbar(t) {
  const d = O.dur, text = O.text || 'اكتب هنا', light = (O.bg || 'light') === 'light';
  const cx = W / 2, cy = H / 2, BW = (O.barW || 1000) * u, BH = 112 * u;
  const tType = 2.0, cps = O.typeSpeed || .1, tEnd = tType + text.length * cps, tClick = tEnd + 1.0;
  const zk = eio(prog(t, tClick + .12, d - tClick - .12 - .2)), fadeOut = prog(t, d - .35, .35);
  X.save(); X.globalAlpha = 1 - fadeOut;
  const g = X.createRadialGradient(cx, cy, 0, cx, cy, W * .7);
  if (light) { g.addColorStop(0, '#FFFFFF'); g.addColorStop(1, '#C9C6C0'); } else { g.addColorStop(0, '#2A2725'); g.addColorStop(1, '#0B0B0B'); }
  X.fillStyle = g; X.fillRect(0, 0, W, H);
  X.translate(cx, cy); X.scale(1 + zk * 7, 1 + zk * 7); X.translate(-cx, -cy);
  const k1 = back(prog(t, .1, .5)), spin = (1 - eo(prog(t, .1, 1.0))) * Math.PI * 1.5, sq = eio(prog(t, .95, .3)), m = eio(prog(t, 1.2, .6));
  const w = lerp(70 * u, BW, m) * k1, h = lerp(70 * u, BH, m) * k1, rad = lerp(8 * u, BH / 2, m);
  X.save(); X.translate(cx, cy); X.rotate(spin + Math.PI / 4 * (1 - sq));
  X.shadowColor = 'rgba(0,0,0,.45)'; X.shadowBlur = 60 * u; X.shadowOffsetY = 22 * u;
  const bar = light ? '#121212' : TH.cream, ink = light ? TH.cream : TH.bg;
  X.fillStyle = bar; rrect(-w / 2, -h / 2, w, h, rad); X.fill(); X.restore();
  const ic = eo(prog(t, 1.75, .35));
  if (ic > 0) { // أيقونات يسار (عربي): مكبر + مايك
    X.save(); X.globalAlpha *= ic; X.strokeStyle = ink; X.lineWidth = 5 * u; X.lineCap = 'round';
    const mx = cx - BW / 2 + 70 * u, hit = prog(t, tClick, .25) > 0 && prog(t, tClick, .25) < 1;
    if (hit) { X.strokeStyle = TH.acc; }
    X.beginPath(); X.arc(mx, cy - 6 * u, 17 * u, 0, 6.283); X.stroke(); X.beginPath(); X.moveTo(mx + 12 * u, cy + 6 * u); X.lineTo(mx + 26 * u, cy + 20 * u); X.stroke();
    X.strokeStyle = ink; const nx = mx + 70 * u; rrect(nx - 9 * u, cy - 24 * u, 18 * u, 32 * u, 9 * u); X.stroke();
    X.beginPath(); X.arc(nx, cy - 2 * u, 18 * u, 0.15 * Math.PI, 0.85 * Math.PI); X.stroke(); X.beginPath(); X.moveTo(nx, cy + 16 * u); X.lineTo(nx, cy + 26 * u); X.stroke(); X.restore();
    // الكتابة: من اليمين
    const s = typeSub(text, prog(t, tType, text.length * cps));
    // حجم الكلام على قد الشريط (بين النص اليمين والمكبر/المايك يسار) — النص الطويل يصغر بدل ما يطلع برا
    const fs = Math.min(60 * u, 60 * u * (BW - 270 * u) / Math.max(1, measureT(text, 'T', 60 * u)));
    const tw = measureT(s.replace('‍', ''), 'T', fs), rx = cx + BW / 2 - 60 * u;
    txt(s, rx, cy + 4 * u, { size: fs, color: ink, align: 'right' });
    const blink = (Math.floor(t * 2.2) % 2 === 0) || (t > tType && t < tEnd);
    if (blink && t < tClick + .1) { X.fillStyle = TH.acc; X.fillRect(rx - tw - 14 * u, cy - fs / 2, 5 * u, fs); }
    // مؤشر الماوس يجي ويضغط على المكبر
    const ka = eio(prog(t, tEnd + .25, .65)), px = lerp(W * .82, mx + 6 * u, ka), py = lerp(H * .9, cy + 4 * u, ka);
    if (ka > 0) {
      const press = 1 - .22 * Math.sin(Math.PI * prog(t, tClick - .05, .2)); X.save(); X.translate(px, py); X.scale(press * u * 1.6, press * u * 1.6);
      X.fillStyle = '#FFFFFF'; X.strokeStyle = '#111'; X.lineWidth = 1.6; X.beginPath(); X.moveTo(0, 0); X.lineTo(0, 30); X.lineTo(8, 23); X.lineTo(13, 34); X.lineTo(18, 32); X.lineTo(13, 21); X.lineTo(23, 21); X.closePath(); X.fill(); X.stroke(); X.restore();
      const rp = prog(t, tClick, .45); if (rp > 0 && rp < 1) { X.strokeStyle = hexA(TH.acc, 1 - rp); X.lineWidth = 4 * u; X.beginPath(); X.arc(mx, cy - 6 * u, (20 + 50 * eo(rp)) * u, 0, 6.283); X.stroke(); }
    }
  }
  X.restore();
  // بعد الضغطة: يتحول أسود قبل الكشف
  const blk = eio(prog(t, tClick + .35, .4)) * (1 - fadeOut); if (blk > 0) { X.fillStyle = `rgba(0,0,0,${blk})`; X.fillRect(0, 0, W, H); }
}
searchbar.marks = o => { const tEnd = 2.0 + (o.text || 'اكتب هنا').length * (o.typeSpeed || .1); return { typeStart: 2.0, typeEnd: tEnd, click: tEnd + 1.0 }; };

/* ════════════ spaced — جملة تبدأ ممطوطة (كشيدة) وتنضم بنعومة، دخول بتمويه ════════════
   o: text, sub, size, color, subColor, y(0..1), maxK (أقصى تطويلات), dim */
function spaced(t) {
  const d = O.dur, { k, q } = inout(t, d, .9, .55), size = (O.size || 110) * u, y = (O.y ?? .5) * H;
  dim((O.dim ?? .45) * k * (1 - q));
  const s = O.text || '', tight = 1 - eio(prog(t, .05, d * .8));
  if (ST.maxK === undefined) { let k = O.maxK ?? Math.min(18, joins(s).length * 3); while (k > 0 && measureT(kashida(s, k + 1), 'T', size) * 1.04 > W * .86) k--; ST.maxK = k; }   // أعرض نسخة لازم تدخل الإطار
  const maxK = ST.maxK;
  const nf = tight * maxK, n0 = Math.floor(nf), fr = nf - n0, s0 = kashida(s, n0), s1 = kashida(s, n0 + 1);
  const w0 = measureT(s0, 'T', size), w1 = measureT(s1, 'T', size), sx = lerp(w0, w1, fr) / w0;
  X.save(); X.filter = `blur(${((1 - k) * 16 + q * 18) * u}px)`; X.globalAlpha = k * (1 - q);
  X.translate(W / 2, y - q * 30 * u); X.scale(sx * (1.04 - .04 * k), 1.04 - .04 * k);
  txt(s0, 0, 0, { size, color: O.color || TH.cream, shadow: 'rgba(0,0,0,.55)', blur: 40 * u }); X.restore();
  if (O.sub) { const ks = eo(prog(t, .7, .6)); X.save(); X.globalAlpha = ks * (1 - q); X.filter = `blur(${(1 - ks) * 10 * u}px)`; txt(O.sub, W / 2, y + size * .95, { size: size * .42, color: O.subColor || TH.acc, shadow: 'rgba(0,0,0,.6)' }); X.restore(); }
}

/* ════════════ particles — نص يتجمّع من ذرات غبار ثم يتطاير ════════════
   o: text (أرقام/لاتيني أو عربي), f ('I'|'T'|'C'), size, dust (عدد الغبار المحيط) */
function particlesSetup() {
  const size = (O.size || 200) * u, f = O.f || (isAr(O.text || '') ? 'T' : 'I'), c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d');
  x.font = font(f, size, f === 'I' ? 800 : 700); x.textAlign = 'center'; x.textBaseline = 'middle'; x.direction = f === 'T' ? 'rtl' : 'ltr'; x.fillStyle = '#fff'; x.fillText(O.text || '', W / 2, H / 2);
  const id = x.getImageData(0, 0, W, H).data, step = Math.max(3, Math.round(4 * u)), r = rng(O.seed || 7), P = [];
  for (let yy = 0; yy < H; yy += step) for (let xx = 0; xx < W; xx += step) if (id[(yy * W + xx) * 4 + 3] > 140) P.push({ tx: xx, ty: yy, sx: r.range(-.1, 1.1) * W, sy: r.range(-.1, 1.1) * H, del: r.range(0, .45), dx: r.range(-1, 1), dy: r.range(-1, .3), acc: r() < .12, sz: r.range(.7, 1.4) });
  const D = []; for (let i = 0; i < (O.dust ?? 260); i++) D.push({ x: r() * W, y: r() * H, v: r.range(20, 70), a: r.range(.15, .5), s: r.range(1, 2.6), ph: r() * 6.28 });
  ST.P = P; ST.D = D; ST.f = f; ST.size = size;
}
function particles(t) {
  const d = O.dur, { k, q } = inout(t, d, .5, .6); dim((O.dim ?? .5) * k * (1 - q));
  for (const p of ST.D) { const x = (p.x + p.v * t * u) % W, y = p.y + Math.sin(t * .8 + p.ph) * 14 * u; X.fillStyle = hexA(TH.beige, p.a * k * (1 - q)); X.fillRect(x, y, p.s * u, p.s * u); }
  let built = 0;
  for (const p of ST.P) {
    const a = eio(prog(t, .15 + p.del, 1.15)), s = ei(prog(t, d - .9 + p.del * .5, .75)); built += a;
    const x = lerp(p.sx + p.dx * 40 * u * t, p.tx, a) + p.dx * s * 420 * u, y = lerp(p.sy + p.dy * 30 * u * t, p.ty, a) + (p.dy - .6) * s * 260 * u;
    X.fillStyle = p.acc ? hexA(TH.acc, (1 - s) * .95) : hexA(TH.cream, (.35 + .65 * a) * (1 - s)); const z = 2.4 * u * p.sz; X.fillRect(x - z / 2, y - z / 2, z, z);
  }
  const glow = (built / ST.P.length) * (1 - prog(t, d - .9, .3));
  if (glow > .6) { X.save(); X.globalAlpha = (glow - .6) / .4 * .55; X.font = font(ST.f, ST.size, ST.f === 'I' ? 800 : 700); X.textAlign = 'center'; X.textBaseline = 'middle'; X.direction = ST.f === 'T' ? 'rtl' : 'ltr'; X.shadowColor = TH.acc; X.shadowBlur = 50 * u; X.fillStyle = hexA(TH.cream, .9); X.fillText(O.text, W / 2, H / 2); X.restore(); }
  if (O.sub) { const ks = eo(prog(t, 1.4, .5)) * (1 - q); txt(O.sub, W / 2, H / 2 + ST.size * .78, { size: 46 * u, color: TH.acc, alpha: ks, shadow: 'rgba(0,0,0,.6)' }); }
}

/* ════════════ ring — حلقة تحميل 27% ← 63% ← 99% ← 100 ثم تنفجر ════════════
   o: label, steps [[t,v],...] */
function ring(t) {
  const d = O.dur, { k, q } = inout(t, d, .35, .35), st = O.steps || [[0, 0], [.45, 27], [1.25, 63], [2.0, 99], [d - .55, 100]];
  let v = st[st.length - 1][1]; for (let i = 0; i < st.length - 1; i++) if (t < st[i + 1][0]) { v = lerp(st[i][1], st[i + 1][1], eo(prog(t, st[i][0], Math.min(.35, st[i + 1][0] - st[i][0])))); break; }
  const done = prog(t, st[st.length - 1][0], .4), R = 120 * u * (1 + .3 * eo(done)), a = k * (1 - q) * (1 - done * .6);
  dim((O.dim ?? .55) * k * (1 - q));
  X.save(); X.globalAlpha = a; X.lineCap = 'round';
  X.strokeStyle = hexA(TH.cream, .16); X.lineWidth = 7 * u; X.beginPath(); X.arc(W / 2, H / 2, R, 0, 6.283); X.stroke();
  X.shadowColor = TH.acc; X.shadowBlur = 24 * u; X.strokeStyle = TH.acc; X.lineWidth = 7 * u; X.beginPath(); X.arc(W / 2, H / 2, R, -Math.PI / 2, -Math.PI / 2 + 6.283 * v / 100); X.stroke(); X.restore();
  txt(Math.round(v) + '%', W / 2, H / 2 + 4 * u, { f: 'I', w: 700, size: 64 * u, dir: 'ltr', alpha: a });
  if (O.label) txt(O.label, W / 2, H / 2 + R + 70 * u, { size: 44 * u, color: TH.beige, alpha: a });
  if (done > 0 && done < 1) { X.strokeStyle = hexA(TH.acc, 1 - done); X.lineWidth = 3 * u; X.beginPath(); X.arc(W / 2, H / 2, R * (1 + done * 1.6), 0, 6.283); X.stroke(); }
}

/* ════════════ glitch — عنوان يدخل بتمويه حركة وقلتش، تحته سطر يكتب، وتوقيع ════════════
   o: text, sub, sign, size */
function glitch(t) {
  const d = O.dur, { k, q } = inout(t, d, .8, .6), size = (O.size || 190) * u, s = O.text || 'قريباً', y = H / 2 - 30 * u;
  dim((O.dim ?? .55) * k * (1 - q));
  if (!ST.off) { ST.off = document.createElement('canvas'); ST.off.width = W; ST.off.height = H; }
  const ox = ST.off.getContext('2d'); ox.clearRect(0, 0, W, H); ox.font = font('T', size); ox.textAlign = 'center'; ox.textBaseline = 'middle'; ox.direction = 'rtl'; ox.fillStyle = TH.cream; ox.shadowColor = 'rgba(0,0,0,.5)'; ox.shadowBlur = 40 * u; ox.fillText(s, W / 2, y);
  const smear = (1 - k) * 260 * u;
  X.save(); X.globalAlpha = (1 - q);
  if (smear > 1) { for (let i = 6; i >= 1; i--) { X.globalAlpha = (1 - q) * k * .16; X.drawImage(ST.off, -smear * i / 6, 0); X.drawImage(ST.off, smear * i / 6, 0); } }
  X.globalAlpha = (1 - q) * k; X.filter = `blur(${(1 - k) * 12 * u}px)`;
  const gl = [[1.6, .09], [2.9, .07], [d - 1.2, .1]].some(([a, l]) => t > a && t < a + l);
  if (gl) { const r = rng(Math.floor(t * 60)); for (let yy = 0; yy < H; yy += 18 * u) { const sh = (r() - .5) * 60 * u; X.drawImage(ST.off, 0, yy, W, 18 * u, sh, yy, W, 18 * u); } X.globalCompositeOperation = 'lighter'; X.globalAlpha = .35; X.filter = 'none'; X.drawImage(ST.off, 8 * u, 0); }
  else X.drawImage(ST.off, 0, 0);
  X.restore();
  if (O.sub) { const s2 = typeSub(O.sub, prog(t, 1.0, O.sub.length * .07)); txt(s2, W / 2, y + size * .8, { size: 58 * u, color: TH.acc, alpha: 1 - q }); }
  if (O.sign) { const ks = eo(prog(t, 1.6, .6)) * (1 - q); X.fillStyle = hexA(TH.acc, ks); X.fillRect(W / 2 - 60 * u * ks, H - 150 * u, 120 * u * ks, 3 * u); txt(O.sign, W / 2, H - 110 * u, { size: 38 * u, color: TH.beige, alpha: ks }); }
}

/* ════════════ flash — وميض انتقال (أبيض بحواف برتقالية) ════════════ o: peak(0..1 من المدة), color */
function flash(t) {
  const d = O.dur, pk = (O.peak ?? .35) * d, a = t < pk ? eio(t / pk) : 1 - eo((t - pk) / (d - pk));
  const g = X.createRadialGradient(W / 2, H / 2, 0, W / 2, H / 2, W * .75); g.addColorStop(0, `rgba(255,250,242,${a})`); g.addColorStop(.6, `rgba(255,236,220,${a * .9})`); g.addColorStop(1, hexA(TH.acc, a * .85));
  X.fillStyle = g; X.fillRect(0, 0, W, H);
}

/* ════════════ claude — أيقونة كلود كود تطلع وترد بكلام وإيموجي (للشروحات) ════════════
   الشكل مطابق للأيقونة الأصلية (engine/kit/claude_icon_ref.jpg): شبكة 11×8، عيون مربعة سوداء
   بالعمود 2 و8 بالصف 2، أربع رجول (أعمدة 1،3،7،9)، وحد ستيكر أبيض بظل ناعم.
   o: text, emoji, mood ('normal'|'happy'|'wow'|'love'|'cool'|'laugh'|'think'|'shy'), corner ('br'|'bl'|'tr'|'tl'), tag */
const CRAB = ['.XXXXXXXXX.', '.XXXXXXXXX.', 'XXXXXXXXXXX', 'XXXXXXXXXXX', '.XXXXXXXXX.', '.XXXXXXXXX.', '.X.X...X.X.', '.X.X...X.X.'];
const CRAB_RH = [1, 1, 1.15, 1.15, 1, 1, 1.15, 1.15];          // الذراعين والرجول أطول شوي — مثل الأيقونة الأصلية
const CRAB_Y = CRAB_RH.reduce((a, h, i) => (a.push(a[i] + h), a), [0]);   // بداية كل صف (بوحدات px)
function crabCells(x0, y0, px, legPh, grow) {
  const out = [];
  CRAB.forEach((row, r) => [...row].forEach((ch, c) => {
    if (ch !== 'X') return; let dy = 0; if (r >= 6) dy = ((c < 5) === (legPh > 0) ? -1 : 0) * px * .3 * Math.abs(legPh);
    out.push([x0 + c * px - grow, y0 + CRAB_Y[r] * px + dy - grow, px + grow * 2 + 1.5, CRAB_RH[r] * px + grow * 2 + 1.5]);
  }));
  return out;
}
function drawCrab(cx, by, px, mood, t, legPh) {
  const cols = 11, x0 = cx - cols * px / 2, y0 = by - CRAB_Y[CRAB.length] * px, m = px * .42;
  // حد الستيكر الأبيض + ظل
  X.save(); X.shadowColor = 'rgba(0,0,0,.38)'; X.shadowBlur = px * 1.1; X.shadowOffsetY = px * .35; X.fillStyle = '#FFFFFF';
  for (const [x, y, w, h] of crabCells(x0, y0, px, legPh, m)) { rrect(x, y, w, h, m * .9); X.fill(); }
  X.restore();
  X.fillStyle = CLAUDE_ORANGE; for (const [x, y, w, h] of crabCells(x0, y0, px, legPh, 0)) X.fillRect(x, y, w, h);
  const ex = [x0 + 2 * px, x0 + 8 * px], ey = y0 + 2 * px + px * .05; X.fillStyle = '#000';
  const blink = (mood === 'normal' || mood === 'cool') && (t % 2.7) > 2.55;
  for (const e of ex) {
    if (mood === 'happy' || mood === 'laugh') { X.fillRect(e - px * .25, ey + px * .55, px * .4, px * .4); X.fillRect(e + px * .1, ey + px * .2, px * .8, px * .4); X.fillRect(e + px * .85, ey + px * .55, px * .4, px * .4); }
    else if (mood === 'wow') X.fillRect(e - px * .2, ey - px * .2, px * 1.4, px * 1.4);
    else if (mood === 'love') { X.fillStyle = '#FFF1EA'; heart(e + px / 2, ey + px * .7, px * 1.05); X.fillStyle = '#000'; }
    else if (mood === 'think') X.fillRect(e + px * .4, ey - px * .1, px * .6, px * .6);
    else if (mood === 'shy') {                  // منحرج: عيون > < مضغوطة
      const L = e === ex[0]; X.fillRect(e + (L ? 0 : px * .55), ey + px * .1, px * .45, px * .3); X.fillRect(e + px * .3, ey + px * .4, px * .45, px * .3); X.fillRect(e + (L ? 0 : px * .55), ey + px * .7, px * .45, px * .3);
    }
    else if (mood !== 'cool') X.fillRect(e, ey + (blink ? px * .4 : 0), px, blink ? px * .2 : px);
  }
  if (mood === 'shy' || mood === 'love') { X.fillStyle = 'rgba(255,120,140,.55)'; X.fillRect(ex[0] - px * .1, ey + px * 1.35, px * 1.2, px * .45); X.fillRect(ex[1] - px * .1, ey + px * 1.35, px * 1.2, px * .45); }   // خدود حمرا
  if (mood === 'cool') { X.fillStyle = '#000'; X.fillRect(x0 + 1.6 * px, ey - px * .1, 7.8 * px, px * .45); X.fillRect(x0 + 1.7 * px, ey + px * .3, 1.8 * px, px * .8); X.fillRect(x0 + 7.5 * px, ey + px * .3, 1.8 * px, px * .8); }
  if (mood === 'wow' || mood === 'laugh') { X.fillStyle = '#000'; X.fillRect(cx - px * .5, y0 + 4.35 * px, px, px * (mood === 'wow' ? 1.0 : .6)); }
}
function heart(x, y, s) { X.beginPath(); X.moveTo(x, y + s * .35); X.bezierCurveTo(x - s, y - s * .35, x - s * .45, y - s, x, y - s * .45); X.bezierCurveTo(x + s * .45, y - s, x + s, y - s * .35, x, y + s * .35); X.fill(); }
function claude(t) {
  const d = O.dur, corner = O.corner || 'br', R = corner.includes('r'), B = corner.includes('b'), px = (O.px || 18) * u;
  const enter = back(prog(t, 0, .55), 2.2), exit = ei(prog(t, d - .4, .4)), react = prog(t, .55, .3);
  const cx = R ? W - 190 * u : 190 * u, base = B ? H - 70 * u : 70 * u + 8.9 * px;
  const by = base + (1 - enter) * 300 * u * (B ? 1 : -1) + exit * 320 * u * (B ? 1 : -1) - Math.abs(Math.sin(Math.PI * react)) * 40 * u + Math.sin(t * 3.2) * 5 * u;
  const squash = 1 + .12 * Math.sin(Math.PI * prog(t, .4, .25));
  const mood = t < .6 ? 'normal' : (O.mood || 'happy'), legPh = Math.sin(t * 9) * (t < .9 ? 1 : .25);
  X.save(); X.translate(cx, by); X.scale(1 / squash, squash); X.translate(-cx, -by);
  drawCrab(cx, by, px, mood, t, legPh); X.restore();
  if (O.tag !== false) txt(O.tag || 'Claude', cx, by - 8.9 * px - 26 * u, { f: 'I', w: 700, size: 26 * u, dir: 'ltr', color: CLAUDE_ORANGE, alpha: enter * (1 - exit) });
  // الفقاعة
  const bk = back(prog(t, .7, .4)) * (1 - exit); if (bk <= 0) return;
  const lines = wrap(O.text || '', 760 * u, 46 * u);
  const tw = Math.max(...lines.map(l => measureT(l, 'T', 46 * u))) + 70 * u, th = lines.length * 64 * u + 46 * u;
  const bx = R ? cx - 130 * u - tw : cx + 130 * u, byy = by - 8.9 * px - th + 10 * u;
  X.save(); X.translate(R ? bx + tw : bx, byy + th); X.scale(bk, bk); X.translate(-(R ? bx + tw : bx), -(byy + th));
  X.shadowColor = 'rgba(0,0,0,.35)'; X.shadowBlur = 30 * u; X.fillStyle = TH.cream; rrect(bx, byy, tw, th, 34 * u); X.fill();
  X.beginPath(); const tx = R ? bx + tw - 40 * u : bx + 40 * u; X.moveTo(tx - 18 * u, byy + th - 2); X.lineTo(tx + (R ? 40 : -40) * u, byy + th + 34 * u); X.lineTo(tx + 18 * u, byy + th - 2); X.fill(); X.shadowBlur = 0;
  X.fillStyle = TH.acc; X.fillRect(R ? bx + tw - 8 * u : bx, byy + 26 * u, 8 * u, th - 52 * u);
  const all = lines.join(' '), shown = typeSub(all, prog(t, .85, all.length * .045)); let used = 0;
  lines.forEach((l, i) => { const part = shown.slice(used, used + l.length + (i < lines.length - 1 ? 0 : 1)); used += l.length + 1; txt(part, bx + tw - 40 * u, byy + 46 * u + i * 64 * u, { size: 46 * u, color: TH.bg, align: 'right' }); });
  X.restore();
  // الإيموجي
  const te = .85 + all.length * .045 + .1, ek = elastic(prog(t, te, .7)) * (1 - exit);
  if (O.emoji && ek > 0) {
    const ex = R ? bx - 70 * u : bx + tw + 70 * u, ey = byy + th / 2;
    X.save(); X.translate(ex, ey); X.rotate(Math.sin(t * 6) * .12); X.scale(ek, ek); X.font = `${100 * u}px "Segoe UI Emoji","Apple Color Emoji","Noto Color Emoji"`; X.textAlign = 'center'; X.textBaseline = 'middle'; X.fillText(O.emoji, 0, 0); X.restore();
    const r = rng(11); for (let i = 0; i < 5; i++) { const p = prog(t, te + .15 + i * .12, 1.2); if (p <= 0 || p >= 1) continue; X.save(); X.globalAlpha = (1 - p) * (1 - exit); X.font = `${44 * u}px "Segoe UI Emoji","Apple Color Emoji","Noto Color Emoji"`; X.textAlign = 'center'; X.fillText(O.emoji, ex + (r() - .5) * 160 * u, ey - eo(p) * 200 * u); X.restore(); }
  }
}

/* ════════════ glass — بطاقة زجاج عائمة (عنوان + صورة اختيارية) ════════════ o: title, body, image, x,y (0..1), w */
function glassSetup() { if (O.image) { ST.img = new Image(); ST.img.src = O.image; return new Promise(r => { ST.img.onload = r; ST.img.onerror = r; }); } }
function glass(t) {
  const d = O.dur, k = back(prog(t, 0, .6)), q = ei(prog(t, d - .45, .45)), w = (O.w || 620) * u, ar = ST.img && ST.img.width ? ST.img.height / ST.img.width : 0;
  const ih = ar ? (w - 40 * u) * ar : 0, h = 40 * u + ih + (O.title ? 80 * u : 0) + (O.body ? 56 * u : 0) + 20 * u;
  const cx = (O.x ?? .5) * W, cy = (O.y ?? .5) * H + Math.sin(t * 1.7) * 8 * u - q * 120 * u;
  X.save(); X.globalAlpha = cl(prog(t, 0, .25)) * (1 - q); X.translate(cx, cy); X.rotate((1 - k) * -.08); X.scale(.8 + .2 * k, .8 + .2 * k); X.translate(-w / 2, -h / 2);
  X.shadowColor = 'rgba(0,0,0,.45)'; X.shadowBlur = 50 * u; X.fillStyle = 'rgba(26,24,22,.62)'; rrect(0, 0, w, h, 30 * u); X.fill(); X.shadowBlur = 0;
  X.strokeStyle = hexA(TH.cream, .28); X.lineWidth = 2 * u; X.stroke(); X.strokeStyle = TH.acc; X.lineWidth = 3 * u; X.beginPath(); X.moveTo(40 * u, 1.5 * u); X.lineTo(w - 40 * u, 1.5 * u); X.stroke();
  let yy = 20 * u; if (ih) { X.save(); rrect(20 * u, yy, w - 40 * u, ih, 18 * u); X.clip(); X.drawImage(ST.img, 20 * u, yy, w - 40 * u, ih); X.restore(); yy += ih; }
  if (O.title) { txt(O.title, w - 34 * u, yy + 48 * u, { size: 48 * u, align: 'right' }); yy += 80 * u; }
  if (O.body) txt(O.body, w - 34 * u, yy + 24 * u, { f: 'C', w: 600, size: 32 * u, color: TH.beige, align: 'right' });
  X.restore();
}

/* ════════════ lower — اسم مكان/تطبيق بشريط برتقالي مائل (lower third) ════════════ o: text, sub, side('r'|'l') */
function lower(t) {
  const d = O.dur, k = eio(prog(t, 0, .5)), q = eio(prog(t, d - .4, .4)), R = (O.side || 'r') === 'r', size = (O.size || 64) * u;
  const tw = measureT(O.text || '', 'T', size) + 60 * u, x = R ? W - 110 * u - tw : 110 * u, y = O.y != null ? O.y * H : H - 230 * u;
  X.save(); X.beginPath(); const rev = tw * (k - q); if (R) X.rect(x + tw - rev, y - 60 * u, rev + 4, 200 * u); else X.rect(x, y - 60 * u, rev, 200 * u); X.clip();
  X.translate(x + tw / 2, y); X.rotate(-.03); X.fillStyle = TH.acc; rrect(-tw / 2, -size * .7, tw, size * 1.4, 10 * u); X.fill(); X.strokeStyle = TH.cream; X.lineWidth = 3 * u; X.stroke();
  txt(O.text || '', 0, 4 * u, { size, color: '#FFFFFF' }); X.restore();
  if (O.sub) txt(O.sub, R ? x + tw : x, y + 90 * u, { size: 36 * u, color: TH.cream, align: R ? 'right' : 'left', alpha: eo(prog(t, .4, .4)) * (1 - q), shadow: 'rgba(0,0,0,.7)' });
}

/* ════════════ caption — كابشن فيديو الكلام: كلمات المجموعة، والكلمة الحالية بصندوق برتقالي ════════════
   o: words [..]، active (رقم الكلمة أو -1)، y (0..1)، size — صورة ثابتة لكل حالة (الراسم يركّبها على التوقيت) */
/* مؤثرات الكابشن (fx): box (صندوق برتقالي — الافتراضي) · color (الكلمة الحالية برتقالية بدون صندوق) · pill (السطر على كبسولة داكنة)
   · under (خط برتقالي تحت الكلمة) · glow (توهج برتقالي) · bold (أكبر بحد سميك — ستايل الريلز) · one (كلمة وحدة بس بالنص، كبيرة)
   emph: كلمات مهمة (أو أي رقم تلقائياً) تكبر ×1.22 وتتلون */
const isEmph = w => /[0-9٠-٩%]/.test(w) || (O.emph || []).some(e => w.replace(/^(وال|بال|ال|و|ب|ل)/, '').includes(e.replace(/^ال/, '')));
function caption(t) {
  const fx = O.fx || 'box', one = fx === 'one', ws0 = O.words || [], ws = one ? [ws0[O.active] || ''] : ws0, act0 = one ? 0 : O.active;
  const base = (O.size || 64) * u * (fx === 'bold' ? 1.25 : one ? 1.7 : 1), y = (O.y ?? .86) * H;
  const sz = ws.map((w, i) => base * (isEmph(w) && !one ? 1.22 : 1)), padX = base * .28, padY = base * .2, gap = base * .32 + (fx === 'box' ? padX : 0);
  const ik = ws.map((w, i) => { X.font = font('T', sz[i]); return ink(w); }), wid = ik.map(k => k.L + k.R);
  const tw = wid.reduce((a, b) => a + b, 0) + gap * (ws.length - 1);
  if (fx === 'pill') { X.save(); X.fillStyle = 'rgba(14,14,14,.72)'; X.shadowColor = 'rgba(0,0,0,.3)'; X.shadowBlur = 20 * u; rrect(W / 2 - tw / 2 - base * .6, y - base * .85, tw + base * 1.2, base * 1.7, base * .85); X.fill(); X.restore(); }
  let r = W / 2 + tw / 2;
  ws.forEach((w, i) => {
    const size = sz[i], x = r - ik[i].R, act = i === act0, em = isEmph(w);
    X.font = font('T', size); X.textBaseline = 'middle'; X.direction = 'rtl'; X.textAlign = 'right'; const m = X.measureText(w);
    const A = Math.max(size * .45, m.actualBoundingBoxAscent), D = Math.max(size * .25, m.actualBoundingBoxDescent);
    if (act && fx === 'box') {                     // الصندوق على حدود حبر الكلمة الفعلية (يشمل ذيل الياء/القاف)
      X.save(); X.translate(r - wid[i] / 2, y); X.rotate(-.025); X.fillStyle = TH.acc; X.shadowColor = 'rgba(0,0,0,.35)'; X.shadowBlur = 18 * u;
      rrect(-wid[i] / 2 - padX, -A - padY, wid[i] + padX * 2, A + D + padY * 2, 12 * u); X.fill(); X.restore(); }
    if (act && fx === 'under') { X.save(); X.fillStyle = TH.acc; rrect(r - wid[i], y + D + size * .08, wid[i], size * .13, size * .06); X.fill(); X.restore(); }
    let color = '#FFFFFF';
    if (fx === 'box') color = act ? onAcc() : em ? TH.acc : '#FFFFFF';
    else if (fx === 'color' || fx === 'under' || fx === 'pill' || fx === 'glow' || fx === 'bold') color = act ? TH.acc : em ? '#FFE3A3' : (fx === 'bold' ? '#FFFFFF' : 'rgba(255,255,255,.92)');
    if (one) color = em ? TH.acc : '#FFFFFF';
    const stroke = fx === 'pill' ? 0 : (act && fx === 'box') ? 0 : size * (fx === 'bold' || one ? .16 : .1);
    txt(w, x, y, { size, align: 'right', color, stroke, strokeColor: 'rgba(12,12,12,.9)', shadow: fx === 'glow' && act ? hexA(TH.acc, .95) : 'rgba(0,0,0,.55)', blur: (fx === 'glow' && act ? 34 : 14) * u });
    r = x - ik[i].L - gap;
  });
}
/* ════════════ icon — رسمة توضيحية للشي اللي انذكر (سيارة، كتاب، قلم...): ستيكر بحد أبيض ينط ويطفو ويختفي ════════════
   o: emoji، label (اختياري، الكلمة تحت الرسمة)، x,y (0..1)، size */
const EMOJI_FONT = '"Segoe UI Emoji","Apple Color Emoji","Noto Color Emoji",sans-serif';
async function iconSetup() {
  // image = أيقونة تطبيق (png) بدل الإيموجي — نفس حد الستيكر الأبيض
  const im = O.image ? await loadImg(O.image) : null;
  const S = Math.round((O.size || 230) * u), pad = Math.round(S * .22), c = document.createElement('canvas'); c.width = c.height = S + pad * 2;
  if (im) {
    const x = c.getContext('2d'), m = document.createElement('canvas'); m.width = m.height = c.width; const mx = m.getContext('2d');
    const d = S * .9, o = (c.width - d) / 2; mx.drawImage(im, o, o, d, d); mx.globalCompositeOperation = 'source-in'; mx.fillStyle = '#FFFFFF'; mx.fillRect(0, 0, m.width, m.height);
    const r = S * .05; for (let a = 0; a < 6.283; a += .3) x.drawImage(m, Math.cos(a) * r, Math.sin(a) * r);
    x.drawImage(im, o, o, d, d); ST.img = c; ST.S = S; return;
  }
  const x = c.getContext('2d'); x.font = `${S * .82}px ${EMOJI_FONT}`; x.textAlign = 'center'; x.textBaseline = 'middle';
  // حد الستيكر: نرسم الرسمة أبيض بإزاحات دائرية (توسيع) ثم الرسمة فوقه
  const m = document.createElement('canvas'); m.width = m.height = c.width; const mx = m.getContext('2d'); mx.font = x.font; mx.textAlign = 'center'; mx.textBaseline = 'middle';
  mx.fillText(O.emoji || '⭐', c.width / 2, c.height / 2 + S * .04); mx.globalCompositeOperation = 'source-in'; mx.fillStyle = '#FFFFFF'; mx.fillRect(0, 0, m.width, m.height);
  const r = S * .06; for (let a = 0; a < 6.283; a += .4) x.drawImage(m, Math.cos(a) * r, Math.sin(a) * r);
  x.fillText(O.emoji || '⭐', c.width / 2, c.height / 2 + S * .04);
  ST.img = c; ST.S = S;
}
function icon(t) {
  const d = O.dur, k = elastic(prog(t, 0, .55)), q = ei(prog(t, d - .3, .3)), img = ST.img; if (!img) return;
  const cx = (O.x ?? .8) * W, cy = (O.y ?? .38) * H + Math.sin(t * 4) * 6 * u - q * 40 * u, sc = (.2 + .8 * k) * (1 - .5 * q);
  // حلقة برتقالية تنفجر لحظة الظهور (تنبيه)
  const rp = prog(t, .05, .45); if (rp > 0 && rp < 1) { X.strokeStyle = hexA(TH.acc, (1 - rp) * .9); X.lineWidth = 8 * u * (1 - rp); X.beginPath(); X.arc(cx, cy, ST.S * (.45 + .5 * eo(rp)), 0, 6.283); X.stroke(); }
  X.save(); X.globalAlpha = cl(prog(t, 0, .12)) * (1 - q); X.translate(cx, cy); X.rotate((1 - k) * .5 + Math.sin(t * 3) * .05); X.scale(sc, sc);
  X.shadowColor = 'rgba(0,0,0,.4)'; X.shadowBlur = 30 * u; X.shadowOffsetY = 10 * u; X.drawImage(img, -img.width / 2, -img.height / 2); X.restore();
  if (O.label) { const kl = eo(prog(t, .25, .3)) * (1 - q); X.save(); X.globalAlpha = kl; X.font = font('T', 44 * u); const tw = measureT(O.label, 'T', 44 * u) + 36 * u;
    X.fillStyle = TH.acc; rrect(cx - tw / 2, cy + ST.S * .62 - 30 * u, tw, 60 * u, 30 * u); X.fill(); X.restore();
    txt(O.label, cx, cy + ST.S * .62 + 2 * u, { size: 44 * u, color: '#FFFFFF', alpha: kl }); }
}
/* ════════════ hook — الهوك المكتوب أول ثواني الريل: سطر أبيض + سطر على صندوق برتقالي مائل (نفس هوية الكفر) ════════════ o: title1, title2, y */
function hook(t) {
  const d = O.dur, k = back(prog(t, 0, .45)), q = ei(prog(t, d - .35, .35)), y0 = (O.y ?? .14) * H;
  X.save(); X.globalAlpha = cl(prog(t, 0, .15)) * (1 - q); X.translate(W / 2, y0); X.scale(.6 + .4 * k, .6 + .4 * k); X.translate(-W / 2, -y0);
  let y = y0; const maxW = W * .86;
  if (O.title1) { let sz = 92 * u; while (sz > 40 * u && measureT(O.title1, 'T', sz) > maxW) sz -= 2; txt(O.title1, W / 2, y, { size: sz, color: '#FFFFFF', stroke: sz * .12, strokeColor: 'rgba(10,10,10,.85)', shadow: 'rgba(0,0,0,.6)' }); y += sz * (O.gap ?? 1.45); }
  if (O.title2) {
    let sz = 84 * u; while (sz > 40 * u && measureT(O.title2, 'T', sz) > maxW * .9) sz -= 2;
    const tw = measureT(O.title2, 'T', sz), px = sz * .35, bh = sz * 1.45;
    X.save(); X.translate(W / 2, y + bh * .3); X.rotate(-.035); X.shadowColor = 'rgba(0,0,0,.45)'; X.shadowBlur = sz * .4; X.fillStyle = TH.acc;
    rrect(-tw / 2 - px, -bh / 2, tw + px * 2, bh, sz * .12); X.fill(); X.shadowBlur = 0; X.lineWidth = Math.max(4, sz * .07); X.strokeStyle = '#FFFFFF'; X.stroke();
    txt(O.title2, 0, sz * .04, { size: sz, color: onAcc() }); X.restore();
  }
  X.restore();
}

/* ════════════ bigtext — كلام ضخم بعمق (ينحط ورا الشخص بعنصر matte فوقه) ════════════ o: text, sub, y, size, color, depth */
function shade(h, k) { const n = parseInt(h.slice(1), 16); return `rgb(${(n >> 16 & 255) * k | 0},${(n >> 8 & 255) * k | 0},${(n & 255) * k | 0})`; }
function bigtext(t) {
  const d = O.dur, q = ei(prog(t, d - .4, .4)), ws = (O.text || '').split(' '), y0 = (O.y ?? .3) * H, dep = (O.depth ?? 14) * u, col = O.color || TH.acc;
  let size = (O.size || 230) * u; while (size > 60 * u && measureT(O.text || '', 'T', size) > W * (O.maxw ?? .9)) size -= 4;
  let r = (O.x ?? .5) * W + measureT(O.text || '', 'T', size) / 2;
  ws.forEach((w, i) => {
    X.font = font('T', size); const k = back(prog(t, i * .12, .5)), a = cl(prog(t, i * .12, .2)) * (1 - q), kk = ink(w);
    const cx = r - kk.R + (kk.R - kk.L) / 2;            // نص الكلمة (للتكبير حول مركزها)
    X.save(); X.translate(cx, y0 - q * 40 * u); X.scale(1.6 - .6 * k, 1.6 - .6 * k); X.translate(-cx, 0); X.filter = `blur(${(1 - cl(k)) * 14 * u}px)`;
    for (let z = dep; z > 0; z -= 2 * u) txt(w, r - kk.R, z, { size, color: shade(col, .45), align: 'right', alpha: a });        // العمق
    txt(w, r - kk.R, 0, { size, color: col, align: 'right', alpha: a });
    X.restore(); r -= kk.L + kk.R + GAP * size;
  });
  if (O.sub) { const ks = eo(prog(t, .5, .5)) * (1 - q); txt(O.sub, (O.x ?? .5) * W, y0 + size * .8, { size: size * .3, color: TH.cream, alpha: ks, shadow: 'rgba(0,0,0,.7)' }); }
}

/* ════════════ scatter — الكلام يتجمّع من قطع متطايرة ثم يتبعثر (الحروف اللي تطير) ════════════ o: text, size, y, seed, out ('fly'|'fade'), color */
function scatterSetup() {
  const size = (O.size || 120) * u, y = (O.y ?? .2) * H; X.clearRect(0, 0, W, H);
  txt(O.text || '', W / 2, y, { size, color: O.color || '#FFFFFF', stroke: size * .1, strokeColor: 'rgba(10,10,10,.8)' });
  const c = document.createElement('canvas'); c.width = W; c.height = H; c.getContext('2d').drawImage(cv, 0, 0); X.clearRect(0, 0, W, H); ST.img = c;
  const tw = Math.min(W * .95, measureT(O.text || '', 'T', size) + size * .4), x0 = W / 2 - tw / 2, y1 = y - size * .9, h = size * 1.8;
  const cols = Math.max(6, Math.round(tw / (size * .28))), rows = 3, R = rng(O.seed || 7); ST.P = [];
  for (let i = 0; i < cols; i++) for (let j = 0; j < rows; j++) ST.P.push({ x: x0 + i * tw / cols, y: y1 + j * h / rows, w: tw / cols + 1, h: h / rows + 1,
    dx: R.range(-.5, .5) * W * .5, dy: R.range(-1, .4) * H * .35, r: R.range(-3, 3), dl: R.range(0, .35), ox: R.range(-1, 1) * W * .4, oy: R.range(-1.2, -.2) * H * .5, or: R.range(-4, 4) });
}
function scatter(t) {
  const d = O.dur, out = O.out || 'fly';
  for (const p of ST.P) {
    const k = expo(prog(t, p.dl, .7)), q = out === 'fly' ? eio(prog(t, d - .9 + p.dl * .8, .7)) : 0, fa = out === 'fade' ? 1 - prog(t, d - .35, .35) : 1;
    const x = p.x + p.dx * (1 - k) + p.ox * q, y = p.y + p.dy * (1 - k) + p.oy * q + 600 * u * q * q, r = p.r * (1 - k) + p.or * q;
    X.save(); X.globalAlpha = cl(k * 1.5) * (1 - q * q) * fa; X.translate(x + p.w / 2, y + p.h / 2); X.rotate(r); X.drawImage(ST.img, p.x, p.y, p.w, p.h, -p.w / 2, -p.h / 2, p.w, p.h); X.restore();
  }
}

/* ════════════ strips — شرائح عمودية بصور تنزل وتطلع بالتناوب ثم تطلع (انتقال/مقدمة سفر) ════════════ o: images [], gap */
function imgsSetup() { ST.ims = (O.images || []).map(s => { const i = new Image(); i.src = s; return i; }); return Promise.all(ST.ims.map(i => new Promise(r => { i.onload = r; i.onerror = r; }))); }
function coverImg(img, x, y, w, h, par = 0) { if (!img || !img.width) { X.fillStyle = TH.bg; X.fillRect(x, y, w, h); return; } const s = Math.max(w / img.width, h / img.height) * 1.08, iw = img.width * s, ih = img.height * s; X.drawImage(img, x + (w - iw) / 2 + par, y + (h - ih) / 2, iw, ih); }
function strips(t) {
  const d = O.dur, n = Math.max(2, ST.ims.length), g = (O.gap ?? 8) * u, pw = (W - g * (n - 1)) / n;
  for (let i = 0; i < n; i++) {
    const k = expo(prog(t, i * .07, .55)), q = eio(prog(t, d - .6 + i * .05, .5)), dir = i % 2 ? 1 : -1, x = i * (pw + g), y = dir * H * (1 - k) - dir * H * q;
    X.save(); X.beginPath(); X.rect(x, y, pw, H); X.clip(); coverImg(ST.ims[i % ST.ims.length], x, y, pw, H, (t - d / 2) * 30 * u * dir); X.restore();
  }
}

/* ════════════ title — عنوان مكان/مجلة: سطر صغير فوق + كلمة كبيرة برتقالية تطلع من خط + سطر تحت ════════════ o: text, top, bottom, y, size, color */
function title(t) {
  const d = O.dur, q = ei(prog(t, d - .5, .5)), y = (O.y ?? .5) * H, k = eo(prog(t, .15, .8));
  let size = (O.size || 170) * u; while (size > 50 * u && measureT(O.text || '', 'T', size) > W * .8) size -= 4;
  const tw = measureT(O.text || '', 'T', size);
  X.save(); X.globalAlpha = 1 - q; X.translate(0, -q * 30 * u);
  const lw = Math.min(W * .08, 160 * u) * eo(prog(t, 0, .7)); X.strokeStyle = TH.cream; X.lineWidth = 2 * u;
  X.beginPath(); X.moveTo(W / 2 - tw / 2 - 30 * u, y); X.lineTo(W / 2 - tw / 2 - 30 * u - lw, y); X.moveTo(W / 2 + tw / 2 + 30 * u, y); X.lineTo(W / 2 + tw / 2 + 30 * u + lw, y); X.stroke();
  X.save(); X.beginPath(); X.rect(0, y - size * .8, W, size * 1.6); X.clip();
  txt(O.text || '', W / 2, y + (1 - k) * size * 1.2, { size, color: O.color || TH.acc, shadow: 'rgba(0,0,0,.5)', blur: 40 * u }); X.restore();
  const ks = eo(prog(t, .5, .6));
  if (O.top) txt(O.top, W / 2, y - size * .78, { f: 'C', w: 600, size: Math.max(34 * u, size * .22), color: TH.cream, alpha: ks, shadow: 'rgba(0,0,0,.9)', blur: 18 * u });
  if (O.bottom) txt(O.bottom, W / 2, y + size * .95, { f: 'C', w: 600, size: Math.max(34 * u, size * .22), color: TH.cream, alpha: ks, shadow: 'rgba(0,0,0,.9)', blur: 18 * u });
  X.restore();
}

/* ════════════ signal — مقدمة الشبكة: شاشة سودا والشبكة تنقص 5G ← 4G ← 3G ← «لا توجد خدمة» ثم تنكشف اللقطة ════════════ o: steps [[نص, أعمدة]...], step (ث لكل خطوة) */
function signal(t) {
  const d = O.dur, st = O.steps || [['5G', 4], ['4G', 3], ['3G', 2], ['E', 1], ['لا توجد خدمة', 0]], sd = O.step || .55, rev = prog(t, d - .4, .4);
  X.fillStyle = `rgba(0,0,0,${1 - rev})`; X.fillRect(0, 0, W, H); if (rev >= 1) return;
  const i = Math.min(st.length - 1, Math.floor(t / sd)), lab = st[i][0], bars = st[i][1], cx = W / 2, cy = H / 2, z = (O.scale ?? 2.2) * u, b = 16 * z, a = 1 - rev;
  if (i < st.length - 1) {
    for (let j = 0; j < 4; j++) { X.fillStyle = j < bars ? `rgba(255,255,255,${a})` : `rgba(255,255,255,${.25 * a})`; const h = (j + 1) * 14 * z; rrect(cx - 70 * z + j * (b + 8 * z), cy + 28 * z - h, b, h, 4 * z); X.fill(); }
    txt(lab, cx + 40 * z, cy + 8 * z, { f: 'I', w: 700, size: 44 * z, dir: 'ltr', align: 'left', color: '#FFFFFF', alpha: a });
  } else txt(lab, cx, cy, { f: 'C', w: 700, size: 56 * z, color: '#FFFFFF', alpha: a * (.6 + .4 * Math.abs(Math.sin(t * 6))) });
}

/* ════════════ paper — انتقال ورقة: ورقة كريمية مائلة تدخل تغطي الشاشة وتطلع ════════════ o: text, color, mid (لحظة التغطية الكاملة — القص تحتها) */
function paper(t) {
  const d = O.dur, m = O.mid ?? d / 2, k = eio(prog(t, 0, m)), q = eio(prog(t, m, d - m)), s = Math.hypot(W, H) * 1.3;
  const x = lerp(W * 1.5, W / 2, k) + lerp(0, -W * 1.3, q), y = lerp(H * 1.4, H / 2, k) + lerp(0, -H * 1.1, q), r = lerp(.35, -.06, k) - q * .25, sc = lerp(.4, 1, k);
  X.save(); X.translate(x, y); X.rotate(r); X.scale(sc, sc); X.shadowColor = 'rgba(0,0,0,.5)'; X.shadowBlur = 60 * u; X.shadowOffsetY = 20 * u;
  X.fillStyle = O.color || TH.cream; X.fillRect(-s / 2, -s * .36, s, s * .72); X.shadowBlur = 0; X.shadowOffsetY = 0;
  const R = rng(3); X.fillStyle = 'rgba(120,100,80,.06)'; for (let i = 0; i < 400; i++) X.fillRect(R.range(-s / 2, s / 2), R.range(-s * .36, s * .36), 3 * u, 3 * u);   // ملمس الورق
  if (O.text) txt(O.text, 0, 0, { size: 150 * u, color: TH.bg });
  X.restore();
}

/* ════════════ leak — تسريب ضوء دافي يمر على اللقطة (طبيعة/فلوق) ════════════ o: seed, strength, colors [] */
function leak(t) {
  const d = O.dur, a = Math.sin(Math.PI * cl(t / d)) * (O.strength ?? .7), R = rng(O.seed || 11), cs = O.colors || ['#FFB347', TH.acc, '#FFE08A'];
  X.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 4; i++) {
    const x0 = R.range(-.2, 1.2) * W, y0 = R.range(0, 1) * H, vx = R.range(-.4, .4) * W, r0 = R.range(.35, .7) * Math.max(W, H);
    const x = x0 + vx * t / d, y = y0 + Math.sin(t * 1.3 + i) * 40 * u, fl = .75 + .25 * Math.sin(t * 7 + i * 2), c = cs[i % cs.length];
    const g = X.createRadialGradient(x, y, 0, x, y, r0); g.addColorStop(0, hexA(c, a * fl * .8)); g.addColorStop(.5, hexA(c, a * fl * .25)); g.addColorStop(1, hexA(c, 0));
    X.fillStyle = g; X.fillRect(0, 0, W, H);
  }
  X.globalCompositeOperation = 'source-over';
}


/* ═══════════════════════ عناصر الإعلانات (محلات ومنتجات) ═══════════════════════ */
function loadImg(src) { if (!src) return Promise.resolve(null); const i = new Image(); i.src = src; return new Promise(r => { i.onload = () => r(i); i.onerror = () => r(null); }); }
function adSetup() { return Promise.all([loadImg(O.image), loadImg(O.logo)]).then(([a, b]) => { ST.img = a; ST.logo = b; }); }
function fitImg(img, maxW, maxH) { if (!img) return [0, 0]; const s = Math.min(maxW / img.width, maxH / img.height); return [img.width * s, img.height * s]; }

/* product — المنتج المقصوص (PNG شفاف) ينط بدوران خفيف، هالة برتقالية وراه، لمعة تمر عليه، يطفو وظله تحته
   o: image, x, y, h (نسبة من الارتفاع), name, glow */
function product(t) {
  const d = O.dur, k = back(prog(t, 0, .7), 1.3), q = ei(prog(t, d - .4, .4)), img = ST.img; if (!img) return;
  const [w, h] = fitImg(img, W * .8, (O.h ?? .55) * H), cx = (O.x ?? .5) * W, cy = (O.y ?? .48) * H + Math.sin(t * 2) * 10 * u;
  const a = cl(prog(t, 0, .2)) * (1 - q); dim((O.dim ?? .45) * a);
  if (O.glow !== false) { const g = X.createRadialGradient(cx, cy, 0, cx, cy, h * .75); g.addColorStop(0, hexA(TH.acc, .55 * a)); g.addColorStop(.6, hexA(TH.acc, .15 * a)); g.addColorStop(1, hexA(TH.acc, 0)); X.fillStyle = g; X.fillRect(0, 0, W, H);
    X.save(); X.globalAlpha = a * .5; X.strokeStyle = TH.acc; X.lineWidth = 3 * u; X.translate(cx, cy); X.rotate(t * .5); X.setLineDash([30 * u, 22 * u]); X.beginPath(); X.arc(0, 0, h * .55 * (.6 + .4 * k), 0, 6.283); X.stroke(); X.restore(); }
  X.save(); X.globalAlpha = a * .45; X.fillStyle = '#000'; X.filter = `blur(${18 * u}px)`; X.beginPath(); X.ellipse(cx, cy + h / 2 + 14 * u, w * .45 * k, 16 * u, 0, 0, 6.283); X.fill(); X.restore();
  // المنتج + لمعة مقصوصة على شكله
  if (!ST.sh) { ST.sh = document.createElement('canvas'); ST.sh.width = Math.ceil(w); ST.sh.height = Math.ceil(h); }
  const sx = ST.sh.getContext('2d'); sx.clearRect(0, 0, w, h); sx.globalCompositeOperation = 'source-over'; sx.drawImage(img, 0, 0, w, h);
  const sp = prog(t, .7, 1.1); if (sp > 0 && sp < 1) { sx.globalCompositeOperation = 'source-atop'; const xx = lerp(-w * .6, w * 1.6, eio(sp)); const g = sx.createLinearGradient(xx - w * .25, 0, xx + w * .25, 0);
    g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(.5, 'rgba(255,255,255,.75)'); g.addColorStop(1, 'rgba(255,255,255,0)'); sx.fillStyle = g; sx.fillRect(0, 0, w, h); }
  X.save(); X.globalAlpha = a; X.translate(cx, cy - q * 60 * u); X.rotate((1 - k) * .35 + Math.sin(t * 1.4) * .02); X.scale(.3 + .7 * k, .3 + .7 * k);
  X.shadowColor = 'rgba(0,0,0,.35)'; X.shadowBlur = 40 * u; X.drawImage(ST.sh, -w / 2, -h / 2, w, h); X.restore();
  if (O.name) { const kn = eo(prog(t, .45, .5)) * (1 - q); txt(O.name, cx, cy + h / 2 + 70 * u, { size: 72 * u, color: '#FFFFFF', alpha: kn, stroke: 9 * u, strokeColor: 'rgba(10,10,10,.8)' }); }
}

/* price — ملصق السعر: السعر القديم يتشطب، الجديد ينط بنجمة برتقالية دايرة، ونسبة الخصم
   o: old, now, cur ('ر.س'), badge ('خصم 30%'), x, y, size */
function burst(r, n, k) { X.beginPath(); for (let i = 0; i < n * 2; i++) { const rr = i % 2 ? r * k : r, a = i * Math.PI / n; X.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); } X.closePath(); }
function price(t) {
  const d = O.dur, k = elastic(prog(t, 0, .7)), q = ei(prog(t, d - .35, .35)), cx = (O.x ?? .5) * W, cy = (O.y ?? .62) * H, S = (O.size || 1) * u, cur = O.cur ?? 'ر.س';
  X.save(); X.globalAlpha = cl(prog(t, 0, .15)) * (1 - q); X.translate(cx, cy); X.scale(k * (1 - .3 * q), k * (1 - .3 * q));
  X.save(); X.rotate(t * .4); X.shadowColor = 'rgba(0,0,0,.4)'; X.shadowBlur = 30 * S; X.fillStyle = TH.acc; burst(210 * S, 16, .86); X.fill(); X.shadowBlur = 0; X.lineWidth = 6 * S; X.strokeStyle = '#FFFFFF'; X.stroke(); X.restore();
  if (O.old) { const ko = eo(prog(t, .25, .3)); txt(`${O.old} ${cur}`, 0, -95 * S, { f: 'C', w: 700, size: 46 * S, color: 'rgba(255,255,255,.85)', alpha: ko });
    const lw = 150 * S * eo(prog(t, .55, .3)); X.strokeStyle = TH.bg; X.lineWidth = 6 * S; X.beginPath(); X.moveTo(-75 * S, -88 * S); X.lineTo(-75 * S + lw, -102 * S); X.stroke(); }
  const kn = back(prog(t, .7, .45)); X.save(); X.scale(kn, kn); txt(String(O.now ?? ''), 0, 0, { f: 'C', w: 800, size: 130 * S, color: onAcc(), shadow: 'rgba(0,0,0,.35)', blur: 12 * S }); X.restore();
  txt(cur, 0, 85 * S, { f: 'C', w: 700, size: 44 * S, color: TH.bg, alpha: eo(prog(t, .8, .3)) });
  X.restore();
  if (O.badge) { const kb = back(prog(t, 1.0, .45)) * (1 - q); X.save(); X.translate(cx + 170 * S, cy - 170 * S); X.rotate(.18); X.scale(kb, kb); X.font = font('C', 44 * S, 800);
    const bw = X.measureText(O.badge).width + 50 * S; X.fillStyle = TH.bg; rrect(-bw / 2, -40 * S, bw, 80 * S, 40 * S); X.fill(); X.strokeStyle = TH.acc; X.lineWidth = 4 * S; X.stroke();
    txt(O.badge, 0, 2 * S, { f: 'C', w: 800, size: 44 * S, color: TH.acc }); X.restore(); }
}

/* features — مميزات المنتج تطلع وحدة وحدة بكروت زجاج وعلامة ✓ برتقالية   o: items [], x, y, side ('r'|'l'), gap (ث بين كل ميزة) */
function features(t) {
  const d = O.dur, q = ei(prog(t, d - .35, .35)), its = O.items || [], g = O.gap ?? .45, size = 50 * u, rowH = 110 * u, y0 = (O.y ?? .3) * H, side = O.side || 'r';
  its.forEach((s, i) => {
    const k = back(prog(t, .1 + i * g, .45)), a = cl(prog(t, .1 + i * g, .2)) * (1 - q); if (a <= 0) return;
    X.font = font('T', size); const tw = measureT(s, 'T', size), bw = tw + 150 * u, bh = 86 * u;
    const x1 = side === 'r' ? (O.x ?? .94) * W : (O.x ?? .06) * W + bw, y = y0 + i * rowH, off = (1 - k) * 220 * u * (side === 'r' ? 1 : -1);
    X.save(); X.globalAlpha = a; X.translate(off, 0); X.shadowColor = 'rgba(0,0,0,.35)'; X.shadowBlur = 30 * u; X.fillStyle = 'rgba(20,20,20,.72)'; rrect(x1 - bw, y - bh / 2, bw, bh, bh / 2); X.fill(); X.shadowBlur = 0;
    X.strokeStyle = hexA(TH.cream, .25); X.lineWidth = 2 * u; X.stroke();
    X.fillStyle = TH.acc; X.beginPath(); X.arc(x1 - bh / 2, y, bh * .34, 0, 6.283); X.fill();
    X.strokeStyle = '#FFFFFF'; X.lineWidth = 6 * u; X.lineCap = 'round'; X.lineJoin = 'round'; const ck = eo(prog(t, .3 + i * g, .25)), c0 = x1 - bh / 2;
    X.beginPath(); X.moveTo(c0 - 13 * u, y); X.lineTo(c0 - 13 * u + 9 * u * cl(ck * 2), y + 10 * u * cl(ck * 2)); if (ck > .5) X.lineTo(c0 - 4 * u + 18 * u * cl((ck - .5) * 2), y + 10 * u - 20 * u * cl((ck - .5) * 2)); X.stroke();
    txt(s, x1 - bh - 18 * u, y + 2 * u, { size, color: '#FFFFFF', align: 'right' }); X.restore();
  });
}

/* cta — زر «اطلب الحين» ينبض وإصبع يضغط عليه   o: text, sub, y */
function cta(t) {
  const d = O.dur, k = back(prog(t, 0, .5)), q = ei(prog(t, d - .3, .3)), y = (O.y ?? .8) * H, size = 64 * u, s = O.text || 'اطلب الحين';
  const tw = measureT(s, 'T', size), bw = tw + 120 * u, bh = 120 * u, tap = prog(t, .9, .25), press = Math.sin(Math.PI * tap) * .06, pulse = 1 + .03 * Math.sin(t * 6);
  X.save(); X.globalAlpha = cl(prog(t, 0, .15)) * (1 - q); X.translate(W / 2, y); X.scale(k * (pulse - press), k * (pulse - press));
  const rp = (t % 1.2) / 1.2; X.strokeStyle = hexA(TH.acc, (1 - rp) * .8); X.lineWidth = 6 * u; rrect(-bw / 2 - rp * 30 * u, -bh / 2 - rp * 30 * u, bw + rp * 60 * u, bh + rp * 60 * u, bh); X.stroke();
  X.shadowColor = hexA(TH.acc, .6); X.shadowBlur = 40 * u; X.fillStyle = TH.acc; rrect(-bw / 2, -bh / 2, bw, bh, bh / 2); X.fill(); X.shadowBlur = 0; X.lineWidth = 5 * u; X.strokeStyle = '#FFFFFF'; X.stroke();
  txt(s, 0, 4 * u, { size, color: onAcc() }); X.restore();
  if (O.sub) txt(O.sub, W / 2, y + bh * .95, { f: 'C', w: 700, size: 40 * u, color: '#FFFFFF', alpha: eo(prog(t, .4, .3)) * (1 - q), shadow: 'rgba(0,0,0,.8)', blur: 14 * u });
  const fk = eo(prog(t, .5, .4)) * (1 - q); if (fk > 0) { X.save(); X.globalAlpha = fk; X.font = `${110 * u}px "Segoe UI Emoji","Apple Color Emoji",sans-serif`; X.textAlign = 'center'; X.textBaseline = 'middle';
    X.fillText('👆', W / 2 + bw * .62, y + bh * .7 + (1 - fk) * 120 * u - press * 300 * u); X.restore(); }
}

/* logo — شعار المحل بالزاوية طول الإعلان   o: logo, corner ('tr'|'tl'|'br'|'bl'), size */
function logo(t) {
  const d = O.dur, a = cl(prog(t, 0, .4)) * (1 - prog(t, d - .3, .3)), img = ST.logo; if (!img) return;
  const [w, h] = fitImg(img, (O.size || 150) * u, (O.size || 150) * u), m = 46 * u, c = O.corner || 'tr';
  const x = c.includes('l') ? m : W - m - w, y = c.includes('t') ? m : H - m - h;
  X.save(); X.globalAlpha = a * (O.opacity ?? .92); X.shadowColor = 'rgba(0,0,0,.45)'; X.shadowBlur = 20 * u; X.drawImage(img, x, y, w, h); X.restore();
}

/* endcard — خاتمة الإعلان: خلفية الهوية، الشعار، اسم المحل، الموقع/الجوال/الدوام/الحساب، وزر   o: logo, store, rows [[إيموجي, نص]...], cta */
function endcard(t) {
  const d = O.dur, k = eio(prog(t, 0, .5)), port = H > W;
  X.save(); X.globalAlpha = k; X.fillStyle = TH.bg; X.fillRect(0, 0, W, H);
  const g = X.createRadialGradient(W / 2, H * .3, 0, W / 2, H * .3, Math.max(W, H) * .7); g.addColorStop(0, hexA(TH.acc, .28)); g.addColorStop(1, hexA(TH.acc, 0)); X.fillStyle = g; X.fillRect(0, 0, W, H); X.restore();
  let y = ST.logo ? (port ? H * .22 : H * .14) : (port ? H * .34 : H * .26);
  if (ST.logo) { const kl = back(prog(t, .3, .5)), [w, h] = fitImg(ST.logo, 300 * u, 220 * u); X.save(); X.translate(W / 2, y + h / 2); X.scale(kl, kl); X.drawImage(ST.logo, -w / 2, -h / 2, w, h); X.restore(); y += h + 50 * u; }
  if (O.store) { txt(O.store, W / 2, y + 40 * u, { size: 104 * u, color: TH.cream, alpha: eo(prog(t, .5, .4)) }); y += 150 * u; }
  (O.rows || []).forEach((r, i) => { const kr = eo(prog(t, .8 + i * .18, .4)); if (kr <= 0) return; const s = r[1]; X.font = font('C', 54 * u, 700); const tw = X.measureText(s).width;
    X.save(); X.globalAlpha = kr; X.translate(0, (1 - kr) * 30 * u); X.font = `${50 * u}px "Segoe UI Emoji","Apple Color Emoji",sans-serif`; X.textAlign = 'center'; X.textBaseline = 'middle'; X.fillText(r[0], W / 2 + tw / 2 + 45 * u, y + 2 * u);
    txt(s, W / 2 - 20 * u, y, { f: 'C', w: 700, size: 54 * u, color: '#FFFFFF' }); X.restore(); y += 96 * u; });
  if (O.cta) { const kc = back(prog(t, 1.2 + (O.rows || []).length * .18, .45)), size = 58 * u, tw = measureT(O.cta, 'T', size), bw = tw + 110 * u, bh = 110 * u, yy = Math.min(H - 120 * u, y + 90 * u);
    X.save(); X.globalAlpha = cl(kc); X.translate(W / 2, yy); X.scale(kc * (1 + .025 * Math.sin(t * 6)), kc * (1 + .025 * Math.sin(t * 6))); X.fillStyle = TH.acc; rrect(-bw / 2, -bh / 2, bw, bh, bh / 2); X.fill(); X.lineWidth = 5 * u; X.strokeStyle = '#FFFFFF'; X.stroke();
    txt(O.cta, 0, 4 * u, { size, color: onAcc() }); X.restore(); }
}


/* ═══════════════════════ كروت الأرقام والإحصائيات ═══════════════════════ */
const AR = s => String(s).replace(/[0-9]/g, d => '٠١٢٣٤٥٦٧٨٩'[d]);
function fmtNum(v, o) { const d = o.decimals ?? (Math.abs(o.value) < 10 && o.value % 1 ? 1 : 0); let s = v.toFixed(d); if (o.comma !== false) s = s.replace(/\B(?=(\d{3})+(?!\d))/g, ','); s = (o.prefix || '') + s + (o.suffix || ''); return o.arabicDigits ? AR(s) : s; }
function card(x, y, w, h, a) { X.save(); X.globalAlpha *= a; X.shadowColor = 'rgba(0,0,0,.45)'; X.shadowBlur = 50 * u; X.fillStyle = 'rgba(22,20,18,.86)'; rrect(x, y, w, h, 34 * u); X.fill(); X.shadowBlur = 0;
  X.strokeStyle = hexA(TH.cream, .18); X.lineWidth = 2 * u; X.stroke(); X.strokeStyle = TH.acc; X.lineWidth = 4 * u; X.beginPath(); X.moveTo(x + 50 * u, y + 2 * u); X.lineTo(x + w - 50 * u, y + 2 * u); X.stroke(); X.restore(); }
function cardIn(t, d) { return { k: back(prog(t, 0, .55), 1.2), q: ei(prog(t, d - .35, .35)), a: cl(prog(t, 0, .2)) * (1 - ei(prog(t, d - .35, .35))) }; }

/* stat — رقم كبير يعد لين قيمته + عنوان + تغيّر (سهم ↑/↓ ونسبة)   o: value, prefix, suffix, label, sub, delta ('+38%'), x, y, decimals, arabicDigits */
function stat(t) {
  const d = O.dur, { k, a } = cardIn(t, d), w = Math.min(W * .86, 820 * u), h = (O.sub || O.delta ? 400 : 330) * u, cx = (O.x ?? .5) * W, cy = (O.y ?? .45) * H;
  X.save(); X.translate(cx, cy); X.scale(.7 + .3 * k, .7 + .3 * k); X.translate(-cx, -cy); card(cx - w / 2, cy - h / 2, w, h, a);
  const v = (O.value || 0) * expo(prog(t, .25, Math.min(1.6, d * .45)));
  if (O.label) txt(O.label, cx, cy - h / 2 + 62 * u, { size: 50 * u, color: TH.beige, alpha: a });
  txt(fmtNum(v, O), cx, cy + 8 * u, { f: O.arabicDigits ? 'C' : 'I', w: 800, size: 150 * u, color: TH.acc, alpha: a, dir: 'ltr', shadow: hexA(TH.acc, .35), blur: 30 * u });
  if (O.delta) { const up = !String(O.delta).trim().startsWith('-'), kd = back(prog(t, 1.2, .4)); X.save(); X.globalAlpha = a * cl(kd); X.translate(cx, cy + h / 2 - 60 * u); X.scale(kd, kd);
    X.fillStyle = up ? '#3FB97A' : '#E5534B'; X.font = font('I', 44 * u, 800); const s = (up ? '▲ ' : '▼ ') + O.delta, tw = X.measureText(s).width + 40 * u; rrect(-tw / 2, -32 * u, tw, 64 * u, 32 * u); X.fill();
    txt(s, 0, 2 * u, { f: 'I', w: 800, size: 40 * u, color: '#FFFFFF', dir: 'ltr' }); X.restore(); }
  else if (O.sub) txt(O.sub, cx, cy + h / 2 - 58 * u, { f: 'C', w: 600, size: 36 * u, color: TH.cream, alpha: a * eo(prog(t, .9, .4)) });
  X.restore();
}

/* bars — أعمدة تطلع بالتتابع والرقم فوق كل عمود، والأعلى برتقالي   o: title, items [[اسم, قيمة]...], suffix, highlight (رقم العمود), x, y */
function bars(t) {
  const d = O.dur, { k, a } = cardIn(t, d), its = O.items || [], n = Math.max(1, its.length), w = Math.min(W * .9, (200 + n * 170) * u), h = Math.min(H * .62, 640 * u), cx = (O.x ?? .5) * W, cy = (O.y ?? .48) * H;
  const mx = Math.max(...its.map(i => i[1]), 1), hl = O.highlight ?? its.reduce((b, it, i) => it[1] > its[b][1] ? i : b, 0);
  X.save(); X.translate(cx, cy); X.scale(.7 + .3 * k, .7 + .3 * k); X.translate(-cx, -cy); card(cx - w / 2, cy - h / 2, w, h, a);
  if (O.title) txt(O.title, cx, cy - h / 2 + 60 * u, { size: 50 * u, color: TH.cream, alpha: a });
  const top = cy - h / 2 + (O.title ? 150 : 70) * u, base = cy + h / 2 - 90 * u, bw = (w - 120 * u) / n, rtl = O.rtl !== false;
  X.strokeStyle = hexA(TH.cream, .2 * a); X.lineWidth = 2 * u; X.beginPath(); X.moveTo(cx - w / 2 + 50 * u, base); X.lineTo(cx + w / 2 - 50 * u, base); X.stroke();
  its.forEach((it, i) => {
    const kb = eio(prog(t, .35 + i * .14, .7)), bh = (base - top - 60 * u) * (it[1] / mx) * kb, j = rtl ? n - 1 - i : i, x = cx - w / 2 + 60 * u + j * bw + bw * .18, ww = bw * .64;
    const g = X.createLinearGradient(0, base - bh, 0, base); const c = i === hl ? TH.acc : hexA(TH.cream, .55); g.addColorStop(0, c); g.addColorStop(1, i === hl ? hexA(TH.acc, .55) : hexA(TH.cream, .25));
    X.save(); X.globalAlpha = a; X.fillStyle = g; rrect(x, base - bh, ww, bh, 12 * u); X.fill(); X.restore();
    txt(fmtNum(it[1] * kb, { ...O, value: it[1] }), x + ww / 2, base - bh - 34 * u, { f: 'I', w: 800, size: 38 * u, color: i === hl ? TH.acc : '#FFFFFF', dir: 'ltr', alpha: a * cl(kb * 3) });
    txt(it[0], x + ww / 2, base + 44 * u, { f: 'C', w: 700, size: 34 * u, color: TH.beige, alpha: a });
  });
  X.restore();
}

/* donut — دائرة نسبة تنملي والرقم بالنص   o: value (0..100), label, sub, x, y */
function donut(t) {
  const d = O.dur, { k, a } = cardIn(t, d), R = (O.r || 190) * u, cx = (O.x ?? .5) * W, cy = (O.y ?? .45) * H, v = (O.value || 0) * eio(prog(t, .3, 1.3)), w = R * 2 + 200 * u, h = R * 2 + (O.label ? 260 : 160) * u;
  X.save(); X.translate(cx, cy); X.scale(.7 + .3 * k, .7 + .3 * k); X.translate(-cx, -cy); card(cx - w / 2, cy - h / 2, w, h, a);
  const ry = cy - h / 2 + 80 * u + R; X.save(); X.globalAlpha = a; X.lineCap = 'round'; X.lineWidth = 34 * u; X.strokeStyle = hexA(TH.cream, .14); X.beginPath(); X.arc(cx, ry, R, 0, 6.283); X.stroke();
  X.strokeStyle = TH.acc; X.shadowColor = hexA(TH.acc, .6); X.shadowBlur = 24 * u; X.beginPath(); X.arc(cx, ry, R, -Math.PI / 2, -Math.PI / 2 + 6.283 * v / 100); X.stroke(); X.restore();
  txt(fmtNum(v, { ...O, suffix: O.suffix ?? '%', decimals: O.decimals ?? 0 }), cx, ry + 6 * u, { f: 'I', w: 800, size: R * .55, color: '#FFFFFF', dir: 'ltr', alpha: a });
  if (O.label) txt(O.label, cx, ry + R + 80 * u, { size: 46 * u, color: TH.cream, alpha: a });
  X.restore();
}

/* compare — مقارنة جنب جنب (قبل/بعد، هذا/ذاك): عنوانين، وصفوف بقيم والفايز يتلون   o: left {name, items:[..]}, right {...}, rows ['السعر', ...], win ('l'|'r'|[l/r لكل صف]) */
function compare(t) {
  const d = O.dur, { k, a } = cardIn(t, d), rows = O.rows || [], w = Math.min(W * .92, 1100 * u), rh = 96 * u, h = 200 * u + rows.length * rh, cx = (O.x ?? .5) * W, cy = (O.y ?? .48) * H;
  const L = O.left || {}, Rr = O.right || {}, win = i => Array.isArray(O.win) ? O.win[i] : O.win;
  X.save(); X.translate(cx, cy); X.scale(.7 + .3 * k, .7 + .3 * k); X.translate(-cx, -cy); card(cx - w / 2, cy - h / 2, w, h, a);
  const xr = cx + w * .3, xl = cx - w * .3, y0 = cy - h / 2 + 80 * u;
  txt(Rr.name || '', xr, y0, { size: 56 * u, color: TH.acc, alpha: a }); txt(L.name || '', xl, y0, { size: 56 * u, color: TH.cream, alpha: a });
  const kv = back(prog(t, .3, .4)); X.save(); X.globalAlpha = a; X.translate(cx, y0); X.scale(kv, kv); X.fillStyle = TH.acc; X.beginPath(); X.arc(0, 0, 44 * u, 0, 6.283); X.fill(); txt('VS', 0, 2 * u, { f: 'I', w: 800, size: 36 * u, color: '#FFFFFF', dir: 'ltr' }); X.restore();
  rows.forEach((r, i) => {
    const kr = eo(prog(t, .5 + i * .22, .4)), y = y0 + 110 * u + i * rh; if (kr <= 0) return;
    X.save(); X.globalAlpha = a * kr; X.fillStyle = hexA(TH.cream, i % 2 ? .04 : .08); rrect(cx - w / 2 + 30 * u, y - rh / 2 + 6 * u, w - 60 * u, rh - 12 * u, 18 * u); X.fill(); X.restore();
    txt(r, cx, y, { f: 'C', w: 700, size: 34 * u, color: TH.beige, alpha: a * kr });
    const wv = win(i), rv = (Rr.items || [])[i] ?? '', lv = (L.items || [])[i] ?? '';
    txt(String(rv) + (wv === 'r' ? ' ✓' : ''), xr, y, { f: 'C', w: 800, size: 42 * u, color: wv === 'r' ? TH.acc : '#FFFFFF', alpha: a * kr });
    txt(String(lv) + (wv === 'l' ? ' ✓' : ''), xl, y, { f: 'C', w: 800, size: 42 * u, color: wv === 'l' ? TH.acc : '#FFFFFF', alpha: a * kr });
  });
  X.restore();
}


/* ═══════════════════════ textmask — الكلام نافذة على الفيديو («THANK YOU»): شاشة سودا والحروف مقصوصة يبان منها الفيديو، تدخل كلمة كلمة ثم تكبر لين تبلع الشاشة ═══════════════════════
   o: text, size, y, hold (ث قبل الغطسة), bg, stroke */
function textmask(t) {
  const d = O.dur, ws = (O.text || '').split(' '), hold = O.hold ?? Math.max(.8, d - 1.1), zk = ei(prog(t, hold, d - hold));
  let size = (O.size || 420) * u; while (size > 80 * u && measureT(O.text || '', 'T', size) > W * .84) size -= 4;
  const y = (O.y ?? .5) * H, sc = 1 + zk * 30, fx = W / 2, fy = y;
  X.fillStyle = O.bg || '#000'; X.globalAlpha = 1 - prog(t, d - .12, .12); X.fillRect(0, 0, W, H);
  X.save(); X.globalCompositeOperation = 'destination-out'; X.globalAlpha = 1;
  X.translate(fx, fy); X.scale(sc, sc); X.translate(-fx, -fy);
  let r = W / 2 + measureT(O.text || '', 'T', size) / 2; X.font = font('T', size);
  ws.forEach((w, i) => {
    const kk = ink(w), k = back(prog(t, .1 + i * .28, .55)), a = cl(prog(t, .1 + i * .28, .2)), cx = r - kk.R + (kk.R - kk.L) / 2;
    X.save(); X.globalAlpha = a; X.translate(cx, y + (1 - cl(k)) * 80 * u); X.scale(.6 + .4 * k, .6 + .4 * k); X.translate(-cx, -y);
    txt(w, r - kk.R, y, { size, align: 'right', color: '#000' }); X.restore(); r -= kk.L + kk.R + GAP * size;
  });
  X.restore(); X.globalAlpha = 1;
  if (O.stroke !== false && zk < .05) {          // حد رفيع حول الحروف يوضحها لو الفيديو غامق
    r = W / 2 + measureT(O.text || '', 'T', size) / 2;
    ws.forEach((w, i) => { const kk = ink(w), a = cl(prog(t, .1 + i * .28, .2)) * .5; X.save(); X.globalAlpha = a; X.font = font('T', size); X.textBaseline = 'middle'; X.direction = 'rtl'; X.textAlign = 'right';
      X.lineWidth = 2 * u; X.strokeStyle = hexA(TH.cream, .6); X.strokeText(w, r - kk.R, y); X.restore(); r -= kk.L + kk.R + GAP * size; });
  }
}

/* ═══════════════════════ space3d — شرح ثلاثي الأبعاد: شاشات/كروت عايمة بفضاء على شكل دائرة، والكاميرا تلف وتوقف قدام كل خطوة ═══════════════════════
   o: items [{title, body, emoji, image}], radius, bg ('space'|'none'), focus [أوقات الوقوف]، floor */
function space3dSetup() { return Promise.all((O.items || []).map(it => loadImg(it.image))).then(ims => { ST.ims = ims; ST.cards = (O.items || []).map((it, i) => makeCard(it, ims[i])); }); }
function makeCard(it, img) {
  const cw = Math.round(Math.min(W * .78, 820 * u)), ih = img ? Math.round((cw - 48 * u) * Math.min(.75, img.height / img.width)) : 0, ch = Math.round(48 * u + ih + (it.emoji ? 150 * u : 0) + (it.title ? 90 * u : 0) + (it.body ? 110 * u : 0));
  const c = document.createElement('canvas'); c.width = cw; c.height = ch; const g = c.getContext('2d');
  g.fillStyle = 'rgba(24,22,20,.93)'; g.beginPath(); g.roundRect(0, 0, cw, ch, 34 * u); g.fill(); g.strokeStyle = hexA(TH.cream, .25); g.lineWidth = 3 * u; g.stroke();
  g.fillStyle = TH.acc; g.fillRect(60 * u, 0, cw - 120 * u, 5 * u);
  let y = 24 * u; if (img) { g.save(); g.beginPath(); g.roundRect(24 * u, y, cw - 48 * u, ih, 20 * u); g.clip(); g.drawImage(img, 24 * u, y, cw - 48 * u, ih); g.restore(); y += ih + 20 * u; }
  // الكلام نرسمه على الكانفس الرئيسي ونقصه (عشان txt يشتغل بالخط وتباعد الكلمات)، ثم ننقله للكرت
  const save = [X.canvas.width, X.canvas.height]; X.clearRect(0, 0, W, H);
  if (it.emoji) { X.font = `${110 * u}px ${EMOJI_FONT}`; X.textAlign = 'center'; X.textBaseline = 'middle'; X.fillText(it.emoji, W / 2, H / 2); g.drawImage(cv, W / 2 - 80 * u, H / 2 - 75 * u, 160 * u, 150 * u, cw / 2 - 80 * u, y, 160 * u, 150 * u); y += 150 * u; X.clearRect(0, 0, W, H); }
  if (it.title) { txt(it.title, W / 2, H / 2, { size: 60 * u, color: TH.cream }); g.drawImage(cv, W / 2 - cw / 2, H / 2 - 45 * u, cw, 90 * u, 0, y, cw, 90 * u); y += 90 * u; X.clearRect(0, 0, W, H); }
  if (it.body) { txt(it.body, W / 2, H / 2, { f: 'C', w: 600, size: 34 * u, color: TH.beige }); g.drawImage(cv, W / 2 - cw / 2, H / 2 - 55 * u, cw, 110 * u, 0, y, cw, 110 * u); X.clearRect(0, 0, W, H); }
  return c;
}
function space3d(t) {
  const d = O.dur, n = Math.max(1, ST.cards.length), R = (O.radius || 900) * u, cam = 1500 * u, step = 6.283 / Math.max(n, 5), a = cl(prog(t, 0, .4)) * (1 - prog(t, d - .4, .4));
  // الكاميرا: تدخل من بعيد، تلف وتوقف قدام كل كرت بالتتابع
  const seg = (d - 1) / n, i0 = Math.min(n - 1, Math.floor(Math.max(0, t - .5) / seg)), kk = eio(cl((t - .5 - i0 * seg) / (seg * .45)));
  const ang = -(i0 - 1 + kk) * step - (t < .5 + seg * .45 && i0 === 0 ? (1 - kk) * step : 0) + Math.sin(t * .7) * .02;
  const dolly = lerp(900 * u, 0, eio(prog(t, 0, 1.2)));
  if (O.bg !== 'none') { X.globalAlpha = a; X.fillStyle = '#0B0B0D'; X.fillRect(0, 0, W, H); const g = X.createRadialGradient(W / 2, H * .55, 0, W / 2, H * .55, W * .7); g.addColorStop(0, hexA(TH.acc, .16)); g.addColorStop(1, 'rgba(0,0,0,0)'); X.fillStyle = g; X.fillRect(0, 0, W, H);
    const rr = rng(5); X.fillStyle = 'rgba(255,255,255,.55)'; for (let s = 0; s < 120; s++) { const sx = (rr() * W * 1.4 + ang * 300 * u) % (W * 1.4) - W * .2; X.fillRect(sx < 0 ? sx + W * 1.4 : sx, rr() * H * .7, 2 * u, 2 * u); } X.globalAlpha = 1; }
  // الأرضية: شبكة بمنظور
  if (O.floor !== false) { X.save(); X.globalAlpha = a * .35; X.strokeStyle = TH.acc; X.lineWidth = 1.5 * u; const hy = H * .62;
    for (let z = 1; z < 14; z++) { const zz = ((z - (t * 1.5) % 1) * 260 * u), p = cam / (cam + zz + 200 * u); const yy = hy + (H * .45) * p; X.globalAlpha = a * .3 * p; X.beginPath(); X.moveTo(0, yy); X.lineTo(W, yy); X.stroke(); }
    X.globalAlpha = a * .25; for (let k = -10; k <= 10; k++) { X.beginPath(); X.moveTo(W / 2 + k * 40 * u, hy + 30 * u); X.lineTo(W / 2 + k * 400 * u, H); X.stroke(); } X.restore(); }
  const P = ST.cards.map((c, i) => { const th = i * step + ang, x = Math.sin(th) * R, z = R - Math.cos(th) * R + dolly; return { c, i, th, x, z }; }).sort((p, q) => q.z - p.z);
  for (const p of P) {
    const s = cam / (cam + p.z); if (s <= .05 || Math.cos(p.th) < -.2) continue;
    const c = p.c, w = c.width, h = c.height, cx = W / 2 + p.x * s, cy = H * .46, rot = p.th, cs = Math.cos(rot), front = cl(1 - p.z / (R * 1.2)), N = 24;
    // منظور حقيقي: الكرت شرائح عمودية، كل شريحة بعمقها
    X.save(); X.globalAlpha = a * (.35 + .65 * front);
    for (let j = 0; j < N; j++) {
      const u0 = j / N, u1 = (j + 1) / N, lx0 = (u0 - .5) * w, lx1 = (u1 - .5) * w;
      const z0 = p.z + Math.sin(rot) * lx0, z1 = p.z + Math.sin(rot) * lx1, s0 = cam / (cam + z0), s1 = cam / (cam + z1);
      const x0 = W / 2 + (p.x + cs * lx0) * s0, x1 = W / 2 + (p.x + cs * lx1) * s1; if (x1 - x0 < .3) continue;
      const hh = h * (s0 + s1) / 2; X.drawImage(c, u0 * w, 0, w / N + 1, h, x0, cy - hh / 2, x1 - x0 + .6, hh);
    }
    if (front > .85) { X.globalAlpha = a * (front - .85) * 4 * .5; X.shadowColor = TH.acc; X.shadowBlur = 60 * u; X.strokeStyle = TH.acc; X.lineWidth = 3 * u; const ww = w * s * Math.abs(cs), hh = h * s; rrect(cx - ww / 2, cy - hh / 2, ww, hh, 30 * u * s); X.stroke(); }
    X.restore();
  }
}

const TYPES = { searchbar, spaced, particles, ring, glitch, flash, claude, glass, lower, caption, icon, hook, bigtext, scatter, strips, title, signal, paper, leak, product, price, features, cta, logo, endcard, stat, bars, donut, compare, textmask, space3d };
const SETUPS = { particles: particlesSetup, glass: glassSetup, icon: iconSetup, scatter: scatterSetup, strips: imgsSetup, product: adSetup, logo: adSetup, endcard: adSetup, space3d: space3dSetup };
window.setup = async o => {
  O = o; ST = {}; W = o.W || 1920; H = o.H || 1080; u = Math.min(W, H) / 1080; cv.width = W; cv.height = H;
  if (o.theme) Object.assign(TH, o.theme);
  for (const f of [font('C', 60, 600), font('I', 60), font('T', 60)]) { try { await document.fonts.load(f, 'أب Ab 5'); } catch (e) { /* خط ناقص (مثلاً تجارب) ← يرجع لـCairo */ } }
  try { await document.fonts.ready; } catch (e) { }
  if (SETUPS[o.type]) await SETUPS[o.type]();
  return TYPES[o.type] && TYPES[o.type].marks ? TYPES[o.type].marks(o) : {};
};
window.render = t => { X.setTransform(1, 0, 0, 1, 0, 0); X.clearRect(0, 0, W, H); X.filter = 'none'; X.globalAlpha = 1; X.globalCompositeOperation = 'source-over'; const f = TYPES[O.type]; if (!f) throw new Error('نوع غير معروف: ' + O.type); f(t); };
window.frame = t => { window.render(t); return cv.toDataURL('image/png'); };
