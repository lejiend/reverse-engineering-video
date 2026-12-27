// Before / After page: node promo.mjs -> work/pg_bg.png (page), work/pg_top.png (labels), work/pg_m1.png + pg_m2.png (rounded masks)
import fs from "node:fs"; import os from "node:os"; import path from "node:path";
import { chromium } from "playwright-core";
const HERE=path.dirname(new URL(import.meta.url).pathname),c=path.join(os.homedir(),"Library/Caches/ms-playwright");
const dd=fs.readdirSync(c).filter(x=>/^chromium_headless_shell-\d+$/.test(x)).sort((a,b)=>+b.split("-")[1]-+a.split("-")[1])[0];
const FD=(process.env.REV_VIDEO_SKILL || path.join(os.homedir(), ".claude/skills/reverse-engineering-video")) + "/fonts/node_modules/@fontsource/urbanist/files";
const F=[400,600].map(w=>`@font-face{font-family:U;font-weight:${w};src:url("file://${FD}/urbanist-latin-${w}-normal.woff2")}`).join("");
const A="left:376px;top:262px;width:604px;height:1074px;border-radius:44px",B="left:84px;top:476px;width:360px;height:640px;border-radius:26px";
const css=`<style>${F}*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;font-family:U;overflow:hidden}div{position:absolute}
.p{height:46px;border-radius:23px;background:linear-gradient(90deg,#111,#3b3b3f);color:#fff;font:600 27px/44px U;padding:0 20px 0 44px}.p:before{content:"";position:absolute;left:17px;top:16px;width:14px;height:14px;border-radius:50%;background:var(--c);box-shadow:0 0 10px var(--c)}</style>`;
const pages={bg:`<body style="background:#f3f3f4">${css}<div style="inset:0;background:linear-gradient(#0000000a 1px,transparent 1px) 0 0/36px 36px,linear-gradient(90deg,#0000000a 1px,transparent 1px) 0 0/36px 36px"></div><div style="left:300px;top:60px;width:760px;height:420px;border-radius:50%;background:radial-gradient(closest-side,#a24bff40,transparent)"></div><div style="${B};background:#ccc;box-shadow:0 20px 44px #0003"></div>`,
top:`<body>${css}<div class="p" style="--c:#ff2d2d;left:${84+110}px;top:414px">Before</div><div class="p" style="--c:#21e04a;left:612px;top:196px">After</div>
<div style="left:230px;top:1372px;width:620px;height:98px;border-radius:49px;background:#fff;box-shadow:0 12px 34px #0000001f"></div><div style="left:282px;top:1386px;font:600 54px/68px U;letter-spacing:-.03em;color:#17102a">lejiend.link</div>
<div style="left:716px;top:1386px;width:118px;height:70px;border-radius:35px;background:#8a12ff"><svg width="118" height="70"><path d="M59 50V21M46 33l13-13 13 13" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
<div style="left:0;width:1080px;top:1490px;text-align:center;font:600 40px/50px U;letter-spacing:-.02em;color:#2b2438">Jom belajar video editing dengan Claude</div>`,
sh:`<body>${css}<div style="${A};box-shadow:0 26px 70px #1a003366;background:#111"></div>`,
m1:`<body style="background:#000">${css}<div style="inset:0;border-radius:26px;background:#fff"></div>`,m2:`<body style="background:#000">${css}<div style="inset:0;border-radius:44px;background:#fff"></div>`};
const b=await chromium.launch({executablePath:path.join(c,dd,"chrome-headless-shell-mac-arm64/chrome-headless-shell")});
for(const k in pages){const s=k=="m1"?[360,640]:k=="m2"?[604,1074]:[1080,1920],g=await b.newPage({viewport:{width:s[0],height:s[1]}});
 fs.writeFileSync(path.join(HERE,`work/pg.html`),"<!doctype html>"+pages[k]);await g.goto("file://"+path.join(HERE,"work/pg.html"));await g.evaluate(()=>document.fonts.ready);await g.screenshot({path:path.join(HERE,`work/pg_${k}.png`),omitBackground:true})}
await b.close();
