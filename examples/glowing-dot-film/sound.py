# Sound of "The little dot": voice (one take), our own score shaped like the reference (near silence, groove, drop-out, quiet, return),
# and a few real objects. The dot has ONE instrument: a small gamelan gong-chime (bonang), tuned to the score. No beeps, no whooshes.
import subprocess,json,numpy as np
SR=48000;J=json.load(open('times.json'));T=J['TM'];END=T['END'];N=int(END*SR);rng=np.random.default_rng(5);db=lambda g:10**(g/20)
def load(p):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float).reshape(-1,2)
def filt(x,lo=None,hi=None,o=3):
    X=np.fft.rfft(x,axis=0);f=np.fft.rfftfreq(len(x),1/SR);m=np.ones(len(f))
    if hi:m/=np.sqrt(1+(f/hi)**(2*o))
    if lo:m*=1/np.sqrt(1+(lo/np.maximum(f,1e-3))**(2*o))
    return np.fft.irfft(X*m[:,None],len(x),axis=0)
def pit(x,r):n=int(len(x)/r);i=np.arange(n)*r;return np.stack([np.interp(i,np.arange(len(x)),x[:,c]) for c in(0,1)],1)
def add(b,x,t,g=0,pan=0):
    i=int(round(t*SR));x=x*np.array([min(1,1-pan),min(1,1+pan)])
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)];b[i:i+len(x)]+=x*db(g)
def fade(x,a,z):
    x=x.copy();n=int(a*SR);k=int(z*SR)
    if n:x[:n]*=np.linspace(0,1,n)[:,None]
    if k:x[-k:]*=(np.cos(np.linspace(0,np.pi,k))[:,None]+1)/2
    return x
def verb(d,sec,lo=250,hi=5200):
    n=int(sec*SR);t=np.arange(n)/SR;ir=filt(rng.standard_normal((n,2))*np.exp(-t*6.9/sec)[:,None],lo,hi);ir/=np.sqrt((ir**2).sum(0));L=len(d)+n
    return np.fft.irfft(np.fft.rfft(d,L,axis=0)*np.fft.rfft(ir,L,axis=0),L,axis=0)[:len(d)]
# ---- voice: take s1, played 3% slower and lower (closer to his everyday voice)
R=.97;V=pit(load('voice/s1.mp3'),R);P=T['pills'];rm=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
LN=[('This little dot is you',0.16,2.06,.40,.3),('You feel small',2.82,3.72,3.92,.5),("But that's how it begins",4.56,5.93,6.10,.35),('So you learn',6.42,7.12,8.42,.3),
 ('SQL',7.78,8.39,P[0]-.05,.3),('Data',8.86,9.28,P[1]-.05,.3),('Cloud',9.81,10.31,P[2]-.05,.3),('Code',10.74,11.19,P[3]-.05,.3),('AI',11.66,12.45,P[4]-.05,.35),
 ('Start small',12.96,13.78,T['g1'],.35),('Learn fast',14.14,15.02,T['g2'],.35),('Go far',15.36,16.01,T['g3'][0],.45),('I want to build an app',16.5,17.61,19.84,.25),('Your app',17.98,18.71,22.72,.4),
 ('Live',19.11,19.59,T['live'],.5),('What if I break it?',20.01,21.2,26.14,.3),('We fix it together',21.53,22.64,28.84,.3),('Still feel small?',24.27,25.2,32.72,.7),('LEJIEND.link',26.31,27.51,35.28,.45),('Start small',27.87,28.65,36.98,.4)]
vo=np.zeros((N,2));vs=np.zeros((N,2));cues=[]
for w,a,b,t,s in LN:
    x=fade(V[int((a/R-.05)*SR):int((b/R+.10)*SR)],.02,.09);x=filt(x,70);x=x+.18*filt(x,4500);act=x[np.abs(x).max(1)>.02];x*=db(-18.5-rm(act))
    pk=np.abs(x).max();x=np.tanh(x/pk*1.3)*pk/np.tanh(1.3)/1.12;add(vo,x,t-.05);add(vs,x,t-.05,20*np.log10(s)-9);cues.append(dict(line=w,start=round(t,2),end=round(t+(b-a)/R,2)))
