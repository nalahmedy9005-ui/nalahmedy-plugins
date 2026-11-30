// film.js — «أخطاء الفيديو بالذكاء الاصطناعي» — one continuous 3D film set, no cuts.
// Grammar of the film: every mistake opens with a clapperboard; every fix is a pill that flies into the prompt bar
// and the set obeys it (camera moves, light turns gold, clutter vanishes). The spec chips become the CTA template.
import { PAL, buildSet, setLights, setCam, orbitPose, lerp3, project, steam } from './set.js';

const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), lerp = (a, b, k) => a + (b - a) * k;
const OFF = {};
function off(name, X) {                       // device-size offscreen layer with the same design transform
  const c = X.canvas; let o = OFF[name];
  if (!o || o.c.width !== c.width || o.c.height !== c.height) { const cc = document.createElement('canvas'); cc.width = c.width; cc.height = c.height; o = OFF[name] = { c: cc, Y: cc.getContext('2d') }; }
  o.Y.setTransform(1, 0, 0, 1, 0, 0); o.Y.clearRect(0, 0, c.width, c.height); o.Y.setTransform(X.getTransform());
  o.Y.imageSmoothingEnabled = true; o.Y.imageSmoothingQuality = 'high'; return o;
}
let SMALL = null;
const rr = (Y, x, y, w, h, r) => { Y.beginPath(); Y.roundRect(x, y, w, h, r); };
const shd = (Y, b, oy, a) => { Y.shadowColor = `rgba(0,0,0,${a})`; Y.shadowBlur = b; Y.shadowOffsetY = oy; };
const noShd = Y => { Y.shadowColor = 'transparent'; Y.shadowBlur = 0; Y.shadowOffsetY = 0; };

/* ── vector icons (centered, ~40px) ───────────────────────────── */
function icon(Y, k, x, y, s, c) {
  Y.save(); Y.translate(x, y); Y.scale(s / 40, s / 40); Y.strokeStyle = c; Y.fillStyle = c; Y.lineWidth = 3.6; Y.lineCap = 'round'; Y.lineJoin = 'round'; Y.beginPath();
  if (k === 'cam') { Y.roundRect(-18, -11, 26, 22, 4); Y.moveTo(8, -4); Y.lineTo(19, -10); Y.lineTo(19, 10); Y.lineTo(8, 4); Y.stroke(); }
  else if (k === 'move') { Y.arc(0, 0, 15, -2.6, 1.9); Y.stroke(); Y.beginPath(); const a = 1.9, px = 15 * Math.cos(a), py = 15 * Math.sin(a); Y.moveTo(px - 8, py - 1); Y.lineTo(px, py); Y.lineTo(px + 1, py - 9); Y.stroke(); }
  else if (k === 'light') { Y.arc(0, 0, 8, 0, 6.283); Y.stroke(); for (let i = 0; i < 8; i++) { const a = i * .785; Y.moveTo(Math.cos(a) * 13, Math.sin(a) * 13); Y.lineTo(Math.cos(a) * 18, Math.sin(a) * 18); } Y.stroke(); }
  else if (k === 'idea') { Y.arc(0, 0, 16, 0, 6.283); Y.moveTo(9, 0); Y.arc(0, 0, 9, 0, 6.283); Y.stroke(); Y.beginPath(); Y.arc(0, 0, 3.4, 0, 6.283); Y.fill(); }
  else if (k === 'check') { Y.lineWidth = 4.6; Y.moveTo(-10, 0); Y.lineTo(-3, 8); Y.lineTo(11, -8); Y.stroke(); }
  else if (k === 'heart') { Y.moveTo(0, 14); Y.bezierCurveTo(-26, -2, -14, -22, 0, -8); Y.bezierCurveTo(14, -22, 26, -2, 0, 14); Y.closePath(); Y.stroke(); }
  else if (k === 'comment') { Y.roundRect(-18, -15, 36, 26, 10); Y.moveTo(-6, 11); Y.lineTo(-12, 19); Y.lineTo(2, 11); Y.stroke(); }
  else if (k === 'save' || k === 'saveF') { Y.moveTo(-12, -17); Y.lineTo(12, -17); Y.lineTo(12, 18); Y.lineTo(0, 9); Y.lineTo(-12, 18); Y.closePath(); k === 'saveF' ? Y.fill() : Y.stroke(); }
  else if (k === 'share') { Y.moveTo(-16, 2); Y.lineTo(17, -15); Y.lineTo(8, 17); Y.lineTo(1, 4); Y.closePath(); Y.stroke(); }
  else if (k === 'send') { Y.moveTo(14, 0); Y.lineTo(-12, -13); Y.lineTo(-7, 0); Y.lineTo(-12, 13); Y.closePath(); Y.fill(); }
  else if (k === 'plane') { Y.moveTo(18, -16); Y.lineTo(-18, -2); Y.lineTo(-4, 3); Y.lineTo(2, 17); Y.closePath(); Y.stroke(); Y.beginPath(); Y.moveTo(-4, 3); Y.lineTo(18, -16); Y.stroke(); }
  else if (k === 'warn') { Y.moveTo(0, -17); Y.lineTo(17, 14); Y.lineTo(-17, 14); Y.closePath(); Y.stroke(); Y.beginPath(); Y.moveTo(0, -5); Y.lineTo(0, 4); Y.stroke(); Y.beginPath(); Y.arc(0, 9.5, 1.6, 0, 6.283); Y.fill(); }
  Y.restore();
}

