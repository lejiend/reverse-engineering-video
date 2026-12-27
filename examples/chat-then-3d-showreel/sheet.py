import sys;from PIL import Image
o,c,w,*f=sys.argv[1:];c=int(c);w=int(w);I=[Image.open(x).convert('RGB') for x in f];h=[round(i.height*w/i.width) for i in I];H=max(h);S=Image.new('RGB',(w*c,H*-(-len(I)//c)),'#888')
for k,i in enumerate(I):S.paste(i.resize((w,h[k])),(k%c*w,k//c*H))
S.save(o,quality=90)
