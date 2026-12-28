# Music and effects for the calm cut: 112 bpm, one sentence per bar, the first room is a downbeat (13.4 s). -> sound.wav
import numpy as np,subprocess,wave
SR=48000;END=44.8;N=int(SR*END);BT=60/112;T0=13.4;rg=np.random.default_rng(3)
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
CM=[(0,0),(1.75,1.22),(4.1,2.98),(5.5,4.42),(7.1,5.9),(8.5,6.55),(10.5,10.4),(13.4,12.25)]   # same clock as scene.html
F=lambda c:float(np.interp(c,[b for a,b in CM],[a for a,b in CM]));B=lambda n:T0+n*4*BT
# ---- chat: warm plucks, a low note where the camera moves
b0=T0-24*BT
for k in range(0,24):
    t=b0+k*BT
    if t>12.6:break
    ch=CH[(k//4)%4]
    if k%2==0:
        for j,m in enumerate(ch):add(mus,pluck(m+(12 if (k//2+j)%3==0 else 0),.9,1500+500*min(1,t/12)),t+j*.018,.08,(j-1.5)*.35,.5)
    if k%4==3:add(mus,bell(ch[(k//4)%4]+24,1.2),t+BT/2,.05,.4 if k%8==3 else -.4,.8)
for c,m,d,g in((0,29,.9,.3),(2.98,29,1.3,.6),(4.42,25,1.5,.5),(5.93,32,.9,.4),(7.2,27,1.0,.4),(9.6,25,.8,.5)):add(mus,sub(m+12 if m<27 else m,d)*np.exp(-tt(d)/(d*.6)),F(c),g)
# ---- story: easy groove, thinner while the question is asked (bars 3.5 to 5.5) and while the prompt is typed, full again when it is real
for k in range(52):
    t=T0+k*BT;bar=k/4;ch=CH[(k//4)%4];ro=RO[(k//4)%4];q=k%4
    thin=3.5<=bar<5.5 or 6.5<=bar<8;last=bar>=12
    if q in(0,2):add(mus,kick(),t,.45 if thin else .8)
    if q in(1,3) and not thin:add(mus,snare(),t,.26,0,.3)
    for h in range(2):add(mus,hat(.03 if h else .018),t+h*BT/2,.035 if thin else .07,[-.25,.3][h])
    if q in(0,2):m=ro+(12 if ro<28 else 0);d=1.7*BT;add(mus,sub(m,d),t,.24 if thin else .36)
    if q in(0,2) or not thin:
        for j,m in enumerate(ch):add(mus,pluck(m+12,.55,2600 if thin else 3600),t+(BT/2 if q%2 else 0)+j*.008,.07,(j-1.5)*.5,.4)
    add(mus,bell(ch[[0,2,1,3][k%4]]+24,.7),t+BT/2,.035,.4*(-1)**k,.7)
for j,m in enumerate((41,53,56,60,63,68)):add(mus,pluck(m,2.6,3000),B(13),.14,(j-2.5)*.3,.9)
add(mus,sub(29,2.2)*np.exp(-tt(2.2)/.7),B(13),.6);add(mus,boom(),B(13),.45,0,.4)
# ---- effects, each on something you see
S=lambda x,t,g,p=0,w=.15:add(sfx,x,t,g,p,w)
for c,f in((.02,430),(.6,480),(1.3,400),(2.02,520)):S(swish(.2),F(c)-.04,.10,.4);S(pop(f,.13),F(c)+.05,.34,.3)
S(noise_sweep(.3,500,4000),F(2.98)-.28,.13);S(boom(.6),F(2.98),.38);[S(bell(m,.5),F(2.98)+i*.07,.10,.3,.5) for i,m in enumerate((84,91))]
S(swish(.32),F(4.42)-.12,.2)
for a,b in((4.6,5.85),(6.35,10.4)):
    for i,t in enumerate(np.arange(F(a),F(b),.215)):S(tick(1500 if i%3 else 1900),t,.085,-.4)
for c,f in((4.47,300),(5.92,360),(6.24,300)):S(pop(f,.12,1.35),F(c),.3,-.4)
S(pop(300,.2,1.9),F(10.46),.5,-.1);S(boom(.7),F(10.48),.4)
t=tt(1.9);S(filt(rg.standard_normal(len(t)),180,1700)*(.6+.4*np.sin(2*np.pi*9*t+3*np.sin(2*np.pi*2.3*t)))*np.minimum(1,t/.1)*np.minimum(1,(1.9-t)/.4),F(10.6),.12)
S(noise_sweep(1.0,300,8000),T0-1.12,.34);S(boom(1.3),T0,.7,0,.4);S(swish(.5),T0+.1,.18,.3,.4)            # first room
S(swish(.4),B(1.5)-.1,.13,-.3,.3);S(swish(.5),B(1.5)+.55,.12,.3,.3)                                      # second room, arrow passes
S(swish(.3),B(2.5),.14);S(boom(.4),B(2.5)+.2,.22)                                                        # suitcase lands
for i in range(5):S(pop(420*1.19**i,.1),B(2.5)+.22+i*.08,.16,(i-2)*.2)
S(boom(.8),B(3.5),.34,0,.4)                                                                              # the question
S(swish(.7),B(4.5)+.1,.12,0,.5);S(tick(1700),B(4.5)+1.05,.42);S(swish(.6),B(4.5)+1.12,.12,0,.5)          # ink, click
S(boom(.4),B(5.5)+.2,.24)
for i in range(6):S(pop(380*1.15**i,.1),B(5.5)+.08+i*.07,.15,(i-2.5)*.18)                                # objects pop in
for i,t in enumerate(np.arange(B(6.5)+.35,B(6.5)+2.12,.0545)):S(tick(1900+(i%5)*160),t,.13+.04*(i%3==0),-.1)   # typing
S(tick(1500),B(6.5)+2.42,.42);S(bell(84,.6),B(6.5)+2.45,.10,.2,.5)                                       # send
S(noise_sweep(1.15,400,5000),B(8)+.05,.16);[S(bell(m,1.0),B(8)+1.2+i*.06,.14,0,.5) for i,m in enumerate((80,84,87))]   # 100%
S(boom(.8),B(9),.42,0,.4)
for i in range(6):S(pop(440*1.13**i,.1),B(9)+.17+i*.06,.17,(i-2.5)*.18)                                  # it is real
S(noise_sweep(.5,400,3000,False),B(10)+.05,.2,.4)                                                        # chair slides away
S(swish(.35),B(11),.15,-.4);[S(pop(f,.1),B(11)+d,.16) for f,d in((420,.2),(560,.6),(500,.75))]
for i in range(17):S(tick(2100+(i%4)*170),B(12)+.22+i*.075,.24,(i%9-4)*.1);S(pop(170,.05,.8),B(12)+.22+i*.075,.16)  # keys go down
[S(bell(m,1.8),B(13)+.52+i*.06,.10,(i-1.5)*.3,.8) for i,m in enumerate((77,80,84,89))]                   # the accent bar lands
# ---- short room, side-chain, level
ir=rg.standard_normal((int(1.3*SR),2))*np.exp(-np.arange(int(1.3*SR))/SR/.32)[:,None];L=N+len(ir)
for c in(0,1):
    r=filt(np.fft.irfft(np.fft.rfft(send[:,c],L)*np.fft.rfft(ir[:,c],L),L)[:N],250,6000);mus[:,c]+=r*.028
mus*=np.where((np.arange(N)/SR>T0-.16)&(np.arange(N)/SR<T0-.01),.12,1)[:,None]                              # breath before the first room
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
