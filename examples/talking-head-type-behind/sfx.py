# Our own sound effects for the intro: synthesized here (impact, riser, shimmer, tick, swish) plus four short
# effects we already own from the promo kit (whoosh, pop, chirp, ding). Placed on the picture hits, mixed under the voice.
import json,subprocess,numpy as np,wave
SR=48000; rng=np.random.default_rng(7)
KIT='sfx/'  # your own folder of effects (whoosh, pop, chirp, ding)
def load(p,extra=''):
    af='aresample=48000'+(','+extra if extra else '')
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-af',af,'-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(raw,np.float32).astype(float); return x/(np.abs(x).max()+1e-9)
tt=lambda d:np.arange(int(d*SR))/SR
def lp(x,fc):  # one-pole low-pass, fc may be an array
    a=1-np.exp(-2*np.pi*np.asarray(fc)/SR)*np.ones(len(x)); y=np.zeros(len(x)); s=0
    for i in range(len(x)): s+=a[i]*(x[i]-s); y[i]=s
    return y
def impact(d=.9,f0=95,f1=38):
    t=tt(d); f=f1+(f0-f1)*np.exp(-t*14); ph=2*np.pi*np.cumsum(f)/SR
    body=np.sin(ph)*np.exp(-t*4.2); click=lp(rng.standard_normal(len(t)),2500)*np.exp(-t*60)*.5
    x=np.tanh((body+click)*1.6); return x/np.abs(x).max()
def riser(d=.5):
    t=tt(d); n=rng.standard_normal(len(t)); x=lp(n,300+5200*(t/d)**2)-lp(n,120)
    tone=np.sin(2*np.pi*np.cumsum(220+900*(t/d)**2)/SR)*.12
    x=(x+tone)*(t/d)**2.2; x[-int(.012*SR):]*=np.linspace(1,0,int(.012*SR)); return x/np.abs(x).max()
def swish(d=.28,up=True):
    t=tt(d); n=rng.standard_normal(len(t)); p=t/d if up else 1-t/d
    x=(lp(n,900+7000*p)-lp(n,500+1500*p))*np.sin(np.pi*t/d)**1.5; return x/np.abs(x).max()
def shimmer(d=1.1):
    t=tt(d); x=sum(np.sin(2*np.pi*f*t+rng.uniform(0,6))*np.exp(-t*(3+i*.6))*(1 if i%2 else .7) for i,f in enumerate([2093,2637,3136,3951,4699,5274]))
    x*=np.minimum(1,t/.01); return x/np.abs(x).max()
def tick(f=1800,d=.07):
    t=tt(d); x=np.sin(2*np.pi*f*t)*np.exp(-t*70); return x/np.abs(x).max()
LIB={'impact':impact(),'impact_s':impact(.5,120,55),'riser':riser(.5),'riser_l':riser(.9),'swish_up':swish(),'swish_dn':swish(.34,False),'shimmer':shimmer(),'tick':tick(),
     'whoosh':load(KIT+'whoosh.wav','silenceremove=start_periods=1:start_threshold=-45dB'),'pop':load(KIT+'pop.wav'),'chirp':load(KIT+'chirp.wav','silenceremove=start_periods=1:start_threshold=-45dB'),'ding':load(KIT+'ding.wav','silenceremove=start_periods=1:start_threshold=-45dB')}
for k in ('pop',):  # pitched copies so a row of pops climbs
    for i,r in enumerate([1.0,1.12,1.26,1.41,1.68]): LIB[f'pop{i}']=load(KIT+'pop.wav',f'asetrate=48000*{r},aresample=48000')
def save(p,x):
    w=wave.open(p,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes()); w.close()
for k in ('impact','impact_s','riser','riser_l','swish_up','swish_dn','shimmer','tick'): save(f'sfx/{k}.wav',LIB[k]*.9)
# ---- the timeline (same mapping as scene.html)
C=json.load(open('work/clips.json')); INS=[[3,13.1],[9,4.3]]
ins=lambda i:sum(r for k,r in INS if k<=i)
def o(s):
    t=0
    for i,(a,b) in enumerate(C):
        if s<=b: return t+max(0,s-a)+ins(i)
        t+=b-a
    return t+ins(99)
