// node end_card.js config.json outDir
// Four end card states as 3840x2160 PNG: subscribe, subscribed, bell on, next video.
// config: {"name","handle","photo","next_line","next_title"}
const fs = require('fs'), path = require('path');
const NV = require('./nv_env.js');
const pup = NV.puppeteer();
const [, , CF, OUT] = process.argv;
const B = NV.brand(path.dirname(path.resolve(CF)));
const cfg = JSON.parse(fs.readFileSync(CF, 'utf8'));
fs.mkdirSync(OUT, { recursive: true });
const font = fs.readFileSync(NV.displayFont()).toString('base64');
const ext = path.extname(cfg.photo).slice(1).toLowerCase().replace('jpg', 'jpeg');
const photo = `data:image/${ext};base64,` + fs.readFileSync(cfg.photo).toString('base64');
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
const css = `@font-face{font-family:K;font-weight:100 900;src:url(data:font/otf;base64,${font})}*{margin:0;padding:0;box-sizing:border-box}
html,body{width:3840px;height:2160px;overflow:hidden;background:${B.bg};direction:rtl;font-family:K,'Segoe UI',Arial;font-weight:800}
.bg{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 42%,${B.acc}33 0%,${B.bg} 62%)}
.dots{position:absolute;inset:0;background-image:radial-gradient(rgba(241,236,225,.07) 3px,transparent 3px);background-size:64px 64px}
.bar{position:absolute;left:50%;top:330px;transform:translateX(-50%);display:flex;align-items:center;gap:70px;background:#1d1a18;border:6px solid rgba(217,119,87,.6);border-radius:70px;padding:70px 110px;box-shadow:0 30px 90px rgba(0,0,0,.6)}
.pic{width:300px;height:300px;border-radius:50%;object-fit:cover;border:8px solid ${B.acc}}
.name{color:${B.cream};font-size:150px;line-height:1.1;white-space:nowrap}
.at{color:#E6DED0;opacity:.7;font:500 66px 'Segoe UI','Helvetica Neue',Arial;direction:ltr;margin-top:10px}
.btn{font-size:112px;padding:26px 90px 44px;border-radius:120px;white-space:nowrap}
.sub{background:#ff0000;color:#fff}.done{background:#3a3634;color:${B.cream}}
.bell{width:210px;height:210px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:#3a3634}
.bell.on{background:${B.acc};box-shadow:0 0 70px ${B.acc}}
.next{position:absolute;left:0;right:0;top:1120px;display:flex;flex-direction:column;align-items:center;gap:60px}
.t1{color:${B.cream};font-size:150px;line-height:1.25}
.t2{background:${B.acc};color:#fff;border:12px solid #fff;transform:rotate(-2deg);font-size:290px;line-height:1.2;padding:0 130px 60px;border-radius:40px;white-space:nowrap}`;
const bell = `<svg width="120" height="120" viewBox="0 0 24 24" fill="#fff"><path d="M12 22a2.5 2.5 0 0 0 2.45-2h-4.9A2.5 2.5 0 0 0 12 22zm7-6v-5a7 7 0 0 0-5.5-6.84V3.5a1.5 1.5 0 0 0-3 0v.66A7 7 0 0 0 5 11v5l-2 2v1h18v-1l-2-2z"/></svg>`;
const page = (sub, on, next) => `<html><head><meta charset="utf-8"><style>${css}</style></head><body><div class="bg"></div><div class="dots"></div>
<div class="bar"><img class="pic" src="${photo}"><div><div class="name">${esc(cfg.name)}</div><div class="at">${esc(cfg.handle)}</div></div>
<div class="btn ${sub ? 'done' : 'sub'}">${sub ? 'مشترك' : 'اشتراك'}</div><div class="bell ${on ? 'on' : ''}">${bell}</div></div>
${next ? `<div class="next"><div class="t1">${esc(cfg.next_line)}</div><div class="t2">${esc(cfg.next_title)}</div></div>` : ''}</body></html>`;
(async () => {
  const b = await pup.launch({ executablePath: NV.chrome(), headless: 'new', args: ['--force-device-scale-factor=1'] });
  const p = await b.newPage(); await p.setViewport({ width: 3840, height: 2160 });
  for (const [n, s, o, x] of [['e0', 0, 0, 0], ['e1', 1, 0, 0], ['e2', 1, 1, 0], ['e3', 1, 1, 1]]) {
    await p.setContent(page(s, o, x)); await p.evaluate(() => document.fonts.ready);
    await new Promise(r => setTimeout(r, 300));
    await p.screenshot({ path: path.join(OUT, n + '.png') }); console.log(n);
  }
  await b.close();
})();
