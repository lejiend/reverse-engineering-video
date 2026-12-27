# python3 sheet.py <out.jpg> <cols> <t,t,...>   stills on one sheet, time stamped
import sys,subprocess,glob,os
from PIL import Image,ImageDraw,ImageFont
out,cols,ts=sys.argv[1],int(sys.argv[2]),sys.argv[3].split(',');[os.remove(f) for f in glob.glob('work/st_*.jpg')]
print(subprocess.run(['node','render.mjs','still',','.join(ts),'work/st_%.jpg'],capture_output=True,text=True))
W=1920//cols;H=W*9//16;s=Image.new('RGB',(cols*(W+4),-(-len(ts)//cols)*(H+4)),(255,0,80));d=ImageDraw.Draw(s);f=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',18)
for i,t in enumerate(ts):
    x,y=(i%cols)*(W+4),i//cols*(H+4);s.paste(Image.open(f'work/st_{t}.jpg').resize((W,H)),(x,y));d.text((x+4,y+3),t,fill=(255,255,0),font=f)
s.save(out,quality=90)
