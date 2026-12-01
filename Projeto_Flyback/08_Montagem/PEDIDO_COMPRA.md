# Pedido de compra – 1 protótipo (Possibilidade II) – revisão B1 (lista final de 30/11/2026)

Gerado de `05_BOM_Custo/BOM.csv` por `pedido_compra.py`. Quantidades = por placa + sobressalentes; preços de referência (orçamento de engenharia, out/nov 2026), sem frete nem impostos. **Total estimado: US$ 88.74 (≈ R$ 488 a R$ 5,50/US$)** — a PCI de face simples (fenolite FR-2, 110 × 100 mm, cobre só embaixo) entra pelo lote mínimo de 5 placas (US$ 25 com frete) ou é corroída no laboratório.

> **Substitui o pedido da revisão B (09/11).** Não comprar mais: STPS20H100CT (→ STPS20150CT), PC817X2NSZ9F (→ LTV-817M, 400 mil), fusível 5 × 20 com clipes Keystone 3517 (→ TR5 em soquete Littelfuse 560), dissipadores clip 574502B (→ Fischer FK 224, parafusados), resistores de grampo de 2 W (→ 3 W) e R15 de 1/2 W (→ 2 W). Os Gerbers de 2 camadas (140 × 90 mm) estão superados: pedir/corroer a placa B1 de face simples.

Prioridade de compra (prazo de chegada): 1) PCI B1 de face simples (Gerbers B1 em `04_KiCad/gerbers_B1_face_simples.zip`: B.Cu + Edge.Cuts + furação; ou corrosão no laboratório); 2) importados de prazo longo (STF13N65M2, STPS20150CT, choke Schaffner, Rubycon ZLH, UC3845BN, LTV-817M, fusível TR5 + soquete 560, dissipadores Fischer FK 224); 3) núcleo/carretel/fio (Thornton ou loja nacional); 4) passivos comuns e mecânica (loja nacional).

