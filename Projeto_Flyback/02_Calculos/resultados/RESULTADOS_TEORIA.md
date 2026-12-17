# Resultados dos cálculos de projeto (gerado por run_all.py)



---

<!-- entrada.py -->
# Estagio de entrada

Pin = Po/eta = 36/0.82 = 43.90 W ; Rs = 2.0 ohm

## Escolha do capacitor de bulk (90 VAC, 50 Hz, plena carga)

| C | C/Po | Vbulk mín (V) | Ondulação (V) | I_C,rms (A) | FP | THD (%) |
|---|---|---|---|---|---|---|
| 68 µF | 1.89 µF/W | 80,9 | 43,6 | 0,72 | 0,611 | 104,2 |
| 82 µF | 2.28 µF/W | 88,2 | 36,2 | 0,74 | 0,604 | 111,9 |
| 100 µF | 2.78 µF/W | 94,6 | 29,8 | 0,76 | 0,595 | 119,4 |
| 120 µF | 3.33 µF/W | 99,4 | 24,9 | 0,78 | 0,587 | 125,6 |
| 150 µF | 4.17 µF/W | 104,1 | 19,9 | 0,80 | 0,579 | 132,0 |

## Retificador + bulk com C = 150 µF (plena carga)

| Vac | f (Hz) | Vb mín | Vb máx | ΔVb | I pico (A) | I in,rms (A) | I D,med (A) | I D,rms (A) | I C,rms (A) | FP | THD % | cond. (°) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 90 | 50 | 104,1 | 124,0 | 19,9 | 2,66 | 0,89 | 0,192 | 0,63 | 0,80 | 0,579 | 132,0 | 42 |
| 90 | 60 | 107,2 | 123,8 | 16,6 | 2,72 | 0,90 | 0,190 | 0,63 | 0,81 | 0,574 | 136,2 | 40 |
| 127 | 50 | 161,9 | 176,4 | 14,4 | 2,39 | 0,69 | 0,130 | 0,49 | 0,64 | 0,514 | 162,4 | 31 |
| 127 | 60 | 164,1 | 176,1 | 12,0 | 2,43 | 0,70 | 0,129 | 0,50 | 0,65 | 0,510 | 165,5 | 30 |
| 220 | 50 | 299,1 | 307,7 | 8,6 | 2,02 | 0,48 | 0,072 | 0,34 | 0,46 | 0,423 | 212,4 | 20 |
| 220 | 60 | 300,3 | 307,5 | 7,2 | 2,03 | 0,48 | 0,072 | 0,34 | 0,46 | 0,421 | 214,3 | 20 |
| 264 | 50 | 362,7 | 369,9 | 7,2 | 1,90 | 0,42 | 0,060 | 0,30 | 0,41 | 0,397 | 229,7 | 17 |
| 264 | 60 | 363,6 | 369,6 | 6,0 | 1,92 | 0,43 | 0,060 | 0,30 | 0,41 | 0,395 | 231,3 | 17 |

## Proteções e componentes de entrada

- Corrente eficaz de entrada máxima (90 VAC): 0.89 A → fusível 2,5× = 2.24 A → **T 2 A / 300 V (TR5, Littelfuse 383)**
- Inrush sem NTC (264 VAC): 187 A ; com NTC 10 Ω frio: 31.1 A → **NTC 10 Ω / 3 A / 17 J (Vishay/Ametherm SL10 10003)**
- Varistor: **MOV 275 VAC (ex.: S14K275 / 14D431K), Vclamp ≈ 710 V @ 50 A**
- Ponte: I_med = 0.192 A, I_rms = 0.63 A, I_pico = 2.7 A, VRRM ≥ 560 V → **GBU4J (4 A / 600 V) ou KBP206 (2 A / 600 V)**
- Bulk: 150 µF / 400 V, I_C,rms = 0.81 A (90 VAC / 60 Hz) → **Nichicon UCY2G151MHD (150 µF/400 V, 105 °C)**
- Vbulk mín (90 VAC/50 Hz) = 104.1 V ; Vbulk máx (264 VAC) = 369.6 V

Figura: assets/entrada_formas_de_onda.png



---

<!-- transformador.py -->
# Projeto fisico do transformador flyback (Aula 04C)

Dados: Po = 36 W, fs = 65 kHz, Vbulk,min = 94.6 V, η = 0.82, B = 0.18 T, kw = 0.4, kp = 0.3, J = 450 A/cm², Dmax = 0.43

- Ip = 2.159 A ; W = Po/(η·fs) = 675 µJ
- AeAw mín = 1,1·Po·10⁴/(kw·kp·J·fs·B) = **0.627 cm⁴**
- Rev. B1: Lp fixado em **299.4 µH** (o da rev. B1, para manter limite de corrente, snubber, compensador e simulações) ; corrente no limite do UC3845 no pior caso (1,1 V/0.34 Ω + 300 ns + τ, 264 V~) = **3.73 A** ; critério extra: B no limite < B_sat do IP12R a 100 °C (0.39 T) também na seção mínima A_mín

## Comparação de núcleos Thornton

