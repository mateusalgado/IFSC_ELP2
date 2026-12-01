# Verificação dos componentes por bloco do esquemático (rev. B1)

Gerado por `02_Calculos/verificacao_blocos.py`. Para cada circuito do esquemático: a função do bloco, se cada componente é necessário (o que acontece sem ele), o cálculo no formato fórmula = substituição = resultado, o critério com a fonte e a situação. Os dados de componentes vêm dos datasheets dos fabricantes; os critérios, das Aulas, das notas de aplicação e das normas (lista de referências no fim). Pior caso: 90 V~ para corrente, 264 V~ para tensão, T<sub>a</sub> = 40 °C.

## Resumo

| Bloco | Componentes | Situação | Ação |
|---|---|---|---|
| 1. Entrada e proteções | J1 | ✓ atende | — |
| 1. Entrada e proteções | F1 | ⚠ ajustar | F1 = Littelfuse 383 (38312000000); soquete só até 250 V~ |
| 1. Entrada e proteções | RT1 | ✓ atende | SL10 10003 (17 J), footprint de passo 7,8 mm |
| 1. Entrada e proteções | RV1 | ✓ atende | — |
| 2. Filtro de EMI | CX1 | ✓ atende | — |
| 2. Filtro de EMI | L1 | ✓ atende | — |
| 2. Filtro de EMI | CX2 | ✓ atende | — |
| 2. Filtro de EMI | R1, R2 | ✓ atende | — |
| 2. Filtro de EMI | CY1 | ✓ atende | — |
| 3. Retificador e barramento | BR1 | ✓ atende | — |
| 3. Retificador e barramento | C1 | ✓ atende | — |
| 4. Partida e alimentação do UC3845 | R3, R4 | ✓ atende | — |
| 4. Partida e alimentação do UC3845 | C5 | ✓ atende | — |
| 4. Partida e alimentação do UC3845 | C6 | ✓ atende | — |
| 4. Partida e alimentação do UC3845 | D4 | ✓ atende | — |
| 4. Partida e alimentação do UC3845 | R13 | ✓ atende | — |
| 4. Partida e alimentação do UC3845 | T1 (auxiliar) | ✓ atende | — |
| 5. Controlador, oscilador e referência | U1 | ✓ atende | UC3845BN |
| 5. Controlador, oscilador e referência | R12, C4 | ✓ atende | — |
| 5. Controlador, oscilador e referência | C7 | ✓ atende | — |
| 6. Chave e acionamento | Q1 | ✓ atende | — |
| 6. Chave e acionamento | HS1 | ⚠ ajustar | conferir variante e fixação do FK 224 |
| 6. Chave e acionamento | R7 | ✓ atende | — |
| 6. Chave e acionamento | D3 | ✓ atende | — |
| 6. Chave e acionamento | R8 | ✓ atende | — |
| 7. Sensor de corrente | R9, R10 | ✓ atende | — |
| 7. Sensor de corrente | R11, C3 | ✓ atende | — |
| 8. Grampeamento RCD | R5, R6 | ✓ atende | — |
| 8. Grampeamento RCD | C2 | ✓ atende | — |
| 8. Grampeamento RCD | D2 | ✓ atende | — |
| 9. Transformador T1 | T1 | ✓ atende | medir carretel e Lp |
| 10. Retificador de saída | D1 | ✓ atende | — |
| 10. Retificador de saída | HS2 | ✓ atende | — |
| 10. Retificador de saída | R15, C9 | ✓ atende | — |
| 11. Filtro de saída | C10, C11, C12 | ✓ atende | — |
| 11. Filtro de saída | L2, C13 | ✓ atende | — |
| 11. Filtro de saída | J2 | ✓ atende | — |
| 12. Realimentação isolada | R16, R17 | ✓ atende | — |
| 12. Realimentação isolada | R19, R14, C8 | ✓ atende | corrigido: R14 4,7k→1,5k, R19 2,74k→866, C8 1n→3,3n |
| 12. Realimentação isolada | R20 | ✓ atende | — |
| 12. Realimentação isolada | R18, C14 | ✓ atende | — |
| 12. Realimentação isolada | U2 | ✓ atende | — |
| 12. Realimentação isolada | U3 | ✓ atende | — |

43 itens verificados; 2 com ajuste.

## 1. Entrada e proteções (J1, F1, RT1, RV1)

Recebe a rede (90–264 V~), interrompe sobrecorrente (F1), limita o pico de carga do C1 na ligação (RT1) e grampeia surtos da rede (RV1). O enunciado exige proteção contra surtos [6]; a Aula 07 mostra fusível, NTC e varistor como o estágio de entrada típico [4].

#### J1 — borne MKDS 1,5/2-5,08

- **Função e necessidade:** conexão da rede; sem ele a placa seria soldada direto no cabo.
- **Cálculo:**
  - I = I<sub>in,rms</sub>(90 V~) = 0,896 A ; V = 264 V~
- **Critério e referência:** corrente e tensão nominais do borne: 17,5 A / 400 V [35]
- **Situação:** ✓ atende. 5 % da corrente nominal.

#### F1 — T 2 A, TR5, ≥ 300 V~

- **Função e necessidade:** abre em curto interno (MOSFET, ponte ou C1 em curto) e evita incêndio; é a única proteção contra sobrecorrente da rede. Necessário.
- **Cálculo:**
  - I<sub>F</sub> = (2 a 3)·I<sub>in,rms</sub> = (2 a 3)·0,896 = 1,79 a 2,69 A → **2 A** [4]
  - V<sub>F</sub> ≥ V<sub>ac,máx</sub> = 264 V~ → fusível de 300 V~
  - Pico de ligação com o NTC frio: I<sub>pk</sub> = V<sub>pk</sub>/(R<sub>NTC</sub> + R<sub>s</sub>) = 373,4/(10 + 2,0) = 31,1 A ; τ = (R<sub>NTC</sub> + R<sub>s</sub>)·C1 = 12,0·150 µF = 1,80 ms
  - I²t do pulso = I<sub>pk</sub>²·τ/2 = 31,1²·1,80 m/2 = **0,87 A²s** ; com o fator de pulso 0,22 (Littelfuse, ~10⁵ ligações) o fusível precisa de I²t ≥ 0,87/0,22 = **4,0 A²s**
- **Critério e referência:** Aula 07: 2 a 3 × a corrente nominal e ação lenta quando há corrente de partida [4]; Littelfuse 383 (TR5, 300 V~, PN 38312000000): I²t de fusão 17,8 A²s, ruptura 100 A a 300 V~ [19]
- **Situação:** ⚠ ajustar. O fusível atende (I²t 17,8 A²s ≥ 4,0 A²s); a série certa é a **383** (as 372/382 são de 250 V). Porém o porta-fusível 560 é de 250 V: para trabalhar até 264 V~ soldar o fusível direto nas ilhas (o passo é o mesmo, 5,08 mm); com o soquete, limitar a 250 V~.

#### RT1 — NTC 10 Ω (SL10 10003)

