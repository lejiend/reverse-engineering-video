# The whole sound track: voice lines placed on the scene times, the music recut to our scenes, our own effects on the picture hits.
import subprocess,json,wave,numpy as np
SR=48000;END=33.0;N=int(END*SR);rng=np.random.default_rng(5)
def load(p,ch=2):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float);return x.reshape(-1,ch)
db=lambda g:10**(g/20)
def filt(x,lo=None,hi=None,o=4):
    X=np.fft.rfft(x,axis=0);f=np.fft.rfftfreq(len(x),1/SR);m=np.ones(len(f))
    if hi:m/=np.sqrt(1+(f/hi)**(2*o))
    if lo:m*=1/np.sqrt(1+(lo/np.maximum(f,1e-3))**(2*o))
    return np.fft.irfft(X*(m[:,None] if x.ndim>1 else m),len(x),axis=0)
def add(b,x,t,g=0,pan=0):
    i=int(round(t*SR))
    if i<0:x=x[-i:];i=0
    x=x[:max(0,len(b)-i)]
    if x.ndim==1:x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.414
    b[i:i+len(x)]+=x*db(g)
def verb(d,sec,hp=250,lp=6000):
    n=int(sec*SR);t=np.arange(n)/SR;ir=rng.standard_normal((n,2))*np.exp(-t*6.9/sec)[:,None];ir=filt(ir,hp,lp);ir/=np.sqrt((ir**2).sum(0));L=len(d)+n
    return np.fft.irfft(np.fft.rfft(d,L,axis=0)*np.fft.rfft(ir,L,axis=0),L,axis=0)[:len(d)]
# ---- voice: one performance (take s1), each line on its scene
V=load('voice/s1.mp3',1)[:,0]
LN=[('Stuck?',.20,.77,.30,-20,.35),('You want to build',2.60,3.87,1.75,-19,.3),('AI.',4.66,5.31,4.07,-18,.3),('Data.',6.10,6.55,5.61,-18,.3),('Cloud.',7.26,7.84,7.11,-18.5,.3),
 ('But it feels too big.',8.49,10.24,8.80,-20,.45),("I can't.",11.02,11.83,11.15,-24.5,.7),('So, start.',12.58,13.74,12.72,-18.5,.3),('Small.',14.37,14.93,14.84,-21,.3),
 ('One step.',15.69,16.43,16.55,-18.5,.3),('Then the next.',17.04,17.85,17.85,-18.5,.3),('Can I?',18.38,18.79,19.37,-19,.45),('I can!',19.38,20.26,20.47,-16.5,.8),
 ('Because we build together.',20.76,22.34,23.40,-18,.3),('Clear and simple steps.',22.92,24.60,25.50,-18,.3),('Your Brand.',25.10,25.79,28.16,-17.5,.55),('Start at yourbrand.com',26.54,28.34,29.30,-18,.3)]
dry=np.zeros((N,2));wet=np.zeros((N,2));cues=[]
for w,a,b,t,lv,rv in LN:
    x=V[int((a-.05)*SR):int((b+.14)*SR)].copy();n=int(.02*SR);x[:n]*=np.linspace(0,1,n);n=int(.09*SR);x[-n:]*=np.linspace(1,0,n)
    x=filt(x,75);x+=.22*filt(x,4200);x*=db(lv)/np.sqrt((x**2).mean());pk=np.abs(x).max();x=np.tanh(x/max(pk,.5)*1.15)*max(pk,.5)/np.tanh(1.15)
    add(dry,x,t-.05);add(wet,x,t-.05,20*np.log10(rv)-13);cues.append(dict(line=w,start=t,end=round(t+b-a,2)))
voice=dry+verb(wet,1.5)
# ---- music: recut on the beat grid (track is 120 BPM, its beats sit 0.045 s early)
M=np.concatenate([np.zeros((SR,2)),load('music/accent-bar-bed.mp3')]);mus=np.zeros((N,2));OFF=1-.045
def cut(src,dst,d,g0,g1=None,lo=None,hi=None,fi=.02,fo=.03):
    g1=g0 if g1 is None else g1;x=M[int((src+OFF)*SR):int((src+OFF+d+fo)*SR)].copy();x=filt(x,lo,hi) if lo or hi else x
    n=len(x);e=np.array([db(v) for v in np.linspace(g0,g1,n)]);a=int(fi*SR);z=int(fo*SR);e[:a]*=np.linspace(0,1,a);e[-z:]*=np.linspace(1,0,z);add(mus,x*e[:,None],dst)