| Núcleo | AeAw | lg (mm) | Np | Ns | Naux | n | Lp (µH) | B pico (T) | B no limite Ae / Amín (T) | fio prim. | fio sec. | P núcleo (W) | P cobre (W) | ΔT (°C) | Kocup | atende |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E-30/7 | 0,48 | 0,88 | 59 | 10 | 13 | 5,90 | 299 | 0,180 | 0,32 / 0,39 | 1×23 | 5×23 | 0,28 | 0,48 | 23,0 | 0,65 | sim (Kocup e ΔT) |
| E-30/14 | 1,04 | 0,46 | 30 | 5 | 7 | 6,00 | 299 | 0,174 | 0,31 / 0,38 | 1×23 | 5×23 | 0,53 | 0,29 | 18,6 | 0,31 | sim |
| E-42/15 | 2,84 | 0,30 | 20 | 3 | 4 | 6,67 | 299 | 0,176 | 0,31 / 0,31 | 1×23 | 5×23 | 1,13 | 0,25 | 21,6 | 0,11 | sim |

(Np = maior entre o do passo 5 da aula e o mínimo para B no limite < 0.39 T na A_mín; lg recalculado para Lp = 299.4 µH. E-42/15 sem A_mín publicada na tabela: usa Ae.)

> Nota (rev. B1, escolha do núcleo): adota-se o **E-30/14** (Thornton NEE-30/15/14, o núcleo disponível; é o empilhamento duplo do E-30/15/7, mesmo tamanho de 30 mm e mesma altura de 15 mm). (i) Com o dobro de Ae ele resolve a ressalva de saturação da verificação B1: no E-30/7 com 53 espiras o B no limite de corrente chegava a 0,35 T na Ae e 0,43 T na A_mín (49 mm²), acima de 0.39 T; no E-30/14 com 30 espiras fica em 0.31 T na Ae e 0.38 T na A_mín (98 mm²). (ii) Menos espiras (30/5/7 contra 59/10/13 que o E-30/7 precisaria para o mesmo critério), K_ocup 0.31 contra 0.65 e ΔT 19 °C contra 23 °C. (iii) AeAw = 1.04 cm⁴ atende a estimativa inicial (0.63 cm⁴), o que o E-30/7 não fazia. O E-42/15 (classe E-40/E-42) atende com folga, mas é superdimensionado para 36 W: AeAw 2.8 cm⁴ (5× o necessário), ΔT 22 °C, maior área na placa e o T1 da PCI já é para carretel E-30.

## Núcleo escolhido: **E-30/14** (Thornton NEE-30/15/14, material IP12R)

- Ae = 122 mm², A_mín ≈ 98 mm² (perna central 6,7 × 14,6 mm; a Thornton não publica) ; Aw = 85 mm² (carretel CE-30/15/14) ; lt = 67 mm/espira ; Ve = 8.17 cm³
- Passo 4 (aula): lg = 2·µ0·W/(B²·Ae) = 0.429 mm ; passo 5: Np = B·lg/(µ0·Ip) = 29 espiras
- Rev. B1: B no limite de corrente = Lp·I_lim/(Np·A) → Np ≥ 30 para ficar abaixo de 0.39 T na A_mín (29 espiras dariam 0.394 T) → **Np = 30 espiras** ; Ns = Np/n = **5** ; Naux = **7** (Vaux ≈ 16.9 V em plena carga, antes de R13) → n real = 6.000
- Entreferro para Lp = 299.4 µH com 30 espiras: lg = µ0·Np²·Ae/Lp = **0.46 mm** (total; espaçador de 0.23 mm nas três pernas, como na aula) ; só na perna central, com o espraiamento do fluxo (F = 1 + lg/√Ae·ln(2G/lg) = 1.21, G = 19,4 mm): **≈ 0.56 mm** ; A_L = Lp/Np² = 333 nH (Thornton vende NEE-30/15/14-325-IP12R, A_L 325 nH ±15 %, g ≈ 0,43 mm na perna central → Lp ≈ 292 µH). Ajuste final medindo Lp
- Lp real = µ0·Np²·Ae/lg = **299 µH** ; Ip real (90 VAC, 100 %) = 2.124 A (MCD, D = 0.437, D + D2 = 0.979 < 1) ; B pico real = 0.174 T (Ae) / 0.217 T (A_mín)
- B no limite de corrente (3.73 A): **0.305 T (Ae) / 0.381 T (A_mín)** < 0.39 T ✓
- Tensões: Vr = n·(Vo+Vd) = 76.2 V → Vds com grampo a 1,8·Vr = 507 V (78 % de 650 V) ; D1 reverso = Vin,máx/n + Vo = 74 V (49 % de 150 V)
- Profundidade de penetração Δ = 7,5/√fs = 0.0294 cm → d máx = 0.059 cm → fio ≤ 23 AWG
- Primário: Ip,rms = 0.811 A → 1 × 23 AWG ; Secundário: Is,rms = 5.42 A → 5 × 23 AWG ; Auxiliar: 1 × 28 AWG
- Resistências (100 °C): Rp = 179.4 mΩ, Rs = 5.98 mΩ
- Perdas: núcleo 0.53 W + cobre 0.29 W = **0.82 W** ; Rt = 22.7 °C/W → **ΔT = 18.6 °C**
- Ocupação: Aw,nec = 0.264 cm² / Aw = 0.85 cm² → **Kocup = 0.31**
- Llk estimada (3 %) = 9.0 µH ; tensão refletida Vr = 76.2 V

## Escolha de Np (E-30/14, Lp = 299.4 µH fixo)

