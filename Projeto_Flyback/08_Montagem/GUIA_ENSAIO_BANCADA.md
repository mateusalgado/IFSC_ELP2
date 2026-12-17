# Guia de ensaio de bancada – Fonte flyback 12 V / 3 A (UC3845), protótipo de 17/12/2026

Roteiro para medir o protótipo montado (layout rev. B5) e tirar as telas de osciloscópio que entram no relatório. Cada medida tem o ponto de teste, o valor esperado e o requisito que ela comprova. Os valores esperados vêm do cálculo [C] e da simulação [S] do relatório, já corrigidos para as peças que estão na placa.

**Como usar:** siga os ensaios na ordem (E1 a E9). Preencha as tabelas deste guia ou o arquivo `08_Montagem/medicoes.json`. Salve as telas em `08_Montagem/medicoes/osc/` com o nome indicado (C01, C02, …). Ao gerar o relatório, a seção 7 monta sozinha as tabelas teoria × simulação × bancada e põe cada tela ao lado da captura do LTspice correspondente.

## 1. O que esta placa tem de diferente do projeto

| Peça | Projeto | Montado | O que muda no ensaio |
|---|---|---|---|
| Q1 | STF13N65M2, 650 V | 6R190P6, **600 V** | Dreno ≤ **480 V** (80 % de 600 V). Ensaiar só até **220 V~**. **Sem ensaio de curto.** |
| D1 | STPS20150CT (Schottky) | MUR1020CT (ultrarrápido, 200 V) | Perde 2,6 a 3,0 W em vez de 2,1 W: rendimento 1 a 2 pontos menor, dissipador mais quente. |
| C1 | 150 µF / 400 V | 220 µF / 450 V | Vale do *bulk* mais alto. Esperar ≈ 2 min entre desligar e religar em 220 V~ (NTC). |
| R12 | 6,04 kΩ | 6,2 kΩ | f<sub>s</sub> ≈ **63 kHz** (projeto 65 kHz). |
| R16 / R17 | 9,53 kΩ / 2,49 kΩ | 9,1 kΩ / 2,4 kΩ | V<sub>o</sub> nominal **11,96 V**. |
| F1 | T 2 A, 300 V | rápido 2,5 A / 250 V | Só 127 e 220 V~. |
| RT1 | SL10 10003 (17 J) | NTC 10D-11 | Não ligar em 264 V~. |
| CY1 | 2,2 nF Y1 | **não montado** | Mais ruído de modo comum na saída; não medir EMI. |
| U1 | UC3845BN | UC3845AN | Sem diferença para o ensaio. |

Anote na tabela abaixo o que só você sabe (entra na seção 7.1 do relatório):

| Item | Montado |
|---|---|
| R5 / R6 do grampo (valores, potência, série ou paralelo) | |
| Dissipador de Q1 e de D1 (modelo ou dimensões) | |
| Isolação da aba de Q1 e de D1 (mica + bucha?) | |
| L2: número de espiras e fio | |
| U3: letra do *rank* no corpo do PC817 | |
| T1: L<sub>p</sub> (pinos 1–3), L<sub>lk</sub> (1–3 com o secundário em curto), espiras | |

## 2. Segurança e ligação da bancada

O primário fica na tensão da rede retificada (até 311 V em 220 V~). C1 guarda 10 J e leva ≈ 3 min para descarregar sozinho.

1. **Transformador isolador sempre**, entre a rede e o variac. O terra de proteção do osciloscópio continua ligado.
2. **Variac** depois do isolador, começando em zero. Na primeira energização, uma **lâmpada incandescente ou halógena de 40 a 100 W em série** com a fase limita a corrente se houver curto.
3. **Descarregar C1** antes de tocar na placa: resistor de 10 kΩ / 5 W entre TP1 e TP9 por 10 s. Confirmar com o multímetro (< 5 V).
4. **Uma mão só** perto da placa energizada, óculos, bancada sem objetos metálicos soltos. Os dissipadores passam da borda da placa: nada encostado neles.
5. **Terra das ponteiras:** com o isolador, a garra de terra pode ir em **TP9 (PGND)** para medir o primário. Todas as garras do osciloscópio são o mesmo ponto: **nunca** ponha uma garra em TP9 e outra em outro nó do primário.
6. **Primário e secundário em telas separadas.** Para medir a saída, tire as ponteiras do primário e use a garra em **TP11 (SGND)**.
7. **Tensão da ponteira.** A ×10 comum é de 300 V. Com ela o dreno (TP2) só pode ser medido em 90 V~ (≈ 250 V de pico). Em 127 V~ (≈ 300 V) e 220 V~ (≈ 420 a 480 V) use ponteira **×100** ou **sonda diferencial**. O mesmo vale para TP1 em 220 V~ (311 V): use o multímetro.

