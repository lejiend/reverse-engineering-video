import subprocess,json
c=json.load(open('work/clips.json')); raw=lambda i:sum(b-a for a,b in c[:i])
RB0=raw(3); R1=13.1; RC0r=raw(9); R2=4.3; RC0=RC0r+R1
d=lambda x:int(round(x*1000))
fc=(f"[0:a]atrim=0:{RB0},asetpts=PTS-STARTPTS[a];[0:a]atrim={RB0}:{RC0r},asetpts=PTS-STARTPTS[b];[0:a]atrim={RC0r},asetpts=PTS-STARTPTS[c];"
 f"anullsrc=r=48000:cl=stereo,atrim=0:{R1}[s1];anullsrc=r=48000:cl=stereo,atrim=0:{R2}[s2];"
 f"[a]aformat=channel_layouts=stereo[a2];[b]aformat=channel_layouts=stereo[b2];[c]aformat=channel_layouts=stereo[c2];"
 f"[a2][s1][b2][s2][c2]concat=n=5:v=0:a=1[base];"
 f"[1:a]aresample=48000,loudnorm=I=-16:TP=-1.5:LRA=9,aformat=channel_layouts=stereo,asplit=2[l1][l3];"
 f"[l1]atrim=0:3.25,asetpts=PTS-STARTPTS,afade=t=out:st=3.15:d=0.1,adelay={d(RB0+.30)}:all=1[q];"
 f"[2:a]aresample=48000,loudnorm=I=-16:TP=-1.5:LRA=9,aformat=channel_layouts=stereo,atrim=0:8.85,adelay={d(RB0+3.95)}:all=1[an];"
 f"[l3]atrim=11.97:15.84,asetpts=PTS-STARTPTS,afade=t=in:d=0.03,adelay={d(RC0+.15)}:all=1[cc];"
 f"[base][q][an][cc]amix=inputs=4:normalize=0:duration=first[out]")
subprocess.run(['ffmpeg','-v','error','-y','-i','work/voice.wav','-i','voice/mascot_b.mp3','-i','voice/mascot_ans_a.mp3','-filter_complex',fc,'-map','[out]','-ar','48000','work/mix.wav'],check=True)
