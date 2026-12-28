# Sound for the film: a calm bed composed in code for this cut (96 BPM, counted back from the moment the result appears) plus effects on the picture hits.
# Effects are placed in scene time and moved to film time by O() (timing.py); the bed is written in film time.
import subprocess,json,wave,numpy as np
from timing import O,END
SR=48000;N=int(END*SR);rng=np.random.default_rng(11)
db=lambda g:10**(g/20);hz=lambda m:440*2**((m-69)/12);tt=lambda d:np.arange(int(d*SR))/SR;nz=lambda d:rng.standard_normal(int(d*SR));norm=lambda x:x/np.abs(x).max()
def filt(x,lo=None,hi=None,o=4):
    X=np.fft.rfft(x,axis=0);f=np.fft.rfftfreq(len(x),1/SR);m=np.ones(len(f))
    if hi:m/=np.sqrt(1+(f/hi)**(2*o))
    if lo:m/=np.sqrt(1+(lo/np.maximum(f,1e-3))**(2*o))
    return np.fft.irfft(X*(m[:,None] if x.ndim>1 else m),len(x),axis=0)
def add(b,x,t,g=0,pan=0):
    i=int(round(t*SR));x=x[max(0,-i):];i=max(0,i);x=x[:max(0,len(b)-i)]
    if x.ndim==1:x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.414
    b[i:i+len(x)]+=x*db(g)
def verb(d,sec,hp=250,lp=6500):
    n=int(sec*SR);t=np.arange(n)/SR;ir=filt(rng.standard_normal((n,2))*np.exp(-t*6.9/sec)[:,None],hp,lp);ir/=np.sqrt((ir**2).sum(0));L=len(d)+n
    return np.fft.irfft(np.fft.rfft(d,L,axis=0)*np.fft.rfft(ir,L,axis=0),L,axis=0)[:len(d)]
# ---- instruments
def pad(notes,d,att=.3,rel=.4,br=.6):
    t=tt(d+rel);o=np.zeros((len(t),2))
    for m in notes:
        for c,dt in((0,-.06),(1,.06)):
            for k in(-.03,.04):f=hz(m+dt+k);o[:,c]+=sum(np.sin(2*np.pi*f*h*t+rng.uniform(0,6))*br**(h-1)/h for h in range(1,8))
    e=np.minimum(1,t/att)*np.minimum(1,(d+rel-t)/rel);return o*e[:,None]/len(notes)/2
def pluck(m,d=.7):t=tt(d);return norm(sum(np.sin(2*np.pi*hz(m)*h*t)*.55**(h-1)*np.exp(-t*(5+3*h)) for h in range(1,7))*np.minimum(1,t/.003))
def bass(m,d=.24):t=tt(d);return np.tanh(1.5*(np.sin(2*np.pi*hz(m)*t)+.35*np.sin(4*np.pi*hz(m)*t)))*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.05)
def kick():t=tt(.32);return norm(np.sin(2*np.pi*np.cumsum(46+90*np.exp(-t*32))/SR)*np.exp(-t*11))
def hat():t=tt(.06);return norm(filt(nz(.06),7000,14000)*np.exp(-t*70))
def clap():t=tt(.22);return norm(filt(nz(.22),900,6000)*(np.exp(-t*26)+.6*np.exp(-np.abs(t-.012)*300)))
def keys(notes,d=2.2):return sum(pluck(m,d)*.9+norm(np.sin(2*np.pi*hz(m)*tt(d))*np.exp(-tt(d)*1.6))*.5 for m in notes)/len(notes)
B=np.zeros((N,2));S=np.zeros((N,2))   # B = music, S = send to reverb
def m(x,t,g,pan=0,send=None):
    add(B,x,t,g,pan)
    if send is not None:add(S,x,t,g+send,pan)
