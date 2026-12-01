"""Lista de materiais (BOM) com part number, fabricante, distribuidor e custo (1 un. e 100 un.) + PCI.
Gera BOM.csv, custo.csv (resumo por bloco), custo.md e custo.json; os .xlsx sao convertidos pelo LibreOffice a partir dos CSV.
Precos: referencia em USD de catalogos de distribuidores (Mouser/Digi-Key/LCSC/RS) consultados em out/2026 - conferir antes de comprar.
Cambio adotado: USD_BRL (parametro). Roda em qualquer Python 3.
"""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
USD_BRL = 5.50
PCB_5 = 25.0        # USD: fenolite FR-2 face simples 110x100 mm, 5 pecas em fornecedor nacional (estimativa a cotar)
PCB_100 = 120.0     # USD: 100 pecas (estimativa a cotar)

# (refs, qtd, descricao, valor/especificacao, fabricante, part number, distribuidor/codigo, bloco, USD 1 un, USD 100 un, observacao)
B = [
 ("J1", 1, "Borne a parafuso 2 vias 5,08 mm (entrada CA)", "MKDS 1,5/2-5,08 (passo 5,08; o 1715022 é passo 5,0)", "Phoenix Contact", "1715721", "Mouser 651-1715721", "Entrada e protecoes", 0.80, 0.55, ""),
 ("F1", 1, "Fusível subminiatura TR5 de ação lenta, em soquete, tensão nominal ≥ 300 VCA", "T 2 A / ≥ 300 VCA, TR5 (passo 5,08 mm)", "Littelfuse", "38312000000 (série 383, TR5, 2 A T, 300 V)", "Farnell/Mouser série 383", "Entrada e protecoes", 0.90, 0.60, "Tensão nominal ≥ 300 V porque a entrada vai até 264 V (um fusível de 250 V ficaria abaixo da tensão de trabalho). TR5 em soquete (troca sem dessoldar, 10 × 10 mm na placa). I²t de fusão 17,8 A²s ≥ 0,87/0,22 = 4,0 A²s do inrush (Littelfuse Fuseology). As séries 372/382 são de 250 V e a 392 é TE5."),
 ("F1h", 1, "Soquete para fusível TR5, PTH", "Littelfuse No. 560 (passo 5,08 mm)", "Littelfuse", "56000001009 (série 560, 250 V)", "LCSC C142909 / Farnell 1185363 / RS 769-0136", "Entrada e protecoes", 0.40, 0.25, "Rev. B1: footprint Fuseholder_TR5_Littelfuse_No560_No460. O soquete 560 é de 250 V: para operar até 264 V~ soldar o fusível direto nas ilhas (mesmo passo de 5,08 mm)"),
 ("RV1", 1, "Varistor 275 VAC disco 14 mm", "S14K275", "TDK/EPCOS", "B72214S0271K101", "Mouser 871-B72214S0271K101", "Entrada e protecoes", 0.45, 0.28, ""),
 ("RT1", 1, "Termistor NTC de inrush 10 ohm, 3 A, 17 J", "10 ohm ±20 % @25 C, Ø 10 ± 1 mm, passo 7,8 mm, terminal 0,8 mm", "Vishay/Ametherm", "SL1010003 (SL10 10003)", "Digi-Key 570-SL1010003-ND", "Entrada e protecoes", 0.90, 0.55, "Rev. B1 (29/11): trocado o SL10 10002 (10 J, passo 5,1 mm) pelo SL10 10003: a partida a frio em 264 V~ exige ½·C·V² = 10,4 J (12,5 J com C1 +20 %) e o 10003 admite 17 J (Vishay doc. 24503). Footprint próprio fonte:NTC_Disc_D11mm_W5mm_P7.8mm_Furo1.2 (passo 7,8 mm, furo 1,2 mm). Preço estimado, conferir. Montar afastado ~2 mm da placa (trabalha quente)."),
 ("CX1", 1, "Capacitor X2 220 nF 305 VAC", "220 nF X2, passo 15 mm", "TDK/EPCOS", "B32922C3224K", "Mouser 871-B32922C3224K", "Filtro EMI", 0.55, 0.32, ""),
 ("CX2", 1, "Capacitor X2 100 nF 305 VAC", "100 nF X2, passo 10 mm", "TDK/EPCOS", "B32921C3104M", "Mouser 871-B32921C3104M", "Filtro EMI", 0.40, 0.24, "Rev. B1: passo 10 mm (B32921)"),
 ("L1", 1, "Choke de modo comum", "2 x 10 mH, 1,2 A a 40 °C, 300 VCA", "TE / Schaffner", "RN214-1.2-02-10M", "Schaffner série RN", "Filtro EMI", 4.5, 3.0, "Orçamento B. Rdc 195 mΩ por enrolamento. Pinos 1-2 e 3-4; pontos em 1 e 3."),
 ("CY1", 1, "Capacitor Y1 cerâmico 2,2 nF ±20 % (M)", "2,2 nF Y1 500 VAC (Y5U, Ø ≤ 12 mm), passo 10 mm", "Vishay", "VY1222M47Y5UQ63V0", "LCSC C3294748 / RS 176-2495", "Filtro EMI", 0.45, 0.26, "Rev. B1 (30/11): a tolerância K (±10 %) só existe sob pedido; o código comprável é o M (±20 %). Fuga nominal 2π·60·2,2 nF·264 V = 0,22 mA; com +20 % daria 0,26 mA em 264 V~ (0,25 mA em 250 V~). Medir os 3 comprados no LCR e montar um com C ≤ 2,5 nF (fuga ≤ 0,25 mA em 264 V~). Ligado de BULK ao retorno do secundário, junto ao T1."),
 ("R1,R2", 2, "Resistor de descarga do X2 470 kohm 1/4 W", "470 kohm 1 %", "Yageo", "MFR-25FBF52-470K", "Mouser 603-MFR-25FBF52-470K", "Filtro EMI", 0.03, 0.015, ""),
 ("BR1", 1, "Ponte retificadora 600 V / 4 A", "GBU4J", "Vishay", "GBU4J-E3/51", "Mouser 625-GBU4J-E3", "Retificador e bulk", 0.70, 0.45, ""),
 ("C1", 1, "Capacitor eletrolítico de barramento", "150 µF / 400 V, 105 °C, 18 x 40 mm", "Nichicon", "UCY2G151MHD", "Nichicon UCY", "Retificador e bulk", 3.2, 2.1, "Orçamento B. Avaliar ondulação por frequência e temperatura."),
 ("R3,R4", 2, "Resistor de partida 82 kohm 1 W", "82 kohm 5 % 1 W", "Vishay", "PR01000108209JR500", "Mouser 594-PR01000108209JR5", "Comando UC3845", 0.12, 0.07, ""),
 ("D2", 1, "Diodo ultrarrapido do snubber 1000 V / 1 A", "UF4007", "Vishay", "UF4007-E3/54", "Mouser 625-UF4007-E3", "Snubber RCD", 0.20, 0.09, ""),
 ("C2", 1, "Capacitor de filme 22 nF / 630 V do snubber", "22 nF 630 V, passo 15 mm (18 × 5 mm)", "TDK/EPCOS", "B32642B6223J000", "Digi-Key 495-7180-ND", "Snubber RCD", 0.45, 0.25, ""),
 ("R5,R6", 2, "Resistor do snubber 18 kohm 3 W (em pé)", "18 kohm 5 % 3 W, corpo 0617", "Vishay", "PR03000201802JAC00", "Future Electronics / Arrow (série PR03)", "Snubber RCD", 0.30, 0.18, "Rev. B1: no limite de corrente o grampo dissipa 6,0 W (3,0 W por resistor); nominal 2,0 W. Montar a 2 mm da placa."),
 ("Q1", 1, "MOSFET 650 V / 11 A TO-220FP (encapsulamento isolado) MDmesh M2", "STF13N65M2", "STMicroelectronics", "STF13N65M2", "Mouser 511-STF13N65M2", "Potencia primaria", 2.20, 1.50, "Encapsulamento isolado: o dissipador fica sem o potencial do dreno, sem mica. P = 1,14 W, Tj ≈ 67 °C com o FK 224 (RθJC = 5 °C/W do datasheet TO-220FP + RθCS 1 + RθSA 18 °C/W). Substitutos: IPA65R400CE, FCPF190N65S3"),
 ("HS1", 1, "Dissipador perfil U TO-220, 18 C/W, parafusado M3, com pinos de solda", "FK 224 SA 220 1 (25 × 8,3 × 25,4 mm)", "Fischer Elektronik", "FK 224 SA 220 1", "Farnell 4621116 / RS 504-0621", "Potencia primaria", 1.60, 1.10, "Rev. B1: os dissipadores de clip de mola (574502B, 5768) não prendem o TO-220FP; parafuso M3 + arruela + pasta térmica"),
 ("ISO1", 0, "Kit isolador TO-220 (mica + bucha) - nao necessario com Q1 em TO-220FP", "mica TO-220", "Aavid/Boyd", "4880G", "Mouser 532-4880G", "Potencia primaria", 0.30, 0.18, "Rev. B: quantidade 0; manter so se Q1 voltar a TO-220 metalico"),
 ("R9,R10", 2, "Resistor de sensoriamento 0,68 ohm 1 W (2 em paralelo)", "0,68 ohm 5 % 1 W", "TE Connectivity", "ROX1SJR68", "TE ROX", "Potencia primaria", 0.15, 0.09, "2 x 0,68 ohm em paralelo = 0,34 ohm"),
 ("R7", 1, "Resistor de gate 10 ohm 1/4 W", "10 ohm 5 %", "Yageo", "CFR-25JB-52-10R", "Mouser 603-CFR-25JB-52-10R", "Comando UC3845", 0.02, 0.01, ""),
 ("D3", 1, "Diodo de descarga do gate", "1N4148", "onsemi", "1N4148", "Mouser 512-1N4148", "Comando UC3845", 0.05, 0.02, ""),
 ("R8", 1, "Resistor gate-source 10 kohm", "10 kohm 5 %", "Yageo", "CFR-25JB-52-10K", "Mouser 603-CFR-25JB-52-10K", "Comando UC3845", 0.02, 0.01, ""),
 ("T1", 1, "Transformador flyback E-30/15/14 (ferrite IP12R), Lp = 299 uH, Np 30 / Ns 5 / Naux 7, entreferro total 0,46 mm (espaçador de 0,23 mm, ou ≈ 0,56 mm só na perna central com espraiamento; ajustar por Lp)", "núcleo NEE-30/15/14 IP12R (2 pc, empilhamento duplo do 30/15/7) + carretel horizontal 12 pinos (6+6, passo 5 mm, fileiras a 23 mm) + 2 presilhas", "Thornton (BR)", "NEE-30/15/14-IP12R + CNEE-30/15/14-12P [conferir carretel/pinos]", "Thornton / lojas BR (Eletrodex, Soldafria) [carretel de distribuidor não verificado]", "Transformador", 4.50, 3.10, "Rev. B1 (núcleo disponível): 30/5/7 espiras, B = 0,17 T nominal; no limite de corrente 0,31 T (Ae 122 mm²) / 0,38 T (A_mín ≈ 98 mm²) < 0,39 T. A_L alvo 333 nH (ou NEE-30/15/14-325-IP12R já com gap, Lp ≈ 292 µH). Conferir o carretel comprado contra o footprint do T1 (nº de pinos, passo, distância entre fileiras)."),
 ("T1w", 1, "Fio esmaltado 23 AWG (primário e secundário) + 28 AWG (auxiliar)", "~8 m de 23 AWG + 1 m de 28 AWG", "diversos", "-", "lojas BR", "Transformador", 0.80, 0.45, "Cálculo: lt = 6,7 cm/espira → primário 30 × 1 fio = 2,0 m, secundário 5 esp. × 5 fios = 1,7 m, auxiliar 7 esp. = 0,5 m, + terminais ≈ 5,5 m de 23 AWG; sobra para errar uma camada"),
 ("T1i", 1, "Isolação do transformador: fita de poliéster 3 camadas entre primário e secundário + fita de margem 3 mm nas bordas do carretel (ou fio TIW no secundário)", "fita poliéster 10 mm + fita de margem 3 mm", "3M / diversos", "3M 1350F-1 (ou equivalente)", "lojas BR", "Transformador", 1.00, 0.50, "Rev. B1: isolação reforçada primário/secundário (IEC 62368-1) dentro do T1"),
 ("D1", 1, "Diodo Schottky duplo 150 V / 2x10 A TO-220", "STPS20150CT", "STMicroelectronics", "STPS20150CT", "Mouser 511-STPS20150CT", "Secundario", 1.10, 0.70, "Classe 150 V: simulado ≤ 89 V de pico reverso com a oscilação e Llk de 3 % (59 % de 150 V). P = 2,08 W; Tj ≈ 83 °C com o FK 224 e mica + pasta (RθCS = 1,5 °C/W)"),
 ("HS2", 1, "Dissipador perfil U TO-220, 18 C/W, parafusado M3, com pinos de solda", "FK 224 SA 220 1 (25 × 8,3 × 25,4 mm)", "Fischer Elektronik", "FK 224 SA 220 1", "Farnell 4621116 / RS 504-0621", "Secundario", 1.60, 1.10, "Rev. B1: a aba do D1 é o catodo (+12 V): mica + bucha entre D1 e o dissipador"),
 ("ISO2", 1, "Kit isolador TO-220 (mica + bucha) para D1", "mica TO-220", "Aavid/Boyd", "4880G", "Mouser 532-4880G", "Secundario", 0.30, 0.18, "isola a aba (catodo) do D1 do dissipador"),
 ("R15", 1, "Resistor RC do diodo 15 ohm 2 W (em pé)", "15 ohm 5 % 2 W", "Vishay", "PR02000201509JR500", "Mouser série PR02", "Secundario", 0.18, 0.10, "P = C·V²·fs = 0,77 W em 264 V~ (snubber.py; simulado 0,59 W) < 2 W"),
 ("C9", 1, "Capacitor de filme RC do diodo 2,2 nF / 250 V", "2,2 nF 250 V PP, passo 5 mm", "WIMA", "FKP2F012201D00JSSD", "Digi-Key 1928-1258-ND", "Secundario", 0.30, 0.16, "Rev. B1: 250 V (simulado 86-89 V)"),
 ("C10,C11,C12", 3, "Capacitor eletrolitico baixo ESR 1000 uF / 25 V", "Rubycon ZLH 1000 uF 25 V, 10x23", "Rubycon", "25ZLH1000MEFC10X23", "Mouser série ZLH", "Secundario", 0.55, 0.32, ""),
 ("L2", 1, "Indutor do pos-filtro 3,3 uH / 3,6 A", "3,3 uH radial Ø 9 mm, passo 5 mm, Isat 11,3 A, DCR 27 mohm máx.", "Bourns", "RLB0914-3R3ML", "Mouser 652-RLB0914-3R3ML", "Secundario", 0.35, 0.22, "Rev. B1: footprint Ø 9,5 mm passo 5 mm; perda 0,24 W a 3 A (DCR 27 mΩ)"),
 ("C13", 1, "Capacitor eletrolitico 470 uF / 25 V", "Rubycon ZLH 470 uF 25 V, 10x12,5", "Rubycon", "25ZLH470MEFC10X12.5", "Mouser 232-25ZLH470MEFC10X1", "Secundario", 0.40, 0.24, ""),
 ("J2", 1, "Borne a parafuso 2 vias 5,08 mm (saida 12 V)", "MKDS 1,5/2-5,08 (passo 5,08; o 1715022 é passo 5,0)", "Phoenix Contact", "1715721", "Mouser 651-1715721", "Secundario", 0.80, 0.55, ""),
 ("U1", 1, "Controlador PWM modo corrente", "UC3845BN DIP-8 (versão B: corrente de partida ≤ 0,5 mA)", "STMicroelectronics (ou onsemi UC3845BNG)", "UC3845BN", "Mouser 511-UC3845BN", "Comando UC3845", 0.85, 0.50, "Obrigatória a versão B: com R3+R4 = 164 kΩ o UC3845 sem B (1 mA) não parte a 90 V~"),
 ("U1s", 1, "Soquete DIP-8", "DIP-8", "diversos", "-", "LCSC / lojas BR", "Comando UC3845", 0.15, 0.08, ""),
 ("R12", 1, "Resistor RT 6,04 kohm 1 %", "6,04 kohm 1 %", "Yageo", "MFR-25FBF52-6K04", "Mouser 603-MFR-25FBF52-6K04", "Comando UC3845", 0.03, 0.015, ""),
 ("C4", 1, "Capacitor CT 2,2 nF C0G/NP0, passo 5 mm", "2,2 nF 50 V C0G", "TDK", "FG28C0G1H222JNT06", "Digi-Key 445-173487-1-ND", "Comando UC3845", 0.20, 0.10, "Rev. B1: série de passo 5 mm"),
 ("R11", 1, "Resistor do filtro de CS 1 kohm", "1 kohm 5 %", "Yageo", "CFR-25JB-52-1K", "Mouser 603-CFR-25JB-52-1K", "Comando UC3845", 0.02, 0.01, "Rev. B1: 330 → 1 kΩ (τ = 100 ns contra o pico de corrente no ligamento)"),
 ("C3", 1, "Capacitor do filtro de CS 100 pF C0G, passo 5 mm", "100 pF 50 V C0G", "TDK", "FG28C0G1H101JNT06", "Digi-Key 445-173472-1-ND", "Comando UC3845", 0.15, 0.08, ""),
 ("C6", 1, "Capacitor de desacoplamento 100 nF X7R, passo 5 mm", "100 nF 50 V X7R", "KEMET", "C322C104K5R5TA", "Digi-Key 399-4329-ND / Farnell 1457699", "Comando UC3845", 0.12, 0.06, "junto aos pinos 7 e 5 do UC3845"),
 ("C7", 1, "Capacitor do VREF 1 uF X7R, passo 5 mm", "1 uF 50 V X7R", "KEMET", "C322C105K5R5TA", "Digi-Key 399-17991-ND", "Comando UC3845", 0.20, 0.10, "Sem estoque na Digi-Key em 30/11 (prazo de 26 semanas): aceita qualquer X7R 1 uF / 50 V radial de passo 5 mm com corpo até 5,5 × 3,5 mm. O C330C105K5R5TA (7,1 × 4,1 mm) fica justo ao lado do R14."),
 ("C5", 1, "Capacitor do VCC 220 uF / 35 V", "220 uF 35 V 105 C", "Panasonic", "EEU-FR1V221", "Mouser 667-EEU-FR1V221", "Comando UC3845", 0.30, 0.16, ""),
 ("D4", 1, "Diodo do auxiliar 400 V / 1 A ultrarrapido", "UF4004", "Vishay", "UF4004-E3/54", "Mouser 625-UF4004-E3", "Comando UC3845", 0.18, 0.08, ""),
 ("R13", 1, "Resistor serie do auxiliar 47 ohm", "47 ohm 5 % 1/4 W", "Yageo", "CFR-25JB-52-47R", "Mouser 603-CFR-25JB-52-47R", "Comando UC3845", 0.02, 0.01, "Rev. B1: 100 → 47 Ω (VCC ≥ 12,2 V simulado com 5 % de carga)"),
 ("R14", 1, "Resistor de pull-up do COMP 1,5 kohm", "1,5 kohm 5 %", "Yageo", "CFR-25JB-52-1K5", "Mouser 603-CFR-25JB-52-1K5", "Realimentacao", 0.02, 0.01, "Rev. B1 (27/11): 4,7 k → 1,5 k junto com R19 e C8 (o opto precisa absorver a corrente de fonte do amplificador de erro, ~1 mA, com VFB aterrado); mesmo ganho de malha"),
 ("C8", 1, "Capacitor do COMP 3,3 nF C0G, passo 5 mm", "3,3 nF 50 V C0G", "TDK", "FG28C0G1H332JNT06", "Digi-Key 445-173494-1-ND", "Realimentacao", 0.15, 0.08, "Rev. B1 (27/11): 1 nF → 3,3 nF (polo R14·C8 mantido em ~32 kHz)"),
 ("U3", 1, "Optoacoplador, terminais de 400 mil (8,6 mm entre ilhas), rank de CTR A", "LTV-817M rank A (CTR 80-160 %)", "Lite-On", "LTV-817M-A", "TME / Future Electronics (a Digi-Key só tem o LTV-817M sem rank)", "Realimentacao", 0.40, 0.22, "Rank A (CTR 0,8-1,6, Lite-On DS-70-96-0016): a malha foi projetada e simulada com CTR 0,5-1,6 (MF ≥ 86°, MG ≥ 9 dB). Com o rank B (CTR até 2,6) a MG cai para 5,0 dB (< 6 dB, compensador.py). Não comprar rank B/C/D. Opção M (400 mil): 6,4 mm entre primário e secundário"),
 ("U2", 1, "Referencia ajustavel 2,5 V", "TL431ACLPR TO-92 (terminais dobrados, passo 2,54)", "Texas Instruments", "TL431ACLPR", "Mouser 595-TL431ACLP", "Realimentacao", 0.30, 0.12, ""),
 ("R16", 1, "Resistor divisor Ra 9,53 kohm 1 %", "9,53 kohm 1 %", "Yageo", "MFR-25FBF52-9K53", "Mouser 603-MFR-25FBF52-9K53", "Realimentacao", 0.03, 0.015, ""),
 ("R17", 1, "Resistor divisor Rb 2,49 kohm 1 %", "2,49 kohm 1 %", "Yageo", "MFR-25FBF52-2K49", "Mouser 603-MFR-25FBF52-2K49", "Realimentacao", 0.03, 0.015, ""),
 ("R18", 1, "Resistor do compensador Rz 21,5 kohm 1 %", "21,5 kohm 1 %", "Yageo", "MFR-25FBF52-21K5", "Mouser 603-MFR-25FBF52-21K5", "Realimentacao", 0.03, 0.015, ""),
 ("C14", 1, "Capacitor do compensador Cz 270 nF filme poliéster, passo 5 mm", "0,27 uF 63 V filme MKT, passo 5 mm", "TDK/EPCOS", "B32529C0274J000 (ou Vishay BFC237011274, em estoque)", "Digi-Key BC1629-ND (Vishay) / Arrow (TDK)", "Realimentacao", 0.25, 0.14, "Rev. B1: filme no lugar de X7R (capacitância estável). WIMA MKS2 só tem série E6: se usar 0,33 uF (MKS2C033301C00), fz cai 18 %"),
 ("R19", 1, "Resistor do LED do opto 866 ohm 1 %", "866 ohm 1 %", "Yageo", "MFR-25FBF52-866R", "Mouser 603-MFR-25FBF52-866R", "Realimentacao", 0.03, 0.015, "Rev. B1 (27/11): 2,74 k → 866 Ω: I_LED disponível 8,4 mA contra 6,3 mA necessários com o CTR mínimo do rank A (antes 1,85 mA contra 3,3 mA)"),
 ("R20", 1, "Resistor de polarizacao do TL431 1 kohm", "1 kohm 5 %", "Yageo", "CFR-25JB-52-1K", "Mouser 603-CFR-25JB-52-1K", "Realimentacao", 0.02, 0.01, ""),
 ("TP1-TP11", 11, "Ponto de teste (terminal PTH)", "Keystone 5000 ou pino de header", "Keystone", "5000", "Mouser 534-5000", "Mecanica", 0.20, 0.10, "opcional: pino de header"),
 ("H1-H4", 4, "Espacador M3 x 10 mm + parafuso e porca", "M3", "diversos", "-", "lojas BR", "Mecanica", 0.15, 0.08, ""),
]

