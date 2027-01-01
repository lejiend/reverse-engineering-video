// real website pages -> separate picture layers for the film (title, words, flowers, background), 2x size
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const { chromium } = createRequire('stepbystep/')('playwright-core');
const root = new URL('../site/dist/', import.meta.url).pathname, T = { html: 'text/html', css: 'text/css', js: 'text/javascript', webp: 'image/webp', woff2: 'font/woff2', svg: 'image/svg+xml' };
const srv = http.createServer((q, r) => { let f = path.join(root, q.url.split('?')[0]); if (f.endsWith('/')) f += 'index.html'; fs.readFile(f, (e, b) => { r.writeHead(e ? 404 : 200, { 'content-type': T[f.split('.').pop()] || '' }); r.end(b); }); }).listen(0);
const cache = path.join(process.env.HOME, 'Library/Caches/ms-playwright'), dd = fs.readdirSync(cache).filter(d => d.startsWith('chromium_headless_shell')).sort().pop();
const b = await chromium.launch({ executablePath: path.join(cache, dd, 'chrome-headless-shell-mac-arm64/chrome-headless-shell') }), rects = {};
await Promise.all(['ai', 'data', 'cloud'].map(async w => { const c = await b.newContext({ viewport: { width: 1480, height: 830 }, deviceScaleFactor: 2, reducedMotion: 'reduce' }), g = await c.newPage(); await g.goto(`http://127.0.0.1:${srv.address().port}/${w}/`, { waitUntil: 'networkidle' });
  await g.addStyleTag({ content: '.hero canvas{display:none}main section:not(.x){display:none}.sun{display:none!important}html,body{background:transparent!important;overflow:hidden}' }); await g.waitForTimeout(300);
  rects[w] = await g.evaluate(() => { const r = document.querySelector('.obj img').getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; });
  await g.screenshot({ path: `tex/${w}-flat.jpg`, type: 'jpeg', quality: 92 });
  const L = { plate: '.plate,.obj .mirror', title: 'h1', ui: '.bar,.bar *,.foot,.foot *', ...(w === 'cloud' ? { left: '.side.l', right: '.side.r' } : {}) };
  for (const [n, sel] of Object.entries(L)) { const t = await g.addStyleTag({ content: `.hero *{visibility:hidden}${sel.split(',').map(s => '.hero ' + s).join(',')}{visibility:visible}${n === 'plate' ? '' : '.hero:before{display:none}.hero{background:none!important}'}` }); await g.screenshot({ path: `tex/${w}-${n}.png`, omitBackground: n !== 'plate' }); await t.evaluate(e => e.remove()); } }));
fs.writeFileSync('tex/rects.json', JSON.stringify(rects)); console.log(JSON.stringify(rects)); await b.close(); srv.close();
