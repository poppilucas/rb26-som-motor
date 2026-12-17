# RB26 – som do motor (Skyline R34 GT-R)

Este repositório guarda o som do motor de um **Nissan Skyline R34 GT-R com RB26 de turbo único e escapamento HKS**, no estilo do filme *2 Fast 2 Furious*.

Há **duas versões** do app, para comparar:

- **Versão 1** (`app/`): o som **não é uma gravação**. Ele é **gerado por código, ao vivo**.
- **Versão 2** (`app2/`, cores roxas): o som vem do áudio **"ChatGPT_R34_RB26_HKS_Teste_02"**, tocado ao vivo conforme o giro e o acelerador. Veja [Versão 2](#versão-2-áudio-do-chatgpt).

Na versão 1, Você informa o giro (rpm) e o quanto o acelerador está pisado, e o motor produz o ronco na hora. Por isso dá pra usar o mesmo motor num site ou num jogo: quando o jogador acelera, o som acompanha.

## O que tem aqui

| Pasta | Conteúdo |
|---|---|
| `motor/dsp.js` | O motor de som: o sintetizador em JavaScript. |
| `motor/perfil_rb26.js` | O timbre do RB26: ronco v10, espirro e turbina v20, freio-motor v22, assovio da turbina v28. |
| `motor/estereo.js` | A ambiência estéreo da versão 1: reflexos diferentes na esquerda e na direita, com o ronco no centro. |
| `motor/partida_rb26.js` | A partida da versão 1: o motor de partida girando ("rrr-rrr") e as primeiras explosões quando o motor pega. Recriada a partir de uma gravação real (veja [Observação](#observação)). |
| `motor/espirro_rb26.js` | O espirro (válvula de alívio) recriado a partir das medidas do filme: o "tiu" que cai de ~770 para ~580 Hz e o "pshh" do ar. |
| `app/RB26_app.html` | **App de teste completo**, num arquivo só. Tem partida, acelerador, freio, câmbio de 6 marchas (subir, reduzir e neutro), conta-giros, velocímetro e turbo. Abra no navegador. |
| `app/index.html`, `app/carro.js` | O mesmo app em arquivos separados. A física básica do carro fica em `carro.js`. |
| `exemplo/index.html` | Teste mínimo ao vivo: clique em **Ligar o motor** e **segure para acelerar** (ou segure a barra de espaço). |
| `audio/` | Os MP3 de demonstração: `v10` é a sequência completa com partida, aceleradas e trocas; `v11` são as aceleradas parado, cada uma mais alta; `v12_espirro` compara o espirro v12 (primeiro) com o antigo; `v20_app` mostra as trocas rápidas (espirro curto) e uma troca lenta (espirro longo); `v22_app` é o app atual: trocas rápidas até a 4ª, pé fora em giro alto (11,5 s) e três reduções freando (14,3, 15,6 e 16,9 s); `versao2_app` é a mesma sequência na versão 2 (áudio do ChatGPT); `v22_app_estereo` é o `v22_app` em estéreo natural; `v26_app_estereo` é a mesma sequência com a partida nova (estrondo ao pegar) e a marcha lenta em ~1100 rpm; `v28_app_estereo` é a mesma sequência com o assovio da turbina enchendo. |
| `app2/RB26_app_v2.html`, `app2/index.html` | **Versão 2** do app (cores roxas, selo "VERSÃO 2"): mesma física e mesmos controles, som do áudio do ChatGPT. |
| `motor2/` | O motor de som da versão 2: `dsp_v2.js` (toca o áudio pelo giro), `mapa_v2.js` (o giro medido em cada trecho do áudio) e `audio_v2.js` (o áudio, em MP3 mono embutido). |
| `ferramentas/` | Scripts para gerar os áudios offline e para calibrar o timbre. `mapa_v2.py` gera o mapa da versão 2. `recria_partida.py` gera a partida. |

## App de teste

Abra o `app/RB26_app.html` no navegador.

| Ação | Celular | Teclado |
|---|---|---|
| Ligar ou desligar | **Ligar** | `L` |
| Acelerar | Segure **ACELERADOR** | `W` / `↑` |
| Frear | Segure **FREIO** (em cima, à direita) | `S` / `↓` |
| Subir marcha | **SUBIR MARCHA ▲** (botão grande à esquerda) | `E` |
| Reduzir marcha | **▼ Reduzir** | `Q` |
| Neutro | **N** | `N` |

- **Partida (v26):** ao tocar em **Ligar**, o motor de partida gira por ~0,9 s ("rrr-rrr", som recriado de uma gravação real). Quando o motor pega, vem o **estrondo**: o giro sobe rápido até ~2400 rpm com força total e assenta na marcha lenta em ~1,3 s. Se você acelerar durante o estrondo, o acelerador assume. Desligar no meio do arranque corta o som.
- **Marcha lenta:** ~1100 rpm (na versão 1).
- **Embreagem automática:** ela patina na saída (o motor sobe para uns 3800 rpm), corta o acelerador durante a troca e casa o giro ao engatar. Ao reduzir, o giro sobe sozinho.
- **Freio-motor:** com o pé fora e o carro engatado, o motor continua "berrando" enquanto o giro cai, uns 3 dB abaixo do motor acelerando. Em ponto morto o motor gira solto, mais baixo.
- **Redução com "vrum":** ao reduzir andando, o app dá uma acelerada sozinho até o giro da marcha de baixo, com o som em força total.
- **Corte de giro:** acontece em 7900 rpm.
- **Redução bloqueada:** se a marcha de baixo passar do corte de giro, o app não deixa reduzir.
- **Espirro (válvula de alívio):** "tiu" + "pshh". Toca ao trocar de marcha e ao tirar o pé em marcha, com o turbo cheio e o giro a partir de 5000 rpm (em giro baixo não tem espirro).
  - **Curto:** na troca rápida, com o pé no fundo. O pé volta quando a marcha entra, a válvula fecha e o espirro é cortado em ~0,3 s.
  - **Longo:** ao tirar o pé ou trocar devagar. O espirro toca inteiro, ~0,5 s.
- **Assovio da turbina (v28):** enquanto a turbina enche, um assovio encorpado sobe junto com o giro (de ~3 para ~7,5 kHz entre 4000 e 7300 rpm) e fica mais alto até a troca. O espirro corta o assovio. Ao tirar o pé, ele desce devagar, como a turbina perdendo giro.
- **Turbina enchendo:** um "fsss" de ar que cresce no fim de cada marcha (giro alto e turbo cheio) e some no espirro. Ele só entra depois da metade da subida do assovio.
- **Estéreo:** o botão **Som** (abaixo do título) alterna entre *estéreo natural* (padrão), *estéreo aberto* e *mono*, e o app lembra a escolha.
  - O ronco fica seco no centro, e uma ambiência curta (`motor/estereo.js`, tocada num `ConvolverNode`) traz reflexos diferentes em cada lado e uma cauda de 60 a 90 ms. O grave fica fora da ambiência.
  - Somando os dois lados, o som volta praticamente ao mono.
  - Correlação entre esquerda e direita: natural ≈ 0,9, aberto ≈ 0,8.
- **Turbo:** só enche com o carro em marcha, sob carga. Acelerando parado em neutro não enche e não tem espirro.

## Versão 2 (áudio do ChatGPT)

Abra o `app2/RB26_app_v2.html`. Os controles e a física são os mesmos da versão 1. O que muda é de onde sai o som.

- **O áudio:** `ChatGPT_R34_RB26_HKS_Teste_02.mp3`, 27 s, com partida, marcha lenta, aceleradas, saída, três marchas, pé fora, reduções e dois espirros isolados no fim.
- **O mapa:** o giro foi medido a cada 5 ms pela frequência das explosões (giro ÷ 20) e o áudio foi dividido em trechos.

| Trecho do áudio | Giro | Usado quando |
|---|---|---|
| Saída e 1ª, 2ª e 3ª acelerando (7,1 – 16 s) | 1550 – 7850 rpm | pé no acelerador |
| Pé fora e reduções (16,5 – 22,3 s) | 7700 – 890 rpm | pé fora |
| Marcha lenta (22,4 – 24,7 s) | ~990 rpm | parado |
| Arranque e "pegou" (0 – 1,05 s) | – | partida |
| Espirro curto (25,3 s) e longo (26,4 s) | – | troca rápida / tirar o pé |

- **Como toca:**
  - O som sai em pedaços de 2 ciclos do motor (4 voltas), cortados no limite do ciclo e sobrepostos com janela.
  - Se o giro pedido existe no trecho em que o som está, o áudio segue tocando como no original.
  - Se não existe, o som pula para o ponto do áudio com o giro mais próximo e corrige o tom.
  - Acelerando e com o pé fora são duas camadas que se misturam conforme o acelerador.
  - Em ponto morto, com o pé fora, o som fica 3 dB mais baixo.
- **Espirro:** o carro avisa se a troca é rápida, com o pé no fundo (`curto: 1` no evento `bov`). Na troca rápida toca o espirro curto do áudio. Ao tirar o pé ou trocar devagar, toca o longo, que é cortado se o pé voltar.
- **Áudio dentro do app:** o MP3 vai embutido em base64. O navegador decodifica o áudio ao tocar em **Ligar**, e por isso o app de arquivo único tem ~900 KB.

## Como usar num site ou jogo

1. Carregue `motor/dsp.js`, `motor/espirro_rb26.js`, `motor/partida_rb26.js` (opcional) e `motor/perfil_rb26.js` na página, nessa ordem.
2. Crie o *AudioWorklet* do mesmo jeito que o `exemplo/index.html` faz: veja a função `codigoWorklet()`.
3. A cada quadro do jogo, envie o estado do motor:

```js
no.port.postMessage({ set: { rpm: 4500, load: 1 } });   // pé no fundo a 4500 rpm
no.port.postMessage({ set: { rpm: 1000, load: 0.18 } }); // marcha lenta
no.port.postMessage({ bov: 1.0 });                        // troca de marcha ou pé fora com turbo cheio: espirro
no.port.postMessage({ bovCut: 1 });                       // o pé voltou no acelerador durante o espirro: corta (espirro curto)
no.port.postMessage({ arranque: 1 });                     // girou a chave: toca a partida (precisa de motor/partida_rb26.js)
no.port.postMessage({ pararPartida: 1 });                 // desistiu antes de pegar: a partida some em 20 ms
```

### Entradas do motor (`set`)

| Entrada | Valores | O que faz |
|---|---|---|
| `rpm` | 0 – 8000 | Giro do motor. |
| `load` | 0 – 1 | Acelerador: `0` = pé fora, `~0.18` = marcha lenta, `1` = pé no fundo. |
| `boost` | 0 – 1 | Pressão do turbo. Faz a turbina enchendo crescer e serve de referência para a força do espirro (`bov ≈ boost × 1.2`). |
| `starter` | 0 ou 1 | Motor de arranque (partida). |
| `speed` | km/h | Ruído de rodagem quando o carro anda. |
| `master` | 0 – 1 | Volume geral. |
| `ov` | 0 ou 1 | Freio-motor: `1` = pé fora com o carro engatado (ou reduzindo). O motor soa com pelo menos `ovLoad` de carga enquanto o giro cai. Sem `ov` (ou `0`), o pé fora soa como na v20. |

O espirro (`bov`) deve tocar **nas trocas de marcha e ao tirar o pé com o turbo cheio (em marcha)**, não nas aceleradas com o carro parado. Na versão 1, `carro.espRpmMin = 5000` também tira o espirro em giro baixo. Se o pé voltar no acelerador enquanto ele toca (troca rápida), mande `bovCut`: o `app/carro.js` faz isso 0,04 s antes do fim da troca.

## O timbre (perfil)

O som é definido pelos parâmetros de `motor/perfil_rb26.js`. Os principais:

- **`offsets`, `amps`, `alt`**: diferenças entre os cilindros. Dão o ronco "manco" e grave de seis cilindros.
- **`W`, `att`**: formato de cada explosão. Valores maiores deixam o som mais redondo e menos rasgado.
- **`dry`, `dryF`, `bass`, `hpF`**: graves.
- **`toneBase`, `toneLoad`, `toneRpm`**: o abafador. Cortes mais altos deixam o som mais aberto.
- **`eq`**: equalização calibrada no vídeo do HKS: corte em 270 Hz, o "berro" do HKS em 560 Hz e um reforço em 1150 Hz.
- **`rasp`, `raspPow`**: o ruído "rasgado" sob carga. Com `raspPow: 3` ele some na marcha lenta, sem estalos.
- **Espirro**: `esp` (o som de `motor/espirro_rb26.js`), `espAmp` (volume) e `espFade` (o corte do espirro curto, 35 ms). O espirro sintetizado antigo (`chAmp`, `chRep`, `tbAmp` etc.) ficou com volume `0`.
- **Vento ao andar**: `windAmp`, `windF0`, `windK`. Mais baixo e mais grave que antes, para não virar chiado ao tirar o pé.
- **Turbina enchendo** (v19): `spAmp` (volume), `spR0` → `spR1` (faixa de giro em que ela cresce, 4500 a 6500 rpm), `spBp` (quanto depende do turbo), `spHP`, `spLP`, `spLP2` (faixa do ar, ~1,3 a 12 kHz). A turbina antiga (`whAmp`, `hiss`, `hiss2`) e o apito fino de 11 kHz (`twAmp`) ficaram em `0`. `tssX`/`tssW` (v28): o ar só entra depois da metade da subida do assovio (`0.5`) e cresce em `0.2` dela.
- **Assovio da turbina** (v28): `asAmp` (volume), `asF0` → `asF1` (nota, 3150 → 7500 Hz), `asR0` → `asR1` (faixa de giro, 4000 → 7300 rpm), `asDb` (quanto ele cresce ao longo da marcha), `asB0` → `asB1` (pressão do turbo em que ele aparece). O corpo vem de `asDet`/`asDetG` e `asDet2`/`asDetG2` (duas vozes desafinadas), `asSub` (oitava abaixo) e `asNz`/`asNQ` (ar em volta do tom). A descida ao tirar o pé: `asDesc` (volume), `asDescT`, `asDescTau`, `asDescLen`. `asSolo: 1` toca só o assovio, para medir.
- **Freio-motor** (v22, só com `ov: 1`): `ovLoad` (carga mínima do som com o pé fora, `0.6`), `ovR0` → `ovR1` (entra entre 1300 e 2300 rpm, sem mexer na marcha lenta), `ovTone` (abre o abafador como acelerando, `1.0`) e `ovRasp` (o "rasgado" também segue o freio-motor; desligado).
- **Estalos ao tirar o pé**: `popProb`. Valor `0` = desligado.

## Histórico das versões

| Versão | O que mudou |
|---|---|
| v1 | Primeira versão, calibrada nas cenas do filme. |
| v2 – v3 | Entrou o "espirro" (blow-off) da troca, depois corrigido: o chiado estava alto e longo demais. |
| v4 – v5 | Testes: sem o "tiu", depois sem o chiado. |
| v6 | Ronco mais grave, "tiu" mais encorpado e chiado curto. |
| v7 | Sem o som da turbina enchendo. |
| v8 | Sem estalos ao tirar o pé; "tiu" só nas trocas de marcha. |
| v9 | Ronco recalibrado no vídeo do escapamento **HKS Hi-Power**: mais grave e mais redondo, com o "berro" do HKS. |
| v10 | Marcha lenta sem estalos. **É o timbre atual do ronco.** |
| v11 | Aceleradas parado, cada uma mais alta, no estilo da cena do filme. Mesmo timbre da v10. |
| v12 | Espirro novo, "tiu tiu tiu" como no vídeo: o primeiro alto e dois mais baixos, com o ar da turbina no lugar do chiado. Ele toca também ao tirar o pé em giro alto. O vento ao andar ficou mais baixo e a troca de marcha um pouco mais longa (0,32 s). |
| v13 – v15 | Testes de espirro (repetições, "tsiu", "vsiu", outra referência). Nenhum ficou bom. |
| v16 – v18 | Espirro recriado a partir das medidas do filme, quadro a quadro: a nota do "tiu" e o ar em ~37 faixas de frequência. Depois ficou com mais corpo e menos agudo, e o apito fino de 11 kHz saiu. |
| v19 | Turbina enchendo antes da troca, como no filme (versão suave). |
| v20 | Espirro curto na troca rápida e longo ao tirar o pé ou trocar devagar. |
| v21 – v22 | Freio-motor: ao tirar o pé e ao reduzir, o motor continua "berrando" enquanto desacelera (antes ficava 23 dB abaixo, quase sumia). Nas reduções, o "vrum" sai em força total. As trocas com o pé no fundo e as aceleradas paradas ficaram iguais à v20. |
| V2 (app) | Segunda versão do app, com o som do áudio do ChatGPT (`app2/`). A versão 1 continua igual. |
| v22 estéreo | A versão 1 ficou em estéreo: ronco no centro e ambiência com reflexos diferentes em cada lado. O botão **Som** escolhe entre natural, aberto e mono. |
| v26 | Partida nova na versão 1: o arranque recriado de uma gravação real e, quando pega, o estrondo (sobe a ~2400 rpm com força e assenta). A marcha lenta subiu para ~1100 rpm. A versão 2 continua igual. |
| v28 | Assovio da turbina enchendo na versão 1, medido nas cenas do filme e na "Referência espirro": sobe junto com o giro, encorpado, some no espirro e desce devagar ao tirar o pé. O "tss" do ar só entra depois da metade da subida, e o espirro só toca a partir de 5000 rpm. A versão 2 continua igual. **É a versão atual.** |

## Ferramentas

**Gerar os áudios offline.** Requer Python, `numpy` e `playwright`:

```
python ferramentas/gerar_audio.py completo   rb26_completo.wav
python ferramentas/gerar_audio.py aceleradas rb26_aceleradas.wav
python ferramentas/gerar_audio.py completo   teste.wav '{"chAmp":0.4}'   # testar um ajuste no perfil
```

**Recriar o espirro.** `ferramentas/recria_espirro.py` mede um espirro num áudio de referência (a nota do "tiu" e o ar por faixa) e gera um som novo a partir dessas medidas. Foi assim que nasceu o `motor/espirro_rb26.js`.

**Calibrar o timbre.** Os scripts de `ferramentas/analise/` medem ordens do motor, equilíbrio de graves e agudos, o "tiu" e o volume. Eles comparam o som com os vídeos de referência.

**Recriar a partida.** `ferramentas/recria_partida.py` lê a gravação de referência (WAV 48 kHz) e gera o `motor/partida_rb26.js`. Ele usa só o espectro da gravação e reconstrói a onda do zero, com semente fixa. Depois sobe o arranque em 10 dB e deixa a amostra sair suave logo depois que o motor pega, quando o RB26 sintetizado assume.

## Observação

Os áudios de referência (cenas do filme e vídeos do YouTube) **não estão incluídos**, porque têm direitos autorais. Eles foram usados só para medir e comparar. Todo o som deste repositório é gerado do zero pelo código. O espirro foi recriado a partir de medidas (a nota e o volume por faixa de frequência), com ruído e tom sintetizados: não é um recorte do filme.

A partida da versão 1 (`motor/partida_rb26.js`) foi recriada a partir do espectro de ["Car Starting/Ignition On and Off with Idle - Exhaust Mic"](https://freesound.org/s/754779/), de **EvanBoyerman** (Freesound), licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). A gravação original não está no repositório. A onda foi reconstruída (fase nova), o arranque ficou 10 dB mais alto e o som sai logo depois que o motor pega.
