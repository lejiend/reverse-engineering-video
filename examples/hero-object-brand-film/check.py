import subprocess,glob,sys,os,shutil
from PIL import Image,ImageDraw
f,tag=sys.argv[1],sys.argv[2];V='9x16' in f
def strip(name,ss,fps,n,cols,w):
    d=f'work/{tag}_{name}';shutil.rmtree(d,ignore_errors=True);os.makedirs(d)
    subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-i',f,'-vf',f'fps={fps}:round=down,scale={w}:-2','-frames:v',str(n),'-q:v','3',d+'/%03d.jpg'])
    fs=sorted(glob.glob(d+'/*.jpg'));W,H=Image.open(fs[0]).size;im=Image.new('RGB',(W*cols,(H+14)*-(-len(fs)//cols)),'white');dr=ImageDraw.Draw(im)
    for i,p in enumerate(fs):x,y=(i%cols)*W,(i//cols)*(H+14);im.paste(Image.open(p),(x,y+14));dr.text((x+3,y+1),f'{ss+i/fps:.2f}',fill='red')
    im.save(f'work/{tag}_{name}.jpg',quality=86)
strip('all',0,4,100,10 if not V else 20,250 if not V else 125)
if not V:strip('h1',1.4,20,12,6,400);strip('h2',5.75,20,12,6,400);strip('h3',11.95,20,12,6,400);strip('h4',14.9,10,24,6,400);strip('h5',20.0,20,24,6,400)