BT=.625;F=O(10.9);G0=F-18*BT
CH=[(35,[59,62,66,69]),(43,[59,62,67,69]),(38,[57,62,66,69]),(45,[57,61,64,69]),(43,[59,62,67,71]),(38,[57,62,66,69])]   # Bm7 G D A | G D
def soft(notes,d,t,g,snd=-5,att=.12,br=.45):m(pad(notes,d,att,.35,br),t,g,send=snd)
# logo: thin and high; dark world: opens wide, no pulse yet
soft([69,74,78,81],2.5,.2,-15,-4,.3,.5)
for i,n in enumerate([74,78,81,86,85]):m(pluck(n,1.0),O(1.02)+i*.15,-20+i*.6,-.5+i*.25,-2)
D0=O(2.18);soft([50,57,62,66,69],G0-D0-.1,D0,-10,-5,.08,.5);m(pad([26,38],G0-D0-.2,.08,.4,.3),D0,-12)
for i,n in enumerate([81,78,74,78]):m(keys([n],1.8),D0+.6+i*.75,-19,(-1)**i*.35,-1)
# question to wait: four chords, soft pulse
for b in range(4):
    t0=G0+b*4*BT;c0,c=CH[b];soft(c,4*BT-.05,t0,-14)
    for i in range(4):
        if i in(0,2):m(kick(),t0+i*BT,-13)
        m(bass(c0,.5),t0+i*BT,-14-(4 if i%2 else 0))
    for i,k in enumerate([0,2,1,3,2,3,1,2]):m(pluck(c[k]+12,.8),t0+i*BT/2,-25+b*.8,(-1)**i*.4,-1)
# quiet for a breath before the result, then warm under the film, lighter pulse under the services
t0=F
for d,(c0,c),full in((4,CH[4],0),(3,CH[5],1),(5,CH[0],2),(4,CH[4],1),(5,CH[3],1)):
    soft([c0+12]+c+[c[-1]+5],d*BT-.04,t0,-10.5,-4,.1,.6);m(keys([n+12 for n in c],2.4),t0,-14,send=-2)
    for i in range(d):
        m(bass(c0,.55),t0+i*BT,-13.5-(3 if i%2 else 0));m(hat(),t0+(i+.5)*BT,-33,.3)
        if i%2==0:m(kick(),t0+i*BT,-12)
        for h in(0,1):m(pluck(c[(i*2+h)*3%4]+12,.9),t0+(i+h/2)*BT,-22.5,(-1)**(i+h)*.45,-1)
        if full==2 and i in(1,2,3):m(keys([[78,81,86][i-1]],1.8),t0+i*BT,-16,send=0)
    t0+=d*BT
# home: one long chord to the end
Z=O(17.52);soft([38,50,57,62,66,69,74],END-Z-.6,Z,-9,-3,.03,.7);m(keys([62,69,74,78,81],4),Z,-11,send=-1);m(keys([74,78,81,86],3.5),O(18.8),-16,send=0)
mus=B+verb(S,2.4)
# ---- effects
E=np.zeros((N,2));EV=[]
PK=[0]
def ev(t,x,g,why,pan=0,film=False):
    k=PK[0];PK[0]=0;t=t if film else max(0,O(t+k)-k)   # a sweep keeps its peak on the picture hit
    add(E,x,t,g,pan);EV.append(dict(t=round(t,2),db=g,why=why))
def impact(d=1.1,f0=110,f1=40):t=tt(d);return norm(np.tanh((np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t*16))/SR)*np.exp(-t*4)+filt(nz(d),None,2200)*np.exp(-t*55)*1.2)*1.5))
def sweep(d,up=True,f0=300,f1=6500,pk=.62):
    PK[0]=d*pk;t=tt(d);o=np.zeros(len(t));x=nz(d)
    for i in range(10):c=f0*(f1/f0)**(i/9);p=t/d if up else 1-t/d;o+=filt(x,c*.75,c*1.35,3)*np.exp(-((p*9-i)/1.3)**2)
    return norm(o*np.where(t/d<pk,(t/d/pk)**2,((1-t/d)/(1-pk))**1.5))
