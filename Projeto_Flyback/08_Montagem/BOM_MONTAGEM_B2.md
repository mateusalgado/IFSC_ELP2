# BOM da montagem do protótipo – rev. B5 (14/12/2026)

Peça do projeto (rev. B1) e peça que vai na placa. O esquemático e a placa da rev. B5 já têm estes valores, o C1 de Ø 22 mm e as ilhas de passo alternativo (L1, CX1, CX2, C2).

## Comprar (14)

| Refs | Qtd | Na montagem | Projeto (B1) | Observação |
|---|---|---|---|---|
| F1h | 1 | soquete TR5 | Littelfuse No. 560 (passo 5,08 mm) | Junto com o fusível da versão final. |
| R5,R6 | 2 | 18 kΩ 3 W | 18 kohm 5 % 3 W, corpo 0617 |  |
| HS1 | 1 | FK 224 SA 220 1 | FK 224 SA 220 1 (25 × 8,3 × 25,4 mm) | Espaço na placa: 27,4 × 9,7 mm (perfil U de 25 × 8,3 mm); os vizinhos (R9, R10, R8, D3, R7, D4) ficam fora desse contorno. |
| ISO1 | 0 | mica + bucha TO-220 | mica TO-220 | Só se o 6R190P6 for IPP (aba de metal). |
| T1 | 1 | núcleo NEE-30/15/14 IP12R (2 pc, empilhamento duplo do 30/15/7) + carretel horizontal 12 pinos (6+6, passo 5 mm, fileiras a 23 mm) + 2 presilhas | núcleo NEE-30/15/14 IP12R (2 pc, empilhamento duplo do 30/15/7) + carretel horizontal 12 pinos (6+6, passo 5 mm, fileiras a 23 mm) + 2 presilhas |  |
| T1w | 1 | ~8 m de 23 AWG + 1 m de 28 AWG | ~8 m de 23 AWG + 1 m de 28 AWG |  |
| T1i | 1 | fita poliéster 10 mm + fita de margem 3 mm | fita poliéster 10 mm + fita de margem 3 mm |  |
| HS2 | 1 | FK 224 SA 220 1 | FK 224 SA 220 1 (25 × 8,3 × 25,4 mm) | Mesmo espaço do HS1, entre o T1 e a borda. |
| ISO2 | 1 | mica + bucha TO-220 | mica TO-220 | A aba do D1 é o catodo (+12 V). |
| U1s | 1 | soquete DIP-8 | DIP-8 |  |
| C14 | 1 | 270 nF filme ≥ 63 V (274J) | 0,27 uF 63 V filme MKT, passo 5 mm | Aceita 220 ou 330 nF. |
| TP1-TP11 | 11 | pino de teste ou barra de pinos | Keystone 5000 ou pino de header |  |
| H1-H4 | 4 | espaçador M3 + parafuso | M3 |  |
| PCB | 1 | placa rev. B5 (14/12): imprimir 04_KiCad/imagens/pcb_B1_impressao_A4.pdf; Gerbers em gerbers_B1_face_simples.zip | fonte_flyback_12V3A (gerbers/ B.Cu + furação) | Página 1 do PDF em 100 %, sem espelhar (transferência térmica). Um jumper de fio só (W1, 7,5 mm, na realimentação). |

## Em mãos, falta confirmar (10)

