/* NALAHMEDY Motion Engine — خط اليد الحقيقي (1.1)
   القلم يمشي على هيكل الحرف ويكشف الحرف الأصلي ضربة ضربة، يمين لليسار، والنقاط بعد حرفها.
   منقول من hand.py (نسخة دافنشي) لكن داخل المتصفح: بلا بايثون ولا ملفات وسيطة، ويشتغل لأي نص وأي مقاس.
   النص ينرسم كلمة كاملة بخطها (التشكيل والاتصال سليمين) وما ينقطّع حروفًا أبدًا.
     const w = handWord('السبورة', { size: 120 });          // في setup
     const tip = w.draw(X, x, y, k, color);                  // k = 0..1 · x = يسار الكلمة · y = خط الأساس · يرجع مكان راس القلم */
const AR = /[؀-ۿ]/;
const FAM_AR = '700 {s}px "Aref Ruqaa"';
// اللاتيني والأرقام: خط يد من النظام نفسه (ويندوز أو ماك)، والبديل خط الرقعة المشحون. ما ينشحن أي خط جديد.
const FAM_LA = '700 {s}px "Ink Free","Segoe Print","Bradley Hand","Noteworthy","Marker Felt","Aref Ruqaa"';
export const isAr = s => AR.test(s);
const fontOf = (s, size) => (isAr(s) ? FAM_AR : FAM_LA).replace('{s}', size);
const N8 = [[-1, 0], [1, 0], [0, -1], [0, 1], [-1, -1], [-1, 1], [1, -1], [1, 1]];
const cache = new Map();
let probe = null;
export function measure(str, size) { probe = probe || document.createElement('canvas').getContext('2d'); probe.font = fontOf(str, size); probe.direction = isAr(str) ? 'rtl' : 'ltr'; return probe.measureText(str).width; }

