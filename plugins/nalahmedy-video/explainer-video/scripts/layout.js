// static layout layers (4K): background with card + cam box frames, iPhone frame parts
const NV = require('./nv_env.js');
const pup = NV.puppeteer();
const fs = require('fs');
const font = fs.readFileSync(require('path').join(__dirname, '../../engine/kit/fonts/tajarib.otf')).toString('base64');
const CARD = { x: 48, y: 48, w: 2995, h: 1685 }, BOX = { x: 3052, y: 1372, s: 740 };
const PH = { cx: 1545, cy: 890, sw: 718, sh: 1560, bz: 48, r: 100 };
const css = `@font-face{font-family:Tj;src:url(data:font/otf;base64,${font});} html,body{margin:0;background:transparent;width:3840px;height:2160px;overflow:hidden}`;
const BG = `<div style="position:absolute;inset:0;background:#141414"></div>
<div style="position:absolute;inset:0;background:radial-gradient(1400px 900px at 3500px 300px, rgba(217,119,87,.16), transparent 70%),radial-gradient(1600px 1000px at 300px 2100px, rgba(217,119,87,.10), transparent 70%)"></div>
<div style="position:absolute;inset:0;opacity:.07;background-image:radial-gradient(#F1ECE1 1.6px, transparent 1.8px);background-size:44px 44px"></div>
<div style="position:absolute;left:${CARD.x - 6}px;top:${CARD.y - 6}px;width:${CARD.w + 12}px;height:${CARD.h + 12}px;border-radius:34px;background:#0c0c0c;box-shadow:0 30px 90px rgba(0,0,0,.65), 0 0 0 4px rgba(217,119,87,.55)"></div>
<div style="position:absolute;left:${BOX.x - 8}px;top:${BOX.y - 8}px;width:${BOX.s + 16}px;height:${BOX.s + 16}px;border-radius:40px;background:linear-gradient(160deg,#2a211d,#121212);box-shadow:0 30px 80px rgba(0,0,0,.6), 0 0 0 6px #D97757, 0 0 60px rgba(217,119,87,.45)"></div>
<div style="position:absolute;left:${BOX.x}px;top:${BOX.y + BOX.s + 4}px;width:${BOX.s}px;text-align:center;font-family:Tj;font-size:0px"></div>`;
const phx = PH.cx - PH.sw / 2 - PH.bz, phy = PH.cy - PH.sh / 2 - PH.bz;
const DIM = `<div style="position:absolute;left:${CARD.x}px;top:${CARD.y}px;width:${CARD.w}px;height:${CARD.h}px;border-radius:28px;background:rgba(10,10,10,.72)"></div>
<div style="position:absolute;left:${phx - 40}px;top:${phy - 40}px;width:${PH.sw + 2 * PH.bz + 80}px;height:${PH.sh + 2 * PH.bz + 80}px;border-radius:${PH.r + PH.bz + 40}px;background:radial-gradient(closest-side, rgba(217,119,87,.35), transparent)"></div>`;
const BEZEL = `<div style="position:absolute;left:${phx}px;top:${phy}px;width:${PH.sw + 2 * PH.bz}px;height:${PH.sh + 2 * PH.bz}px;border-radius:${PH.r + PH.bz}px;box-sizing:border-box;border:${PH.bz}px solid #1b1b1d;box-shadow:0 0 0 5px #3a3a3e, 0 40px 100px rgba(0,0,0,.7)"></div>
<div style="position:absolute;left:${PH.cx - 120}px;top:${phy + PH.bz + 22}px;width:240px;height:66px;border-radius:33px;background:#000"></div>`;
const MASK = `<div style="position:absolute;left:0;top:0;width:${PH.sw}px;height:${PH.sh}px;border-radius:${PH.r}px;background:#fff"></div>`;
(async () => {
  const b = await pup.launch({ executablePath: NV.chrome(), headless: 'new' });
  const p = await b.newPage(); await p.setViewport({ width: 3840, height: 2160 });
  for (const [n, h, w, hh] of [['bg', BG, 3840, 2160], ['bg_plain', BG.split(`<div style="position:absolute;left:${CARD.x - 6}px`)[0], 3840, 2160], ['phone_dim', DIM, 3840, 2160], ['phone_bezel', BEZEL, 3840, 2160], ['phone_mask', MASK, PH.sw, PH.sh]]) {
    await p.setContent(`<html><head><style>${css}</style></head><body>${h}</body></html>`); await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: `${NV.WORK}/layers/${n}.png`, omitBackground: !n.startsWith('bg'), clip: { x: 0, y: 0, width: w, height: hh } });
  }
  await b.close(); console.log('ok', JSON.stringify({ phone_screen: { x: PH.cx - PH.sw / 2, y: PH.cy - PH.sh / 2, w: PH.sw, h: PH.sh } }));
})();