PCB_BLOCO = "PCI (face simples, 110x100 mm, fenolite FR-2 1,6 mm)"


def main():
    rows = []
    t1 = t100 = 0.0
    bloco = {}
    for refs, q, desc, val, fab, pn, dist, bl, p1, p100, obs in B:
        c1, c100 = q * p1, q * p100
        t1 += c1
        t100 += c100
        b = bloco.setdefault(bl, [0.0, 0.0, 0])
        b[0] += c1
        b[1] += c100
        b[2] += q
        rows.append([refs, q, desc, val, fab, pn, dist, bl, f"{p1:.2f}", f"{p100:.3f}", f"{c1:.2f}", f"{c100:.2f}", obs])
    pcb1, pcb100 = PCB_5 / 5, PCB_100 / 100
    bloco[PCB_BLOCO] = [pcb1, pcb100, 1]
    rows.append(["PCB", 1, "Placa de circuito impresso face simples, fenolite FR-2 1,6 mm, cobre 35 um, 110 x 100 mm, sem máscara (estanhada ou envernizada)", "fonte_flyback_12V3A (gerbers/ B.Cu + furação)", "fornecedor nacional ou corrosão no laboratório", "-",
                 "cotacao on-line com os Gerbers", PCB_BLOCO, f"{pcb1:.2f}", f"{pcb100:.3f}", f"{pcb1:.2f}", f"{pcb100:.2f}", f"5 pc = US$ {PCB_5:.0f} com frete; 100 pc = US$ {PCB_100:.0f}"])
    t1 += pcb1
    t100 += pcb100
    hdr = ["Refs", "Qtd", "Descricao", "Valor / especificacao", "Fabricante", "Part number", "Distribuidor / codigo", "Bloco",
           "US$ unit. (1)", "US$ unit. (100)", "US$ total (1 un.)", "US$ total (100 un., por fonte)", "Observacao"]
    with open(HERE / "BOM.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(hdr)
        w.writerows(rows)
        w.writerow([])
        w.writerow(["TOTAL por fonte", "", "", "", "", "", "", "", "", "", f"{t1:.2f}", f"{t100:.2f}",
                    f"R$ {t1 * USD_BRL:.2f} (1 un.) / R$ {t100 * USD_BRL:.2f} (100 un.) a US$ 1 = R$ {USD_BRL:.2f}"])
    with open(HERE / "custo.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Bloco", "Itens", "US$ (1 un.)", "US$ (100 un.)", "% (1 un.)", "R$ (1 un.)", "R$ (100 un.)"])
        for bl, (c1, c100, q) in sorted(bloco.items(), key=lambda kv: -kv[1][0]):
            w.writerow([bl, q, f"{c1:.2f}", f"{c100:.2f}", f"{100 * c1 / t1:.1f}", f"{c1 * USD_BRL:.2f}", f"{c100 * USD_BRL:.2f}"])
        w.writerow(["TOTAL", sum(b[2] for b in bloco.values()), f"{t1:.2f}", f"{t100:.2f}", "100", f"{t1 * USD_BRL:.2f}", f"{t100 * USD_BRL:.2f}"])
    md = ["# Lista de materiais e custo", "",
          f"Orçamento de engenharia em US$: preços herdados da A e provisões B para componentes trocados, sem cotação de compra; cambio adotado US$ 1 = R$ {USD_BRL:.2f}.", "",
          "| Bloco | Itens | US$ (1 un.) | US$ (100 un.) | % |", "|---|---|---|---|---|"]
    for bl, (c1, c100, q) in sorted(bloco.items(), key=lambda kv: -kv[1][0]):
        md.append(f"| {bl} | {q} | {c1:.2f} | {c100:.2f} | {100 * c1 / t1:.1f} |")
    md.append(f"| **Total por fonte** | {sum(b[2] for b in bloco.values())} | **{t1:.2f}** (R$ {t1 * USD_BRL:.0f}) | **{t100:.2f}** (R$ {t100 * USD_BRL:.0f}) | 100 |")
    md += ["", "## BOM completa", "", "| Refs | Qtd | Descricao | Part number | Fabricante | Distribuidor | US$ un. (1) | US$ un. (100) | Obs. |",
           "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[5]} | {r[4]} | {r[6]} | {r[8]} | {r[9]} | {r[12]} |")
    (HERE / "custo.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    json.dump(dict(total_1=t1, total_100=t100, usd_brl=USD_BRL, n_itens=len(rows),
                   blocos={k: dict(usd1=v[0], usd100=v[1], itens=v[2]) for k, v in bloco.items()}),
              open(HERE / "custo.json", "w"), indent=1)
    print(f"itens: {len(rows)}  total 1 un.: US$ {t1:.2f} (R$ {t1 * USD_BRL:.0f})  100 un.: US$ {t100:.2f}/un. (R$ {t100 * USD_BRL:.0f})")
    for bl, (c1, c100, q) in sorted(bloco.items(), key=lambda kv: -kv[1][0]):
        print(f"  {bl:45} {c1:6.2f}  {c100:6.2f}  {100 * c1 / t1:5.1f} %")


if __name__ == "__main__":
    main()