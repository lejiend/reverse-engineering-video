import subprocess
from PIL import Image
P=[(0.8,.75),(4.9,5.95),(6.8,7.98),(9.3,10.95),(11.9,16.0),(13.2,18.1),(14.4,20.5),(18.2,25.1),(21.0,29.5),(25.2,33.7),(26.1,35.1),(27.5,37.6)]
w,h=480,270;s=Image.new('RGB',(w*4+12,(h*2+16)*3))
for i,(a,b) in enumerate(P):
  subprocess.run(['ffmpeg','-v','error','-y','-ss',str(b),'-i','little-dot-16x9.mp4','-frames:v','1','-vf','scale=in_color_matrix=bt709','-q:v','2','work/c.jpg'])
  x,y=i%4*(w+4),i//4*(h*2+16);s.paste(Image.open(f'../work/ref/{a}.jpg').resize((w,h)),(x,y));s.paste(Image.open('work/c.jpg').resize((w,h)),(x,y+h+2))
s.save('design-comparison.jpg',quality=92)
