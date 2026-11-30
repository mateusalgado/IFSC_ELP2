| Critério | Resultado | Situação |
|---|---|---|
| Vo em ±5 % (11,4–12,6 V) para 90–264 VAC e 10–100 % de carga [S] | 12,067 – 12,078 V | atende |
| Ondulação ≤ 120 mV p-p: de chaveamento e excursão total em ciclos da rede [S] | ≤ 6,8 mV / ≤ 9,9 mV | atende |
| Vds máx ≤ 520 V (80 % de 650 V) em regime, 264 VAC [S] | 483 V (Llk 2 %) / 498 V (Llk 3 %) · sem grampo 856 V | atende |
| Vds máx em falha (aplicação do curto, 220 VAC) ≤ 585 V (90 % de 650 V) [S] | 570 V na aplicação, 434 V sustentado | atende |
| Vds máx em falha (aplicação do curto, 264 VAC) ≤ 585 V [S] | curto ideal de 10 mΩ: 644 V (633 V com R21 = 1 Ω em paralelo com L2) · curto de 50 mΩ: 508 V | NÃO atende com o curto ideal – ensaio em 264 V condicionado (§5.9) |
| Vds máx na partida a frio ≤ 552 V (85 % de 650 V) [S] | 517 V em 264 VAC (266 V em 90 VAC) | atende |
| V reversa em D1 ≤ 80 % de 150 V (120 V) [S] | 86 V em regime (57 %) · 89 V com Llk 3 % | atende |
| Ip ≤ limite do Rsense (2,65–3,73 A) em regime [S] | máx. 2,07 A (220 VAC, 100 %) | atende |
| Núcleo abaixo da saturação no limite de corrente: B ≤ Bsat do IP12R a 100 °C [C] | B = 0,27 T com I = 3,25 A (típ. + atraso) · 0,31 T com 3,73 A (máx.) · B<sub>sat</sub> = 0,39 T | atende |
| VCC em carga leve acima do UVLO (7,6 V) com folga ≥ 1 V [C e S] | 5 % de carga: C 11,4/9,4 V (I<sub>CC</sub> típ./máx.) · S 12,2 V (90 VAC) e 12,5 V (264 VAC) | atende |
| Δ teoria × simulação ≤ 10 % nos esforços (critério estrito) [C×S] | 21 de 48 comparações fora de ±10 % — Is,pk: 4 pontos (10 % de carga), -22 a -12 % · Is,rms: 11 pontos (10/50/100 % de carga), -16 a -10 % · Vds: 6 pontos (10/50 % de carga), -21 a -11 %. I<sub>p</sub> dentro de 10 % em todos os pontos | atende com ressalva (hipóteses do cálculo: triângulo ideal no vale de Vbulk, grampo a 1,8·Vr) |
| Margem de fase ≥ 45° com pós-filtro LC e polo do opto no modelo [C]; degraus sem oscilação [S] | MF = 88° / 86° / 85° / 90° (fc 0,25–1,39 kHz) · degraus: desvio ≤ 108 mV, dentro de ±1 %, retorno a ±0,5 % em ≤ 3,9 ms sem oscilação | atende |
| Partida a frio sem sobretensão [S] | Vo máx 12,07 / 12,07 V · VCC mín 8,31 V > 7,6 V | atende |
| Curto sustentado: desligamento por UVLO (hiccup) e religamento após a remoção [C e S] | VCC mín no curto 7,60 V · UVLO em 230 ms (C: 165 ms a 220 V) · 127 ms desligado · I(D1) rms sustentado 15,7 A · religou após a remoção: sim | atende |
| Rendimento em 220 V: meta 85 % / cálculo 83 % [S] | 84,6 % (90 V: 82,0 %) | atende o cálculo, não a meta |
