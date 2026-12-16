# envelope de frequencia tracada pelas harmonicas: clip1 vs sintese (mesmo trecho de rpm)
import sys, json, numpy as np
sys.path.insert(0,'../analysis')
from ordtrack import load, ORD
EDGES=np.geomspace(40,2400,19)
def env(x,sr,t0,t1,f0,n=8192,step=0.05,band=0.12,orders=np.arange(1,16.1,0.5)):
    f=np.fft.rfftfreq(n,1/sr); bh=sr/n; F=f0; pts=[]
    for t in np.arange(t0,t1,step):
        i=int(t*sr); S=np.abs(np.fft.rfft(x[i-n//2:i+n//2]*np.hanning(n)))
        m=(f>F*(1-band))&(f<F*(1+band)); F=f[m][np.argmax(S[m])]; o1=F/3
        lv=[]; fq=[]
        for o in orders:
            j=int(round(o*o1/bh)); 
            if j+2>=len(S): continue
            lv.append(20*np.log10(S[max(1,j-1):j+2].max()+1e-9)); fq.append(o*o1)
        lv=np.array(lv); ref=10*np.log10((10**(lv/10)).sum())
        pts+= list(zip(fq,lv-ref))
    pts=np.array(pts); out=[]
    for a,b in zip(EDGES[:-1],EDGES[1:]):
        s=pts[(pts[:,0]>=a)&(pts[:,0]<b),1]; out.append(np.percentile(s,75) if len(s)>3 else np.nan)
    return np.array(out)
def row(name,v): print(f'{name:14s}'+' '.join(' ----' if np.isnan(x) else f'{x:+5.0f}' for x in v))
if __name__=='__main__':
    c,sr=load('../ref/clip1/audio.wav')
    print(' '*14+' '.join(f'{int(np.sqrt(a*b)):5d}' for a,b in zip(EDGES[:-1],EDGES[1:])))
    D=env(c,sr,7.6,9.8,330); R=env(c,sr,2.75,3.3,100,n=4096,step=0.03,band=0.15)
    row('clip1 desce',D); row('clip1 sobe',R)