- **Função e necessidade:** limita o pico de carga do C1 ao ligar. Sem ele, I<sub>pk</sub> = V<sub>pk</sub>/R<sub>s</sub> = 373,4/2,0 = 187 A, acima do I<sub>FSM</sub> da ponte (150 A). Necessário.
- **Cálculo:**
  - Com o NTC: I<sub>pk</sub> = 31,1 A ; no R<sub>25</sub> mínimo (10 Ω − 20 % = 8 Ω): 373,4/(8 + 2,0) = 37,3 A < I<sub>FSM</sub> = 150 A
  - Energia em cada ligação a 264 V~: E = ½·C1·V<sub>pk</sub>² = ½·150 µF·373,4² = **10,5 J** (com C1 +20 %: 12,5 J) ≤ 17 J do SL10 10003 (folga de 36 % no pior caso)
  - O SL10 10002 (o anterior, 10 J e no máximo 135 µF a 240 V~) não atendia: 10,5 J > 10 J; só serviria até ≈ 230 V~ (a 220 V~: ½·150 µ·311² = 7,3 J)
  - Corrente em regime: I<sub>in,rms</sub> = 0,896 A ≤ 3 A (máx. a 65 °C)
  - Perda a quente: R = 0,71 Ω a 1,5 A e 0,28 Ω a 3 A (datasheet); a 0,90 A, com R ∝ I<sup>−n</sup> ajustado nesses dois pontos (n = 1,34): R ≈ 1,4 Ω → P = 0,896²·1,4 = 1,1 W (estimativa). A simulação com os modelos dos fabricantes usa 1,9 Ω, acima disso
- **Critério e referência:** E<sub>máx</sub> ≥ ½CV² (método da Ametherm, sem derating) [18]: SL10 10003 = 17 J, 3 A, D 10 ± 1 mm, passo 7,8 mm, terminal 0,8 mm
- **Situação:** ✓ atende. Footprint próprio `NTC_Disc_D11mm_W5mm_P7.8mm_Furo1.2` (passo 7,8 mm, furo 1,2 mm para o terminal de 0,8 ± 0,1 mm), com a placa ajustada (DRC sem erros). O NTC trabalha quente (≈ 100 °C acima do ambiente: 1,1 W / 11 mW/°C): montar afastado ~2 mm da placa e não religar logo após desligar.

#### RV1 — varistor S14K275

- **Função e necessidade:** grampeia surtos da rede entre fase e neutro antes do filtro; exigido pelo enunciado [6]. Necessário.
- **Cálculo:**
  - V<sub>rms,máx</sub> do varistor ≥ V<sub>ac,máx</sub>: 275 V ≥ 264 V
  - V<sub>1 mA</sub> = 430 V > V<sub>pk</sub> = 373 V (não conduz em regime)
  - V<sub>grampo</sub> = 710 V a 50 A ; surto máx. (8/20 µs) 4500 A ; energia 71 J
- **Critério e referência:** tensão nominal acima da máxima da rede, disco de 14 mm para a corrente de surto [17]
- **Situação:** ✓ atende.

## 2. Filtro de EMI (CX1, R1, R2, L1, CX2, CY1)

Reduz o ruído de alta frequência que a fonte devolve à rede (modo diferencial: CX1, CX2 e a dispersão do L1; modo comum: L1 e CY1). Exigido pelo enunciado [6]. As faixas de condução começam em 150 kHz; a 3.ª harmônica de 65 kHz (195 kHz) é a primeira dentro delas.

#### CX1 — 220 nF X2 305 V~

- **Função e necessidade:** capacitor de modo diferencial antes do choke; com a dispersão do L1 forma o filtro diferencial. Classe X2 entre fases (falha aberta e autorregeneração).
- **Cálculo:**
  - f<sub>DM</sub> = 42,9 kHz ; atenuação diferencial em 195 kHz ≈ 58 dB (emi.py)
  - V<sub>R</sub> = 305 V~ ≥ 264 V~
- **Critério e referência:** capacitor X2 de 305 V~ [20][32]
- **Situação:** ✓ atende.

#### L1 — choke de modo comum 2 × 10 mH, 1,2 A

- **Função e necessidade:** bloqueia a corrente de modo comum (que volta pelo terra através das capacitâncias do transformador e do dissipador); a dispersão faz o filtro diferencial.
- **Cálculo:**
  - f<sub>CM</sub> = 33,9 kHz ; atenuação de modo comum em 150 kHz ≈ 26 dB
  - I<sub>rms</sub> = 0,896 A ≤ 1,2 A ; perda = 2·R<sub>dc</sub>·I² = 2·0,195·0,896² = 0,31 W
- **Critério e referência:** corrente nominal do choke ≥ corrente eficaz de entrada [27]
- **Situação:** ✓ atende. Pinagem: enrolamentos 1–2 e 3–4, pontos em 1 e 3 (confere com o footprint).

#### CX2 — 100 nF X2 305 V~

- **Função e necessidade:** segundo capacitor diferencial, depois do choke: fecha perto da ponte o laço de corrente pulsada e completa o filtro π.
- **Cálculo:**
  - V<sub>R</sub> = 305 V~ ≥ 264 V~
- **Critério e referência:** [20]
- **Situação:** ✓ atende.

#### R1, R2 — 2 × 470 kΩ em série

- **Função e necessidade:** descarregam CX1 e CX2 quando a fonte é desligada, para o pino do plugue não dar choque. Necessários (norma).
- **Cálculo:**
  - τ = (R1 + R2)·(CX1 + CX2) = 940 kΩ·320 nF = 0,301 s
  - t até 60 V = τ·ln(V<sub>pk</sub>/60) = 0,301·ln(373/60) = **0,55 s** ≤ 2 s
  - Tensão em cada resistor = V<sub>pk</sub>/2 = 187 V ≤ 250 V (MFR-25) ; P = V<sub>ac</sub>²/R = 264²/940 k = 74 mW
- **Critério e referência:** descarga a ≤ 60 V em 2 s [32]; tensão de trabalho do resistor [34]
- **Situação:** ✓ atende.

#### CY1 — 2,2 nF Y1 (±10 %)

- **Função e necessidade:** devolve ao primário, pelo caminho mais curto, a corrente de modo comum que atravessa a capacitância entre enrolamentos do T1; sem ele essa corrente volta pela saída e pelo terra e o ruído de modo comum sobe. Classe Y1 porque liga primário e secundário (isolação reforçada).
- **Cálculo:**
  - Corrente de fuga = 2π·f·C<sub>máx</sub>·V = 2π·60·2,42 nF·264 V = **0,241 mA** ≤ 0,5 mA (ES1 da IEC 62368-1) ; atende também o limite antigo de 0,25 mA da IEC 60950-1 porque a tolerância é ±10 % (com ±20 % daria 0,263 mA)
- **Critério e referência:** corrente de toque de equipamento sem aterramento [32]; capacitor Y1 [21]
- **Situação:** ✓ atende.

## 3. Retificador e barramento (BR1, C1)

Converte a rede em tensão contínua (104–370 V) para o flyback. Sem C1 o barramento cairia a zero a cada semiciclo e a saída não se manteria.

#### BR1 — ponte GBU4J (4 A / 600 V)

- **Função e necessidade:** retificação de onda completa. Necessária.
- **Cálculo:**
  - V<sub>RRM</sub> ≥ V<sub>pk</sub>/0,8 = 373/0,8 = 467 V → **600 V** (62 % do nominal)
  - I<sub>med</sub> por diodo = 0,190 A ; I<sub>pk</sub> = 2,72 A ; pico de ligação 31,1 A ≤ I<sub>FSM</sub> = 150 A
  - P = 4·(V<sub>0</sub>·I<sub>med</sub> + r<sub>d</sub>·I<sub>rms</sub>²) = 0,67 W → T<sub>j</sub> = T<sub>a</sub> + P·R<sub>θJA</sub> = 40 + 0,67·22 = **55 °C** (sem dissipador)
