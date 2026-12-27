# Pace of the film. KN = (time in the scene's own clock, time in the finished film). Stretch the reading moments here, not the moves.
import json,numpy as np
KN=[(0,0),(1.45,1.6),(2.18,2.7),(3.1,4.0),(3.85,5.55),(4.3,6.25),(4.55,6.55),(5.5,8.1),(6.55,9.7),(6.85,10.6),(7.2,11.0),(7.22,11.8),(7.72,12.4),(7.93,13.6),(8.75,14.6),
 (10.3,16.75),(10.9,17.5),(12.4,20.0),(13.4,21.875),(14.36,24.5),(14.62,25.0),(15.1,25.7),(15.72,27.5),(16.2,28.15),(17.2,30.1),(17.52,30.625),(18.35,31.7),(18.78,32.9),(19.2,33.5),(21,36.0)]
END=KN[-1][1];_x=np.array([k[1] for k in KN],float);_y=np.array([k[0] for k in KN],float)
def _pchip(q):   # smooth, never runs backwards
    h=np.diff(_x);d=np.diff(_y)/h;m=np.zeros(len(_x));w1=2*h[1:]+h[:-1];w2=h[1:]+2*h[:-1];m[1:-1]=(w1+w2)/(w1/d[:-1]+w2/d[1:]);m[0]=d[0];m[-1]=d[-1]
    i=np.clip(np.searchsorted(_x,q,'right')-1,0,len(h)-1);s=(q-_x[i])/h[i];return (1+2*s)*(1-s)**2*_y[i]+s*(1-s)**2*h[i]*m[i]+s*s*(3-2*s)*_y[i+1]+s*s*(s-1)*h[i]*m[i+1]
_q=np.arange(0,END+.02,1/240);_t=_pchip(np.minimum(_q,END))
def O(s):return float(np.interp(s,_t,_q))   # scene time -> film time
if __name__=='__main__':json.dump(dict(end=END,step=1/240,t=[round(float(v),5) for v in _t]),open('work/warp.json','w'));print('film length',END,'s')