raw=lambda i:sum(b-a for a,b in C[:i]); RB0=raw(3); R1=13.1; RC0=raw(9)+R1; R2=4.3; END=o(1e9)+1.3
EV=[]  # (time, name, gain dB, note)
def ev(t,n,g,why): EV.append((round(t,3),n,g,why))
ev(0,'impact',-9,'opening hit'); ev(0,'whoosh',-16,'opening push-in')
for s,why in [(22.5,'pull-out: founder'),(25.5,'punch-in: question'),(28.82,'re-frame: answer'),(30.45,'slide right'),(41.31,'shrink for the examples'),(71.37,'pull-out: contact')]:
    ev(o(s)-.1,'swish_up',-17,why)
for s,w in [(21.68,'Lejiend'),(26.9,'question mark'),(30.56,'Education'),(31.45,'Technology'),(39.74,'Examples'),(69.2,'Premium'),(75.03,'lejiend.link')]:
    ev(o(s),'impact_s',-14,'keyword: '+w)
for i in range(0,17,2): ev(o(23.3)+i*.05,'tick',-22,'typing: Lejiend Education')
ev(o(23.3)+17*.05+.1,'impact_s',-13,'Lejiend Education re-formed'); ev(o(23.3)-.05,'swish_dn',-19,'pieces fly in')
ev(o(32.4)-.5,'riser',-15,'into the sky cutaway'); ev(o(32.4),'impact',-10,'cutaway lands'); ev(o(35.38),'impact_s',-12,'AI'); ev(o(35.76),'impact_s',-13,'FIRST')
ev(RB0+.02,'chirp',-13,'Leo starts'); ev(RB0+.05,'pop',-16,'Leo panel'); ev(RB0+.88,'impact_s',-15,'AI first?')
ev(RB0+3.9,'swish_up',-19,'Leo answers'); ev(RB0+5.35,'impact_s',-16,'AI untuk')
for i,x in enumerate([6.3,7.36,8.47,9.45,11.5]): ev(RB0+x,f'pop{i}',-15,f'service row {i+1}')
ev(RB0+11.55,'shimmer',-20,'last row')
ev(o(38.28)-.12,'whoosh',-15,'back to the owner')
ev(o(42.4)-.85,'riser_l',-15,'build to the examples'); ev(o(42.4),'impact',-9,'brand board lands'); ev(o(42.4)+.05,'shimmer',-17,'sparks'); ev(o(42.4)-.1,'whoosh',-14,'board flies in')
ev(o(46.02)-.1,'swish_dn',-16,'cards drop')
for i in range(3): ev(o(46.02)+.09*i+.2,f'pop{i+1}',-15,f'card {i+1}')
for i in range(6): ev(o(46.02)+.35+i*.12,'tick',-26,'counter runs')
ev(o(46.02)+.85,'ding',-18,'quiz answer ticks')
ev(o(47.88)-.05,'whoosh',-14,'everything flies away'); ev(o(47.88)+.25,'impact_s',-15,'snap back')
ev(o(65.88),'swish_up',-18,'next part')
ev(RC0-.45,'riser',-16,'into Leo'); ev(RC0,'chirp',-13,'Leo'); ev(RC0+.2,'impact_s',-13,'lejiend.link'); ev(RC0+1.9,'pop2',-14,'WhatsApp button'); ev(RC0+1.98,'ding',-18,'WhatsApp button')
ev(RC0+R2-.1,'whoosh',-16,'back to the owner'); ev(o(76.8),'impact_s',-15,'Assalamualaikum'); ev(o(76.8)+.05,'shimmer',-21,'close')
bus=np.zeros(int((END+1)*SR))
for t,n,g,_ in EV:
    x=LIB[n]*10**(g/20); i=max(0,int(t*SR)); x=x[:len(bus)-i]; bus[i:i+len(x)]+=x
bus=np.tanh(bus*1.2)/1.2; save('work/sfx_bus.wav',bus)
json.dump([dict(t=t,sfx=n,db=g,why=w) for t,n,g,w in sorted(EV)],open('work/sfx_events.json','w'),indent=1)
print(len(EV),'effects, peak',round(20*np.log10(np.abs(bus).max()),1),'dBFS, END',round(END,2))
