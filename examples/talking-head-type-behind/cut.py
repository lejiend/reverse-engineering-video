import subprocess, numpy as np, cv2, sys
from PIL import Image
W,H=1080,1920
T='.claude/skills/reverse-engineering-video/tools/person_matte'
v=subprocess.Popen(['ffmpeg','-v','error','-i','footage/edit.mov','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
m=subprocess.Popen([T,'footage/edit.mov','0','999','fg'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
k=np.ones((3,3),np.uint8); n=0
while True:
    a=v.stdout.read(W*H*3); b=m.stdout.read(W*H)
    if len(a)<W*H*3 or len(b)<W*H: break
    rgb=np.frombuffer(a,np.uint8).reshape(H,W,3); al=np.frombuffer(b,np.uint8).reshape(H,W)
    al=cv2.erode(al,k,iterations=2); al=cv2.GaussianBlur(al,(0,0),1.6)
    al=np.clip((al.astype(np.float32)-40)*1.35,0,255).astype(np.uint8)
    Image.fromarray(np.dstack([rgb,al]),'RGBA').save(f'footage/p/{n:05d}.webp',quality=88,method=2)
    n+=1
    if n%200==0: print(n,flush=True)
print('frames',n)
