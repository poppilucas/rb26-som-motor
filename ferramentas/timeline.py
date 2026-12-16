import numpy as np
FPS=100
EV=[]
REV_BOV=True   # espirro/tiu nas aceleradas paradas (False = so nas trocas)
def build():
    F=[]; st={'rpm':0,'boost':0,'speed':0}
    def add(dur, rpm_fn, load, boost_tgt=None, speed_fn=None, starter=0, crackle=0, bov=0):
        n=int(dur*FPS)
        for i in range(n):
            u=i/max(1,n-1)
            st['rpm']=rpm_fn(u)
            if boost_tgt is not None:
                tau=1.4 if boost_tgt>st['boost'] else 0.1
                st['boost']+= (boost_tgt-st['boost'])*(1-np.exp(-1/FPS/tau))
            if speed_fn: st['speed']=speed_fn(u)
            fr={'p':{'rpm':st['rpm'],'load':load(u) if callable(load) else load,'boost':st['boost'],'speed':st['speed'],
                     'starter':starter,'crackle':crackle(u) if callable(crackle) else crackle,'master':1}}
            if bov and i==0: fr['bov']=bov; EV.append((len(F)/FPS, st['rpm']))
            F.append(fr)
    lerp=lambda a,b:(lambda u:a+(b-a)*u)
    idle=lambda u:1000+60*np.sin(u*40)+40*np.sin(u*97)   # marcha lenta manca
    # 1) partida
    add(1.1, lambda u:200+60*u+20*np.sin(u*60), 0.03, 0, starter=1)
    add(0.5, lambda u:600+1300*np.sin(np.pi*min(1,u*1.3)/1.0)*(1-u)+400*u, lambda u:0.5*(1-u)+0.18*u, 0)
    add(1.6, idle, 0.18, 0)
    # 2) aceleradas paradas (estilo R34 real)
    for peak in (5700, 6200):
        add(0.6, lambda u,p=peak:1000+(p-1000)*(u**1.4), 1.0, 0.25)
        b=st['boost']; add(0.05, lambda u,p=peak:p, 0.0, 0, bov=b*1.2 if REV_BOV else 0)
        add(2.0, lambda u,p=peak:1000+(p-1000)*np.exp(-u*3.2), lambda u:0.0 if u<0.8 else 0.18, 0, crackle=lambda u:max(0,1-u*1.6))
        add(0.6, idle, 0.18, 0)
    # 3) arrancadas com trocas (estilo filme)
    add(0.8, lambda u:1000+2600*u**0.7, 1.0, 1.0, speed_fn=lerp(0,4))
    pulls=[(3600,5100,2.2,4,22),(4300,5200,2.4,22,36),(4400,5300,2.8,36,50)]
    for k,(a,b_,d,s0,s1) in enumerate(pulls):
        add(d, lerp(a,b_), 1.0, 1.0, speed_fn=lerp(s0,s1))
        if k<len(pulls)-1:
            nxt=pulls[k+1][0]; bb=st['boost']
            add(0.45, lambda u,a=b_,z=nxt:z+(a-z)*np.exp(-u*5), 0.0, 0, speed_fn=lerp(s1,s1), bov=bb*1.2)
    # 4) tirada de pé final: espirro longo, estalos, desaceleração
    bb=st['boost']
    add(3.0, lambda u:2000+3300*np.exp(-u*2.2), 0.0, 0, speed_fn=lerp(50,38), crackle=lambda u:max(0,1-u*1.4), bov=bb*1.3)
    add(1.2, lambda u:1000+1000*np.exp(-u*4), lambda u:0.18*u, 0, speed_fn=lerp(38,30))
    return F