function thin(A, w, h) {                                 // Zhang–Suen
  const del = []; let ch = true, guard = 0;
  while (ch && guard++ < 80) { ch = false;
    for (let pass = 0; pass < 2; pass++) { del.length = 0;
      for (let y = 1; y < h - 1; y++) for (let x = 1; x < w - 1; x++) { const i = y * w + x; if (!A[i]) continue;
        const a = A[i - w], b = A[i - w + 1], c = A[i + 1], d = A[i + w + 1], e = A[i + w], f = A[i + w - 1], g = A[i - 1], k = A[i - w - 1], n = a + b + c + d + e + f + g + k;
        if (n < 2 || n > 6) continue;
        const t = (!a && b) + (!b && c) + (!c && d) + (!d && e) + (!e && f) + (!f && g) + (!g && k) + (!k && a);
        if (t !== 1) continue;
        if (pass === 0 ? (a && c && e) || (c && e && g) : (a && c && g) || (a && e && g)) continue;
        del.push(i); }
      if (del.length) { ch = true; for (const i of del) A[i] = 0; } } }
  return A;
}
function strokesOf(sk, w, h, rtl) {                      // هيكل → ضربات مرتبة من جهة البداية
  const left = new Set(); for (let i = 0; i < sk.length; i++) if (sk[i]) left.add(i);
  const nb = p => { const x = p % w, y = (p / w) | 0, o = []; for (const [dx, dy] of N8) { const q = (y + dy) * w + x + dx; if (left.has(q)) o.push(q); } return o; };
  const key = p => (rtl ? -(p % w) : p % w) + .25 * ((p / w) | 0), res = [], ends = [...left].filter(p => nb(p).length === 1);
  while (left.size) {
    let c = ends.filter(p => left.has(p)); if (!c.length) c = [...left];
    let p = c[0]; for (const q of c) if (key(q) < key(p)) p = q;
    const path = [p]; left.delete(p);
    for (;;) { const last = path[path.length - 1], q = nb(last); if (!q.length) break; let z = q[0];
      if (path.length > 6) { const o = path[path.length - 7], dx = last % w - o % w, dy = ((last / w) | 0) - ((o / w) | 0); let best = -1e9;
        for (const v of q) { const vx = v % w - last % w, vy = ((v / w) | 0) - ((last / w) | 0), s = (vx * dx + vy * dy) / Math.hypot(vx, vy); if (s > best) { best = s; z = v; } } }
      for (const v of q) if (v !== z && Math.abs(v % w - z % w) + Math.abs(((v / w) | 0) - ((z / w) | 0)) === 1) left.delete(v);
      path.push(z); left.delete(z); }
    if (path.length > 7 || !res.length) res.push(path.map(q => [q % w, (q / w) | 0]));
  }
  return res;
}
/* تحليل الكلمة مرة وحدة: قناع الحرف + زمن كشف كل بكسل + مسار القلم */
function analyse(str, px) {
  const id = str + '|' + px; if (cache.has(id)) return cache.get(id);
  const rtl = isAr(str), mw = measure(str, px), pad = Math.ceil(px * .45), w = Math.ceil(mw + pad * 2), base = Math.ceil(px * 1.15), h = Math.ceil(px * 1.95);
  const c = document.createElement('canvas'); c.width = w; c.height = h; const X = c.getContext('2d', { willReadFrequently: true });
  X.font = fontOf(str, px); X.direction = rtl ? 'rtl' : 'ltr'; X.textAlign = 'left'; X.fillStyle = X.strokeStyle = '#fff'; X.fillText(str, pad, base);
  if (!rtl) { X.lineWidth = px * .03; X.lineJoin = 'round'; X.strokeText(str, pad, base); }
  const im = X.getImageData(0, 0, w, h).data, g = new Uint8Array(w * h), bin = new Uint8Array(w * h);
  for (let i = 0; i < g.length; i++) { g[i] = im[i * 4 + 3]; const x = i % w, y = (i / w) | 0; bin[i] = g[i] > 110 && x > 0 && y > 0 && x < w - 1 && y < h - 1 ? 1 : 0; }
  // مكوّنات متصلة
  const lab = new Int32Array(w * h), C = []; const st = [];
  for (let i = 0; i < bin.length; i++) if (bin[i] && !lab[i]) { const n = C.length + 1, o = { n, a: 0, x0: w, x1: 0, y0: h, y1: 0, sx: 0, sy: 0 }; st.push(i); lab[i] = n;
    while (st.length) { const p = st.pop(), x = p % w, y = (p / w) | 0; o.a++; o.sx += x; o.sy += y; o.x0 = Math.min(o.x0, x); o.x1 = Math.max(o.x1, x); o.y0 = Math.min(o.y0, y); o.y1 = Math.max(o.y1, y);
      for (const [dx, dy] of N8) { const q = p + dy * w + dx; if (bin[q] && !lab[q]) { lab[q] = n; st.push(q); } } }
    C.push(o); }
  const comps = C.filter(o => o.a > 3), big = Math.max(1, ...comps.map(o => o.a));
  let main = comps.filter(o => Math.max(o.x1 - o.x0, o.y1 - o.y0) > px * .29 || o.a > .35 * big); if (!main.length) main = comps;
  const dots = comps.filter(o => !main.includes(o));
  main.sort((a, b) => rtl ? b.x1 - a.x1 : a.x0 - b.x0);
  const S = [], skel = o => { const m = new Uint8Array(w * h); for (let y = o.y0; y <= o.y1; y++) for (let x = o.x0; x <= o.x1; x++) { const i = y * w + x; if (lab[i] === o.n) m[i] = 1; } return strokesOf(thin(m, w, h), w, h, rtl); };
  for (const m of main) { S.push(...skel(m));
    for (const d of dots) { const x = d.sx / d.a, y = d.sy / d.a, cost = q => Math.max(q.x0 - x, x - q.x1, 0) * 4 + Math.abs(x - (q.x0 + q.x1) / 2) * .01;
      if (main.reduce((a, b) => cost(b) < cost(a) ? b : a) !== m) continue;
      const r = Math.max(2, (d.x1 - d.x0) * .3); S.push((d.x1 - d.x0) < px * .2 ? [[x + r, y - r * .3], [x, y], [x - r, y + r * .3]].map(q => q.map(Math.round)) : skel(d)[0]); } }
  // زمن كل نقطة على المسار: حسب الطول + كلفة رفع القلم
  const len = S.map(p => { let L = px * .13; for (let i = 1; i < p.length; i++) L += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); return L; }), tot = len.reduce((a, b) => a + b, 0) || 1;
  const A = [], B = []; let u = 0; S.forEach((p, i) => { const e = len[i] / tot; p.forEach((q, j) => { A.push(q); B.push(u + e * (.1 + .86 * (p.length > 1 ? j / (p.length - 1) : 0))); }); u += e; });
  // أقرب نقطة مسار لكل بكسل حبر (انتشار داخل الحرف نفسه)
  const T = new Float32Array(w * h).fill(9); let q = []; A.forEach(([x, y], i) => { const p = y * w + x; if (p >= 0 && p < T.length && (T[p] === 9 || B[i] < T[p])) { if (T[p] === 9) q.push(p); T[p] = B[i]; } });
  while (q.length) { const nx = []; for (const p of q) { const x = p % w, y = (p / w) | 0; for (const [dx, dy] of N8) { const X2 = x + dx, Y2 = y + dy; if (X2 < 0 || Y2 < 0 || X2 >= w || Y2 >= h) continue; const z = Y2 * w + X2; if (g[z] && T[z] === 9) { T[z] = T[p]; nx.push(z); } } } q = nx; }
  for (let i = 0; i < T.length; i++) if (g[i] && T[i] === 9) T[i] = .98;
  const R = { str, px, w, h, pad, base, g, T, A, B, rtl, mw }; cache.set(id, R); return R;
}
const rgb = c => { const m = /^#(..)(..)(..)/.exec(c); return m ? [1, 2, 3].map(i => parseInt(m[i], 16)) : [20, 20, 20]; };
export function handWord(str, { size = 100, scale = 1 } = {}) {
  const px = Math.round(Math.min(230, Math.max(70, size * scale))), R = analyse(str, px), s = size / px, W = measure(str, size);
  const tmp = document.createElement('canvas'); tmp.width = R.w; tmp.height = R.h; const TX = tmp.getContext('2d'); let id = null;
  const tipAt = k => { let lo = 0, hi = R.B.length - 1; while (lo < hi) { const m = (lo + hi) >> 1; if (R.B[m] < k) lo = m + 1; else hi = m; } const p = R.A[lo] || [R.w / 2, R.base]; return [(p[0] - R.pad) * s, (p[1] - R.base) * s]; };
  return { str, size, width: W, tipAt, draw(X, x, y, k, color) {
    if (k <= 0) return null;
    if (k >= 1) { X.save(); X.font = fontOf(str, size); X.direction = R.rtl ? 'rtl' : 'ltr'; X.textAlign = 'left'; X.textBaseline = 'alphabetic'; X.fillStyle = X.strokeStyle = color; X.fillText(str, x, y); if (!R.rtl) { X.lineWidth = size * .03; X.lineJoin = 'round'; X.strokeText(str, x, y); } X.restore(); }
    else { id = id || TX.createImageData(R.w, R.h); const c = rgb(color), d = id.data, soft = .02;
      for (let i = 0; i < R.g.length; i++) { const a = R.g[i]; d[i * 4 + 3] = a ? a * Math.max(0, Math.min(1, (k - R.T[i]) / soft + .5)) : 0; d[i * 4] = c[0]; d[i * 4 + 1] = c[1]; d[i * 4 + 2] = c[2]; }
      TX.putImageData(id, 0, 0); X.drawImage(tmp, x - R.pad * s, y - R.base * s, R.w * s, R.h * s); }
    const t = tipAt(k); return [x + t[0], y + t[1]];
  } };
}
