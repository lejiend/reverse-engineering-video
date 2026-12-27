# service.json "clips" -> work/clips.js. Three clips (video, or a still picture), shown 2.5 s, 1.9 s and 2.6 s: three scenes of ONE result, the one the note asks for (3 s, 1.9 s and 3 s are read).
import subprocess,glob,json,base64,os
R='';C=json.load(open('service.json'))['clips'];assert len(C)==3,'service.json needs exactly 3 clips'
os.makedirs('work/clips',exist_ok=True)
for p in glob.glob('work/clips/[abc]_*.jpg'):os.remove(p)
for k,n,c in zip('abc',(72,45,72),C):
    f=c['file'] if c['file'].startswith('/') else R+c['file'];pic=f.lower().endswith(('.png','.jpg','.jpeg','.webp'))
    subprocess.run(['ffmpeg','-v','error','-y',*(['-loop','1','-framerate','24'] if pic else ['-ss',str(c.get('start',0))]),'-i',f,'-vf','fps=24,scale=1360:766:force_original_aspect_ratio=increase,crop=1360:766','-frames:v',str(n),'-q:v','2',f'work/clips/{k}_%03d.jpg'],check=True)
    g=len(glob.glob(f'work/clips/{k}_*.jpg'));assert g==n,f'{f}: only {g} of {n} frames, start earlier'
open('work/clips.js','w').write('window.CJ='+json.dumps({os.path.basename(p)[0]+os.path.basename(p)[2:5]:base64.b64encode(open(p,'rb').read()).decode() for p in sorted(glob.glob('work/clips/*.jpg'))}))
print('clips ready')