| Refs | Descrição | Valor | Fabricante / PN | Fornecedor | por placa | comprar | motivo | US$ |
|---|---|---|---|---|---|---|---|---|
| J1 | Borne a parafuso 2 vias 5,08 mm (entrada CA) | MKDS 1,5/2-5,08 (passo 5,08; o 1715022 é passo 5,0) | Phoenix Contact 1715721 | Mouser 651-1715721 | 1 | 1 |  | 0.80 |
| F1 | Fusível subminiatura TR5 de ação lenta, em soquete, tensão nominal ≥ 300 VCA | T 2 A / ≥ 300 VCA, TR5 (passo 5,08 mm) | Littelfuse 38312000000 (série 383, TR5, 2 A T, 300 V) | Farnell/Mouser série 383 | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 1.80 |
| F1h | Soquete para fusível TR5, PTH | Littelfuse No. 560 (passo 5,08 mm) | Littelfuse 56000001009 (série 560, 250 V) | LCSC C142909 / Farnell 1185363 / RS 769-0136 | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 0.80 |
| RV1 | Varistor 275 VAC disco 14 mm | S14K275 | TDK/EPCOS B72214S0271K101 | Mouser 871-B72214S0271K101 | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 0.90 |
| RT1 | Termistor NTC de inrush 10 ohm, 3 A, 17 J | 10 ohm ±20 % @25 C, Ø 10 ± 1 mm, passo 7,8 mm, terminal 0,8 mm | Vishay/Ametherm SL1010003 (SL10 10003) | Digi-Key 570-SL1010003-ND | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 1.80 |
| CX1 | Capacitor X2 220 nF 305 VAC | 220 nF X2, passo 15 mm | TDK/EPCOS B32922C3224K | Mouser 871-B32922C3224K | 1 | 3 | mínimo de loja / reserva | 1.65 |
| CX2 | Capacitor X2 100 nF 305 VAC | 100 nF X2, passo 10 mm | TDK/EPCOS B32921C3104M | Mouser 871-B32921C3104M | 1 | 3 | mínimo de loja / reserva | 1.20 |
| L1 | Choke de modo comum | 2 x 10 mH, 1,2 A a 40 °C, 300 VCA | TE / Schaffner RN214-1.2-02-10M | Schaffner série RN | 1 | 1 |  | 4.50 |
| CY1 | Capacitor Y1 cerâmico 2,2 nF ±20 % (M) | 2,2 nF Y1 500 VAC (Y5U, Ø ≤ 12 mm), passo 10 mm | Vishay VY1222M47Y5UQ63V0 | LCSC C3294748 / RS 176-2495 | 1 | 3 | mínimo de loja / reserva | 1.35 |
| R1,R2 | Resistor de descarga do X2 470 kohm 1/4 W | 470 kohm 1 % | Yageo MFR-25FBF52-470K | Mouser 603-MFR-25FBF52-470K | 2 | 4 | mínimo de loja / reserva | 0.12 |
| BR1 | Ponte retificadora 600 V / 4 A | GBU4J | Vishay GBU4J-E3/51 | Mouser 625-GBU4J-E3 | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 1.40 |
| C1 | Capacitor eletrolítico de barramento | 150 µF / 400 V, 105 °C, 18 x 40 mm | Nichicon UCY2G151MHD | Nichicon UCY | 1 | 2 | reserva | 6.40 |
| R3,R4 | Resistor de partida 82 kohm 1 W | 82 kohm 5 % 1 W | Vishay PR01000108209JR500 | Mouser 594-PR01000108209JR5 | 2 | 3 | sobressalente (componente sensível a erro de montagem/ensaio) | 0.36 |
| D2 | Diodo ultrarrapido do snubber 1000 V / 1 A | UF4007 | Vishay UF4007-E3/54 | Mouser 625-UF4007-E3 | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 0.40 |
| C2 | Capacitor de filme 22 nF / 630 V do snubber | 22 nF 630 V, passo 15 mm (18 × 5 mm) | TDK/EPCOS B32642B6223J000 | Digi-Key 495-7180-ND | 1 | 3 | mínimo de loja / reserva | 1.35 |
| R5,R6 | Resistor do snubber 18 kohm 3 W (em pé) | 18 kohm 5 % 3 W, corpo 0617 | Vishay PR03000201802JAC00 | Future Electronics / Arrow (série PR03) | 2 | 4 | mínimo de loja / reserva | 1.20 |
| Q1 | MOSFET 650 V / 11 A TO-220FP (encapsulamento isolado) MDmesh M2 | STF13N65M2 | STMicroelectronics STF13N65M2 | Mouser 511-STF13N65M2 | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 4.40 |
| HS1 | Dissipador perfil U TO-220, 18 C/W, parafusado M3, com pinos de solda | FK 224 SA 220 1 (25 × 8,3 × 25,4 mm) | Fischer Elektronik FK 224 SA 220 1 | Farnell 4621116 / RS 504-0621 | 1 | 1 |  | 1.60 |
| ISO1 | Kit isolador TO-220 (mica + bucha) - nao necessario com Q1 em TO-220FP | mica TO-220 | Aavid/Boyd 4880G | Mouser 532-4880G | 0 | 0 |  | 0.00 |
| R9,R10 | Resistor de sensoriamento 0,68 ohm 1 W (2 em paralelo) | 0,68 ohm 5 % 1 W | TE Connectivity ROX1SJR68 | TE ROX | 2 | 4 | mínimo de loja / reserva | 0.60 |
| R7 | Resistor de gate 10 ohm 1/4 W | 10 ohm 5 % | Yageo CFR-25JB-52-10R | Mouser 603-CFR-25JB-52-10R | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 0.04 |
| D3 | Diodo de descarga do gate | 1N4148 | onsemi 1N4148 | Mouser 512-1N4148 | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 0.10 |
| R8 | Resistor gate-source 10 kohm | 10 kohm 5 % | Yageo CFR-25JB-52-10K | Mouser 603-CFR-25JB-52-10K | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 0.04 |
| T1 | Transformador flyback E-30/15/14 (ferrite IP12R), Lp = 299 uH, Np 30 / Ns 5 / Naux 7, entreferro total 0,46 mm (espaçador de 0,23 mm, ou ≈ 0,56 mm só na perna central com espraiamento; ajustar por Lp) | núcleo NEE-30/15/14 IP12R (2 pc, empilhamento duplo do 30/15/7) + carretel horizontal 12 pinos (6+6, passo 5 mm, fileiras a 23 mm) + 2 presilhas | Thornton (BR) NEE-30/15/14-IP12R + CNEE-30/15/14-12P [conferir carretel/pinos] | Thornton / lojas BR (Eletrodex, Soldafria) [carretel de distribuidor não verificado] | 1 | 2 | 2 núcleos/carretéis: um para errar o enrolamento | 9.00 |
| T1w | Fio esmaltado 23 AWG (primário e secundário) + 28 AWG (auxiliar) | ~8 m de 23 AWG + 1 m de 28 AWG | diversos - | lojas BR | 1 | 2 | metragem extra para rebobinar (2º trafo) | 1.60 |
| T1i | Isolação do transformador: fita de poliéster 3 camadas entre primário e secundário + fita de margem 3 mm nas bordas do carretel (ou fio TIW no secundário) | fita poliéster 10 mm + fita de margem 3 mm | 3M / diversos 3M 1350F-1 (ou equivalente) | lojas BR | 1 | 1 | um rolo cobre os 2 trafos | 1.00 |
| D1 | Diodo Schottky duplo 150 V / 2x10 A TO-220 | STPS20150CT | STMicroelectronics STPS20150CT | Mouser 511-STPS20150CT | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 2.20 |
| HS2 | Dissipador perfil U TO-220, 18 C/W, parafusado M3, com pinos de solda | FK 224 SA 220 1 (25 × 8,3 × 25,4 mm) | Fischer Elektronik FK 224 SA 220 1 | Farnell 4621116 / RS 504-0621 | 1 | 1 |  | 1.60 |
| ISO2 | Kit isolador TO-220 (mica + bucha) para D1 | mica TO-220 | Aavid/Boyd 4880G | Mouser 532-4880G | 1 | 2 | reserva (a mica trinca no aperto) | 0.60 |
| R15 | Resistor RC do diodo 15 ohm 2 W (em pé) | 15 ohm 5 % 2 W | Vishay PR02000201509JR500 | Mouser série PR02 | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 0.36 |
| C9 | Capacitor de filme RC do diodo 2,2 nF / 250 V | 2,2 nF 250 V PP, passo 5 mm | WIMA FKP2F012201D00JSSD | Digi-Key 1928-1258-ND | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 0.60 |
| C10,C11,C12 | Capacitor eletrolitico baixo ESR 1000 uF / 25 V | Rubycon ZLH 1000 uF 25 V, 10x23 | Rubycon 25ZLH1000MEFC10X23 | Mouser série ZLH | 3 | 4 | reserva | 2.20 |
| L2 | Indutor do pos-filtro 3,3 uH / 3,6 A | 3,3 uH radial Ø 9 mm, passo 5 mm, Isat 11,3 A, DCR 27 mohm máx. | Bourns RLB0914-3R3ML | Mouser 652-RLB0914-3R3ML | 1 | 1 |  | 0.35 |
| C13 | Capacitor eletrolitico 470 uF / 25 V | Rubycon ZLH 470 uF 25 V, 10x12,5 | Rubycon 25ZLH470MEFC10X12.5 | Mouser 232-25ZLH470MEFC10X1 | 1 | 2 | reserva | 0.80 |
| J2 | Borne a parafuso 2 vias 5,08 mm (saida 12 V) | MKDS 1,5/2-5,08 (passo 5,08; o 1715022 é passo 5,0) | Phoenix Contact 1715721 | Mouser 651-1715721 | 1 | 1 |  | 0.80 |
| U1 | Controlador PWM modo corrente | UC3845BN DIP-8 (versão B: corrente de partida ≤ 0,5 mA) | STMicroelectronics (ou onsemi UC3845BNG) UC3845BN | Mouser 511-UC3845BN | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 1.70 |
| U1s | Soquete DIP-8 | DIP-8 | diversos - | LCSC / lojas BR | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 0.30 |
| R12 | Resistor RT 6,04 kohm 1 % | 6,04 kohm 1 % | Yageo MFR-25FBF52-6K04 | Mouser 603-MFR-25FBF52-6K04 | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 0.06 |
| C4 | Capacitor CT 2,2 nF C0G/NP0, passo 5 mm | 2,2 nF 50 V C0G | TDK FG28C0G1H222JNT06 | Digi-Key 445-173487-1-ND | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 0.40 |
| R11 | Resistor do filtro de CS 1 kohm | 1 kohm 5 % | Yageo CFR-25JB-52-1K | Mouser 603-CFR-25JB-52-1K | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 0.04 |
| C3 | Capacitor do filtro de CS 100 pF C0G, passo 5 mm | 100 pF 50 V C0G | TDK FG28C0G1H101JNT06 | Digi-Key 445-173472-1-ND | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 0.30 |
| C6 | Capacitor de desacoplamento 100 nF X7R, passo 5 mm | 100 nF 50 V X7R | KEMET C322C104K5R5TA | Digi-Key 399-4329-ND / Farnell 1457699 | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 0.24 |
| C7 | Capacitor do VREF 1 uF X7R, passo 5 mm | 1 uF 50 V X7R | KEMET C322C105K5R5TA | Digi-Key 399-17991-ND | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 0.40 |
| C5 | Capacitor do VCC 220 uF / 35 V | 220 uF 35 V 105 C | Panasonic EEU-FR1V221 | Mouser 667-EEU-FR1V221 | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 0.60 |
| D4 | Diodo do auxiliar 400 V / 1 A ultrarrapido | UF4004 | Vishay UF4004-E3/54 | Mouser 625-UF4004-E3 | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 0.36 |
| R13 | Resistor serie do auxiliar 47 ohm | 47 ohm 5 % 1/4 W | Yageo CFR-25JB-52-47R | Mouser 603-CFR-25JB-52-47R | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 0.04 |
| R14 | Resistor de pull-up do COMP 1,5 kohm | 1,5 kohm 5 % | Yageo CFR-25JB-52-1K5 | Mouser 603-CFR-25JB-52-1K5 | 1 | 3 | mínimo de loja / reserva | 0.06 |
| C8 | Capacitor do COMP 3,3 nF C0G, passo 5 mm | 3,3 nF 50 V C0G | TDK FG28C0G1H332JNT06 | Digi-Key 445-173494-1-ND | 1 | 2 | reserva | 0.30 |
| U3 | Optoacoplador, terminais de 400 mil (8,6 mm entre ilhas), rank de CTR A | LTV-817M rank A (CTR 80-160 %) | Lite-On LTV-817M-A | TME / Future Electronics (a Digi-Key só tem o LTV-817M sem rank) | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 0.80 |
| U2 | Referencia ajustavel 2,5 V | TL431ACLPR TO-92 (terminais dobrados, passo 2,54) | Texas Instruments TL431ACLPR | Mouser 595-TL431ACLP | 1 | 1 |  | 0.30 |
| R16 | Resistor divisor Ra 9,53 kohm 1 % | 9,53 kohm 1 % | Yageo MFR-25FBF52-9K53 | Mouser 603-MFR-25FBF52-9K53 | 1 | 3 | mínimo de loja / reserva | 0.09 |
| R17 | Resistor divisor Rb 2,49 kohm 1 % | 2,49 kohm 1 % | Yageo MFR-25FBF52-2K49 | Mouser 603-MFR-25FBF52-2K49 | 1 | 3 | mínimo de loja / reserva | 0.09 |
| R18 | Resistor do compensador Rz 21,5 kohm 1 % | 21,5 kohm 1 % | Yageo MFR-25FBF52-21K5 | Mouser 603-MFR-25FBF52-21K5 | 1 | 3 | mínimo de loja / reserva | 0.09 |
| C14 | Capacitor do compensador Cz 270 nF filme poliéster, passo 5 mm | 0,27 uF 63 V filme MKT, passo 5 mm | TDK/EPCOS B32529C0274J000 (ou Vishay BFC237011274, em estoque) | Digi-Key BC1629-ND (Vishay) / Arrow (TDK) | 1 | 3 | mínimo de loja / reserva | 0.75 |
| R19 | Resistor do LED do opto 866 ohm 1 % | 866 ohm 1 % | Yageo MFR-25FBF52-866R | Mouser 603-MFR-25FBF52-866R | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 0.06 |
| R20 | Resistor de polarizacao do TL431 1 kohm | 1 kohm 5 % | Yageo CFR-25JB-52-1K | Mouser 603-CFR-25JB-52-1K | 1 | 2 | sobressalente (componente sensível a erro de montagem/ensaio) | 0.04 |
| TP1-TP11 | Ponto de teste (terminal PTH) | Keystone 5000 ou pino de header | Keystone 5000 | Mouser 534-5000 | 11 | 11 |  | 2.20 |
| H1-H4 | Espacador M3 x 10 mm + parafuso e porca | M3 | diversos - | lojas BR | 4 | 4 |  | 0.60 |
| PCB | Placa de circuito impresso face simples, fenolite FR-2 1,6 mm, cobre 35 um, 110 x 100 mm, sem máscara (estanhada ou envernizada) | fonte_flyback_12V3A (gerbers/ B.Cu + furação) | fornecedor nacional ou corrosão no laboratório - | cotacao on-line com os Gerbers | 1 | 5 | lote mínimo do fabricante (5 placas) | 25.00 |
| **Total** | | | | | | | | **88.74** |

