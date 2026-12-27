// node render.mjs still <t,t,...> <out%.jpg> | node render.mjs video <out.mp4> <audio.wav>
import { spawn } from "node:child_process"; import fs from "node:fs"; import os from "node:os"; import path from "node:path";
import { chromium } from "playwright-core";
const ROOT = (process.env.REV_VIDEO_HOME || process.cwd()), HERE = path.dirname(new URL(import.meta.url).pathname), FPS = 30;
const cache = path.join(os.homedir(), "Library/Caches/ms-playwright");
const dd = fs.readdirSync(cache).filter(x => /^chromium_headless_shell-\d+$/.test(x)).sort((a, b) => +b.split("-")[1] - +a.split("-")[1])[0];
const FD = path.join((process.env.REV_VIDEO_SKILL || path.join(os.homedir(), ".claude/skills/reverse-engineering-video")), "fonts/node_modules/@fontsource");
const face = (fam, pkg, w, st = "normal") => `@font-face{font-family:"${fam}";font-weight:${w};font-style:${st};src:url("file://${FD}/${pkg}/files/${pkg}-latin-${w}-${st}.woff2") format("woff2")}`;
const FONTS = [face("Archivo", "archivo", 300, "italic"), face("Archivo", "archivo", 300), face("Archivo", "archivo", 800), face("Archivo", "archivo", 800, "italic"), face("Archivo", "archivo", 900), face("Archivo", "archivo", 900, "italic"),
  face("Inter Tight", "inter-tight", 300), face("Inter Tight", "inter-tight", 800)].join("\n");
const clips = fs.readFileSync(path.join(HERE, "work/clips.json"), "utf8").trim(), nf = fs.readdirSync(path.join(HERE, "footage/p")).filter(x => x.endsWith(".webp")).length;
const html = fs.readFileSync(path.join(HERE, "scene.html"), "utf8").replace("/*__FONTS__*/", FONTS).replace(/\/\*__CLIPS__\*\/\[\[.*?\]\];/s, clips + ";").replace(/\/\*__NF__\*\/\d+/, String(nf))
  .replaceAll("__FOOT__", "file://" + path.join(HERE, "footage")).replaceAll("__PLATES__", "file://" + path.join(HERE, "plates")).replaceAll("__LOGO__", "file://" + path.join(ROOT, "assets/brand/lejiend-main-profile-transparent-for-dark-1200.png"));
const tmp = path.join(HERE, "work/_scene.html"); fs.writeFileSync(tmp, html);
const b = await chromium.launch({ executablePath: path.join(cache, dd, "chrome-headless-shell-mac-arm64/chrome-headless-shell") });
const pg = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
pg.on("pageerror", e => console.error("PAGE ERROR", e.message));
await pg.goto("file://" + tmp); await pg.evaluate(() => document.fonts.ready); await pg.evaluate(() => window.ready); await pg.waitForTimeout(500);
const END = await pg.evaluate(() => window.END); const [, , mode, a1, a2] = process.argv;
if (mode === "still") {
  for (const t of a1.split(",")) { await pg.evaluate(v => window.T(v), +t); await pg.screenshot({ path: a2.replace("%", t), type: "jpeg", quality: 86 }); }
  console.log("END", END);
} else {
  const ff = spawn("ffmpeg", ["-y", "-v", "error", "-f", "image2pipe", "-framerate", FPS, "-c:v", "mjpeg", "-i", "-", "-i", a2, "-af", "apad",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "15", "-preset", "medium", "-r", FPS, "-c:a", "aac", "-b:a", "192k", "-t", END, "-movflags", "+faststart", a1], { stdio: ["pipe", "inherit", "inherit"] });
  const n = Math.round(END * FPS);
  for (let i = 0; i < n; i++) {
    await pg.evaluate(v => window.T(v), i / FPS);
    const buf = await pg.screenshot({ type: "jpeg", quality: 94 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once("drain", r));
  }
  ff.stdin.end(); await new Promise(r => ff.on("close", r)); console.log("frames", n);
}
await b.close();
