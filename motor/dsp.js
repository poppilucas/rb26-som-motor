// Motor RB26 (Skyline R34, turbo unico, escape HKS) - sintetizador procedural.
// Funciona ao vivo (AudioWorklet no navegador) e offline. Veja ../README.md
function bqNew(){return {b0:1,b1:0,b2:0,a1:0,a2:0,x1:0,x2:0,y1:0,y2:0};}
function bqSet(f,type,freq,Q,sr){
  if(freq>sr*0.45)freq=sr*0.45; if(freq<10)freq=10;
  var w=2*Math.PI*freq/sr,cs=Math.cos(w),sn=Math.sin(w),al=sn/(2*Q),a0=1+al,b0,b1,b2;
  if(type===0){b0=(1-cs)/2;b1=1-cs;b2=b0;} else if(type===1){b0=al;b1=0;b2=-al;} else {b0=(1+cs)/2;b1=-(1+cs);b2=b0;}
  f.b0=b0/a0;f.b1=b1/a0;f.b2=b2/a0;f.a1=-2*cs/a0;f.a2=(1-al)/a0;
}
function bqPeak(f,freq,Q,g,sr){
  var A=Math.pow(10,g/40),w=2*Math.PI*Math.min(freq,sr*0.45)/sr,cs=Math.cos(w),al=Math.sin(w)/(2*Q),a0=1+al/A;
  f.b0=(1+al*A)/a0;f.b1=-2*cs/a0;f.b2=(1-al*A)/a0;f.a1=-2*cs/a0;f.a2=(1-al/A)/a0;
}
function bqRun(f,x){var y=f.b0*x+f.b1*f.x1+f.b2*f.x2-f.a1*f.y1-f.a2*f.y2;f.x2=f.x1;f.x1=x;f.y2=f.y1;f.y1=y;return y;}
class EngineDSP{
  constructor(sr,P){
    this.sr=sr;this.isr=1/sr;this.P=Object.assign({},P);
    this.P.d1=Math.round(P.pipes[0]*sr/1000);this.P.d2=Math.round(P.pipes[1]*sr/1000);
    this.cur={rpm:0,load:0,boost:0,speed:0,starter:0,crackle:0,master:1};this.tgt=Object.assign({},this.cur);
    const k=s=>1-Math.exp(-1/(s*sr));
    this.k={rpm:k(.012),load:k(.018),boost:k(.05),speed:k(.1),starter:k(.03),crackle:k(.05),master:k(.05)};
    this.theta=0;this.M=8191;this.b1=new Float32Array(8192);this.b2=new Float32Array(8192);this.wi=0;this.l1=0;this.l2=0;
    this.cg=new Float32Array(16).fill(1);this.lph=new Float32Array(16).fill(1);
    this.dcx=0;this.dcy=0;this.dcR=1-2*Math.PI*25/sr;
    this.muf=bqNew();this.bsF=bqNew();this.dryF=bqNew();this.inF=bqNew();this.hsF=bqNew();this.hsF3=bqNew();this.hsF2=bqNew();this.bvF=bqNew();this.bvF2=bqNew();this.wdF=bqNew();
    this.pop=0;this.popA=0;this.popD=Math.exp(-1/(.006*sr));
    this.bv2=0;this.bvT=9;this.bvS=0;this.chPh=0;this.chPh2=0;this.chPh3=0;this.bvLo=bqNew();this.bvLo2=bqNew();this.bvLo3=bqNew();this.bvLo4=bqNew();this.bvHi=bqNew();this.bov=0;this.bovA=0;this.bovD=Math.exp(-1/(P.bovTau*sr));this.bovK=k(.015);
    this.eqF=(P.eq||[]).map(e=>{const f=bqNew();bqPeak(f,e[0],e[1],e[2],sr);return f;});this.hpF=bqNew();if(P.hpF)bqSet(this.hpF,2,P.hpF,0.7,sr);
    this.wh=0;this.wh2=0;this.st=0;this.road=0;this.road2=0;
    this.tbF=bqNew();this.tbL=bqNew();this.tbN=0;if(P.tbAmp){bqSet(this.tbF,1,P.tbF0,P.tbQ,sr);bqSet(this.tbL,0,P.tbLP||3000,0.7,sr);}
  }
  set(v){Object.assign(this.tgt,v);}
  chVoz(fq,nz){ // voz do "tiu": fundamental + harmonicos, segunda voz desafinada e sub-oitava
    const P=this.P,TAU=2*Math.PI,isr=this.isr;
    this.chPh+=fq*(1+0.004*nz)*isr; if(this.chPh>=1)this.chPh-=1;
    this.chPh2+=fq*1.009*isr; if(this.chPh2>=1)this.chPh2-=1;
    this.chPh3+=fq*0.5*isr; if(this.chPh3>=1)this.chPh3-=1;
    const H2=P.chH2!=null?P.chH2:0.12, H3=P.chH3||0, a=TAU*this.chPh, b=TAU*this.chPh2;
    return Math.sin(a)+H2*Math.sin(2*a)+H3*Math.sin(3*a)+(P.chDet||0)*(Math.sin(b)+H2*Math.sin(2*b)+H3*Math.sin(3*b))+(P.chSub||0)*Math.sin(TAU*this.chPh3);
  }
  bovTrig(s){if(this.P.bovMode===2){this.bvS=s;this.bvT=-this.P.chDelay;}else{this.bov=Math.max(this.bov,s);this.bovA=0;}}
  process(out,n){
    const P=this.P,c=this.cur,t=this.tgt,k=this.k,sr=this.sr,isr=this.isr,TAU=2*Math.PI;
    bqSet(this.dryF,0,P.dryF,0.7,sr);if(P.bass)bqSet(this.bsF,0,P.bassF||140,0.9,sr);bqSet(this.muf,0,P.toneBase+P.toneLoad*c.load+P.toneRpm*c.rpm,.8,sr);
    bqSet(this.inF,1,300+c.rpm*.15,1.0,sr);
    const wf=P.whMin+c.boost*(P.whMax-P.whMin);
    bqSet(this.hsF,1,P.hissF,0.7,sr);bqSet(this.hsF3,1,P.hissF2,0.9,sr); bqSet(this.hsF2,1,P.raspF,1.2,sr);
    bqSet(this.bvF,1,P.bovF,P.bovQ,sr);bqSet(this.bvLo,1,P.bvLoF,1.1,sr);bqSet(this.bvLo2,0,P.bvLoF*1.5,0.7,sr);bqSet(this.bvLo3,2,P.bvLoHP,0.7,sr);bqSet(this.bvLo4,0,P.bvLoF*1.5,0.7,sr);bqSet(this.bvHi,1,P.bvHiF,1.0,sr); bqSet(this.bvF2,2,700,0.7,sr);
    bqSet(this.wdF,1,(P.windF0!=null?P.windF0:500)+c.speed*(P.windK!=null?P.windK:9),.6,sr);
    const roadK=1-Math.exp(-TAU*(90+c.speed*5)/sr), rpmN=Math.min(1.2,c.rpm/P.redline);
    for(let i=0;i<n;i++){
      for(const key in k) c[key]+=(t[key]-c[key])*k[key];
      const rpm=c.rpm,load=c.load;
      this.theta+=rpm*isr/120; if(this.theta>=1)this.theta-=1;
      let ex=0;
      for(let j=0;j<P.cyl;j++){
        let ph=this.theta-P.offsets[j]; if(ph<0)ph+=1;
        if(ph<this.lph[j]){
          this.cg[j]=P.amps[j]*(1+(P.alt||0)*(j%2?-1:1))*(1+P.jitter*(1.6-load)*(Math.random()*2-1));
          if(c.crackle>.02&&Math.random()<P.popProb*c.crackle){this.pop=1;this.popA=.4+Math.random()*.9;}
        }
        this.lph[j]=ph;
        if(ph<P.W){const x=ph/P.W,a=P.att||.08;ex+=(x<a?x/a:Math.exp((a-x)*P.pdec))*(1-x)*this.cg[j];}
      }
      const n1=Math.random()*2-1,n2=Math.random()*2-1,n3=Math.random()*2-1;
      let e=ex*(.2+.8*Math.pow(load,.7))*(1+P.rough*n1*(.35+.65*load));
      let popOut=0; if(this.pop>1e-4){popOut=n2*this.pop*this.popA;e+=popOut*1.6;this.pop*=this.popD;}
      e+=1e-9*n1;
      const dc=e-this.dcx+this.dcR*this.dcy;this.dcx=e;this.dcy=dc;
      const r1=this.b1[(this.wi-P.d1)&this.M],r2=this.b2[(this.wi-P.d2)&this.M];
      this.l1+=(r1-this.l1)*P.damp;this.l2+=(r2-this.l2)*P.damp;
      const y1=dc-P.fb*this.l1,y2=dc-P.fb*this.l2;
      this.b1[this.wi]=y1;this.b2[this.wi]=y2;this.wi=(this.wi+1)&this.M;
      let m=bqRun(this.muf,(y1*P.mix1+y2*(1-P.mix1))+bqRun(this.dryF,dc)*P.dry);
      if(P.bass)m+=bqRun(this.bsF,m)*P.bass;
      const drv=P.drive*(.55+.7*load);
      let s=Math.tanh(m*drv)*P.gain+popOut*.2;
      for(const f of this.eqF)s=bqRun(f,s); if(P.hpF)s=bqRun(this.hpF,s);
      // rasp: rpm-locked broadband (exhaust valve noise), modulated by pulses
      s+=bqRun(this.hsF2,n3)*P.rasp*ex*Math.pow(load,P.raspPow||1);
      s+=bqRun(this.inF,n1)*P.intake*3*Math.pow(load*rpmN,1.2)*(.55+.6*ex);
      // turbo
      const b=c.boost;
      this.wh+=wf*isr;if(this.wh>=1)this.wh-=1;
      s+=Math.sin(TAU*this.wh)*b*b*P.whAmp;
      s+=(bqRun(this.hsF,n2)*P.hiss+bqRun(this.hsF3,n3)*P.hiss2)*Math.pow(b,P.hissPow);
      if(this.bov>1e-4){this.bovA+=(1-this.bovA)*this.bovK;
        const fl=1+P.bovFlutter*Math.sin(TAU*this.theta*3);
        s+=bqRun(this.bvF2,bqRun(this.bvF,n2))*this.bov*this.bovA*P.bovAmp*fl;this.bov*=this.bovD;}
      if(P.bovMode===2&&this.bvT<1.5){
        const T=this.bvT; this.bvT+=isr;
        // 1) "tiu" principal (desliza de chHi para chLo, com a "quebra" no meio) + repeticoes mais baixas
        let vf=0,venv=0; // uma voz so: o principal tem prioridade se houver sobreposicao
        if(T>=0&&T<P.chLen){
          vf=P.chLo+(P.chHi-P.chLo)/(1+Math.exp((T-P.chMid)/(P.chW||0.008)));
          const rl=P.chRel||0.03; venv=Math.min(1,T/0.005)*(T<P.chLen-rl?1:0.5+0.5*Math.cos(Math.PI*(T-(P.chLen-rl))/rl));
          if(P.chDip){const d=(T-P.chDip[0])/P.chDip[1]; venv*=1-P.chDip[2]*Math.exp(-d*d);}
        } else if(P.chRep) for(const r of P.chRep){ // [inicio, ganho, duracao, fIni, fFim]
          const u=T-r[0]; if(u>=0&&u<r[2]){const x=u/r[2]; vf=r[3]+(r[4]-r[3])*x;
            venv=Math.min(1,u/0.004)*(x<0.6?1:0.5+0.5*Math.cos(Math.PI*(x-0.6)/0.4))*r[1]; break;}
        }
        const tone=venv>0?this.chVoz(vf,n3)*venv:0;
        s+=tone*this.bvS*P.chAmp;
        // 2) ar da turbina: ruido em faixa media que "desce" (gira mais devagar) e some
        const Th=T+P.chDelay, atk=Math.min(1,Th/(P.tbAtk||0.015));
        if(P.tbAmp){
          if((this.tbN++&15)===0){const fc=P.tbF1+(P.tbF0-P.tbF1)*Math.exp(-Th/P.tbFTau); bqSet(this.tbF,1,fc,P.tbQ,sr);}
          const dt=Th<P.tbHold?1:Math.exp(-(Th-P.tbHold)/P.tbTau);
          s+=bqRun(this.tbL,bqRun(this.tbF,n1))*dt*atk*P.tbAmp*this.bvS;
        }
        const dl=Th<P.bvHold?1:Math.exp(-(Th-P.bvHold)/P.bvLoTau), dh=Math.exp(-Th/P.bvHiTau);
        s+=(bqRun(this.bvLo4,bqRun(this.bvLo3,bqRun(this.bvLo2,bqRun(this.bvLo,n2))))*dl*P.bvLoAmp+bqRun(this.bvHi,n3)*dh*P.bvHiAmp)*atk*this.bvS;
      }
      if(c.starter>1e-3){this.st+=(rpm*.55+70)*isr;if(this.st>=1)this.st-=1;const comp=.5+.5*Math.cos(TAU*this.theta*P.cyl/2);
        s+=(Math.sin(TAU*this.st)+.45*Math.sin(2*TAU*this.st)+.25*Math.sin(3*TAU*this.st))*c.starter*.09*(.45+.55*comp);}
      this.road+=(n1-this.road)*roadK;this.road2+=(this.road-this.road2)*roadK;
      const sp=c.speed; s+=(this.road2*Math.min(1,sp/40)*1.1+bqRun(this.wdF,n2)*Math.min(1,(sp/70)*(sp/70))*(P.windAmp!=null?P.windAmp:.22))*P.roadAmp;
      out[i]=c.master*Math.tanh(s*.9);
    }
  }
}