```
rede ── isolador ── variac ──[lâmpada série, só na 1ª vez]── wattímetro ── J1   placa   J2 ── carga + multímetro (Vo, Io)
```

**Pontos de teste:**

<div class="wide">

![Pontos de teste TP1 a TP11 no protótipo. TP1, TP2 e TP3 ficam encobertos na foto pelo C1 e pelo dissipador do Q1.](../06_Relatorio/assets/foto_prototipo_pontos_teste.jpg)

</div>

| Ponto | Sinal | Referência | Observação |
|---|---|---|---|
| TP1 | BULK (+ de C1) | TP9 | até 311 V em 220 V~ |
| TP2 | dreno de Q1 | TP9 | até ≈ 480 V. Se o dissipador cobrir o ponto: anodo do D2 ou pino 3 do T1 |
| TP3 | SW (source de Q1, tensão em R9 ∥ R10 = 0,34 Ω) | TP9 | I<sub>p</sub> = V / 0,34. Se estiver coberto: usar TP8 |
| TP4 | *gate* | TP9 | 0 a ≈ 14 V |
| TP5 | VCC do U1 | TP9 | 12 a 18 V |
| TP6 | VREF | TP9 | 5,0 V |
| TP7 | COMP (pino 1) | TP9 | 1,5 a 3,5 V |
| TP8 | CS (pino 3, depois do filtro R11/C3) | TP9 | mesma rampa do TP3, sem o pico de borda |
| TP9 | PGND | — | terra do primário |
| TP10 | V<sub>o</sub> (depois de L2/C13) | TP11 | 12 V |
| TP11 | SGND | — | terra do secundário |

**Cargas** (potência ≥ 50 W nas de 3 A): 100 % = 4 Ω (3 A) · 50 % = 8 Ω (1,5 A) · 10 % = 40 Ω (0,3 A) · 5 % = 80 Ω (0,15 A). A fonte precisa de carga mínima de 0,15 A: não ligar em vazio.

**Ajustes do osciloscópio:** compensar as ponteiras antes. Formas de onda de comutação em **5 µs/div** (um período = 15,9 µs). Ciclo da rede em **5 ms/div**. Ondulação de saída com acoplamento CA, **limite de banda de 20 MHz** e a mola de terra curta (sem o fio da garra). Deixar as medidas automáticas na tela (máx., mín., pico a pico, frequência) e salvar em PNG.

## 3. Sequência de ensaios

### E1 – Controle sem rede (fonte de bancada)

Rede desligada e C1 descarregado. Fonte de bancada de **15 V, limite de 50 mA**, com + em TP5 e − em TP9.

| Medida | Onde | Esperado | Medido |
|---|---|---|---|
| VREF | TP6 | 5,0 V ± 0,1 V | |
| Dente de serra do oscilador | pino 4 do U1 | ≈ 1,2 a 2,8 V, ≈ 126 kHz | |
| Pulsos de *gate* | TP4 | ≈ 14 V, **≈ 63 kHz**, razão cíclica ≈ 48 % (máxima, sem realimentação) | |
| Corrente da fonte | amperímetro da fonte | 15 a 25 mA | |

Tela **C01** (`C01_oscilador_gate.png`): CH1 pino 4 (1 V/div), CH2 TP4 (5 V/div), 5 µs/div. Comprova a frequência de comutação e o limite de 50 % de razão cíclica do UC3845.

