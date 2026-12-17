# Gera motor/partida_rb26.js: o som do motor de partida girando + as primeiras explosoes quando o motor pega.
# Referencia (nao incluida no repositorio): Freesound 754779, "Car Starting/Ignition On and Off with Idle - Exhaust Mic",
# por EvanBoyerman, CC BY 4.0 (https://freesound.org/s/754779/), um V6 3.2 gravado no escapamento.
# So a magnitude do espectro (STFT) da referencia e usada; a fase e reconstruida do zero (Griffin-Lim, semente fixa),
# entao a onda gerada e nova. Depois: +10 dB no arranque (no escapamento ele fica baixo demais), ganho para casar com o
# motor sintetizado no instante em que pega e saida suave logo depois (o RB26 sintetizado assume dali em diante).
# uso: python3 recria_partida.py referencia.wav ../motor/partida_rb26.js
import numpy as np, wave, sys, base64
PEG=0.86            # s: onde o motor pega na referencia (as primeiras explosoes)
X0,X1=0.04,0.18     # s depois de PEG: a amostra sai e o motor sintetizado entra (meio cosseno)
ARRANQUE_DB=10.0; GANHO=0.93
w=wave.open(sys.argv[1]); sr=w.getframerate(); assert sr==48000
x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)/32768
if w.getnchannels()>1: x=x.reshape(-1,w.getnchannels()).mean(1)
x=x[:int(1.6*sr)]
N=1024; H=128; win=np.hanning(N)
def stft(y):
    y=np.pad(y,(N,N)); return np.array([np.fft.rfft(y[i:i+N]*win) for i in range(0,len(y)-N,H)])
def istft(S,L):
    y=np.zeros(L+3*N); ws=np.zeros_like(y)
    for j,s in enumerate(S): i=j*H; y[i:i+N]+=np.fft.irfft(s,N)*win; ws[i:i+N]+=win*win
    return (y/np.maximum(ws,1e-6))[N:N+L]
M=np.abs(stft(x)); S=M*np.exp(2j*np.pi*np.random.default_rng(26).random(M.shape))
for it in range(80): S=M*np.exp(1j*np.angle(stft(istft(S,len(x)))))
y=istft(S,len(x))
t=np.arange(len(y))/sr
y*=1+(10**(ARRANQUE_DB/20)-1)*np.clip((PEG-t)/0.04,0,1)
r=np.clip((t-PEG-X0)/(X1-X0),0,1); y*=GANHO*(0.5+0.5*np.cos(np.pi*r))
y=y[:int((PEG+X1)*sr)]
pico=float(np.abs(y).max()); i16=np.round(y/pico*32767).astype('<i2')
js=("// Partida do RB26 (versao 1): motor de partida girando + primeiras explosoes. Recriado por ferramentas/recria_partida.py a partir\n"
    "// do espectro de \"Car Starting/Ignition On and Off with Idle - Exhaust Mic\" por EvanBoyerman (Freesound 754779, CC BY 4.0);\n"
    "// a onda e nova (fase reconstruida). pegou: s ate o motor pegar; x0/x1: s depois disso em que o motor sintetizado entra. 48 kHz, int16.\n"
    "const RB26_PARTIDA={sr:48000,pico:%.6f,n:%d,pegou:%.2f,x0:%.2f,x1:%.2f,b64:\"%s\"};\n"%(pico,len(i16),PEG,X0,X1,base64.b64encode(i16.tobytes()).decode()))
open(sys.argv[2],'w').write(js); print('ok',len(i16),'amostras, pico %.3f'%pico)
