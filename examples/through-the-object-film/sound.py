"""Mix for the diamond film. Music and effects: ElevenLabs (made for this film). Times follow film.js."""
import numpy as np,wave,subprocess
SR=48000;END=20.6;N=int(SR*END)
def rd(n):
    w=wave.open(f'audio/{n}.wav');return np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(float)/32768
def db(x): return 10**(x/20)
def env(K):
    t=np.arange(N)/SR;return np.interp(t,[k[0] for k in K],[k[1] for k in K])[:,None]
def band(x,lo=0,hi=1e9,soft=.3):
    f=np.fft.rfftfreq(len(x),1/SR)+1e-9;g=1/(1+(lo/f)**4)/(1+(f/hi)**4);return np.fft.irfft(np.fft.rfft(x,axis=0)*g[:,None],len(x),axis=0)
mix=np.zeros((N,2));low=np.zeros((N,2))
def put(dst,x,at,g=0.,fi=.003,fo=.05,pan=0.):
    x=x.copy();a=int(fi*SR);b=int(fo*SR);x[:a]*=np.linspace(0,1,a)[:,None];x[-b:]*=np.linspace(1,0,b)[:,None]**2
    x=x*db(g)*np.array([1-max(pan,0)*.5,1+min(pan,0)*.5]);i=int(at*SR);s=max(0,-i);i=max(0,i);e=min(N,i+len(x)-s)
    if e>i: dst[i:e]+=x[s:s+e-i]
m=rd('music');hit=m[int(11.0*SR):int(13.4*SR)];a0=abs(hit).max(axis=1);pk=int(np.argmax(a0>a0.max()*.5)) # the track's own deep hit
first=m[:int(2.2*SR)]
# the bed: the steady middle of the track, looped with crossfades, then shaped: in, gone while typing, full in the worlds, gone on white
seg=m[int(2.5*SR):int(10.5*SR)];xf=int(1.2*SR);bed=np.zeros((N+len(seg)*2,2));p=0
while p<N: 
    s=seg.copy();r=np.sin(np.linspace(0,np.pi/2,xf))[:,None];s[:xf]*=r if p else 1;s[-xf:]*=np.cos(np.linspace(0,np.pi/2,xf))[:,None];bed[p:p+len(s)]+=s;p+=len(s)-xf
bed=bed[:N];hi=band(bed,lo=150)*db(3.5);lo=band(bed,hi=150)*db(-3)
mix+=hi*env([(0,db(-9)),(3.4,db(-6)),(3.9,db(-21)),(6.9,db(-18)),(7.5,db(-9)),(8.3,db(-2)),(13.5,db(-2)),(15.8,db(0)),(16.85,db(2)),(17.0,db(-34)),(17.75,db(-40)),(17.85,db(-5)),(19.2,db(-9)),(20.5,0),(END,0)])
low+=lo*env([(0,db(-12)),(3.3,db(-11)),(3.8,0),(7.6,0),(8.3,db(-6)),(16.7,db(-5)),(16.95,0),(17.8,0),(18.0,db(-9)),(20.3,0),(END,0)])
for t,g in [(.0,-12),(1.62,-11),(2.5,-8),(8.28,-11),(11.28,-11),(14.02,-12),(17.8,-7.5),(18.86,-13)]: put(low,hit,t-pk/SR,g,.01,1.1 if t<17 else 1.4)
def peak(x): 
    e=np.convolve(abs(x).mean(1),np.ones(2400)/2400,'same');return int(e.argmax())
g=rd('glass4');put(mix,g[int(.9*SR):int(5.0*SR)],0,9,.3,1.0);g3=rd('glass3');put(mix,g3[int(1.2*SR):int(4.4*SR)],15.0,5,.3,1.4)
# dives: the fastest moment of each rush sits on the moment the next world opens
for t,n,gn in [(7.98,'rush4',9),(11.04,'rush2',9.5),(13.84,'rush3',9.5),(16.74,'rush4',9.5)]:
    r=rd(n);p=peak(r);put(mix,r[max(0,p-int(.85*SR)):p+int(.95*SR)],t-min(p/SR,.85),gn,.25,.75)
k=rd('ring1');put(mix,k,7.09-.17,-3,.01,1.2);put(mix,rd('ring2')[int(.10*SR):],18.84,-5,.005,1.0)
# soft keys: single presses cut from the typing take, one for every letter typed
K=band(rd('keys3'),lo=250);e=np.convolve(abs(K).mean(1),np.ones(480)/480,'same');on=[];q=e.copy()
while len(on)<9:
    i=int(q.argmax());on.append(i);q[max(0,i-9600):i+9600]=0
say='Teach me Business Agentic AI'
for j,c in enumerate(say):
    i=on[(j*4)%9];x=K[max(0,i-1200):i+4300];x=x/abs(x).max()*db(-22 if c!=' ' else -20.5);put(mix,x,4.28+j*.056-.022,0,.004,.05,pan=(j/27-.5)*.5)
# low sounds stay mono and stop where the picture goes quiet
low=band(low,hi=900);low[:]=low.mean(1)[:,None];out=mix+low;out[-int(.25*SR):]*=np.linspace(1,0,int(.25*SR))[:,None]
def save(x,f):
    w=wave.open(f,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes());w.close()
save(out/max(1,abs(out).max()/.98),'audio/raw.wav')
r=subprocess.run(['ffmpeg','-hide_banner','-i','audio/raw.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr;I=float(r.split('I:')[-1].split('LUFS')[0]);x=out/max(1,abs(out).max()/.98)*db(-14.6-I)
c=db(-2.2);e=abs(x).max(1);g=np.minimum(1,c/np.maximum(e,1e-9));n=int(.004*SR);from_=np.lib.stride_tricks.sliding_window_view(np.pad(g,(n,n),constant_values=1),2*n+1).min(1);g=np.convolve(np.pad(from_,(n,n),mode='edge'),np.ones(2*n+1)/(2*n+1),'valid');save(x*g[:,None],'audio/mix.wav')
r=subprocess.run(['ffmpeg','-hide_banner','-i','audio/mix.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;print(r[r.rindex('Integrated'):])
y=(x*g[:,None]).mean(1);L=band(y[:,None],hi=120)[:,0];print('t   all  <120Hz');
for i in range(0,N-SR//4,SR//4): print(f'{i/SR:5.2f} {20*np.log10(np.sqrt((y[i:i+SR//4]**2).mean())+1e-6):6.1f} {20*np.log10(np.sqrt((L[i:i+SR//4]**2).mean())+1e-6):6.1f}',end='  |' if (i//(SR//4))%4<3 else '\n')