Se não houver pulsos: VCC precisa passar de 8,4 V para o CI ligar. VREF em zero indica U1 invertido ou sem alimentação.

### E2 – Primeira energização (tensão reduzida)

Carga de **40 Ω** (0,3 A). Lâmpada em série. Multímetro em J2. Subir o variac devagar a partir de zero.

1. Entre 45 e 70 V~ o CI parte (leva alguns segundos, porque C5 carrega por R3 + R4) e V<sub>o</sub> sobe para **≈ 12 V**.
2. Subir até 127 V~. V<sub>o</sub> deve ficar parado em 11,4 a 12,6 V e a lâmpada apagada ou quase.
3. Medir TP1–TP9 com o multímetro: ≈ 1,41 × V~ (≈ 178 V em 127 V~).

**Parar e desligar se:** a lâmpada acender forte, V<sub>o</sub> passar de 13 V, houver estalo, cheiro, ou algo aquecer em segundos.

| Sintoma | Causa provável |
|---|---|
| V<sub>o</sub> sobe além de 13 V | TL431 ou opto invertido, R16/R17 trocados |
| VCC oscila entre 7,6 e 8,4 V e não parte | enrolamento auxiliar invertido (pinos 4 e 5) ou D4 invertido |
| Lâmpada acesa, fusível abre | primário em fase errada, curto na face de cobre, Q1 em curto |
| Parte e desliga em ciclos (*hiccup*) com 0,3 A | curto ou sobrecarga na saída, D1 invertido, secundário em fase errada |

### E3 – Regime em 127 V~

Tirar a lâmpada. Variac em 127 V~. Medir com 10 %, 50 % e 100 % de carga e preencher a tabela da seção 4. Com **100 %**, tirar as telas:

| Tela | Canais | Escalas | O que ler | Esperado |
|---|---|---|---|---|
| **C02** `C02_127V_dreno_corrente.png` | CH1 TP2 (×100 ou diferencial), CH2 TP3 ou TP8 | 100 V/div, 200 mV/div, 5 µs/div | V<sub>ds</sub> máx., patamar, pico em TP3, t<sub>on</sub>, f<sub>s</sub> | V<sub>ds</sub> ≈ 300 a 315 V · TP3 ≈ 0,70 V (I<sub>p</sub> ≈ 2,1 A) · t<sub>on</sub> ≈ 3,6 µs |
| **C03** `C03_127V_saida_ondulacao.png` | CH1 TP10 em CA, 20 MHz, terra em TP11 | 20 mV/div, 5 µs/div | pico a pico | ≤ 120 mV (simulado < 10 mV, sem os picos de comutação) |

### E4 – Regime em 220 V~ (ponto principal do relatório)

Variac em 220 V~. Medir com 10 %, 50 % e 100 %. Com **100 % (4 Ω)**:

| Tela | Canais | Escalas | O que ler | Esperado | Compara com |
|---|---|---|---|---|---|
| **C04** `C04_220V_dreno_corrente.png` | CH1 TP2 (×100 ou diferencial), CH2 TP3 ou TP8 | 100 V/div, 200 mV/div, 5 µs/div | V<sub>ds</sub> máx. (pico do grampo), patamar depois do pico, oscilação no tempo morto, pico de TP3, t<sub>on</sub> | V<sub>ds</sub> máx. 420 a 445 V, **limite 480 V** · patamar ≈ 382 V · TP3 ≈ 0,70 V · t<sub>on</sub> ≈ 2,0 µs · desmagnetização ≈ 8 µs | figura 16 |
| **C05** `C05_220V_gate_cs.png` | CH1 TP4, CH2 TP3 (e depois TP8) | 5 V/div, 200 mV/div, 2 µs/div; repetir a borda de subida em 200 ns/div | patamar do *gate*, tempo de subida e descida, pico de borda em TP3 e em TP8 | *gate* ≈ 14 V · subida e descida ≈ 50 a 60 ns · pico de borda ≈ 0,25 V em TP3 e < 0,1 V em TP8 | figura 18 |
| **C06** `C06_220V_diodo_D1.png` | CH1 anodo de D1 (pino 9/10 do T1), terra em TP11 | 20 V/div, 5 µs/div | tensão negativa máxima no bloqueio; V<sub>rev</sub> = V<sub>o</sub> + esse valor | patamar ≈ −62 V no anodo (V<sub>rev</sub> ≈ 74 V), pico até ≈ 90 V · limite 160 V (80 % de 200 V) | figura 19 |
| **C07** `C07_220V_saida_ondulacao.png` | CH1 TP10 em CA, 20 MHz | 20 mV/div, 5 µs/div | pico a pico na comutação | ≤ 120 mV | figura 20 |
| **C08** `C08_220V_saida_rede.png` | CH1 TP10 em CA, 20 MHz | 20 mV/div, 5 ms/div | excursão total em ciclos da rede | ≤ 120 mV | figura 25h |
| **C09** `C09_220V_vcc_comp.png` | CH1 TP5, CH2 TP7 | 5 V/div, 1 V/div, 5 ms/div | VCC médio e ondulação, COMP médio | VCC 14 a 18 V (simulado 16,3 V) · COMP ≈ 3,2 V | figuras 24 e 25g |

