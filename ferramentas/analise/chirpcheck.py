import numpy as np, wave, sys
w=wave.open(sys.argv[1]); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
n=4096; f=np.fft.rfftfreq(n,1/sr); r=[]
for T in map(float,sys.argv[2:]):
  for t in np.arange(T+0.09,T+0.15,0.015):
    i=int(t*sr); S=np.abs(np.fft.rfft(x[i-n//2:i+n//2]*np.hanning(n))); m=(f>520)&(f<950); k=np.argmax(S*m)
    r.append(20*np.log10(S[k]/np.median(S[(f>400)&(f<1100)])))
print('tiu: pico %.0f dB acima do entorno (filme: 20-24)'%max(r))
