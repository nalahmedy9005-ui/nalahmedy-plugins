/* nalahmedy-video · عناصر مشاهد CreatorPilot (إضافة فوق kit.js — نفس القواعد: حتمية، الفريم يعتمد على t بس)
   الأنواع: cp_phone · cp_rewind · cp_files · cp_ba · cp_whip · cp_glitch · cp_folder · cp_steps · cp_type · cp_timer · cp_pricing · cp_ask · cp_follow
   كل الصور تمرّ عبر o.images (مسارات حقيقية يحلّها nv.py). لا واجهات برامج مرسومة: الرسوم توضيحية بس، ولقطات الشاشة تبقى من التسجيل الحقيقي. */
(function () {
  const cpIms = () => Promise.all((O.images || []).map(loadImg)).then(a => { ST.ims = a; });
  const P2 = Math.PI * 2;
  function bgFill(a = 1, gy = .35) {
    X.save(); X.globalAlpha = a; X.fillStyle = TH.bg; X.fillRect(0, 0, W, H);
    const g = X.createRadialGradient(W / 2, H * gy, 0, W / 2, H * gy, H * .62); g.addColorStop(0, hexA(TH.acc, .17)); g.addColorStop(1, hexA(TH.acc, 0)); X.fillStyle = g; X.fillRect(0, 0, W, H); X.restore();
  }
  function cover(img, x, y, w, h, fy = .5) { if (!img || !img.width) return; const s = Math.max(w / img.width, h / img.height), sw = w / s, sh = h / s; X.drawImage(img, (img.width - sw) / 2, (img.height - sh) * fy, sw, sh, x, y, w, h); }
  function rr(x, y, w, h, r) { X.beginPath(); X.roundRect(x, y, w, h, Math.max(0, Math.min(r, w / 2, h / 2))); }
  function panel(x, y, w, h, r = 30, a = 1) {
    X.save(); X.globalAlpha *= a; X.shadowColor = 'rgba(0,0,0,.5)'; X.shadowBlur = 50; X.fillStyle = 'rgba(26,24,22,.93)'; rr(x, y, w, h, r); X.fill(); X.shadowBlur = 0;
    X.strokeStyle = hexA(TH.cream, .2); X.lineWidth = 2; X.stroke(); X.strokeStyle = TH.acc; X.lineWidth = 4; X.beginPath(); X.moveTo(x + 46, y + 2); X.lineTo(x + w - 46, y + 2); X.stroke(); X.restore();
  }
  function check(cx, cy, s, k, col = '#FFFFFF') { X.save(); X.strokeStyle = col; X.lineWidth = s * .2; X.lineCap = 'round'; X.lineJoin = 'round'; X.beginPath(); X.moveTo(cx - s * .45, cy); X.lineTo(cx - s * .1, cy + s * .35); if (k > .5) X.lineTo(cx + s * .5, cy - s * .38); X.stroke(); X.restore(); }
  function chip(s, cx, cy, size, o = {}) {
    const tw = measureT(s, o.f || 'T', size), w = tw + size * 1.3, h = size * 1.75;
    X.save(); X.translate(cx, cy); X.rotate(o.rot ?? -.02); X.scale(o.k ?? 1, o.k ?? 1); X.globalAlpha *= o.alpha ?? 1; X.shadowColor = hexA(TH.acc, .5); X.shadowBlur = 40;
    X.fillStyle = o.fill || TH.acc; rr(-w / 2, -h / 2, w, h, o.r ?? h / 2); X.fill(); X.shadowBlur = 0; if (o.line) { X.strokeStyle = o.line; X.lineWidth = 4; X.stroke(); }
    txt(s, 0, size * .05, { f: o.f || 'T', size, color: o.color || '#FFFFFF', dir: o.dir, w: o.w }); X.restore(); return w;
  }

  /* cp_phone — نافذة جوال بالنص يبان منها الفيديو اللي تحت، ثم تكبر لين تبلع الشاشة (punch-in) */
  function cp_phone(t) {
    const e = eio(prog(t, O.hold ?? .55, O.grow ?? .4)), k = eo(prog(t, 0, .3));
    const w = lerp(600, W * 1.3, e), h = lerp(1067, H * 1.3, e), cx = W / 2, cy = lerp(H * .5, H / 2, e), r = lerp(74, 0, e), x = cx - w / 2, y = cy - h / 2;
    if (e >= 1) return;
    X.save(); X.fillStyle = TH.bg; const p = new Path2D(); p.rect(0, 0, W, H); p.roundRect(x, y, w, h, r); X.fill(p, 'evenodd');
    const g = X.createRadialGradient(cx, cy, h * .3, cx, cy, h * .95); g.addColorStop(0, hexA(TH.acc, .34 * (1 - e))); g.addColorStop(1, hexA(TH.acc, 0)); X.fillStyle = g; X.fill(p, 'evenodd');
    X.globalAlpha = 1 - e; X.lineWidth = 16; X.strokeStyle = '#2B2826'; rr(x - 8, y - 8, w + 16, h + 16, r + 8); X.stroke(); X.lineWidth = 2; X.strokeStyle = hexA(TH.cream, .5); rr(x - 17, y - 17, w + 34, h + 34, r + 17); X.stroke();
    X.fillStyle = '#0c0c0c'; rr(cx - 85, y + 20, 170, 40, 20); X.fill(); X.restore();
    if (k < 1) { X.fillStyle = `rgba(20,20,20,${1 - k})`; X.fillRect(0, 0, W, H); }
  }

  /* cp_rewind — إحساس شريط يرجع فوق لقطة معكوسة: خطوط تشويش + علامة ◀◀ */
  function cp_rewind(t) {
    const R = rng(Math.floor(t * 30) + 5), a = Math.sin(Math.PI * cl(t / O.dur));
    X.fillStyle = `rgba(20,20,20,${.18 * a})`; X.fillRect(0, 0, W, H);
    for (let i = 0; i < 16; i++) { const y = R() * H, h = 4 + R() * 46; X.fillStyle = i % 3 ? `rgba(241,236,225,${.1 + R() * .22})` : hexA(TH.acc, .25 + R() * .3); X.fillRect(0, y, W, h); }
    X.save(); X.globalAlpha = a; X.translate(W / 2, H * .42); X.fillStyle = TH.cream; X.shadowColor = 'rgba(0,0,0,.7)'; X.shadowBlur = 30;
    for (const dx of [-70, 70]) { X.beginPath(); X.moveTo(dx + 60, -80); X.lineTo(dx - 70, 0); X.lineTo(dx + 60, 80); X.closePath(); X.fill(); } X.restore();
  }

  /* cp_files — الملفين الحقيقيين: بطاقة الصورة + بطاقة موجة الصوت (images: [صورة، موجة]) — at: [وقت الصورة، وقت الصوت] */
  function cp_files(t) {
    const d = O.dur, q = ei(prog(t, d - .2, .2)), a = (1 - q) * cl(prog(t, 0, .08)), at = O.at2 || [.05, .75], im = ST.ims || [];
    bgFill(a, .45);
    X.save(); X.globalAlpha = a; X.translate(W / 2, H / 2); X.scale(1 + q * .8, 1 + q * .8); X.translate(-W / 2, -H / 2);
    const k1 = back(prog(t, at[0], .45), 1.4), k2 = back(prog(t, at[1], .45), 1.4), pl = 1 + .05 * Math.sin(Math.PI * cl(prog(t, O.pulse ?? 9, .3)));
    if (k1 > 0) { const w = 440, h = 590, cx = W / 2 - 40, cy = 640; X.save(); X.translate(cx, cy); X.rotate(-.045 + (1 - k1) * -.2); X.scale(k1 * pl, k1 * pl); X.globalAlpha *= cl(k1 * 2);
      panel(-w / 2, -h / 2, w, h, 34); X.save(); rr(-w / 2 + 18, -h / 2 + 18, w - 36, h - 130, 22); X.clip(); cover(im[0], -w / 2 + 18, -h / 2 + 18, w - 36, h - 130, .12); X.restore();
      txt(O.l1 || 'صورة وحدة', 0, h / 2 - 78, { size: 46, color: TH.cream }); txt(O.f1 || '', 0, h / 2 - 30, { f: 'C', w: 600, size: 26, color: TH.beige, alpha: .75 }); X.restore(); }
    if (k2 > 0) { const w = 800, h = 300, cx = W / 2 + 30, cy = 1175; X.save(); X.translate(cx, cy); X.rotate(.03 + (1 - k2) * .2); X.scale(k2 * pl, k2 * pl); X.globalAlpha *= cl(k2 * 2);
      panel(-w / 2, -h / 2, w, h, 34); const rv = cl(prog(t, at[1] + .15, .8)); X.save(); X.beginPath(); X.rect(-w / 2 + 130, -h / 2, (w - 160) * rv, h); X.clip(); if (im[1] && im[1].width) X.drawImage(im[1], -w / 2 + 130, -h / 2 + 24, w - 160, 150); X.restore();
      X.fillStyle = TH.acc; X.beginPath(); X.arc(-w / 2 + 76, -h / 2 + 100, 44, 0, P2); X.fill(); X.fillStyle = '#fff'; X.beginPath(); X.moveTo(-w / 2 + 64, -h / 2 + 78); X.lineTo(-w / 2 + 98, -h / 2 + 100); X.lineTo(-w / 2 + 64, -h / 2 + 122); X.closePath(); X.fill();
      txt(O.l2 || 'تسجيل صوتي', 0, h / 2 - 82, { size: 46, color: TH.cream }); txt(O.f2 || '', 0, h / 2 - 34, { f: 'C', w: 600, size: 26, color: TH.beige, alpha: .75 }); X.restore(); }
    const kp = back(prog(t, at[1] + .08, .35)); if (kp > 0) { X.save(); X.globalAlpha *= cl(kp); txt('+', W / 2, 965, { f: 'I', w: 800, size: 96 * kp, color: TH.acc, dir: 'ltr' }); X.restore(); }
    X.restore();
  }

  /* cp_ba — قبل/بعد بمسح قطري: «قبل» (الصورة باهتة + موجة) يسار الخط، والفيديو الحقيقي تحت العنصر يبان يمينه. images: [صورة، موجة] — hold: وقت بداية المسح الأخير */
  function cp_ba(t) {
    const d = O.dur, hold = O.hold ?? d - 1.3, p = t < hold ? lerp(1.35, .5, eio(prog(t, .1, .8))) : lerp(.5, -.4, eio(prog(t, hold, .6))), sl = 150, im = ST.ims || [];
    const xt = p * W + sl, xb = p * W - sl; if (xt <= 0) return;
    X.save(); X.beginPath(); X.moveTo(0, 0); X.lineTo(xt, 0); X.lineTo(xb, H); X.lineTo(0, H); X.closePath(); X.clip();
    X.fillStyle = TH.bg; X.fillRect(0, 0, W, H); X.filter = 'grayscale(1) brightness(.42) contrast(.9)'; cover(im[0], 0, 0, W, H, .5); X.filter = 'none';
    X.fillStyle = 'rgba(20,20,20,.35)'; X.fillRect(0, 0, W, H);
    if (im[1] && im[1].width) { X.globalAlpha = .55; X.drawImage(im[1], 40, 1010, 560, 120); X.globalAlpha = 1; }
    const ka = eo(prog(t, .5, .4)); chip(O.before || 'قبل', 190, 330, 64, { fill: 'rgba(40,38,36,.95)', line: hexA(TH.cream, .5), alpha: ka, rot: -.03 });
    txt(O.beforeSub || 'صورة + صوت', 250, 450, { size: 50, color: TH.beige, alpha: ka * .9, shadow: 'rgba(0,0,0,.8)' }); X.restore();
    X.save(); X.strokeStyle = TH.acc; X.lineWidth = 12; X.shadowColor = TH.acc; X.shadowBlur = 40; X.beginPath(); X.moveTo(xt, -20); X.lineTo(xb, H + 20); X.stroke(); X.lineWidth = 3; X.strokeStyle = '#FFE9DC'; X.stroke(); X.restore();
    const kb = eo(prog(t, .95, .4)) * (1 - prog(t, hold, .3)); if (kb > 0) { chip(O.after || 'بعد', W - 200, 330, 64, { alpha: kb, rot: .03, k: .8 + .2 * back(prog(t, .95, .4)) }); txt(O.afterSub || 'فيديو كامل', W - 250, 450, { size: 50, color: '#FFFFFF', alpha: kb, shadow: 'rgba(0,0,0,.9)', stroke: 6, strokeColor: 'rgba(12,12,12,.8)' }); }
  }

  /* cp_whip — انتقال خطف أفقي: شرائط سريعة تغطي الشاشة عند منتصف المدة (القص تحتها) */
  function cp_whip(t) {
    const d = O.dur, k = t / d, a = Math.sin(Math.PI * cl(k)), R = rng(O.seed || 21), dir = O.dir === 'r' ? 1 : -1;
    X.fillStyle = `rgba(20,20,20,${cl(a * 1.5)})`; X.fillRect(0, 0, W, H);
    for (let i = 0; i < 38; i++) { const y = R() * H, h = 10 + R() * 90, len = W * (.5 + R() * 1.2), sp = 2.2 + R() * 2.5, x = ((R() * 2 - .5) * W + dir * k * sp * W * 1.6), c = i % 5 === 0 ? TH.acc : i % 3 === 0 ? TH.cream : '#3A3632';
      const g = X.createLinearGradient(x, 0, x + len, 0); g.addColorStop(0, hexA(c.length === 7 ? c : '#3A3632', 0)); g.addColorStop(.5, hexA(c, a * (i % 5 === 0 ? .95 : .6))); g.addColorStop(1, hexA(c, 0)); X.fillStyle = g; X.fillRect(x, y, len, h); }
  }

  /* cp_glitch — انتقال خلل: شرائح ملونة مزاحة ووميض لحظة القص */
  function cp_glitch(t) {
    const d = O.dur, a = Math.sin(Math.PI * cl(t / d)), R = rng(Math.floor(t * 30) * 7 + 3);
    X.fillStyle = `rgba(20,20,20,${a * .75})`; X.fillRect(0, 0, W, H);
    for (let i = 0; i < 22; i++) { const y = R() * H, h = 8 + R() * 120, x = (R() - .5) * 300, c = ['#D97757', '#F1ECE1', '#39C5CF', '#141414'][Math.floor(R() * 4)]; X.fillStyle = hexA(c, (.25 + R() * .6) * a); X.fillRect(x, y, W, h); }
    X.globalCompositeOperation = 'lighter'; X.fillStyle = hexA(TH.acc, .25 * a); X.fillRect(0, 0, W, H); X.globalCompositeOperation = 'source-over';
  }

  /* cp_folder — رسمة توضيحية: مجلد يسقط فيه الملفين (images: [صورة، موجة])، ثم يكبر المجلد ويفتح على اللقطة اللي تحته
     drops: [وقت1، وقت2] · title: وقت ظهور العنوان · open: وقت الفتح */
  function cp_folder(t) {
    const d = O.dur, op = O.open ?? d - .5, z = ei(prog(t, op, d - op)), a = 1 - eio(prog(t, op + (d - op) * .35, (d - op) * .65)), im = ST.ims || [], dr = O.drops || [1.3, 2.2];
    bgFill(a, .6); if (a <= 0) return;
    const cx = W / 2 + 40, cy = 1180, fw = 600, fh = 400;
    const bump = dr.reduce((s, x) => s + Math.sin(Math.PI * cl(prog(t, x + .32, .22))) * 22, 0);
    X.save(); X.globalAlpha = a; X.translate(cx, cy); X.scale(1 + z * 7, 1 + z * 7); X.translate(0, bump);
    X.save(); X.globalAlpha *= eo(prog(t, 0, .35)); X.translate(0, (1 - back(prog(t, 0, .5))) * 200);
    X.fillStyle = '#8E4A35'; rr(-fw / 2, -fh / 2 - 50, 240, 90, 22); X.fill(); rr(-fw / 2, -fh / 2, fw, fh, 30); X.fill();               // ظهر المجلد
    dr.forEach((x, i) => { const k = prog(t, x, .34); if (k <= 0) return; const e = k < 1 ? k * k : 1, y = lerp(-1250, -90 + i * 10, e), xx = i ? 120 : -120, r = (i ? .09 : -.08) + (1 - e) * (i ? .5 : -.5);
      X.save(); X.translate(xx, y); X.rotate(r); X.shadowColor = 'rgba(0,0,0,.5)'; X.shadowBlur = 30; X.fillStyle = '#211F1D'; rr(-125, -160, 250, 320, 22); X.fill(); X.shadowBlur = 0; X.strokeStyle = hexA(TH.cream, .35); X.lineWidth = 3; X.stroke();
      X.save(); rr(-110, -145, 220, 220, 14); X.clip(); if (i === 0) cover(im[0], -110, -145, 220, 220, .12); else { X.fillStyle = '#161514'; X.fillRect(-110, -145, 220, 220); if (im[1] && im[1].width) X.drawImage(im[1], -105, -85, 210, 100); } X.restore();
      txt(i ? 'صوت' : 'صورة', 0, 115, { size: 40, color: TH.cream }); X.restore(); });
    const g = X.createLinearGradient(0, -fh / 2 + 70, 0, fh / 2); g.addColorStop(0, '#E58A69'); g.addColorStop(1, TH.acc); X.fillStyle = g; X.shadowColor = 'rgba(0,0,0,.45)'; X.shadowBlur = 40;
    X.beginPath(); X.roundRect(-fw / 2 - 26, -fh / 2 + 80, fw + 52, fh - 60, 30); X.fill(); X.shadowBlur = 0;                                  // واجهة المجلد
    X.restore(); X.restore();
    const kt = back(prog(t, O.title ?? 2.6, .45), 1.3) * (1 - prog(t, op, .25)); if (kt > 0) { X.save(); X.globalAlpha = cl(kt) * a; txt(O.text || 'مجلد واحد', W / 2 + 40, 560, { size: 130 * (.7 + .3 * kt), color: TH.cream, shadow: hexA(TH.acc, .5), blur: 50 });
      X.fillStyle = TH.acc; const uw = 420 * eo(prog(t, (O.title ?? 2.6) + .2, .4)); rr(W / 2 + 40 - uw / 2, 650, uw, 10, 5); X.fill(); X.restore(); }
    const kh = eo(prog(t, .25, .4)) * (1 - prog(t, (O.title ?? 2.6) - .15, .2)); if (kh > 0) txt(O.head || 'الصورة + ملف الصوت', W / 2 + 40, 520, { size: 64, color: TH.beige, alpha: kh });
  }

  /* cp_steps — شريط خطوات جانبي 1-2-3 (يسار): marks = وقت إضاءة كل خطوة، labels = اسمها */
  function cp_steps(t) {
    const d = O.dur, mk = O.marks || [0, 5, 10], lb = O.labels || [], k = eo(prog(t, 0, .5)), q = ei(prog(t, d - .35, .35)), x = 84 - (1 - k) * 220 - q * 220, y0 = (O.y ?? .2) * H, gap = 128;
    let cur = -1; mk.forEach((m, i) => { if (t >= m) cur = i; });
    X.save(); X.fillStyle = 'rgba(20,20,20,.78)'; X.shadowColor = 'rgba(0,0,0,.5)'; X.shadowBlur = 30; rr(x - 58, y0 - 70, 116, gap * (mk.length - 1) + 140, 58); X.fill(); X.shadowBlur = 0; X.strokeStyle = hexA(TH.cream, .16); X.lineWidth = 2; X.stroke();
    X.strokeStyle = hexA(TH.cream, .22); X.lineWidth = 4; X.beginPath(); X.moveTo(x, y0); X.lineTo(x, y0 + gap * (mk.length - 1)); X.stroke();
    mk.forEach((m, i) => { const y = y0 + i * gap, on = i === cur, done = i < cur, kk = on ? back(prog(t, m, .4), 2) : 1, r = on ? 40 * kk : 30;
      X.save(); if (on) { X.shadowColor = TH.acc; X.shadowBlur = 36; } X.fillStyle = on ? TH.acc : done ? '#3A2A24' : '#262422'; X.beginPath(); X.arc(x, y, r, 0, P2); X.fill(); X.shadowBlur = 0; X.strokeStyle = on ? '#FFFFFF' : done ? TH.acc : hexA(TH.cream, .3); X.lineWidth = on ? 4 : 3; X.stroke(); X.restore();
      if (done) check(x, y, 26, 1, TH.acc); else txt(String(i + 1), x, y + 3, { f: 'I', w: 800, size: on ? 44 : 32, color: on ? '#FFFFFF' : hexA(TH.cream, .6), dir: 'ltr' });
      if (on && lb[i]) { const ka = eo(prog(t, m + .1, .4)) * (1 - prog(t, m + (O.labelHold ?? 2.6), .4)); if (ka > 0) { const s = lb[i], tw = measureT(s, 'T', 46) + 56; X.save(); X.globalAlpha = ka; X.fillStyle = TH.acc; rr(x + 62 - (1 - ka) * 30, y - 44, tw, 88, 20); X.fill(); txt(s, x + 62 + tw / 2 - (1 - ka) * 30, y + 3, { size: 46, color: '#FFFFFF' }); X.restore(); } } });
    X.restore();
  }

  /* cp_type — بطاقة كتابة الأمر حرف حرف على توقيت النطق: words [{w,s,e,hl}] (أوقات نسبية للعنصر) */
  function cp_type(t) {
    const d = O.dur, k = back(prog(t, 0, .5), 1.2), q = ei(prog(t, d - .35, .35)), a = cl(prog(t, 0, .2)) * (1 - q), ws = O.words || [], size = O.size || 60, maxW = 860, sp = size * .3, lh = size * 1.55;
    X.font = font('C', size, 700); X.direction = 'rtl';
    if (!ST.lines) { const L = [[]]; let cw = 0; ws.forEach(w => { const m = X.measureText(w.w).width; if (cw + m > maxW && L[L.length - 1].length) { L.push([]); cw = 0; } L[L.length - 1].push({ ...w, m }); cw += m + sp; }); ST.lines = L; }
    const L = ST.lines, w = 960, h = 190 + L.length * lh, cx = W / 2, cy = (O.y ?? .6) * H, x0 = cx - w / 2, y0 = cy - h / 2;
    X.save(); X.translate(cx, cy); X.scale(.85 + .15 * k, .85 + .15 * k); X.translate(-cx, -cy); X.globalAlpha = a; panel(x0, y0, w, h, 34);
    txt(O.head || 'اكتب له:', x0 + w - 46, y0 + 62, { size: 50, color: TH.acc, align: 'right' });
    for (let i = 0; i < 3; i++) { X.fillStyle = hexA(TH.cream, .28); X.beginPath(); X.arc(x0 + 52 + i * 34, y0 + 60, 10, 0, P2); X.fill(); }
    X.strokeStyle = hexA(TH.cream, .12); X.lineWidth = 2; X.beginPath(); X.moveTo(x0 + 30, y0 + 112); X.lineTo(x0 + w - 30, y0 + 112); X.stroke();
    let curX = x0 + w - 50, curY = y0 + 170, stop = false;
    L.forEach((ln, li) => { let x = x0 + w - 50; const y = y0 + 170 + li * lh; ln.forEach(wd => { if (stop) return; const kk = prog(t, wd.s, Math.max(.1, (wd.e - wd.s) * .85)); if (kk <= 0) { stop = true; return; }
      const s = kk >= 1 ? wd.w : typeSub(wd.w, kk); X.font = font('C', size, 700); X.direction = 'rtl'; X.textAlign = 'right'; X.textBaseline = 'middle'; const lit = wd.hl && t >= wd.s;
      if (lit) { const pk = Math.sin(Math.PI * cl(prog(t, wd.s, .5))); X.shadowColor = TH.acc; X.shadowBlur = 26 * pk; } X.fillStyle = lit ? TH.acc : TH.cream; X.fillText(s, x, y); X.shadowBlur = 0;
      const mw = kk >= 1 ? wd.m : X.measureText(s).width; curX = x - mw - 8; curY = y; x -= wd.m + sp; }); });
    if (Math.floor(t * 3) % 2 === 0 || !stop) { X.fillStyle = TH.acc; X.fillRect(curX - 6, curY - size * .5, 6, size); }
    if (O.foot) txt(O.foot, cx, y0 + h + 44, { f: 'C', w: 600, size: 30, color: TH.beige, alpha: .85, shadow: 'rgba(0,0,0,.9)', blur: 14 });
    X.restore();
  }

  /* cp_timer — عداد الوقت الفعلي للتسجيل المسرّع (segs: [[t0,t1,src0,src1]...]) + قائمة خطوات تأخذ ✓ (items: [[اسم، وقت]...]) */
  function cp_timer(t) {
    const d = O.dur, k = eo(prog(t, 0, .4)), q = ei(prog(t, d - .3, .3)), a = k * (1 - q), sg = O.segs || [[0, d, 0, d]];
    let s = sg[sg.length - 1][3]; for (const g of sg) if (t < g[1]) { s = lerp(g[2], g[3], cl((t - g[0]) / (g[1] - g[0]))); break; }
    const mm = String(Math.floor(s / 60)).padStart(2, '0'), ss = String(Math.floor(s % 60)).padStart(2, '0'), w = 400, h = 150, x = W - 50 - w + (1 - k) * 80, y = (O.y ?? .115) * H;
    X.save(); X.globalAlpha = a; X.fillStyle = 'rgba(20,20,20,.9)'; X.shadowColor = 'rgba(0,0,0,.5)'; X.shadowBlur = 30; rr(x, y, w, h, 36); X.fill(); X.shadowBlur = 0; X.strokeStyle = TH.acc; X.lineWidth = 3; X.stroke();
    X.fillStyle = hexA('#E5534B', .5 + .5 * Math.abs(Math.sin(t * 5))); X.beginPath(); X.arc(x + 46, y + 52, 13, 0, P2); X.fill();
    txt(mm + ':' + ss, x + 74, y + 56, { f: 'I', w: 800, size: 72, color: '#FFFFFF', dir: 'ltr', align: 'left' });
    txt(O.label || 'الوقت الفعلي', x + w - 30, y + 118, { f: 'C', w: 700, size: 28, color: TH.beige, align: 'right' });
    txt(O.speed || '', x + 30, y + 118, { f: 'I', w: 800, size: 28, color: TH.acc, dir: 'ltr', align: 'left' }); X.restore();
    (O.items || []).forEach((it, i) => { const ki = eo(prog(t, .35 + i * .15, .4)), y = (O.listY ?? .655) * H + i * 88, done = t >= it[1], kd = done ? back(prog(t, it[1], .4), 2.2) : 0, tw = measureT(it[0], 'C', 38) + 130, xr = W - 50 + (1 - ki) * 80;
      X.save(); X.globalAlpha = ki * (1 - q); X.fillStyle = done ? 'rgba(46,30,24,.94)' : 'rgba(20,20,20,.86)'; rr(xr - tw, y - 36, tw, 72, 36); X.fill(); X.strokeStyle = done ? TH.acc : hexA(TH.cream, .2); X.lineWidth = 2.5; X.stroke();
      X.fillStyle = done ? TH.acc : '#2E2B28'; X.beginPath(); X.arc(xr - 40, y, 24 * (done ? kd : 1), 0, P2); X.fill(); if (done) check(xr - 40, y, 22, kd);
      txt(it[0], xr - 82, y + 2, { f: 'C', w: 700, size: 38, color: done ? '#FFFFFF' : TH.beige, align: 'right' }); X.restore(); });
  }

  /* cp_pricing — لقطة حقيقية من صفحة رسمية (images: [رأس الجدول، الصفوف]) + تحديد بالقلم حول صف (row: [y,h] بكسل داخل صورة الصفوف) + زوم */
  function cp_pricing(t) {
    const d = O.dur, a = 1, im = ST.ims || [], k = eo(prog(t, 0, .6)); bgFill(a, .3); if (!im[0] || !im[1]) return;
    const bw = 1010, s = bw / im[0].width, hh = im[0].height * s, rh = im[1].height * s, x = (W - bw) / 2, y = (O.y ?? .125) * H + (1 - k) * 60, row = O.row || [0, 100], ry = y + hh + row[0] * s, rhh = row[1] * s;
    const z = 1 + .07 * eio(prog(t, O.pen ?? 1.1, 1.6));
    X.save(); X.globalAlpha = a; X.translate(W / 2, ry + rhh / 2); X.scale(z, z); X.translate(-W / 2, -(ry + rhh / 2));
    X.shadowColor = 'rgba(0,0,0,.6)'; X.shadowBlur = 60; X.fillStyle = '#141413'; rr(x - 14, y - 14, bw + 28, hh + rh + 28, 30); X.fill(); X.shadowBlur = 0; X.strokeStyle = hexA(TH.cream, .22); X.lineWidth = 2; X.stroke();
    X.save(); rr(x, y, bw, hh + rh, 20); X.clip(); X.drawImage(im[0], x, y, bw, hh); X.drawImage(im[1], x, y + hh, bw, rh);
    const dm = .55 * eo(prog(t, (O.pen ?? 1.1) + .3, .5)); X.fillStyle = `rgba(20,20,19,${dm})`; X.fillRect(x, y + hh, bw, row[0] * s - 6); X.fillRect(x, ry + rhh + 6, bw, rh); X.restore();
    const pk = eio(prog(t, O.pen ?? 1.1, .6)); if (pk > 0) { const px = x + 6, pw = bw - 12, py = ry - 4, ph = rhh + 8, L = 2 * (pw + ph); X.save(); X.strokeStyle = TH.acc; X.lineCap = 'round'; X.shadowColor = TH.acc; X.shadowBlur = 22;
      for (const [o, lw, r] of [[0, 8, 0], [5, 4, .006]]) { X.save(); X.translate(px + pw / 2, py + ph / 2); X.rotate(r - .004); X.lineWidth = lw; X.setLineDash([L * pk, L * 2]); rr(-pw / 2 - o, -ph / 2 - o, pw + o * 2, ph + o * 2, ph * .45); X.stroke(); X.restore(); } X.restore(); }
    X.restore();
    const ku = eo(prog(t, .3, .4)) * a; txt(O.url || '', W / 2, y - 62, { f: 'I', w: 700, size: 40, color: TH.beige, dir: 'ltr', alpha: ku });
    if (O.tag) { const kt = back(prog(t, O.tagAt ?? 3.2, .45), 1.6); if (kt > 0) { X.save(); X.globalAlpha = a * cl(kt * 2); chip(O.tag, W / 2, (O.tagY ?? .71) * H, 84, { k: kt, line: '#FFFFFF' }); X.restore(); } }
  }

  /* cp_ask — الفيديو الناتج صغير بالزاوية (مركّب بالقاعدة عند rect) + سؤال كبير كلمة كلمة: lines [[نص، وقت]...] */
  function cp_ask(t) {
    const r = O.rect || [70, 250, 420, 747], a = cl(prog(t, 0, .2));
    X.save(); X.globalAlpha = a; X.fillStyle = TH.bg; const p = new Path2D(); p.rect(0, 0, W, H); p.roundRect(r[0], r[1], r[2], r[3], 34); X.fill(p, 'evenodd');
    const g = X.createRadialGradient(W * .7, H * .32, 0, W * .7, H * .32, H * .5); g.addColorStop(0, hexA(TH.acc, .2)); g.addColorStop(1, hexA(TH.acc, 0)); X.fillStyle = g; X.fill(p, 'evenodd');
    X.strokeStyle = TH.acc; X.lineWidth = 6; X.shadowColor = TH.acc; X.shadowBlur = 30; rr(r[0], r[1], r[2], r[3], 34); X.stroke(); X.restore();
    (O.lines || []).forEach((l, i) => { const k = back(prog(t, l[1], .4), 1.8); if (k <= 0) return; X.save(); X.globalAlpha = cl(k * 2); txt(l[0], W - 60, 400 + i * 150 + (1 - k) * 40, { size: 104, align: 'right', color: l[2] ? TH.acc : TH.cream, shadow: 'rgba(0,0,0,.5)' }); X.restore(); });
    if (O.top) { const k = eo(prog(t, .15, .4)); txt(O.top, W / 2, r[1] + r[3] + 130 + (1 - k) * 30, { size: 78, color: TH.cream, alpha: k * (1 - prog(t, O.topOut ?? 9, .3)) }); }
    if (O.chip) { const k = back(prog(t, O.chipAt ?? 1.3, .45), 1.6); if (k > 0) { X.save(); X.globalAlpha = cl(k * 2); const cy = r[1] + r[3] + 290, w = chip(O.chip, W / 2 - 40, cy, 60, { k, line: '#FFFFFF' });
      X.translate(W / 2 - 40 + w / 2 + 70, cy - 6); X.scale(k, k); X.fillStyle = TH.cream; rr(-48, -40, 96, 70, 22); X.fill(); X.beginPath(); X.moveTo(-20, 28); X.lineTo(-30, 52); X.lineTo(4, 28); X.fill(); X.fillStyle = TH.acc; for (const dx of [-22, 0, 22]) { X.beginPath(); X.arc(dx, -5, 7, 0, P2); X.fill(); } X.restore(); } }
  }

  /* cp_follow — بطاقة المتابعة: تكبر من مستطيل الزاوية (from) لملء الشاشة، صورة حقيقية دائرية (images[0]، face: [sx,sy,s])، الاسم، الدعوة، الحساب، زر ينضغط عند press */
  function cp_follow(t) {
    const f = O.from || [70, 250, 420, 747], e = eio(prog(t, 0, .5)), im = (ST.ims || [])[0], pr = O.press ?? 1.2;
    X.save(); rr(lerp(f[0], 0, e), lerp(f[1], 0, e), lerp(f[2], W, e), lerp(f[3], H, e), lerp(34, 0, e)); X.clip();
    X.fillStyle = TH.bg; X.fillRect(0, 0, W, H); const gl = X.createRadialGradient(W / 2, 640, 0, W / 2, 640, 1000); gl.addColorStop(0, hexA(TH.acc, .3)); gl.addColorStop(.6, hexA(TH.acc, .05)); gl.addColorStop(1, hexA(TH.acc, 0)); X.fillStyle = gl; X.fillRect(0, 0, W, H);
    const sw = prog(t, .3, 1.4); if (sw > 0 && sw < 1) { X.save(); X.globalCompositeOperation = 'lighter'; X.translate(lerp(-400, W + 400, eio(sw)), 0); X.rotate(.35); const g = X.createLinearGradient(-160, 0, 160, 0); g.addColorStop(0, 'rgba(255,220,190,0)'); g.addColorStop(.5, 'rgba(255,220,190,.16)'); g.addColorStop(1, 'rgba(255,220,190,0)'); X.fillStyle = g; X.fillRect(-160, -H, 320, H * 3); X.restore(); }
    const bar = 150 * eo(prog(t, .2, .6)); X.fillStyle = '#0B0B0B'; X.fillRect(0, 0, W, bar); X.fillRect(0, H - bar, W, bar);
    const kp = back(prog(t, .3, .6), 1.4), cx = W / 2, cy = 620, R = 215;
    if (kp > 0) { X.save(); X.translate(cx, cy); X.scale(kp, kp);
      X.strokeStyle = hexA(TH.cream, .14); X.lineWidth = 3; X.beginPath(); X.arc(0, 0, R + 34, 0, P2); X.stroke();
      const an = -Math.PI / 2 + eio(prog(t, .5, 1.3)) * P2; X.strokeStyle = TH.acc; X.lineWidth = 9; X.lineCap = 'round'; X.shadowColor = TH.acc; X.shadowBlur = 34; X.beginPath(); X.arc(0, 0, R + 34, -Math.PI / 2, an); X.stroke();
      X.fillStyle = '#FFE9DC'; X.beginPath(); X.arc(Math.cos(an) * (R + 34), Math.sin(an) * (R + 34), 10, 0, P2); X.fill(); X.shadowBlur = 0;
      X.save(); X.beginPath(); X.arc(0, 0, R, 0, P2); X.clip(); const fc = O.face || [0, 0, im ? im.width : 1]; if (im && im.width) { const zz = 1.08 - .08 * eo(prog(t, .3, 2.5)); X.scale(zz, zz); X.drawImage(im, fc[0], fc[1], fc[2], fc[2], -R, -R, R * 2, R * 2); } X.restore(); X.restore(); }
    const kn = eo(prog(t, .7, .6)); if (kn > 0) { X.save(); X.beginPath(); X.rect(0, 900, W, 190); X.clip(); txt(O.person || '', cx, 995 + (1 - kn) * 190, { size: 136, color: TH.cream, shadow: hexA(TH.acc, .45), blur: 50 }); X.restore(); }
    const ks = eo(prog(t, 1.0, .5)); if (ks > 0) { txt(O.sub || '', cx, 1135 + (1 - ks) * 24, { size: 60, color: TH.acc, alpha: ks }); if (O.handle) txt(O.handle, cx, 1228, { f: 'I', w: 700, size: 44, color: TH.beige, dir: 'ltr', alpha: ks * .9 }); }
    const kb = back(prog(t, 1.2, .5), 1.6); if (kb > 0) { const dn = Math.sin(Math.PI * cl(prog(t, pr, .28))), done = t >= pr + .14, s = (O.btn || '+ متابعة'), bw = 470, bh = 130, by = 1400, sc = kb * (1 - .1 * dn);
      const rp = prog(t, pr + .1, .7); if (rp > 0 && rp < 1) { X.strokeStyle = hexA(TH.acc, 1 - rp); X.lineWidth = 6; rr(cx - bw / 2 - rp * 90, by - bh / 2 - rp * 90, bw + rp * 180, bh + rp * 180, 999); X.stroke(); }
      X.save(); X.translate(cx, by); X.scale(sc, sc); X.shadowColor = hexA(TH.acc, .6); X.shadowBlur = 50; X.fillStyle = done ? TH.cream : TH.acc; rr(-bw / 2, -bh / 2, bw, bh, bh / 2); X.fill(); X.shadowBlur = 0; X.strokeStyle = '#FFFFFF'; X.lineWidth = 5; X.stroke();
      if (done) { check(150, 0, 34, back(prog(t, pr + .14, .3), 2), TH.acc); txt(O.btnDone || 'تمت المتابعة', -30, 5, { size: 58, color: TH.bg }); }
      else { txt('+', 150, 2, { f: 'I', w: 800, size: 76, color: '#FFFFFF', dir: 'ltr' }); txt('متابعة', -30, 5, { size: 66, color: '#FFFFFF' }); } X.restore();
      const kc = O.cursor ? prog(t, pr - .45, .45) : 0; if (kc > 0 && t < pr + .6) { const px = lerp(cx + 330, cx + 120, eo(kc)), py = lerp(by + 300, by + 40, eo(kc)) + dn * 10; X.save(); X.globalAlpha = 1 - prog(t, pr + .3, .3); X.translate(px, py); X.fillStyle = '#FFFFFF'; X.strokeStyle = '#141414'; X.lineWidth = 5; X.lineJoin = 'round'; X.beginPath(); X.moveTo(0, 0); X.lineTo(0, 78); X.lineTo(20, 60); X.lineTo(36, 96); X.lineTo(52, 88); X.lineTo(36, 54); X.lineTo(62, 54); X.closePath(); X.stroke(); X.fill(); X.restore(); } }
    X.restore();
  }

  /* cp_veil — تعتيم خفيف فوق لقطة شاشة مزدحمة عشان العناصر والكابشن تنقرأ: a (كامل الإطار) · b (الثلث السفلي) */
  function cp_veil(t) {
    const d = O.dur, a = cl(prog(t, 0, .3)) * (1 - prog(t, d - .2, .2)), v = O.a ?? .4, b = O.b ?? .6;
    X.fillStyle = `rgba(20,20,20,${v * a})`; X.fillRect(0, 0, W, H);
    const g = X.createLinearGradient(0, H * .62, 0, H); g.addColorStop(0, 'rgba(20,20,20,0)'); g.addColorStop(.35, `rgba(20,20,20,${b * a})`); g.addColorStop(1, `rgba(20,20,20,${b * a})`); X.fillStyle = g; X.fillRect(0, H * .62, W, H * .38);
  }

  Object.assign(TYPES, { cp_veil, cp_phone, cp_rewind, cp_files, cp_ba, cp_whip, cp_glitch, cp_folder, cp_steps, cp_type, cp_timer, cp_pricing, cp_ask, cp_follow });
  Object.assign(SETUPS, { cp_files: cpIms, cp_ba: cpIms, cp_folder: cpIms, cp_pricing: cpIms, cp_follow: cpIms });
})();
