# film.js -> film-tall.js: same picture width and timing, 9:16, more above and below (virtual 1920 x 3413 px drawn at 1080 x 1920)
s=open('film.js').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a,s.count(a)); s=s.replace(a,b)
r("W = 1920, H = 1080, TAN = .36, ASP = 16 / 9","W = 1080, H = 1920, TAN = .36 * 256 / 81, ASP = 9 / 16")
r("gl_FragCoord.xy/vec2(1920,1080)","gl_FragCoord.xy/vec2(1080,1920)",2)
r("gl_FragCoord.xy-vec2(960,540)","gl_FragCoord.xy*1.7777778-vec2(960,1706.6667)",2)
r("c.sy * 2 * z * TAN","c.sy * 2 * z * .36")
r("vec2 cp=vec2(C.x,C.y)/(-C.z)/${TAN};vec2 q=vec2(sp.x*${ASP},sp.y)-cp;","vec2 cp=vec2(C.x,C.y)/(-C.z)/.36;vec2 q=vec2(sp.x*1.7777778,sp.y*3.1604938)-cp;")
r("RS=s/(-C.z)/${TAN}","RS=s/(-C.z)/.36")
r("[8.34, 3.4, x => inn(x, 1.9)]","[8.34, 6.2, x => inn(x, 2.5)]"); r("[11.41, 3.8, x => inn(x, 2.5)]","[11.41, 6.2, x => inn(x, 3.1)]")
r("[fbo(480, 270), fbo(480, 270)], b2 = [fbo(240, 135), fbo(240, 135)], b3 = [fbo(120, 68), fbo(120, 68)]","[fbo(480, 854), fbo(480, 854)], b2 = [fbo(240, 427), fbo(240, 427)], b3 = [fbo(120, 213), fbo(120, 213)]")
r("480, 270, Pbright","480, 854, Pbright"); r("b2, 240, 135)","b2, 240, 427)"); r("b3, 120, 68)","b3, 120, 213)")
open('film-tall.js','w').write(s)
m=open('render.mjs').read(); a='.replace("/*__FONTS__*/"'; assert m.count(a)==1
open('render-tall.mjs','w').write(m.replace(a,'.replace(\'width="1920" height="1080"\',\'width="1080" height="1920"\').replace("/film.js","/film-tall.js")'+a))
