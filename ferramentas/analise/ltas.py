import numpy as np, wave, sys
def load(p):
    w=wave.open(p); sr=w.getframerate(); return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768, sr
B=[30,60,120,250,500,1000,2000,4000,8000,16000]
def ltas(x,sr,segs,n=4096):
    acc=0; f=np.fft.rfftfreq(n,1/sr)
    for a,b in segs:
        for i in range(int(a*sr),int(b*sr)-n,n//4): acc=acc+np.abs(np.fft.rfft(x[i:i+n]*np.hanning(n)))**2
    tot=acc[(f>=30)&(f<16000)].sum()
    return np.array([10*np.log10(acc[(f>=B[k])&(f<B[k+1])].sum()/tot) for k in range(len(B)-1)])
def show(name,v): print(f'{name:16s}'+' '.join(f'{x:+6.1f}' for x in v))
if __name__=='__main__':
    c,sr=load('../ref/clip1/audio.wav'); v,sr2=load(sys.argv[1] if len(sys.argv)>1 else '../rb26/rb26_v8.wav')
    print(' '*16+' '.join(f'{B[k]:>6d}' for k in range(len(B)-1)))
    R=[ltas(c,sr,[(2.8,3.35),(4.45,4.95),(6.75,7.3)]), ltas(c,sr,[(3.5,4.3),(7.6,9.8),(1.05,2.5)])]
    V=[ltas(v,sr2,[(3.2,3.8),(6.45,7.05)]), ltas(v,sr2,[(3.9,5.5),(7.15,8.6)]), ltas(v,sr2,[(13.3,15.3)]), ltas(v,sr2,[(1.8,3.1)])]
    show('clip1 subindo',R[0]); show('v  subindo',V[0]); show('  diferenca',V[0]-R[0])
    show('clip1 descendo',R[1]); show('v  descendo',V[1]); show('  diferenca',V[1]-R[1])
    show('v  acel carro',V[2]); show('v  lenta',V[3])
