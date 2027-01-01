import sys,glob
from PIL import Image
ts=sys.argv[1].split(',');c=int(sys.argv[2]) if len(sys.argv)>2 else 4;w=1920//c;h=w*9//16
o=Image.new('RGB',(c*w,-(-len(ts)//c)*h))
for i,t in enumerate(ts): o.paste(Image.open(f'stills/{t}.jpg').resize((w-4,h-4)),((i%c)*w,(i//c)*h))
o.save('stills/sheet.jpg',quality=88)
