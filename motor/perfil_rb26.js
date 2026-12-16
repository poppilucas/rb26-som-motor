// Perfil de timbre do RB26 (versao v10 - calibrado no video HKS Hi-Power). Veja ../README.md
const RB26={cyl:6,
  offsets:[0,0.1667,0.3333,0.5,0.6667,0.8333],   // irregularidade que se repete a cada volta (coletor do turbo único)
  amps:[1,0.45,0.72,1,0.45,0.72],
  jitter:.06,rough:.12,W:0.13,pdec:8,pipes:[2.4,0.65],mix1:.7,fb:.5,damp:.55,dry:2.3,dryF:260,
  toneBase:200,toneLoad:1200,toneRpm:0.05,drive:1.9,gain:.75,rasp:1.0,raspF:750,intake:.08,
  popProb:0,roadAmp:.25,redline:8000,
  whMin:7500,whMax:12200,whAmp:0,hissF:4500,hiss:0,hissF2:9000,hiss2:0,hissPow:3,
  bovF:1700,bovQ:.8,bovTau:.32,bovAmp:1.6,bovFlutter:0,
  bovMode:2,chDelay:.03,chHi:810,chLo:595,chMid:.05,chLen:0.17,chAmp:0.31,bvLoF:1400,bvLoHP:950,bvHiF:4200,bvLoAmp:1.0,bvHiAmp:0.05,bvHold:0.07,bvLoTau:0.16,bvHiTau:.1,chRel:0.05,chH2:0.3,chH3:0.12,chDet:0.5,chSub:0.35,bass:0.2,bassF:140,alt:0.12,att:0.2,eq:[[270,0.8,-7],[560,2.2,6],[1150,0.8,4]],hpF:55,raspPow:3};
