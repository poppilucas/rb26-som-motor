# aceleradas parado, cada uma mais alta (estilo do trecho "Elevação de aceleração" do filme)
import numpy as np
FPS=100
# (subida s, pico rpm, descida s, rpm no fundo)
BLIPS=[(0.45,3500,0.40,2000),(0.40,4300,0.45,2600),(0.35,5100,0.45,3100),(0.35,5800,0.85,2700),
       (0.45,6600,0.45,4200),(0.40,7300,2.60,1000)]
def build(lead=1.5, tail=1.5, blips=BLIPS):
    F=[]; base={'boost':0,'speed':0,'starter':0,'crackle':0,'master':1}
    idle=lambda t:1000+45*np.sin(t*2*np.pi*1.3)+30*np.sin(t*2*np.pi*3.1)
    t=0.0
    for i in range(int(lead*FPS)): F.append({'p':dict(base,rpm=idle(t),load=0.18)}); t+=1/FPS
    rpm=1000
    for up,pk,down,lo in blips:
        n=int(up*FPS); r0=rpm
        for i in range(n):
            u=(i+1)/n; r=r0+(pk-r0)*(1-(1-u)**1.6)      # sobe rapido e chega no pico
            F.append({'p':dict(base,rpm=r,load=1.0 if u<0.88 else 0.0)}); t+=1/FPS
        n=int(down*FPS)
        for i in range(n):
            u=(i+1)/n; k=3.0 if lo>1500 else 3.6
            r=lo+(pk-lo)*(np.exp(-k*u)-np.exp(-k))/(1-np.exp(-k))   # cai como motor sem carga
            if lo<=1000: r=max(r,idle(t))
            F.append({'p':dict(base,rpm=r,load=0.0 if (lo>1000 or u<0.75) else 0.18)}); t+=1/FPS
        rpm=r
    for i in range(int(tail*FPS)): F.append({'p':dict(base,rpm=idle(t),load=0.18)}); t+=1/FPS
    return F
