import subprocess,glob,sys,os,shutil
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
f=sys.argv[1]
def strip(a):
    name,ss,fps,n,cols,w=a;d=f'work/k_{name}';shutil.rmtree(d,ignore_errors=True);os.makedirs(d)
    subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-i',f,'-vf',f'fps={fps}:round=down,scale={w}:-2','-frames:v',str(n),'-q:v','3',d+'/%03d.jpg'])
    fs=sorted(glob.glob(d+'/*.jpg'));W,H=Image.open(fs[0]).size;im=Image.new('RGB',(W*cols,(H+14)*-(-len(fs)//cols)),'white');dr=ImageDraw.Draw(im)
    for i,p in enumerate(fs):x,y=(i%cols)*W,(i//cols)*(H+14);im.paste(Image.open(p),(x,y+14));dr.text((x+3,y+1),f'{ss+i/fps:.2f}',fill='red')
    im.save(f'work/k_{name}.jpg',quality=86);return im
from timing import O
J=[O(v) for v in(0,3.85,6.85,8.0,10.35,14.4,17.2)]
with ThreadPoolExecutor() as ex:
    ex.submit(strip,('all',0,3,108,9,284));P=list(ex.map(strip,[(f'j{i}',a,15,8,8,320) for i,a in enumerate(J)]))
o=Image.new('RGB',(P[0].width,sum(p.height for p in P)));y=0
for p in P:o.paste(p,(0,y));y+=p.height
o.save('work/k_joins.jpg',quality=88)
