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

- Corrente eficaz de entrada máxima (90 VAC): 0.89 A → fusível 2,5× = 2.22 A → **T 2 A / 500 V (5x20 mm, ação lenta)**
- Inrush sem NTC (264 VAC): 187 A ; com NTC 10 Ω frio: 31.1 A → **NTC 10 Ω / 2–3 A (ex.: 10D-9 ou 10D-11)**
- Varistor: **MOV 275 VAC (ex.: S14K275 / 14D431K), Vclamp ≈ 710 V @ 50 A**
- Ponte: I_med = 0.192 A, I_rms = 0.63 A, I_pico = 2.7 A, VRRM ≥ 560 V → **GBU4J (4 A / 600 V) ou KBP206 (2 A / 600 V)**
- Bulk: 150 µF / 400 V, I_C,rms = 0.80 A (90 VAC) → **Nichicon UCY2G151MHD (150 µF/400 V, 105 °C)**
- Vbulk mín (90 VAC/50 Hz) = 104.1 V ; Vbulk máx (264 VAC) = 369.6 V

Figura: assets/entrada_formas_de_onda.png



---

<!-- transformador.py -->
# Projeto fisico do transformador flyback (Aula 04C)

Dados: Po = 36 W, fs = 65 kHz, Vbulk,min = 94.6 V, η = 0.82, B = 0.2 T, kw = 0.4, kp = 0.3, J = 450 A/cm², Dmax = 0.43

- Ip = 2.159 A ; W = Po/(η·fs) = 675 µJ
- AeAw mín = 1,1·Po·10⁴/(kw·kp·J·fs·B) = **0.564 cm⁴**

## Comparação de núcleos Thornton

| Núcleo | AeAw | lg (mm) | Np | Ns | Naux | n | Lp (µH) | B pico (T) | fio prim. | fio sec. | P núcleo (W) | P cobre (W) | ΔT (°C) | Kocup | atende |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E-30/7 | 0,48 | 0,71 | 53 | 9 | 12 | 5,89 | 299 | 0,200 | 1×23 | 5×23 | 0,36 | 0,43 | 24,0 | 0,59 | sim (Kocup e ΔT) |
| E-30/14 | 1,02 | 0,35 | 27 | 4 | 5 | 6,75 | 311 | 0,200 | 1×23 | 5×23 | 0,72 | 0,26 | 22,4 | 0,26 | sim |
| E-42/15 | 2,84 | 0,23 | 18 | 4 | 5 | 4,50 | 314 | 0,203 | 1×23 | 5×23 | 1,60 | 0,22 | 28,4 | 0,12 | sim |

> Nota (rev. B1): E-30/7 tem AeAw = 0.48 cm⁴, 15 % abaixo da estimativa inicial 0.564 cm⁴, mas a verificação final do método atende: K_ocup = 0.59 ≤ 0,7 e ΔT = 24.0 °C ≤ 40 °C.

## Núcleo escolhido: **E-30/7** (Thornton NEE-30/7, material IP12R)

- Entreferro total lg = 2·µ0·W/(B²·Ae) = **0.71 mm** (espaçador de 0.35 mm em cada perna externa, ou 0.71 mm só na perna central)
- Np = B·lg/(µ0·Ip) = **53 espiras** ; Ns = Np/n = **9** ; Naux = **12** (Vaux ≈ 16.0 V) → n real = 5.889
- Lp real = µ0·Np²·Ae/lg = **299 µH** ; Ip real (90 VAC, 100 %) = 2.124 A (MCD, D = 0.437) ; B pico real = 0.200 T
- Profundidade de penetração Δ = 7,5/√fs = 0.0294 cm → d máx = 0.059 cm → fio ≤ 23 AWG
- Primário: Ip,rms = 0.811 A → 1 × 23 AWG ; Secundário: Is,rms = 5.37 A → 5 × 23 AWG ; Auxiliar: 1 × 28 AWG
- Resistências (100 °C): Rp = 264.9 mΩ, Rs = 9.00 mΩ
- Perdas: núcleo 0.36 W + cobre 0.43 W = **0.79 W** ; Rt = 30.2 °C/W → **ΔT = 24.0 °C**
- Ocupação: Aw,nec = 0.470 cm² / Aw = 0.8 cm² → **Kocup = 0.59**
- Llk estimada (3 %) = 9.0 µH ; tensão refletida Vr = 74.8 V

