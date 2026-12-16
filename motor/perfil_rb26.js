// Perfil de timbre do RB26 (motor: v10, calibrado no video HKS Hi-Power; espirro: v12, "tiu tiu tiu"). Veja ../README.md
const RB26={cyl:6,
  offsets:[0,0.1667,0.3333,0.5,0.6667,0.8333],   // irregularidade que se repete a cada volta (coletor do turbo único)
  amps:[1,0.45,0.72,1,0.45,0.72],
  jitter:.06,rough:.12,W:0.13,pdec:8,pipes:[2.4,0.65],mix1:.7,fb:.5,damp:.55,dry:2.3,dryF:260,
  toneBase:200,toneLoad:1200,toneRpm:0.05,drive:1.9,gain:.75,rasp:1.0,raspF:750,intake:.08,
  popProb:0,roadAmp:.25,windAmp:.06,windF0:300,windK:4,redline:8000,   // vento baixo e grave: sem chiado ao tirar o pe
  whMin:7500,whMax:12200,whAmp:0,hissF:4500,hiss:0,hissF2:9000,hiss2:0,hissPow:3,
  bovF:1700,bovQ:.8,bovTau:.32,bovAmp:1.6,bovFlutter:0,
  // espirro (valvula de alivio): "tiu" principal com a quebra no meio + dois "tiu" mais baixos + ar da turbina
  bovMode:2,chDelay:.03,chHi:810,chLo:590,chMid:.045,chW:.014,chLen:.13,chRel:.035,chDip:[.042,.012,.6],chAmp:0.31,
  chH2:0.3,chH3:0.12,chDet:0.5,chSub:0.35,
  chRep:[[.135,.19,.055,750,690],[.255,.26,.05,760,700]],          // [inicio s, volume, duracao s, Hz inicial, Hz final]
  tbAmp:.8,tbF0:2200,tbF1:1100,tbFTau:.2,tbQ:1.2,tbLP:3000,tbAtk:.02,tbHold:.12,tbTau:.12,   // "fuuu" da turbina (no lugar do chiado)
  bvLoF:1400,bvLoHP:950,bvHiF:4200,bvLoAmp:0,bvHiAmp:0,bvHold:0.07,bvLoTau:0.16,bvHiTau:.1,
  bass:0.2,bassF:140,alt:0.12,att:0.2,eq:[[270,0.8,-7],[560,2.2,6],[1150,0.8,4]],hpF:55,raspPow:3};
