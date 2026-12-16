# Recria um espirro (valvula de alivio) a partir de um audio de referencia: mede o "tiu" (nota + harmonicos) e o ar por faixa,
# e gera um som novo com essas medidas (tom sintetizado + ruido aleatorio). Uso: python recria_espirro.py ref.wav '{cfg json}' saida.npy
# cfg do espirro do RB26 (v17B): {"t0":0.12,"t1":0.80,"c0":0.200,"c1":0.360,"tg":0.30,"fg":611,"n0":0.185,"fmin":650,"hc":7,"body":5,"gt":1.6,"det":0.6,"sub":0.25}
import numpy as np, wave, json, sys
from numpy.lib.stride_tricks import sliding_window_view as swv
def load(p):
    w=wave.open(p); x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)/32768
    if w.getnchannels()>1: x=x.reshape(-1,w.getnchannels()).mean(1)
    return x, w.getframerate()
x,sr=load(sys.argv[1]); cfg=json.loads(sys.argv[2]); outp=sys.argv[3]
T0,T1=cfg['t0'],cfg['t1']            # janela do evento na referencia
C0,C1=cfg['c0'],cfg['c1']            # trecho do "tiu"
N=2048; hop=120; win=np.hanning(N); f=np.fft.rfftfreq(N,1/sr); df=sr/N; ampk=2/win.sum()
def frame(xx,t):
    i=int(round(t*sr)); seg=xx[max(0,i-N//2):i+N//2]
    if len(seg)<N: seg=np.pad(seg,(0,N-len(seg)))
    return np.abs(np.fft.rfft(seg*win))
def smooth_med(m,w=25):
    p=np.pad(m,(w//2,w//2),mode='edge'); return np.median(swv(p,w),axis=1)
edges=250*2**(np.arange(0,np.log2(19000/250)*6+1)/6); cen=np.sqrt(edges[:-1]*edges[1:]); NB=len(cen)
bidx=[np.where((f>=a)&(f<b))[0] for a,b in zip(edges[:-1],edges[1:])]
def bandpow(m): p=smooth_med(m)**2; return np.array([p[i].mean() for i in bidx])
def peak(m,fc,tol):
    idx=np.where(abs(f-fc)<tol)[0]; k=idx[np.argmax(m[idx])]
    a,b,c=np.log(m[k-1]+1e-12),np.log(m[k]+1e-12),np.log(m[k+1]+1e-12); p=0.5*(a-c)/(a-2*b+c+1e-12)
    return (k+p)*df, np.exp(b-0.25*(a-c)*p)*ampk
ts=np.arange(T0,T1,hop/sr); M=np.array([frame(x,t) for t in ts])
# ---- tom: trilha guiada
tg,fg=cfg['tg'],cfg['fg']; j0=int(np.argmin(abs(ts-tg))); F=np.zeros(len(ts)); F[j0],_=peak(M[j0],fg,60)
for rng in (range(j0+1,len(ts)),range(j0-1,-1,-1)):
    prev=F[j0]
    for j in rng: F[j],_=peak(M[j],prev,cfg.get('ftol',20)); prev=F[j]
H=cfg.get('H',6); A=np.zeros((len(ts),H))
for j in range(len(ts)):
    sm=smooth_med(M[j])*ampk*1.2   # nivel local do ruido (em amplitude de senoide)
    for h in range(H):
        fc=F[j]*(h+1)
        if fc<sr/2-500:
            _,a=peak(M[j],fc,max(15,0.015*fc)); k=int(round(fc/df)); nz=sm[k]
            A[j,h]=np.sqrt(max(a*a-nz*nz,0))
inC=(ts>=C0)&(ts<=C1)
def movavg(v,w): k=np.ones(w)/w; return np.convolve(np.pad(v,(w//2,w//2),mode='edge'),k,mode='valid')[:len(v)]
Fs=movavg(F,9); As=np.array([movavg(A[:,h],9) for h in range(H)]).T
fade=np.clip((ts-C0)/0.008,0,1)*np.clip((C1-ts)/0.015,0,1); As*=fade[:,None]; As[~inC]=0
# ---- ruido: potencia por banda acima do piso do clipe
Bp=np.array([bandpow(M[j]) for j in range(len(ts))])
tt=np.arange(0.03,len(x)/sr-0.03,0.02); floor=np.percentile(np.array([bandpow(frame(x,t)) for t in tt]),cfg.get('pct',15),axis=0)
Add=np.maximum(Bp-floor*cfg.get('fk',1.0),0)
Add[:, cen<cfg.get('fmin',300)]=0
hc=cfg.get('hc',0); body=cfg.get('body',0)
hcf=cfg.get('hcf',4000); gdb=np.where(cen>hcf,-hc*np.log2(np.maximum(cen,1)/hcf),0.0)
gdb+=body*np.clip(1-np.abs(np.log2(cen/1100))/1.0,0,1)   # sino em torno de 1.1 kHz (+-1 oitava)
Add*=10**(gdb/10)[None,:]
# suaviza no tempo (25 ms)
Add=np.array([movavg(Add[:,b],11) for b in range(NB)]).T
nf=np.clip((ts-cfg.get('n0',T0))/0.006,0,1); Add*=nf[:,None]
# ---- sintese
L=int((T1-T0)*sr)+N; tl=np.arange(L)/sr+T0
def interp(v): return np.interp(tl,ts,v)
tone=np.zeros(L); 
for h in range(H):
    fh=interp(Fs*(h+1)); ah=interp(As[:,h]); ph=np.cumsum(2*np.pi*fh/sr)+np.random.rand()*6.28
    tone+=ah*np.sin(ph)
    if cfg.get('det',0): tone+=cfg['det']*ah*np.sin(np.cumsum(2*np.pi*fh*1.006/sr)+1.3)
if cfg.get('sub',0): tone+=cfg['sub']*interp(As[:,0])*np.sin(np.cumsum(2*np.pi*interp(Fs)*0.5/sr))
def noise_from(envB,seed=1):
    rng=np.random.default_rng(seed); Ns=1024; hs=256; ws=np.hanning(Ns); fs=np.fft.rfftfreq(Ns,1/sr)
    out=np.zeros(L+Ns); norm=np.zeros(L+Ns)
    for s0 in range(0,L,hs):
        t=T0+(s0+Ns/2)/sr; pb=np.array([np.interp(t,ts,envB[:,b]) for b in range(NB)])
        pbin=np.interp(np.log(fs+1),np.log(cen),pb,left=0,right=0)
        spec=np.sqrt(pbin)*np.exp(2j*np.pi*rng.random(len(fs)))
        fr=np.fft.irfft(spec,Ns)*ws; out[s0:s0+Ns]+=fr; norm[s0:s0+Ns]+=ws**2
    return out[:L]/np.maximum(norm[:L],1e-3)*0+out[:L]
nz=noise_from(Add)
# calibra por banda: mede o ruido sintetizado do mesmo jeito e corrige
Mn=np.array([frame(np.concatenate([np.zeros(int(T0*sr)),nz]),t) for t in ts]); Bn=np.array([bandpow(m) for m in Mn])
act=Add.sum(1)>Add.sum(1).max()*0.05
corr=Add[act].sum(0)/np.maximum(Bn[act].sum(0),1e-20); corr[~np.isfinite(corr)]=0
nz=noise_from(Add*corr[None,:])
y=tone*cfg.get('gt',1.0)+nz*cfg.get('gn',1.0)
# corta o inicio no comeco do evento
i0=int((cfg.get('n0',T0)-T0)*sr)-int(0.005*sr); y=y[max(0,i0):]
y[:int(0.003*sr)]*=np.linspace(0,1,int(0.003*sr)); y[-int(0.05*sr):]*=np.linspace(1,0,int(0.05*sr))
np.save(outp,y.astype(np.float32))
print('trilha (t,f0,A1..A3 dB):')
for j in np.where(inC)[0][::6]: print(f'  {ts[j]:.3f} {Fs[j]:6.0f} '+' '.join(f'{20*np.log10(As[j,h]+1e-9):6.1f}' for h in range(min(H,4))))
print('ruido medio por banda (dB, so ativo):',' '.join(f'{c/1000:.1f}k:{10*np.log10(v+1e-20):.0f}' for c,v in zip(cen[::3],Add[act].mean(0)[::3])))
print('dur %.2f s, pico %.3f, rms tom %.4f, rms ruido %.4f'%(len(y)/sr,np.abs(y).max(),np.sqrt(np.mean(tone**2)),np.sqrt(np.mean(nz**2))))
