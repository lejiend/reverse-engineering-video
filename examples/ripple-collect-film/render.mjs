// node render.mjs still <t,t,...> <out%.jpg> | node render.mjs bag <out%.jpg> | node render.mjs video <out.mp4> <first frame> <last frame + 1>
import { spawn } from "node:child_process"; import fs from "node:fs"; import os from "node:os"; import path from "node:path";
import { chromium } from "playwright-core";
const ROOT = (process.env.REV_VIDEO_HOME || process.cwd()), HERE = path.dirname(new URL(import.meta.url).pathname), FPS = 30;
const cache = path.join(os.homedir(), "Library/Caches/ms-playwright");
const dd = fs.readdirSync(cache).filter(x => /^chromium_headless_shell-\d+$/.test(x)).sort((a, b) => +b.split("-")[1] - +a.split("-")[1])[0];
const FD = path.join((process.env.REV_VIDEO_SKILL || path.join(os.homedir(), ".claude/skills/reverse-engineering-video")), "fonts/node_modules/@fontsource");
const FONTS = [500, 600].map(w => `@font-face{font-family:"Inter Tight";font-weight:${w};src:url("file://${FD}/inter-tight/files/inter-tight-latin-${w}-normal.woff2") format("woff2")}`).join("\n");
const rd = f => fs.readFileSync(path.join(HERE, f), "utf8");
fs.mkdirSync(path.join(HERE, "work"), { recursive: true });
const html = rd("scene.html").replace("/*__FONTS__*/", () => FONTS).replace("/*__COPY__*/", () => rd("copy.js")).replace("/*__LOGO__*/", () => rd("logo.js")).replaceAll("__ASSETS__", "file://" + path.join(HERE, "assets/cut")).replaceAll("__SKY__", "file://" + path.join(HERE, "assets/sky.png"));
const tmp = path.join(HERE, `work/_scene${process.pid}.html`); fs.writeFileSync(tmp, html);
const b = await chromium.launch({ executablePath: path.join(cache, dd, "chrome-headless-shell-mac-arm64/chrome-headless-shell"), args: ["--allow-file-access-from-files", "--use-angle=metal", "--enable-gpu"] });
const pg = await b.newPage({ viewport: { width: 1080, height: 1080 }, deviceScaleFactor: 1 });
let bad = 0; pg.on("pageerror", e => { bad++; console.error("PAGE ERROR", e.message); });
await pg.goto("file://" + tmp); await pg.evaluate(() => document.fonts.ready); await pg.evaluate(() => window.ready);
const miss = await pg.evaluate(() => window.MISSING); if (miss) { bad++; console.error("MISSING PICTURES:" + miss); }
const [, , mode, a1, a2, A, B] = process.argv;
if (mode === "still") {
  for (const t of a1.split(",")) { await pg.evaluate(v => window.T(v), +t); await pg.screenshot({ path: a2.replace("%", (+t).toFixed(2)), type: "jpeg", quality: 92 }); }
} else if (mode === "bag") {
  for (const [n, o, k] of [["0", 0, 1], ["1", .15, 1], ["2", .35, 1], ["3", .6, 1], ["4", .85, 1], ["5", 1, 1]]) { await pg.evaluate(v => window.BAGTEST(...v), [o, k]); await pg.screenshot({ path: a1.replace("%", n), type: "jpeg", quality: 92 }); }
} else {
  const [from, to] = [+a2, +A];
  const ff = spawn("ffmpeg", ["-y", "-v", "error", "-f", "image2pipe", "-framerate", FPS, "-c:v", "png", "-i", "-", "-vf", "scale=out_range=tv:out_color_matrix=bt709", "-c:v", "libx264", "-threads", "2", "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-crf", "14", "-preset", "medium", a1], { stdio: ["pipe", "inherit", "inherit"] });
  for (let i = from; i < to; i++) { await pg.evaluate(v => window.T(v), i / FPS); const buf = await pg.screenshot({ type: "png" }); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once("drain", r)); }
  ff.stdin.end(); await new Promise(r => ff.on("close", r)); console.log("part", from, to);
}
await b.close(); fs.unlinkSync(tmp); process.exit(bad ? 1 : 0);