## Sensibilidade à densidade de fluxo (E-30/7)

| B (T) | Np | Ns | lg (mm) | Lp (µH) | P núcleo (W) | P cobre (W) | ΔT (°C) | Kocup |
|---|---|---|---|---|---|---|---|---|
| 0,18 | 58 | 10 | 0,87 | 290 | 0,28 | 0,48 | 23,0 | 0,65 |
| 0,20 | 53 | 9 | 0,71 | 299 | 0,36 | 0,43 | 24,0 | 0,59 |
| 0,25 | 42 | 7 | 0,45 | 294 | 0,62 | 0,35 | 29,1 | 0,46 |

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

**Valores finais do transformador (trafo.json):** n = 5.889 (53:9), Lp = 299.4 µH

## Esforços por ponto de operação (final; correntes no vale de Vbulk, tensões no pico)

| Vac | carga % | Vb vale | modo | D | ton (ns) | Ip (A) | Ip,rms (A) | Is,pk (A) | Is,rms (A) | Ic,rms (A) | Vds off (V) | Vds c/ grampo (V) | Vd rev (V) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 90 | 10 | 104 | MCD | 0,126 | 1932 | 0,67 | 0,137 | 4,0 | 0,95 | 0,91 | 199 | 258 | 33 |
| 90 | 50 | 104 | MCD | 0,281 | 4321 | 1,50 | 0,460 | 8,8 | 3,19 | 2,82 | 199 | 258 | 33 |
| 90 | 100 | 104 | MCD | 0,397 | 6110 | 2,12 | 0,773 | 12,5 | 5,37 | 4,45 | 199 | 258 | 33 |
| 127 | 10 | 162 | MCD | 0,081 | 1242 | 0,67 | 0,110 | 4,0 | 0,95 | 0,91 | 251 | 311 | 42 |
| 127 | 50 | 162 | MCD | 0,181 | 2777 | 1,50 | 0,368 | 8,8 | 3,19 | 2,82 | 251 | 311 | 42 |
| 127 | 100 | 162 | MCD | 0,255 | 3928 | 2,12 | 0,620 | 12,5 | 5,37 | 4,45 | 251 | 311 | 42 |
| 220 | 10 | 299 | MCD | 0,044 | 672 | 0,67 | 0,081 | 4,0 | 0,95 | 0,91 | 382 | 442 | 64 |
| 220 | 50 | 299 | MCD | 0,098 | 1503 | 1,50 | 0,271 | 8,8 | 3,19 | 2,82 | 382 | 442 | 64 |
| 220 | 100 | 299 | MCD | 0,138 | 2126 | 2,12 | 0,456 | 12,5 | 5,37 | 4,45 | 382 | 442 | 64 |
| 264 | 10 | 363 | MCD | 0,036 | 555 | 0,67 | 0,074 | 4,0 | 0,95 | 0,91 | 444 | 504 | 75 |
| 264 | 50 | 363 | MCD | 0,081 | 1240 | 1,50 | 0,246 | 8,8 | 3,19 | 2,82 | 444 | 504 | 75 |
| 264 | 100 | 363 | MCD | 0,114 | 1754 | 2,12 | 0,414 | 12,5 | 5,37 | 4,45 | 444 | 504 | 75 |

## Resumo para a escolha dos semicondutores

- MOSFET: Vds máx (com grampo a 1.8·Vr) = **504 V** → classe 650 V (≤ 80 % → 520 V); Ip = 2.12 A ; Ip,rms = 0.773 A
- Diodo de saída: Vrev máx = **75 V** → Schottky 100 V; Is,pk = 12.5 A ; Is,rms = 5.37 A ; Is,med = 3.0 A
- Capacitores de saída: Ic,rms = **4.45 A** (90 VAC, plena carga)
- ton mínimo (264 VAC, 10 %) = 555 ns (UC3845: ok se > ~350 ns)
- Llk estimada (3 % de Lp) = 9.0 µH (entrada do snubber)

