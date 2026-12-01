# Lista de materiais e custo

Orçamento de engenharia em US$: preços herdados da A e provisões B para componentes trocados, sem cotação de compra; cambio adotado US$ 1 = R$ 5.50.

| Bloco | Itens | US$ (1 un.) | US$ (100 un.) | % |
|---|---|---|---|---|
| Secundario | 11 | 6.68 | 4.21 | 15.4 |
| Transformador | 3 | 6.30 | 4.05 | 14.6 |
| Filtro EMI | 6 | 5.96 | 3.85 | 13.8 |
| PCI (face simples, 110x100 mm, fenolite FR-2 1,6 mm) | 1 | 5.00 | 1.20 | 11.6 |
| Potencia primaria | 4 | 4.10 | 2.78 | 9.5 |
| Retificador e bulk | 2 | 3.90 | 2.55 | 9.0 |
| Entrada e protecoes | 5 | 3.45 | 2.23 | 8.0 |
| Mecanica | 15 | 2.80 | 1.42 | 6.5 |
| Comando UC3845 | 16 | 2.55 | 1.38 | 5.9 |
| Realimentacao | 10 | 1.26 | 0.64 | 2.9 |
| Snubber RCD | 4 | 1.25 | 0.70 | 2.9 |
| **Total por fonte** | 77 | **43.25** (R$ 238) | **25.01** (R$ 138) | 100 |

## BOM completa

