#!/usr/bin/env node
/* يرسم الكفرات من spec.json: node render_cover.js <spec.json>
   spec = { out: "<مجلد>", name: "اسم", covers: [ {fmt:'9x16'|'3x4'|'yt', file:'اسم.png', ...خيارات cover.js} ] } */
const fs = require('fs'), path = require('path'), { pathToFileURL } = require('url');
function pup() { for (const p of [process.env.PUPPETEER_PATH, path.join(__dirname, '..', 'node_modules/puppeteer-core'), 'puppeteer-core']) { if (!p) continue; try { return require(p); } catch (e) { } } throw new Error('ثبّت puppeteer-core: npm install --prefix <engine>'); }
function chrome() {
  if (process.env.CHROME_PATH) return process.env.CHROME_PATH; const LA = process.env.LOCALAPPDATA || '', PF = process.env.ProgramFiles || 'C:/Program Files', PF86 = process.env['ProgramFiles(x86)'] || '';
  for (const c of [PF + '/Google/Chrome/Application/chrome.exe', LA + '/Google/Chrome/Application/chrome.exe', PF86 + '/Microsoft/Edge/Application/msedge.exe', PF + '/Microsoft/Edge/Application/msedge.exe',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/chromium']) if (c && fs.existsSync(c)) return c;
  throw new Error('ما لقيت كروم — حدّد CHROME_PATH');
}
const S = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const url = f => f ? pathToFileURL(path.resolve(path.dirname(process.argv[2]), f)).href : null;
(async () => {
  const br = await pup().launch({ executablePath: chrome(), headless: true, args: ['--allow-file-access-from-files', '--force-color-profile=srgb', '--font-render-hinting=none'] });
  const pg = await br.newPage(); pg.on('pageerror', e => console.error('[cover] ' + e.message));
  await pg.setViewport({ width: 1920, height: 1920, deviceScaleFactor: 1 });
  await pg.goto(pathToFileURL(path.join(__dirname, 'cover.html')).href, { waitUntil: 'load' });
  const UF = require('../user_font.js');
  await pg.addStyleTag({ content: UF.fontFace('T', UF.displayFont(path.dirname(path.resolve(process.argv[2])))) });   // خط الهوية النشطة، وإلا Cairo
  await pg.evaluate(() => document.fonts.ready);
  fs.mkdirSync(S.out, { recursive: true });
  for (const c of S.covers) {
    const spec = { ...c, person: url(c.person), card: c.card ? { ...c.card, image: url(c.card.image) } : null, theme: { ...require('../brand.js').brand(path.dirname(path.resolve(process.argv[2]))), ...(S.theme || {}) } };
    const d = await pg.evaluate(async s => await window.render(s), spec);
    const f = path.join(S.out, c.file); fs.writeFileSync(f, Buffer.from(d.split(',')[1], 'base64')); console.log('✓', c.file);
  }
  await br.close();
})().catch(e => { console.error('⛔', e.message); process.exit(1); });
