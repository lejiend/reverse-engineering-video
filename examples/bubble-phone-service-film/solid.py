"""ChatGPT left the night body half see-through. Keep its picture and outline, and lay it over solid night inside that outline."""
import sys,numpy as np
from PIL import Image,ImageDraw
for n in sys.argv[1:]:
    im=Image.open(f"assets/cut/{n}.png").convert("RGBA");a=np.asarray(im).astype(float);al=a[...,3]/255
    m=Image.fromarray(((al>.12)*255).astype("uint8"));pad=Image.new("L",(m.width+2,m.height+2));pad.paste(m,(1,1));ImageDraw.floodfill(pad,(0,0),128)
    out=np.asarray(pad)[1:-1,1:-1]==128                      # outside the outline
    bg=np.array([13,34,68.]);rgb=a[...,:3]*al[...,None]+bg*(1-al[...,None]);na=np.where(out,np.clip(al/.12,0,1)*al,1)
    k=np.pad(na,1,mode="edge");na=np.where(out|(na<1),na,(k[:-2,1:-1]+k[2:,1:-1]+k[1:-1,:-2]+k[1:-1,2:]+2*na)/6)
    Image.fromarray(np.dstack([rgb,na*255]).clip(0,255).astype("uint8")).save(f"assets/cut/{n}.png");print(n,"solid",round(float((na>.98).mean()),2))
