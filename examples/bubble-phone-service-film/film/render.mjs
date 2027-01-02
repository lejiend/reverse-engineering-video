// node render.mjs <wide|tall> still <t,t,...> <out%.jpg> | node render.mjs <wide|tall> video <out.mp4> <first frame> <last frame + 1>
import { spawn } from "node:child_process"; import fs from "node:fs"; import os from "node:os"; import path from "node:path";
import { chromium } from "playwright-core";
const ROOT = (process.env.REV_VIDEO_HOME || process.cwd()), HERE = path.dirname(new URL(import.meta.url).pathname), FPS = 30;
const cache = path.join(os.homedir(), "Library/Caches/ms-playwright");
const dd = fs.readdirSync(cache).filter(x => /^chromium_headless_shell-\d+$/.test(x)).sort((a, b) => +b.split("-")[1] - +a.split("-")[1])[0];
const FD = path.join((process.env.REV_VIDEO_SKILL || path.join(os.homedir(), ".claude/skills/reverse-engineering-video")), "fonts/node_modules/@fontsource");
const FONTS = [500, 600, 700].map(w => `@font-face{font-family:"Inter Tight";font-weight:${w};src:url("file://${FD}/inter-tight/files/inter-tight-latin-${w}-normal.woff2") format("woff2")}`).join("\n");
// every picture must be there before anything is drawn
for (const f of ["assets/cut/camera.png", "assets/cut/chat.png", "assets/cut/megaphone.png", "assets/cut/code.png", "assets/cut/bolt.png", "assets/cut/chart.png", "assets/cut/bubble.png", "assets/page-night.png", "assets/cloud.png", "assets/cake-wide.png", "assets/cake-close.png", "assets/baker.png"])
  if (!fs.readFileSync(path.join(HERE, "..", f)).length) throw Error("empty picture " + f);
const [, , fmt, mode, a1, a2, A] = process.argv; const [W, H] = fmt === "tall" ? [1080, 1920] : [1920, 1080];
const rd = f => fs.readFileSync(path.join(HERE, f), "utf8"); fs.mkdirSync(path.join(HERE, "../work"), { recursive: true });
const html = `<!doctype html><meta charset=utf-8><style>${FONTS} html,body{margin:0;background:#000}canvas{display:block}</style><canvas id=c width=${W} height=${H}></canvas><script>const W=${W},H=${H},ASSETS="file://${path.join(HERE, "../assets")}";\n${rd("words.js")}\n${rd("qr.js")}\n${rd("film.js")}</script>`;
const tmp = path.join(HERE, `../work/_scene${process.pid}.html`); fs.writeFileSync(tmp, html);
const b = await chromium.launch({ executablePath: path.join(cache, dd, "chrome-headless-shell-mac-arm64/chrome-headless-shell"), args: ["--allow-file-access-from-files", "--use-angle=metal", "--enable-gpu"] });
const pg = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
let bad = 0; pg.on("pageerror", e => { bad++; console.error("PAGE ERROR", e.message); });
await pg.goto("file://" + tmp); await pg.evaluate(() => Promise.all([500, 600, 700].map(w => document.fonts.load(`${w} 40px "Inter Tight"`)))); await pg.evaluate(() => window.ready);
const miss = await pg.evaluate(() => window.MISSING); if (miss) { bad++; console.error("MISSING PICTURES:" + miss); }
if (mode === "still") {
  for (const t of a1.split(",")) { await pg.evaluate(v => window.T(v), +t); await pg.screenshot({ path: a2.replace("%", (+t).toFixed(2).padStart(5, "0")), type: "jpeg", quality: 92 }); }
} else {
  const [from, to] = [+a2, +A];
  const ff = spawn("ffmpeg", ["-y", "-v", "error", "-f", "image2pipe", "-framerate", FPS, "-c:v", "png", "-i", "-", "-vf", "scale=out_range=tv:out_color_matrix=bt709", "-c:v", "libx264", "-threads", "2", "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-crf", "14", "-preset", "medium", a1], { stdio: ["pipe", "inherit", "inherit"] });
  for (let i = from; i < to; i++) { await pg.evaluate(v => window.T(v), i / FPS); const buf = await pg.screenshot({ type: "png" }); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once("drain", r)); }
  ff.stdin.end(); await new Promise(r => ff.on("close", r)); console.log("part", from, to);
}
await b.close(); fs.unlinkSync(tmp); process.exit(bad ? 1 : 0);