| Np | Ns | Naux | n | lg (mm) | B pico (T) | B no limite Ae / Amín (T) | Vds grampo (V) | Vd rev (V) | D + D2 (90 V) | Vaux (V) | P núcleo (W) | P cobre (W) | ΔT (°C) | Kocup |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 28 | 4 | 5 | 7,00 | 0,40 | 0,186 | 0,327 / 0,408 | 530 | 65 | 0,902 | 15,0 | 0,62 | 0,25 | 19,7 | 0,29 |
| 29 | 5 | 7 | 5,80 | 0,43 | 0,180 | 0,316 / 0,394 | 502 | 76 | 0,998 | 16,9 | 0,57 | 0,28 | 19,4 | 0,31 |
| **30** | 5 | 7 | 6,00 | 0,46 | 0,174 | 0,305 / 0,381 | 507 | 74 | 0,979 | 16,9 | 0,53 | 0,29 | 18,6 | 0,31 |
| 31 | 5 | 7 | 6,20 | 0,49 | 0,168 | 0,295 / 0,368 | 511 | 72 | 0,962 | 16,9 | 0,49 | 0,30 | 17,9 | 0,32 |
| 32 | 5 | 7 | 6,40 | 0,52 | 0,163 | 0,286 / 0,357 | 516 | 70 | 0,946 | 16,9 | 0,45 | 0,31 | 17,3 | 0,32 |
| 33 | 5 | 7 | 6,60 | 0,56 | 0,158 | 0,277 / 0,346 | 521 | 68 | 0,930 | 16,9 | 0,42 | 0,32 | 16,8 | 0,33 |

Com 30 espiras: menor Np que atende B < 0.39 T na A_mín; n = 6.0 mantém Vds e o MCD da rev. B1; mais espiras reduzem B mas aumentam o entreferro e o cobre, e n > 6 sobe o Vds.

Figura: assets/trafo_nucleos.png



---

<!-- flyback.py -->
# Projeto eletrico do flyback

## Projeto preliminar (fronteira MCD/MCC em Vbulk mín. e plena carga)

- Vbulk mín = 94.6 V (90 VAC/50 Hz), Vbulk máx = 369.6 V (264 VAC)
- Vr = Dmax/(1−Dmax)·Vbulk,min = 0.43/(1−0.43)·94.6 = **71.4 V**
- n = Np/Ns = Vr/(Vo+Vf) = 71.4/(12.0+0.7) = **5.62**
- Ip = 2·Po/(η·Vbulk,min·Dmax) = 2·36/(0.82·94.6·0.43) = **2.159 A**
- Lp = Vbulk,min·Dmax/(Ip·fs) = **289.9 µH** ; energia por ciclo W = Po/(η·fs) = 675 µJ

**Valores finais do transformador (trafo.json):** n = 6.000 (30:5), Lp = 299.4 µH

## Esforços por ponto de operação (final; correntes no vale de Vbulk, tensões no pico)

| Vac | carga % | Vb vale | modo | D | ton (ns) | Ip (A) | Ip,rms (A) | Is,pk (A) | Is,rms (A) | Ic,rms (A) | Vds off (V) | Vds c/ grampo (V) | Vd rev (V) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 90 | 10 | 104 | MCD | 0,126 | 1932 | 0,67 | 0,137 | 4,0 | 0,96 | 0,92 | 200 | 261 | 33 |
| 90 | 50 | 104 | MCD | 0,281 | 4320 | 1,50 | 0,460 | 9,0 | 3,22 | 2,85 | 200 | 261 | 33 |
| 90 | 100 | 104 | MCD | 0,397 | 6110 | 2,12 | 0,773 | 12,7 | 5,42 | 4,51 | 200 | 261 | 33 |
| 127 | 10 | 162 | MCD | 0,081 | 1242 | 0,67 | 0,110 | 4,0 | 0,96 | 0,92 | 252 | 313 | 41 |
| 127 | 50 | 162 | MCD | 0,181 | 2777 | 1,50 | 0,368 | 9,0 | 3,22 | 2,85 | 252 | 313 | 41 |
| 127 | 100 | 162 | MCD | 0,255 | 3927 | 2,12 | 0,620 | 12,7 | 5,42 | 4,51 | 252 | 313 | 41 |
| 220 | 10 | 299 | MCD | 0,044 | 672 | 0,67 | 0,081 | 4,0 | 0,96 | 0,92 | 384 | 445 | 63 |
| 220 | 50 | 299 | MCD | 0,098 | 1503 | 1,50 | 0,271 | 9,0 | 3,22 | 2,85 | 384 | 445 | 63 |
| 220 | 100 | 299 | MCD | 0,138 | 2126 | 2,12 | 0,456 | 12,7 | 5,42 | 4,51 | 384 | 445 | 63 |
| 264 | 10 | 363 | MCD | 0,036 | 555 | 0,67 | 0,074 | 4,0 | 0,96 | 0,92 | 446 | 507 | 74 |
| 264 | 50 | 363 | MCD | 0,081 | 1240 | 1,50 | 0,246 | 9,0 | 3,22 | 2,85 | 446 | 507 | 74 |
| 264 | 100 | 363 | MCD | 0,114 | 1754 | 2,12 | 0,414 | 12,7 | 5,42 | 4,51 | 446 | 507 | 74 |

## Resumo para a escolha dos semicondutores

- MOSFET: Vds máx (com grampo a 1.8·Vr) = **507 V** → classe 650 V (≤ 80 % → 520 V); Ip = 2.12 A ; Ip,rms = 0.773 A
- Diodo de saída: Vrev máx = **74 V** → Schottky 100 V; Is,pk = 12.7 A ; Is,rms = 5.42 A ; Is,med = 3.0 A
- Capacitores de saída: Ic,rms = **4.51 A** (90 VAC, plena carga)
- ton mínimo (264 VAC, 10 %) = 555 ns (UC3845: ok se > ~350 ns)
- Llk estimada (3 % de Lp) = 9.0 µH (entrada do snubber)