| Refs | Qtd | Na montagem | Projeto (B1) | Observação |
|---|---|---|---|---|
| CX1 | 1 | 0,22 µF X2 275 V~ | 220 nF X2, passo 15 mm | Placa B5: duas ilhas, para passo de 15 mm ou de 22,5 mm. Só conferir se é um dos dois. |
| CX2 | 1 | 68 nF X2 MKP62 | 100 nF X2, passo 10 mm | Placa B5: duas ilhas, para passo de 10 mm ou de 15 mm. 68 nF em vez de 100 nF: filtro diferencial um pouco menor. |
| L1 | 1 | choke 1708V4 (2 × 10 mH), corpo 17 × 19 mm | 2 x 10 mH, 1,2 A a 40 °C, 300 VCA | Placa B5: ilhas largas de 4,0 × 5,1 mm em torno de 10 × 12,5 mm (aceitam 8 a 12 mm entre os enrolamentos e 9,5 a 15,5 mm ao longo deles); furar onde o pino cair. Cada enrolamento fica no sentido de 12,5 mm (do CX1 para o CX2): conferir com o multímetro, ≤ 0,5 Ω por enrolamento. |
| BR1 | 1 | GBU08L | GBU4J | Confirmar tensão ≥ 600 V na folha de dados do fabricante. |
| R3,R4 | 2 | 82 kΩ | 82 kohm 5 % 1 W | Precisam ser de 1 W (corpo ~10 mm). Se forem de 1/4 W: comprar 2 × 82 kΩ 1 W. Placa B5: R3 em pé junto ao +BULK, R4 deitado (passo 12,7 mm) ao lado do C5. |
| C2 | 1 | 33 nF / 1600 V | 22 nF 630 V, passo 15 mm (18 × 5 mm) | Placa B5: duas ilhas, para passo de 15 mm ou de 20 mm; corpo de até 7 mm de espessura entre a borda e R5/R6. |
| R15 | 1 | 15 Ω | 15 ohm 5 % 2 W | Precisa ser de 2 W (corpo de 12 a 15 mm). Se não for: comprar 15 Ω 2 W. |
| C10,C11,C12 | 3 | 1000 µF / 25 V | Rubycon ZLH 1000 uF 25 V, 10x23 | Confirmar série de baixa ESR, Ø 10 mm, altura ≤ 23 mm. |
| C4 | 1 | 2,2 nF (222) | 2,2 nF 50 V C0G | Precisa ser C0G/NP0 (cerâmico de disco comum deriva com a temperatura). |
| U3 | 1 | PC817 Sharp | LTV-817M rank A (CTR 80-160 %) | Ver a letra do rank no corpo: A monta com R19 = 910 Ω; B troca R19 por 1,5 kΩ; C, D ou sem letra: comprar LTV-817M-A. Passo de 7,62 mm: abrir as pernas até 10,16 mm. |

## Em mãos para os testes, comprar para a versão final (4)

| Refs | Qtd | Na montagem | Projeto (B1) | Observação |
|---|---|---|---|---|
| F1 | 1 | F2,5AL250V (rápido, 250 V) em porta-fusível no cabo | T 2 A / ≥ 300 VCA, TR5 (passo 5,08 mm) | Nos testes, só em 127 e 220 V~. Versão final: TR5 T 2 A ≥ 300 V no soquete da placa. |
| RT1 | 1 | NTC 10D-11 | 10 ohm ±20 % @25 C, Ø 10 ± 1 mm, passo 7,8 mm, terminal 0,8 mm | Com o C1 de 220 µF: 127 V~ tranquilo; 220 V~ no limite (esperar ~2 min entre partidas). 264 V~: NTC de ≥ 20 J (10D-20) ou C1 de 150 µF. |
| CY1 | 1 | não montado nos testes | 2,2 nF Y1 500 VAC (Y5U, Ø ≤ 12 mm), passo 10 mm | Versão final: Y1 2,2 nF (222M Y1). O MKP62 é X2 e não serve como Y. |
| Q1 | 1 | 6R190P6 (Infineon, 600 V) | STF13N65M2 | Só em 127 e 220 V~, sem ensaio de curto. Aba de metal (IPP): mica + bucha. Versão final e 264 V~: STF13N65M2. |

## Em mãos (31)

