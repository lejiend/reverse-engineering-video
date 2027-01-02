"""The 16 cards: text-free crops of our own films and pictures, and our objects on plain grounds, all pulled to the film's night, pale blue, cream and accent."""
from PIL import Image,ImageFilter
import numpy as np
W,H=600,720;K="assets/cards/k%02d.jpg";A="assets/"
def crop(f,x,y,w,z=1):                       # centre x,y and width as shares of the picture
    im=Image.open(f).convert("RGB");cw=w*im.width;ch=cw*H/W
    if ch>im.height:ch=im.height;cw=ch*W/H
    l=min(max(0,x*im.width-cw/2),im.width-cw);t=min(max(0,y*im.height-ch/2),im.height-ch);return im.crop((int(l),int(t),int(l+cw),int(t+ch))).resize((W,H),Image.LANCZOS)
def grade(im,m=.5):
    a=np.asarray(im).astype(float)/255;l=(a@[.3,.59,.11])[...,None];P=np.array([[5,16,34],[22,62,118],[150,185,222],[252,246,232]])/255;x=np.linspace(0,1,4)
    d=np.stack([np.interp(l[...,0],x,P[:,i]) for i in range(3)],-1);warm=np.clip((a[...,:1]-a[...,2:])*1.6,0,1)*.55;g=l*np.array([1.18,.98,.58]);d=d*(1-warm)+g*warm
    return Image.fromarray((np.clip(a*(1-m)+d*m,0,1)*255).astype("uint8"))
def obj(n,c0,c1,s=.74):
    y=np.linspace(0,1,H)[:,None,None];bg=Image.fromarray((np.array(c0)*(1-y)+np.array(c1)*y).repeat(W,1).astype("uint8"));o=Image.open(A+f"cut/{n}.png").convert("RGBA");k=s*W/max(o.size);o=o.resize((int(o.width*k),int(o.height*k)),Image.LANCZOS)
    p=((W-o.width)//2,(H-o.height)//2);sh=Image.new("RGBA",(W,H));sh.paste((20,22,26,90),(p[0]+6,p[1]+26),o.getchannel("A"));bg=bg.convert("RGBA");bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)));bg.alpha_composite(o,p);return bg.convert("RGB")
CR=((252,249,241),(238,230,212));GO=((250,218,140),(236,184,84));BL=((226,239,252),(172,204,238))
C=[grade(crop(K%9,.5,.95,.34)),obj("camera",*CR),grade(crop(A+"cake-close.png",.62,.45,.42),.25),obj("bolt",*BL),grade(crop(K%23,.5,.72,.62)),obj("chart",*CR),grade(crop(K%19,.36,.32,.5)),obj("megaphone",*GO),
   grade(crop(K%21,.6,.45,.62),.6),obj("code",*BL),grade(crop(A+"baker.png",.62,.5,.42),.3),obj("chat",*CR),grade(crop(K%5,.42,.4,.55),.6),grade(crop(A+"cloud.png",.8,.3,.4),.2),grade(crop(K%20,.5,.42,.6),.55),grade(crop(K%14,.5,.45,.72),.6)]
S=Image.new("RGB",(W//3*8,H//3*2))
for i,c in enumerate(C):c.save(f"assets/cards/{i+1}.jpg",quality=92);S.paste(c.resize((W//3,H//3)),(i%8*(W//3),i//8*(H//3)))
S.save("work/cards2.jpg")