Figura: assets/flyback_formas_de_onda.png



---

<!-- saida.py -->
# Filtro de saída

Pior caso (90 VAC, plena carga): Is,pk = 12.7 A, D = 0.397, D2 = 0.542, Ic,rms = 4.51 A

## Critérios (Aula 03)

1. Capacitância mínima (ΔV_C = 50 mV): C ≥ Io·(1−D2)·T/ΔV = 422 µF
2. RSE máxima para ΔVo ≤ 120 mV sem pós-filtro: RSE ≤ 5.5 mΩ → impraticável com 1 eletrolítico ⇒ banco em paralelo + pós-filtro LC
3. Corrente eficaz: Ic,rms = 4.51 A (dado de catálogo a 105 °C, 100 kHz)
4. Tensão: ≥ 1,5–2 × Vo → 25 V
5. Temperatura: 105 °C, vida ≥ 5000 h; operação a Ta = 40 °C prolonga a vida
6. Custo/volume: eletrolítico de baixa impedância 10 × 23 mm

| Capacitor | n paralelo | RSE eq (mΩ) | I ripple (A) | I ripple ≥ Ic,rms | ΔV RSE (mV) | ΔV C (mV) | ΔV1 total (mV) | P RSE (W) |
|---|---|---|---|---|---|---|---|---|
| Rubycon ZLH 1000µF/25V (10x23) | 2 | 9,5 | 4,50 | não | 121 | 11 | 132 | 0,19 |
| Rubycon ZLH 1000µF/25V (10x23) | 3 | 6,3 | 6,75 | sim | 81 | 7 | 88 | 0,13 |
| Nichicon UPW 1000µF/25V (10x20) | 2 | 15,0 | 3,32 | não | 191 | 11 | 202 | 0,31 |
| Nichicon UPW 1000µF/25V (10x20) | 3 | 10,0 | 4,98 | sim | 127 | 7 | 134 | 0,20 |
| Rubycon ZLH 1500µF/25V (12.5x20) | 2 | 7,5 | 5,10 | sim | 96 | 7 | 103 | 0,15 |
| Rubycon ZLH 1500µF/25V (12.5x20) | 3 | 5,0 | 7,65 | sim | 64 | 5 | 68 | 0,10 |

## Escolha: **C10–C12 = 3 × Rubycon ZLH 1000µF/25V (10x23)** → RSE eq = 6.3 mΩ, I ripple = 6.8 A ≥ 4.51 A, ΔV1 = 88 mV
## Pós-filtro LC: L2 = 3.3 µH, C13 = 470 µF (RSE 40 mΩ) → fc = 4.0 kHz, atenuação em 65 kHz = -30 dB → ΔVo ≈ **2.6 mV** (meta 120 mV)
- L2: 3.3 µH, I_DC = 3.0 A → indutor radial Bourns RLB0914-3R3ML (I_DC 3,6 A para ΔT 20 °C, DCR ≤ 27 mΩ → 0.24 W) ; C13: Rubycon ZLH 470 µF/25 V

## L2 enrolado à mão (alternativa ao radial): toroide de pó de ferro, material −26, fio 20 AWG

| Núcleo | Espiras | Máx. em 1 camada | L a 0 A (µH) | H a 3 A (Oe) | µ restante (%) | L a 3 A (µH) | B CC (mT) | DCR (mΩ) | P cobre (mW) | Enrolado: Ø × esp. (mm) | Cabe em 23,5 mm | fc (kHz) | ΔVo (mV) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T37-26 | 11 | 15 | 3,45 | 18,0 | 82 | 2,84 | 121 | 6,2 | 56 | 11,3 × 5,0 | sim | 4,4 | 3,1 |
| T44-26 | 9 | 17 | 3,00 | 12,7 | 89 | 2,66 | 90 | 6,1 | 55 | 12,9 × 5,8 | sim | 4,5 | 3,3 |
| T50-26 | 10 | 24 | 3,30 | 11,8 | 90 | 2,96 | 79 | 7,0 | 63 | 14,4 × 6,6 | sim | 4,3 | 2,9 |
| T80-26 | 9 | 42 | 3,73 | 6,6 | 95 | 3,55 | 51 | 8,1 | 73 | 21,9 × 8,1 | sim | 3,9 | 2,4 |

- **Núcleo usado: T80-26** (o toroide em mãos, amarelo com uma face branca, 21 × 7 mm) com **9 espiras de 20 AWG** em uma camada, espalhadas pela volta toda, montado em pé e atravessado entre C12 e J2 (placa B5), com os dois terminais nos furos de passo 5 mm. Sem carga dá 3,7 µH e com 3 A cai para 3,6 µH (curva típica do −26, a conferir com medidor LCR), dentro da faixa aceita (2,2 a 4,7 µH); DCR ≈ 8 mΩ, 73 mW no cobre.
- Com 8 espiras ficaria em 2,8 µH e com 10 em 4,4 µH (com 3 A): uma espira a mais ou a menos não tira o filtro da faixa.
- Os núcleos menores (T37, T44, T50) também serviriam, com o radial comprado ou enrolados; núcleos de ferrite sem entreferro (toroide de filtro de modo comum, cinza ou todo verde) não servem: saturam com 3 A CC.

