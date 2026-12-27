import sys,subprocess
from PIL import Image,ImageDraw
fmt,ts,out=sys.argv[1],sys.argv[2],sys.argv[3]; cols=int(sys.argv[4]) if len(sys.argv)>4 else 4
r=subprocess.run(['node','render.mjs',fmt,'still',ts,f'work/k_{fmt}_%.jpg'],capture_output=True,text=True);print(r.stdout,r.stderr[-1500:])
T=ts.split(',');w=(480 if fmt=='16x9' else 270);h=(270 if fmt=='16x9' else 480)
im=Image.new('RGB',(w*cols,(h+16)*-(-len(T)//cols)),'white');d=ImageDraw.Draw(im)
for i,t in enumerate(T):
    x,y=(i%cols)*w,(i//cols)*(h+16);im.paste(Image.open(f'work/k_{fmt}_{t}.jpg').resize((w,h)),(x,y+16));d.text((x+3,y+2),t+'s',fill='red')
im.save(out,quality=88)
