import numpy as np, wave, sys
def load(p):
    w=wave.open(p); sr=w.getframerate(); return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768, sr
def measure(path, t_pre, t_chirp, t_on):
    x,sr=load(path); n=4096; f=np.fft.rfftfreq(n,1/sr)
    spec=lambda t: np.abs(np.fft.rfft(x[int(t*sr)-n//2:int(t*sr)+n//2]*np.hanning(n)))
    S=spec(t_pre); m=(f>150)&(f<350); eng=20*np.log10(S[m].max())
    best=max(20*np.log10(spec(t)[(f>550)&(f<850)].max()) for t in np.arange(t_chirp-0.03,t_chirp+0.04,0.01))
    P=lambda t,a,b: 10*np.log10((spec(t)[(f>=a)&(f<b)]**2).sum())
    pre=[P(t_pre,1000,3000),P(t_pre,3000,6000)]
    out=[]
    for dt in (0.02,0.08,0.15,0.25,0.35,0.45):
        out.append(f'+{dt:.2f}s: 1-3k {P(t_on+dt,1000,3000)-pre[0]:+.0f} 3-6k {P(t_on+dt,3000,6000)-pre[1]:+.0f}')
    print(f'{path.split("/")[-1]}: tiu vs explosoes(antes) {best-eng:+.0f} dB | chiado vs antes da troca: '+' | '.join(out))
if __name__=='__main__':
    measure('../ref/bov/audio.wav',2.35,2.60,2.47)
    measure('../ref/bov/audio.wav',0.10,0.31,0.17)