Figura: assets/saida_ripple.png



---

<!-- snubber.py -->
# Snubber RCD do MOSFET

Lp = 299 µH, Ip = 2.12 A, Vr = 76.2 V, Vbulk máx = 370 V, fs = 65 kHz, Vc = 1.8·Vr = 137 V

| Llk | E/ciclo (µJ) | P snubber (W) | R (kΩ) | C mín (nF) | t grampo (ns) | Vds máx (V) |
|---|---|---|---|---|---|---|
| 1 % (3.0 µH) | 6,8 | 0,99 | 19,0 | 8,1 | 104 | 507 |
| 2 % (6.0 µH) | 13,5 | 1,98 | 9,5 | 16,2 | 209 | 507 |
| 3 % (9.0 µH) | 20,3 | 2,96 | 6,3 | 24,2 | 313 | 507 |

## Componentes escolhidos (projeto para Llk = 2 %, verificação a 3 %)

- R = **9 kΩ** (R5 ∥ R6), potência dissipada 2.02 W (2 %) a 2.62 W (3 %) em regime; no limite de corrente (3.73 A, Llk 3 %) 6.03 W (3.02 W por resistor) → rev. B1: **2 resistores de 18 kΩ / 3 W em paralelo** (PR03; com 2 W ficavam acima da nominal no limite) ; C2 = **22 nF / 630 V** (filme de polipropileno, TDK/EPCOS B32642B6223J) ; D2 = **UF4007** (1 A, 1000 V, trr 75 ns)
- Tensão de grampo real: 135 V (Llk 2 %) / 153 V (Llk 3 %) → Vds máx = 504 / 523 V (classe 650 V: 80 % no pior caso)
- Pico de corrente no diodo do snubber = Ip = 2.12 A ; condução ≈ 209 ns por ciclo
- Alternativa: TVS P6KE180A (Vbr 171–189 V, Vclamp ≈ 246 V @ 24 A) em série com UF4007 → Vds máx ≈ 370 + 246 = 616 V (95 %): **não adotada** (margem insuficiente a 264 VAC)

## RC de amortecimento no diodo de saída

- Llk refletida ao secundário ≈ 166 nH ; Cj ≈ 800 pF → f ring ≈ 13.8 MHz ; R = √(L/C) ≈ 14.4 Ω → **15 Ω** ; C ≈ 3·Cj → **2.2 nF / 250 V** (a simulação dá até 89 V no diodo, abaixo dos 250 V do C9) ; P ≈ C·V²·fs = 0.77 W em 264 V~ → resistor **2 W** (R15, PR02)

Figura: assets/snubber_compromisso.png



---

<!-- uc3845.py -->
# Componentes associados ao UC3845

## Oscilador

- UC3845: fsw = fosc/2 → fosc = 130 kHz ; fosc ≈ 1,72/(RT·CT) → com CT = 2.2 nF, RT = 6.01 kΩ → **RT = 6.04 kΩ (E96), CT = 2.2 nF (NP0/C0G)** → fosc = 129.4 kHz, **fsw = 64.7 kHz**
- Tempo morto do oscilador: CT·ΔV/Idis = 424 ns → Dmax do oscilador 94.5 % (o flip-flop limita a 50 %; datasheet 46–50 %)

## Sensoriamento de corrente (pino ISENSE)

- Ip nominal máx = 2.12 A ; alvo de limitação = 1,25·Ip = 2.66 A → Rs = 0,9 V/2.66 = 0.339 Ω → **Rs = 0.34 Ω** (2 × 0.68 Ω / 1 W em paralelo)
- Limite de corrente resultante: 2.65 A (Vth mín 0,9 V) a 2.94 A (típ. 1,0 V) ; potência em Rs = Ip,rms²·Rs = 0.20 W
- Filtro RC de borda: R = 1000 Ω, C = 100 pF → τ = 100 ns (ton mín = 555 ns → τ < ton,mín/2 ✓)
- Faixa real do limite (Vth 0,9–1,1 V + atraso 150–300 ns + τ, di/dt = 1.23 A/µs em 264 V~): 2.65–3.73 A → B no limite = 0.27 T (típ.) a **0.31 T** (pior caso) na Ae ; **0.38 T** na A_mín (98 mm²) < 0.39 T (B_sat do IP12R a 100 °C) ✓

## Partida (resistor de startup) e alimentação

- R_start = **2 × 82 kΩ / 1 W em série** (164 kΩ) do bulk ao VCC ; C_VCC = **220 µF / 35 V** + 100 nF cerâmico junto ao pino
| Vac | Vbulk pico (V) | I R_start (mA) | I líquida p/ C (mA) | t partida (s) | P R_start (W) |
|---|---|---|---|---|---|
| 90 | 124 | 0,73 | 0,43 | 4,3 | 0,09 |
| 127 | 176 | 1,05 | 0,75 | 2,5 | 0,19 |
| 220 | 307 | 1,85 | 1,55 | 1,2 | 0,58 |
| 264 | 370 | 2,23 | 1,93 | 1,0 | 0,83 |
- Corrente mínima de startup (vale de 90 VAC): 0.58 mA ≥ 0.5 mA (máx. do CI) ✓ ; consumo em operação ≈ 19.2 mA
- Tempo que C_VCC sustenta o CI entre 8,4 e 7,6 V sem o auxiliar: 9.2 ms (o auxiliar deve estabelecer VCC antes disso → soft-start curto)
- Auxiliar: Naux/Ns = 7/5 → Vaux ≈ 16.9 V (< 30 V do zener interno ✓, > 7.6 V ✓) ; diodo **UF4004** + resistor série **47 Ω** (rev. B: filtra o pico de dispersão para que, com a saída em curto, o auxiliar não sustente o VCC e o CI desligue por UVLO)