Figura: assets/flyback_formas_de_onda.png



---

<!-- saida.py -->
# Filtro de saída

Pior caso (90 VAC, plena carga): Is,pk = 12.5 A, D = 0.397, D2 = 0.553, Ic,rms = 4.45 A

## Critérios (Aula 03)

1. Capacitância mínima (ΔV_C = 50 mV): C ≥ Io·(1−D2)·T/ΔV = 413 µF
2. RSE máxima para ΔVo ≤ 120 mV sem pós-filtro: RSE ≤ 5.6 mΩ → impraticável com 1 eletrolítico ⇒ banco em paralelo + pós-filtro LC
3. Corrente eficaz: Ic,rms = 4.45 A (dado de catálogo a 105 °C, 100 kHz)
4. Tensão: ≥ 1,5–2 × Vo → 25 V
5. Temperatura: 105 °C, vida ≥ 5000 h; operação a Ta = 40 °C prolonga a vida
6. Custo/volume: eletrolítico de baixa impedância 10 × 20 mm

| Capacitor | n paralelo | RSE eq (mΩ) | I ripple (A) | I ripple ≥ Ic,rms | ΔV RSE (mV) | ΔV C (mV) | ΔV1 total (mV) | P RSE (W) |
|---|---|---|---|---|---|---|---|---|
| Rubycon ZLH 1000µF/25V (10x20) | 2 | 9,5 | 4,00 | não | 119 | 10 | 129 | 0,19 |
| Rubycon ZLH 1000µF/25V (10x20) | 3 | 6,3 | 6,00 | sim | 79 | 7 | 86 | 0,13 |
| Nichicon UPW 1000µF/25V (10x20) | 2 | 15,0 | 3,32 | não | 188 | 10 | 198 | 0,30 |
| Nichicon UPW 1000µF/25V (10x20) | 3 | 10,0 | 4,98 | sim | 125 | 7 | 132 | 0,20 |
| Rubycon ZLH 1500µF/25V (12.5x20) | 2 | 7,5 | 5,10 | sim | 94 | 7 | 101 | 0,15 |
| Rubycon ZLH 1500µF/25V (12.5x20) | 3 | 5,0 | 7,65 | sim | 63 | 5 | 67 | 0,10 |

## Escolha: **3 × Rubycon ZLH 1000µF/25V (10x20)** → RSE eq = 6.3 mΩ, I ripple = 6.0 A ≥ 4.45 A, ΔV1 = 86 mV
## Pós-filtro LC: L = 3.3 µH, C = 470 µF (RSE 40 mΩ) → fc = 4.0 kHz, atenuação em 65 kHz = -30 dB → ΔVo ≈ **2.6 mV** (meta 120 mV)
- Indutor do pós-filtro: 3.3 µH, I_DC = 3.0 A → toroide de pó de ferro T68-26 (~10 esp. de 20 AWG) ou indutor radial 3,3 µH ≥ 4 A

Figura: assets/saida_ripple.png



---

<!-- snubber.py -->
# Snubber RCD do MOSFET

Lp = 299 µH, Ip = 2.12 A, Vr = 74.8 V, Vbulk máx = 370 V, fs = 65 kHz, Vc = 1.8·Vr = 135 V

| Llk | E/ciclo (µJ) | P snubber (W) | R (kΩ) | C mín (nF) | t grampo (ns) | Vds máx (V) |
|---|---|---|---|---|---|---|
| 1 % (3.0 µH) | 6,8 | 0,99 | 18,3 | 8,4 | 106 | 504 |
| 2 % (6.0 µH) | 13,5 | 1,98 | 9,2 | 16,8 | 213 | 504 |
| 3 % (9.0 µH) | 20,3 | 2,96 | 6,1 | 25,2 | 319 | 504 |

## Componentes escolhidos (projeto para Llk = 2 %, verificação a 3 %)

