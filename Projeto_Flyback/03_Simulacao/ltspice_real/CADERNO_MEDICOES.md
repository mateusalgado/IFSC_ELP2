# Caderno de medições da simulação (LTspice, modelos dos fabricantes)

Fonte flyback 12 V / 3 A com UC3845BN, rev. B1. Cada figura é uma captura da janela de curvas do LTspice 26.1.1, aberta sobre o
resultado da simulação com os modelos dos fabricantes (`flyback_real_*.asc`). A faixa branca embaixo traz os valores medidos na
simulação e os de cálculo. As tabelas repetem esses valores, dizem onde medir na placa e deixam a coluna da bancada em branco.

- **Teoria:** `02_Calculos/resultados/*.json`.
- **Simulação:** `medicoes_caderno.json`, medido por `caderno_medicoes.py` nos `.raw` do LTspice.
- **Bancada:** a preencher com a placa montada (mesmos pontos de teste TP1 a TP11).
- Q1 e U1 usam os modelos ajustados ao datasheet, porque os oficiais não convergem no circuito completo (`COMPARACAO.md`).
  O modelo do U1 não reproduz o dente de serra do pino 4; a frequência é medida no gate.

## 1. Entrada a 90 V~ / 50 Hz, 3 A: tensão no C1 (TP1) e corrente da rede

Componentes verificados: C1, BR1, F1, RT1, L1.

![Entrada a 90 V~ / 50 Hz, 3 A: tensão no C1 (TP1) e corrente da rede](capturas/C01_entrada_90V.png)

| Grandeza | Teoria | Simulação | Bancada [M] | Onde medir |
|---|---|---|---|---|
| Vbulk mínimo (vale) | 104,1 V | 103,4 V | | TP1–TP9 |
| Ondulação do C1 | 19,9 V | 20,5 V | | TP1–TP9 |
| Corrente de rede, pico | 2,66 A | 2,32 A | | ponteira de corrente em J1 |
| Corrente de rede, eficaz | 0,887 A | 0,811 A | | wattímetro |
| Fator de potência | 0,58 | 0,61 | | wattímetro |

## 2. Entrada a 264 V~ / 60 Hz, 3 A: tensão máxima no C1 (TP1) e corrente da rede

Componentes verificados: C1 (400 V), BR1, RV1.

![Entrada a 264 V~ / 60 Hz, 3 A: tensão máxima no C1 (TP1) e corrente da rede](capturas/C02_entrada_264V.png)

| Grandeza | Teoria | Simulação | Bancada [M] | Onde medir |
|---|---|---|---|---|
| Vbulk máximo | 369,6 V | 369,3 V | | TP1–TP9 |
| Vbulk mínimo | 363,6 V | 361,5 V | | TP1–TP9 |
| Corrente de rede, eficaz | 0,427 A | 0,386 A | | wattímetro |
| Potência de entrada | 44,5 W | 43,6 W | | wattímetro |

## 3. T1 a 90 V~ no vale do C1: corrente do primário e tensão de dreno (maior razão cíclica)

Componentes verificados: T1 (Lp, Np), R9/R10.

![T1 a 90 V~ no vale do C1: corrente do primário e tensão de dreno (maior razão cíclica)](capturas/C03_T1_primario_90V.png)

| Grandeza | Teoria | Simulação | Bancada [M] | Onde medir |
|---|---|---|---|---|
| Corrente no fim da rampa (pico que o TP3 mostra) | 2,12 A | 2,05 A | | TP3 ÷ 0,34 Ω |
| Corrente máxima, com o pico estreito do desligamento | não calculada | 2,34 A | | ponteira de corrente |
| Tempo de condução no vale | 6,11 µs | 6,04 µs | | TP4 (gate) |
| Razão cíclica máxima | 0,397 | 0,391 | | TP4 (gate) |
| Lp pela inclinação da rampa (Vbulk ÷ di/dt) | 299 µH | 301 µH | | TP3 e TP1 |
| Corrente eficaz do primário | 0,773 A | 0,725 A | | ponteira de corrente |

## 4. Q1 a 264 V~, 3 A: tensão de dreno (TP2), tensão do grampo e corrente do primário

Componentes verificados: Q1 (650 V), T1 (n = 6), grampo RCD.

![Q1 a 264 V~, 3 A: tensão de dreno (TP2), tensão do grampo e corrente do primário](capturas/C04_Q1_dreno_264V.png)

