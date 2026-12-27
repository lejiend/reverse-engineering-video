// node render.mjs <16x9|9x16> still <t,t,..> <out%.jpg>   |   node render.mjs <16x9|9x16> video <out.mp4> [audio.wav]
import { spawn, spawnSync } from "node:child_process"; import fs from "node:fs"; import os from "node:os"; import path from "node:path";
import { chromium } from "playwright-core";
const ROOT = (process.env.REV_VIDEO_HOME || process.cwd()), HERE = path.dirname(new URL(import.meta.url).pathname), FPS = 60, END = 33, WORKERS = 6;
const [, , fmt, mode, a1, a2] = process.argv, P = fmt === "9x16", cache = path.join(os.homedir(), "Library/Caches/ms-playwright");
const dd = fs.readdirSync(cache).filter(x => /^chromium_headless_shell-\d+$/.test(x)).sort((a, b) => +b.split("-")[1] - +a.split("-")[1])[0];
const FD = path.join((process.env.REV_VIDEO_SKILL || path.join(os.homedir(), ".claude/skills/reverse-engineering-video")), "fonts/node_modules/@fontsource");
const b64 = f => fs.readFileSync(f).toString("base64");
const face = (fam, pkg, w, st = "normal") => `@font-face{font-family:"${fam}";font-weight:${w};font-style:${st};src:url(data:font/woff2;base64,${b64(`${FD}/${pkg}/files/${pkg}-latin-${w}-${st}.woff2`)}) format("woff2")}`;
const FONTS = [face("Inter Tight", "inter-tight", 500), face("Inter Tight", "inter-tight", 600), face("Instrument Serif", "instrument-serif", 400, "italic"), face("Archivo", "archivo", 900)].join("\n");
const html = fs.readFileSync(path.join(HERE, "scene.html"), "utf8").replace("/*__FONTS__*/", () => FONTS)
  .replace(/const P=.*?, W=/, `const P=${P}, W=`).replaceAll("__LOGO__", () => "data:image/png;base64," + b64(path.join(ROOT, "assets/brand/lejiend-main-profile-transparent-for-light-1200.png")));
fs.mkdirSync(path.join(HERE, "work"), { recursive: true });
const tmp = path.join(HERE, `work/_scene_${fmt}.html`); fs.writeFileSync(tmp, html);
const b = await chromium.launch({ executablePath: path.join(cache, dd, "chrome-headless-shell-mac-arm64/chrome-headless-shell"), args: ["--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist"] });
const open = async () => { const pg = await b.newPage({ viewport: { width: 400, height: 300 } }); pg.on("pageerror", e => { console.error("PAGE ERROR", e.message || e); }); await pg.goto("file://" + tmp); await pg.evaluate(() => window.READY); return pg; };
if (mode === "logotest") console.log("logo overlap with the original file", await (await open()).evaluate(() => window.LOGOTEST()));
else if (mode === "still") {
  const pg = await open(), t0 = Date.now(), ts = a1.split(",");
  for (const t of ts) fs.writeFileSync(a2.replace("%", t), Buffer.from(await pg.evaluate(v => window.J(v, .9), +t), "base64"));
  console.log(((Date.now() - t0) / ts.length).toFixed(0), "ms per frame");
} else {
  const N = END * FPS, tmpOut = a1.replace(/\.mp4$/, ".part.mp4"), buf = new Map(); let next = 0, write = 0;
  const ff = spawn("ffmpeg", ["-y", "-v", "error", "-f", "image2pipe", "-framerate", FPS, "-c:v", "mjpeg", "-i", "-", ...(a2 ? ["-i", a2] : []), "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
    "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", ...(a2 ? ["-c:a", "aac", "-b:a", "256k"] : []), "-t", END, "-movflags", "+faststart", tmpOut], { stdio: ["pipe", "inherit", "inherit"] });
  const flush = async () => { while (buf.has(write)) { const d = buf.get(write); buf.delete(write); write++; if (!ff.stdin.write(d)) await new Promise(r => ff.stdin.once("drain", r)); if (write % 300 === 0) console.log(write, "/", N); } };
  let lock = Promise.resolve();
  await Promise.all(Array.from({ length: WORKERS }, async () => { const pg = await open(); for (;;) { const i = next++; if (i >= N) break; while (i - write > 90) await new Promise(r => setTimeout(r, 20)); buf.set(i, Buffer.from(await pg.evaluate(v => window.J(v, .95), i / FPS), "base64")); lock = lock.then(flush); } }));
  await lock; ff.stdin.end(); const code = await new Promise(r => ff.on("close", r));
  if (code !== 0 || write !== N) { console.error("render failed", code, write); process.exit(1); }
  fs.renameSync(tmpOut, a1); console.log("frames", write);
}
await b.close();
