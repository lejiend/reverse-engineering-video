"""Fill see-through dark areas in two people cut-outs (ChatGPT keyed out black). Untouched originals: assets/raw/<name>-2.png."""
import shutil
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter,ImageDraw
A=Path(__file__).parent/'assets'
for n in ['marketing','corporate']:
    r=A/'raw'/f'{n}-2.png'
    if not r.exists(): shutil.copy(A/f'{n}.png',r)
    im=Image.open(r).convert('RGBA');a=im.getchannel('A');w,h=im.size;P=40
    m=Image.new('L',(w+2*P,h+2*P),0);m.paste(a.point(lambda v:255 if v>9 else 0),(P,P))
    c=m.filter(ImageFilter.MaxFilter(15));ImageDraw.floodfill(c,(0,0),128)
    c=c.point(lambda v:0 if v==128 else 255).filter(ImageFilter.MinFilter(17))
    # keep real gaps: large empty areas low in the picture between legs / arm and body
    raw=m.filter(ImageFilter.MaxFilter(5));g=raw.copy()
    sil=c.filter(ImageFilter.GaussianBlur(2)).point(lambda v:max(0,min(255,(v-90)*3))).crop((P,P,P+w,P+h))
    if n=='corporate':   # trouser top and briefcase, as shares of the picture
        for q in ([(284,316),(424,316),(418,376),(362,381),(350,381),(288,376)],[(260,364),(286,364),(287,460),(262,463)]):
            ImageDraw.Draw(sil).polygon([((x-255)/321*w,(y-7)/610*h) for x,y in q],fill=255)
        sil=sil.filter(ImageFilter.GaussianBlur(1))
    base=Image.new('RGBA',(w,h),(16,10,30,255));base.putalpha(sil)
    Image.alpha_composite(base,im).save(A/f'{n}.png')
