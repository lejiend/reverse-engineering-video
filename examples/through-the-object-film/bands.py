import sys,numpy as np,subprocess
for f in sys.argv[1:]:
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout;x=np.frombuffer(r,np.float32).astype(float);X=abs(np.fft.rfft(x))**2;q=np.fft.rfftfreq(len(x),1/48000);T=X.sum()
    print(f.split('/')[-1],'share dB',' '.join(f'{a}-{b}:{10*np.log10(X[(q>=a)&(q<b)].sum()/T+1e-9):.1f}' for a,b in [(0,60),(60,120),(120,400),(400,1500),(1500,6000),(6000,20000)]))
