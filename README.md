# RB26 – som do motor (Skyline R34 GT-R)

Este repositório guarda o som do motor de um **Nissan Skyline R34 GT-R com RB26 de turbo único e escapamento HKS**, no estilo do filme *2 Fast 2 Furious*.

O som **não é uma gravação**. Ele é **gerado por código, ao vivo**. Você informa o giro (rpm) e o quanto o acelerador está pisado, e o motor produz o ronco na hora. Por isso dá pra usar o mesmo motor num site ou num jogo: quando o jogador acelera, o som acompanha.

## O que tem aqui

| Pasta | Conteúdo |
|---|---|
| `motor/dsp.js` | O motor de som: o sintetizador em JavaScript. |
| `motor/perfil_rb26.js` | O timbre do RB26 (versão v10, a melhor até agora). |
| `app/RB26_app.html` | **App de teste completo**, num arquivo só. Tem partida, acelerador, freio, câmbio de 6 marchas (subir, reduzir e neutro), conta-giros, velocímetro e turbo. Abra no navegador. |
| `app/index.html`, `app/carro.js` | O mesmo app em arquivos separados. A física básica do carro fica em `carro.js`. |
| `exemplo/index.html` | Teste mínimo ao vivo: clique em **Ligar o motor** e **segure para acelerar** (ou segure a barra de espaço). |
| `audio/` | Os MP3 de demonstração: `v10` é a sequência completa com partida, aceleradas e trocas; `v11` são as aceleradas parado, cada uma mais alta; `v12_espirro` compara o espirro novo (primeiro) com o antigo. |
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
- **Corte de giro:** acontece em 7900 rpm.
- **Redução bloqueada:** se a marcha de baixo passar do corte de giro, o app não deixa reduzir.
- **"Tiu tiu tiu" (espirro):** toca ao trocar de marcha com o turbo cheio e também ao tirar o pé do acelerador em marcha, com o turbo cheio. O primeiro "tiu" é o mais alto; os dois seguintes são mais baixos e vêm junto com o ar da turbina.
- **Turbo:** só enche com o carro em marcha, sob carga. Acelerando parado em neutro não enche e não tem "tiu".

## Como usar num site ou jogo

1. Carregue `motor/dsp.js` e `motor/perfil_rb26.js` na página.
2. Crie o *AudioWorklet* do mesmo jeito que o `exemplo/index.html` faz: veja a função `codigoWorklet()`.
3. A cada quadro do jogo, envie o estado do motor:

```js
no.port.postMessage({ set: { rpm: 4500, load: 1 } });   // pé no fundo a 4500 rpm
no.port.postMessage({ set: { rpm: 1000, load: 0.18 } }); // marcha lenta
no.port.postMessage({ bov: 1.0 });                        // troca de marcha ou pé fora com turbo cheio: "tiu tiu tiu" + ar da turbina
```

### Entradas do motor (`set`)

| Entrada | Valores | O que faz |
|---|---|---|
| `rpm` | 0 – 8000 | Giro do motor. |
| `load` | 0 – 1 | Acelerador: `0` = pé fora, `~0.18` = marcha lenta, `1` = pé no fundo. |
| `boost` | 0 – 1 | Pressão do turbo. Serve de referência para a força do "tiu" (`bov ≈ boost × 1.2`). |
| `starter` | 0 ou 1 | Motor de arranque (partida). |
| `speed` | km/h | Ruído de rodagem quando o carro anda. |
| `master` | 0 – 1 | Volume geral. |

O "tiu" (`bov`) deve tocar **nas trocas de marcha e ao tirar o pé com o turbo cheio (em marcha)**, não nas aceleradas com o carro parado.

## O timbre (perfil)

O som é definido pelos parâmetros de `motor/perfil_rb26.js`. Os principais:

- **`offsets`, `amps`, `alt`**: diferenças entre os cilindros. Dão o ronco "manco" e grave de seis cilindros.
- **`W`, `att`**: formato de cada explosão. Valores maiores deixam o som mais redondo e menos rasgado.
- **`dry`, `dryF`, `bass`, `hpF`**: graves.
- **`toneBase`, `toneLoad`, `toneRpm`**: o abafador. Cortes mais altos deixam o som mais aberto.
- **`eq`**: equalização calibrada no vídeo do HKS: corte em 270 Hz, o "berro" do HKS em 560 Hz e um reforço em 1150 Hz.
- **`rasp`, `raspPow`**: o ruído "rasgado" sob carga. Com `raspPow: 3` ele some na marcha lenta, sem estalos.
- **"Tiu" principal**: `chAmp` (volume), `chHi` / `chLo` (de 810 para 590 Hz), `chMid` / `chW` (quando e quão rápido desce), `chLen` (duração), `chDip` (a "quebra" no meio), `chH2`, `chH3`, `chDet`, `chSub` (corpo).
- **Os dois "tiu" mais baixos**: `chRep`, uma lista de `[início em s, volume, duração em s, Hz inicial, Hz final]`.
- **Ar da turbina** (no lugar do chiado antigo): `tbAmp` (volume), `tbF0` → `tbF1` (o "fuuu" que desce de 2200 para 1100 Hz), `tbHold`, `tbTau` (duração). O chiado antigo (`bvLoAmp`, `bvHiAmp`) ficou em `0`.
- **Vento ao andar**: `windAmp`, `windF0`, `windK`. Mais baixo e mais grave que antes, para não virar chiado ao tirar o pé.
- **Turbina enchendo**: `whAmp`, `hiss`, `hiss2`. Valor `0` = desligado, que é como você preferiu.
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
| v10 | Marcha lenta sem estalos. **É o timbre atual.** |
| v11 | Aceleradas parado, cada uma mais alta, no estilo da cena do filme. Mesmo timbre da v10. |
| v12 | Espirro novo, "tiu tiu tiu" como no vídeo: o primeiro alto e dois mais baixos, com o ar da turbina no lugar do chiado. Ele toca também ao tirar o pé em giro alto. O vento ao andar ficou mais baixo e a troca de marcha um pouco mais longa (0,32 s). |

## Ferramentas

**Gerar os áudios offline.** Requer Python, `numpy` e `playwright`:

```
python ferramentas/gerar_audio.py completo   rb26_completo.wav
python ferramentas/gerar_audio.py aceleradas rb26_aceleradas.wav
python ferramentas/gerar_audio.py completo   teste.wav '{"chAmp":0.4}'   # testar um ajuste no perfil
```

**Calibrar o timbre.** Os scripts de `ferramentas/analise/` medem ordens do motor, equilíbrio de graves e agudos, o "tiu" e o volume. Eles comparam o som com os vídeos de referência.

## Observação

Os áudios de referência (cenas do filme e vídeos do YouTube) **não estão incluídos**, porque têm direitos autorais. Eles foram usados só para medir e comparar. Todo o som deste repositório é gerado do zero pelo código.
