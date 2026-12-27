// node render.mjs still <t> <out.jpg> | node render.mjs video <out.mp4> <music.wav>
import { spawn } from "node:child_process"; import fs from "node:fs"; import os from "node:os"; import path from "node:path";
import { chromium } from "playwright-core";
const ROOT = (process.env.REV_VIDEO_HOME || process.cwd()), HERE = path.dirname(new URL(import.meta.url).pathname), FPS = 30, END = 28.6;
const cache = path.join(os.homedir(), "Library/Caches/ms-playwright");
const dd = fs.readdirSync(cache).filter(x => /^chromium_headless_shell-\d+$/.test(x)).sort((a, b) => +b.split("-")[1] - +a.split("-")[1])[0];
const FD = path.join((process.env.REV_VIDEO_SKILL || path.join(os.homedir(), ".claude/skills/reverse-engineering-video")), "fonts/node_modules/@fontsource/inter/files");
const FONTS = [400, 500, 600, 700, 800].map(w => `@font-face{font-family:"Inter";font-weight:${w};src:url("file://${FD}/inter-latin-${w}-normal.woff2") format("woff2")}`).join("\n");
import { execSync } from "node:child_process";
const dim = k => +execSync(`sips -g ${k} "${path.join(HERE, "work/page.jpg")}"`).toString().match(/: (\d+)/)[1];
const PW = 866, pageH = Math.round(PW * dim("pixelHeight") / dim("pixelWidth"));
const html = fs.readFileSync(path.join(HERE, "scene.html"), "utf8").replace("/*__FONTS__*/", FONTS)
  .replaceAll("__LOGO__", "file://" + path.join(ROOT, "assets/brand/lejiend-main-profile-transparent-for-dark-1200.png"))
  .replaceAll("__PAGE__", "file://" + path.join(HERE, "work/page.jpg")).replace("__PAGE_H__", pageH);
const tmp = path.join(HERE, "work/_scene.html"); fs.writeFileSync(tmp, html);
const b = await chromium.launch({ executablePath: path.join(cache, dd, "chrome-headless-shell-mac-arm64/chrome-headless-shell") });
const pg = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
await pg.goto("file://" + tmp); await pg.evaluate(() => document.fonts.ready); await pg.waitForTimeout(600);
const [, , mode, a1, a2] = process.argv;
if (mode === "still") {
  for (const t of a1.split(",")) { await pg.evaluate(v => window.T(v), +t); await pg.screenshot({ path: a2.replace("%", t), type: "jpeg", quality: 88 }); }
} else {
  const ff = spawn("ffmpeg", ["-y", "-v", "error", "-f", "image2pipe", "-framerate", FPS, "-c:v", "mjpeg", "-i", "-", "-i", a2,
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium", "-r", FPS, "-c:a", "aac", "-b:a", "192k", "-t", END, "-movflags", "+faststart", a1], { stdio: ["pipe", "inherit", "inherit"] });
  const n = Math.round(END * FPS);
  for (let i = 0; i < n; i++) {
    await pg.evaluate(v => window.T(v), i / FPS);
    const buf = await pg.screenshot({ type: "jpeg", quality: 93 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once("drain", r));
  }
  ff.stdin.end(); await new Promise(r => ff.on("close", r)); console.log("frames", n);
}
await b.close();
