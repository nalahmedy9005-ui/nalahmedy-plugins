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
function fontFace(family, file = displayFont()) {
  const vf = fs.readFileSync(file).subarray(0, 1024).includes('fvar') ? ';font-weight:100 1000' : '';   // خط متغير
  return `@font-face{font-family:${family};src:url(data:font/${/\.ttf$/i.test(file) ? 'ttf' : 'otf'};base64,${fs.readFileSync(file).toString('base64')})${vf}}`;
}
module.exports = { displayFont, fontFace, BUNDLED };
if (require.main === module) console.log(displayFont());