- **Critério e referência:** pré-escolha pela tensão de bloqueio [1] com tensão ≤ 80 % (critério do projeto); I<sub>FSM</sub> acima do pico de ligação [14]
- **Situação:** ✓ atende.

#### C1 — 150 µF / 400 V, 105 °C (Nichicon UCY)

- **Função e necessidade:** reservatório do barramento: mantém a tensão entre os picos da rede. Necessário.
- **Cálculo:**
  - C ≥ P<sub>in</sub>/[f<sub>rede</sub>·(V<sub>pk</sub>² − V<sub>mín</sub>²)] = 43,9/[50·(125,3² − 94,6²)] = **130 µF** → 150 µF (4,2 µF/W; a AN-4137 sugere 2–3 µF/W em entrada universal) [30]
  - Tensão: V<sub>pk</sub> = 373 V ≤ 400 V (93 % do nominal; operação contínua até V<sub>R</sub>, Aula 03, slide 43)
  - vida (Aula 03, slide 39): com I/I<sub>R</sub> = 0,86 e T<sub>A</sub> = 40 °C o ponto fica abaixo da curva de 200 000 h (L<sub>0</sub> do UCY = 12000 h a 105 °C)
  - Corrente eficaz: da rede I<sub>LF</sub> = 0,81 A ; do chaveamento I<sub>HF</sub> = √(I<sub>p,rms</sub>² − I<sub>p,med</sub>²) = √(0,773² − 0,422²) = 0,65 A
  - Equivalente em 120 Hz: I<sub>eq</sub> = √(I<sub>LF</sub>² + (I<sub>HF</sub>/k<sub>f</sub>)²) = √(0,81² + (0,65/1,80)²) = **0,89 A** ≤ I<sub>R</sub> = 1,03 A
- **Critério e referência:** capacitância pelo vale adotado no projeto do T1; tensão nominal ≥ pico; corrente eficaz ≤ nominal com o multiplicador de frequência [1][22]
- **Situação:** ✓ atende. 86 % da corrente nominal.

## 4. Partida e alimentação do UC3845 (R3, R4, C5, C6, D4, R13, enrolamento auxiliar)

Na ligação o UC3845 é alimentado pelo barramento através de R3 + R4, que carregam C5 até o limiar de partida (UVLO). Depois o enrolamento auxiliar do T1, retificado por D4, assume o VCC. É o arranjo do circuito de referência da TI reproduzido na Aula 07 [7][4].

#### R3, R4 — 2 × 82 kΩ / 1 W em série (164 kΩ)

- **Função e necessidade:** fornecem a corrente de partida ao C5 antes de o auxiliar existir. Sem eles o CI nunca liga. Dois em série dividem a tensão (373 V) e a potência.
- **Cálculo:**
  - R<sub>start</sub> ≤ (V<sub>bulk,mín</sub> − V<sub>on,máx</sub>)/I<sub>start,máx</sub> = (125,3 − 9,0)/0,5 mA = **233 kΩ** → 164 kΩ
  - Corrente a 90 V~: I = (125,3 − 8,4)/164 k = 0,71 mA > 0,5 mA
  - Tempo de partida a 90 V~: t = C5·V<sub>on</sub>/(I − I<sub>start</sub>) = 220 µ·8,4/(0,71 − 0,3) m = 4,5 s (típ.) a 8,7 s (I<sub>start</sub> máx.) ; simulado 7,3 s
  - Potência a 264 V~: P = (V<sub>pk</sub> − V<sub>CC</sub>)²/R = (373 − 16)²/164 k = 0,78 W → 0,39 W por resistor (39 % de 1 W) ; tensão por resistor 187 V ≤ 350 V
- **Critério e referência:** I<sub>start,máx</sub> = 0,5 mA e V<sub>on</sub> = 8,4 V (9,0 V máx.) da versão B [9][8]; equação do resistor de partida [7]; PR01 [34]
- **Situação:** ✓ atende. Exige o UC3845**B** (I<sub>start</sub> ≤ 0,5 mA); partida lenta em 90 V~ é aceitável para o protótipo.

#### C5 — 220 µF / 35 V eletrolítico

- **Função e necessidade:** segura o VCC desde o liga do CI até o auxiliar assumir (o CI passa a consumir I<sub>CC</sub> + Q<sub>g</sub>·f<sub>s</sub> e o R<sub>start</sub> não dá conta). Também define o período do hiccup em curto. Necessário.
- **Cálculo:**
  - Sustentação sem o auxiliar: t = C5·(V<sub>on</sub> − V<sub>off</sub>)/(I<sub>CC</sub> + Q<sub>g</sub>·f<sub>s</sub>) = 220 µ·(8,4 − 7,6)/(17 m + 17 n·65,0 k) = **9,7 ms**
  - Simulação da partida a 90 V~ com carga plena: o VCC cai de 8,4 V a 8,31 V antes do auxiliar assumir (queda de 90 mV, 1,1 ms de consumo): sobra 0,71 V até o UVLO
  - Tensão: VCC ≤ 16,4 V em regime → 35 V (47 %)
- **Critério e referência:** capacitor de VCC dimensionado pela queda admissível entre V<sub>on</sub> e V<sub>off</sub> [7]; tensão ≤ 80 % (critério do projeto)
- **Situação:** ✓ atende. Atende com folga; um valor menor (47–100 µF) partiria mais rápido, mas foi mantido pela margem no ensaio (ver avaliação de simplificações).

#### C6 — 100 nF X7R junto aos pinos 7 e 5

- **Função e necessidade:** desacoplamento de alta frequência do VCC: fornece os picos de 1 A do driver de gate, que o eletrolítico (indutância e RSE) não entrega. Necessário.
- **Cálculo:**
  - ΔV no VCC por pulso de gate sem C6: Q<sub>g</sub>/C = 17 nC/100 nF = 0,17 V (com C6) ; o eletrolítico sozinho tem ~10–20 nH de laço
- **Critério e referência:** capacitor cerâmico de 0,1 µF junto ao CI recomendado pelo fabricante [7][9]
- **Situação:** ✓ atende.

#### D4 — UF4004 (400 V, ultrarrápido)

- **Função e necessidade:** retifica o enrolamento auxiliar (conduz junto com o secundário, durante a desmagnetização). Necessário.
- **Cálculo:**
  - V<sub>R</sub> = V<sub>bulk,máx</sub>·N<sub>aux</sub>/N<sub>p</sub> + V<sub>CC</sub> = 370·7/30 + 16,4 = **103 V** → 400 V (26 %)
  - t<sub>rr</sub> = 50 ns ≪ T<sub>s</sub> = 15,4 µs (diodo de 50/60 Hz, como o 1N4004, não serve)
- **Critério e referência:** tensão ≤ 80 % (critério do projeto); recuperação rápida [15]
- **Situação:** ✓ atende.

#### R13 — 47 Ω