cut(0,0,4,2,3)                                          # sparse plucks: stuck, you want to learn
cut(8,4,4.42,-4.5,-4,fo=.12)                            # bass and groove: AI, Data, Cloud
cut(8.5,8.5,2.15,-9,-1,hi=700,fi=.1,fo=.04)             # the groove goes dark and swells: too big
cut(3,11,1.4,-10,-9,hi=1200,fi=.2,fo=.2)                # almost nothing: I can't
cut(0.5,12.5,3.9,1,2,fo=.1)                             # the plucks come back: so, start, small
cut(8.5,16.5,2.3,-8,-4,fo=.1)                           # the groove returns under the steps
cut(2.5,18.9,1.47,-6,1,hi=1800,fi=.15,fo=.05)           # held back: can I
cut(13.5,20.5,1.42,1,1)                                 # full: I can
cut(15,22,1.4,-4,-2,lo=90,fi=.05,fo=.1)                 # the breath
cut(17,23.5,2.95,-7,-7,hi=5200,fi=.08,fo=.08)           # learn together
cut(17.5,26.5,1.3,-7,-8,hi=5200,fi=.05,fo=.2)           # clear and simple steps
cut(22,28.0,.42,-2,-2,fo=.3)
T=np.arange(N)/SR;hz=lambda m:440*2**((m-69)/12)
def chord(notes,d,att,bright):
    t=np.arange(int(d*SR))/SR;o=np.zeros((len(t),2))
    for m in notes:
        for c,dt in((0,-.05),(1,.05)):
            f=hz(m+dt);o[:,c]+=sum(np.sin(2*np.pi*f*h*t+rng.uniform(0,6))*bright**(h-1)/h*np.exp(-t*(.5+.35*h)) for h in range(1,7))
    return o*np.minimum(1,t/att)[:,None]/len(notes)
pad=chord([38,50,57,62,66,69,74],4.95,.012,.75);n=int(1.2*SR);pad[-n:]*=np.linspace(1,0,n)[:,None]**1.5;p=np.zeros((N,2));add(p,pad,28.02,-4);mus+=p+verb(p*.5,2.5)*.7
p=np.zeros((N,2));add(p,chord([50,57,62,69,74],3.0,.6,.6),21.95,-14);mus+=p+verb(p*.6,2.2)*.6
# ---- effects
tt=lambda d:np.arange(int(d*SR))/SR
nz=lambda d:rng.standard_normal(int(d*SR))
def norm(x):return x/np.abs(x).max()
def impact(d=1.1,f0=110,f1=40):t=tt(d);f=f1+(f0-f1)*np.exp(-t*16);return norm(np.tanh((np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*4)+filt(nz(d),None,2200)*np.exp(-t*55)*1.2)*1.5))
def sweep(d,up=True,f0=300,f1=6500,pk=.62):
    t=tt(d);out=np.zeros(len(t));x=nz(d);K=10
    for i in range(K):
        c=f0*(f1/f0)**(i/(K-1));y=filt(x,c*.75,c*1.35,3);p=t/d if up else 1-t/d;out+=y*np.exp(-((p*(K-1)-i)/1.3)**2)
    e=np.where(t/d<pk,(t/d/pk)**2,((1-t/d)/(1-pk))**1.5);return norm(out*e)
