# Music and effects made for this cut. 168 bpm grid through the film's cuts (12.285 s is a downbeat). -> sound.wav
import numpy as np,subprocess,wave
SR=48000;END=30.6;N=int(SR*END);BT=60/168;T0=12.285;rg=np.random.default_rng(3)
mus=np.zeros((N,2));sfx=np.zeros((N,2));send=np.zeros((N,2))
def add(b,x,t,g=1,pan=0,wet=0):
    i=int(round(t*SR));
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)];s=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*g*1.2;b[i:i+len(x)]+=s
    if wet:send[i:i+len(x)]+=s*wet
tt=lambda d:np.arange(int(d*SR))/SR
def filt(x,lo=0,hi=1e9,o=2):
    F=np.fft.rfft(x,n=len(x)+4096);f=np.fft.rfftfreq(len(x)+4096,1/SR);H=1/np.sqrt(1+(f/hi)**(2*o))
    if lo:H*=1/np.sqrt(1+(lo/np.maximum(f,1e-3))**(2*o))
    return np.fft.irfft(F*H)[:len(x)]
env=lambda t,a,d:np.minimum(1,t/a)*np.exp(-t/d)
hz=lambda m:440*2**((m-69)/12)
def saw(f,t,k=24):
    x=np.zeros_like(t);p=rg.random()
    for n in range(1,k):
        if n*f<12000:x+=np.sin(2*np.pi*n*(f*t+p))/n
    return x*.6
def kick(d=.32,f0=150):t=tt(d);return np.sin(2*np.pi*(48*t+(f0-48)*.028*(1-np.exp(-t/.028))))*env(t,.001,.12)+filt(rg.standard_normal(len(t)),2500)*np.exp(-t/.004)*.25
def snare():t=tt(.25);return filt(rg.standard_normal(len(t)),900,9000)*env(t,.001,.065)*.8+np.sin(2*np.pi*(185*t+20*.02*(1-np.exp(-t/.02))))*env(t,.001,.05)*.7
def hat(d=.03):t=tt(.12);return filt(rg.standard_normal(len(t)),7500)*env(t,.0005,d)
def sub(m,d):t=tt(d);x=np.sin(2*np.pi*hz(m)*t);return np.tanh(x*1.9)*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.03)
def pluck(m,d=.5,br=3200):t=tt(d);return filt(saw(hz(m),t)+saw(hz(m)*1.004,t),80,br)*env(t,.003,d*.28)
def bell(m,d=1.2):t=tt(d);f=hz(m);return(np.sin(2*np.pi*f*t+1.6*np.exp(-t/.12)*np.sin(2*np.pi*f*3.01*t))+.3*np.sin(2*np.pi*f*2*t))*env(t,.002,d*.25)
def noise_sweep(d,a,b,up=True):
    t=tt(d);x=rg.standard_normal(len(t));o=np.zeros(len(t));n=14
    for k in range(n):
        q=(k+.5)/n;w=np.maximum(0,1-abs(t/d*n-k-.5));f=a*(b/a)**q;o+=filt(x,f*.6,f*1.5)*w
    return o*((t/d)**2 if up else np.exp(-t/(d*.35))*np.minimum(1,t/.01))
