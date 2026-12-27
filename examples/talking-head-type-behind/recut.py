import json,subprocess
c=json.load(open('work/clips.json'))
v=''.join(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.025,afade=t=out:st={b-a-0.05:.3f}:d=0.05[a{i}];" for i,(a,b) in enumerate(c))
v+=''.join(f"[v{i}][a{i}]" for i in range(len(c)))+f"concat=n={len(c)}:v=1:a=1[v][a]"
subprocess.run(['ffmpeg','-v','error','-y','-i','footage/proxy.mp4','-filter_complex',v,'-map','[v]','-map','[a]','-r','30','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p','-c:a','pcm_s16le','footage/edit.mov'],check=True)
t=0
for a,b in c: print(f"{a:6.2f}-{b:6.2f} -> {t:6.2f}"); t+=b-a
print('total',t)