### Curto-circuito na saída: desligamento por UVLO e religamento (hiccup)

- Com a saída em curto a tensão do auxiliar cai a ≈ 1.0 V e, com R_aux = 47 Ω, os picos de dispersão não sustentam o VCC: C_VCC descarrega de 16.9 V a 7.6 V com I_CC − I_start, o CI desliga, R_start recarrega C_VCC até 8.4 V e o CI tenta de novo por t_run
| Vac | t até UVLO (ms) | t recarga (ms) | t ligado por tentativa (ms) | ciclo de trabalho da falha (%) |
|---|---|---|---|---|
| 90 | 151 | 854 | 13,0 | 1,5 |
| 127 | 155 | 335 | 13,3 | 3,8 |
| 220 | 165 | 133 | 14,2 | 9,7 |
| 264 | 170 | 103 | 14,7 | 12,4 |

### VCC em carga leve (rev. B1: R_aux = 47 Ω, N_aux/N_s = 7/5, platô do auxiliar 17.8 V)

- VCC ≈ V_aux − V_D4 − I_CC·R_aux/D2 (sem contar o pico de dispersão, que só ajuda); I_CC = 12 mA típ. / 17 mA máx. (datasheet) + gate ; critério: VCC > UVLO + 1 V com I_CC máximo
| carga (%) | Ip (A) | D2 | VCC com I_CC típ. (V) | VCC com I_CC máx. (V) | > 8,6 V |
|---|---|---|---|---|---|
| 100 | 2,12 | 0,542 | 15,6 | 15,2 | ✓ |
| 50 | 1,50 | 0,384 | 15,1 | 14,5 | ✓ |
| 20 | 0,95 | 0,243 | 14,1 | 13,2 | ✓ |
| 10 | 0,67 | 0,172 | 13,0 | 11,6 | ✓ |
| 5 | 0,47 | 0,121 | 11,4 | 9,4 | ✓ |

## Acionamento do MOSFET (driver)

- O UC3845 tem saída totem-pole de ±1 A de pico (tr/tf ≈ 50 ns em 1 nF), suficiente para MOSFETs de até ~100 nC a 65 kHz → **driver = o próprio CI**, sem driver externo (Aula 05: circuito básico não isolado, fonte e MOSFET na mesma referência)
- Rg = **10 Ω** (série) + diodo 1N4148 antiparalelo com Rg (desliga mais rápido) + 10 kΩ gate–source (mantém bloqueado antes da partida)

## Compensação de rampa (provisão)

- D máx de projeto = 0.397 < 0,5 e operação em MCD → **não é obrigatória**. Provisão na PCI: resistor do pino RT/CT ao nó ISENSE (após o filtro)
- Inclinação de descida sensoriada m2 = Vr/Lp·Rs = 86.5 mV/µs ; rampa do oscilador 219 mV/µs → para ma = 0,5·m2: R_slope ≈ 5 kΩ (não montar por padrão)

## Outros

- VREF: 1 µF cerâmico ao GND junto ao pino (≥ 0,1 µF) ; VCC: 100 nF cerâmico + C_VCC ; VFB ao GND (amplificador de erro em saturação alta; o controle é feito pelo optoacoplador no pino COMP com pull-up de 1,5 kΩ ao VREF; R14, R19 e C8 em compensador.py)



---

<!-- semicondutores.py -->
# Semicondutores: pré-escolha, perdas e dissipadores

## Pré-escolha (Aula 03: tensão de bloqueio, corrente de pico e média, pior caso)

- MOSFET: Vds máx (264 VAC + grampo) = 504 V → classe **650 V** (78 %); Ip = 2.12 A, Ip,rms = 0.773 A → ID ≥ 4 A ; TO-220 (dissipador possível)
- Diodo de saída: Vrev = 74 V calculado (89 V simulado com a oscilação) → Schottky **150 V** (49 % calc.); Is,pk = 12.7 A, Is,med = 3 A, Is,rms = 5.42 A → ≥ 10 A ; Schottky (sem recuperação reversa, Aula 02)
- Ponte: VRRM ≥ V_pk/0,8 = 370/0,8 = 462 V (tensão ≤ 80 % da nominal, critério do projeto) → **600 V** ; I_med/diodo = 0.19 A, I_pico = 2.7 A, surto de inrush 31 A → 2–4 A (IFSM ≥ 100 A)

## MOSFET – perdas (90 VAC: pior condução; 264 VAC: pior comutação)

