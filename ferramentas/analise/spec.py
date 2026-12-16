import sys, numpy as np, wave
from PIL import Image, ImageDraw
def load(p):
    w=wave.open(p); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
    return x, sr
def spec_img(x, sr, fmax, out, n=4096, hop=480, W=1400, H=420, title='', db=70, logf=False):
    win=np.hanning(n); fr=[]
    for i in range(0,len(x)-n,hop): fr.append(np.abs(np.fft.rfft(x[i:i+n]*win)))
    S=20*np.log10(np.array(fr).T+1e-7); binhz=sr/n
    if logf:
        f=np.geomspace(30,fmax,H); idx=np.clip((f/binhz).astype(int),0,S.shape[0]-1); S=S[idx]
    else:
        S=S[:int(fmax/binhz)]
    S=np.clip((S-S.max()+db)/db,0,1); img=(np.flipud(S)*255).astype(np.uint8)
    im=Image.fromarray(img).resize((W,H))
    im=Image.merge('RGB',(im.point(lambda v:min(255,int(v*1.6))),im.point(lambda v:max(0,int((v-60)*1.4))),im.point(lambda v:max(0,int((v-150)*2.5)))))
    L=50; canvas=Image.new('RGB',(W+L,H+40),'black'); canvas.paste(im,(L,0)); d=ImageDraw.Draw(canvas)
    dur=len(x)/sr
    for t in range(0,int(dur)+1):
        X=L+int(t/dur*W); d.line([X,H,X,H+5],fill='white'); d.text((X-4,H+8),f'{t}',fill='white')
    ticks=[50,100,200,500,1000,2000,5000,10000] if logf else list(range(0,int(fmax)+1,int(fmax/10)))
    for f in ticks:
        if f>fmax: continue
        Y = H-int(np.log(f/30)/np.log(fmax/30)*H) if logf else H-int(f/fmax*H)
        if f<30: continue
        d.line([L-5,Y,L+W,Y],fill=(60,60,90)); d.text((2,Y-6),f'{f}',fill='white')
    d.text((L+5,H+22),title+'   (eixo x: segundos; eixo y: Hz)',fill='yellow')
    canvas.save(out)
x,sr=load(sys.argv[1]); name=sys.argv[2]
spec_img(x,sr,1200,f'{name}_low.png',title=name+' 0-1200 Hz (harmonicas do motor)')
spec_img(x,sr,16000,f'{name}_full.png',n=2048,hop=480,title=name+' 30-16000 Hz log',logf=True)
# envelope
rms=[np.sqrt(np.mean(x[i:i+2400]**2)) for i in range(0,len(x)-2400,2400)]
print(name,'dur',round(len(x)/sr,1),'s  rms(dB) per 0.5s:',' '.join(f'{20*np.log10(r+1e-9):.0f}' for r in rms[::10]))
