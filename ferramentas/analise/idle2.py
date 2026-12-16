import numpy as np, json, sys
from render import render, SR
def frames():
    F=[]
    for i in range(400):
        u=i/399; F.append({'p':{'rpm':1000+60*np.sin(u*40*2/1.6)+40*np.sin(u*97*2/1.6),'load':0.18,'boost':0,'speed':0,'starter':0,'crackle':0,'master':1}})
    return F
def met(y,lo):
    Y=np.fft.rfft(y); f=np.fft.rfftfreq(len(y),1/SR); h=np.fft.irfft(Y*(f>lo),len(y))
    w=int(0.003*SR); e=np.sqrt(np.convolve(h**2,np.ones(w)/w,'same'))
    # irregularidade: variacao do pico de cada pulso (estalo = pulsos desiguais e ruidosos)
    k=4*len(e)//SR  # nada
    lvl=20*np.log10(np.sqrt((h**2).mean())/np.sqrt((y**2).mean()))
    return lvl, 20*np.log10(np.percentile(e,99.5)/np.median(e))
F=frames(); V=json.loads(sys.argv[1])
for name,over in V.items():
    x=render(F,100,over)[int(.5*SR):]
    a=met(x,400); b=met(x,1500)
    print(f'{name:10s} >400Hz: nivel {a[0]:+5.1f} dB, picos {a[1]:4.1f} dB | >1.5k: nivel {b[0]:+5.1f} dB, picos {b[1]:4.1f} dB')
