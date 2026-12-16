import numpy as np, wave, sys
sr=48000
def load(p):
    w=wave.open(p); return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
x=load(sys.argv[1]); T=float(sys.argv[2]); n=2048
def bands(t):
    i=int(t*sr); S=np.abs(np.fft.rfft(x[i-n//2:i+n//2]*np.hanning(n)))**2; f=np.fft.rfftfreq(n,1/sr)
    b=lambda a,z:10*np.log10(S[(f>=a)&(f<z)].sum()+1e-9); return [b(1000,3000),b(3000,6000)]
pre=bands(T-0.1)
print(f'troca {T}s  1-3k / 3-6k:',' '.join(f'{dt:+.2f}:{bands(T+dt)[0]-pre[0]:+.0f}/{bands(T+dt)[1]-pre[1]:+.0f}' for dt in (0.05,0.15,0.25,0.35,0.45,0.6,0.8,1.0)))
