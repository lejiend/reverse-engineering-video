// clicks from page to page in real time, on a phone and a desktop size, and takes stills inside the dive
import { createRequire } from 'module'; import fs from 'fs'; import path from 'path';
const { chromium } = createRequire('stepbystep/')('playwright-core');
const cache = path.join(process.env.HOME, 'Library/Caches/ms-playwright'), dd = fs.readdirSync(cache).filter(d => d.startsWith('chromium_headless_shell')).sort().pop();
const b = await chromium.launch({ executablePath: path.join(cache, dd, 'chrome-headless-shell-mac-arm64/chrome-headless-shell'), args: process.env.IP ? ['--host-resolver-rules=MAP yourbrand-worlds.pages.dev ' + process.env.IP] : [] }); const U = process.argv[2];
await Promise.all([[1480, 830], [390, 844]].map(async ([w, h]) => { const g = await b.newPage({ viewport: { width: w, height: h } }); g.on('pageerror', e => console.log(w, e.message));
  await g.addInitScript(() => addEventListener('pagereveal', async e => { window.__vt = e.viewTransition ? 'yes' : 'no'; if (e.viewTransition) { try { await e.viewTransition.ready; window.__vt = 'yes: ' + document.getAnimations().map(a => a.animationName).filter(n => /dive/.test(n)).join(','); } catch (x) { window.__vt = 'skipped: ' + x.message; } } }));
  await g.goto(U + '/', { waitUntil: 'networkidle' }); await g.waitForTimeout(2200);
  for (const [sel, want] of [['.send', '/ai/'], ['nav a[href="/data/"]', '/data/'], ['nav a[href="/cloud/"]', '/cloud/']]) {
    await g.click(sel); await g.waitForURL('**' + want); await g.screenshot({ path: `../shots/dive-${w}${want.replaceAll('/', '-')}.png` }); await g.waitForTimeout(1500); console.log(w, g.url(), 'dive:', await g.evaluate(() => window.__vt)); } }));
await b.close();
