// خط العناوين: NV_FONT ← خط الهوية النشطة ← display.otf/ttf بجهاز المستخدم ← Cairo المشحون (OFL). لا يتوقف الشغل لو الخط ناقص.
// البلقن ما يختار خطًا شخصيًا بالاسم: أي خط خاص يجي من ملف هوية المشروع (engine/brand.py).
const fs = require('fs'), path = require('path'), os = require('os');
const NAMES = ['display.otf', 'display.ttf'];
const KIT_FONT = path.join(__dirname, 'kit', 'fonts', 'tajarib.otf');   // ملف يحطه المستخدم بنفسه (اختياري)
const { brand } = require('./brand.js');
const BUNDLED = path.join(__dirname, 'kit', 'fonts', 'Cairo-VF.ttf');
function dirs() {
  const h = os.homedir(), LA = process.env.LOCALAPPDATA;
  return [process.env.NV_FONTS_DIR, path.join(h, '.nalahmedy', 'fonts'), path.join(__dirname, 'kit', 'fonts'),
    LA && path.join(LA, 'Microsoft', 'Windows', 'Fonts'), process.platform === 'win32' && path.join(process.env.WINDIR || 'C:/Windows', 'Fonts'),
    path.join(h, 'Library', 'Fonts'), '/Library/Fonts', path.join(h, '.local', 'share', 'fonts'), '/usr/share/fonts'].filter(Boolean);
}
const isFile = p => { try { return fs.statSync(p).isFile(); } catch { return false; } };
function displayFont(dir = process.cwd(), role = 'display') {
  if (process.env.NV_FONT) { if (isFile(process.env.NV_FONT)) return process.env.NV_FONT; console.error('⚠ NV_FONT غير موجود، أستخدم البديل: ' + process.env.NV_FONT); }
  const B = brand(dir), own = (role === 'support' && B.supportFont) || (role === 'caption' && B.captionFont) || B.displayFont;
  if (own && isFile(own)) return own;
  for (const d of dirs()) for (const n of NAMES) if (isFile(path.join(d, n))) return path.join(d, n);
  return isFile(KIT_FONT) ? KIT_FONT : BUNDLED;
}
function fontFace(family, file = displayFont(), extra = '') {
  const vf = fs.readFileSync(file).subarray(0, 1024).includes('fvar') ? ';font-weight:100 1000' : '';   // خط متغير
  return `@font-face{font-family:${family};src:url(data:font/${/\.ttf$/i.test(file) ? 'ttf' : 'otf'};base64,${fs.readFileSync(file).toString('base64')})${extra || vf}}`;
}
/* الحروف اللاتينية الناقصة من خط الهوية (كثير من خطوط العناوين العربية بلا A-Z): خط لاتيني واحد بنفس الثقل وبحجم أرقام الخط الأصلي،
   بدل ما يختار المتصفح خطًا من النظام. latin_font بملف الهوية، وإلا Inter المشحون (OFL). الحروف الموجودة بالخط الأصلي ما تتغير. */
const LATIN = path.join(__dirname, 'kit', 'fonts', 'Inter-VF.ttf');
async function installLatin(pg, dir, family = 'L', base = 'T', weight = 900) {
  const own = brand(dir).latinFont, file = own && isFile(own) ? own : LATIN, probe = family + '0';
  await pg.addStyleTag({ content: fontFace(probe, file, `;font-weight:${weight}`) });
  const k = await pg.evaluate(async (base, probe, w) => {
    const X = document.createElement('canvas').getContext('2d');
    const h = async f => { try { await document.fonts.load(`${w} 200px ${f}`, '5'); } catch (e) { } X.font = `${w} 200px ${f}`; return X.measureText('5').actualBoundingBoxAscent; };
    const a = await h(base), b = await h(probe); return a > 0 && b > 0 ? Math.min(1.25, Math.max(.85, a / b)) : 1;
  }, base, probe, weight);
  await pg.addStyleTag({ content: fontFace(family, file, `;font-weight:${weight};size-adjust:${(k * 100).toFixed(1)}%`) });
}
module.exports = { displayFont, fontFace, installLatin, BUNDLED };
if (require.main === module) console.log(displayFont());
