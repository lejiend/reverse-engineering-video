"""Voice + our own dark calm bed (100 BPM) + a few soft hits. Writes voice.wav, bed.wav, fx.wav, mix.wav."""
import os,re,subprocess,wave,numpy as np
SR=48000; END=29.875; N=int(END*SR); T=np.arange(N)/SR; rng=np.random.default_rng(5)
SRC=os.path.expanduser('~/Movies/my-talking-clip.mp4')
raw=subprocess.run(['ffmpeg','-v','error','-i',SRC,'-vn','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
v=np.frombuffer(raw,np.float32).reshape(-1,2).astype(float)[:N]; voice=np.zeros((N,2)); voice[:len(v)]=v
def filt(x,lo=0,hi=0):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); m=np.ones(len(f))
    if hi: m/=np.sqrt(1+(f/hi)**6)
    if lo: m*=1-1/np.sqrt(1+(f/lo)**6)
    return np.fft.irfft(X*m,len(x))
hz=lambda m:440*2**((m-69)/12)
def add(b,x,t,g=1.):
    i=int(t*SR)
    if i>=N: return
    if i<0: x=x[-i:]; i=0
    x=x[:N-i]; b[i:i+len(x)]+=x*g
BT=.6; BAR=2.4
CH=[(38,[57,62,65,69]),(34,[58,62,65,69]),(31,[58,62,65,67]),(33,[57,60,64,67])]  # Dm, Bbmaj7, Gm7, Am7
bed=np.zeros((N,2))
for k in range(int(END/BAR)+1):
    root,notes=CH[k%4]; n=int((BAR+.7)*SR); t=np.arange(n)/SR; e=np.clip(t/.6,0,1)*np.clip((BAR+.7-t)/.7,0,1)
    for c in (0,1):
        p=np.zeros(n)
        for m in notes:
            for d in (-.06,.05):
                f=hz(m+d*(1 if c else -1)); ph=rng.uniform(0,6)
                p+=sum(np.sin(2*np.pi*f*h*t+ph*h)/h**1.6 for h in (1,2,3,4))
        add(bed[:,c],p*e*.05,k*BAR)
    n=int(.55*SR); t=np.arange(n)/SR; f=hz(root+12)
    for b in range(8):                                   # soft eighth-note pulse, no attack click
        x=(np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t))*np.clip(t/.025,0,1)*np.exp(-t*7)*np.clip((.55-t)/.1,0,1)
        for c in (0,1): add(bed[:,c],x*(.32 if b%2==0 else .17),k*BAR+b*BT/2)
bed=np.stack([filt(bed[:,c],45,1500) for c in (0,1)],1)
g=np.ones(N)
for c in (6.0,13.45,22.7,28.05):                         # drop-out before the big changes
    g*=np.interp(T,[c-.26,c-.2,c-.01,c+.03],[1,0,0,1])
g*=np.interp(T,[0,.35,END-1.3,END-.05],[.3,1,1,0])
env=np.sqrt(np.maximum(filt((voice.mean(1))**2,0,4),0)); env/=np.percentile(env,90)
bed*=(g*(1-.42*np.clip(env,0,1)))[:,None]
fx=np.zeros((N,2))
def hit(t,a):
    n=int(1.1*SR); x=np.arange(n)/SR; f=42+38*np.exp(-x*16)
    y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.clip(x/.008,0,1)*np.exp(-x*5)*np.clip((1.1-x)/.2,0,1)
    air=filt(rng.normal(size=n),0,420)*np.clip(x/.012,0,1)*np.exp(-x*9)*1.2
    for c in (0,1): add(fx[:,c],(y+air),t,a)
def whoosh(t,a):                                          # swell of filtered air ending on the change
    n=int(.75*SR); x=np.arange(n)/SR; e=np.where(x<.55,(x/.55)**2.2,np.clip((.75-x)/.2,0,1)**1.5)
    for c in (0,1): add(fx[:,c],filt(rng.normal(size=n),250,1700)*e,t-.55,a)
for t in (6.0,13.45,22.7,28.05): hit(t,.30)
for t in (6.0,13.45,22.7): whoosh(t,.13)
for t in (2.75,11.3,20.15): hit(t,.13)
def save(n,x):
    w=wave.open(n,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes()); w.close()
def meas(n):
    s=subprocess.run(['ffmpeg','-hide_banner','-i',n,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(\S+) LUFS',s)[-1]),float(re.findall(r'Peak:\s+(\S+) dBFS',s)[-1])
def limit(x,ceil):                                        # look-ahead gain, no clipping
    w=288; r=np.minimum(1,ceil/np.maximum(np.abs(x).max(1),1e-9))          # 6 ms each side
    m=np.lib.stride_tricks.sliding_window_view(np.pad(r,w,constant_values=1),2*w+1).min(1)
    k=np.hanning(2*w+1); k/=k.sum()
    return x*np.convolve(np.pad(m,w,mode='edge'),k,'valid')[:,None]
save('voice.wav',voice); V=meas('voice.wav')[0]
save('bed.wav',bed*.3); L=meas('bed.wav')[0]; bed*=.3*10**((V-12-L)/20)
fx*=10**((V+16)/20)
G=10**((-15-V)/20)
for _ in range(3):
    mix=limit((voice+bed+fx)*G,10**(-2.6/20)); save('mix.wav',mix); I,P=meas('mix.wav'); G*=10**((-15-I)/20)
mix=limit((voice+bed+fx)*G,10**(-2.6/20)); save('mix.wav',mix)
save('voice.wav',voice*G); save('bed.wav',bed*G); save('fx.wav',fx*G)
for n in ('voice','bed','mix'): print(n,'LUFS %.1f peak %.1f'%meas(n+'.wav'))
r=np.minimum(1,10**(-2.6/20)/np.maximum(np.abs((voice+bed+fx)*G).max(1),1e-9)); print('limiter: %.2f%% of samples touched, most %.1f dB'%((r<1).mean()*100,-20*np.log10(r.min())))
a=mix.mean(1); b=voice.mean(1); F=lambda x:filt(x,300,6000)
a,b=F(a),F(b); c=np.fft.irfft(np.fft.rfft(a)*np.conj(np.fft.rfft(b))); k=int(np.argmax(c)); k=k-N if k>N//2 else k
print('voice in mix: offset',k,'samples, correlation %.3f'%np.corrcoef(a,b)[0,1],'| source audio',len(v)/SR,'| mix',len(mix)/SR)
