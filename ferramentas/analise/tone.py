import numpy as np, wave, sys
def load(p):
    w=wave.open(p); return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768, w.getframerate()
SEG={'marcha lenta':(2.0,3.2),'acelerada':(13.5,15.3),'desacel':(19.5,21.5)}
B=[(20,80),(80,200),(200,500),(500,1500),(1500,4000),(4000,12000)]
for p in sys.argv[1:]:
    x,sr=load(p); out=[]
    for name,(a,b) in SEG.items():
        y=x[int(a*sr):int(b*sr)]; n=len(y); S=np.abs(np.fft.rfft(y*np.hanning(n)))**2; f=np.fft.rfftfreq(n,1/sr)
        tot=S[(f>20)&(f<12000)].sum(); cen=(S*f)[(f>20)&(f<12000)].sum()/tot
        lv=[10*np.log10(S[(f>=lo)&(f<hi)].sum()/tot) for lo,hi in B]
        out.append(f"{name}: centro {cen:5.0f}Hz | "+" ".join(f"{v:+5.1f}" for v in lv))
    print(p); [print('   ',o) for o in out]
print('bandas: 20-80 80-200 200-500 500-1.5k 1.5-4k 4-12k (dB do total)')
