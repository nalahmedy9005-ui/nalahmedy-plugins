// node cap_render.js states.json outDir workerIdx workerCnt
// Captions in the channel identity. Arabic uses NV_FONT, Latin uses a system sans.
// Consecutive Latin words stay in reading order, even when each word is its own unit.
const fs = require('fs'), path = require('path');
const NV = require('./nv_env.js');
const pup = NV.puppeteer();
const [, , SF, OUT, WI, WC] = process.argv;
const states = JSON.parse(fs.readFileSync(SF, 'utf8'));
const font = fs.readFileSync(NV.displayFont(process.cwd(), 'support')).toString('base64');
const TH = NV.brand(process.cwd());
const rgba = (h, a) => `rgba(${[1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)).join(',')},${a})`;
const SIZE = +(process.env.NV_CAP_SIZE || 104);
const LATIN = "'Segoe UI','Helvetica Neue',Arial";
const HTML = `<html><head><meta charset="utf-8"><style>
@font-face{font-family:Tj;font-weight:100 900;src:url(data:font/otf;base64,${font});}
html,body{margin:0;background:transparent}
#strip{width:3000px;height:300px;display:flex;align-items:center;justify-content:center;direction:rtl;font-family:Tj,${LATIN};}
#plate{display:flex;direction:rtl;align-items:center;gap:${Math.round(SIZE * .32)}px;padding:6px 62px 22px;border-radius:44px;background:rgba(20,20,20,.92);
 border:3px solid ${rgba(TH.acc, .6)};box-shadow:0 14px 44px rgba(0,0,0,.5), inset 0 -6px 0 ${rgba(TH.acc, .28)};font-size:${SIZE}px;font-weight:800;line-height:1.5;color:${TH.cream};white-space:nowrap}
.w{display:inline-block;transform-origin:50% 62%;transition:none;unicode-bidi:isolate}
.w.past{color:${TH.cream}}
.w.up{color:${TH.cream};opacity:.55}
.w.act{color:${TH.acc};transform:scale(1.08)}
.w.lat{font-family:${LATIN},Tj;font-weight:700;font-size:.84em}
.wrap{display:inline-flex;direction:rtl;align-items:baseline}
.ltr{display:inline-flex;direction:ltr;align-items:baseline;gap:.34em}
.ltr .w.act{transform:scale(1.03)}
.pre{margin-left:.1em}
</style></head><body><div id="strip"><div id="plate"></div></div></body></html>`;
const RE = /^([؀-ۿـ]*)([A-Za-z0-9][A-Za-z0-9.\- ]*?)([،.:؟!؛,]*)$/;
function groups(units) {
  const out = []; let cur = null;
  units.forEach((u, k) => {
    const m = u.t.match(RE);
    if (!m) { if (cur) out.push(cur); cur = null; out.push({ one: k }); return; }
    const [, pre, core, post] = m;
    if (cur && pre) { out.push(cur); cur = null; }
    if (!cur) cur = { pre, items: [], post: '' };
    cur.items.push({ k, core });
    if (post) { cur.post = post; out.push(cur); cur = null; }
  });
  if (cur) out.push(cur);
  return out;
}
(async () => {
  const b = await pup.launch({ executablePath: NV.chrome(), headless: 'new', args: ['--force-device-scale-factor=1'] });
  const p = await b.newPage(); await p.setViewport({ width: 3000, height: 300 });
  await p.setContent(HTML); await p.evaluate(() => document.fonts.ready);
  let n = 0;
  for (let i = +WI; i < states.length; i += +WC) {
    const s = states[i];
    await p.evaluate((s, gs) => {
      const pl = document.getElementById('plate'); pl.innerHTML = '';
      const sp = (k, lat, t) => {
        const e = document.createElement('span');
        e.className = 'w ' + (k < s.active ? 'past' : k === s.active ? 'act' : 'up') + (lat ? ' lat' : '');
        e.textContent = t; return e;
      };
      gs.forEach(g => {
        if (!g.items) { const u = s.units[g.one]; pl.appendChild(sp(g.one, u.lat, u.t)); return; }
        const first = g.items[0].k, last = g.items[g.items.length - 1].k;
        const w = document.createElement('span'); w.className = 'wrap';
        if (g.pre) { const e = sp(first, false, g.pre); e.classList.add('pre'); w.appendChild(e); }
        const l = document.createElement('span'); l.className = 'ltr';
        g.items.forEach(it => l.appendChild(sp(it.k, true, it.core)));
        w.appendChild(l);
        if (g.post) w.appendChild(sp(last, false, g.post));
        pl.appendChild(w);
      });
      pl.style.visibility = s.units.length ? 'visible' : 'hidden';
      pl.style.fontSize = '';
      if (pl.offsetWidth > 2920) pl.style.fontSize = Math.floor(parseFloat(getComputedStyle(pl).fontSize) * 2920 / pl.offsetWidth) + 'px';
      const st = document.getElementById('strip');
      st.style.opacity = s.alpha === undefined ? 1 : s.alpha;
      st.style.transform = `translateY(${s.dy || 0}px)`;
    }, s, groups(s.units));
    await p.screenshot({ path: path.join(OUT, s.id + '.png'), omitBackground: true, clip: { x: 0, y: 0, width: 3000, height: 300 } });
    n++;
  }
  await b.close(); console.log('worker', WI, 'done', n);
})();