def tick(f=1700,d=.09):t=tt(d);return norm(np.sin(2*np.pi*f*t)*np.exp(-t*65)+.35*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*110))
def bell(m,d=1.4):t=tt(d);return norm(sum(np.sin(2*np.pi*hz(m)*r*t)*a*np.exp(-t*k) for r,a,k in((1,1,3.2),(2.0,.45,5),(3.01,.25,8),(5.4,.12,14)))*np.minimum(1,t/.002))
def click():t=tt(.05);return norm(filt(nz(.05),1500,7000)*np.exp(-t*160)+np.sin(2*np.pi*900*t)*np.exp(-t*140)*.5)
def riser(d):return sweep(d,True,250,8000,.97)
B=np.zeros((N,2));EV=[]
def ev(t,x,g,why,pan=0):add(B,x,t,g,pan);EV.append(dict(t=round(t,2),db=g,why=why))
ev(.0,sweep(.36,False,400,5000,.7),-23,'lines pull into the bar')
for i in range(6):ev(.21+i*.053,tick(1500+i*70,.05),-31,'typing',-.3+i*.12)
for t in(.74,1.04):ev(t,impact(.3,170,85),-25,'the bar pushes and is held back',.35)
W=[(1.40,.55,'white opens',.4),(3.81,.5,'night opens',-.5),(5.33,.5,'coral opens',0),(6.83,.5,'sand opens',.2),(8.45,.5,'black closes in',0),(12.45,.55,'white opens again',.2),(18.89,.62,'three rings',.4),(21.89,.5,'black through the !',.5),(23.37,.45,'white from the ring',0)]
for t,d,w,p in W:ev(t,sweep(d+.2),-20,w,p)
for t,m,w,p in[(2.24,74,'underlines learn',.2),(3.01,71,'under Data',0),(3.58,74,'underline slides to AI',-.4),(4.17,74,'the I',.2),(5.71,78,'first column',-.6),(7.19,81,'top server',0),(8.95,62,'small and alone',0),(11.13,62,'apostrophe',.2),(12.86,71,'underlines So',0),(13.40,74,'cross of the t',-.1),(14.92,69,'the l',.3),(16.46,69,'step 1',-.6),(17.38,71,'step 2',-.3),(18.10,74,'step 3',0),(18.40,76,'step 4',.3),(18.70,81,'step 5',.6),(19.37,79,'the I leans',.2),(25.84,81,'underlines free',-.3),(26.62,83,'underlines paid',.35)]:ev(t-.01,bell(m,.9),-25,'bar lands: '+w,p)
for t in(3.75,5.30,6.80):ev(t,click(),-20,'mouse click')
for i in range(1,9):ev(5.58+i*.045,tick(700+i*90,.07),-29,'columns rise',-.6+i*.15)
for i in range(1,4):ev(7.13+i*.07,impact(.18,260,140),-26,'servers slide in')
for i in range(30):ev(8.62+i*.036,tick(420+(i*137)%600,.05),-35+i*.12,'a topic lands',-.8+((i*7)%17)/10)
ev(9.0,riser(.74),-25,'the topics crowd in');ev(9.74,impact(1.0,95,36),-14,'too big');ev(10.05,impact(1.1,80,32),-12,'big')
ev(10.7,sweep(.4,False,300,3000,.2),-26,'everything goes dark')
ev(15.02,sweep(1.0,False,250,2600,.4),-30,'the word shrinks')
for t in(17.14,17.86,18.16,18.46):ev(t,sweep(.24,True,700,5000,.6),-31,'a hop up')
ev(19.57,riser(.86),-19,'build to the peak');ev(20.43,impact(1.3,125,38),-9,'I can!');ev(20.45,sweep(.8,False,500,9000,.03),-22,'spray after the hit')
ev(22.05,sweep(.5,True,300,5000,.5),-22,'the bar stretches into a line')
for i,m in enumerate([74,78,81]):ev(23.9+i*.13,bell(m,1.0),-23,'a dot joins the ring',[-.6,.5,.1][i])
ev(25.28,sweep(.32,False,500,5000,.6),-25,'ring closes');ev(27.56,sweep(.34,True,500,6000,.7),-23,'the bar flies up')
ev(28.03,impact(1.2,105,42),-13,'the bar lands on the E');ev(28.03,bell(86,2.4),-20,'signature');ev(28.09,bell(90,2.2),-24,'signature')
for i in range(12):ev(29.74+i*.04,tick(1900,.04),-34,'address types in')
fx=B+verb(B*.35,1.2)*.5
# ---- mix: the voice ducks the music
env=np.abs(voice).max(1);k=int(.012*SR);env=np.convolve(env,np.ones(k)/k,'same');a=np.zeros(N//48+1);s=0
for i in range(len(a)):v=min(1,env[min(N-1,i*48)]/.05);s+= (v-s)*(.12 if v>s else .006);a[i]=s
duck=np.interp(np.arange(N),np.arange(len(a))*48,1-a*(1-db(-4.5)))
G=0.5
def loud(x):
    w=wave.open('work/_l.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes());w.close()
    e=subprocess.run(['ffmpeg','-hide_banner','-i','work/_l.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary')[1];return float(e.split('I:')[1].split()[0]),float(e.split('Peak:')[1].split()[0])
m2=mus*duck[:,None]*db(G);fx=fx*db(2.5);mix=voice+m2+fx
lv,lm,lf=loud(voice)[0],loud(m2)[0],loud(fx)[0];mix*=db(-15-loud(mix)[0]);mix=np.where(np.abs(mix)>.5,np.sign(mix)*(.5+.24*np.tanh((np.abs(mix)-.5)/.24)),mix)
z=int(.35*SR);mix[-z:]*=np.linspace(1,0,z)[:,None]**1.5
w=wave.open('work/mix.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype('<i2').tobytes());w.close()
json.dump(sorted(EV,key=lambda e:e['t']),open('work/sfx_events.json','w'),indent=1);json.dump(cues,open('work/voice_cues.json','w'),indent=1)
print(f'voice {lv} music {lm} effects {lf} LUFS | mix',loud(mix),len(EV),'effects')
f=int(.5*SR)
for n,x in(('voice',voice),('music',m2),('fx',fx),('mix',mix)):print(f'{n:6}',' '.join(f'{20*np.log10(np.sqrt((x[i:i+f]**2).mean())+1e-5):4.0f}' for i in range(0,N,f)))
