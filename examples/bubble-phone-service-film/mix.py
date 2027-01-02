"""The film's music: our track (112 BPM), with a quiet break cut from its own opening bars so the beat lands on the big word (beat 32). Writes work/mix.wav."""
import subprocess,numpy as np,wave
SR=48000;B=60/112
x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","music/track.mp3","-ar",str(SR),"-ac","2","-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float)
n=lambda b:int(round(b*B*SR));N=n(104);y=np.zeros((N,2));F=int(.012*SR);LEAD=int(.010*SR)
# film beats <- track beat: each join sits 10 ms before the beat with a 12 ms crossfade
for a,z,s in((0,20,0),(20,32,4),(32,104,32)):
    i0=max(0,n(a)-LEAD-(F if a else 0));i1=min(N,n(z)-(LEAD if z<104 else 0));off=n(s)-n(a);idx=np.arange(i0,i1)+off;ok=idx<len(x);seg=np.zeros((i1-i0,2));seg[ok]=x[idx[ok]]
    if a:seg[:F]*=np.sin(np.linspace(0,np.pi/2,F))[:,None]
    if z<104:seg[-F:]*=np.cos(np.linspace(0,np.pi/2,F))[:,None]
    y[i0:i1]+=seg
y[-int(.25*SR):]*=np.linspace(1,0,int(.25*SR))[:,None]
with wave.open("work/pre.wav","wb") as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(y*1.0,-1,1)*32767).astype("<i2").tobytes())
subprocess.run("ffmpeg -v error -y -i work/pre.wav -af alimiter=limit=0.80:level=0:attack=3:release=60 -ar 48000 work/mix.wav",shell=True,check=True)
