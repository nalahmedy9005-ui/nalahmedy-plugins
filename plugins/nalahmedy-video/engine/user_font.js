// خط العناوين: NV_FONT ← خطوط المستخدم المحلية ← خطوط النظام ← Cairo المشحون (OFL). لا يتوقف الشغل لو الخط ناقص.
const fs = require('fs'), path = require('path'), os = require('os');
const NAMES = ['display.otf', 'display.ttf', 'KOMission-Black.otf', 'tajarib.otf', 'Elgharib-Tajarib-Taweel-Bold.otf'];
const BUNDLED = path.join(__dirname, 'kit', 'fonts', 'Cairo-VF.ttf');
function dirs() {
  const h = os.homedir(), LA = process.env.LOCALAPPDATA;
  return [process.env.NV_FONTS_DIR, path.join(h, '.nalahmedy', 'fonts'), path.join(__dirname, 'kit', 'fonts'),
    LA && path.join(LA, 'Microsoft', 'Windows', 'Fonts'), process.platform === 'win32' && path.join(process.env.WINDIR || 'C:/Windows', 'Fonts'),
    path.join(h, 'Library', 'Fonts'), '/Library/Fonts', path.join(h, '.local', 'share', 'fonts'), '/usr/share/fonts'].filter(Boolean);
}
const isFile = p => { try { return fs.statSync(p).isFile(); } catch { return false; } };
function displayFont() {
  if (process.env.NV_FONT) { if (isFile(process.env.NV_FONT)) return process.env.NV_FONT; console.error('⚠ NV_FONT غير موجود، أستخدم البديل: ' + process.env.NV_FONT); }
  for (const d of dirs()) for (const n of NAMES) if (isFile(path.join(d, n))) return path.join(d, n);
  return BUNDLED;
}
function fontFace(family, file = displayFont()) {
  const vf = path.resolve(file) === path.resolve(BUNDLED) ? ';font-weight:200 1000' : '';
  return `@font-face{font-family:${family};src:url(data:font/${/\.ttf$/i.test(file) ? 'ttf' : 'otf'};base64,${fs.readFileSync(file).toString('base64')})${vf}}`;
}
module.exports = { displayFont, fontFace, BUNDLED };
if (require.main === module) console.log(displayFont());
