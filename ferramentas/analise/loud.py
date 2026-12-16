import numpy as np, wave, sys
def load(p):
    w=wave.open(p); return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768, w.getframerate()
def kw(x,sr):  # aproximacao da ponderacao K (shelf agudo + passa-alta), via FFT
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/sr)
    hp=(f/100)**2/(1+(f/100)**2); sh=10**(4*(1/(1+(1500/np.maximum(f,1))**2))/20)
    return np.fft.irfft(X*hp*sh,len(x))
for p in sys.argv[1:]:
    x,sr=load(p); r=[]
    for a,b in ((2.0,3.2),(13.5,15.3),(19.5,21.5)):
        y=kw(x[int(a*sr):int(b*sr)],sr); r.append(20*np.log10(np.sqrt((y**2).mean())))
    print(f'{p:14s} sonoridade (K aprox) lenta/acel/desacel: '+' '.join(f'{v:6.1f}' for v in r)+f'  pico {np.abs(x).max():.2f}')
