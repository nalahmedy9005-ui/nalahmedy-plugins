// مسار كروم أو إيدج على ويندوز وماك ولينكس. CHROME_PATH (أو CHROME) يتقدم على الاكتشاف.
const fs = require('fs'), path = require('path'), os = require('os');
function findChrome() {
  const e = process.env, PF = e.ProgramFiles || 'C:/Program Files', PF86 = e['ProgramFiles(x86)'] || 'C:/Program Files (x86)';
  const LA = e.LOCALAPPDATA || path.join(os.homedir(), 'AppData', 'Local');
  const list = [e.CHROME_PATH, e.CHROME,
    ...[PF, PF86, LA].map(d => d + '/Google/Chrome/Application/chrome.exe'),
    ...[PF86, PF].map(d => d + '/Microsoft/Edge/Application/msedge.exe'),
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
    '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'];
  return list.find(p => p && fs.existsSync(p)) || null;
}
module.exports = findChrome;
if (require.main === module) console.log(findChrome() || '');