| MOSFET | RDS(on) 25 °C (mΩ) | Qg (nC) | P cond (W) | P on/Coss (W) | P off (W) | P gate (W) | P tot 90 V (W) | P tot 264 V (W) | RθJC | RθSA máx | dissipador | Tj (°C) | custo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IPA65R400CE (Infineon CoolMOS CE, TO-220FP) | 400 | 20 | 0,14 | 0,14 | 1,06 | 0,021 | 1,08 | 1,37 | 4,00 | 53 | Fischer FK 224 SA 220 (perfil U, parafusado M3 pelo furo do TO-220, 25 × 8,3 mm) | 72 | ≈ US$ 1,0 |
| STP13N65M2 (ST MDmesh M2, TO-220) | 430 | 17 | 0,15 | 0,12 | 0,85 | 0,018 | 0,98 | 1,14 | 1,14 | 68 | Fischer FK 224 SA 220 (perfil U, parafusado M3 pelo furo do TO-220, 25 × 8,3 mm) | 62 | ≈ US$ 1,3 |
| STF13N65M2 (ST MDmesh M2, TO-220FP isolado) | 430 | 17 | 0,15 | 0,12 | 0,85 | 0,018 | 0,98 | 1,14 | 5,00 | 64 | Fischer FK 224 SA 220 (perfil U, parafusado M3 pelo furo do TO-220, 25 × 8,3 mm) | 67 | ≈ US$ 1,4 |
| FCPF190N65S3 (onsemi SuperFET III, TO-220F) | 190 | 34 | 0,07 | 0,26 | 1,03 | 0,036 | 0,81 | 1,39 | 3,50 | 53 | Fischer FK 224 SA 220 (perfil U, parafusado M3 pelo furo do TO-220, 25 × 8,3 mm) | 71 | ≈ US$ 1,9 |

**Escolhido: STF13N65M2 (ST MDmesh M2, TO-220FP isolado)** – menor perda total (1.14 W), RθJC = 5.0 °C/W, encapsulamento isolado TO-220FP (sem mica; dissipador parafusado sem potencial do dreno) ; dissipador: **Fischer FK 224 SA 220 (perfil U, parafusado M3 pelo furo do TO-220, 25 × 8,3 mm)** → Tj ≈ 67 °C (limite 0,8·T_j,máx = 120 °C, Aula 02 slide 71)
- tf efetivo (carga de gate, Ig,off = Vpl/(Rg+Rg,int+Rdrv)) = 24 ns ; sem dissipador Tj seria 111 °C

## Diodo de saída – perdas e dissipador

| Diodo | V0 (V) | Rd (mΩ) | P (W) | RθJC | RθSA máx | dissipador | Tj (°C) |
|---|---|---|---|---|---|---|---|
| STPS20150CT (ST, 2×10 A, 150 V) – ânodos em paralelo | 0,64 | 5,5 | 2,08 | 1,30 | 45,2 | Fischer FK 224 SA 220 (perfil U, parafusado M3 pelo furo do TO-220, 25 × 8,3 mm) | 83 |
| STPS20H100CT (ST, 2×10 A, 100 V) – ânodos em paralelo | 0,55 | 4,5 | 1,78 | 1,30 | 53,3 | Fischer FK 224 SA 220 (perfil U, parafusado M3 pelo furo do TO-220, 25 × 8,3 mm) | 77 |
| STPS20H100CT (ST) – uma perna | 0,55 | 9,0 | 1,91 | 0,90 | 49,8 | Fischer FK 224 SA 220 (perfil U, parafusado M3 pelo furo do TO-220, 25 × 8,3 mm) | 79 |
| MBR20100CT (onsemi/Vishay, 2×10 A, 100 V) – paralelo | 0,62 | 6,0 | 2,04 | 1,00 | 36,8 | Fischer FK 224 SA 220 (perfil U, parafusado M3 pelo furo do TO-220, 25 × 8,3 mm) | 82 |
| MBR10100 (onsemi, 10 A, 100 V) | 0,65 | 12,0 | 2,30 | 2,00 | 31,2 | Fischer FK 224 SA 220 (perfil U, parafusado M3 pelo furo do TO-220, 25 × 8,3 mm) | 90 |

**Escolhido: STPS20150CT (ST, 2×10 A, 150 V) – ânodos em paralelo** – P = 2.08 W, dissipador **Fischer FK 224 SA 220 (perfil U, parafusado M3 pelo furo do TO-220, 25 × 8,3 mm)** → Tj ≈ 83 °C com mica + pasta (RθCS = 1.5 °C/W; mesma prática das Tarefas 1 e 2; Tj máx 175 °C)

## Ponte retificadora

- **GBU4J (Vishay, 4 A / 600 V)**: P ≈ 4·(V0·I_med + Rd·I_rms²) = 0.67 W (90 VAC) ; RθJA ≈ 22 °C/W → Tj ≈ 55 °C → sem dissipador

## Orçamento de perdas e rendimento estimado (plena carga)

