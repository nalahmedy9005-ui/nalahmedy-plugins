// Renders transparent 3840x2160 PNG overlays from overlays.json with headless Chrome.
// node render.js overlays.json outdir
const fs = require('fs'), path = require('path');
const NV = require('../../nv_env.js');
const puppeteer = NV.puppeteer();
const specs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const out = process.argv[3];
const dir = __dirname.replace(/\\/g, '/');
const B = NV.brand(process.cwd()), O = B.acc, D = B.bg, C = B.cream;

const css = `
${require('../../../../engine/user_font.js').fontFace('T')}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:3840px;height:2160px;background:transparent;overflow:hidden;font-family:T,'Segoe UI';direction:rtl}
.k{display:inline-block;direction:ltr;font-family:'Segoe UI';font-weight:700;background:${O};color:#fff;border-radius:18px;padding:6px 30px;margin:0 10px;font-size:.78em;box-shadow:0 8px 0 rgba(0,0,0,.35)}
.en{direction:ltr;unicode-bidi:isolate;font-family:'Segoe UI';font-weight:700}
`;
// [Ctrl + B] -> keycap ; {Retime Controls} -> english isolate
const fmt = s => s.replace(/\[([^\]]+)\]/g, '<span class="k">$1</span>').replace(/\{([^}]+)\}/g, '<span class="en">$1</span>');