- **Função e necessidade:** limita o pico de dispersão que o auxiliar entrega ao C5. Com a saída em curto o auxiliar cai a ~1 V e, sem o pico, não sustenta o VCC: o CI desliga por UVLO e entra em hiccup. Sem R13 o pico de dispersão poderia manter o VCC e o curto ficaria permanente. Necessário.
- **Cálculo:**
  - VCC ≈ V<sub>aux</sub> − V<sub>D4</sub> − I<sub>CC</sub>·R13/D<sub>2</sub> = 17,8 − 0,9 − I<sub>CC</sub>·47/D<sub>2</sub>
  - 100 % de carga: 15,6 V (I<sub>CC</sub> típ.) / 15,2 V (máx.); 50 % de carga: 15,1 V (I<sub>CC</sub> típ.) / 14,5 V (máx.); 20 % de carga: 14,1 V (I<sub>CC</sub> típ.) / 13,2 V (máx.); 10 % de carga: 13,0 V (I<sub>CC</sub> típ.) / 11,6 V (máx.); 5 % de carga: 11,4 V (I<sub>CC</sub> típ.) / 9,4 V (máx.)
  - Simulado: 12,9 V (264 V~, 5 %) e 11,5 V (90 V~, 5 %, I<sub>CC</sub> = 17 mA) > V<sub>off</sub> + 1 V ; curto: hiccup confirmado (03_Simulacao, casos curto_*)
- **Critério e referência:** VCC > UVLO + 1 V em carga leve e hiccup no curto [7][37]
- **Situação:** ✓ atende.

#### T1 (auxiliar) — N<sub>aux</sub> = 7 espiras

- **Função e necessidade:** gera o VCC em regime a partir da tensão de saída refletida.
- **Cálculo:**
  - V<sub>aux</sub> = (V<sub>o</sub> + V<sub>F</sub>)·N<sub>aux</sub>/N<sub>s</sub> = (12 + 0,7)·7/5 = **17,8 V**
  - 7,6 V + 1 V < VCC < 30 V (máx. do CI) e < V<sub>GS,máx</sub> = 25 V do Q1 (a saída do CI é o próprio VCC)
- **Critério e referência:** [9][12]
- **Situação:** ✓ atende.

## 5. Controlador, oscilador e referência (U1, R12, C4, C7)

R12 (R<sub>T</sub>) e C4 (C<sub>T</sub>) fixam a frequência do oscilador; no UC3845 um flip-flop interno divide por 2 (f<sub>s</sub> = f<sub>osc</sub>/2) e limita a razão cíclica a < 50 %. C7 estabiliza a referência de 5 V [7][9].

#### U1 — UC3845BN (DIP-8), controlador PWM modo corrente

- **Função e necessidade:** gera o PWM, lê a corrente do primário (CS), recebe o erro pelo COMP e aciona o gate do Q1. Necessário: o enunciado exige um dos CIs UC3845, FAN7554, UCC28712 ou NCP12400 [6].
- **Cálculo:**
  - Por que o UC3845 e não o UC3842/43/44: UVLO de 8,4 V liga / 7,6 V desliga (o 3842/3844 usa 16/10 V), compatível com a partida por resistor e com o auxiliar de ≈ 17,8 V
  - Razão cíclica limitada a < 50 % pelo flip-flop interno (3844/3845): D do projeto = 43,7 % no pior caso, o que garante a desmagnetização do T1 a cada ciclo
  - Alimentação: V<sub>CC</sub> simulado em regime = 16,4 V ≤ 30 V (máximo absoluto)
  - Driver: I<sub>pk</sub> ≈ V<sub>CC</sub>/(R<sub>7</sub> + R<sub>saída</sub>) = 16,4/(10 + 20) = 0,55 A ≤ 1,0 A
  - Potência do gate: P = Q<sub>g</sub>·V<sub>CC</sub>·f<sub>s</sub> = 17 n·16,4·65,0 k = 18 mW
  - Consumo: P ≈ V<sub>CC</sub>·I<sub>CC</sub> + P<sub>gate</sub> = 16,4·12 m + 18 m = 214 mW (DIP-8 sem dissipador)
  - Versão B: corrente de partida ≤ 0,5 mA, o que permite R3 + R4 = 164 kΩ (bloco 4)
- **Critério e referência:** datasheets [7][9][8]; Aula 07 (controle por corrente de pico) [4]
- **Situação:** ✓ atende. Componente pedido no enunciado; os blocos 4 a 7 e 12 dimensionam o que fica em volta dele.

#### R12, C4 — 6,04 kΩ 1 % e 2,2 nF C0G

- **Função e necessidade:** definem f<sub>s</sub>. Necessários (sem eles o CI não oscila).
- **Cálculo:**
  - f<sub>osc</sub> = 1,72/(R<sub>T</sub>·C<sub>T</sub>) = 1,72/(6,04 k·2,2 n) = 129,4 kHz → f<sub>s</sub> = f<sub>osc</sub>/2 = **64,7 kHz** (simulado 64,7 kHz)
  - R<sub>T</sub> = 6,04 kΩ ≥ 5 kΩ (validade da fórmula)
  - Tempo morto: t<sub>d</sub> = C<sub>T</sub>·ΔV/I<sub>dis</sub> = 2,2 n·1,6/8,3 m = 424 ns → D<sub>máx</sub> = 0,5·(1 − t<sub>d</sub>·f<sub>osc</sub>) = **47,3 %** ≥ D do projeto (43,7 % no vale de 90 V~)
  - C0G porque a capacitância não varia com tensão e temperatura (X7R deslocaria a frequência)
- **Critério e referência:** equação do oscilador [7]; descarga e D<sub>máx</sub> [9]
- **Situação:** ✓ atende.

#### C7 — 1 µF X7R no VREF

- **Função e necessidade:** estabiliza a referência de 5 V (que alimenta o pull-up do COMP e o oscilador) e absorve o ruído de comutação. Necessário (o fabricante exige).
- **Cálculo:**
  - C ≥ 0,1 µF recomendado; 1 µF como no circuito de referência da TI ; carga no VREF: R14 + oscilador ≈ 5,3 mA (R14 = 1,5 kΩ) ≤ 20 mA
- **Critério e referência:** [7][9]
- **Situação:** ✓ atende.

## 6. Chave e acionamento (Q1, HS1, R7, D3, R8)

O UC3845 aciona o MOSFET diretamente pela saída totem-pole (±1 A), sem driver externo: fonte do MOSFET e terra do CI estão na mesma referência (circuito de comando básico não isolado da Aula 05 [3]).

#### Q1 — STF13N65M2 (650 V, 0,43 Ω, TO-220FP)

- **Função e necessidade:** interruptor do flyback. Necessário.
- **Cálculo:**
  - V<sub>DS,máx</sub> calculado = V<sub>bulk,máx</sub> + V<sub>grampo</sub> = 523 V (80 % de 650 V) ; simulado 478 V (74 %)
  - I<sub>p</sub> = 2,12 A ; I<sub>p,rms</sub> = 0,773 A ≪ I<sub>D</sub> = 10 A
  - P = P<sub>cond</sub> + P<sub>on</sub> + P<sub>off</sub> = 0,15 + 0,12 + 0,85 = 1,14 W (264 V~)
- **Critério e referência:** ≤ 80 % da tensão em regime (critério do projeto; pré-escolha da Aula 03 [1]); dados [12]
- **Situação:** ✓ atende.

#### HS1 — dissipador Fischer FK 224 SA 220

- **Função e necessidade:** sem dissipador T<sub>j</sub> = T<sub>a</sub> + P·R<sub>θJA</sub> = 40 + 1,14·62,5 = 111 °C, abaixo do limite de 0,8·T<sub>j,máx</sub> = 120 °C da Aula 02 (slide 71), mas com folga de só 9 °C, que depende do t<sub>f</sub> estimado; com T<sub>a</sub> = 50 °C (gabinete) passaria do limite. Mantido por margem.
- **Cálculo:**
  - T<sub>j</sub> = T<sub>a</sub> + P·(R<sub>θJC</sub> + R<sub>θCS</sub> + R<sub>θSA</sub>) = 40 + 1,14·(5,0 + 1,0 + 18) = **67 °C**
