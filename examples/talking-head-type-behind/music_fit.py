# Fit the music track to our cut: drop-outs before the big hits, softer under Leo, clean stop at the end.
import json,subprocess,numpy as np,wave
SR=48000
C=json.load(open('work/clips.json')); INS=[[3,13.1],[9,4.3]]
ins=lambda i:sum(r for k,r in INS if k<=i)
def o(s):
    t=0
    for i,(a,b) in enumerate(C):
        if s<=b: return t+max(0,s-a)+ins(i)
        t+=b-a
    return t+ins(99)
raw=lambda i:sum(b-a for a,b in C[:i]); RB0=raw(3); R1=13.1; RC0=raw(9)+R1; R2=4.3; END=o(1e9)+1.3
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','music/lejiend-intro-bed.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
# report: level per 4 s, low-band tempo
m=x.mean(1); print('level per 4 s (dB):',' '.join(str(int(20*np.log10(np.sqrt((m[i:i+4*SR]**2).mean())+1e-6))) for i in range(0,len(m)-SR,4*SR)))
lead=np.argmax(np.abs(m)>0.02)/SR; print('first sound at',round(lead,2),'s')
N=int((END+.3)*SR); x=x[int(lead*SR):][:N]; x=np.vstack([x,np.zeros((max(0,N-len(x)),2))])
g=np.ones(N)
def dip(t,pre=.28,post=.04,depth=0.0):
    a,b=int((t-pre)*SR),int((t+post)*SR); f=int(.03*SR); g[a:b]=np.minimum(g[a:b],depth); g[a-f:a]=np.minimum(g[a-f:a],np.linspace(1,depth,f)); g[b:b+f]=np.minimum(g[b:b+f],np.linspace(depth,1,f))
for t in (o(32.4),o(38.28),o(42.4),RC0,o(47.88)): dip(t)
dip(o(26.9),.14,.02,.3); dip(o(69.2),.14,.02,.3)
for a,b in ((RB0,RB0+R1),(RC0,RC0+R2)): g[int(a*SR):int(b*SR)]*=.8
a,b=int(o(41.31)*SR),int(o(47.88)*SR); g[a:b]*=1.15  # the examples: the loudest stretch
stop=int((END-.35)*SR); f=int(.25*SR); g[stop-f:stop]*=np.linspace(1,0,f); g[stop:]=0
y=x*g[:,None]
w=wave.open('work/bed.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes()); w.close()
print('fitted',round(END,2),'s')