- R = **9 kΩ**, potência dissipada 1.99 W (2 %) a 2.58 W (3 %) em regime; no limite de corrente (3.73 A, Llk 3 %) 5.99 W (2.99 W por resistor) → rev. B1: **2 resistores de 18 kΩ / 3 W em paralelo** (PR03; com 2 W ficavam acima da nominal no limite) ; C = **22 nF / 630 V** (filme de polipropileno) ; diodo **UF4007** (1 A, 1000 V, trr 75 ns) ou **MUR160**
- Tensão de grampo real: 134 V (Llk 2 %) / 153 V (Llk 3 %) → Vds máx = 503 / 522 V (classe 650 V: 80 % no pior caso)
- Pico de corrente no diodo do snubber = Ip = 2.12 A ; condução ≈ 213 ns por ciclo
- Alternativa: TVS P6KE180A (Vbr 171–189 V, Vclamp ≈ 246 V @ 24 A) em série com UF4007 → Vds máx ≈ 370 + 246 = 616 V (95 %): **não adotada** (margem insuficiente a 264 VAC)

## RC de amortecimento no diodo de saída

- Llk refletida ao secundário ≈ 173 nH ; Cj ≈ 800 pF → f ring ≈ 13.5 MHz ; R = √(L/C) ≈ 14.7 Ω → **15 Ω** ; C ≈ 3·Cj → **2.2 nF / 250 V** (rev. B1: a simulação dá até 89 V no diodo, 89 % de 100 V) ; P ≈ C·V²·fs = 0.87 W → rev. B1: resistor **2 W** (com 1/2 W ficava acima da nominal)

Figura: assets/snubber_compromisso.png



---

<!-- uc3845.py -->
# Componentes associados ao UC3845

## Oscilador

- UC3845: fsw = fosc/2 → fosc = 130 kHz ; fosc ≈ 1,72/(RT·CT) → com CT = 2.2 nF, RT = 6.01 kΩ → **RT = 6.04 kΩ (E96), CT = 2.2 nF (NP0/C0G)** → fosc = 129.4 kHz, **fsw = 64.7 kHz**
- Tempo morto do oscilador: CT·ΔV/Idis = 424 ns → Dmax do oscilador 94.5 % (o flip-flop limita a 50 %; datasheet 46–50 %)

## Sensoriamento de corrente (pino ISENSE)

- Ip nominal máx = 2.12 A ; alvo de limitação = 1,25·Ip = 2.65 A → Rs = 0,9 V/2.65 = 0.339 Ω → **Rs = 0.34 Ω** (2 × 0.68 Ω / 1 W em paralelo)
- Limite de corrente resultante: 2.65 A (Vth mín 0,9 V) a 2.94 A (típ. 1,0 V) ; potência em Rs = Ip,rms²·Rs = 0.20 W
- Filtro RC de borda: R = 1000 Ω, C = 100 pF → τ = 100 ns (ton mín = 555 ns → τ < ton,mín/2 ✓)
- Faixa real do limite (Vth 0,9–1,1 V + atraso 150–300 ns + τ, di/dt = 1.23 A/µs em 264 V~): 2.65–3.73 A → B no limite = 0.31 T (típ.) a **0.35 T** (pior caso) < 0.39 T (B_sat do IP12R a 100 °C) ✓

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
- Auxiliar: Naux/Ns = 12/9 → Vaux ≈ 16.0 V (< 30 V do zener interno ✓, > 7.6 V ✓) ; diodo **UF4004** + resistor série **47 Ω** (rev. B: filtra o pico de dispersão para que, com a saída em curto, o auxiliar não sustente o VCC e o CI desligue por UVLO)

### Curto-circuito na saída: desligamento por UVLO e religamento (hiccup)

- Com a saída em curto a tensão do auxiliar cai a ≈ 0.9 V e, com R_aux = 47 Ω, os picos de dispersão não sustentam o VCC: C_VCC descarrega de 16.0 V a 7.6 V com I_CC − I_start, o CI desliga, R_start recarrega C_VCC até 8.4 V e o CI tenta de novo por t_run
| Vac | t até UVLO (ms) | t recarga (ms) | t ligado por tentativa (ms) | ciclo de trabalho da falha (%) |
|---|---|---|---|---|
| 90 | 148 | 854 | 14,1 | 1,6 |
| 127 | 152 | 335 | 14,5 | 4,1 |
| 220 | 163 | 133 | 15,5 | 10,4 |
| 264 | 169 | 103 | 16,0 | 13,4 |

