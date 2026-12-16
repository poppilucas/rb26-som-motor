# varias configuracoes num unico navegador: varredura descendo (pe fora) e subindo (pe no fundo)
import sys, json, base64, numpy as np
sys.path.insert(0,'../analysis')
from playwright.sync_api import sync_playwright
from ordtrack import track, ORD
SR=48000
RUN="""(spec)=>{const res=[];for(const over of spec.list){
  const prof=Object.assign({},RB26,over), d=new EngineDSP(SR=48000,prof), fps=100, spf=480;
  const out=new Float32Array(spec.frames.length*spf), buf=new Float32Array(spf);
  for(let f=0;f<spec.frames.length;f++){d.set(spec.frames[f]); d.process(buf,spf); out.set(buf,f*spf);}
  const i16=new Int16Array(out.length); let mx=0; for(let i=0;i<out.length;i++)mx=Math.max(mx,Math.abs(out[i]));
  for(let i=0;i<out.length;i++)i16[i]=Math.round(out[i]/mx*30000);
  let bin='';const u8=new Uint8Array(i16.buffer);for(let i=0;i<u8.length;i+=0x8000)bin+=String.fromCharCode.apply(null,u8.subarray(i,i+0x8000));res.push(btoa(bin));}return res;}"""
def frames():
    F=[]; base={'boost':0,'speed':0,'starter':0,'crackle':0,'master':1}
    for i in range(100): F.append(dict(base,rpm=1600,load=0.18))          # 0-1 s assentar
    for i in range(60): u=i/59; F.append(dict(base,rpm=1900+3700*u,load=1.0))   # 1.0-1.6 sobe (como clip1 2.75-3.3)
    for i in range(240): u=i/239; F.append(dict(base,rpm=6200-4800*u**0.8,load=0.0)) # 1.6-4.0 desce (como clip1 7.6-9.8)
    for i in range(150): F.append(dict(base,rpm=4500,load=1.0))           # 4.0-5.5 carga constante 4500
    return F
def run(list_):
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(); pg.goto('about:blank')
        for f in ('dsp.js','profile.js'): pg.add_script_tag(content=open(f).read()+'\nwindow.EngineDSP=EngineDSP;'+('window.RB26=RB26;' if f=='profile.js' else ''))
        r=pg.evaluate(RUN,{'frames':frames(),'list':list_}); b.close()
    return [np.frombuffer(base64.b64decode(x),dtype=np.int16).astype(np.float32)/32768 for x in r]
T_DESC=np.array([-32,-12,-16,-9,-21,0,-23,-19,-23,-21,-28,-21,-26,-27,-28,-28,-31,-26,-31,-29,-32,-32,-31,-30])
T_RISE=np.array([-22,-17,-18,-14,-9,0,-12,-19,-20,-20,-15,-10,-14,-16,-16,-17,-16,-9,-14,-17,-19,-19,-17,-15])
INT=np.isin(ORD,[1,2,4,5,6,7,8,9,10,11,12]); HALF=np.isin(ORD,[1.5])
def score(x):
    d=np.median([r[2] for r in track(x,SR,1.7,3.9,6000/20)],axis=0)
    r=np.median([r[2] for r in track(x,SR,1.05,1.55,2000/20,n=4096,step=0.03,band=0.15)],axis=0)
    c=np.median([r[2] for r in track(x,SR,4.2,5.25,4500/20,n=16384)],axis=0)
    m=INT|HALF; err=np.sqrt(np.mean((d[m]-T_DESC[m])**2)*0.6+np.mean((r[m]-T_RISE[m])**2)*0.4)
    return err,d,r,c
def fmt(v): return ' '.join(f'{o:g}:{x:+.0f}' for o,x in zip(ORD,v) if o in (1,1.5,2,3,4,5,6,7,8,9,10,11,12))
if __name__=='__main__':
    L=json.loads(sys.argv[1]); names=list(L)
    for n,x in zip(names,run([L[k] for k in names])):
        e,d,r,c=score(x); print(f'{n:10s} erro {e:4.1f} | desce {fmt(d)}\n{"":21s} sobe  {fmt(r)}\n{"":21s} 4500c {fmt(c)}')
    print(f'{"alvo":21s} desce {fmt(T_DESC)}\n{"":21s} sobe  {fmt(T_RISE)}')