| Refs | Qtd | Na montagem | Projeto (B1) | Observação |
|---|---|---|---|---|
| J1 | 1 | borne 2 vias 5,08 mm | MKDS 1,5/2-5,08 (passo 5,08; o 1715022 é passo 5,0) |  |
| RV1 | 1 | 07D431K (disco 7 mm) | S14K275 | Abrir as pernas até o passo de 7,5 mm da placa. |
| R1,R2 | 2 | 470 kΩ | 470 kohm 1 % |  |
| C1 | 1 | 220 µF / 450 V, Ø 22 mm, passo 10 mm | 150 µF / 400 V, 105 °C, 18 x 40 mm | Placa B2 refeita para Ø 22 mm (ilhas com furo de 2 mm). |
| D2 | 1 | UF4007 | UF4007 |  |
| R9,R10 | 2 | 0,68 Ω 1 W | 0,68 ohm 5 % 1 W |  |
| R7 | 1 | 10 Ω | 10 ohm 5 % | Placa B5: deitado ao lado da parede do dissipador do Q1 (0,6 mm de folga): montar antes do dissipador. |
| D3 | 1 | 1N4148 | 1N4148 |  |
| R8 | 1 | 10 kΩ | 10 kohm 5 % | Placa B5: montado em pé (furos a 2,54 mm), entre o R7 e o D3; o corpo fica no furo de baixo (lado do gate). |
| D1 | 1 | MUR1020CT (2 × 5 A, 200 V, ultrarrápido) | STPS20150CT | Mesma pinagem do STPS20150CT. Perde mais (≈ 2,6 a 3,0 W): FK 224 com mica dá Tj ≈ 100 °C, ok. |
| C9 | 1 | 2,2 nF 250 V filme (2E222K) | 2,2 nF 250 V PP, passo 5 mm |  |
| L2 | 1 | toroide de pó de ferro −26 (amarelo/branco), 21 × 7 mm (T80-26), 9 espiras de fio 20 AWG | 3,3 uH radial Ø 9 mm, passo 5 mm, Isat 11,3 A, DCR 27 mohm máx. | Placa B5: em pé e atravessado entre C12 e J2 (23,5 × 9,5 mm reservados), nos dois furos de passo 5 mm, uma ponta por face. 3,7 µH sem carga e ≈ 3,6 µH com 3 A, DCR ≈ 8 mΩ (02_Calculos/saida.py). Precisa de 40 cm de fio 20 AWG; servem dois fios 23 AWG em paralelo (o do T1). Montar depois de R16, R17, R19 e W1 e prender com cola quente. |
| C13 | 1 | 470 µF / 25 V | Rubycon ZLH 470 uF 25 V, 10x12,5 |  |
| J2 | 1 | borne 2 vias 5,08 mm | MKDS 1,5/2-5,08 (passo 5,08; o 1715022 é passo 5,0) |  |
| U1 | 1 | UC3845AN | UC3845BN DIP-8 (versão B: corrente de partida ≤ 0,5 mA) | Partida 0,5 mA máx., igual à versão B. |
| R12 | 1 | 6,2 kΩ | 6,04 kohm 1 % | f_sw = 63 kHz (projeto 65 kHz). |
| R11 | 1 | 1 kΩ | 1 kohm 5 % |  |
| C3 | 1 | 100 pF C0G (101) | 100 pF 50 V C0G |  |
| C6 | 1 | 100 nF (104) | 100 nF 50 V X7R |  |
| C7 | 1 | 100 nF filme (u1k63) | 1 uF 50 V X7R | 100 nF no VREF atende o mínimo da folha de dados. |
| C5 | 1 | 220 µF / 35 V | 220 uF 35 V 105 C |  |
| D4 | 1 | UF4007 | UF4004 |  |
| R13 | 1 | 47 Ω | 47 ohm 5 % 1/4 W |  |
| R14 | 1 | 1,5 kΩ | 1,5 kohm 5 % |  |
| C8 | 1 | 3,3 nF C0G (332) | 3,3 nF 50 V C0G |  |
| U2 | 1 | TL431 | TL431ACLPR TO-92 (terminais dobrados, passo 2,54) |  |
| R16 | 1 | 9,1 kΩ | 9,53 kohm 1 % | Vo = 2,495 × (1 + 9,1/2,4) = 11,96 V. Placa B5: em pé (furos a 2,54 mm), ao lado do U2, corpo no furo da direita. |
| R17 | 1 | 2,4 kΩ | 2,49 kohm 1 % |  |
| R18 | 1 | 22 kΩ | 21,5 kohm 1 % |  |
| R19 | 1 | 910 Ω | 866 ohm 1 % | Vale para PC817 rank A; rank B: 1,5 kΩ. |
| R20 | 1 | 1 kΩ | 1 kohm 5 % |  |