| Grandeza | Teoria | Simulação | Bancada [M] | Onde medir |
|---|---|---|---|---|
| Vds máximo | 507 V | 478 V (74 % de 650 V) | | TP2–TP9, ponteira ×100 |
| Platô de dreno (Vbulk + Vr) | 443 V | 444 V | | TP2–TP9 |
| Tensão refletida Vr = n·(Vo + VF) | 76,2 V | 75,9 V | | platô − Vbulk |
| Corrente de pico do primário | 2,12 A | 2,05 A | | TP3 ÷ 0,34 Ω |
| Tempo de condução (Lp·Ip/Vbulk) | 1,73 µs | 1,66 µs | | TP4 |
| Frequência de chaveamento | 64,72 kHz | 64,72 kHz | | TP4 |
| Oscilação em MCD (Lp com a capacitância do dreno) | não calculada | 861 kHz (C ≈ 114 pF) | | TP2 |

## 5. Q1 a 220 V~, 3 A: tensão de dreno (TP2), tensão do grampo e corrente do primário

Componentes verificados: Q1 (650 V), T1 (n = 6), grampo RCD.

![Q1 a 220 V~, 3 A: tensão de dreno (TP2), tensão do grampo e corrente do primário](capturas/C05_Q1_dreno_220V.png)

| Grandeza | Teoria | Simulação | Bancada [M] | Onde medir |
|---|---|---|---|---|
| Vds máximo | 445 V | 418 V (64 % de 650 V) | | TP2–TP9, ponteira ×100 |
| Platô de dreno (Vbulk + Vr) | 381 V | 382 V | | TP2–TP9 |
| Tensão refletida Vr = n·(Vo + VF) | 76,2 V | 75,9 V | | platô − Vbulk |
| Corrente de pico do primário | 2,12 A | 2,05 A | | TP3 ÷ 0,34 Ω |
| Tempo de condução (Lp·Ip/Vbulk) | 2,09 µs | 2,00 µs | | TP4 |
| Frequência de chaveamento | 64,72 kHz | 64,72 kHz | | TP4 |
| Oscilação em MCD (Lp com a capacitância do dreno) | não calculada | 856 kHz (C ≈ 115 pF) | | TP2 |

## 6. Grampo RCD a 264 V~: desligamento do Q1, tensão no C2 e corrente no D2

Componentes verificados: R5/R6, C2, D2.

![Grampo RCD a 264 V~: desligamento do Q1, tensão no C2 e corrente no D2](capturas/C06_grampo_RCD_264V.png)

| Grandeza | Teoria | Simulação | Bancada [M] | Onde medir |
|---|---|---|---|---|
| Tensão do grampo acima do Vbulk, média | 135 V (Llk 2 %) | 102 V | | sobre C2 (ponteira diferencial) |
| Tensão do grampo, pico | 153 V (Llk 3 %) | 108 V | | sobre C2 |
| Potência no grampo (R5 + R6) | 2,02 W | 1,16 W | | tensão em C2: P = Vc²/9 kΩ |
| Vds máximo | 507 V | 478 V | | TP2–TP9 |

## 7. Sensor de corrente a 220 V~: tensão em R9//R10 (TP3), no pino CS (TP8) e COMP (TP7)

Componentes verificados: R9/R10, R11, C3.

