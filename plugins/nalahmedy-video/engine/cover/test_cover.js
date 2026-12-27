#!/usr/bin/env node
/* اختبار الكفر: نقاط وذيول الحروف تبقى داخل الشريحة والصندوق مع كل خط، والحروف اللاتينية الناقصة تنرسم بخط البلجن مو بخط النظام.
   node engine/cover/test_cover.js [ملف خط إضافي ...] */
const fs = require('fs'), path = require('path'), { pathToFileURL } = require('url');
process.env.NV_BRAND_FILE = 'none';
const UF = require('../user_font.js');
const pup = [process.env.PUPPETEER_PATH, path.join(__dirname, '..', 'node_modules/puppeteer-core'), path.join(__dirname, '..', '..', 'node_modules/puppeteer-core'), 'puppeteer-core']
  .reduce((m, p) => { if (m || !p) return m; try { return require(p); } catch (e) { return m; } }, null);
if (!pup) { console.error('ثبّت puppeteer-core: python setup_check.py --install'); process.exit(1); }
const dir = path.join(__dirname, '..', '..', 'video-ad-editor', 'motion', 'fonts');
const fonts = [...fs.readdirSync(dir).filter(f => /\.(ttf|otf)$/i.test(f) && !/^Inter/.test(f)).map(f => path.join(dir, f)), ...process.argv.slice(2)];
(async () => {
  const br = await pup.launch({ executablePath: require('../find_chrome.js')(), headless: true, args: ['--allow-file-access-from-files', '--font-render-hinting=none', ...(process.getuid && process.getuid() === 0 ? ['--no-sandbox'] : [])] });
  let bad = 0, grew = 0;
  await Promise.all(fonts.map(async file => {
    const pg = await br.newPage(); await pg.goto(pathToFileURL(path.join(__dirname, 'cover.html')).href);
    await pg.addStyleTag({ content: UF.fontFace('T', file) }); await UF.installLatin(pg, __dirname);
    for (const fmt of ['9x16', '3x4', 'yt']) for (const text of ['عملي', 'يحيي علي', 'قصص وقوي']) {
      const r = await pg.evaluate(async (fmt, text) => { await window.render({ fmt, title1: 'اختبار', title2: text, chip: { text } }); return window.LAST; }, fmt, text);
      for (const [k, b] of Object.entries(r)) {
        const ok = b.top < b.inkTop && b.bot > b.inkBot && b.inkBot > b.inkTop;
        if (b.bot > b.size * .7751 && k === 'chip') grew++;
        if (!ok) { bad++; console.log(`❌ ${path.basename(file)} ${fmt} ${k} «${text}»: الحبر خارج الصندوق`); }
      }
    }
    await pg.close();
  }));
  // خط بلا لاتيني: نزيل A-Z من خط مشحون بـunicode-range، ونقارن الرسم بخط Inter نفسه
  const pg = await br.newPage(); await pg.goto(pathToFileURL(path.join(__dirname, 'cover.html')).href);
  await pg.addStyleTag({ content: UF.fontFace('T', path.join(dir, 'Lalezar-Regular.ttf')).replace(/}$/, ';unicode-range:U+0600-06FF,U+0030-0039}') }); await UF.installLatin(pg, __dirname);
  const lat = await pg.evaluate(async () => {
    const X = document.createElement('canvas').getContext('2d'), w = async f => { await document.fonts.load(`700 200px ${f}`, 'Claude 5'); X.font = `700 200px ${f}`; return X.measureText('Claude').width; };
    return { mixed: await w('T, L, C'), latin: await w('L'), cairo: await w('C') };
  });
  if (Math.abs(lat.mixed - lat.latin) > .5 || Math.abs(lat.mixed - lat.cairo) < 1) { bad++; console.log('❌ الحروف اللاتينية ما انرسمت بالخط المساند', lat); }
  await br.close();
  if (!grew) { bad++; console.log('❌ الاختبار ما غطى خطًا تنزل نقاطه تحت الشريحة القديمة'); }
  console.log(bad ? `${bad} فشل` : `OK: ${fonts.length} خطوط، ${grew} حالة احتاجت شريحة أطول، واللاتيني من خط البلجن`); process.exit(bad ? 1 : 0);
})().catch(e => { console.error(e.message); process.exit(1); });
