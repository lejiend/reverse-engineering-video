"""python3 film/sheet.py <out.jpg> <cols> <cell width> <frames...>"""
import sys
from PIL import Image,ImageDraw
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);f=sys.argv[4:];a=Image.open(f[0]);h=round(w*a.height/a.width);S=Image.new('RGB',(c*w,-(-len(f)//c)*h))
for i,n in enumerate(f):
    im=Image.open(n).convert('RGB').resize((w,h));ImageDraw.Draw(im).text((8,6),n.split('_')[-1][:-4],fill='red');S.paste(im,(i%c*w,i//c*h))
S.save(o,quality=90)
