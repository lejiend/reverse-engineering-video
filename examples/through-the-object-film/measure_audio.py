import numpy as np,glob,wave
from numpy.fft import rfft,irfft,rfftfreq
def rd(f):
    w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(float).mean(1)/32768
for f in sorted(glob.glob('audio/*.wav')):
    x=rd(f);n=4800;e=np.array([np.sqrt((x[i:i+n]**2).mean()) for i in range(0,len(x)-n,n)]);db=20*np.log10(e+1e-6)
    print(f[6:-4],round(len(x)/48000,2),'s peak',round(20*np.log10(abs(x).max()+1e-9),1),'@',round(abs(x).argmax()/48000,2),'|',' '.join(str(int(v)) for v in db[::1 if len(db)<50 else 5]))
x=rd('audio/music.wav');X=rfft(x);X[rfftfreq(len(x),1/48000)>110]=0;l=irfft(X,len(x));n=2400;e=np.array([np.sqrt((l[i:i+n]**2).mean()) for i in range(0,len(l)-n,n)]);d=np.diff(20*np.log10(e+1e-5))
print('music low hits',[(round((i+1)*.05,2),round(20*np.log10(e[i+2]+1e-6))) for i in range(1,len(d)-2) if d[i]>5 and e[i+2]>.02]);print('low per .5s',' '.join(str(int(20*np.log10(e[i:i+10].max()+1e-6))) for i in range(0,len(e),10)))
