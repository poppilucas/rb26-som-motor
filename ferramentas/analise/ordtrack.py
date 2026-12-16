import numpy as np, wave, sys
def load(p):
    w=wave.open(p); sr=w.getframerate(); return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768, sr
ORD=np.arange(0.5,12.01,0.5)
def track(x,sr,t0,t1,f0,n=8192,step=0.05,band=0.12):
    """segue a linha de disparo (ordem 3) começando em f0 Hz; devolve lista (t,F3,niveis por ordem rel. ordem 3)"""
    f=np.fft.rfftfreq(n,1/sr); bh=sr/n; F=f0; out=[]
    for t in np.arange(t0,t1,step):
        i=int(t*sr); S=np.abs(np.fft.rfft(x[i-n//2:i+n//2]*np.hanning(n)))
        m=(f>F*(1-band))&(f<F*(1+band)); F=f[m][np.argmax(S[m])]
        # refina com a 6a ordem quando der
        o1=F/3; lv=[]
        for o in ORD:
            k=o*o1/bh; j=int(round(k)); lv.append(20*np.log10(S[max(1,j-1):j+2].max()+1e-9))
        lv=np.array(lv); out.append((t,F,lv-lv[ORD==3][0]))
    return out
def summary(name,res):
    L=np.array([r[2] for r in res]); med=np.median(L,axis=0)
    print(f'{name:22s} rpm {res[0][1]*20:4.0f}->{res[-1][1]*20:4.0f} | '+' '.join(f'{o:g}:{v:+.0f}' for o,v in zip(ORD,med)))
    return med
if __name__=='__main__':
    c,sr=load('../ref/clip1/audio.wav')
    summary('clip1 desce 7.6-9.8',track(c,sr,7.6,9.8,330))
    summary('clip1 desce 1.05-2.5',track(c,sr,1.05,2.5,195))
    summary('clip1 desce 3.5-4.3',track(c,sr,3.5,4.3,290))
    v,sr=load(sys.argv[1] if len(sys.argv)>1 else '../rb26/rb26_v8.wav')
    summary('v8 desce 3.9-5.5',track(v,sr,3.9,5.5,280))
    summary('v8 desce 7.15-8.6',track(v,sr,7.15,8.6,300))
    summary('v8 acel 13.3-15.3',track(v,sr,13.3,15.3,4300/20))