for p,q in zip(cues,cues[1:]):assert p['end']<=q['start']+.02,('voice overlap',p,q)
voice=vo+verb(vs,1.6)
# ---- score: two takes, 100 BPM in D, both on the grid from 0.0. m1 = groove, m2 = single notes
m1=load('music/m1.mp3');m2=load('music/m2.mp3');mus=np.zeros((N,2));bo=T['boom'];LV=T['live']
def cut(M,src,dst,d,g,lo=None,hi=None,a=.004,z=.04):
    x=M[int(src*SR):int((src+d+z)*SR)];x=filt(x,lo,hi) if lo or hi else x;add(mus,fade(x,a,z),dst,g)
W=T['zoom'][1]
cut(m2,0,.35,5.45,1,hi=2600,z=.18)                     # a few notes in the dark
cut(m1,0,W,8.42-W+1.0,0,z=.03)                         # the gold world: groove in
cut(m1,3.4,W+3.4,T['leave'][1]-W-3.4,-.5)              # keeps going under the subjects and the curve
cut(m1,13.6,W+13.6,T['send1']-W-13.6,-2.5,hi=900)      # typing: the groove goes behind a door
cut(m1,T['send1']-W,T['send1'],23.38-T['send1'],.5,z=.05) # the build, then 0.4 s of nothing
cut(m1,19.2,LV,T['send2']-LV,1.2,z=.05);cut(m2,0,LV,T['send2']-LV,-1,lo=300,z=.05) # LIVE: groove and notes together
cut(m1,23.24,T['send2'],T['send3']-T['send2'],-1.5,hi=230,a=.05,z=.05)             # blue: only the low end is left
cut(m1,26.02,T['send3'],T['fold'][1]-T['send3']-.05,1,z=.06)
cut(m2,4.8,32.72,2.12,1,lo=130,hi=2600,z=.12)          # quiet, no bass
cut(m1,33.6,bo,4.45,1.2,z=.5);cut(m2,33.6,bo,5.4,0,lo=250,z=.6)
mus*=db(-25.0-rm(mus[int(7*SR):int(19*SR)]))
# ---- the dot's instrument
bn=load('sfx/bonang.mp3');bn=bn/np.abs(bn).max();fx=np.zeros((N,2));wet=np.zeros((N,2));ev=[]
NT=dict(D3=-12,F3=-9,A3=-5,C4=-2,D4=0,F4=3,G4=5,A4=7,C5=10,D5=12)
def dot(t,n,g=-15,pan=0,why=''):
    x=pit(bn,.97953*2**(NT[n]/12));x=filt(x,90,7000);add(fx,x,t-.010,g,pan);add(wet,x,t-.010,g-9,pan);ev.append(dict(t=round(t,3),sound='bonang '+n,why=why))
for t,n,p in zip(T['tap'],['D4','F4','A4','G4','A4'],[-.4,-.2,0,.15,.3]):dot(t,n,-19,p,'dot lands on a word')
dot(T['stop1'],'D5',-16,.4,'dot becomes the full stop');dot(T['stop2'],'A3',-19,.3,'feels small');dot(T['i1'],'F4',-18,.1,'dot places the i');dot(T['i2'],'G4',-18,.25,'dot places the i');dot(T['stop3'],'A4',-16,.35,'full stop')
for t,n,p in zip(P,['D4','F4','G4','A4','D5'],[-.3,-.1,0,.1,.2]):dot(t,n,-21,p,'dot rings a subject')
dot(T['g1'],'A3',-16,-.2,'start of the curve');dot(T['run'][1],'A4',-23,.2,'top of the curve');dot(T['send1'],'D4',-16,.35,'send');dot(T['send2'],'C4',-17,.3,'send, wrong note on purpose');dot(T['send3'],'D4',-16,.3,'send, home again')
dot(T['b4'][1]+.16,'A4',-19,.2,'question mark');dot(bo,'D4',-13,0,'dot is the dot of the address');dot(T['jump'][1],'D5',-15,0,'last hop');dot(T['jump'][1]+.0,'D4',-19,0,'last hop')
# ---- real objects, one per scene at most. pk = seconds to the loudest moment in the file
def obj(f,t,pk,g,lo=None,hi=None,d=None,r=1,pan=0,why=''):
    x=load(f'sfx/{f}.mp3');x=x/np.abs(x).max();x=filt(x,lo,hi);x=pit(x,r) if r!=1 else x
    if d:x=x[:int(d*SR)]
    add(fx,fade(x,.004,min(.5,len(x)/SR*.3)),t-pk/r,g,pan);add(wet,x,t-pk/r,g-14,pan);ev.append(dict(t=round(t,3),sound=f,why=why))
