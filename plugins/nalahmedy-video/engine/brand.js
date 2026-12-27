// هوية المشروع النشط لسكربتات Node. المصدر الوحيد للمنطق engine/brand.py، وهذا يستدعيه حتى لا يختلف الاثنان.
const path = require('path');
const { execFileSync } = require('child_process');
const NEUTRAL = { acc: '#4F8CFF', bg: '#101318', cream: '#F4F6FA', beige: '#8A93A3', name: '', handle: '' };

function brand(dir) {
  const args = [path.join(__dirname, 'brand.py'), ...(dir ? ['--dir', dir] : [])];
  let err;
  for (const py of [process.env.NV_PYTHON, 'python', 'python3', 'py'].filter(Boolean)) {
    try {
      const b = JSON.parse(execFileSync(py, args, { encoding: 'utf8', env: { ...process.env, PYTHONIOENCODING: 'utf-8' }, stdio: ['ignore', 'pipe', 'pipe'] }));
      const p = b.palette;
      return { acc: p.acc, bg: p.bg, cream: p.ink, beige: p.mut, name: b.name || '', handle: b.handle || '',
        displayFont: b.display_font_file || null, supportFont: b.support_font_file || null, captionFont: b.caption_font_file || null, latinFont: b.latin_font_file || null };
    } catch (e) { err = e; }
  }
  if (process.env.NV_BRAND_FILE) throw err;            // هوية محددة صراحة: لا نكمل بالمحايد بصمت
  console.error('⚠ تعذر قراءة الهوية، أستخدم التصميم المحايد');
  return { ...NEUTRAL };
}
module.exports = { brand, NEUTRAL };
