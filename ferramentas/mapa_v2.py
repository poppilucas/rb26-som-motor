"""Gera motor2/mapa_v2.js: mede o giro (rpm) em cada trecho do audio da versao 2.
Uso:  python mapa_v2.py audio_mono_48k.wav ../motor2/mapa_v2.js
O giro sai da frequencia de explosao do 6 cilindros (rpm/20): para cada quadro de 5 ms procura, perto do giro do
quadro anterior, a frequencia cujos harmonicos (1x..8x) somam mais energia. Cada trecho comeca de um giro conhecido
(visto no espectrograma) e segue por continuidade; a marcha lenta usa janela longa (o motor quase nao varia)."""
import sys, json, wave, numpy as np
# nome, inicio (s), fim (s), giro conhecido para comecar, sentido ('frente' a partir do inicio, 'tras' a partir do fim)
TRECHOS=[('carga_saida',7.08,7.42,3214,'tras'),('carga_1a_plato',7.42,8.20,3214,'frente'),('carga_1a',8.20,9.45,3157,'frente'),
         ('carga_2a',9.88,12.22,4603,'frente'),('carga_3a',12.50,16.00,5528,'frente'),('alivio_3a',16.45,19.78,7644,'frente'),
         ('alivio_red1',20.10,21.15,5971,'frente'),('alivio_red2',21.40,22.25,4130,'frente'),('lenta',22.40,24.68,1000,'lenta')]
CAMADAS={'carga':['carga_saida','carga_1a_plato','carga_1a','carga_2a','carga_3a','lenta'],'alivio':['alivio_3a','alivio_red1','alivio_red2','lenta']}
PARTIDA={'arranque':[0.04,0.52],'laco':0.20,'pegou':[0.60,1.05]}       # "tec-tec" do arranque e o "pegou"
ESPIRRO={'curto':[25.30,25.64],'longo':[26.38,26.90]}                  # os dois espirros isolados no fim do audio
def media(v,k): return np.convolve(np.pad(v,(k//2,k//2),mode='edge'),np.ones(k)/k,mode='valid')
def mede(x,sr,a,b,seed,modo,hop=240):
    if modo=='lenta':
        Nw,Nf=8192,65536; f=np.fft.rfftfreq(Nf,1/sr); win=np.hanning(Nw); ts=np.arange(a,b,hop/sr); r=[]
        for t in ts:
            i=int(t*sr); s=x[max(0,i-Nw//2):i+Nw//2]; s=np.pad(s,(0,Nw-len(s)))*win; S=np.log(np.abs(np.fft.rfft(s,Nf))+1e-6)
            Fc=np.linspace(43,60,341); r.append(Fc[np.argmax(np.interp(np.outer(Fc,[1,2,3,4]),f,S)@np.array([1,.8,.6,.5]))]*20)
        return ts,media(np.array(r),41)
    Nw,Nf=2048,65536; f=np.fft.rfftfreq(Nf,1/sr); win=np.hanning(Nw)
    ts=np.arange(a,b,hop/sr); ordem=ts if modo=='frente' else ts[::-1]; r=[seed]
    for t in ordem[1:]:
        i=int(t*sr); s=x[i-Nw//2:i+Nw//2]*win; S=np.log(np.abs(np.fft.rfft(s,Nf))+1e-6)
        F0=r[-1]/20; Fc=F0*np.exp(np.linspace(-0.07,0.07,281)); nk=8 if F0>120 else 6
        r.append(Fc[np.argmax(np.interp(np.outer(Fc,np.arange(1,nk+1)),f,S).mean(1))]*20)
    r=np.array(r) if modo=='frente' else np.array(r)[::-1]
    return ts,media(r,21 if modo=='frente' else 11)
if __name__=='__main__':
    w=wave.open(sys.argv[1]); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)/32768
    if w.getnchannels()>1: x=x.reshape(-1,w.getnchannels()).mean(1)
    tre={}
    for nm,a,b,seed,modo in TRECHOS:
        ts,r=mede(x,sr,a,b,seed,modo); tre[nm]={'t0':round(float(ts[0]),4),'dt':240/sr,'rpm':[int(round(v)) for v in r]}
        print(f'{nm:15s} {a:5.2f}-{b:5.2f} s: {r[0]:5.0f} -> {r[-1]:5.0f} rpm')
    M={'fonte':'ChatGPT_R34_RB26_HKS_Teste_02.mp3','trechos':tre,'camadas':CAMADAS,'partida':PARTIDA,'espirro':ESPIRRO}
    hdr=("// Mapa do audio da versao 2: giro (rpm) medido a cada 5 ms em cada trecho do audio, e onde ficam a partida e os espirros.\n"
         "// trechos: t0 = inicio no audio (s), dt = passo (s), rpm = giro medido. camadas: trechos usados acelerando (carga) e com o pe fora (alivio).\n"
         "// Gerado por ferramentas/mapa_v2.py\n")
    open(sys.argv[2],'w').write(hdr+'const RB26_V2_MAPA='+json.dumps(M,separators=(',',':'))+';\n')