function html(s) {
  switch (s.type) {
    case 'callout': return `<div style="position:absolute;left:0;right:0;${s.top ? 'top:250px' : 'bottom:90px'};text-align:center">
      <div style="display:inline-block;background:rgba(20,20,20,.93);color:${C};font-size:96px;line-height:1.35;padding:34px 80px 40px;border-radius:40px;border:5px solid ${O};box-shadow:0 20px 60px rgba(0,0,0,.6)">${fmt(s.text)}</div></div>`;
    case 'tag': return `<div style="position:absolute;top:120px;right:140px;transform:rotate(-3deg);background:${O};color:#fff;border:8px solid #fff;font-size:150px;padding:10px 70px 30px;border-radius:24px;box-shadow:0 20px 50px rgba(0,0,0,.5)">${fmt(s.text)}</div>`;
    case 'chapter': return `<div style="position:absolute;top:70px;left:70px;direction:rtl;display:flex;gap:24px;align-items:center;background:rgba(20,20,20,.9);border:4px solid ${O};border-radius:60px;padding:14px 50px 22px 24px;color:${C};font-size:76px">
      <span style="background:${O};color:#fff;border-radius:50%;width:96px;height:96px;display:inline-flex;align-items:center;justify-content:center;font-family:'Segoe UI';font-weight:800;font-size:58px">${s.num}</span>${fmt(s.text)}</div>`;
    case 'title': return `<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 40%,#2a211d,${D} 70%);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:70px">
      <div style="color:${C};font-size:330px;line-height:1">${s.t1}</div>
      <div style="background:${O};color:#fff;border:10px solid #fff;transform:rotate(-2deg);font-size:210px;padding:10px 90px 50px;border-radius:30px">${fmt(s.t2)}</div></div>`;
    case 'yt': { // youtube-style page; player hole at x240 y150 w2400 h1350
      const like = s.like ? O : '#272727', sub = s.sub, bell = s.bell;
      return `<div style="position:absolute;inset:0;background:#0f0f0f;clip-path:polygon(0 0,100% 0,100% 100%,0 100%,0 0,240px 150px,240px 1500px,2640px 1500px,2640px 150px,240px 150px)"></div>
      <div style="position:absolute;left:240px;top:150px;width:2400px;height:1350px;border-radius:36px;box-shadow:0 0 0 6px #2a2a2a"></div>
      <div style="position:absolute;left:240px;top:1550px;width:2400px;color:#f1f1f1;font-size:92px;direction:rtl">${fmt(s.title)}</div>
      <div style="position:absolute;left:240px;top:1720px;width:2400px;display:flex;direction:rtl;align-items:center;gap:40px">
        <img src="file:///${dir}/avatar.jpg" style="width:150px;height:150px;border-radius:50%">
        <div style="color:#f1f1f1;font-size:70px">${B.name}<div style="color:#aaa;font-size:48px;font-family:'Segoe UI'">${B.handle}</div></div>
        <div style="background:${sub ? '#272727' : '#f1f1f1'};color:${sub ? '#f1f1f1' : '#0f0f0f'};border-radius:80px;padding:22px 60px 34px;font-size:66px;margin-right:30px">${sub ? 'مشترك' : 'اشتراك'}</div>
        <div style="width:150px;height:150px;border-radius:50%;background:${bell ? O : '#272727'};display:flex;align-items:center;justify-content:center;font-size:84px;${bell ? 'transform:rotate(-14deg)' : ''}">🔔</div>
        <div style="flex:1"></div>
        <div style="background:${like};border-radius:80px;padding:24px 70px;font-size:84px;color:#fff;display:flex;gap:30px;align-items:center;font-family:'Segoe UI';direction:ltr;${s.like ? 'transform:scale(1.12)' : ''}">👍 <span style="font-size:62px">${s.like ? '12K' : '11K'}</span></div>
        <div style="background:#272727;border-radius:80px;padding:24px 60px;font-size:72px;color:#fff">↗ مشاركة</div>
      </div>
      ${[0, 1, 2, 3, 4].map(i => `<div style="position:absolute;left:2720px;top:${150 + i * 400}px;display:flex;gap:30px;direction:rtl">
        <div style="width:560px;height:315px;border-radius:24px;background:linear-gradient(135deg,#3a2a24,#1d1d1d)"></div>
        <div style="width:380px"><div style="height:44px;background:#2a2a2a;border-radius:10px;margin:14px 0"></div><div style="height:44px;width:70%;background:#2a2a2a;border-radius:10px"></div></div></div>`).join('')}`;
    }
    case 'claude': return `<div style="position:absolute;right:120px;bottom:330px;display:flex;align-items:center;gap:40px;direction:rtl">
      <svg width="230" height="230" viewBox="-50 -50 100 100">${Array.from({length: 12}, (_, i) => `<rect x="-5" y="-46" width="10" height="34" rx="5" fill="${O}" transform="rotate(${i * 30})"/>`).join('')}</svg>
      <div style="background:${C};color:${D};font-size:100px;padding:34px 70px 50px;border-radius:60px 60px 60px 10px;box-shadow:0 20px 50px rgba(0,0,0,.5)">${fmt(s.text)}</div></div>`;
    case 'endtext': return `<div style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(20,20,20,.92) 0%,rgba(20,20,20,.7) 30%,rgba(20,20,20,0) 40%)"></div>
      <div style="position:absolute;left:90px;top:480px;width:1200px;display:flex;flex-direction:column;gap:60px;align-items:flex-start;direction:rtl">
        <div style="color:${C};font-size:112px;line-height:1.2">${fmt(s.t1)}</div>
        <div style="background:${O};color:#fff;border:10px solid #fff;transform:rotate(-2deg);font-size:140px;padding:0 70px 34px;border-radius:30px">${fmt(s.t2)}</div>
        <div style="color:${C};font-size:86px">${fmt(s.t3)}</div>
        <div style="display:flex;gap:40px;direction:rtl"><div style="background:#f1f1f1;color:#0f0f0f;border-radius:90px;padding:20px 80px 40px;font-size:100px">اشتراك</div><div style="width:170px;height:170px;border-radius:50%;background:${O};display:flex;align-items:center;justify-content:center;font-size:96px">🔔</div></div>
      </div>`;
    case 'end': return `<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 70% 50%,${O}33,${D} 65%)"></div>
      <img src="file:///${dir}/person_cut.png" style="position:absolute;right:260px;bottom:0;height:2000px;filter:drop-shadow(0 0 0 ${O}) drop-shadow(14px 0 0 ${O}) drop-shadow(-14px 0 0 ${O}) drop-shadow(0 -14px 0 ${O}) drop-shadow(0 0 60px ${O})">
      <div style="position:absolute;left:220px;top:380px;width:1900px;display:flex;flex-direction:column;gap:90px;align-items:flex-start;direction:rtl">
        <div style="color:${C};font-size:150px;line-height:1.2">${fmt(s.t1)}</div>
        <div style="background:${O};color:#fff;border:10px solid #fff;transform:rotate(-2deg);font-size:170px;padding:0 80px 40px;border-radius:30px">${fmt(s.t2)}</div>
        <div style="color:${C};font-size:110px">${fmt(s.t3)}</div>
        <div style="display:flex;gap:40px;direction:rtl"><div style="background:#f1f1f1;color:#0f0f0f;border-radius:90px;padding:20px 80px 40px;font-size:100px">اشتراك</div><div style="width:170px;height:170px;border-radius:50%;background:${O};display:flex;align-items:center;justify-content:center;font-size:96px">🔔</div></div>
      </div>`;
  }
}

(async () => {
  const b = await puppeteer.launch({executablePath: NV.chrome(), args: ['--allow-file-access-from-files']});
  const p = await b.newPage(); await p.setViewport({width: 3840, height: 2160});
  const all = specs.flatMap(s => s.type === 'callout' ? [s, {...s, id: s.id + '_top', top: true}] : [s]);
  for (const s of all) {
    fs.writeFileSync(path.join(__dirname, '_tmp.html'), `<html><head><meta charset="utf-8"><style>${css}</style></head><body>${html(s)}</body></html>`);
    await p.goto('file:///' + dir + '/_tmp.html', {waitUntil: 'load'});
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({path: path.join(out, s.id + '.png'), omitBackground: true});
  }
  await b.close(); console.log('rendered', specs.length);
})();
