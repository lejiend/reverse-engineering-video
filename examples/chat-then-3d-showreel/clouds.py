# sky and cloud letters as two pictures, from noise (no 3D volume needed)
import numpy as np;from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=2200,1240;r=np.random.default_rng(5)
def fbm(sc,oc=6,seed=0,sx=1):
    q=np.random.default_rng(seed);o=np.zeros((H,W));a=1;t=0
    for k in range(oc):
        n=max(2,int(W/sc*2**k));m=max(2,int(H/sc*2**k));o+=a*np.asarray(Image.fromarray((q.random((min(m,H),min(n,W)))*255).astype('uint8')).resize((W,H),3),float)/255;t+=a;a*=.55
    return o/t
def bl(a,s):return np.asarray(Image.fromarray(np.clip(a*255,0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(s)),float)/255
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
y=np.linspace(0,1,H)[:,None];c=ss(.5,.78,fbm(620,7,2));sky=np.stack([(1-y)*a+y*b for a,b in((38,120),(120,185),(232,252))],-1)*np.ones((H,W,1));sky=sky*(1-c[...,None]*.6)+255*c[...,None]*.6
Image.fromarray(sky.astype('uint8')).save('tex/sky.jpg',quality=93)
f=lambda s:ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf',s)
m=Image.new('L',(W,H));d=ImageDraw.Draw(m);d.text((W/2,330),'BUILD',255,f(400),anchor='mm');d.text((W/2,850),'FREELY',255,f(500),anchor='mm');m=np.asarray(m,float)/255
n=fbm(95,6,7);n2=fbm(300,5,9);D=bl(m,15)*1.25+bl(m,42)*.35+(n-.5)*1.7*(bl(m,30)>.02)+(n2-.5)*.4;A=ss(.5,.86,D)*np.clip(bl(m,38)*6,0,1)
L=bl(np.clip(D,0,1.4)/1.4,7);sh=np.roll(np.roll(L,-26,0),-14,1)-L;s=np.clip(.93-sh*1.5-(1-ss(.6,1.5,D))*.03+(n-.5)*.22,0,1)
col=np.stack([190+65*s,212+43*s,246+9*s,A*255],-1);Image.fromarray(np.clip(col,0,255).astype('uint8'),'RGBA').save('tex/cloud.png')