## Itens fora da BOM (bancada e montagem)

| Item | Para quê | Observação |
|---|---|---|
| Resistor de fio 4,7 kΩ / 10 W com cabos isolados | descarga de C1 (10 J) | obrigatório antes de tocar na placa |
| Resistores de carga 4 Ω / 40 W e 8 Ω / 20 W (ou carga eletrônica) | 100 % e 50 % de carga | com dissipador |
| Fio nu (estanhado) 0,6 mm, ≈ 1 m | jumpers de fio W1…Wn da PCI de face simples | lista de jumpers em `04_KiCad/rotas.json`; soldar rentes à placa antes dos componentes |
| 2 parafusos M3 × 10 + porcas + arruelas, pasta térmica | fixação de Q1 e D1 nos dissipadores FK 224 | a mica + bucha do D1 já está na BOM (ISO2) |
| Verniz para transformador (opcional) e fita de poliéster extra | T1 | a fita de 3 camadas e a de margem já estão na BOM (T1i) |
| Percloreto de ferro, verniz/estanho químico, broca 0,8–1,3 mm, serra/fresa de 1,2 mm | PCI de face simples feita no laboratório | sem máscara: estanhar ou envernizar após a corrosão; fendas de isolação sob Y1 + T1 e sob o opto |
| Soquete DIP-8 | U1 | já na BOM (mecânica) — conferir |
| Estanho 0,8 mm, fluxo, isopropílico | montagem | |
| Chave de curto com fio curto ≤ 50 mΩ | ensaio de curto (seção 5.4 do guia) | só após liberar os limites |
| Termopar ou termômetro IR | térmico de Q1, D1, R5/R6, T1 | |
| Transformador isolador, variac, sonda diferencial ≥ 700 V, multímetro CAT II 600 V, LCR, wattímetro | laboratório | confirmar disponibilidade com o professor antes de comprar |