- **Critério e referência:** Aula 02 (cálculo térmico) e R<sub>θSA</sub> do FK 224 [25]
- **Situação:** ⚠ ajustar. A temperatura atende, mas o catálogo da Fischer (pág. C 11) mostra o FK 224 como dissipador de encaixe em chapa, preso por lingueta de mola, sem furo M3 desenhado, e com variantes “220 1” e “220 2” (o PN da BOM está sem o sufixo). Conferir na peça comprada se ela prende o TO-220FP (mais grosso que o TO-220) e onde ficam as patas de solda antes de fabricar a placa.

#### R7 — 10 Ω

- **Função e necessidade:** limita o pico de corrente do driver e amortece a oscilação do laço de gate (indutância do laço + C<sub>iss</sub>). Sem ele o pico passaria de 1 A e o gate oscilaria. Necessário.
- **Cálculo:**
  - I<sub>g,pk</sub> = (V<sub>OH</sub>)/(R7 + R<sub>g,int</sub>) = 14,9/(10 + 6,5) = **0,90 A** ≤ 1,0 A (saída do UC3845)
  - t<sub>on</sub> ≈ Q<sub>g</sub>·(R7 + R<sub>g,int</sub>)/V<sub>OH</sub> = 17 n·16,5/14,9 = 19 ns ≪ t<sub>on,mín</sub> = 555 ns
- **Critério e referência:** 10 Ω no circuito de referência [7]; Rg de ligar na Aula 05 [3]
- **Situação:** ✓ atende.

#### D3 — 1N4148 em antiparalelo com R7

- **Função e necessidade:** desvia R7 no desligamento (desliga mais rápido que liga, como os Rg1/Rg2 independentes da Aula 05): reduz a perda de desligamento, que é a maior do Q1. Não é obrigatório (o circuito funciona sem ele), mas reduz P<sub>off</sub>.
- **Cálculo:**
  - t<sub>f</sub> efetivo com D3 = 24 ns ; P<sub>off</sub> = 0,85 W (sem D3 o caminho de descarga incluiria os 10 Ω e P<sub>off</sub> subiria ~40 %)
  - Pulso de descarga: I<sub>pk</sub> ≈ (V<sub>GS</sub> − V<sub>F</sub>)/(R<sub>sink</sub> + R<sub>g,int</sub>) = (14,9 − 0,7)/(10 + 6,5) = 0,86 A por ~20 ns (0,13 % do período) ; acima do pico repetitivo de 400 mA do datasheet, mas abaixo do I<sub>FSM</sub>(1 µs) = 4 A, com corrente média de ~1,1 mA
- **Critério e referência:** [3][16]
- **Situação:** ✓ atende. Uso comum em drivers de gate; se quiser margem formal no pico repetitivo, trocar por um Schottky de 1 A (1N5819, DO-41: exige footprint de 10 mm).

#### R8 — 10 kΩ gate–fonte

- **Função e necessidade:** mantém o gate descarregado quando o UC3845 está desligado (partida, UVLO): sem ele o gate flutuaria e o dv/dt do dreno (via C<sub>gd</sub>) poderia ligar o Q1. Necessário por segurança.
- **Cálculo:**
  - P = V<sub>GS</sub>²·D/R = 14,9²·0,44/10 k = 10 mW
- **Critério e referência:** R<sub>bleeder</sub> = 10 kΩ no circuito de referência [7]; resistor gate–fonte da Aula 05 [3]
- **Situação:** ✓ atende.

## 7. Sensor de corrente (R9, R10, R11, C3)

No modo corrente o UC3845 desliga o MOSFET quando a tensão no resistor de fonte atinge o nível pedido pelo COMP (máx. 1 V): R9 ∥ R10 medem a corrente do primário e R11/C3 filtram o pico de ligação.

#### R9, R10 — 2 × 0,68 Ω / 1 W em paralelo (0,34 Ω)

- **Função e necessidade:** convertem a corrente do primário em tensão para o pino CS e definem o limite de corrente (proteção de sobrecarga). Necessários.
- **Cálculo:**
  - R<sub>s</sub> = V<sub>cs,mín</sub>/(1,25·I<sub>p</sub>) = 0,9/(1,25·2,12) = 0,339 Ω → **0,34 Ω**
  - Limite: I<sub>lim</sub> = V<sub>cs</sub>/R<sub>s</sub> = 0,9–1,1/0,34 = 2,65–3,24 A (+ atraso: até 3,73 A) ≥ I<sub>p</sub> = 2,12 A
  - P = I<sub>p,rms</sub>²·R<sub>s</sub> = 0,773²·0,34 = 0,20 W → 0,10 W por resistor (1 W)
  - Simulado (220 V~): V<sub>cs,pk</sub> = 0,66 V < 0,9 V
- **Critério e referência:** R<sub>s</sub> = V<sub>cs</sub>/I<sub>pk</sub> [7]; limiar 0,9–1,1 V [9][8]
- **Situação:** ✓ atende.

#### R11, C3 — 1 kΩ e 100 pF C0G

- **Função e necessidade:** filtro RC do pino CS: o UC3845 não tem apagamento de borda e o pico de ligação (descarga de C<sub>oss</sub> e das capacitâncias do T1) desligaria o MOSFET logo no início. Necessário.
- **Cálculo:**
  - τ = R11·C3 = 1 k·100 p = **100 ns** ; ≥ duração do pico (~50–100 ns) e ≤ t<sub>on,mín</sub>/2 = 277 ns
  - Atraso extra no limite: ΔI = (V<sub>bulk</sub>/L<sub>p</sub>)·τ = (370/299 µ)·100 n = 0,12 A (incluído na faixa do limite)
- **Critério e referência:** filtro RC no CS recomendado pelo fabricante [7][9]
- **Situação:** ✓ atende. Ajuste fino na bancada (TP8).

## 8. Grampeamento RCD (D2, R5, R6, C2)

Quando o Q1 desliga, a energia da indutância de dispersão do T1 não passa ao secundário e geraria um pico destrutivo no dreno. O grampo RCD a recolhe em C2 e a dissipa em R5 ∥ R6. Exigido pelo enunciado [6] e apresentado na Aula 07 [4]; equações da AN-4147 [29].

#### R5, R6 — 2 × 18 kΩ / 3 W em paralelo (9 kΩ)

- **Função e necessidade:** dissipam a energia da dispersão. Sem o grampo o pico passaria de 856 V (simulado sem snubber, 264 V~) e destruiria o Q1. Necessários.
- **Cálculo:**
  - V<sub>c</sub> = 1,8·V<sub>r</sub> = 1,8·76,2 = 137 V
  - P = ½·L<sub>lk</sub>·I<sub>p</sub>²·f<sub>s</sub>·V<sub>c</sub>/(V<sub>c</sub> − V<sub>r</sub>) = ½·6,0 µ·2,12²·65,0 k·137/(137 − 76,2) = **1,98 W** (L<sub>lk</sub> = 2 %)
  - R = V<sub>c</sub>²/P = 137²/1,98 = **9,5 kΩ** → 9 kΩ (2 × 18 kΩ)
  - Por resistor: 1,01 W (L<sub>lk</sub> 2 %) a 1,31 W (3 %) em regime; 3,02 W no pior caso de sobrecarga no limite de corrente → 3 W
- **Critério e referência:** [29][4]
- **Situação:** ✓ atende. No pior caso de sobrecarga contínua cada resistor chega a 101 % de 3 W (montar afastado da placa).

