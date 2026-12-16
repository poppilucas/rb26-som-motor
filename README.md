# RB26 – som do motor (Skyline R34 GT-R)

Este repositório guarda o som do motor de um **Nissan Skyline R34 GT-R com RB26 de turbo único e escapamento HKS**, no estilo do filme *2 Fast 2 Furious*.

O som **não é uma gravação**. Ele é **gerado por código, ao vivo**. Você informa o giro (rpm) e o quanto o acelerador está pisado, e o motor produz o ronco na hora. Por isso dá pra usar o mesmo motor num site ou num jogo: quando o jogador acelera, o som acompanha.

## O que tem aqui

| Pasta | Conteúdo |
|---|---|
| `motor/dsp.js` | O motor de som: o sintetizador em JavaScript. |
| `motor/perfil_rb26.js` | O timbre do RB26: ronco v10, espirro e turbina v20, freio-motor v22. |
| `motor/espirro_rb26.js` | O espirro (válvula de alívio) recriado a partir das medidas do filme: o "tiu" que cai de ~770 para ~580 Hz e o "pshh" do ar. |
| `app/RB26_app.html` | **App de teste completo**, num arquivo só. Tem partida, acelerador, freio, câmbio de 6 marchas (subir, reduzir e neutro), conta-giros, velocímetro e turbo. Abra no navegador. |
| `app/index.html`, `app/carro.js` | O mesmo app em arquivos separados. A física básica do carro fica em `carro.js`. |
| `exemplo/index.html` | Teste mínimo ao vivo: clique em **Ligar o motor** e **segure para acelerar** (ou segure a barra de espaço). |
| `audio/` | Os MP3 de demonstração: `v10` é a sequência completa com partida, aceleradas e trocas; `v11` são as aceleradas parado, cada uma mais alta; `v12_espirro` compara o espirro v12 (primeiro) com o antigo; `v20_app` mostra as trocas rápidas (espirro curto) e uma troca lenta (espirro longo); `v22_app` é o app atual: trocas rápidas até a 4ª, pé fora em giro alto (11,5 s) e três reduções freando (14,3, 15,6 e 16,9 s). |
| `ferramentas/` | Scripts para gerar os áudios offline e para calibrar o timbre. |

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

- **Embreagem automática:** ela patina na saída (o motor sobe para uns 3800 rpm), corta o acelerador durante a troca e casa o giro ao engatar. Ao reduzir, o giro sobe sozinho.
- **Freio-motor:** com o pé fora e o carro engatado, o motor continua "berrando" enquanto o giro cai, uns 3 dB abaixo do motor acelerando. Em ponto morto o motor gira solto, mais baixo.
- **Redução com "vrum":** ao reduzir andando, o app dá uma acelerada sozinho até o giro da marcha de baixo, com o som em força total.
- **Corte de giro:** acontece em 7900 rpm.
- **Redução bloqueada:** se a marcha de baixo passar do corte de giro, o app não deixa reduzir.
- **Espirro (válvula de alívio):** "tiu" + "pshh". Toca ao trocar de marcha e ao tirar o pé em marcha, com o turbo cheio.
  - **Curto:** na troca rápida, com o pé no fundo. O pé volta quando a marcha entra, a válvula fecha e o espirro é cortado em ~0,3 s.
  - **Longo:** ao tirar o pé ou trocar devagar. O espirro toca inteiro, ~0,5 s.
- **Turbina enchendo:** um "fsss" de ar que cresce no fim de cada marcha (giro alto e turbo cheio) e some no espirro.
- **Turbo:** só enche com o carro em marcha, sob carga. Acelerando parado em neutro não enche e não tem espirro.

## Como usar num site ou jogo

1. Carregue `motor/dsp.js`, `motor/espirro_rb26.js` e `motor/perfil_rb26.js` na página, nessa ordem.
2. Crie o *AudioWorklet* do mesmo jeito que o `exemplo/index.html` faz: veja a função `codigoWorklet()`.
3. A cada quadro do jogo, envie o estado do motor:

```js
no.port.postMessage({ set: { rpm: 4500, load: 1 } });   // pé no fundo a 4500 rpm
no.port.postMessage({ set: { rpm: 1000, load: 0.18 } }); // marcha lenta
no.port.postMessage({ bov: 1.0 });                        // troca de marcha ou pé fora com turbo cheio: espirro
no.port.postMessage({ bovCut: 1 });                       // o pé voltou no acelerador durante o espirro: corta (espirro curto)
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

O espirro (`bov`) deve tocar **nas trocas de marcha e ao tirar o pé com o turbo cheio (em marcha)**, não nas aceleradas com o carro parado. Se o pé voltar no acelerador enquanto ele toca (troca rápida), mande `bovCut`: o `app/carro.js` faz isso 0,04 s antes do fim da troca.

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
- **Turbina enchendo** (v19): `spAmp` (volume), `spR0` → `spR1` (faixa de giro em que ela cresce, 4500 a 6500 rpm), `spBp` (quanto depende do turbo), `spHP`, `spLP`, `spLP2` (faixa do ar, ~1,3 a 12 kHz). A turbina antiga (`whAmp`, `hiss`, `hiss2`) e o apito fino de 11 kHz (`twAmp`) ficaram em `0`.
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
| v21 – v22 | Freio-motor: ao tirar o pé e ao reduzir, o motor continua "berrando" enquanto desacelera (antes ficava 23 dB abaixo, quase sumia). Nas reduções, o "vrum" sai em força total. As trocas com o pé no fundo e as aceleradas paradas ficaram iguais à v20. **É a versão atual.** |

## Ferramentas

**Gerar os áudios offline.** Requer Python, `numpy` e `playwright`:

```
python ferramentas/gerar_audio.py completo   rb26_completo.wav
python ferramentas/gerar_audio.py aceleradas rb26_aceleradas.wav
python ferramentas/gerar_audio.py completo   teste.wav '{"chAmp":0.4}'   # testar um ajuste no perfil
```

**Recriar o espirro.** `ferramentas/recria_espirro.py` mede um espirro num áudio de referência (a nota do "tiu" e o ar por faixa) e gera um som novo a partir dessas medidas. Foi assim que nasceu o `motor/espirro_rb26.js`.

**Calibrar o timbre.** Os scripts de `ferramentas/analise/` medem ordens do motor, equilíbrio de graves e agudos, o "tiu" e o volume. Eles comparam o som com os vídeos de referência.

## Observação

Os áudios de referência (cenas do filme e vídeos do YouTube) **não estão incluídos**, porque têm direitos autorais. Eles foram usados só para medir e comparar. Todo o som deste repositório é gerado do zero pelo código. O espirro foi recriado a partir de medidas (a nota e o volume por faixa de frequência), com ruído e tom sintetizados: não é um recorte do filme.