obj('rebana',T['stop1'],.145,-13,hi=1800,why='shock ring');obj('beads',T['sweep'][0]+.05,.0,-20,lo=350,hi=7500,d=1.1,why='letters scatter')
obj('gong',W,.446,-11,hi=1500,d=4,why='the dot opens');obj('rebana',T['drop'],.145,-11,hi=2200,why='dot splits the bar')
obj('match',LV,.323,-15,lo=250,hi=8000,d=1.6,why='the app lights up');obj('rebana',LV,.145,-8,hi=1500,r=.89,why='LIVE')
obj('water',T['send2'],.388,-14,lo=90,hi=6000,d=2.4,why='the world turns blue');obj('gong',bo,.446,-7,d=5.4,why='the address');obj('rebana',bo,.145,-8,hi=1500,r=.89,why='the address')
fx=fx+verb(wet,2.2)
# music ducks a little under the voice
e=np.abs(voice).max(1);k=int(.012*SR);e=np.convolve(e,np.ones(k)/k,'same');duck=np.ones(N);hop=240;g=1.;en=e[::hop];out=[]
for v in en:
    tg=db(-4.5*min(1,v/.06));g+= (tg-g)*(.25 if tg<g else .02);out.append(g)
duck=np.interp(np.arange(N),np.arange(len(out))*hop,out)[:,None]
mix=voice+mus*duck+fx
import sys
if len(sys.argv)>1:
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','work/voice_only.wav'],input=voice.astype(np.float32).tobytes())
for a,b in((0,0),):pass
tail=int(1.0*SR);mix[-tail:]*=(np.cos(np.linspace(0,np.pi,tail))[:,None]+1)/2
def lufs(x):
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','work/_m.wav'],input=x.astype(np.float32).tobytes());o=subprocess.run(['ffmpeg','-hide_banner','-i','work/_m.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary')[-1]
    import re;return float(re.search(r'I:\s+(-?[\d.]+)',o)[1]),float(re.search(r'Peak:\s+(-?[\d.]+)',o)[1])
def limit(x,c):
    p=np.abs(x).max(1);w=int(.004*SR);from numpy.lib.stride_tricks import sliding_window_view as sw
    q=np.pad(p,(w,w));m=sw(q,2*w+1).max(1);g=np.minimum(1,c/np.maximum(m,1e-9));g=np.convolve(np.pad(g,(w,w),'edge'),np.ones(2*w+1)/(2*w+1),'valid');return x*g[:,None]
for _ in range(4):
    l,p=lufs(mix);mix=limit(mix*db(-15.5-l),db(-2.2))
l,p=lufs(mix);subprocess.run(['cp','work/_m.wav','sound.wav'])
json.dump(dict(cues=cues,events=ev),open('sound_events.json','w'),indent=1)
sec=lambda x,a,b:round(rm(x[int(a*SR):int(b*SR)]),1)
print('LUFS',l,'peak',p,'| voice',sec(voice,14.4,17.5),'music',sec(mus*duck,14.4,17.5),'fx',sec(fx,14.4,17.5),'| events',len(ev))
S=mix.mean(1);n=SR//2;K=len(S)//n;F=np.abs(np.fft.rfft(S[:K*n].reshape(K,n)*np.hanning(n),axis=1))**2;f=np.fft.rfftfreq(n,1/SR)
for a,lo,hi in(('all',20,2e4),('low',20,120)):print(a,' '.join(f'{int(10*np.log10(v+1e-9)-60)}' for v in F[:,(f>=lo)&(f<hi)].sum(1)))