#### C2 — 22 nF / 630 V polipropileno

- **Função e necessidade:** absorve a energia de cada pulso com pouca variação de tensão. Necessário.
- **Cálculo:**
  - C ≥ 1/(ΔV<sub>c</sub>/V<sub>c</sub>·R·f<sub>s</sub>) = 1/(0,1·9 k·65,0 k) = **17 nF** → 22 nF (ondulação de 8 %)
  - Tensão: V<sub>c</sub> ≤ 153 V ≪ 630 V ; polipropileno pela corrente de pulso (Aula 03)
- **Critério e referência:** [29][1]
- **Situação:** ✓ atende.

#### D2 — UF4007 (1000 V, 75 ns)

- **Função e necessidade:** conduz só durante o pico de dispersão. Necessário.
- **Cálculo:**
  - V<sub>R</sub> = V<sub>bulk,máx</sub> + V<sub>c</sub> = 370 + 153 = **523 V** (52 % de 1000 V)
  - I<sub>pk</sub> = I<sub>p</sub> = 2,12 A por ~200 ns ; recuperação rápida (t<sub>rr</sub> = 75 ns) para não devolver carga ao dreno
- **Critério e referência:** [15][1]
- **Situação:** ✓ atende.

## 9. Transformador T1 (E-30/15/14, 30/5/7 espiras)

Armazena energia durante t<sub>on</sub> e a entrega ao secundário em t<sub>off</sub>, com isolação reforçada entre primário e secundário. Projeto pelo método da Aula 04C [2]; dados do núcleo [28].

#### T1 — Lp = 299 µH, Np/Ns/Naux = 30/5/7, entreferro 0,46 mm

- **Função e necessidade:** elemento magnético do flyback. Necessário.
- **Cálculo:**
  - A<sub>e</sub>A<sub>w</sub> ≥ 1,1·P<sub>o</sub>·10⁴/(k<sub>w</sub>·k<sub>p</sub>·J·f<sub>s</sub>·B) = 0,627 cm⁴ ≤ 1,04 cm⁴ (E-30/15/14)
  - n = N<sub>p</sub>/N<sub>s</sub> = 30/5 = 6,0 → V<sub>r</sub> = n·(V<sub>o</sub> + V<sub>F</sub>) = 76,2 V
  - L<sub>p</sub> = V<sub>bulk,mín</sub>·D<sub>máx</sub>/(I<sub>p</sub>·f<sub>s</sub>) = 289,9 µH → 299 µH ; l<sub>g</sub> = µ<sub>0</sub>·N<sub>p</sub>²·A<sub>e</sub>/L<sub>p</sub> = 0,46 mm
  - B<sub>pk</sub> = L<sub>p</sub>·I<sub>p</sub>/(N<sub>p</sub>·A<sub>e</sub>) = 0,174 T ; no limite de corrente 0,31 T (A<sub>e</sub>) / 0,38 T (A<sub>mín</sub>) < 0,39 T. A Thornton publica a curva B×H do IP12R só a 23 °C (≈ 0,50 T) e a 80 °C (≈ 0,415 T a 10 Oe); os 0,39 T a 100 °C são extrapolação (o núcleo opera a ~59 °C)
  - MCD no vale de 90 V~: D + D<sub>2</sub> = 0,979 < 1 ; K<sub>ocup</sub> = 0,31 ; ΔT = 19 °C ; fios 23 AWG (≤ 2Δ = 0,59 mm)
- **Critério e referência:** [2][28]
- **Situação:** ✓ atende. Medir L<sub>p</sub> e ajustar o entreferro na montagem; o carretel do catálogo Thornton (CE-30/15/14) não tem pinos: medir o carretel comprado antes de fabricar a placa.

## 10. Retificador de saída (D1, HS2, R15, C9)

D1 conduz a corrente do secundário durante a desmagnetização; R15–C9 amortecem a oscilação da dispersão com a capacitância do diodo quando ele bloqueia.

#### D1 — STPS20150CT (Schottky 2 × 10 A, 150 V)

- **Função e necessidade:** retificador do secundário. Schottky porque não tem recuperação reversa (Aula 02) e tem V<sub>F</sub> baixo. Necessário.
- **Cálculo:**
  - V<sub>R</sub> = V<sub>bulk,máx</sub>/n + V<sub>o</sub> = 370/6 + 12 = 73,6 V ; simulado com a oscilação: 87 V → **58 % de 150 V**
  - I<sub>F,med</sub> = 3 A ; I<sub>s,rms</sub> = 5,42 A ; I<sub>s,pk</sub> = 12,7 A ≤ 20 A (2 × 10 A)
  - P = V<sub>TO</sub>·I<sub>F</sub> + r<sub>d</sub>·I<sub>rms</sub>² = 0,64·3 + 0,0055·5,42² = **2,08 W**
- **Critério e referência:** tensão ≤ 80 % (critério do projeto); modelo de perdas do fabricante [13]
- **Situação:** ✓ atende.

#### HS2 — dissipador FK 224 com mica (aba = +12 V)

- **Função e necessidade:** sem dissipador T<sub>j</sub> = 40 + 2,08·60 = 165 °C. Necessário.
- **Cálculo:**
  - T<sub>j</sub> = 40 + 2,08·(1,3 + 1,5 + 18) = **83 °C** ≤ 0,8·175 = 140 °C (Aula 02, slide 71)
- **Critério e referência:** [13][25]
- **Situação:** ✓ atende. Mesma ressalva de fixação do FK 224 (ver HS1); a aba do D1 é o catodo: mica e bucha.

#### R15, C9 — 15 Ω / 2 W e 2,2 nF / 250 V PP

- **Função e necessidade:** amortecem a oscilação (~14 MHz) entre a dispersão refletida e a capacitância do diodo. Sem eles o pico reverso no D1 sobe e a EMI irradiada aumenta. Recomendados.
- **Cálculo:**
  - Projeto original: C<sub>j</sub> ≈ 800 pF (2 × 400 pF, medido a baixa tensão) → R = √(L<sub>lk,s</sub>/C<sub>j</sub>) = √(166 n/800 p) = 14 Ω → 15 Ω ; C ≈ 3·C<sub>j</sub> → 2,2 nF
  - Com a curva do datasheet, C<sub>j</sub> a ~75 V ≈ 2 × 70 pF = 140 pF (mais a capacitância do enrolamento): o R ótimo seria √(166 n/140 p) ≈ 34 Ω. O RC adotado é mais capacitivo que o necessário (perde mais), mas amortece: o pico simulado no D1 fica 14 V acima do valor sem oscilação
  - P<sub>R</sub> ≈ C·V<sub>D,rev</sub>²·f<sub>s</sub> = 2,2 n·73,6²·65 k = 0,77 W em 264 V~ (simulado: 0,59 W) ≤ 2 W. Entra no orçamento de perdas
  - V<sub>C9</sub> ≤ 87 V ≤ 250 V
- **Critério e referência:** [31][30]
- **Situação:** ✓ atende.

## 11. Filtro de saída (C10–C12, L2, C13, J2)

O banco C10–C12 absorve a corrente pulsada do secundário; o pós-filtro L2–C13 tira os picos de comutação que a RSE do banco deixa passar. Critérios da Aula 03 [1].

#### C10, C11, C12 — 3 × 1000 µF / 25 V Rubycon ZLH

