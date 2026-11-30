// draws Snapchat + Google app icons as 512px PNGs (vector, no download)
const NV = require('./nv_env.js');
const pup = NV.puppeteer();
const SNAP = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" rx="112" fill="#FFFC00"/>
<path d="M256 96c-58 0-96 42-96 98 0 16 2 34 3 46-8 3-20-6-28-2-10 5-6 17 4 22 12 6 30 9 26 22-10 32-38 58-70 66-8 2-10 12-2 17 14 8 34 7 40 13 5 6 2 18 9 22 11 6 30-4 52 3 22 7 38 33 62 33s40-26 62-33c22-7 41 3 52-3 7-4 4-16 9-22 6-6 26-5 40-13 8-5 6-15-2-17-32-8-60-34-70-66-4-13 14-16 26-22 10-5 14-17 4-22-8-4-20 5-28 2 1-12 3-30 3-46 0-56-38-98-96-98z" fill="#FFFFFF" stroke="#000" stroke-width="16" stroke-linejoin="round"/></svg>`;
const GOOG = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" rx="112" fill="#FFFFFF"/>
<g transform="translate(96 96) scale(6.667)">
<path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/>
<path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/>
<path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/>
<path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/></g></svg>`;
(async () => {
  const b = await pup.launch({ executablePath: NV.chrome(), headless: 'new' });
  const p = await b.newPage(); await p.setViewport({ width: 512, height: 512 });
  for (const [n, s] of [['snapchat', SNAP], ['google', GOOG]]) {
    await p.setContent(`<html><body style="margin:0;background:transparent">${s}</body></html>`);
    await p.screenshot({ path: `${NV.WORK}/icons/${n}.png`, omitBackground: true, clip: { x: 0, y: 0, width: 512, height: 512 } });
  }
  await b.close(); console.log('ok');
})();
