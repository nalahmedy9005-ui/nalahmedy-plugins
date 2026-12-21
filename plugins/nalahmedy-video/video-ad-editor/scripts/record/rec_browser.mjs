// يصوّر لقطات المتصفح: الموقع الحي، التطبيق داخل إطار جوال، ومشاهد الصقر الثلاثة.
// كروم بملف مستخدم مؤقت (بدون بيانات شخصية) + تحكم CDP + تسجيل ddagrab لكل لقطة.
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const R = (process.env.NV_PROJECT || path.join(os.homedir(), 'nv_long')).replace(/\\/g, '/');   // مجلد مشروعك
const UI = path.join(path.dirname(fileURLToPath(import.meta.url)), 'ui.ps1');
const PROFILE = process.argv[2];
const PORT = 9333;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const ps = (...a) => execFileSync('powershell', ['-NoProfile', '-File', UI, ...a.map(String)]).toString();

const chrome = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe', [
  `--user-data-dir=${PROFILE}`, `--remote-debugging-port=${PORT}`, '--no-first-run', '--no-default-browser-check',
  '--disable-features=Translate,PrivacySandboxSettings4', '--window-position=0,0', '--window-size=2560,1392', '--new-window', 'about:blank',
], { detached: true, stdio: 'ignore' });
await sleep(4000);
let targets;
for (let i = 0; i < 20; i++) { try { targets = await (await fetch(`http://127.0.0.1:${PORT}/json`)).json(); break; } catch { await sleep(500); } }
const page = targets.find((t) => t.type === 'page');
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener('open', r));
let id = 0; const pending = new Map();
ws.addEventListener('message', (m) => { const d = JSON.parse(m.data); if (d.id && pending.has(d.id)) { pending.get(d.id)(d.result ?? d); pending.delete(d.id); } });
const send = (method, params = {}) => new Promise((r) => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async (expression) => (await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })).result?.value;
await send('Page.enable');

// ضع نافذة كروم فوق الكل وبملء الشاشة
const listFile = R + '/scripts/wins.txt';
ps('-Do', 'list', '-Out', listFile.replaceAll('/', '\\'));
const line = fs.readFileSync(listFile, 'utf8').split(/\r?\n/).find((l) => l.includes('about:blank'));
const hwnd = line ? line.split('\t')[0] : null;
if (hwnd) ps('-Do', 'place', '-Hwnd', hwnd, '-X', 0, '-Y', 0, '-W', 2560, '-H', 1392, '-Top', 1);
console.log('hwnd', hwnd);

let ff = null;
const rec = (name) => { ff = spawn('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'ddagrab=framerate=60:draw_mouse=0',
  '-t', '120', '-c:v', 'h264_nvenc', '-preset', 'p5', '-rc', 'vbr', '-cq', '19', '-b:v', '0', '-g', '60', `${R}/rec/${name}.mkv`], { stdio: ['pipe', 'ignore', 'inherit'] }); };
const stop = async () => { ff.stdin.write('q'); await new Promise((r) => ff.on('exit', r)); };
const nav = async (url, wait = 2500) => { await send('Page.navigate', { url }); await sleep(wait); };
const log = {}; const mark = (k, t0) => { log[k] = +((Date.now() - t0) / 1000).toFixed(2); };

// 1) الموقع الحي
await nav('https://nalahmedy-site.vercel.app', 4000);
await ev(`document.documentElement.style.scrollBehavior='auto';document.body.style.zoom='1.5'`); await sleep(800);
rec('b_site'); let t0 = Date.now(); await sleep(2500); mark('site_scroll_start', t0);
const scroll = (to, D) => ev(`(async()=>{const S=scrollY,H=(${to}==='bottom'?document.documentElement.scrollHeight-innerHeight:0)-S,D=${D},t0=performance.now();
  await new Promise(r=>{function f(t){let p=Math.min(1,(t-t0)/D);p=p<.5?2*p*p:1-Math.pow(-2*p+2,2)/2;scrollTo(0,S+H*p);if(p<1)requestAnimationFrame(f);else r();}requestAnimationFrame(f)});return scrollY})()`);
log.site_height = await scroll("'bottom'", 9000); mark('site_bottom', t0); await sleep(1500);
await scroll("'top'", 2500); mark('site_top', t0); await sleep(1200); await stop();

// 2) التطبيق داخل إطار جوال
await nav('http://localhost:8531/app/index.html', 1500); await ev(`localStorage.clear()`);
await nav('http://localhost:8531/_rec/phone.html', 3000);
const tap = async (fnSrc) => { const p = await ev(`pos(${fnSrc})`); if (!p) { console.log('MISS', fnSrc); return; }
  await ev(`showTap(${p.x},${p.y})`);
  await send('Input.dispatchMouseEvent', { type: 'mousePressed', x: p.x, y: p.y, button: 'left', clickCount: 1 });
  await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: p.x, y: p.y, button: 'left', clickCount: 1 }); };
const btn = (i) => `d=>d.querySelectorAll('.check .box')[${i}]`;
rec('b_app'); t0 = Date.now(); await sleep(2500);
mark('app_tap_input', t0); await tap(`d=>d.querySelector('input[type=text]')`); await sleep(600);
mark('app_type', t0); for (const ch of 'لقطة الجيب') { await send('Input.insertText', { text: ch }); await sleep(110); }
await sleep(500); mark('app_add', t0); await tap(`d=>d.querySelector('button[type=submit]')`); await sleep(1500);
mark('app_check1', t0); await tap(btn(0)); await sleep(1300);
mark('app_check2', t0); await tap(btn(1)); await sleep(1500);
mark('app_delete', t0); await tap(`d=>[...d.querySelectorAll('button')].find(b=>(b.getAttribute('aria-label')||'').includes('الخاتمة'))`); await sleep(1800);
mark('app_reload', t0); await send('Page.reload'); await sleep(3500);
log.app_state = await ev(`document.getElementById('app').contentDocument.body.innerText.replace(/\\s+/g,' ').slice(0,120)`);
mark('app_end', t0); await stop();

// 3) مشاهد الصقر الثلاثة
for (const m of (process.argv[3] === 'noscenes' ? [] : ['opus55', 'fable51', 'fable52'])) {
  await nav(`http://localhost:8531/compare/${m}/scene.html`, 1500);
  rec('b_scene_' + m); await sleep(15000); await stop();
}
fs.writeFileSync(R + '/rec/b_log.json', JSON.stringify(log, null, 1));
console.log(JSON.stringify(log));
await send('Browser.close').catch(() => {});
process.exit(0);