- **Função e necessidade:** filtro principal: sem eles a saída seria pulsada. Necessários; três em paralelo pela corrente eficaz e pela RSE.
- **Cálculo:**
  - C ≥ I<sub>o</sub>·(1 − D<sub>2</sub>)·T<sub>s</sub>/ΔV = 422 µF ≤ 3000 µF
  - RSE ≤ ΔV/I<sub>s,pk</sub> → 5,5 mΩ ; banco: 18/3 = 6,0 mΩ → ΔV<sub>1</sub> = 88 mV
  - I<sub>C,rms</sub> = 4,51 A ≤ 3·2,25 = 6,75 A (67 %)
  - Tensão 25 V ≥ 2·V<sub>o</sub> ; vida (Aula 03, slide 39): com I/I<sub>R</sub> = 0,67 e T<sub>A</sub> = 40 °C o ponto fica abaixo da curva de 200 000 h (L<sub>0</sub> do ZLH = 10000 h a 105 °C)
- **Critério e referência:** [1][23]
- **Situação:** ✓ atende.

#### L2, C13 — 3,3 µH (RLB0914) e 470 µF / 25 V (ZLH)

- **Função e necessidade:** pós-filtro LC. Pela conta de RSE o banco sozinho dá 88 mV, já abaixo da meta de 120 mV; o LC reduz para 2,6 mV e corta os picos de comutação (que a conta não mostra). Opcional: placa prevê montar ou jumpear (avaliação de simplificações).
- **Cálculo:**
  - f<sub>c</sub> = 1/(2π·√(L·C)) = 1/(2π·√(3,3 µ·470 µ)) = **4,04 kHz** ≤ f<sub>s</sub>/10 ; atenuação em 65 kHz = -30 dB
  - L2: I<sub>rms</sub> = 3 A ≤ 3,6 A ; I<sub>sat</sub> = 11,3 A ; P = I²·DCR = 3²·27 m = 0,24 W
- **Critério e referência:** [1][26][23]
- **Situação:** ✓ atende. Medir o ripple com e sem L2/C13 na bancada.

#### J2 — borne MKDS 1,5/2-5,08

- **Função e necessidade:** conexão da carga.
- **Cálculo:**
  - I = 3 A ≤ 17,5 A
- **Critério e referência:** [35]
- **Situação:** ✓ atende.

## 12. Realimentação isolada (U2, R16, R17, R18, C14, R19, R20, U3, R14, C8)

O TL431 compara a saída dividida com 2,495 V e controla a corrente do LED do opto; o transistor do opto puxa o pino COMP do UC3845 para baixo contra o pull-up R14. O pino VFB está aterrado: o amplificador de erro interno fica saturado em nível alto e fornece corrente ao COMP, que o opto também precisa absorver [9]. Exigido pelo enunciado (malha fechada) [6].

#### R16, R17 — 9,53 kΩ e 2,49 kΩ (1 %)

- **Função e necessidade:** divisor que define V<sub>o</sub>. Necessários.
- **Cálculo:**
  - V<sub>o</sub> = V<sub>ref</sub>·(1 + R16/R17) + I<sub>ref</sub>·R16 = 2,495·(1 + 9,53/2,49) + 2 µ·9,53 k = **12,063 V** (simulado 12,05 V)
  - Faixa com V<sub>ref</sub> 2,470–2,520 V e resistores 1 %: 11,74–12,36 V
  - Corrente do divisor 1,00 mA ≫ I<sub>ref</sub> = 4 µA ; os mesmos valores do circuito de referência da TI (9,53 k / 2,49 k)
- **Critério e referência:** [10][7]
- **Situação:** ✓ atende.

#### R19, R14, C8 — 866 Ω, 1,5 kΩ, 3,3 nF (corrigidos)

- **Função e necessidade:** R19 define a corrente do LED (e o ganho do opto, CTR·R14/R19); R14 é o pull-up do COMP a partir do VREF; C8 com R14 faz o polo de alta frequência e filtra o ruído no COMP. Necessários.
- **Cálculo:**
  - Com VFB aterrado o amplificador de erro do UC3845 fica saturado em nível alto e **fornece** corrente ao COMP: −0,5 mA mín., −1,0 mA típ. (onsemi/ST), sem máximo no datasheet. O fototransistor tem que absorver essa corrente mais a do pull-up para baixar o COMP até 1,4 V (carga mínima)
  - CTR efetivo mínimo = CTR<sub>mín,rank A</sub>·CTR<sub>rel</sub>(I<sub>F</sub> baixo)·envelhecimento = 0,80·0,83·0,80 = **0,53** (CTR relativo da curva do modelo PC817 calibrado para o rank A: 0,82 a 5 mA e 0,68 a 2 mA; envelhecimento e temperatura: margem adotada)
  - **Valores anteriores** (R14 = 4,7 kΩ, R19 = 2,74 kΩ, C8 = 1 nF): I<sub>C</sub> = (V<sub>REF</sub> − V<sub>COMP</sub>)/R14 + I<sub>AE</sub> = (5,0 − 1,4)/4,7 k + 1,0 m = 1,77 mA → I<sub>LED,nec</sub> = 3,32 mA ; I<sub>LED,disp</sub> = (V<sub>o</sub> − V<sub>KA,mín</sub> − V<sub>F</sub>)/R19 − V<sub>F</sub>/R20 = (12,04 − 2,495 − 1,2)/2,74 k − 1,2/1 k = 1,85 mA → **folga 0,56**: com CTR mínimo a saída sobe até o LED ter corrente suficiente (≈ 16,1 V pela conta)
  - Simulação com modelos dos fabricantes (264 V~, 5 % de carga, opto calibrado no CTR mínimo do rank A): valores anteriores → **V<sub>o</sub> = 12,61 V** (fora de regulação); valores novos → **12,05 V** ; com CTR do rank B (1,9) os dois regulam (12,05 V)
  - **Valores adotados** (R14, R19 e C8 escalados juntos: o ganho do opto CTR·R14/R19 e o polo R14·C8 ficam iguais, então a malha e as margens não mudam): I<sub>C</sub> = (5,0 − 1,4)/1,5 k + 1,0 m = 3,40 mA → I<sub>LED,nec</sub> = 6,40 mA ; I<sub>LED,disp</sub> = (12,04 − 2,495 − 1,2)/866 − 1,2/1 k = 8,44 mA → **folga 1,32**
  - R14/R19 = 1,732 (antes 1,715) ; polo do COMP 1/(2π·R14·C8) = 32,2 kHz (antes 33,9 kHz) ; VREF fornece até 3,3 mA (≤ 20 mA) ; P<sub>R19</sub> = (9,5)²/866 = 105 mW ; I<sub>F</sub> ≤ 8,4 mA ≪ 50 mA
- **Critério e referência:** V<sub>F</sub> e ranks de CTR [11]; corrente de fonte do amplificador de erro e ligação do opto no COMP [9][7]; I<sub>KA</sub> [10]; R<sub>LED,máx</sub> [36]; simulação [37]
- **Situação:** ✓ atende. Corrigido nesta verificação (antes: 4,7 kΩ / 2,74 kΩ / 1 nF).

#### R20 — 1 kΩ em paralelo com o LED

- **Função e necessidade:** garante a corrente mínima de regulação do TL431 mesmo quando o LED quase não conduz (plena carga, CTR alto). Sem ele o TL431 sairia de regulação em plena carga. Necessário.
- **Cálculo:**
  - I<sub>KA</sub> ≥ V<sub>F,mín</sub>/R20 = 1,0/1 k = **1,00 mA** ≥ I<sub>mín,máx</sub> = 0,6 mA e ≥ 1 mA recomendado (+ a corrente do LED)