| Vac | MOSFET | diodo | ponte | transformador | snubber | RC_diodo | Rsense | startup | capacitores_saida | NTC | indutor_LC | UC3845 | total (W) | η (%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 90 | 0,98 | 2,08 | 0,67 | 0,81 | 2,02 | 0,15 | 0,20 | 0,09 | 0,13 | 0,80 | 0,09 | 0,22 | 8,25 | 81,4 |
| 127 | 0,90 | 2,08 | 0,45 | 0,77 | 2,02 | 0,24 | 0,13 | 0,19 | 0,13 | 0,49 | 0,09 | 0,22 | 7,72 | 82,3 |
| 220 | 1,03 | 2,08 | 0,24 | 0,74 | 2,02 | 0,57 | 0,07 | 0,58 | 0,13 | 0,23 | 0,09 | 0,22 | 8,01 | 81,8 |
| 264 | 1,14 | 2,08 | 0,20 | 0,73 | 2,02 | 0,77 | 0,06 | 0,83 | 0,13 | 0,18 | 0,09 | 0,22 | 8,47 | 81,0 |

Hipótese de projeto η = 82 % → estimativa 81.0–82.3 % : consistente

Figura: assets/perdas_semicondutores.png



---

<!-- compensador.py -->
# Compensador da malha de tensão (TL431 + PC817 + UC3845)

## Divisor de realimentação

- Rb = **2.49 kΩ**, Ra = **9.53 kΩ** (1 %) → Vo = 2,495·(1 + Ra/Rb) = **12.04 V**
- R_LED = **866 Ω** (R19) e R_pu = **1.5 kΩ** (R14): Rpu/Rled = 1.732 (mesmo ganho do opto do projeto anterior, 4,7 k/2,74 k = 1.715)
- Corrente que R19 entrega ao LED (TL431 em Vka = 2,5 V, R_bias em paralelo): I_LED = (Vo − 2,495 − VF)/R_LED − VF/R_bias = 8.44 mA ; corrente que o opto precisa absorver com COMP = 1.4 V: (5 − 1.4)/R_pu + I_AE = 3.40 mA → com CTR mínimo efetivo 0.53: I_LED necessária = 6.40 mA → folga 1.32
- R_bias = 1 kΩ em paralelo com o LED → I_ka ≥ 1.2 mA (TL431A: I_mín ≤ 0,6 mA; recomendado ≥ 1 mA)
- COMP: pull-up R_pu = 1.5 kΩ ao VREF ; C_p = 3.3 nF (polo em 32.2 kHz) ; LTV-817M CTR = 1.0 (rank A, 0,8–1,6)

## Planta (controle → saída), modo corrente de pico em MCD

| carga % | Ro (Ω) | G0 (V/V) | G0 (dB) | fp (Hz) | fz RSE (kHz) |
|---|---|---|---|---|---|
| 100 | 4,0 | 6,12 | 15,7 | 26,5 | 8,4 |
| 50 | 8,0 | 8,65 | 18,7 | 13,3 | 8,4 |
| 10 | 40,0 | 19,34 | 25,7 | 2,7 | 8,4 |

## Compensador tipo 2 (zero sobre o polo da planta em plena carga, fc alvo = 0.8 kHz)

- |Gvc(fc)| = -14.9 dB → ganho necessário do compensador 14.9 dB → Rz/Ra = 2.20 → Rz calculado = 20.94 kΩ (E96 mais próximo 21.0 kΩ) ; **adotado Rz = 21.5 kΩ (E96, R18 do esquemático)**, **Cz = 270 nF** → fz = 27.4 Hz (com 21.0 kΩ seria 28.1 Hz; o ganho médio muda +0.1 dB, desprezível). As margens abaixo usam o valor adotado.

## Margens de estabilidade

| condição | fc (kHz) | margem de fase (°) | margem de ganho (dB) |
|---|---|---|---|
| carga100_ctr1.0 | 0,81 | 88 | 13 |
| carga10_ctr1.0 | 0,25 | 86 | 23 |
| carga100_ctr1.6 | 1,39 | 85 | 9 |
| carga100_ctr0.5 | 0,39 | 90 | 19 |
- Rank do opto: com o rank B (CTR até 2.6) a plena carga, fc = 3.62 kHz, MF = 49°, MG = 4.9 dB (< 6 dB) → **compra-se o LTV-817M rank A (CTR 80–160 %)**, que fica dentro da faixa analisada (0,5–1,6).

Critério MF ≥ 45° em todas as condições: **atende**
- Observação: em 90 VAC/plena carga o conversor entra levemente em MCC (D ≈ 0,44 < 0,5): o ganho da planta cai e surge o zero no semiplano direito em alta frequência (> 10 kHz, fora da banda); a simulação em LTspice verifica o degrau de carga nessa condição.

Figura: assets/compensador_bode.png



---

<!-- emi.py -->
# Filtro de EMI de entrada

## Componentes

- Choke de modo comum L_CM = **10 mH** por enrolamento (≥ 1 A), dispersão ≈ 200 µH (modo diferencial) – Schaffner RN214-1.2-02-10M (1,2 A a 40 °C ≥ 0,89 A rms em 90 V; rev. B)
- C_X1 = **220 nF X2 / 275 VAC** (antes do choke) e C_X2 = **100 nF X2** (após o choke) – ex. EPCOS B32922 / KEMET R46
- C_Y1 = **2.2 nF Y1 / 250 VAC** entre GND primário e GND secundário – ex. Murata DE1E3KX222M / Vishay WKP – corrente de fuga a 250 V/60 Hz = 0.21 mA (< 0,25 mA, classe II)
- Resistores de descarga do X2: 2 × 470 kΩ em série (1 MΩ) → descarga a 34 V em 0.72 s (< 1 s)
- Fusível T2A, NTC 10 Ω, varistor S14K275 (ver entrada.py)

## Frequências de corte estimadas

- Modo diferencial (dispersão do choke + X2): f_DM ≈ 43 kHz ; atenuação em 65 kHz: 25 dB, em 150 kHz: 51 dB, em 1 MHz: 101 dB
- Modo comum (L_CM + C_Y): f_CM ≈ 33.9 kHz ; atenuação em 150 kHz: 26 dB, em 1 MHz: 59 dB
- Harmônicas da corrente do primário a partir de 150 kHz (3ª harmônica de 65 kHz = 195 kHz) são as primeiras dentro da faixa CISPR; o filtro foi dimensionado para ≥ 40 dB em 195 kHz (DM)

Figura: assets/emi_atenuacao.png