![Sensor de corrente a 220 V~: tensão em R9//R10 (TP3), no pino CS (TP8) e COMP (TP7)](capturas/C07_sensor_corrente_220V.png)

| Grandeza | Teoria | Simulação | Bancada [M] | Onde medir |
|---|---|---|---|---|
| Tensão de pico em R9//R10 (Ip·0,34 Ω) | 0,722 V | 0,685 V | | TP3–TP9 |
| Tensão de pico no pino CS | (COMP − 1,4)/3 = 0,608 V + atraso | 0,651 V | | TP8–TP9 |
| COMP | 3,31 V (estimado) | 3,22 V | | TP7–TP9 |
| Potência em R9//R10 | 0,071 W | 0,063 W | | — |
| Limite de corrente (CS = 1 V) | 2,94 A típ. | — | | TP3 na partida |

## 8. Entrada em condução a 220 V~: gate (TP4), pico de borda em TP3 e depois do filtro R11/C3 (TP8)

Componentes verificados: R7, R11, C3.

![Entrada em condução a 220 V~: gate (TP4), pico de borda em TP3 e depois do filtro R11/C3 (TP8)](capturas/C08_gate_entrada_conducao_220V.png)

| Grandeza | Teoria | Simulação | Bancada [M] | Onde medir |
|---|---|---|---|---|
| Tensão de gate em condução | VCC − queda do driver ≈ 14,6 V | 14,7 V | | TP4–TP9 |
| Tempo de subida do gate (10–90 %) | não calculado | 48 ns | | TP4 |
| Pico de borda em TP3 | — | 0,25 V | | TP3 |
| Pico de borda no CS, depois do filtro | τ = R11·C3 = 100 ns | 0,09 V (limiar 0,61 V) | | TP8 |

## 9. Desligamento a 220 V~: gate (TP4), subida do dreno (TP2) e corrente do primário

Componentes verificados: R7, D3, R8, Q1.

![Desligamento a 220 V~: gate (TP4), subida do dreno (TP2) e corrente do primário](capturas/C09_gate_desligamento_220V.png)

| Grandeza | Teoria | Simulação | Bancada [M] | Onde medir |
|---|---|---|---|---|
| Tempo de descida do gate (90–10 %) | não calculado | 63 ns | | TP4 |
| Vgs máximo | ≤ 25 V (limite do Q1) | 14,6 V | | TP4–TP3 |
| Vds máximo no desligamento | 445 V | 417 V | | TP2 |
| Perda no Q1 | 1,03 W | 0,74 W | | temperatura do dissipador |

## 10. D1 a 264 V~, 3 A: corrente do secundário e tensão sobre o diodo (anodo − catodo)

Componentes verificados: D1 (150 V), R15, C9.

![D1 a 264 V~, 3 A: corrente do secundário e tensão sobre o diodo (anodo − catodo)](capturas/C10_D1_secundario_264V.png)

| Grandeza | Teoria | Simulação | Bancada [M] | Onde medir |
|---|---|---|---|---|
| Tensão reversa máxima no D1 | 73,6 V (sem oscilação) | 87,3 V (58 % de 150 V) | | sobre D1 |
| Platô reverso (Vbulk/n + Vo) | 73,2 V | 72,4 V | | sobre D1 |
| Corrente de pico do secundário | 12,7 A | 15,8 A (10,7 A após 1 µs) | | ponteira de corrente |
| Corrente eficaz do secundário | 5,42 A | 4,89 A | | ponteira de corrente |
| Tempo de desmagnetização | 8,38 µs | 7,93 µs (D2 = 0,51) | | TP2 |
| Perda no D1 | 2,08 W | 2,06 W | | temperatura do dissipador |
| Perda no R15 (amortecedor) | 0,77 W (C·V²·fs, limite superior) | 0,59 W | | temperatura do corpo do R15 |

## 11. D1 a 220 V~, 3 A: corrente do secundário e tensão sobre o diodo (anodo − catodo)

Componentes verificados: D1 (150 V), R15, C9.

![D1 a 220 V~, 3 A: corrente do secundário e tensão sobre o diodo (anodo − catodo)](capturas/C10b_D1_secundario_220V.png)

| Grandeza | Teoria | Simulação | Bancada [M] | Onde medir |
|---|---|---|---|---|
| Tensão reversa máxima no D1 | 63,2 V (sem oscilação) | 74,8 V (50 % de 150 V) | | sobre D1 |
| Platô reverso (Vbulk/n + Vo) | 62,8 V | 62,2 V | | sobre D1 |
| Corrente de pico do secundário | 12,7 A | 16,0 A (11,1 A após 1 µs) | | ponteira de corrente |
| Corrente eficaz do secundário | 5,42 A | 4,89 A | | ponteira de corrente |
| Tempo de desmagnetização | 8,38 µs | 7,93 µs (D2 = 0,51) | | TP2 |
| Perda no D1 | 2,08 W | 2,06 W | | temperatura do dissipador |
| Perda no R15 (amortecedor) | 0,57 W (C·V²·fs, limite superior) | 0,42 W | | temperatura do corpo do R15 |

## 12. Saída a 220 V~, 3 A: ondulação em C10–C12, na saída depois de L2/C13 (TP10) e corrente nos capacitores

Componentes verificados: C10–C12, L2, C13.

![Saída a 220 V~, 3 A: ondulação em C10–C12, na saída depois de L2/C13 (TP10) e corrente nos capacitores](capturas/C11_saida_ondulacao_220V.png)

| Grandeza | Teoria | Simulação | Bancada [M] | Onde medir |
|---|---|---|---|---|
| Ondulação em C10–C12 (antes do L2) | 88 mV | 118 mV | | sobre C12 |
| Ondulação de chaveamento na saída | 2,6 mV (limite 120 mV) | 3,2 mV | | TP10–TP11, ponteira curta |
| Corrente eficaz em C10–C12 | 4,51 A (3 × 2,25 A) | 3,86 A | | — |
| Tensão de saída média | 12,044 V | 12,049 V | | TP10–TP11 |

## 13. Alimentação do U1 a 220 V~: enrolamento auxiliar e VCC (TP5)

Componentes verificados: D4, R13, C5, C6.

![Alimentação do U1 a 220 V~: enrolamento auxiliar e VCC (TP5)](capturas/C12_vcc_auxiliar_220V.png)

| Grandeza | Teoria | Simulação | Bancada [M] | Onde medir |
|---|---|---|---|---|
| Platô do auxiliar na desmagnetização | 17,8 V | 17,7 V | | anodo do D4 |
| VCC média | 16,88 V | 16,13 V | | TP5–TP9 |
| Ondulação de VCC | não calculada | 266 mV | | TP5 |
| Corrente de alimentação do U1 | 11 a 17 mA (datasheet) | 12 mA | | queda em R13 |

## 14. Malha de tensão a 220 V~ em um ciclo da rede: COMP (TP7), TL431 e LED do opto

Componentes verificados: R16/R17, U2, R18/C14, R19, R20, U3, R14, C8.

![Malha de tensão a 220 V~ em um ciclo da rede: COMP (TP7), TL431 e LED do opto](capturas/C13_malha_tensao_220V.png)

| Grandeza | Teoria | Simulação | Bancada [M] | Onde medir |
|---|---|---|---|---|
| Referência do TL431 (divisor R16/R17) | 2,495 V | 2,496 V | | nó R16/R17–TP11 |
| Tensão de saída | 12,044 V | 12,049 V | | TP10–TP11 |
| Catodo do TL431 | ≥ 2,5 V | 8,31 V | | catodo de U2–TP11 |
| Corrente no LED do opto | (Vo − VLED − VKA)/R19 | 2,09 mA | | queda em R19 |
| Corrente no transistor do opto | (5 − COMP)/R14 + 1 mA = 2,18 mA | 2,18 mA | | queda em R14 |
| COMP: excursão no ciclo da rede | — | 15 mV | | TP7 |

## 15. Um ciclo da rede a 220 V~, 3 A: C1 (TP1), corrente de rede, saída (TP10) e VCC (TP5)

Componentes verificados: conjunto.

![Um ciclo da rede a 220 V~, 3 A: C1 (TP1), corrente de rede, saída (TP10) e VCC (TP5)](capturas/C14_ciclo_rede_220V.png)

| Grandeza | Teoria | Simulação | Bancada [M] | Onde medir |
|---|---|---|---|---|
| Vbulk mín. / máx. | 300,3 / 307,5 V | 298,3 / 307,1 V | | TP1–TP9 |
| Excursão de Vo no ciclo da rede | limite 120 mV | 4,2 mV | | TP10–TP11 |
| Potência de entrada | 44,7 W | 43,2 W | | wattímetro |
| Potência de saída | 36,0 W | 36,3 W | | Vo × Io |
| Rendimento | 81,8 % | 84,0 % | | wattímetro |

## 16. Carga leve (5 %, 0,15 A) a 264 V~: dreno, corrente do primário, COMP e VCC

Componentes verificados: R13, C5, R14, U3.

![Carga leve (5 %, 0,15 A) a 264 V~: dreno, corrente do primário, COMP e VCC](capturas/C15_carga_leve_264V.png)

| Grandeza | Teoria | Simulação | Bancada [M] | Onde medir |
|---|---|---|---|---|
| Tensão de saída | 12,044 V | 12,051 V | | TP10–TP11 |
| VCC (não pode cair abaixo de 7,6 V) | > 7,6 V | 12,5 V | | TP5–TP9 |
| COMP (mínimo com o opto: 1,4 V) | > 1,4 V | 1,65 V | | TP7–TP9 |
| Corrente de pico do primário | ≥ 0,43 A (√(2·Po/(Lp·fs)), sem perdas) | 0,55 A | | TP3 ÷ 0,34 Ω |
| Tempo de condução | > 250 ns (atraso + filtro) | 411 ns | | TP4 |
| Vds máximo | ≤ 507 V | 449 V | | TP2 |

## 17. Partida a 90 V~ com 3 A, a partir do instante em que o UVLO libera o U1

Componentes verificados: R3/R4, C5, D4, R13, R9/R10.

![Partida a 90 V~ com 3 A, a partir do instante em que o UVLO libera o U1](capturas/C16_partida_90V.png)

| Grandeza | Teoria | Simulação | Bancada [M] | Onde medir |
|---|---|---|---|---|
| Tempo até Vo = 11,4 V | < 50 ms | 8,1 ms | | TP10, disparo em TP5 |
| Vo máximo na partida | ≤ 12,6 V | 11,96 V | | TP10 |
| VCC mínimo depois do UVLO | > 7,6 V | 8,35 V | | TP5 |
| Corrente de pico limitada pelo U1 | 2,94 a 3,25 A | 3,07 A | | TP3 ÷ 0,34 Ω |
| Tempo com COMP saturado | — | 4,8 ms | | TP7 |
| Vds máximo na partida | ≤ 552 V (85 %) | 252 V | | TP2 |

## 18. Valores esperados nos pontos de regime da bancada

Mesmos pontos da tabela 3 de `08_Montagem/REGISTRO_MEDICOES.md`. Os valores vêm da simulação com os modelos ajustados
(`03_Simulacao/runs/medidas.json`), que cobre as quatro tensões de rede e as cargas de 5 a 100 %. Onde há o caso com os modelos
dos fabricantes, ele aparece entre parênteses.

| Vac (V) | Carga | Vo (V) | ΔVo chav. (mV) | Ip pico (A) | TP3 pico (V) | Vds máx (V) | Vrev D1 (V) | VCC (V) | COMP (V) | Pin (W) | η (%) | Vbulk mín (V) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 90 | 5 % | 12,08 | 0,4 | 0,55 | 0,19 | 205 | 38 | 12,5 | 1,83 | 3,1 | 58,2 | 123 |
| 90 | 10 % | 12,08 | 0,5 | 0,71 | 0,24 | 207 | 38 | 13,9 | 1,99 | 5,2 | 70,7 | 122 |
| 90 | 50 % | 12,07 | 1,7 | 1,47 | 0,50 | 227 | 37 | 15,8 | 2,77 | 22,1 | 82,3 | 114 |
| 90 | 100 % | 12,07 (12,05) | 3,0 (3,4) | 2,05 (2,34) | 0,70 (0,69) | 248 (242) | 38 (39) | 16,2 (16,1) | 3,37 (3,38) | 44,4 (44,5) | 82,0 (81,6) | 104 (103) |
| 127 | 10 % | 12,08 | 1,0 | 0,71 | 0,24 | 258 | 48 | 13,9 | 1,95 | 5,3 | 69,0 | 175 |
| 127 | 50 % | 12,07 | 3,0 | 1,47 | 0,50 | 277 | 48 | 15,8 | 2,72 | 21,9 | 83,2 | 169 |
| 127 | 100 % | 12,07 | 3,5 | 2,06 | 0,70 | 298 | 47 | 16,3 | 3,33 | 43,3 | 84,0 | 163 |
| 220 | 10 % | 12,08 | 1,3 | 0,71 | 0,24 | 388 | 73 | 14,0 | 1,83 | 5,9 | 61,7 | 307 |
| 220 | 50 % | 12,07 | 2,2 | 1,48 | 0,50 | 404 | 74 | 15,9 | 2,61 | 22,3 | 81,9 | 303 |
| 220 | 100 % | 12,07 (12,05) | 5,2 (3,2) | 2,07 (2,05) | 0,70 (0,69) | 423 (418) | 74 (75) | 16,3 (16,1) | 3,21 (3,22) | 43,0 (43,2) | 84,6 (84,0) | 299 (298) |
| 264 | 5 % | 12,08 (12,05) | 0,5 (0,3) | 0,53 (0,55) | 0,18 (0,16) | 449 (449) | 85 (86) | 12,9 (12,5) | 1,65 (1,65) | 4,4 (4,6) | 41,9 (39,2) | 370 (370) |
| 264 | 10 % | 12,08 | 0,8 | 0,70 | 0,24 | 450 | 85 | 14,1 | 1,78 | 6,3 | 57,6 | 369 |
| 264 | 50 % | 12,07 | 2,7 | 1,47 | 0,50 | 464 | 86 | 15,9 | 2,55 | 22,7 | 80,4 | 366 |
| 264 | 100 % | 12,07 (12,05) | 6,8 (3,6) | 2,06 (2,05) | 0,70 (0,68) | 483 (478) | 86 (87) | 16,4 (16,1) | 3,16 (3,17) | 43,4 (43,6) | 84,0 (83,3) | 362 (362) |