### VCC em carga leve (rev. B1: R_aux = 47 Ω, N_aux/N_s = 12/9, platô do auxiliar 16.9 V)

- VCC ≈ V_aux − V_D4 − I_CC·R_aux/D2 (sem contar o pico de dispersão, que só ajuda); critério: VCC > UVLO + 1 V com I_CC máximo
| carga (%) | Ip (A) | D2 | VCC com I_CC típ. (V) | VCC com I_CC máx. (V) | > 8,6 V |
|---|---|---|---|---|---|
| 100 | 2,12 | 0,553 | 14,9 | 14,4 | ✓ |
| 50 | 1,50 | 0,391 | 14,4 | 13,7 | ✓ |
| 20 | 0,95 | 0,247 | 13,5 | 12,4 | ✓ |
| 10 | 0,67 | 0,175 | 12,5 | 10,9 | ✓ |
| 5 | 0,47 | 0,124 | 11,0 | 8,7 | ✓ |

## Acionamento do MOSFET (driver)

- O UC3845 tem saída totem-pole de ±1 A de pico (tr/tf ≈ 50 ns em 1 nF), suficiente para MOSFETs de até ~100 nC a 65 kHz → **driver = o próprio CI**, sem driver externo (Aula 05: circuito básico não isolado, fonte e MOSFET na mesma referência)
- Rg = **10 Ω** (série) + diodo 1N4148 antiparalelo com Rg (desliga mais rápido) + 10 kΩ gate–source (mantém bloqueado antes da partida)

## Compensação de rampa (provisão)

- D máx de projeto = 0.397 < 0,5 e operação em MCD → **não é obrigatória**. Provisão na PCI: resistor do pino RT/CT ao nó ISENSE (após o filtro)
- Inclinação de descida sensoriada m2 = Vr/Lp·Rs = 84.9 mV/µs ; rampa do oscilador 219 mV/µs → para ma = 0,5·m2: R_slope ≈ 5 kΩ (não montar por padrão)

## Outros

- VREF: 1 µF cerâmico ao GND junto ao pino (≥ 0,1 µF) ; VCC: 100 nF cerâmico + C_VCC ; VFB ao GND (amplificador de erro em saturação alta; o controle é feito pelo optoacoplador no pino COMP com pull-up de 4,7 kΩ ao VREF)



---

<!-- semicondutores.py -->
# Semicondutores: pré-escolha, perdas e dissipadores

## Pré-escolha (Aula 03: tensão de bloqueio, corrente de pico e média, pior caso)

- MOSFET: Vds máx (264 VAC + grampo) = 503 V → classe **650 V** (77 %); Ip = 2.12 A, Ip,rms = 0.773 A → ID ≥ 4 A ; TO-220 (dissipador possível)
- Diodo de saída: Vrev = 75 V calculado (89 V simulado com a oscilação) → Schottky **150 V** (50 % calc.); Is,pk = 12.5 A, Is,med = 3 A, Is,rms = 5.37 A → ≥ 10 A ; Schottky (sem recuperação reversa, Aula 02)
- Ponte: VRRM ≥ 1,5·370 = 554 V → **600 V** ; I_med/diodo = 0.19 A, I_pico = 2.7 A, surto de inrush 31 A → 2–4 A (IFSM ≥ 100 A)

## MOSFET – perdas (90 VAC: pior condução; 264 VAC: pior comutação)

