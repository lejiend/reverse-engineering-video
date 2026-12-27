// Full-page capture of our own live class page, for the showcase panel.
import fs from "node:fs"; import os from "node:os"; import path from "node:path";
import { chromium } from "playwright-core";
const cache = path.join(os.homedir(), "Library/Caches/ms-playwright");
const d = fs.readdirSync(cache).filter(x => /^chromium_headless_shell-\d+$/.test(x)).sort((a, b) => +b.split("-")[1] - +a.split("-")[1])[0];
const b = await chromium.launch({ executablePath: path.join(cache, d, "chrome-headless-shell-mac-arm64/chrome-headless-shell") });
const p = await b.newPage({ viewport: { width: 1024, height: 640 }, deviceScaleFactor: 2 });
await p.goto(process.argv[2], { waitUntil: "networkidle" });
const h = await p.evaluate(() => document.documentElement.scrollHeight);
for (let y = 0; y < h; y += 600) { await p.evaluate(v => scrollTo(0, v), y); await p.waitForTimeout(250); }
await p.evaluate(() => scrollTo(0, 0)); await p.waitForTimeout(500);
await p.screenshot({ path: process.argv[3], fullPage: true, type: "jpeg", quality: 90 });
console.log(h); await b.close();