Se V<sub>ds</sub> passar de 480 V: desligar. A dispersão do T1 está alta ou o grampo (R5/R6, C2, D2) está diferente do previsto. Anotar o valor e medir L<sub>lk</sub>.

### E5 – Rede baixa, 90 V~ (maior corrente e maior razão cíclica)

Variac em 90 V~, carga de 100 %. Como o dreno fica em ≈ 250 V, a ponteira ×10 serve.

| Tela | Canais | Escalas | O que ler | Esperado | Compara com |
|---|---|---|---|---|---|
| **C10** `C10_90V_bulk.png` | CH1 TP1 (CC, terra em TP9) | 20 V/div, 5 ms/div | vale e ondulação do *bulk* | vale ≈ 110 a 117 V com C1 de 220 µF em 60 Hz (projeto: 104 V com 150 µF em 50 Hz) · critério ≥ 95 V | figura 21 |
| **C11** `C11_90V_dreno_corrente.png` | CH1 TP2, CH2 TP3 ou TP8 | 100 V/div, 200 mV/div, 5 µs/div, disparo no vale do *bulk* se possível | razão cíclica máxima, I<sub>p</sub>, V<sub>ds</sub> | D ≈ 0,33 a 0,39 (< 0,48) · TP3 ≈ 0,70 V · V<sub>ds</sub> ≈ 250 V | figura 25b |

### E6 – Carga leve em 220 V~

Carga de 80 Ω (0,15 A) e depois 40 Ω (0,3 A).

| Medida | Onde | Esperado | Critério |
|---|---|---|---|
| VCC | TP5 | 12 a 14 V | **> 9 V**, sem *hiccup* |
| V<sub>o</sub> | J2 | ≈ 11,96 V | 11,4 a 12,6 V |
| Pulsos | TP8 | curtos e regulares; em 5 % pode haver salvas (*burst*) | sem pulsos truncados |

Tela **C12** (`C12_220V_carga_leve.png`): CH1 TP2, CH2 TP8, 5 µs/div (compara com a figura 22). Se o VCC ficar abaixo de 9 V: anotar. A correção prevista é R13 de 47 Ω para 33 Ω.

### E7 – Partida

Fonte desligada há 3 min (C1 e C5 descarregados), carga de 100 %, variac já em 127 V~ (depois 220 V~). Ligar pela chave. Disparo único.

| Tela | Canais | Escalas | O que ler | Esperado | Critério |
|---|---|---|---|---|---|
| **C13** `C13_partida_vo_127V.png` (e `_220V`) | CH1 TP10 (CC, terra em TP11), disparo na subida em 6 V | 2 V/div, 5 ms/div | tempo de 0 a 11,4 V, sobressinal | ≈ 9 ms, sem sobressinal | < 50 ms, V<sub>o</sub> ≤ 12,6 V |
| **C14** `C14_partida_vcc_127V.png` (e `_220V`) | CH1 TP5 (CC, terra em TP9), disparo na subida em 4 V | 2 V/div, 500 ms/div | tempo de ligar a chave até VCC = 8,4 V, VCC mínimo logo depois | ≈ 2 a 4 s em 127 V~ · ≈ 1 a 2 s em 220 V~ · mínimo ≈ 8,3 V | < 10 s · mínimo > 7,6 V |

