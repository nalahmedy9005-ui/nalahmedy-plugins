#!/usr/bin/env node
/* يرسم عناصر الموشن (kit/kit.js) فريم فريم بخلفية شفافة ← ProRes 4444 بقناة شفافية (كاب كت ودافنشي يقبلونها طبقة فوق اللقطات)
   node render_overlays.js <jobs.json> <outDir> [video|stills] [name]
   jobs.json = { W, H, fps, theme?, overlays: [{name, type, dur, ...params}] } */
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process'), { pathToFileURL } = require('url');
const [jobsFile, outDir, mode = 'video', only] = process.argv.slice(2);
function pup() {
  for (const p of [process.env.PUPPETEER_PATH, path.join(__dirname, 'node_modules/puppeteer-core'), 'puppeteer-core']) {
    if (!p) continue; try { return require(p); } catch (e) { }
  }
  throw new Error('ما لقيت puppeteer-core — ثبّته: npm install --prefix <مجلد engine>');
}
function chrome() {
  if (process.env.CHROME_PATH) return process.env.CHROME_PATH; const LA = process.env.LOCALAPPDATA || '', PF = process.env.ProgramFiles || 'C:/Program Files', PF86 = process.env['ProgramFiles(x86)'] || '';
  for (const c of [PF + '/Google/Chrome/Application/chrome.exe', LA + '/Google/Chrome/Application/chrome.exe', PF86 + '/Microsoft/Edge/Application/msedge.exe', PF + '/Microsoft/Edge/Application/msedge.exe',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/chromium']) if (c && fs.existsSync(c)) return c;
  throw new Error('ما لقيت كروم — حدّد CHROME_PATH');
}
const J = JSON.parse(fs.readFileSync(jobsFile, 'utf8')), W = J.W || 1920, H = J.H || 1080, FPS = J.fps || 30;
const angle = process.platform === 'win32' ? 'd3d11' : process.platform === 'darwin' ? 'metal' : 'gl';
(async () => {
  const br = await pup().launch({ executablePath: chrome(), headless: true, args: ['--allow-file-access-from-files', '--force-color-profile=srgb', '--font-render-hinting=none', ...(process.getuid && process.getuid() === 0 ? ['--no-sandbox'] : []), `--use-angle=${angle}`, '--hide-scrollbars'] });
  const pg = await br.newPage(); pg.on('pageerror', e => console.error('[kit] ' + e.message)); pg.on('console', m => { if (m.type() === 'error') console.error('[kit] ' + m.text()); });
  await pg.setViewport({ width: W, height: H, deviceScaleFactor: 1 });
  await pg.goto(pathToFileURL(path.join(__dirname, 'kit', 'kit.html')).href, { waitUntil: 'load' });
  await pg.addStyleTag({ content: require('./user_font.js').fontFace('T', require('./user_font.js').displayFont(path.dirname(path.resolve(process.argv[2])))) });   // خط المستخدم، وإلا Cairo
  await require('./user_font.js').installLatin(pg, path.dirname(path.resolve(process.argv[2])));
  fs.mkdirSync(outDir, { recursive: true });
  for (const o of J.overlays) {
    if (only && o.name !== only) continue;
    const marks = await pg.evaluate(async o => await window.setup(o), { ...o, W, H, theme: { ...require('./brand.js').brand(path.dirname(path.resolve(jobsFile))), ...(J.theme || {}) } });
    const N = Math.round(o.dur * FPS);
    if (mode === 'stills') {
      for (const f of (o.stills || [.3, .6, .9])) { const d = await pg.evaluate(t => window.frame(t), Math.round(N * f) / FPS); fs.writeFileSync(path.join(outDir, `${o.name}_${Math.round(f * 100)}.png`), Buffer.from(d.split(',')[1], 'base64')); }
      console.log('✓', o.name, 'لقطات', JSON.stringify(marks)); continue;
    }
    const dir = path.join(outDir, '_frames_' + o.name); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
    const t0 = Date.now();
    for (let i = 0; i < N; i++) { const d = await pg.evaluate(t => window.frame(t), i / FPS); fs.writeFileSync(path.join(dir, String(i).padStart(5, '0') + '.png'), Buffer.from(d.split(',')[1], 'base64')); }
    const out = path.join(outDir, o.name + '.mov');
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(FPS), '-i', path.join(dir, '%05d.png'), '-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-vendor', 'apl0', '-alpha_bits', '16', out]);
    fs.rmSync(dir, { recursive: true, force: true });
    console.log(`✓ ${o.name}.mov  ${N} فريم  ${((Date.now() - t0) / 1000).toFixed(1)}ث`, JSON.stringify(marks));
  }
  await br.close();
})().catch(e => { console.error('⛔', e.stack || e.message); process.exit(1); });
