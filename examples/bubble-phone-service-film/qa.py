"""python3 qa.py <film.mp4> <columns>  one picture every 0.5 s in work/qa_<size>.jpg, and every jump or frozen stretch."""
import subprocess,sys,numpy as np
from PIL import Image
f,c=sys.argv[1],int(sys.argv[2]);tall="9x16" in f;w,h=(180,320) if tall else (320,180)
r=subprocess.run(["ffmpeg","-v","error","-i",f,"-vf",f"scale={w}:{h}","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout;a=np.frombuffer(r,np.uint8).reshape(-1,h,w,3);p=a[::15];S=Image.new("RGB",(c*w,-(-len(p)//c)*h))
for i,x in enumerate(p):S.paste(Image.fromarray(x),(i%c*w,i//c*h))
S.save(f"work/qa_{'tall' if tall else 'wide'}.jpg",quality=88);d=np.abs(np.diff(a.astype(np.int16),axis=0)).mean((1,2,3));print(len(a),"frames; jumps",[(round((i+1)/30,2),round(float(v))) for i,v in enumerate(d) if v>25])
s=0
for i,v in enumerate(list(d<.02)+[False]):
    if not v:
        if i-s>12:print("still",round(s/30,2),"to",round(i/30,2))
        s=i+1
