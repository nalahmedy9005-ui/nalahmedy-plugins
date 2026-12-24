// Machine settings shared by the explainer Node scripts. See nv_env.py.
const fs = require('fs'), path = require('path');

const isDir = p => { try { return fs.statSync(p).isDirectory(); } catch { return false; } };
const WORK = process.env.NV_WORK_DIR ? path.resolve(process.env.NV_WORK_DIR)
  : (process.platform === 'win32' && isDir('C:/nvwork') ? 'C:/nvwork' : process.cwd());

function chrome() {
  if (process.env.CHROME_PATH) return process.env.CHROME_PATH;
  const LA = process.env.LOCALAPPDATA || '', PF = process.env.ProgramFiles || 'C:/Program Files', P86 = process.env['ProgramFiles(x86)'] || 'C:/Program Files (x86)';
  const found = [
    path.join(PF, 'Google/Chrome/Application/chrome.exe'), path.join(P86, 'Google/Chrome/Application/chrome.exe'), path.join(LA, 'Google/Chrome/Application/chrome.exe'),
    path.join(PF, 'Microsoft/Edge/Application/msedge.exe'), path.join(P86, 'Microsoft/Edge/Application/msedge.exe'),
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
    '/usr/bin/google-chrome', '/usr/bin/chromium',
  ].find(p => fs.existsSync(p));
  if (!found) throw new Error('Chrome or Edge not found. Set CHROME_PATH.');
  return found;
}

function puppeteer() {
  try { return require(path.join(__dirname, '..', '..', 'engine', 'node_modules', 'puppeteer-core')); }
  catch { return require('puppeteer-core'); }
}

// Title and caption font: NV_FONT, the user's local fonts, then the bundled Cairo (see engine/user_font.js).
const { displayFont } = require('../../engine/user_font.js');

const { brand } = require('../../engine/brand.js');

module.exports = { WORK, chrome, puppeteer, displayFont, brand };