def swish(d=.22):t=tt(d);return noise_sweep(d,700,5200)*0+filt(rg.standard_normal(len(t)),1200,6500)*np.sin(np.pi*np.minimum(1,t/d))**2.4
def boom(d=1.1):t=tt(d);return np.tanh(1.6*np.sin(2*np.pi*(38*t+70*.05*(1-np.exp(-t/.05)))))*env(t,.001,.34)+filt(rg.standard_normal(len(t)),200,2600)*np.exp(-t/.06)*.35
def pop(f=520,d=.12,up=1.6):t=tt(d);return np.sin(2*np.pi*(f*t+f*(up-1)*t*t/d/2))*env(t,.002,d*.32)
def tick(f=2600):t=tt(.03);return(np.sin(2*np.pi*f*t)*.4+filt(rg.standard_normal(len(t)),2500)*.7)*np.exp(-t/.0035)
CH=[(53,56,60,63),(49,56,60,65),(56,60,63,67),(51,55,58,65)] # Fm7 Dbmaj Ab Eb
RO=[29,25,32,27]
# ---- chat: warm plucks, a sub note where the camera moves, room to breathe
b0=T0-34*BT;n=0
for k in range(0,34):
    t=b0+k*BT
    if t>11.6:break
    ch=CH[(k//8)%4]
    if k%2==0:
        for j,m in enumerate(ch):add(mus,pluck(m+(12 if (k//2+j)%3==0 else 0),.6,1500+500*min(1,t/11)),t+j*.012,.07,(j-1.5)*.35,.5)
    if k%4==3:add(mus,bell(ch[(k//4)%4]+24,1.0),t+BT/2,.05,.4 if k%8==3 else -.4,.8)
    if t>4.4 and k%2:add(mus,hat(.012),t,.05,.3)
for t,m,d,g in((0,29,.7,.3),(2.98,29,1.25,.62),(4.42,25,1.4,.5),(5.93,32,.7,.4),(6.62,27,1.1,.45),(8.0,29,1.2,.4),(9.6,25,.8,.5)):add(mus,sub(m+12 if m<27 else m,d)*np.exp(-tt(d)/(d*.6)),t,g)
# ---- showreel: full groove from the first room to the last shot
bar=0;t=T0
for k in range(45):
    t=T0+k*BT
    if t>28.2:break
    ch=CH[(k//4)%4];ro=RO[(k//4)%4];q=k%4;hole=(t>20.0 and t<20.12)
    if q in(0,2) or (q==3 and (k//4)%2):add(mus,kick(),t+(BT/2 if q==3 else 0),.95)
    if q in(1,3):add(mus,snare(),t,.42,0,.25)
    for h in range(4):add(mus,hat(.018 if h%2 else .035),t+h*BT/4,[.10,.045,.085,.05][h],[-.25,.3][h%2])
    for o,d,m in([(0,.9,ro),(1.0,0,0)] if q%2==0 else [(0,.42,ro+12),(.5,.42,ro)]):
        if d:x=sub(m+(12 if m<28 else 0),d*BT);add(mus,x+.22*filt(saw(hz(m+12+(12 if m<28 else 0)),tt(d*BT)),90,900)*np.minimum(1,(d*BT-tt(d*BT))/.02),t+o*BT,.42)
    for o in((0,.75) if q%2==0 else (.5,)):
        for j,m in enumerate(ch):add(mus,pluck(m+12,.3,4200),t+o*BT,.085,(j-1.5)*.5,.35)
    ar=[0,2,1,3,2,1,3,0]
    for h in(0,1):add(mus,bell(ch[ar[(k*2+h)%8]]+24,.4),t+h*BT/2,.04,.5 if h else -.5,.6)
for j,m in enumerate((41,53,56,60,63,68)):add(mus,pluck(m,2.2,3000),28.35,.13,(j-2.5)*.3,.9)
add(mus,sub(29,1.9)*np.exp(-tt(1.9)/.6),28.35,.6);add(mus,boom(),28.35,.55,0,.4)
# ---- effects, each on something you see
S=lambda x,t,g,p=0,w=.15:add(sfx,x,t,g,p,w)
for t,f in((.02,430),(.6,480),(1.3,400),(2.02,520)):S(swish(.2),t-.04,.10,.4);S(pop(f,.13),t+.05,.34,.3)     # sent bubbles
S(noise_sweep(.3,500,4000),2.7,.13);S(boom(.6),2.98,.38);[S(bell(m,.5),2.98+i*.07,.10,.3,.5) for i,m in enumerate((84,91))]   # zoom to the blue ticks
S(swish(.32),4.3,.2)                                                                                     # pull out
for a,b in((4.6,5.85),(6.35,10.4)):
    for i,t in enumerate(np.arange(a,b,.215)):S(tick(1500 if i%3 else 1900),t,.075+.05*(t>9.6),-.4)      # typing dots
for t,f in((4.47,300),(5.92,360),(6.24,300)):S(pop(f,.12,1.35),t,.3,-.4)
S(swish(.3),9.5,.16);S(pop(300,.2,1.9),10.46,.5,-.1);S(boom(.7),10.48,.4)                                 # the big reply
t=tt(1.5);S(filt(rg.standard_normal(len(t)),180,1700)*(.6+.4*np.sin(2*np.pi*9*t+3*np.sin(2*np.pi*2.3*t)))*np.minimum(1,t/.1)*np.minimum(1,(1.5-t)/.3),10.55,.13) # fire
S(noise_sweep(1.15,300,9000),11.1,.42);t=tt(1.1);S(np.sin(2*np.pi*(110*t+165*t*t))*(t/1.1)**2,11.14,.10)  # riser
S(boom(1.3),12.25,.8,0,.4)
for t in(12.36,13.72,13.95):S(swish(.4),t,.24,.3 if t<13 else -.3,.4)
CUT=[13.38,14.12,14.40,15.40,15.67,16.10,16.84,17.70,18.08,19.38,19.88,20.13,20.85,21.55,22.07,23.32,23.60,23.80,24.02,24.85,25.57,26.02,27.22,27.64,27.97]
for i,t in enumerate(CUT):S(swish(.13),t-.06,.13,(-1)**i*.3)
for t in(13.38,14.40,16.10,19.38,20.13,21.55,24.85,26.02):S(boom(.5),t,.26)
for i in range(17):S(tick(2100+(i%4)*170),14.50+i*.0333,.24,(i%9-4)*.1);S(pop(170,.05,.8),14.50+i*.0333,.16)  # keys go down
for i,t in enumerate((15.76,15.79,15.84,15.93,16.0)):S(tick(900+i*160),t,.28,(i-2)*.2)                   # collage panels
for i in range(5):S(pop(420*1.19**i,.08),16.2+i*.05,.15,(i-2)*.2)
S(tick(1500),17.32,.25);[S(tick(2500),17.70+i*.055,.17) for i in range(4)]
for i in range(6):S(swish(.12),18.08+i*.2,.08,(-1)**i*.4)
S(tick(1700),20.99,.4);S(swish(.5),21.02,.15,0,.5)                                                       # cursor click, ink
for i,t in enumerate((22.12,22.16,22.2,22.69,22.99)):S(pop(500*1.15**i,.09),t,.18,(i-2)*.25)
S(noise_sweep(.35,400,3000,False),24.02,.22,.4);[S(bell(m,.9),25.35+i*.05,.13,0,.5) for i,m in enumerate((80,84,87))]  # chair passes, 100%
S(noise_sweep(.3,3500,500,False),26.02,.2);S(swish(.35),27.25,.18)
for i in range(4):S(pop(330*1.12**i,.09),27.66+i*.045,.18,(i-1.5)*.3)
[S(bell(m,1.6),28.82+i*.06,.10,(i-1.5)*.3,.8) for i,m in enumerate((77,80,84,89))]                       # the accent bar lands
# ---- short room, side-chain, level
ir=rg.standard_normal((int(1.3*SR),2))*np.exp(-np.arange(int(1.3*SR))/SR/.32)[:,None];L=N+len(ir)
for c in(0,1):
    r=filt(np.fft.irfft(np.fft.rfft(send[:,c],L)*np.fft.rfft(ir[:,c],L),L)[:N],250,6000);mus[:,c]+=r*.028
mus*=np.where((np.arange(N)/SR>12.10)&(np.arange(N)/SR<12.25),.12,1)[:,None]                              # breath before the first room
x=mus*.9+sfx;e=np.ones(N);tm=np.arange(N)/SR;e=np.minimum(1,(END-tm)/.5);x*=e[:,None]
x-=x.mean(0)
def lufs(a):
    wave_w('/tmp/_l.wav' if False else 'work/_l.wav',a);o=subprocess.run(['ffmpeg','-i','work/_l.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr;return float(o.split('I:')[-1].split('LUFS')[0])
def wave_w(p,a):
    with wave.open(p,'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes())
def limit(a,c=.78):
    pk=np.abs(a).max(1);w=int(.004*SR);n=len(pk)//w+1;q=np.pad(pk,(0,n*w-len(pk))).reshape(n,w).max(1);q=np.maximum(q,np.maximum(np.roll(q,1),np.roll(q,-1)));g=np.minimum(1,c/np.maximum(q,1e-6))
    for i in range(1,n):g[i]=min(g[i],g[i-1]+.03)
    return a*np.interp(np.arange(len(a)),np.arange(n)*w+w/2,g)[:,None]
x/=np.abs(x).max()
for _ in range(4):y=limit(x);l=lufs(y);x*=10**((-15-l)/20)
y=np.clip(limit(x),-.8,.8);wave_w('sound.wav',y);print('LUFS',lufs(y),'peak',20*np.log10(np.abs(y).max()))