| MOSFET | RDS(on) 25 °C (mΩ) | Qg (nC) | P cond (W) | P on/Coss (W) | P off (W) | P gate (W) | P tot 90 V (W) | P tot 264 V (W) | RθJC | RθSA máx | dissipador | Tj (°C) | custo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IPA65R400CE (Infineon CoolMOS CE, TO-220FP) | 400 | 20 | 0,14 | 0,14 | 1,06 | 0,017 | 1,07 | 1,36 | 4,00 | 57 | Fischer FK 224 SA 220 (perfil U, parafusado M3 pelo furo do TO-220, 25 × 8,3 mm) | 71 | ≈ US$ 1,0 |
| STP13N65M2 (ST MDmesh M2, TO-220) | 430 | 17 | 0,15 | 0,12 | 0,85 | 0,014 | 0,97 | 1,14 | 1,14 | 73 | Fischer FK 224 SA 220 (perfil U, parafusado M3 pelo furo do TO-220, 25 × 8,3 mm) | 62 | ≈ US$ 1,3 |
| STF13N65M2 (ST MDmesh M2, TO-220FP isolado) | 430 | 17 | 0,15 | 0,12 | 0,85 | 0,014 | 0,97 | 1,14 | 3,50 | 70 | Fischer FK 224 SA 220 (perfil U, parafusado M3 pelo furo do TO-220, 25 × 8,3 mm) | 66 | ≈ US$ 1,4 |
| FCPF190N65S3 (onsemi SuperFET III, TO-220F) | 190 | 34 | 0,07 | 0,26 | 1,03 | 0,029 | 0,80 | 1,38 | 3,50 | 57 | Fischer FK 224 SA 220 (perfil U, parafusado M3 pelo furo do TO-220, 25 × 8,3 mm) | 71 | ≈ US$ 1,9 |

**Escolhido: STF13N65M2 (ST MDmesh M2, TO-220FP isolado)** – menor perda total (1.14 W), RθJC = 3.5 °C/W, encapsulamento isolado TO-220FP (sem mica; dissipador clip sem tensão) ; dissipador: **Fischer FK 224 SA 220 (perfil U, parafusado M3 pelo furo do TO-220, 25 × 8,3 mm)** → Tj ≈ 66 °C (meta ≤ 125 °C)
- tf efetivo (carga de gate, Ig,off = Vpl/(Rg+Rg,int+Rdrv)) = 24 ns ; sem dissipador Tj seria 111 °C

## Diodo de saída – perdas e dissipador

| Diodo | V0 (V) | Rd (mΩ) | P (W) | RθJC | RθSA máx | dissipador | Tj (°C) |
|---|---|---|---|---|---|---|---|
| STPS20150CT (ST, 2×10 A, 150 V) – ânodos em paralelo | 0,62 | 6,0 | 2,03 | 1,30 | 40,0 | Fischer FK 224 SA 220 (perfil U, parafusado M3 pelo furo do TO-220, 25 × 8,3 mm) | 80 |
| STPS20H100CT (ST, 2×10 A, 100 V) – ânodos em paralelo | 0,55 | 4,5 | 1,78 | 1,30 | 46,0 | Fischer FK 224 SA 220 (perfil U, parafusado M3 pelo furo do TO-220, 25 × 8,3 mm) | 75 |
| STPS20H100CT (ST) – uma perna | 0,55 | 9,0 | 1,91 | 0,90 | 43,1 | Fischer FK 224 SA 220 (perfil U, parafusado M3 pelo furo do TO-220, 25 × 8,3 mm) | 77 |
| MBR20100CT (onsemi/Vishay, 2×10 A, 100 V) – paralelo | 0,62 | 6,0 | 2,03 | 1,00 | 40,3 | Fischer FK 224 SA 220 (perfil U, parafusado M3 pelo furo do TO-220, 25 × 8,3 mm) | 80 |
| MBR10100 (onsemi, 10 A, 100 V) | 0,65 | 12,0 | 2,30 | 2,00 | 34,5 | Fischer FK 224 SA 220 (perfil U, parafusado M3 pelo furo do TO-220, 25 × 8,3 mm) | 87 |

**Escolhido: STPS20150CT (ST, 2×10 A, 150 V) – ânodos em paralelo** – P = 2.03 W, dissipador **Fischer FK 224 SA 220 (perfil U, parafusado M3 pelo furo do TO-220, 25 × 8,3 mm)** → Tj ≈ 80 °C (mesma prática das Tarefas 1 e 2; Tj máx 175 °C)

## Ponte retificadora

- **GBU4J (Vishay, 4 A / 600 V)**: P ≈ 4·(V0·I_med + Rd·I_rms²) = 0.67 W (90 VAC) ; RθJA ≈ 26 °C/W → Tj ≈ 57 °C → sem dissipador

