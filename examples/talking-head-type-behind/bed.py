# Our own music bed for the intro, made in code to follow the reference (steady low bed that drops out before the hits)
# and our cut: 112 BPM, D minor, sub + pad + light drums + a small pluck; quieter and playful under mascot; full on the examples.
import json,numpy as np,wave
SR=48000; rng=np.random.default_rng(11)
C=json.load(open('work/clips.json')); INS=[[3,13.1],[9,4.3]]
ins=lambda i:sum(r for k,r in INS if k<=i)
def o(s):
    t=0
    for i,(a,b) in enumerate(C):
        if s<=b: return t+max(0,s-a)+ins(i)
        t+=b-a
    return t+ins(99)
raw=lambda i:sum(b-a for a,b in C[:i]); RB0=raw(3); R1=13.1; RC0=raw(9)+R1; R2=4.3; END=o(1e9)+1.3
N=int((END+.5)*SR); T=np.arange(N)/SR; BPM=112; B=60/BPM
def filt(x,lo=None,hi=None):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); m=np.ones(len(f))
    if hi: m*=1/np.sqrt(1+(f/hi)**8)
    if lo: m*=1-1/np.sqrt(1+(f/lo)**8)
    return np.fft.irfft(X*m,len(x))
def add(buf,x,t,g=1.0):
    i=int(t*SR)
    if i>=len(buf) or i<0: return
    x=x[:len(buf)-i]; buf[i:i+len(x)]+=x*g
hz=lambda m:440*2**((m-69)/12)
CH=[(38,[62,65,69,72]),(34,[58,62,65,69]),(41,[60,65,69,72]),(36,[60,64,67,71])]  # Dm7, Bbmaj7, F, Cmaj7: root (MIDI), pad notes
bar=4*B; nb=int(np.ceil(END/bar))+1
sub=np.zeros(N); pad=np.zeros(N); drums=np.zeros(N); hats=np.zeros(N); pluck=np.zeros(N)
def env(n,a,r): e=np.ones(n); na=int(a*SR); nr=int(r*SR); e[:na]=np.linspace(0,1,na); e[-nr:]*=np.linspace(1,0,nr); return e
for k in range(nb):
    root,notes=CH[(k//2)%4]; t0=k*bar; n=int(bar*SR); tt=np.arange(n)/SR
    s=np.sin(2*np.pi*hz(root)*tt)+.25*np.sin(2*np.pi*2*hz(root)*tt); add(sub,np.tanh(s*1.4)*env(n,.03,.12),t0)
    p=np.zeros(n)
    for m in notes:
        for d in (-.07,0,.07): p+=np.sign(np.sin(2*np.pi*hz(m+d)*tt+rng.uniform(0,6)))*.3+np.sin(2*np.pi*hz(m+d)*tt)*.7
    add(pad,p*env(n,.5,.6),t0)
pad=filt(pad,180,1100)
def kick():
    t=np.arange(int(.32*SR))/SR; f=44+110*np.exp(-t*38); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*11)
def snap():
    t=np.arange(int(.14*SR))/SR; return rng.standard_normal(len(t))*np.exp(-t*42)
def hat(d=.05):
    t=np.arange(int(d*SR))/SR; return rng.standard_normal(len(t))*np.exp(-t/d*5)
def pl(m,d=.5):
    t=np.arange(int(d*SR))/SR; return (np.sin(2*np.pi*hz(m)*t)+.4*np.sin(2*np.pi*2*hz(m)*t))*np.exp(-t*9)*np.minimum(1,t/.004)
mascot=lambda t:(RB0<=t<RB0+R1) or (RC0<=t<RC0+R2)
ex=lambda t:o(41.31)<=t<o(47.88)
K=kick(); nbeats=int(END/B)+1
MOT=[(0,74),(.75,77),(1.5,81),(2.5,79),(3,77)]  # beats in the bar, D minor pentatonic
for b in range(nbeats):
    t=b*B; intro=t<o(21.68)
    if not intro and not mascot(t) and b%4 in (0,2): add(drums,K,t,.9)
    if not intro and b%4 in (1,3): add(hats,snap(),t,.5 if mascot(t) else .8)
    for e in (0,.5):
        if not intro: add(hats,hat(.11 if (ex(t) and e==.5) else .05),t+e*B,(.5 if e else .32)*(1.25 if ex(t) else 1))
    if ex(t):
        for e in (.25,.75): add(hats,hat(.03),t+e*B,.22)
for k in range(nb):
    t0=k*bar
    if (k%2==1 or mascot(t0)) and t0>o(21.68)-bar:
        for bt,m in MOT:
            x=pl(m+(12 if mascot(t0) else 0)); add(pluck,x,t0+bt*B,.5); add(pluck,x,t0+bt*B+.75*B,.2); add(pluck,x,t0+bt*B+1.5*B,.08)
drums=filt(drums,None,3000); hats=filt(hats,5500,None); snapb=None
mix=sub*.55+pad*.055+drums*.6+hats*.2+pluck*.16
# shape: drop-outs before the big hits (as the reference does before its cutaway), softer under mascot, clean stop
g=np.ones(N)
def dip(t,pre=.28,post=.04,depth=0.0):
    a,b=int((t-pre)*SR),int((t+post)*SR); f=int(.03*SR); g[a:b]=np.minimum(g[a:b],depth); g[a-f:a]=np.minimum(g[a-f:a],np.linspace(1,depth,f)); g[b:b+f]=np.minimum(g[b:b+f],np.linspace(depth,1,f))
for t in (o(32.4),o(38.28),o(42.4),RC0,o(47.88)): dip(t)
dip(o(26.9),.14,.02,.25); dip(o(69.2),.14,.02,.25)
sec=np.ones(N); 
for a,b in ((RB0,RB0+R1),(RC0,RC0+R2)): sec[int(a*SR):int(b*SR)]=.8
stop=int((END-.35)*SR); g[stop:]=0; f=int(.05*SR); g[stop-f:stop]*=np.linspace(1,0,f)
g[:int(.02*SR)]*=np.linspace(0,1,int(.02*SR))
mix=np.tanh(mix*g*sec*1.1); mix/=np.abs(mix).max(); mix*=.7
w=wave.open('work/bed.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close()
print('bed',round(END,2),'s, bars',nb)
