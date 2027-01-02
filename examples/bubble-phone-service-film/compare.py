"""python3 compare.py <ours.mp4>  design-comparison.jpg: the reference on top, ours below, same story moments."""
import subprocess,sys
from PIL import Image
P=[(2.4,3.7),(4.0,5.6),(13.0,15.3),(14.6,18.2),(16.4,19.7),(17.6,21.6),(19.5,22.8),(21.5,24.0),(24.3,26.3),(28.0,31.2),(31.5,37.7),(33.5,40.9),(37.2,43.6),(39.0,47.4),(41.0,49.9),(45.5,54.5)]
w,h=480,270;S=Image.new("RGB",(w*4,(h*2+14)*4),"#111")
for i,(r,o) in enumerate(P):
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(o),"-i",sys.argv[1],"-frames:v","1","work/_c.png"],check=True);x,y=i%4*w,i//4*(h*2+14)
    S.paste(Image.open(f"../work/look/f_{r}.jpg").convert("RGB").resize((w,h)),(x,y));S.paste(Image.open("work/_c.png").convert("RGB").resize((w,h)),(x,y+h))
S.save("design-comparison.jpg",quality=90)