A figura 23 do relatório é a referência de forma. Entre duas partidas em 220 V~, esperar 2 min (NTC).

### E8 – Degrau de carga 50 ↔ 100 %

Em 127 V~ ou 220 V~. Carga fixa de 8 Ω e uma segunda de 8 Ω ligada e desligada por chave (ou carga eletrônica em modo dinâmico).

Tela **C15** (`C15_degrau_carga.png`): CH1 TP10 em CA, 50 mV/div, 1 ms/div, disparo na borda. Esperado: afundamento e sobressinal de ≈ 110 mV, retorno em < 5 ms, sem oscilação (figura 13). Comprova a estabilidade da malha.

### E9 – Aquecimento e rendimento

30 min em 220 V~ com 3 A. Medir com termopar ou termômetro infravermelho (rede desligada e C1 descarregado antes de encostar o termopar no primário).

| Componente | Previsto | Limite | Medido (°C) |
|---|---|---|---|
| Ambiente | — | — | |
| Dissipador de Q1 | perda ≈ 1,5 W | ≤ 80 °C | |
| Dissipador de D1 | perda 2,6 a 3,0 W | ≤ 80 °C | |
| T1 (núcleo e enrolamento) | elevação ≈ 20 °C | elevação ≤ 40 °C | |
| R5 / R6 (grampo) | ≈ 1 W cada | sem escurecer, < 100 °C | |
| R15 | ≤ 0,9 W | sem escurecer | |
| BR1, NTC, C1, C10 a C12, L2 | — | < 60 °C nos capacitores | |

**Rendimento:** η = (V<sub>o</sub> × I<sub>o</sub>) / P<sub>in</sub>, com P<sub>in</sub> lido em **wattímetro** na entrada. O produto V × I de dois multímetros não serve: o fator de potência da entrada é ≈ 0,45 a 0,6. Sem wattímetro, usar o osciloscópio com sonda diferencial na rede, ponteira de corrente e a média de v(t) × i(t) em ciclos inteiros. Esperado em 220 V~ / 3 A: **82 a 83 %** (projeto com Schottky: 84,6 % [S], 81,8 % [C]).

### O que não ensaiar nesta montagem

- **264 V~:** o Q1 é de 600 V, o fusível de 250 V e o NTC não tem energia para essa partida.
- **Curto-circuito na saída:** o transitório de aplicação simulado passa de 560 V no dreno. Fica para a montagem com o STF13N65M2.
- **EMI conduzida:** sem LISN e sem o CY1.

## 4. Tabela de regime (preencher)

Multímetros em J2 (V<sub>o</sub>, I<sub>o</sub>), wattímetro em J1, multímetro em TP1 e TP5 (terra em TP9). f<sub>s</sub>, razão cíclica, pico de TP3 e V<sub>ds</sub> pelo osciloscópio.

| V~ | Carga | V<sub>o</sub> (V) | I<sub>o</sub> (A) | P<sub>in</sub> (W) | η (%) | V<sub>bulk</sub> (V) | VCC (V) | COMP (V) | TP3 pico (V) | V<sub>ds</sub> máx. (V) | ΔV<sub>o</sub> (mV) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 90 | 100 % | | | | | | | | | | |
| 127 | 10 % | | | | | | | | | | |
| 127 | 50 % | | | | | | | | | | |
| 127 | 100 % | | | | | | | | | | |
| 220 | 5 % | | | | | | | | | | |
| 220 | 10 % | | | | | | | | | | |
| 220 | 50 % | | | | | | | | | | |
| 220 | 100 % | | | | | | | | | | |

Valores de referência do projeto [S] (V<sub>o</sub> do protótipo: 11,96 V nominais):

