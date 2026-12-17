**220 V~, 3 A**

| Grandeza | Teoria [C] | Simulação [S] | Bancada [M] | Desvio M × S | Critério no protótipo | Situação |
|---|---|---|---|---|---|---|
| V<sub>o</sub> (V) | — | 12,07 | — | — | 11,4 a 12,6 | a medir |
| I<sub>p</sub> de pico (A), TP3 ÷ 0,34 Ω | 2,12 | 2,07 | — | — | ≤ 2,65 (limite do CI) | a medir |
| V<sub>ds</sub> máximo (V) | 445 | 423 | — | — | ≤ 480 (80 % de 600 V) | a medir |
| V<sub>rev</sub> em D1 (V) | 63 | 74 | — | — | ≤ 160 (80 % de 200 V) | a medir |
| Ondulação de V<sub>o</sub> (mV pico a pico) | — | 9,9 | — | — | ≤ 120 | a medir |
| VCC (V) | — | 16,3 | — | — | 12 a 18 | a medir |
| f<sub>s</sub> (kHz) | 63,0 | 64,7 | — | — | 60 a 70 | a medir |
| V<sub>bulk</sub> mínimo (V) | 299 | 299 | — | — | — | a medir |
| Rendimento (%) | — | 84,6 | — | — | meta 85 · esperado 82 a 83 com o D1 montado | a medir |

**127 V~, 3 A**

| Grandeza | Teoria [C] | Simulação [S] | Bancada [M] | Desvio M × S | Critério no protótipo | Situação |
|---|---|---|---|---|---|---|
| V<sub>o</sub> (V) | — | 12,07 | — | — | 11,4 a 12,6 | a medir |
| I<sub>p</sub> de pico (A), TP3 ÷ 0,34 Ω | 2,12 | 2,06 | — | — | ≤ 2,65 (limite do CI) | a medir |
| V<sub>ds</sub> máximo (V) | 313 | 298 | — | — | ≤ 480 (80 % de 600 V) | a medir |
| V<sub>rev</sub> em D1 (V) | 41 | 47 | — | — | ≤ 160 (80 % de 200 V) | a medir |
| Ondulação de V<sub>o</sub> (mV pico a pico) | — | 7,0 | — | — | ≤ 120 | a medir |
| VCC (V) | — | 16,3 | — | — | 12 a 18 | a medir |
| V<sub>bulk</sub> mínimo (V) | 162 | 163 | — | — | — | a medir |
| Rendimento (%) | — | 84,0 | — | — | meta 85 · esperado 82 a 83 com o D1 montado | a medir |

**90 V~, 3 A**

| Grandeza | Teoria [C] | Simulação [S] | Bancada [M] | Desvio M × S | Critério no protótipo | Situação |
|---|---|---|---|---|---|---|
| V<sub>o</sub> (V) | — | 12,07 | — | — | 11,4 a 12,6 | a medir |
| I<sub>p</sub> de pico (A), TP3 ÷ 0,34 Ω | 2,12 | 2,05 | — | — | ≤ 2,65 (limite do CI) | a medir |
| V<sub>ds</sub> máximo (V) | 261 | 248 | — | — | ≤ 480 (80 % de 600 V) | a medir |
| V<sub>rev</sub> em D1 (V) | 33 | 38 | — | — | ≤ 160 (80 % de 200 V) | a medir |
| Ondulação de V<sub>o</sub> (mV pico a pico) | — | 5,8 | — | — | ≤ 120 | a medir |
| VCC (V) | — | 16,2 | — | — | 12 a 18 | a medir |
| f<sub>s</sub> (kHz) | 63,0 | 64,7 | — | — | 60 a 70 | a medir |
| V<sub>bulk</sub> mínimo (V) | 104 | 104 | — | — | ≥ 95 em 90 V~ | a medir |
| Rendimento (%) | — | 82,0 | — | — | meta 85 · esperado 82 a 83 com o D1 montado | a medir |

Teoria e simulação são as do projeto (seções 4 e 5: V<sub>o</sub> = 12,07 V, f<sub>s</sub> = 64,7 kHz, C1 = 150 µF, D1 Schottky). No protótipo esperam-se V<sub>o</sub> = 11,96 V, f<sub>s</sub> ≈ 63 kHz, vale do *bulk* mais alto e rendimento 1 a 2 pontos menor (seção 7.1). A ondulação simulada não tem os picos de comutação que a ponteira capta, por isso não se calcula desvio para ela.