export default null;
MOTION.scene({
  id: 'film',
  async setup(ctx) { this.S = buildSet(ctx); },

  anchors(ctx) {
    const w = (l, i) => ctx.wordTime(l, i), ls = l => ctx.lineSpan(l);
    const A = {
      h2s: ls('h2').s, tool: w('h2', 2).s, a1s: ls('a1').s, clap1: w('a1', 1).s,
      a2s: ls('a2').s, pA1: w('a2', 1).s, pA2: w('a2', 2).s, sendA: w('a2', 3).s,
      a3s: ls('a3').s, camK: w('a3', 4).s, movK: w('a3', 5).s,
      b1s: ls('b1').s, clap2: w('b1', 1).s, b2s: ls('b2').s, b2l: w('b2', 2).s,
      b3s: ls('b3').s, l1: w('b3', 1).s, l2: w('b3', 2).s, l3: w('b3', 3).s, diff: w('b3', 4).s,
      c1s: ls('c1').s, clap3: w('c1', 1).s, c2s: ls('c2').s, ten: w('c2', 1).s,
      c3s: ls('c3').s, one2: w('c3', 1).s, idea: w('c3', 2).s,
      k1s: ls('k1').s, save: w('k1', 0).s, write: w('k1', 2).s, vidw: w('k1', 3).s,
      k2s: ls('k2').s, tmpl: w('k2', 2).s, end: ctx.timeline ? ctx.timeline.duration : 28.8,
    };
    A.in1 = A.a1s - .14; A.in2 = A.b1s - .14; A.in3 = A.c1s - .14;
    A.flyA = A.sendA + .12; A.landA = A.flyA + .38;
    A.flyB = A.l3 + .42; A.landB = A.flyB + .36;
    A.spawn = i => A.c2s + .02 + i * .052;
    A.land = i => A.spawn(i) + .3;
    A.cta = A.k1s - .12;
    return A;
  },

  /* ── camera / light state for time t ───────────────────────────── */
  state(t, ctx, A) {
    const at = ctx.at, FRONT = { pos: [0, 1.5, 7.8 - .5 * at(t, 0, 2.5, 'sineOut')], tgt: [0, .95, 0] };
    const REVEAL = { pos: [-1.6, 3.5, 14.2], tgt: [1.25, 1.05, .55] };
    const o = { pose: FRONT, roll: 0, flat: 1, gold: 0, warm: 0, steam: 0, cheap: 0, wobble: 0, tool: true, clutter: false };
    if (t < A.clap1) {                                    // hook: cheap AI frame → reveal the tool
      const r = at(t, A.h2s, A.h2s + 1.15, 'expoInOut'), px = 1 - at(t, A.h2s - .05, A.h2s + .35, 'cubicOut');
      o.pose = { pos: lerp3(FRONT.pos, REVEAL.pos, r), tgt: lerp3(FRONT.tgt, REVEAL.tgt, r) };
      o.cheap = px; o.wobble = px; o.flat = lerp(.9, 0, 1 - px);
      o.steam = .6 * (1 - px);
    } else if (t < A.clap2) {                             // mistake 1: plain static → close + orbit
      const PLAIN = { pos: [0, 1.55, 8.4], tgt: [0, .95, 0] };
      const kc = at(t, A.camK - .05, A.camK + .75, 'expoInOut'), km = at(t, A.movK, A.movK + .9, 'sineIn');
      const az = -.5 + .26 * Math.max(0, t - A.movK) * km, el = .1 + .03 * km, d = 7.4 - .35 * km;
      const CLOSE = orbitPose(az, el, d, [0, 1.12, 0]);
      o.pose = { pos: lerp3(PLAIN.pos, CLOSE.pos, kc), tgt: lerp3(PLAIN.tgt, CLOSE.tgt, kc) };
      o.flat = lerp(.6, 0, kc); o.warm = at(t, A.movK, A.movK + .6); o.steam = kc; o.tool = false;
    } else if (t < A.clap3) {                             // mistake 2: unlit → golden → split
      const d = 7.7 - .6 * at(t, A.l1, A.diff + .6, 'sineInOut');
      o.pose = orbitPose(.55 - .03 * (t - A.clap2), .2, d, [0, .95, 0]);
      const g1 = at(t, A.l1 - .05, A.l1 + .35), g2 = at(t, A.l2 - .05, A.l2 + .4), g3 = at(t, A.l3 - .05, A.l3 + .45);
      o.flat = 1 - g1; o.gold = .35 * g1 + .45 * g2 + .2 * g3; o.warm = g3; o.steam = g3; o.tool = false;
      o.goldWarmth = g2;
    } else if (t < A.c3s) {                               // mistake 3: wide + 10 objects
      o.pose = { pos: [0, 2.55, 10.6], tgt: [0, 1.0, .35] }; o.flat = .15; o.gold = 0; o.steam = 0; o.clutter = true; o.tool = false;
      let sh = 0; for (let i = 0; i < 10; i++) { const dt = t - A.land(i); if (dt > 0) sh += .05 * Math.exp(-dt * 9); }
      sh += .012 * at(t, A.ten, A.ten + .4);
      o.pose.pos = [o.pose.pos[0] + sh * ctx.noise1(t * 22, 1), o.pose.pos[1] + sh * ctx.noise1(t * 22, 2), o.pose.pos[2]];
      o.roll = sh * .6 * ctx.noise1(t * 18, 3);
    } else {                                              // one shot, one idea → hero (also inside the phone)
      o.pose = orbitPose(-.32 + .045 * (t - A.c3s), .16, 9.3 - .4 * at(t, A.c3s, A.k1s, 'sineInOut'), [0, 1.0, 0]);
      o.flat = 0; o.gold = 1; o.warm = 1; o.steam = 1; o.tool = false; o.goldWarmth = 1;
    }
    return o;
  },

  /* ── 3D world into Y ───────────────────────────────────────────── */
  world(Y, t, ctx, A, o) {
    const S = this.S;
    setLights(S, o); setCam(S, o.pose, o.roll || 0);
    S.gold.color.set(o.goldWarmth != null ? (o.goldWarmth > .5 ? '#FFC27A' : '#FFE6C9') : '#FFC27A');
    S.world.visible = true; S.clap.visible = false; S.tool.visible = o.tool;
    S.clutter.forEach((c, i) => {
      const s0 = A.spawn(i), k = cl((t - s0) / .3); c.m.visible = o.clutter && t >= s0;
      if (!c.m.visible) return;
      const dl = Math.max(0, t - A.land(i)), hop = .09 * Math.exp(-dl * 9) * Math.abs(Math.sin(dl * 16));
      c.m.position.set(c.rest[0], lerp(c.rest[1] + 5.5, c.rest[1], k * k) + hop, c.rest[2]);
      c.m.rotation.set(c.spin[0] * (1 - k) + c.spin[1] * .3, c.spin[1] * (1 - k) + c.spin[2], c.spin[2] * (1 - k) * .5);
    });
    steam(S, t, o.steam);
    const wb = o.wobble || 0;
    S.cup.scale.set(1 + .06 * wb * Math.sin(t * 17), 1 + .05 * wb * Math.sin(t * 11 + 1), 1 + .04 * wb * Math.sin(t * 13 + 2));
    S.cup.rotation.z = .05 * wb * Math.sin(t * 9); S.handle.scale.set(1 + .25 * wb * Math.sin(t * 7), 1, 1);
    S.recLed.visible = Math.floor(t * 2.2) % 2 === 0;
    const filt = o.flat > .01 ? `saturate(${(1 - .6 * o.flat).toFixed(3)}) contrast(${(1 - .16 * o.flat).toFixed(3)}) brightness(${(1 + .05 * o.flat).toFixed(3)})` : undefined;
    if (o.cheap > .01) {                                    // «AI-cheap»: blocky low-res render
      const b = lerp(1.6, 19, o.cheap), sw = Math.max(8, Math.round(1080 / b)), sh = Math.round(sw * 16 / 9);
      if (!SMALL) SMALL = document.createElement('canvas');
      if (SMALL.width !== sw || SMALL.height !== sh) { SMALL.width = sw; SMALL.height = sh; }
      const Ys = SMALL.getContext('2d'); Ys.setTransform(1, 0, 0, 1, 0, 0); Ys.clearRect(0, 0, sw, sh);
      S.st.draw(Ys, { w: sw, h: sh, filter: filt });
      Y.save(); Y.imageSmoothingEnabled = false; Y.drawImage(SMALL, 0, 0, sw, sh, 0, 0, 1080, 1920); Y.restore();
    } else S.st.draw(Y, { filter: filt });
    const wm = Math.max(o.warm || 0, o.gold || 0);
    if (wm > .01) {                                        // warm bokeh behind the subject
      Y.save(); Y.globalCompositeOperation = 'lighter';
      for (let i = 0; i < 14; i++) { const hx = ctx.hash01(i, 11), hy = ctx.hash01(i, 12), r = 22 + 60 * ctx.hash01(i, 13);
        const x = (i % 2 ? 840 + hx * 220 : 20 + hx * 220) + 30 * Math.sin(t * .4 + i), y = 560 + hy * 520 + 20 * Math.cos(t * .35 + i * 2), a = wm * (.035 + .05 * ctx.hash01(i, 14));
        const g = Y.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(235,169,143,${a})`); g.addColorStop(.7, `rgba(217,119,87,${a * .7})`); g.addColorStop(1, 'rgba(217,119,87,0)');
        Y.fillStyle = g; Y.beginPath(); Y.arc(x, y, r, 0, 6.283); Y.fill(); }
      Y.restore();
    }
  },

  clapper(Y, t, ctx, v, tin, tc) {
    const S = this.S, at = ctx.at;
    const kIn = at(t, tin, tin + .36, 'expoOut'), kOut = at(t, tc + .26, tc + .6, 'expoIn');
    const c = S.clap, I = S.clapInner; S.slateFace.material = S.slateMats[v];
    c.position.set(0, -.12, -10); c.rotation.set(0, 0, 0);
    if (v === 0) { c.position.y += lerp(-3, 0, kIn) + 3.4 * kOut; c.rotation.x = .9 * (1 - kIn) - .5 * kOut; c.rotation.z = -.18 * (1 - kIn); }
    if (v === 1) { c.position.x += lerp(-3.6, 0, kIn) + 3.8 * kOut; c.rotation.y = -1.1 * (1 - kIn) + .8 * kOut; c.rotation.z = .3 * (1 - kIn); }
    if (v === 2) { c.position.y += lerp(3.1, 0, kIn) - 3.6 * kOut; c.rotation.x = -.8 * (1 - kIn) + .4 * kOut; c.rotation.z = -.14 * (1 - kIn) + .1 * kOut; }
    c.position.z += 6.4 * kOut;
    const dc = Math.max(0, t - tc); I.position.set(0, .06 * Math.exp(-dc * 14) * Math.sin(dc * 60) * (t > tc ? 1 : 0), 0);
    S.hinge.rotation.z = .52 * (1 - at(t, tc - .11, tc, 'quadIn')) + .03 * Math.exp(-dc * 10) * Math.abs(Math.sin(dc * 30)) * (t > tc ? 1 : 0);
    S.world.visible = false; c.visible = true; S.st.draw(Y); c.visible = false; S.world.visible = true;
  },

  /* ── text helpers ─────────────────────────────────────────────── */
  mw(ctx, Y, s, size, fam = 'display', w = 700) { Y.save(); Y.font = ctx.font(fam, w, size); const m = Y.measureText(s).width; Y.restore(); return m; },
  // RTL row of segments; seg = {s, at, st:'acc'|'box'|'dim', words:[{s,at}] (box), fly:{at,dur,to:[x,y],sc}}
  row(Y, t, ctx, segs, y, size, out, hold = 1) {
    const at = ctx.at; let gap = size * .3, pad = size * .34;
    let ws = segs.map(g => this.mw(ctx, Y, g.s, size) + (g.st === 'box' ? pad * 2 : 0));
    let tot = ws.reduce((a, b) => a + b, 0) + gap * (segs.length - 1);
    if (tot > 900) { size *= 900 / tot; gap = size * .3; pad = size * .34; ws = segs.map(g => this.mw(ctx, Y, g.s, size) + (g.st === 'box' ? pad * 2 : 0)); tot = ws.reduce((a, b) => a + b, 0) + gap * (segs.length - 1); }
    let x = 540 + tot / 2; const ko = out != null ? at(t, out, out + .22, 'cubicIn') : 0; const P = [];
    segs.forEach((g, i) => {
      const cx = x - ws[i] / 2; x -= ws[i] + gap; P.push([cx, y, ws[i]]);
      if (t < g.at - .06 || ko >= 1) return;
      const k = at(t, g.at - .06, g.at + .28, 'expoOut');
      let px = cx, py = y - 46 * ko + (1 - k) * size * .5, sc = 1, al = cl(k * 1.7) * (1 - ko) * hold;
      if (g.fly && t > g.fly.at) { const kf = at(t, g.fly.at, g.fly.at + g.fly.dur, 'expoInOut'); px = lerp(cx, g.fly.to[0], kf); py = lerp(y, g.fly.to[1], kf) - 120 * Math.sin(kf * Math.PI); sc = lerp(1, g.fly.sc, kf); if (kf >= 1) return; al = cl(k * 1.7); }
      Y.save(); Y.globalAlpha *= al; Y.translate(px, py); Y.scale(sc, sc);
      if (g.st === 'box') {
        Y.save(); Y.rotate(-.04); shd(Y, 30, 10, .35); Y.fillStyle = PAL.acc; rr(Y, -ws[i] / 2, -size * .86, ws[i], size * 1.22, 16); Y.fill(); noShd(Y);
        Y.lineWidth = 5; Y.strokeStyle = '#FFFFFF'; Y.stroke(); Y.restore();
        const W2 = (g.words || [{ s: g.s, at: g.at }]); let xx = ws[i] / 2 - pad; const sp = this.mw(ctx, Y, ' ', size);
        W2.forEach(wd => { const w = this.mw(ctx, Y, wd.s, size), c2 = xx - w / 2; xx -= w + sp;
          const kw = at(t, wd.at - .05, wd.at + .22, 'expoOut'); if (kw <= 0) return;
          Y.save(); Y.beginPath(); Y.rect(-ws[i] / 2, -size * .9, ws[i], size * 1.3); Y.clip();
          ctx.text(Y, wd.s, c2, (1 - kw) * size * .7, { family: 'display', size, color: '#FFFFFF', align: 'center' }); Y.restore(); });
      } else {
        let col = g.st === 'acc' ? PAL.acc : PAL.ink;
        if (g.st === 'dim') { const fl = ctx.noise1(t * 14, 9) > .25 ? .55 : .25; col = `rgba(154,147,138,${fl + .2})`; }
        ctx.text(Y, g.s, 0, 0, { family: 'display', size, color: col, align: 'center', shadow: { blur: 24, y: 6, color: 'rgba(0,0,0,.55)' } });
      }
      Y.restore();
    });
    return P;
  },

  /* ── HUD: viewfinder frame, REC + timecode, chapter tag ─────────── */
  hud(Y, t, ctx, A, alpha) {
    if (alpha <= 0) return;
    Y.save(); Y.globalAlpha *= alpha;
    const L = 58, T = 168, R = 1022, B = 1600, a = 56;
    Y.strokeStyle = 'rgba(241,236,225,.85)'; Y.lineWidth = 4; Y.beginPath();
    [[L, T, 1, 1], [R, T, -1, 1], [L, B, 1, -1], [R, B, -1, -1]].forEach(([x, y, sx, sy]) => { Y.moveTo(x, y + sy * a); Y.lineTo(x, y); Y.lineTo(x + sx * a, y); });
    Y.stroke();
    const on = Math.floor(t * 2) % 2 === 0;
    Y.fillStyle = PAL.acc; Y.globalAlpha *= 1; if (on) { Y.beginPath(); Y.arc(100, 214, 11, 0, 6.283); Y.fill(); }
    ctx.text(Y, 'REC', 124, 226, { family: 'num', weight: 800, size: 32, color: PAL.ink, dir: 'ltr', align: 'left' });
    const f = Math.floor(t * 60), tc = '00:' + String(Math.floor(t)).padStart(2, '0') + ':' + String(f % 60).padStart(2, '0');
    ctx.text(Y, tc, 206, 226, { family: 'num', weight: 600, size: 30, color: 'rgba(241,236,225,.75)', dir: 'ltr', align: 'left' });
    // chapter tag
    const tags = [[0, 'AI'], [A.clap1, 'الغلط 1/3'], [A.clap2, 'الغلط 2/3'], [A.clap3, 'الغلط 3/3'], [A.c3s + .4, 'الحل']];
    let cur = tags[0]; tags.forEach(g => { if (t >= g[0]) cur = g; });
    const kt = ctx.at(t, cur[0], cur[0] + .3, 'expoOut'), w = this.mw(ctx, Y, cur[1], 32, 'body', 800) + 44;
    Y.save(); Y.translate(0, (1 - kt) * -20); Y.globalAlpha *= kt;
    Y.fillStyle = cur[1] === 'AI' ? 'rgba(241,236,225,.14)' : PAL.acc; rr(Y, 990 - w, 186, w, 54, 27); Y.fill();
    ctx.text(Y, cur[1], 990 - w / 2, 224, { family: 'body', weight: 800, size: 32, color: '#FFFFFF', align: 'center' });
    Y.restore();
    Y.restore();
  },

  /* ── spec chips (camera / motion / light / idea) ─────────────────── */
  chips(Y, t, ctx, A, alpha) {
    if (alpha <= 0) return;
    const at = ctx.at, appear = A.landA + .25, y = 1236, h = 62, n = A && t >= A.c2s ? 4 : 3;
    const items = [
      { k: 'cam', l: 'الكاميرا', ok: A.camK },
      { k: 'move', l: 'الحركة', ok: A.movK },
      { k: 'light', l: 'الإضاءة', ok: A.l2, show: A.landA + .37 },
      { k: 'idea', l: 'الفكرة', ok: A.one2, show: A.c2s },
    ];
    const W = 200, gap = 18, tot = n * W + (n - 1) * gap; let x = 540 + tot / 2;
    Y.save(); Y.globalAlpha *= alpha;
    items.slice(0, n).forEach((c, i) => {
      const cx = x - W / 2; x -= W + gap; const s0 = (c.show || appear) + i * .06 * (i < 3), k = at(t, s0, s0 + .3, 'expoOut'); if (k <= 0) return;
      const okk = at(t, c.ok, c.ok + .25, 'expoOut'), warn = c.k === 'idea' && t < c.ok;
      Y.save(); Y.globalAlpha *= k; Y.translate(cx, y + (1 - k) * 30); const sc = 1 + .12 * Math.sin(Math.PI * okk); Y.scale(sc, sc);
      shd(Y, 20, 6, .4); Y.fillStyle = okk > .5 ? PAL.acc : 'rgba(20,20,20,.78)'; rr(Y, -W / 2, -h / 2, W, h, h / 2); Y.fill(); noShd(Y);
      Y.lineWidth = 2.5; Y.strokeStyle = okk > .5 ? '#FFFFFF' : (warn ? PAL.acc : 'rgba(241,236,225,.35)'); Y.stroke();
      icon(Y, c.k, W / 2 - 34, 0, 30, okk > .5 ? '#FFFFFF' : PAL.ink);
      ctx.text(Y, c.l, 6, 12, { family: 'body', weight: 800, size: 30, color: '#FFFFFF', align: 'center' });
      if (okk > .5) icon(Y, 'check', -W / 2 + 32, 0, 30, '#FFFFFF');
      else if (warn) { const n10 = A.spawn ? [...Array(10).keys()].filter(j => t >= A.land(j)).length : 0;
        ctx.text(Y, String(n10), -W / 2 + 32, 12, { family: 'num', weight: 900, size: 32, color: PAL.acc, dir: 'ltr', align: 'center' }); }
      else ctx.text(Y, '؟', -W / 2 + 32, 13, { family: 'body', weight: 800, size: 34, color: PAL.mut, align: 'center' });
      Y.restore();
    });
    Y.restore();
  },

  /* ── prompt bar ─────────────────────────────────────────────────── */
  bar(Y, t, ctx, A, alpha) {
    if (alpha <= 0) return;
    const at = ctx.at, x0 = 80, y0 = 1322, w = 920, h = 116;
    const kIn = at(t, A.tool + .1, A.tool + .45, 'expoOut');
    Y.save(); Y.globalAlpha *= alpha * kIn; Y.translate(0, (1 - kIn) * 80);
    shd(Y, 40, 14, .5); Y.fillStyle = 'rgba(24,23,22,.9)'; rr(Y, x0, y0, w, h, 34); Y.fill(); noShd(Y);
    Y.lineWidth = 3; Y.strokeStyle = 'rgba(217,119,87,.75)'; Y.stroke();
    // send button
    const presses = [A.landA + .1, A.landB + .1, A.c2s + .55, A.idea + .5];
    let pk = 0; presses.forEach(p => { pk = Math.max(pk, 1 - Math.abs(t - p - .06) / .1); });
    const bs = 1 - .12 * cl(pk); Y.save(); Y.translate(x0 + 64, y0 + h / 2); Y.scale(bs, bs); Y.fillStyle = PAL.acc; Y.beginPath(); Y.arc(0, 0, 38, 0, 6.283); Y.fill();
    icon(Y, 'send', 2, 0, 34, '#FFFFFF'); Y.restore();
    presses.forEach(p => { const kr = at(t, p, p + .45); if (kr > 0 && kr < 1) { Y.save(); Y.strokeStyle = PAL.acc; Y.globalAlpha *= 1 - kr; Y.lineWidth = 4; Y.beginPath(); Y.arc(x0 + 64, y0 + h / 2, 38 + 40 * kr, 0, 6.283); Y.stroke(); Y.restore(); } });
    // content
    const R = x0 + w - 40, by = y0 + h / 2 + 14;
    Y.save(); Y.beginPath(); Y.rect(x0 + 120, y0, w - 140, h); Y.clip();
    const caret = (xr) => { if (Math.floor(t * 2.4) % 2 === 0) { Y.fillStyle = PAL.acc; Y.fillRect(xr - 4, y0 + 30, 4, h - 60); } };
    const txt = (segs, size = 40) => { let xr = R; segs.forEach(sg => { if (t < sg.at) return; const k = at(t, sg.at, sg.at + .25, 'expoOut'), ww = this.mw(ctx, Y, sg.s, size, 'body', 700);
      Y.save(); Y.globalAlpha *= k; ctx.text(Y, sg.s, xr - ww / 2 + (1 - k) * 30, by, { family: 'body', weight: 700, size, color: sg.c || PAL.ink, align: 'center' }); Y.restore(); xr -= ww + 10; }); return xr; };
    const ph = () => { ctx.text(Y, 'اكتب البرومبت…', R, by, { family: 'body', weight: 600, size: 38, color: 'rgba(154,147,138,.85)', align: 'right' }); caret(R + 10); };
    if (t < A.landA) ph();
    else if (t < A.in2 + .3) txt([{ s: 'فيديو حلو', at: A.landA }, { s: '، لقطة قريبة', at: A.camK + .1, c: PAL.acc }, { s: '، تدور ببطء', at: A.movK + .1, c: PAL.acc }], 40);
    else if (t < A.landB) ph();
    else if (t < A.in3 + .3) txt([{ s: 'إضاءة ذهبية ناعمة', at: A.landB, c: PAL.acc }], 42);
    else if (t < A.c3s) {                                 // ten things → icons overflow
      let xr = R; for (let i = 0; i < 10; i++) { const tl = A.land(i); if (t < tl) break; const k = at(t, tl, tl + .2, 'expoOut'), sz = 40 * k;
        const C = [PAL.acc, PAL.beige, PAL.clay, PAL.ink, '#5A5550', PAL.hi][i % 6]; Y.fillStyle = C;
        Y.beginPath(); if (i % 3 === 0) Y.arc(xr - 22, y0 + h / 2, sz / 2, 0, 6.283); else if (i % 3 === 1) Y.rect(xr - 22 - sz / 2, y0 + h / 2 - sz / 2, sz, sz); else { Y.moveTo(xr - 22, y0 + h / 2 - sz / 2); Y.lineTo(xr - 22 + sz / 2, y0 + h / 2 + sz / 2); Y.lineTo(xr - 22 - sz / 2, y0 + h / 2 + sz / 2); }
        Y.fill(); ctx.text(Y, '+', xr - 58, by - 2, { family: 'num', weight: 700, size: 34, color: PAL.mut, dir: 'ltr', align: 'center' }); xr -= 72; }
    }
    else if (t < A.idea + .2) ph();
    else txt([{ s: 'كوب قهوة بإضاءة ذهبية', at: A.idea + .2 }, { s: '، والكاميرا تدور ببطء', at: A.idea + .4, c: PAL.acc }], 36);
    Y.restore();
    // «👇» chevrons from the hook into the bar
    const kd = at(t, A.tool + .15, A.tool + .4) * (1 - at(t, A.in1 - .05, A.in1 + .1));
    if (kd > 0) { Y.save(); Y.globalAlpha *= kd; Y.strokeStyle = PAL.acc; Y.lineWidth = 9; Y.lineCap = 'round'; Y.lineJoin = 'round';
      for (let i = 0; i < 2; i++) { const yy = 1200 + i * 36 + 14 * Math.sin(t * 9 - i); Y.beginPath(); Y.moveTo(510, yy); Y.lineTo(540, yy + 26); Y.lineTo(570, yy); Y.stroke(); } Y.restore(); }
    Y.restore();
  },

  /* ── hook price tag hanging from the cup handle ──────────────────── */
  tag(Y, t, ctx, A) {
    const t0 = ctx.wordTime('h1', 4).s - .08, at = ctx.at; if (t < t0) return;
    const p0 = project(this.S, this.S.handleTip), p = [Math.min(p0[0], 790), p0[1]], dt = t - t0, fall = at(t, A.h2s + .05, A.h2s + .55, 'quadIn');
    if (fall >= 1) return;
    const len = 150 * at(t, t0, t0 + .3, 'expoOut'), th = .55 * Math.exp(-dt * 3.2) * Math.cos(dt * 8.5) + .06 + 1.2 * fall;
    Y.save(); Y.translate(p[0], p[1]); Y.strokeStyle = PAL.ink; Y.lineWidth = 3; Y.beginPath(); Y.moveTo(0, 0);
    const ex = Math.sin(th) * -len, ey = Math.cos(th) * len; Y.lineTo(ex, ey); Y.stroke();
    Y.translate(ex, ey + fall * 900); Y.rotate(-th * .9);
    shd(Y, 34, 14, .5); Y.fillStyle = PAL.acc; rr(Y, -200, 0, 400, 150, 18); Y.fill(); noShd(Y); Y.lineWidth = 5; Y.strokeStyle = '#FFFFFF'; Y.stroke();
    Y.fillStyle = '#141414'; Y.beginPath(); Y.arc(0, 26, 11, 0, 6.283); Y.fill();
    ctx.text(Y, 'رخيص؟', 0, 118, { family: 'display', size: 80, color: '#FFFFFF', align: 'center' });
    Y.restore();
  },

  /* ── everything except the CTA phone ───────────────────────────── */
  frame(Y, t, ctx, A, o, layer) {
    const at = ctx.at;
    // 3D: split / scan / normal
    if (t >= A.diff && t < A.in3 + .3) {
      const B = Object.assign({}, o), Ao = Object.assign({}, o, { flat: 1, gold: 0, warm: 0, steam: 0, goldWarmth: 0 });
      this.world(Y, t, ctx, A, B);
      const O = off('split', Y); this.world(O.Y, t, ctx, A, Ao);
      const dx = lerp(1080, 540, at(t, A.diff, A.diff + .7, 'expoOut')) + 26 * Math.sin((t - A.diff) * 2.2) * at(t, A.diff + .7, A.diff + 1.1);
      Y.save(); Y.beginPath(); Y.rect(0, 0, dx, 1920); Y.clip(); Y.setTransform(1, 0, 0, 1, 0, 0); Y.drawImage(O.c, 0, 0); Y.restore();
      Y.fillStyle = PAL.acc; Y.fillRect(dx - 3, 160, 6, 1460);
      Y.save(); shd(Y, 20, 4, .5); Y.fillStyle = PAL.acc; Y.beginPath(); Y.arc(dx, 960, 40, 0, 6.283); Y.fill(); noShd(Y); Y.strokeStyle = '#FFFFFF'; Y.lineWidth = 5; Y.lineCap = 'round'; Y.lineJoin = 'round';
      Y.beginPath(); Y.moveTo(dx - 8, 945); Y.lineTo(dx - 20, 960); Y.lineTo(dx - 8, 975); Y.moveTo(dx + 8, 945); Y.lineTo(dx + 20, 960); Y.lineTo(dx + 8, 975); Y.stroke(); Y.restore();
      const kl = at(t, A.diff + .45, A.diff + .75, 'expoOut');
      [['قبل', 270, 'rgba(20,20,20,.8)'], ['بعد', 810, PAL.acc]].forEach(([s, x, c]) => { Y.save(); Y.globalAlpha *= kl; Y.translate(x, 500 + (1 - kl) * 30);
        shd(Y, 20, 6, .4); Y.fillStyle = c; rr(Y, -95, -50, 190, 84, 42); Y.fill(); noShd(Y); Y.strokeStyle = 'rgba(255,255,255,.7)'; Y.lineWidth = 3; Y.stroke();
        ctx.text(Y, s, 0, 22, { family: 'display', size: 64, color: '#FFFFFF', align: 'center' }); Y.restore(); });
    } else if (t >= A.c3s && t < A.c3s + .9) {
      const Achaos = this.state(A.c3s - .02, ctx, A), O = off('scan', Y);
      const k = ctx.E.cubicInOut(cl((t - A.c3s) / .85)), ly = 1920 * k;
      this.world(O.Y, A.c3s - .02 + (t - A.c3s) * .25, ctx, A, Object.assign({}, Achaos, { pose: Achaos.pose }));
      this.world(Y, t, ctx, A, o);
      Y.save(); Y.beginPath(); Y.rect(0, ly, 1080, 1920 - ly); Y.clip(); Y.setTransform(1, 0, 0, 1, 0, 0); Y.drawImage(O.c, 0, 0); Y.restore();
      const g = Y.createLinearGradient(0, ly - 50, 0, ly + 50); g.addColorStop(0, 'rgba(217,119,87,0)'); g.addColorStop(.5, 'rgba(217,119,87,.45)'); g.addColorStop(1, 'rgba(217,119,87,0)');
      Y.fillStyle = g; Y.fillRect(0, ly - 50, 1080, 100); Y.save(); Y.shadowColor = PAL.acc; Y.shadowBlur = 30; Y.fillStyle = PAL.acc; Y.fillRect(0, ly - 3, 1080, 6); Y.restore();
    } else this.world(Y, t, ctx, A, o);
    if (layer === 'cta') return;

    // focus brackets snapping onto the cup when the camera gets a spec, orbit arc on «الحركة»
    const kf = at(t, A.camK, A.camK + .3, 'expoOut') * (1 - at(t, A.in2 - .1, A.in2 + .1)) + at(t, A.idea, A.idea + .3, 'expoOut') * (1 - at(t, A.cta - .1, A.cta + .1));
    if (kf > 0) { const c = project(this.S, this.S.cup), s = lerp(420, 300, kf); Y.save(); Y.globalAlpha *= kf; Y.strokeStyle = PAL.acc; Y.lineWidth = 6; Y.beginPath();
      [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(([sx, sy]) => { const x = c[0] + sx * s / 2, y = c[1] - 140 + sy * s / 2; Y.moveTo(x, y - sy * 50); Y.lineTo(x, y); Y.lineTo(x - sx * 50, y); }); Y.stroke(); Y.restore(); }
    const ka = at(t, A.movK, A.movK + .55, 'expoOut') * (1 - at(t, A.in2 - .1, A.in2 + .1));
    if (ka > 0) { const c = project(this.S, this.S.cup); Y.save(); Y.globalAlpha *= ka; Y.strokeStyle = 'rgba(241,236,225,.9)'; Y.lineWidth = 6; Y.lineCap = 'round'; Y.setLineDash([2, 18]);
      const a0 = .25, a1 = a0 + 2.6 * ka; Y.beginPath(); Y.ellipse(c[0], c[1] + 70, 330, 90, 0, a0, a1); Y.stroke(); Y.setLineDash([]);
      const ex = c[0] + 330 * Math.cos(a1), ey = c[1] + 70 + 90 * Math.sin(a1); Y.fillStyle = PAL.acc; Y.translate(ex, ey); Y.rotate(a1 + Math.PI / 2 + .25);
      Y.beginPath(); Y.moveTo(18, 0); Y.lineTo(-14, -14); Y.lineTo(-14, 14); Y.closePath(); Y.fill(); Y.restore(); }

    // ⚠ clutter warnings
    if (t >= A.ten && t < A.c3s) { const on = Math.floor(t * 5) % 2 === 0; if (on) { Y.save(); Y.globalAlpha *= .9; icon(Y, 'warn', 540, 226, 46, PAL.acc); Y.restore(); }
      Y.save(); Y.strokeStyle = `rgba(217,119,87,${.25 + .25 * Math.sin(t * 20)})`; Y.lineWidth = 10; Y.strokeRect(40, 150, 1000, 1470); Y.restore(); }

    this.hud(Y, t, ctx, A, 1 - at(t, A.cta - .1, A.cta + .2));

    // headlines
    const H = (l, i) => ctx.wordTime(l, i).s;
    const h1 = H('h1', 0);
    this.row(Y, t, ctx, [{ s: 'فيديوك', at: h1 }, { s: 'بالذكاء', at: H('h1', 1) }], 360, 104, A.h2s - .26);
    this.row(Y, t, ctx, [{ s: 'الاصطناعي', at: H('h1', 2) }, { s: 'يطلع', at: H('h1', 3) }], 488, 104, A.h2s - .26);
    const pH2 = this.row(Y, t, ctx, [{ s: 'المشكلة', at: H('h2', 0) }, { s: 'مو', at: H('h2', 1) }, { s: 'الأداة', at: H('h2', 2), st: 'acc' }], 380, 112, A.in1);
    // leader from «الأداة» to the camera + check badge
    const kL = at(t, A.tool + .05, A.tool + .4, 'expoOut') * (1 - at(t, A.in1 - .05, A.in1 + .1));
    if (kL > 0) { const head = project(this.S, this.S.tool.children[0]), a = [pH2[2][0], 420], b = [head[0] - 10, head[1] - 60];
      Y.save(); Y.globalAlpha *= cl(kL * 2); ctx.drawPath(Y, [a, [lerp(a[0], b[0], .5) + 60, lerp(a[1], b[1], .35)], b], kL, { width: 6, color: PAL.acc, tip: { r: 10, color: PAL.acc } });
      const kc = at(t, A.tool + .3, A.tool + .55, 'expoOut'); if (kc > 0) { Y.translate(b[0], b[1] - 50); Y.scale(kc, kc); shd(Y, 20, 6, .4); Y.fillStyle = PAL.acc; Y.beginPath(); Y.arc(0, 0, 44, 0, 6.283); Y.fill(); noShd(Y);
        Y.strokeStyle = '#FFFFFF'; Y.lineWidth = 4; Y.stroke(); icon(Y, 'check', 0, 0, 44, '#FFFFFF'); }
      Y.restore(); }
    this.row(Y, t, ctx, [{ s: 'تكتب', at: A.a2s }, { s: 'فيديو حلو', at: A.pA1, st: 'box', words: [{ s: 'فيديو', at: A.pA1 }, { s: 'حلو', at: A.pA2 }], fly: { at: A.flyA, dur: .38, to: [600, 1380], sc: .45 } }, { s: 'وبس', at: A.sendA }], 380, 100, A.a3s - .26);
    this.row(Y, t, ctx, [{ s: 'الأداة', at: A.a3s }, { s: 'تحتاج', at: H('a3', 1) }, { s: 'تعرف', at: H('a3', 2) }], 340, 96, A.in2);
    this.row(Y, t, ctx, [{ s: 'نوع', at: H('a3', 3) }, { s: 'الكاميرا،', at: A.camK, st: 'acc' }, { s: 'والحركة', at: A.movK, st: 'acc' }], 466, 96, A.in2);
    this.row(Y, t, ctx, [{ s: 'ما', at: A.b2s }, { s: 'تحدد', at: H('b2', 1) }, { s: 'الإضاءة', at: A.b2l, st: 'dim' }], 380, 110, A.b3s - .26);
    this.row(Y, t, ctx, [{ s: 'اكتب', at: A.b3s }, { s: 'إضاءة ذهبية ناعمة', at: A.l1, st: 'box', words: [{ s: 'إضاءة', at: A.l1 }, { s: 'ذهبية', at: A.l2 }, { s: 'ناعمة', at: A.l3 }], fly: { at: A.flyB, dur: .36, to: [700, 1380], sc: .42 } }], 380, 96, A.diff - .26);
    this.row(Y, t, ctx, [{ s: 'وشوف', at: A.diff }, { s: 'الفرق', at: H('b3', 5), st: 'acc' }], 340, 112, A.in3);
    // c2: counter box
    const n10 = [...Array(10).keys()].filter(j => t >= A.land(j)).length;
    const pC = this.row(Y, t, ctx, [{ s: 'تطلب', at: A.c2s }, { s: '00', at: A.ten, st: 'box', words: [] }, { s: 'أشياء', at: H('c2', 2) }], 360, 110, A.c3s - .3);
    if (t >= A.ten - .06 && t < A.c3s + .17) { const k = at(t, A.ten - .06, A.ten + .22, 'expoOut'), ko = at(t, A.c3s - .3, A.c3s - .08, 'cubicIn'), pop = 1 + .14 * Math.exp(-Math.max(0, t - A.land(Math.max(0, n10 - 1))) * 14);
      Y.save(); Y.globalAlpha *= cl(k * 1.7) * (1 - ko); Y.translate(pC[1][0], 360 - 46 * ko + (1 - k) * 55); Y.scale(pop, pop);
      ctx.text(Y, String(n10), 0, 0, { family: 'num', weight: 900, size: 104, color: '#FFFFFF', dir: 'ltr', align: 'center' }); Y.restore(); }
    this.row(Y, t, ctx, [{ s: 'بلقطة', at: H('c2', 3) }, { s: 'وحدة', at: H('c2', 4), st: 'acc' }], 490, 92, A.c3s - .3);
    this.row(Y, t, ctx, [{ s: 'لقطة', at: A.c3s }, { s: 'وحدة…', at: A.one2, st: 'acc' }], 330, 100, A.cta);
    if (t >= A.idea - .05) { Y.save(); Y.globalAlpha *= 1 - at(t, A.cta, A.cta + .25);
      ctx.FX.kufiGrid(Object.assign({}, ctx, { X: Y }), t, { text: 'فكرة وحدة', s: A.idea - .05, x: 540, y: 500, w: 620, rows: 14, accent: [1], resolve: A.idea + .55 }); Y.restore(); }

    // chips + prompt bar
    const uiA = 1 - at(t, A.cta - .15, A.cta + .1);
    this.chips(Y, t, ctx, A, uiA);
    this.bar(Y, t, ctx, A, uiA);
    this.tag(Y, t, ctx, A);
  },

  /* ── CTA: the whole film shrinks into a phone ─────────────────── */
  phone(X, t, ctx, A, o) {
    const at = ctx.at, k = at(t, A.cta, A.cta + .6, 'expoInOut'), k2 = at(t, A.k2s - .05, A.k2s + .55, 'expoInOut');
    const s = lerp(1, .6, k) - .14 * k2, cx = lerp(540, 540, k) - 222 * k2, cy = lerp(960, 1010, k) + 20 * k2, w = 1080 * s, h = 1920 * s, x0 = cx - w / 2, y0 = cy - h / 2, R = 90 * s;
    X.fillStyle = PAL.bg; X.fillRect(0, 0, 1080, 1920);
    const g = X.createRadialGradient(540, 1000, 0, 540, 1000, 900); g.addColorStop(0, `rgba(217,119,87,${.22 * k})`); g.addColorStop(1, 'rgba(217,119,87,0)'); X.fillStyle = g; X.fillRect(0, 0, 1080, 1920);
    const O = off('phone', X); this.frame(O.Y, t, ctx, A, o, 'cta');
    // phone body
    X.save(); X.globalAlpha *= k; shd(X, 80, 30, .6); X.fillStyle = '#0B0B0B'; rr(X, x0 - 16 * s, y0 - 16 * s, w + 32 * s, h + 32 * s, R + 14 * s); X.fill(); noShd(X);
    X.strokeStyle = 'rgba(217,119,87,.9)'; X.lineWidth = 4; X.stroke(); X.restore();
    X.save(); rr(X, x0, y0, w, h, R * k); X.clip(); X.drawImage(O.c, 0, 0, O.c.width, O.c.height, x0, y0, w, h);
    // reel UI (scaled with the screen)
    X.translate(x0, y0); X.scale(s, s); X.globalAlpha *= k;
    const ui = [['heart', 1080], ['comment', 1240], ['save', 1400], ['share', 1560]];
    const kSave = at(t, A.save + .32, A.save + .55, 'expoOut');
    ui.forEach(([ic, y]) => { const filled = ic === 'save' && kSave > 0, sc = ic === 'save' ? 1 + .35 * Math.sin(Math.PI * kSave) : 1;
      X.save(); X.translate(990, y); X.scale(sc * 1.5, sc * 1.5); shd(X, 10, 2, .5); icon(X, filled ? 'saveF' : ic, 0, 0, 44, filled ? PAL.acc : '#FFFFFF'); noShd(X); X.restore(); });
    const kr = at(t, A.save + .3, A.save + .8); if (kr > 0 && kr < 1) { X.save(); X.strokeStyle = PAL.acc; X.globalAlpha *= 1 - kr; X.lineWidth = 8; X.beginPath(); X.arc(990, 1400, 50 + 90 * kr, 0, 6.283); X.stroke(); X.restore(); }
    ctx.text(X, '@nalahmedy', 1000, 1780, { family: 'num', weight: 800, size: 46, color: '#FFFFFF', dir: 'ltr', align: 'right' });
    // tap finger on save
    const kt = at(t, A.save - .05, A.save + .3, 'expoOut') * (1 - at(t, A.save + .6, A.save + .8));
    if (kt > 0) { X.save(); X.globalAlpha *= kt; X.fillStyle = 'rgba(255,255,255,.85)'; X.beginPath(); X.arc(990 + 40 * (1 - kt), 1400 + 60 * (1 - kt), 34, 0, 6.283); X.fill(); X.restore(); }
    // comment sheet
    const ks = at(t, A.write - .05, A.write + .4, 'expoOut');
    if (ks > 0) { const sy = 1920 - 620 * ks; X.fillStyle = '#1B1A19'; rr(X, 0, sy, 1080, 700, 50); X.fill();
      X.fillStyle = 'rgba(241,236,225,.3)'; rr(X, 490, sy + 22, 100, 10, 5); X.fill();
      ctx.text(X, 'التعليقات', 540, sy + 100, { family: 'body', weight: 800, size: 46, color: PAL.ink, align: 'center' });
      const posted = at(t, A.vidw + .75, A.vidw + 1.0, 'expoOut');
      if (posted > 0) { X.save(); X.globalAlpha *= posted; X.translate(0, (1 - posted) * 30); X.fillStyle = PAL.acc; X.beginPath(); X.arc(960, sy + 210, 40, 0, 6.283); X.fill();
        ctx.text(X, 'فيديو', 880, sy + 228, { family: 'body', weight: 800, size: 50, color: PAL.ink, align: 'right' }); X.restore(); }
      X.fillStyle = '#2A2826'; rr(X, 60, sy + 400, 960, 120, 60); X.fill();
      const landed = t >= A.vidw + .55 && t < A.vidw + .8;
      if (landed) ctx.text(X, 'فيديو', 960, sy + 478, { family: 'body', weight: 800, size: 52, color: PAL.acc, align: 'right' });
      else if (t < A.vidw + .55) ctx.text(X, 'أضف تعليق…', 960, sy + 478, { family: 'body', weight: 600, size: 46, color: PAL.mut, align: 'right' });
      X.fillStyle = PAL.acc; X.beginPath(); X.arc(130, sy + 460, 44, 0, 6.283); X.fill(); icon(X, 'send', 132, sy + 460, 44, '#FFFFFF'); }
    X.restore();

    // headline above the phone
    const H = (l, i) => ctx.wordTime(l, i).s, outK = A.k2s - .1;
    X.save(); X.globalAlpha *= 1 - at(t, outK, outK + .3);
    this.row(X, t, ctx, [{ s: 'احفظ', at: A.save }, { s: 'الريل،', at: H('k1', 1) }], 236, 84, null);
    this.row(X, t, ctx, [{ s: 'واكتب', at: A.write }, { s: 'فيديو', at: A.vidw, st: 'box', fly: { at: A.vidw + .2, dur: .35, to: [x0 + 840 * s, y0 + (1920 - 620 + 470) * s], sc: .5 } }], 352, 84, null);
    X.restore();

    X.save();
    this.row(X, t, ctx, [{ s: 'وأرسل', at: A.k2s }, { s: 'لك', at: H('k2', 1) }], 330, 96, null);
    const kh = at(t, A.tmpl + 1.3, A.tmpl + 1.7, 'expoOut');
    if (kh > 0) { X.save(); X.globalAlpha *= kh; X.translate(0, (1 - kh) * 30); ctx.text(X, '@nalahmedy', 540, 1600, { family: 'num', weight: 800, size: 50, color: PAL.ink, dir: 'ltr', align: 'center' });
      X.fillStyle = PAL.acc; X.fillRect(540 - 120 * kh, 1626, 240 * kh, 5); X.restore(); }
    X.restore();
    // template card
    const kc = at(t, A.k2s + .05, A.k2s + .6, 'expoOut');
    if (kc > 0) {
      const pl = at(t, A.k2s - .05, A.k2s + .45, 'expoInOut');
      if (pl < 1) { const px = lerp(cx + 120, 760, pl), py = lerp(cy, 560, pl) - 120 * Math.sin(pl * Math.PI); X.save(); X.translate(px, py); X.rotate(-.3 + .3 * pl); icon(X, 'plane', 0, 0, 70, PAL.acc); X.restore(); }
      const CX = 745, CY = 990, CW = 500, CH = 820; X.save(); X.globalAlpha *= cl(kc * 1.5); X.translate(CX, CY + (1 - kc) * 90); X.rotate(.025 * (1 - kc) - .02);
      shd(X, 60, 24, .55); X.fillStyle = PAL.ink; rr(X, -CW / 2, -CH / 2, CW, CH, 36); X.fill(); noShd(X);
      X.fillStyle = PAL.acc; rr(X, -CW / 2, -CH / 2, CW, 22, [36, 36, 0, 0]); X.fill();
      const kt2 = at(t, A.tmpl - .05, A.tmpl + .25, 'expoOut');
      X.save(); X.globalAlpha *= kt2; ctx.text(X, 'قالب', 0, -CH / 2 + 130 + (1 - kt2) * 30, { family: 'display', size: 84, color: '#141414', align: 'center' });
      ctx.text(X, 'البرومبت', 0, -CH / 2 + 240 + (1 - kt2) * 30, { family: 'display', size: 84, color: PAL.acc, align: 'center' }); X.restore();
      const rows = [['cam', 'الكاميرا'], ['move', 'الحركة'], ['light', 'الإضاءة'], ['idea', 'فكرة وحدة']];
      rows.forEach(([ic, l], i) => { const tr = A.tmpl + .38 + i * .2, kr2 = at(t, tr, tr + .25, 'expoOut'); if (kr2 <= 0) return; const ry = -CH / 2 + 360 + i * 108;
        X.save(); X.globalAlpha *= kr2; X.translate((1 - kr2) * -40, ry);
        X.fillStyle = 'rgba(20,20,20,.06)'; rr(X, -CW / 2 + 34, -42, CW - 68, 84, 22); X.fill();
        icon(X, ic, CW / 2 - 76, 0, 36, '#141414'); ctx.text(X, l, CW / 2 - 118, 14, { family: 'body', weight: 800, size: 38, color: '#141414', align: 'right' });
        const kk = at(t, tr + .12, tr + .3, 'expoOut'); X.fillStyle = PAL.acc; X.beginPath(); X.arc(-CW / 2 + 82, 0, 26 * (.6 + .4 * kk), 0, 6.283); X.fill(); icon(X, 'check', -CW / 2 + 82, 0, 30 * kk, '#FFFFFF');
        X.restore(); });
      X.restore();
    }
  },

  draw(t, lt, ctx) {
    const X = ctx.X, A = this.A || (this.A = this.anchors(ctx)), at = ctx.at;
    const o = this.state(t, ctx, A);
    if (t >= A.cta) this.phone(X, t, ctx, A, o);
    else this.frame(X, t, ctx, A, o);
    // clapperboards over everything
    [[0, A.in1, A.clap1], [1, A.in2, A.clap2], [2, A.in3, A.clap3]].forEach(([v, tin, tc]) => {
      if (t < tin || t > tc + .62) return;
      const dim = at(t, tin, tin + .25) * (1 - at(t, tc + .3, tc + .6));
      X.fillStyle = `rgba(10,10,10,${.82 * dim})`; X.fillRect(0, 0, 1080, 1920);
      this.clapper(X, t, ctx, v, tin, tc);
      const fl = Math.max(0, 1 - Math.abs(t - tc - .03) / .09); if (fl > 0) { X.fillStyle = `rgba(255,246,236,${.45 * fl})`; X.fillRect(0, 0, 1080, 1920); }
    });
    if (t < .12) { X.fillStyle = `rgba(0,0,0,${1 - t / .12})`; X.fillRect(0, 0, 1080, 1920); }
  },
});