| V~ | Carga | V<sub>o</sub> | I<sub>p</sub> pico / TP3 | V<sub>ds</sub> máx. | V<sub>rev</sub> D1 | VCC | COMP | P<sub>in</sub> | η |
|---|---|---|---|---|---|---|---|---|---|
| 90 | 100 % | 12,07 V | 2,05 A / 0,70 V | 248 V | 38 V | 16,2 V | 3,37 V | 44,4 W | 82,0 % |
| 127 | 10 % | 12,08 V | 0,71 A / 0,24 V | 258 V | 48 V | 13,9 V | 1,95 V | 5,3 W | 69,0 % |
| 127 | 50 % | 12,07 V | 1,47 A / 0,50 V | 277 V | 48 V | 15,8 V | 2,72 V | 21,9 W | 83,2 % |
| 127 | 100 % | 12,07 V | 2,06 A / 0,70 V | 298 V | 47 V | 16,3 V | 3,33 V | 43,3 W | 84,0 % |
| 220 | 10 % | 12,08 V | 0,71 A / 0,24 V | 388 V | 73 V | 14,0 V | 1,83 V | 5,9 W | 61,7 % |
| 220 | 50 % | 12,07 V | 1,48 A / 0,50 V | 404 V | 74 V | 15,9 V | 2,61 V | 22,3 W | 81,9 % |
| 220 | 100 % | 12,07 V | 2,07 A / 0,70 V | 423 V | 74 V | 16,3 V | 3,21 V | 43,0 W | 84,6 % |

## 5. O que cada medida comprova no relatório

| Requisito (tabela 1 do relatório) | Critério | Medida | Ensaio |
|---|---|---|---|
| Tensão de saída 12 V ± 5 % em toda a faixa | 11,4 a 12,6 V | V<sub>o</sub> em 90, 127 e 220 V~ com 5 a 100 % de carga | E3 a E6 |
| Regulação de linha e de carga | ≤ ± 2 % | variação de V<sub>o</sub> entre os pontos da tabela | E3 a E6 |
| Ondulação de saída | ≤ 120 mV pico a pico | C03, C07, C08 | E3, E4 |
| Frequência de comutação | 60 a 70 kHz | C01, C04 | E1, E4 |
| Rendimento | meta 85 %; esperado 82 a 83 % nesta montagem | P<sub>in</sub> e P<sub>o</sub> em 220 V~ / 3 A | E9 |
| Tensão no MOSFET | ≤ 480 V (80 % de 600 V) | C02, C04, C11 | E3 a E5 |
| Tensão no diodo de saída | ≤ 160 V (80 % de 200 V) | C06 | E4 |
| Corrente de pico do primário | ≈ 2,1 A, abaixo do limite de 2,65 A | TP3 em C02, C04, C11 | E3 a E5 |
| Vale do *bulk* em rede baixa | ≥ 95 V | C10 | E5 |
| Alimentação do CI | VCC 12 a 18 V; > 9 V em carga leve | C09 e multímetro | E4, E6 |
| Partida | V<sub>o</sub> em < 50 ms sem sobressinal; UVLO em < 10 s | C13, C14 | E7 |
| Estabilidade da malha | degrau sem oscilação, retorno < 5 ms | C15 | E8 |
| Temperaturas | dissipadores ≤ 80 °C, T1 com elevação ≤ 40 °C | termopar ou infravermelho | E9 |

## 6. Como as medidas entram no relatório

1. Telas do osciloscópio em `08_Montagem/medicoes/osc/`, com o nome começando pelo código (`C04_...png`).
2. Números em `08_Montagem/medicoes.json` (campos vazios = `null`) ou nas tabelas deste guia, que depois são passadas para o arquivo.
3. Fotos da bancada (vista geral com os instrumentos e a placa ligada) em `08_Montagem/fotos/originais/`.
4. Gerar o relatório: `"C:\Program Files\KiCad\10.0\bin\python.exe" 06_Relatorio\gera_relatorio.py`. A seção 7 passa a mostrar, para cada grandeza, **teoria [C] · simulação [S] · bancada [M] · desvio · situação**, e cada tela ao lado da figura de simulação.
