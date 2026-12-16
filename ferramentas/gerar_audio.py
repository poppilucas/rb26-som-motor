"""Gera os audios offline (WAV 48 kHz) rodando o motor em um Chromium sem tela.
Uso:  python gerar_audio.py completo   saida.wav   -> sequencia de 23 s (partida, aceleradas, 3 trocas)
      python gerar_audio.py aceleradas saida.wav   -> aceleradas parado, cada uma mais alta (estilo filme)
      (opcional) terceiro argumento: JSON com ajustes no perfil, ex. '{"chAmp":0.4}'
Requer: pip install playwright numpy  e  python -m playwright install chromium"""
import sys, os, json, base64, struct, numpy as np
from playwright.sync_api import sync_playwright
AQUI=os.path.dirname(os.path.abspath(__file__)); MOTOR=os.path.join(AQUI,'..','motor'); SR=48000
sys.path.insert(0,AQUI)
RUN="""(spec)=>{
  const prof=Object.assign({},RB26,spec.over||{}), d=new EngineDSP(48000,prof), spf=48000/spec.fps;
  const out=new Float32Array(spec.frames.length*spf), buf=new Float32Array(spf);
  for(let f=0;f<spec.frames.length;f++){const fr=spec.frames[f]; if(fr.bov)d.bovTrig(fr.bov); d.set(fr.p); d.process(buf,spf); out.set(buf,f*spf);}
  const i16=new Int16Array(out.length); for(let i=0;i<out.length;i++)i16[i]=Math.max(-32767,Math.min(32767,Math.round(out[i]*32767)));
  let bin='';const u8=new Uint8Array(i16.buffer);for(let i=0;i<u8.length;i+=0x8000)bin+=String.fromCharCode.apply(null,u8.subarray(i,i+0x8000));return btoa(bin);}"""
def render(frames,fps,over=None):
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(); pg.goto('about:blank')
        for f,exp in (('dsp.js','window.EngineDSP=EngineDSP;'),('espirro_rb26.js','window.RB26_ESPIRRO=RB26_ESPIRRO;'),('perfil_rb26.js','window.RB26=RB26;')):
            pg.add_script_tag(content=open(os.path.join(MOTOR,f),encoding='utf-8').read()+'\n'+exp)
        b64=pg.evaluate(RUN,{'frames':frames,'fps':fps,'over':over or {}}); b.close()
    return np.frombuffer(base64.b64decode(b64),dtype=np.int16).astype(np.float32)/32768
def wav(path,x):
    pcm=(np.clip(x,-1,1)*32767).astype(np.int16).tobytes()
    with open(path,'wb') as f:
        f.write(b'RIFF'+struct.pack('<I',36+len(pcm))+b'WAVEfmt '+struct.pack('<IHHIIHH',16,1,1,SR,SR*2,2,16)+b'data'+struct.pack('<I',len(pcm))+pcm)
if __name__=='__main__':
    modo=sys.argv[1] if len(sys.argv)>1 else 'completo'; saida=sys.argv[2] if len(sys.argv)>2 else f'rb26_{modo}.wav'
    over=json.loads(sys.argv[3]) if len(sys.argv)>3 else {}
    if modo=='completo':
        import timeline; timeline.REV_BOV=False; fr=timeline.build(); fps=timeline.FPS
    else:
        import timeline_rev; fr=timeline_rev.build(); fps=timeline_rev.FPS
    x=render(fr,fps,over); x=x/(np.abs(x).max()+1e-9)*0.89; wav(saida,x); print('ok:',saida,'%.1f s'%(len(x)/SR))