| Refs | Qtd | Descricao | Part number | Fabricante | Distribuidor | US$ un. (1) | US$ un. (100) | Obs. |
|---|---|---|---|---|---|---|---|---|
| J1 | 1 | Borne a parafuso 2 vias 5,08 mm (entrada CA) | 1715721 | Phoenix Contact | Mouser 651-1715721 | 0.80 | 0.550 |  |
| F1 | 1 | Fusível subminiatura TR5 de ação lenta, em soquete, tensão nominal ≥ 300 VCA | 38312000000 (série 383, TR5, 2 A T, 300 V) | Littelfuse | Farnell/Mouser série 383 | 0.90 | 0.600 | Tensão nominal ≥ 300 V porque a entrada vai até 264 V (um fusível de 250 V ficaria abaixo da tensão de trabalho). TR5 em soquete (troca sem dessoldar, 10 × 10 mm na placa). I²t de fusão 17,8 A²s ≥ 0,87/0,22 = 4,0 A²s do inrush (Littelfuse Fuseology). As séries 372/382 são de 250 V e a 392 é TE5. |
| F1h | 1 | Soquete para fusível TR5, PTH | 56000001009 (série 560, 250 V) | Littelfuse | LCSC C142909 / Farnell 1185363 / RS 769-0136 | 0.40 | 0.250 | Rev. B1: footprint Fuseholder_TR5_Littelfuse_No560_No460. O soquete 560 é de 250 V: para operar até 264 V~ soldar o fusível direto nas ilhas (mesmo passo de 5,08 mm) |
| RV1 | 1 | Varistor 275 VAC disco 14 mm | B72214S0271K101 | TDK/EPCOS | Mouser 871-B72214S0271K101 | 0.45 | 0.280 |  |
| RT1 | 1 | Termistor NTC de inrush 10 ohm, 3 A, 17 J | SL1010003 (SL10 10003) | Vishay/Ametherm | Digi-Key 570-SL1010003-ND | 0.90 | 0.550 | Rev. B1 (29/11): trocado o SL10 10002 (10 J, passo 5,1 mm) pelo SL10 10003: a partida a frio em 264 V~ exige ½·C·V² = 10,4 J (12,5 J com C1 +20 %) e o 10003 admite 17 J (Vishay doc. 24503). Footprint próprio fonte:NTC_Disc_D11mm_W5mm_P7.8mm_Furo1.2 (passo 7,8 mm, furo 1,2 mm). Preço estimado, conferir. Montar afastado ~2 mm da placa (trabalha quente). |
| CX1 | 1 | Capacitor X2 220 nF 305 VAC | B32922C3224K | TDK/EPCOS | Mouser 871-B32922C3224K | 0.55 | 0.320 |  |
| CX2 | 1 | Capacitor X2 100 nF 305 VAC | B32921C3104M | TDK/EPCOS | Mouser 871-B32921C3104M | 0.40 | 0.240 | Rev. B1: passo 10 mm (B32921) |
| L1 | 1 | Choke de modo comum | RN214-1.2-02-10M | TE / Schaffner | Schaffner série RN | 4.50 | 3.000 | Orçamento B. Rdc 195 mΩ por enrolamento. Pinos 1-2 e 3-4; pontos em 1 e 3. |
| CY1 | 1 | Capacitor Y1 cerâmico 2,2 nF ±20 % (M) | VY1222M47Y5UQ63V0 | Vishay | LCSC C3294748 / RS 176-2495 | 0.45 | 0.260 | Rev. B1 (30/11): a tolerância K (±10 %) só existe sob pedido; o código comprável é o M (±20 %). Fuga nominal 2π·60·2,2 nF·264 V = 0,22 mA; com +20 % daria 0,26 mA em 264 V~ (0,25 mA em 250 V~). Medir os 3 comprados no LCR e montar um com C ≤ 2,5 nF (fuga ≤ 0,25 mA em 264 V~). Ligado de BULK ao retorno do secundário, junto ao T1. |
| R1,R2 | 2 | Resistor de descarga do X2 470 kohm 1/4 W | MFR-25FBF52-470K | Yageo | Mouser 603-MFR-25FBF52-470K | 0.03 | 0.015 |  |
| BR1 | 1 | Ponte retificadora 600 V / 4 A | GBU4J-E3/51 | Vishay | Mouser 625-GBU4J-E3 | 0.70 | 0.450 |  |
| C1 | 1 | Capacitor eletrolítico de barramento | UCY2G151MHD | Nichicon | Nichicon UCY | 3.20 | 2.100 | Orçamento B. Avaliar ondulação por frequência e temperatura. |
| R3,R4 | 2 | Resistor de partida 82 kohm 1 W | PR01000108209JR500 | Vishay | Mouser 594-PR01000108209JR5 | 0.12 | 0.070 |  |
| D2 | 1 | Diodo ultrarrapido do snubber 1000 V / 1 A | UF4007-E3/54 | Vishay | Mouser 625-UF4007-E3 | 0.20 | 0.090 |  |
| C2 | 1 | Capacitor de filme 22 nF / 630 V do snubber | B32642B6223J000 | TDK/EPCOS | Digi-Key 495-7180-ND | 0.45 | 0.250 |  |
| R5,R6 | 2 | Resistor do snubber 18 kohm 3 W (em pé) | PR03000201802JAC00 | Vishay | Future Electronics / Arrow (série PR03) | 0.30 | 0.180 | Rev. B1: no limite de corrente o grampo dissipa 6,0 W (3,0 W por resistor); nominal 2,0 W. Montar a 2 mm da placa. |
| Q1 | 1 | MOSFET 650 V / 11 A TO-220FP (encapsulamento isolado) MDmesh M2 | STF13N65M2 | STMicroelectronics | Mouser 511-STF13N65M2 | 2.20 | 1.500 | Encapsulamento isolado: o dissipador fica sem o potencial do dreno, sem mica. P = 1,14 W, Tj ≈ 67 °C com o FK 224 (RθJC = 5 °C/W do datasheet TO-220FP + RθCS 1 + RθSA 18 °C/W). Substitutos: IPA65R400CE, FCPF190N65S3 |
| HS1 | 1 | Dissipador perfil U TO-220, 18 C/W, parafusado M3, com pinos de solda | FK 224 SA 220 1 | Fischer Elektronik | Farnell 4621116 / RS 504-0621 | 1.60 | 1.100 | Rev. B1: os dissipadores de clip de mola (574502B, 5768) não prendem o TO-220FP; parafuso M3 + arruela + pasta térmica |
| ISO1 | 0 | Kit isolador TO-220 (mica + bucha) - nao necessario com Q1 em TO-220FP | 4880G | Aavid/Boyd | Mouser 532-4880G | 0.30 | 0.180 | Rev. B: quantidade 0; manter so se Q1 voltar a TO-220 metalico |
| R9,R10 | 2 | Resistor de sensoriamento 0,68 ohm 1 W (2 em paralelo) | ROX1SJR68 | TE Connectivity | TE ROX | 0.15 | 0.090 | 2 x 0,68 ohm em paralelo = 0,34 ohm |
| R7 | 1 | Resistor de gate 10 ohm 1/4 W | CFR-25JB-52-10R | Yageo | Mouser 603-CFR-25JB-52-10R | 0.02 | 0.010 |  |
| D3 | 1 | Diodo de descarga do gate | 1N4148 | onsemi | Mouser 512-1N4148 | 0.05 | 0.020 |  |
| R8 | 1 | Resistor gate-source 10 kohm | CFR-25JB-52-10K | Yageo | Mouser 603-CFR-25JB-52-10K | 0.02 | 0.010 |  |
| T1 | 1 | Transformador flyback E-30/15/14 (ferrite IP12R), Lp = 299 uH, Np 30 / Ns 5 / Naux 7, entreferro total 0,46 mm (espaçador de 0,23 mm, ou ≈ 0,56 mm só na perna central com espraiamento; ajustar por Lp) | NEE-30/15/14-IP12R + CNEE-30/15/14-12P [conferir carretel/pinos] | Thornton (BR) | Thornton / lojas BR (Eletrodex, Soldafria) [carretel de distribuidor não verificado] | 4.50 | 3.100 | Rev. B1 (núcleo disponível): 30/5/7 espiras, B = 0,17 T nominal; no limite de corrente 0,31 T (Ae 122 mm²) / 0,38 T (A_mín ≈ 98 mm²) < 0,39 T. A_L alvo 333 nH (ou NEE-30/15/14-325-IP12R já com gap, Lp ≈ 292 µH). Conferir o carretel comprado contra o footprint do T1 (nº de pinos, passo, distância entre fileiras). |
| T1w | 1 | Fio esmaltado 23 AWG (primário e secundário) + 28 AWG (auxiliar) | - | diversos | lojas BR | 0.80 | 0.450 | Cálculo: lt = 6,7 cm/espira → primário 30 × 1 fio = 2,0 m, secundário 5 esp. × 5 fios = 1,7 m, auxiliar 7 esp. = 0,5 m, + terminais ≈ 5,5 m de 23 AWG; sobra para errar uma camada |
| T1i | 1 | Isolação do transformador: fita de poliéster 3 camadas entre primário e secundário + fita de margem 3 mm nas bordas do carretel (ou fio TIW no secundário) | 3M 1350F-1 (ou equivalente) | 3M / diversos | lojas BR | 1.00 | 0.500 | Rev. B1: isolação reforçada primário/secundário (IEC 62368-1) dentro do T1 |
| D1 | 1 | Diodo Schottky duplo 150 V / 2x10 A TO-220 | STPS20150CT | STMicroelectronics | Mouser 511-STPS20150CT | 1.10 | 0.700 | Classe 150 V: simulado ≤ 89 V de pico reverso com a oscilação e Llk de 3 % (59 % de 150 V). P = 2,08 W; Tj ≈ 83 °C com o FK 224 e mica + pasta (RθCS = 1,5 °C/W) |
| HS2 | 1 | Dissipador perfil U TO-220, 18 C/W, parafusado M3, com pinos de solda | FK 224 SA 220 1 | Fischer Elektronik | Farnell 4621116 / RS 504-0621 | 1.60 | 1.100 | Rev. B1: a aba do D1 é o catodo (+12 V): mica + bucha entre D1 e o dissipador |
| ISO2 | 1 | Kit isolador TO-220 (mica + bucha) para D1 | 4880G | Aavid/Boyd | Mouser 532-4880G | 0.30 | 0.180 | isola a aba (catodo) do D1 do dissipador |
| R15 | 1 | Resistor RC do diodo 15 ohm 2 W (em pé) | PR02000201509JR500 | Vishay | Mouser série PR02 | 0.18 | 0.100 | P = C·V²·fs = 0,77 W em 264 V~ (snubber.py; simulado 0,59 W) < 2 W |
| C9 | 1 | Capacitor de filme RC do diodo 2,2 nF / 250 V | FKP2F012201D00JSSD | WIMA | Digi-Key 1928-1258-ND | 0.30 | 0.160 | Rev. B1: 250 V (simulado 86-89 V) |
| C10,C11,C12 | 3 | Capacitor eletrolitico baixo ESR 1000 uF / 25 V | 25ZLH1000MEFC10X23 | Rubycon | Mouser série ZLH | 0.55 | 0.320 |  |
| L2 | 1 | Indutor do pos-filtro 3,3 uH / 3,6 A | RLB0914-3R3ML | Bourns | Mouser 652-RLB0914-3R3ML | 0.35 | 0.220 | Rev. B1: footprint Ø 9,5 mm passo 5 mm; perda 0,24 W a 3 A (DCR 27 mΩ) |
| C13 | 1 | Capacitor eletrolitico 470 uF / 25 V | 25ZLH470MEFC10X12.5 | Rubycon | Mouser 232-25ZLH470MEFC10X1 | 0.40 | 0.240 |  |
| J2 | 1 | Borne a parafuso 2 vias 5,08 mm (saida 12 V) | 1715721 | Phoenix Contact | Mouser 651-1715721 | 0.80 | 0.550 |  |
| U1 | 1 | Controlador PWM modo corrente | UC3845BN | STMicroelectronics (ou onsemi UC3845BNG) | Mouser 511-UC3845BN | 0.85 | 0.500 | Obrigatória a versão B: com R3+R4 = 164 kΩ o UC3845 sem B (1 mA) não parte a 90 V~ |
| U1s | 1 | Soquete DIP-8 | - | diversos | LCSC / lojas BR | 0.15 | 0.080 |  |
| R12 | 1 | Resistor RT 6,04 kohm 1 % | MFR-25FBF52-6K04 | Yageo | Mouser 603-MFR-25FBF52-6K04 | 0.03 | 0.015 |  |
| C4 | 1 | Capacitor CT 2,2 nF C0G/NP0, passo 5 mm | FG28C0G1H222JNT06 | TDK | Digi-Key 445-173487-1-ND | 0.20 | 0.100 | Rev. B1: série de passo 5 mm |
| R11 | 1 | Resistor do filtro de CS 1 kohm | CFR-25JB-52-1K | Yageo | Mouser 603-CFR-25JB-52-1K | 0.02 | 0.010 | Rev. B1: 330 → 1 kΩ (τ = 100 ns contra o pico de corrente no ligamento) |
| C3 | 1 | Capacitor do filtro de CS 100 pF C0G, passo 5 mm | FG28C0G1H101JNT06 | TDK | Digi-Key 445-173472-1-ND | 0.15 | 0.080 |  |
| C6 | 1 | Capacitor de desacoplamento 100 nF X7R, passo 5 mm | C322C104K5R5TA | KEMET | Digi-Key 399-4329-ND / Farnell 1457699 | 0.12 | 0.060 | junto aos pinos 7 e 5 do UC3845 |
| C7 | 1 | Capacitor do VREF 1 uF X7R, passo 5 mm | C322C105K5R5TA | KEMET | Digi-Key 399-17991-ND | 0.20 | 0.100 | Sem estoque na Digi-Key em 30/11 (prazo de 26 semanas): aceita qualquer X7R 1 uF / 50 V radial de passo 5 mm com corpo até 5,5 × 3,5 mm. O C330C105K5R5TA (7,1 × 4,1 mm) fica justo ao lado do R14. |
| C5 | 1 | Capacitor do VCC 220 uF / 35 V | EEU-FR1V221 | Panasonic | Mouser 667-EEU-FR1V221 | 0.30 | 0.160 |  |
| D4 | 1 | Diodo do auxiliar 400 V / 1 A ultrarrapido | UF4004-E3/54 | Vishay | Mouser 625-UF4004-E3 | 0.18 | 0.080 |  |
| R13 | 1 | Resistor serie do auxiliar 47 ohm | CFR-25JB-52-47R | Yageo | Mouser 603-CFR-25JB-52-47R | 0.02 | 0.010 | Rev. B1: 100 → 47 Ω (VCC ≥ 12,2 V simulado com 5 % de carga) |
| R14 | 1 | Resistor de pull-up do COMP 1,5 kohm | CFR-25JB-52-1K5 | Yageo | Mouser 603-CFR-25JB-52-1K5 | 0.02 | 0.010 | Rev. B1 (27/11): 4,7 k → 1,5 k junto com R19 e C8 (o opto precisa absorver a corrente de fonte do amplificador de erro, ~1 mA, com VFB aterrado); mesmo ganho de malha |
| C8 | 1 | Capacitor do COMP 3,3 nF C0G, passo 5 mm | FG28C0G1H332JNT06 | TDK | Digi-Key 445-173494-1-ND | 0.15 | 0.080 | Rev. B1 (27/11): 1 nF → 3,3 nF (polo R14·C8 mantido em ~32 kHz) |
| U3 | 1 | Optoacoplador, terminais de 400 mil (8,6 mm entre ilhas), rank de CTR A | LTV-817M-A | Lite-On | TME / Future Electronics (a Digi-Key só tem o LTV-817M sem rank) | 0.40 | 0.220 | Rank A (CTR 0,8-1,6, Lite-On DS-70-96-0016): a malha foi projetada e simulada com CTR 0,5-1,6 (MF ≥ 86°, MG ≥ 9 dB). Com o rank B (CTR até 2,6) a MG cai para 5,0 dB (< 6 dB, compensador.py). Não comprar rank B/C/D. Opção M (400 mil): 6,4 mm entre primário e secundário |
| U2 | 1 | Referencia ajustavel 2,5 V | TL431ACLPR | Texas Instruments | Mouser 595-TL431ACLP | 0.30 | 0.120 |  |
| R16 | 1 | Resistor divisor Ra 9,53 kohm 1 % | MFR-25FBF52-9K53 | Yageo | Mouser 603-MFR-25FBF52-9K53 | 0.03 | 0.015 |  |
| R17 | 1 | Resistor divisor Rb 2,49 kohm 1 % | MFR-25FBF52-2K49 | Yageo | Mouser 603-MFR-25FBF52-2K49 | 0.03 | 0.015 |  |
| R18 | 1 | Resistor do compensador Rz 21,5 kohm 1 % | MFR-25FBF52-21K5 | Yageo | Mouser 603-MFR-25FBF52-21K5 | 0.03 | 0.015 |  |
| C14 | 1 | Capacitor do compensador Cz 270 nF filme poliéster, passo 5 mm | B32529C0274J000 (ou Vishay BFC237011274, em estoque) | TDK/EPCOS | Digi-Key BC1629-ND (Vishay) / Arrow (TDK) | 0.25 | 0.140 | Rev. B1: filme no lugar de X7R (capacitância estável). WIMA MKS2 só tem série E6: se usar 0,33 uF (MKS2C033301C00), fz cai 18 % |
| R19 | 1 | Resistor do LED do opto 866 ohm 1 % | MFR-25FBF52-866R | Yageo | Mouser 603-MFR-25FBF52-866R | 0.03 | 0.015 | Rev. B1 (27/11): 2,74 k → 866 Ω: I_LED disponível 8,4 mA contra 6,3 mA necessários com o CTR mínimo do rank A (antes 1,85 mA contra 3,3 mA) |
| R20 | 1 | Resistor de polarizacao do TL431 1 kohm | CFR-25JB-52-1K | Yageo | Mouser 603-CFR-25JB-52-1K | 0.02 | 0.010 |  |
| TP1-TP11 | 11 | Ponto de teste (terminal PTH) | 5000 | Keystone | Mouser 534-5000 | 0.20 | 0.100 | opcional: pino de header |
| H1-H4 | 4 | Espacador M3 x 10 mm + parafuso e porca | - | diversos | lojas BR | 0.15 | 0.080 |  |
| PCB | 1 | Placa de circuito impresso face simples, fenolite FR-2 1,6 mm, cobre 35 um, 110 x 100 mm, sem máscara (estanhada ou envernizada) | - | fornecedor nacional ou corrosão no laboratório | cotacao on-line com os Gerbers | 5.00 | 1.200 | 5 pc = US$ 25 com frete; 100 pc = US$ 120 |