## Orçamento de perdas e rendimento estimado (plena carga)

| Vac | MOSFET | diodo | ponte | transformador | snubber | Rsense | startup | capacitores_saida | NTC | indutor_LC | UC3845 | total (W) | η (%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 90 | 0,97 | 2,03 | 0,67 | 0,78 | 1,99 | 0,20 | 0,09 | 0,13 | 0,79 | 0,09 | 0,22 | 7,97 | 81,9 |
| 127 | 0,97 | 2,03 | 0,45 | 0,72 | 1,99 | 0,13 | 0,19 | 0,13 | 0,48 | 0,09 | 0,22 | 7,41 | 82,9 |
| 220 | 1,14 | 2,03 | 0,24 | 0,67 | 1,99 | 0,07 | 0,58 | 0,13 | 0,23 | 0,09 | 0,22 | 7,40 | 83,0 |
| 264 | 1,14 | 2,03 | 0,20 | 0,67 | 1,99 | 0,06 | 0,83 | 0,13 | 0,18 | 0,09 | 0,22 | 7,54 | 82,7 |

Hipótese de projeto η = 82 % → estimativa 81.9–83.0 % : consistente

Figura: assets/perdas_semicondutores.png



---

<!-- compensador.py -->
# Compensador da malha de tensão (TL431 + PC817 + UC3845)

## Divisor de realimentação

- Rb = **2.49 kΩ**, Ra = **9.53 kΩ** (1 %) → Vo = 2,495·(1 + Ra/Rb) = **12.04 V**
- R_LED = **2740 Ω** → I_LED máx = 3.0 mA (Vka = 2,5 V) ; R_bias = 1 kΩ em paralelo com o LED → I_ka ≥ 1.2 mA (TL431 exige ≥ 1 mA)
- COMP: pull-up R_pu = 4.7 kΩ ao VREF ; C_p = 1 nF (polo em 33.9 kHz) ; PC817 CTR = 1.0 (rank B/C)

## Planta (controle → saída), modo corrente de pico em MCD

| carga % | Ro (Ω) | G0 (V/V) | G0 (dB) | fp (Hz) | fz RSE (kHz) |
|---|---|---|---|---|---|
| 100 | 4,0 | 6,12 | 15,7 | 26,5 | 8,4 |
| 50 | 8,0 | 8,65 | 18,7 | 13,3 | 8,4 |
| 10 | 40,0 | 19,34 | 25,7 | 2,7 | 8,4 |

## Compensador tipo 2 (zero sobre o polo da planta em plena carga, fc alvo = 0.8 kHz)

- |Gvc(fc)| = -14.9 dB → ganho necessário do compensador 14.9 dB → Rz/Ra = 2.23 → **Rz = 21.00 kΩ**, **Cz = 270 nF** (fz = 28 Hz)

## Margens de estabilidade

| condição | fc (kHz) | margem de fase (°) | margem de ganho (dB) |
|---|---|---|---|
| carga100_ctr1.0 | 0,79 | 88 | 13 |
| carga10_ctr1.0 | 0,24 | 86 | 23 |
| carga100_ctr1.6 | 1,34 | 86 | 9 |
| carga100_ctr0.5 | 0,38 | 90 | 19 |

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
- Resistores de descarga do X2: 2 × 470 kΩ em série (1 MΩ) → descarga a 34 V em 0.77 s (< 1 s)
- Fusível T2A, NTC 10 Ω, varistor S14K275 (ver entrada.py)

## Frequências de corte estimadas

- Modo diferencial (dispersão do choke + X2): f_DM ≈ 43 kHz ; atenuação em 65 kHz: 25 dB, em 150 kHz: 51 dB, em 1 MHz: 101 dB
- Modo comum (L_CM + C_Y): f_CM ≈ 24.0 kHz ; atenuação em 150 kHz: 26 dB, em 1 MHz: 59 dB
- Harmônicas da corrente do primário a partir de 150 kHz (3ª harmônica de 65 kHz = 195 kHz) são as primeiras dentro da faixa CISPR; o filtro foi dimensionado para ≥ 40 dB em 195 kHz (DM)

Figura: assets/emi_atenuacao.png