- **Critério e referência:** R<sub>bias</sub> = V<sub>F</sub>/I<sub>KA,mín</sub>; 1 kΩ no circuito de referência da TI [10][7]
- **Situação:** ✓ atende.

#### R18, C14 — 21,5 kΩ e 270 nF (filme)

- **Função e necessidade:** compensador tipo 2 no TL431: integrador (erro estático nulo) com zero sobre o polo da carga. Necessários para a estabilidade.
- **Cálculo:**
  - f<sub>z</sub> = 1/(2π·R18·C14) = 1/(2π·21,5 k·270 n) = **27,4 Hz** ≈ polo da carga plena (26,5 Hz)
  - Margens (compensador.py): 100 %, CTR 1,0: f<sub>c</sub> 0,81 kHz, MF 88°, MG 13 dB ; 10 %, CTR 1,0: f<sub>c</sub> 0,25 kHz, MF 86°, MG 23 dB ; 100 %, CTR 1,6: f<sub>c</sub> 1,39 kHz, MF 85°, MG 9 dB ; 100 %, CTR 0,5: f<sub>c</sub> 0,39 kHz, MF 90°, MG 19 dB
  - Filme (e não X7R): a capacitância não cai com tensão e temperatura, então f<sub>z</sub> não se desloca
- **Critério e referência:** MF ≥ 45° e MG ≥ 6 dB [10][1]
- **Situação:** ✓ atende.

#### U2 — TL431ACLP (±1 %)

- **Função e necessidade:** referência e amplificador de erro do secundário. Necessário.
- **Cálculo:**
  - V<sub>ref</sub> = 2,470–2,520 V ; V<sub>KA</sub> ≤ V<sub>o</sub> = 12 V ≤ 36 V ; I<sub>KA</sub> ≤ 12,2 mA ≪ 100 mA
- **Critério e referência:** [10]
- **Situação:** ✓ atende.

#### U3 — LTV-817M rank A (CTR 80–160 %, 0,4")

- **Função e necessidade:** isola o sinal de erro entre secundário e primário. Rank A para limitar o ganho (com o rank B, CTR até 2,6, a margem de ganho cai a 5 dB); opção M (terminais de 10,16 mm) para a distância de 6,4 mm entre primário e secundário.
- **Cálculo:**
  - Isolação 5000 V<sub>rms</sub> ; I<sub>F</sub> ≤ 8,4 mA ≪ 50 mA ; V<sub>CEO</sub> = 35 V ≥ 5 V
- **Critério e referência:** [11][33]
- **Situação:** ✓ atende.

## Referências

1. MOIA, J. Aula 03 – Metodologia de projeto de conversores estáticos. IFSC, 2026 (pré-escolha de semicondutores pela tensão e corrente, p. 6 e 12; dimensionamento e vida útil de capacitores, p. 6 e 37–49).
2. MOIA, J. Aula 04C – Projeto de transformadores de alta frequência (flyback). IFSC, 2026.
3. MOIA, J. Aula 05 – Circuitos de comando. IFSC, 2026 (circuito básico não isolado com Rg de ligar/desligar e resistor gate–fonte, p. 11–12).
4. MOIA, J. Aula 07 – Fontes de alimentação chaveadas. IFSC, 2026 (fusível 2–3 × a corrente nominal, p. 18; NTC e varistor, p. 14 e 19; estágio UCx84x, p. 23; grampeamento RCD, p. 36–38).
5. MOIA, J. Aula 08 – Layout de PCI e DFM. IFSC, 2026.
6. IFSC. Enunciado do Projeto Semestral 2026-2, Tema II: proteções contra surtos, filtro de EMI, grampeamento no interruptor e malha fechada da tensão de saída.
7. TEXAS INSTRUMENTS. UCx84x Current-Mode PWM Controllers, SLUS223 (aplicação típica 85–265 V~ → 12 V/4 A e procedimento de projeto).
8. STMICROELECTRONICS. UC2842B/3B/4B/5B – UC3842B/3B/4B/5B High performance current mode PWM controller, datasheet.
9. ONSEMI. UC3844B, UC3845B, UC2844B, UC2845B – High Performance Current Mode Controllers, datasheet.
10. TEXAS INSTRUMENTS. TL431, TL432 Precision Programmable Reference, SLVS543.
11. LITE-ON. LTV-817 series photocoupler, datasheet (ranks de CTR e opção M de 0,4").
12. STMICROELECTRONICS. STF13N65M2 – N-channel 650 V MDmesh M2 Power MOSFET in TO-220FP, datasheet.
13. STMICROELECTRONICS. STPS20150C – 150 V power Schottky rectifier, datasheet.
14. VISHAY. GBU4A … GBU4M Glass passivated single-phase bridge rectifier, doc. 88606.
15. VISHAY. UF4001 … UF4007 Ultrafast plastic rectifier, datasheet.
16. ONSEMI. 1N914/1N4148 small signal diode, datasheet.
17. TDK ELECTRONICS. SIOV metal oxide varistors, leaded, StandarD series (S14K275, B72214S0271K101), datasheet.
18. VISHAY / AMETHERM. NTC thermistors for inrush current limiting SL10 (doc. 24503).
19. LITTELFUSE. TR5 time-lag subminiature fuses (séries 372/382/392) e Fuseology – fuse selection guide (fator de pulso e derating).
20. TDK ELECTRONICS. EMI suppression capacitors MKP B32921/B32922 (X2, 305 V~), datasheet.
21. VISHAY. VY1 series ceramic disc safety capacitors class X1 400 V~ / Y1 500 V~, datasheet.
22. NICHICON. UCY series aluminum electrolytic capacitors, datasheet (UCY2G151MHD).
23. RUBYCON. ZLH series miniature aluminum electrolytic capacitors, datasheet.
24. PANASONIC. Aluminum electrolytic capacitors FR series (EEU-FR1V221), datasheet.
25. FISCHER ELEKTRONIK. FK 224 SA 220 – U-shaped heatsink for TO-220, datasheet.
26. BOURNS. RLB0914 series radial lead power inductors, datasheet.
27. SCHAFFNER (TE). RN series current-compensated chokes (RN214-1.2-02-10M), datasheet.
28. THORNTON. Catálogo de ferrites: núcleo NEE-30/15/14, material IP12R.
29. FAIRCHILD/ONSEMI. AN-4147 – Design guidelines for RCD snubber of flyback converters.
30. FAIRCHILD/ONSEMI. AN-4137 – Design guidelines for off-line flyback converters using FPS.
31. TODD, P. Snubber circuits: theory, design and application. Unitrode/TI, SLUP100.
32. IEC 62368-1: Audio/video, information and communication technology equipment – Safety requirements (descarga de capacitores e corrente de toque).
33. IPC-2221B: Generic standard on printed board design, tabela 6-1.
34. VISHAY. PR01/PR02/PR03 power metal film resistors; TE ROX metal oxide resistors; YAGEO MFR/CFR-25, datasheets.
35. PHOENIX CONTACT. MKDS 1,5/2-5,08 (1715721), datasheet.
36. BASSO, C. The TL431 in the control of switching power supplies. onsemi, TND381/D (R<sub>LED,máx</sub> e ganho CTR·R<sub>pullup</sub>/R<sub>LED</sub>).
37. Simulações deste projeto (03_Simulacao: modelo comportamental e esquemático com modelos dos fabricantes).
