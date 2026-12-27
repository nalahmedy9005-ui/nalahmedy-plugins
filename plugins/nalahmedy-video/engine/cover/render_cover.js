#!/usr/bin/env node
/* يرسم الكفرات من spec.json: node render_cover.js <spec.json>
   spec = { out: "<مجلد>", name: "اسم", covers: [ {fmt:'9x16'|'3x4'|'yt', file:'اسم.png', ...خيارات cover.js} ] } */
const fs = require('fs'), path = require('path'), { pathToFileURL } = require('url');
function pup() { for (const p of [process.env.PUPPETEER_PATH, path.join(__dirname, '..', 'node_modules/puppeteer-core'), 'puppeteer-core']) { if (!p) continue; try { return require(p); } catch (e) { } } throw new Error('ثبّت puppeteer-core: npm install --prefix <engine>'); }
function chrome() {
  const c = require('../find_chrome.js')(); if (c) return c;
  throw new Error('ما لقيت كروم — حدّد CHROME_PATH');
}
const S = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const url = f => f ? pathToFileURL(path.resolve(path.dirname(process.argv[2]), f)).href : null;
(async () => {
  const br = await pup().launch({ executablePath: chrome(), headless: true, args: ['--allow-file-access-from-files', '--force-color-profile=srgb', '--font-render-hinting=none', ...(process.getuid && process.getuid() === 0 ? ['--no-sandbox'] : [])] });
  const pg = await br.newPage(); pg.on('pageerror', e => console.error('[cover] ' + e.message));
  await pg.setViewport({ width: 1920, height: 1920, deviceScaleFactor: 1 });
  await pg.goto(pathToFileURL(path.join(__dirname, 'cover.html')).href, { waitUntil: 'load' });
  const UF = require('../user_font.js');
  await pg.addStyleTag({ content: UF.fontFace('T', UF.displayFont(path.dirname(path.resolve(process.argv[2])))) });   // خط الهوية النشطة، وإلا Cairo
  const SF = require('../brand.js').brand(path.dirname(path.resolve(process.argv[2]))).supportFont;
  if (SF && fs.existsSync(SF)) await pg.addStyleTag({ content: UF.fontFace('S', SF) });   // الخط المساند للهوية
  const DIR = path.dirname(path.resolve(process.argv[2])); await UF.installLatin(pg, DIR); if (SF && fs.existsSync(SF)) await UF.installLatin(pg, DIR, 'LS', 'S', 700);
  await pg.evaluate(() => document.fonts.ready);
  const OUT = path.resolve(path.dirname(path.resolve(process.argv[2])), S.out);   // النسبي من مجلد spec مثل cover.py
  fs.mkdirSync(OUT, { recursive: true });
  for (const c of S.covers) {
    const spec = { ...c, support: !!(SF && fs.existsSync(SF)), person: url(c.person), card: c.card ? { ...c.card, image: url(c.card.image) } : null, theme: { ...require('../brand.js').brand(path.dirname(path.resolve(process.argv[2]))), ...(S.theme || {}) } };
    const d = await pg.evaluate(async s => await window.render(s), spec);
    const f = path.join(OUT, c.file); fs.writeFileSync(f, Buffer.from(d.split(',')[1], 'base64')); console.log('✓', c.file);
  }
  await br.close();
})().catch(e => { console.error('⛔', e.message); process.exit(1); });
