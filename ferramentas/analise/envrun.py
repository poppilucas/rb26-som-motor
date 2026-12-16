import sys, json, numpy as np
from harness import run, score, fmt, SR
from envcmp import env, row, EDGES, load
c,sr=load('../ref/clip1/audio.wav')
D=env(c,sr,7.6,9.8,330); R=env(c,sr,2.75,3.3,100,n=4096,step=0.03,band=0.15)
L=json.loads(sys.argv[1]); names=list(L)
print(' '*14+' '.join(f'{int(np.sqrt(a*b)):5d}' for a,b in zip(EDGES[:-1],EDGES[1:])))
row('clip1 desce',D); row('clip1 sobe',R)
for n,x in zip(names,run([L[k] for k in names])):
    d=env(x,SR,1.7,3.9,300); r=env(x,SR,1.05,1.55,100,n=4096,step=0.03,band=0.15)
    e,od,orr,oc=score(x)
    row(n+' desce',d); row('   dif',d-D); row(n+' sobe',r); row('   dif',r-R); print(f'   ordens desce {fmt(od)}')