def tick(f=1700,d=.06):t=tt(d);return norm(np.sin(2*np.pi*f*t)*np.exp(-t*80)+.4*filt(nz(d),2500,8000)*np.exp(-t*170))
def bell(n,d=1.4):t=tt(d);return norm(sum(np.sin(2*np.pi*hz(n)*r*t)*a*np.exp(-t*k) for r,a,k in((1,1,3.2),(2,.45,5),(3.01,.25,8),(5.4,.12,14)))*np.minimum(1,t/.002))
def click():t=tt(.05);return norm(filt(nz(.05),1500,7000)*np.exp(-t*160)+np.sin(2*np.pi*900*t)*np.exp(-t*140)*.5)
def paper():t=tt(.2);return norm(filt(nz(.2),1800,9000)*np.exp(-t*24)*(1+.8*np.sin(2*np.pi*38*t)))
ev(0,sweep(.3,True,700,7500,.8),-19,'streak shoots in',.4);ev(.24,impact(.6,170,70),-19,'icon snaps open');ev(.26,bell(81,1.2),-24,'icon');ev(.3,sweep(.6,False,600,7000,.1),-27,'dot ring')
ev(.84,sweep(.55,True,300,3000,.5),-26,'tile rolls',-.4)
ev(2.18,impact(1.4,120,36),-10,'dark world opens');ev(2.1,sweep(.6,True,300,6000,.7),-22,'particles gather')
ev(3.78,sweep(.6,True,250,8000,.75),-18,'particles burst');ev(4.3,impact(.9,115,42),-13,'the card')
SV=json.load(open('service.json'));LA=len(SV['answer']);LW=len(SV['address'])
for i in range(LA):ev(5.55+i*min(.055,1/LA),tick(1500+(i*37)%5*90),-30,'key',-.2+.5*i/LA)
ev(6.86,click(),-17,'send pressed',.3);ev(6.95,sweep(.35,True,400,5000,.6),-22,'accent floods the card');ev(7.2,bell(74,.9),-25,'button')
ev(7.2,sweep(.45,True,500,4500,.6),-25,'the note comes in',.5);ev(8.16,impact(.45,180,80),-17,'the note is dropped');ev(8.15,paper(),-20,'paper')
ev(8.3,sweep(.4,False,300,5000,.4),-23,'card shrinks to the pill');ev(8.72,bell(78,.8),-26,'pill')
ev(8.5,sweep(2.1,True,200,7500,.96),-19,'rising swell under the wait');ev(10.5,click(),-26,'flip');ev(10.62,sweep(.3,True,500,8000,.8),-19,'pill flips into the player')
ev(10.9,impact(1.5,120,37),-9,'the film appears');ev(10.92,bell(86,2),-23,'the film appears')
for t,n in((12.4,81),(13.4,86)):ev(t,bell(n,1.6),-26,'next scene')
ev(14.42,sweep(.5,False,300,5000,.4),-22,'player steps back')
for t,n,p in((14.62,79,-.5),(15.72,81,.5)):ev(t+.1,impact(.4,170,75),-19,'service card',p);ev(t+.1,bell(n,.9),-25,'service card',p);ev(t+(1.15 if p<0 else 1.0),bell(n+7,.8),-23,'tick',p)
for i in range(6):ev(14.95+i*.12,tick(1200+i*60),-34,'invoice fills in',-.5)
ev(17.18,sweep(.36,True,300,6500,.9),-19,'cards fold together');ev(17.52,impact(1.3,112,38),-11,'back to the tile');ev(17.56,sweep(.7,False,600,7000,.1),-27,'dot ring')
for i in range(LW):ev(18.78+i*.408/max(12,LW),tick(1900,.04),-32,'address types in')
ev(19.2,bell(86,1.8),-24,'address lands')
fx=E+verb(E*.35,1.3)*.5
# ---- mix: the bed ducks a little under the biggest hits
env=np.ones(N)
for t in map(O,(2.18,10.9,17.52)):i=int(t*SR);d=np.arange(N-i)/SR;env[i:]*=1-.35*np.exp(-d*7)
def loud(x):
    w=wave.open('work/_l.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes());w.close()
    e=subprocess.run(['ffmpeg','-hide_banner','-i','work/_l.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary')[1];return float(e.split('I:')[1].split()[0]),float(e.split('Peak:')[1].split()[0])
mus*=env[:,None];fx*=db(3);mix=mus+fx;print('music',loud(mus*.5),'effects',loud(fx*.5))
for _ in range(3):mix*=db(-15.5-loud(mix)[0]);a=np.abs(mix);mix=np.where(a>.5,np.sign(mix)*(.5+.32*np.tanh((a-.5)/.32)),mix)
z=int(.6*SR);mix[-z:]*=np.linspace(1,0,z)[:,None]**1.5
w=wave.open('work/mix.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype('<i2').tobytes());w.close()
json.dump(sorted(EV,key=lambda e:e['t']),open('work/sfx_events.json','w'),indent=1);print('mix',loud(mix),len(EV),'effects')
f=int(.5*SR);lo=filt(mix,None,120)
for n,x in(('music',mus),('fx',fx),('mix',mix),('low',lo)):print(f'{n:6}',' '.join(f'{20*np.log10(np.sqrt((x[i:i+f]**2).mean())+1e-5):4.0f}' for i in range(0,N,f)))
