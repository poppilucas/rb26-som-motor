// Motor RB26 - VERSAO 2: em vez de sintetizar, toca o audio "ChatGPT_R34_RB26_HKS_Teste_02" conforme o giro e a carga.
// Como funciona: o audio foi medido (giro em cada instante) e dividido em trechos (acelerando, pe fora, marcha lenta).
// O som sai em "graos" de 2 ciclos do motor (2 voltas cada), cortados nos limites do ciclo e somados com janela:
// se o giro pedido existe no trecho, o audio toca seguido, como o original; se nao, pula para o ponto do audio com o
// giro mais proximo e corrige o tom. Mesma interface do motor da versao 1: set(), bovTrig(), bovCut(), process().
class AmostraDSP{
  constructor(sr,pcm,srcSr,M,P){
    this.sr=sr; this.isr=1/sr; this.x=pcm; this.srcSr=srcSr; this.M=M;
    this.P=Object.assign({gain:1.0,espAmp:1.0,espFade:0.035,neutro:0.7,tol:0.03},P||{});
    this.R={};
    for(const nm in M.trechos){ const r=M.trechos[nm], n=r.rpm.length, ph=new Float64Array(n);
      for(let i=1;i<n;i++) ph[i]=ph[i-1]+0.5*(r.rpm[i]+r.rpm[i-1])/120*r.dt;   // fase em ciclos (1 ciclo = 2 voltas)
      this.R[nm]={nome:nm,t0:r.t0,dt:r.dt,rpm:r.rpm,ph,n}; }
    this.cam={carga:this.camada(M.camadas.carga), alivio:this.camada(M.camadas.alivio)};
    const k=tau=>1-Math.exp(-1/(tau*sr));
    this.k={rpm:k(.01),load:k(.03),master:k(.05),starter:k(.02),ov:k(.05)};
    this.cur={rpm:0,load:0,master:0,starter:0,ov:0,boost:0,speed:0}; this.tgt=Object.assign({},this.cur);
    this.motorG=0; this.part={ativo:false,pos:0,fim:0,g:0,velho:0,xf:0};
    this.esp=null; this.espPos=0; this.espFim=0; this.espG=0; this.espCut=-1;
  }
  camada(nomes){ // tabela giro -> trecho e faixa de tempo com esse giro (preferindo o trecho com mais audio nesse giro)
    const tab=[]; for(let g=500;g<=8500;g+=50){ let best=null;
      for(const nm of nomes){ const r=this.R[nm], tol=Math.max(40,0.02*g); let c=0,a=-1,b=-1;
        for(let i=0;i<r.n;i++) if(Math.abs(r.rpm[i]-g)<=tol){ c++; if(a<0)a=i; b=i; }
        if(c>0&&(!best||c>best.c)) best={r,a,b,c}; }
      tab.push(best); }
    for(let i=0;i<tab.length;i++) if(!tab[i]){ let d=1; while(!tab[i]){ if(i-d>=0&&tab[i-d]&&tab[i-d].c){tab[i]=tab[i-d];break;} if(i+d<tab.length&&tab[i+d]&&tab[i+d].c){tab[i]=tab[i+d];break;} d++; } }
    return {tab,graos:[],prox:0,cursor:null};
  }
  set(v){ Object.assign(this.tgt,v); }
  // tempo (s) em que a fase do trecho vale ph
  tFase(r,ph){ let lo=0,hi=r.n-1; while(hi-lo>1){const m=(lo+hi)>>1; if(r.ph[m]<=ph)lo=m; else hi=m;}
    const f=(ph-r.ph[lo])/Math.max(1e-9,r.ph[hi]-r.ph[lo]); return r.t0+(lo+f)*r.dt; }
  rpmEm(r,t){ const u=(t-r.t0)/r.dt, i=Math.max(0,Math.min(r.n-2,Math.floor(u))), f=Math.min(1,Math.max(0,u-i)); return r.rpm[i]+(r.rpm[i+1]-r.rpm[i])*f; }
  novoGrao(L,R,g){
    let r=null,n=0; const tol=Math.max(60,this.P.tol*R);
    if(L.cursor){ const c=L.cursor; if(c.n+2<=c.r.ph[c.r.n-1]){ const t=this.tFase(c.r,c.n+1); if(Math.abs(this.rpmEm(c.r,t)-R)<=tol){ r=c.r; n=c.n+1; } } }
    if(!r){ const e=L.tab[Math.max(0,Math.min(L.tab.length-1,Math.round((R-500)/50)))]; r=e.r;
      const i=e.a+Math.floor(Math.random()*(e.b-e.a+1)); n=Math.round(r.ph[i]); n=Math.max(1,Math.min(Math.floor(r.ph[r.n-1])-1,n)); }
    L.cursor={r,n};
    const tA=this.tFase(r,n-1), tB=this.tFase(r,n+1), rs=this.rpmEm(r,this.tFase(r,n));
    const ratio=Math.max(0.25,Math.min(4,R/Math.max(200,rs)));
    const inc=ratio*this.srcSr/this.sr, len=Math.max(32,Math.round((tB-tA)*this.srcSr/inc));
    L.graos.push({pos:tA*this.srcSr,inc,len,i:0,g}); L.prox=len>>1;
  }
  tocaCamada(L,R,g){ // uma amostra da camada
    if(L.prox<=0) { if(g>1e-3) this.novoGrao(L,R,1); else { L.cursor=null; L.prox=64; } }
    L.prox--; let s=0;
    for(let j=L.graos.length-1;j>=0;j--){ const q=L.graos[j]; const w=0.5-0.5*Math.cos(2*Math.PI*q.i/q.len);
      const p=q.pos, ip=p|0, fr=p-ip; const a=this.x[ip]||0, b=this.x[ip+1]||0; s+=w*(a+(b-a)*fr)*q.g;
      q.pos+=q.inc; if(++q.i>=q.len) L.graos.splice(j,1); }
    return s*g;
  }
  bovTrig(s,curto){ const E=this.M.espirro[curto?'curto':'longo']; if(!E)return;
    this.espPos=E[0]*this.srcSr; this.espFim=E[1]*this.srcSr; this.espG=Math.min(1.2,s)/1.15*this.P.espAmp; this.espCut=-1; this.esp=E; }
  bovCut(){ if(this.esp&&this.espPos<this.espFim&&this.espCut<0) this.espCut=0; }
  process(out,n){
    const c=this.cur,t=this.tgt,k=this.k,P=this.P,M=this.M, rate=this.srcSr/this.sr;
    for(let i=0;i<n;i++){
      for(const key in k) c[key]+=(t[key]-c[key])*k[key];
      const R=Math.max(150,c.rpm);
      // partida: o "tec-tec" do arranque fica em loop enquanto o arranque gira; quando pega, toca o "pegou" do audio
      const pa=this.part;
      if(t.starter>0.5&&!pa.ativo){ pa.ativo=true; pa.pos=M.partida.arranque[0]*this.srcSr; pa.g=1; this.motorG=0; }
      let sp=0;
      if(pa.ativo){
        // saltos (laco do arranque e o "pegou") com 20 ms de transicao, sem estalo
        if(t.starter>0.5&&pa.pos>=M.partida.arranque[1]*this.srcSr){ pa.velho=pa.pos; pa.xf=1; pa.pos=M.partida.laco*this.srcSr; }
        if(t.starter<0.5&&pa.pos<M.partida.pegou[0]*this.srcSr){ pa.velho=pa.pos; pa.xf=1; pa.pos=M.partida.pegou[0]*this.srcSr; }
        const ip=pa.pos|0; sp=(this.x[ip]||0); pa.pos+=rate;
        if(pa.xf>0){ sp=sp*(1-pa.xf)+(this.x[pa.velho|0]||0)*pa.xf; pa.velho+=rate; pa.xf-=1/(0.02*this.sr); }
        sp*=pa.g;
        if(t.starter<0.5){ if(pa.pos>M.partida.pegou[1]*this.srcSr){ pa.g-=1/(0.15*this.sr); if(pa.g<=0){pa.ativo=false;pa.g=0;} } }
      }
      // motor: so entra depois que pega
      const alvoM=(t.starter>0.5)?0:c.master; this.motorG+=(alvoM-this.motorG)*(alvoM>this.motorG?1/(0.35*this.sr):1/(0.08*this.sr));
      let s=0;
      if(this.motorG>1e-4){
        const ld=Math.min(1,Math.max(0,(c.load-0.1)/0.8)), wOn=Math.sin(ld*Math.PI/2), wOff=Math.cos(ld*Math.PI/2)*(R>1300&&c.ov<0.5?P.neutro:1);
        const gR=Math.min(1,R/450);
        s=(this.tocaCamada(this.cam.carga,R,wOn)+this.tocaCamada(this.cam.alivio,R,wOff))*this.motorG*gR;
      } else { this.cam.carga.graos.length=0; this.cam.alivio.graos.length=0; this.cam.carga.cursor=this.cam.alivio.cursor=null; }
      // espirro (valvula): curto na troca rapida, longo ao tirar o pe; corta se o pe voltar
      let e=0;
      if(this.esp&&this.espPos<this.espFim){ const ip=this.espPos|0, fr=this.espPos-ip; e=((this.x[ip]||0)+((this.x[ip+1]||0)-(this.x[ip]||0))*fr)*this.espG; this.espPos+=rate;
        if(this.espCut>=0){ const fd=P.espFade; e*=this.espCut>=fd?0:0.5*(1+Math.cos(Math.PI*this.espCut/fd)); this.espCut+=this.isr; if(this.espCut>=fd)this.espPos=this.espFim; } }
      out[i]=s*P.gain+(sp+e)*P.gain;
    }
  }
}
if(typeof module!=='undefined') module.exports=AmostraDSP;
