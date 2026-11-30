"""Especificação mínima de cada componente (para separar peças do estoque e aceitar substitutos).

Os números saem das contas de 02_Calculos/verificacao_blocos.py (pior caso: 90 V~ para corrente, 264 V~ para tensão, Ta = 40 °C)
e do critério de projeto de tensão ≤ 80 % da nominal (a Aula 03 manda pré-escolher pela tensão e corrente; o limite de T_j é o da Aula 02, slide 71). Chave: referência como na BOM (05_BOM_Custo/BOM.csv).
Cada entrada: (bloco, o que o circuito exige, alternativas aceitáveis / cuidados).
"""

SPEC = {
    # 1. Entrada e proteções
    "J1": (1, "Borne 2 vias, passo 5,08 mm · ≥ 1 A · ≥ 300 V~", "Qualquer borne de placa de passo 5,08 mm (corrente real 0,9 A)."),
    "F1": (1, "Fusível de ação lenta (T) 2 A · ≥ 300 V~ · I²t ≥ 4 A²s · formato TR5 (passo 5,08 mm)",
           "T 2 A de 250 V~ serve se o ensaio ficar em até 250 V~. T 1,6 A ou T 2,5 A também ficam na faixa de 2–3 × 0,9 A. "
           "Fusível de vidro 5 × 20 mm só com porta-fusível externo (a placa tem furação de TR5)."),
    "F1h": (1, "Soquete TR5, passo 5,08 mm", "Ou soldar o fusível direto nas ilhas (obrigatório acima de 250 V~)."),
    "RT1": (1, "NTC 10 Ω (±20 %) a 25 °C · energia ≥ 13 J · ≥ 1 A em regime · terminais ≤ 1 mm, passo 7,8 mm",
            "NTC de 8–15 Ω com ≥ 13 J (disco de 10–13 mm). Com NTC de menos energia (ex.: 10 J), ligar a frio só até ≈ 230 V~."),
    "RV1": (1, "Varistor ≥ 275 V~ (V<sub>1mA</sub> ≈ 430 V) · disco ≥ 10 mm · passo 7,5 mm",
            "Varistor de 275–300 V~, disco de 10 a 14 mm (07D/10D/14D). Não usar 250 V~ ou menos (conduziria em 264 V~)."),
    # 2. Filtro de EMI
    "CX1": (2, "Capacitor classe X2 · 100–470 nF · ≥ 275 V~ · passo 15 mm", "Qualquer X2 de 275–310 V~ nessa faixa (com o mesmo passo ou terminais dobráveis)."),
    "CX2": (2, "Capacitor classe X2 · 47–220 nF · ≥ 275 V~ · passo 10 mm", "Qualquer X2 de 275–310 V~. Não usar capacitor comum (só X2 pode ficar na rede)."),
    "L1": (2, "Choke de modo comum · 2 × ≥ 5 mH · ≥ 1 A rms · ≥ 250 V~", "Choke de 5–20 mH e 1–2 A. Conferir a pinagem com o footprint (RN214)."),
    "R1": (2, "470 kΩ · ¼ W · tensão de trabalho ≥ 200 V (são 2 em série)", "330 k–1 MΩ cada (descarga dos X2 abaixo de 60 V em ≤ 2 s exige R1 + R2 ≤ 3,4 MΩ)."),
    "R2": (2, "470 kΩ · ¼ W · tensão de trabalho ≥ 200 V", "Igual ao R1."),
    "CY1": (2, "Capacitor classe Y1 · ≤ 2,2 nF · ≥ 250 V~", "Só Y1 (isolação reforçada). Y2 não serve entre primário e secundário. Até 2,2 nF para a fuga ficar abaixo de 0,25 mA."),
    # 3. Retificador e barramento
    "BR1": (3, "Ponte ≥ 600 V · ≥ 1 A médio · I<sub>FSM</sub> ≥ 40 A · encapsulamento GBU (em linha)",
            "Pontes de 600–1000 V e 2–6 A (KBP, GBU, KBL, W06/W08) servem eletricamente; o footprint é GBU em linha. 4 diodos 1N4007 também retificam (I<sub>FSM</sub> 30 A, abaixo dos 37 A do pior caso de ligação: aceitável só para teste)."),
    "C1": (3, "Eletrolítico ≥ 130 µF · ≥ 400 V · 105 °C · ripple ≥ 0,9 A (120 Hz) · Ø 18 mm, passo 7,5 mm",
           "120–220 µF / 400–450 V. Com 100 µF o vale em 90 V~ cai abaixo do usado no projeto do T1 (ensaiar só de 127 V~ para cima)."),
    # 4. Partida
    "R3": (4, "82 kΩ · ≥ 0,5 W (dissipa 0,39 W) · tensão ≥ 200 V", "68–110 kΩ de 1 W (R3 + R4 entre 136 e 230 kΩ com o UC3845B)."),
    "R4": (4, "82 kΩ · ≥ 0,5 W · tensão ≥ 200 V", "Igual ao R3."),
    "C5": (4, "Eletrolítico 47–220 µF · ≥ 25 V", "Valor menor parte mais rápido; abaixo de 47 µF o VCC pode cair no UVLO antes do auxiliar assumir."),
    "C6": (4, "Cerâmico 100 nF · ≥ 25 V · X7R", "Qualquer cerâmico de 100 nF (multicamada) junto aos pinos 7 e 5 do U1."),
    "D4": (4, "Diodo ultrarrápido · ≥ 200 V · t<sub>rr</sub> ≤ 100 ns · ≥ 0,5 A", "UF4002 a UF4007, BYV26, MUR120/MUR160. Não usar 1N4004 (lento)."),
    "R13": (4, "47 Ω · ¼ W", "33–68 Ω (define o hiccup em curto; fora disso, conferir o ensaio de curto)."),
    "T1": (9, "Ver bloco 9: núcleo E-30/15/14, N<sub>p</sub>/N<sub>s</sub>/N<sub>aux</sub> = 30/5/7, L<sub>p</sub> = 299 µH ±10 %", "Enrolado por nós; o núcleo pode ser de outro ferrite de potência (IP12R, N87, 3C90, PC40)."),
    # 5. Controlador
    "U1": (5, "UC3845**B** (DIP-8) · I<sub>start</sub> ≤ 0,5 mA · UVLO 8,4/7,6 V · D<sub>máx</sub> < 50 %",
           "UC3845A ou UC3845 sem letra: I<sub>start</sub> até 1 mA, então R3 + R4 ≤ 116 kΩ (ex.: 2 × 56 kΩ / 1 W). "
           "UC3843 não serve (deixa D passar de 50 %); UC3842/UC3844 não servem (UVLO de 16 V, acima do auxiliar)."),
    "U1s": (5, "Soquete DIP-8", "Opcional (facilita trocar o CI)."),
    "R12": (5, "6,04 kΩ 1 % (filme metálico)", "6,2 kΩ dá f<sub>s</sub> ≈ 63 kHz; 5,6 kΩ dá ≈ 70 kHz. Ambos aceitáveis (o T1 foi feito para 65 kHz)."),
    "C4": (5, "2,2 nF · cerâmico C0G/NP0 (ou filme) · ≥ 50 V", "Não usar X7R/Y5V (a frequência variaria com temperatura)."),
    "C7": (5, "1 µF · ≥ 16 V · cerâmico X7R", "0,47–2,2 µF."),
    # 6. Chave
    "Q1": (6, "MOSFET canal N · V<sub>DSS</sub> ≥ 650 V · R<sub>DS(on)</sub> ≤ 0,6 Ω · I<sub>D</sub> ≥ 5 A · Q<sub>g</sub> ≤ 40 nC · V<sub>GS,máx</sub> ≥ 20 V · TO-220",
           "Outro MOSFET de 650–800 V nessa faixa. Se for TO-220 com aba metálica (não isolado), usar mica e bucha (aba = dreno, até 480 V). MOSFET de 600 V não tem a margem de 80 %."),
    "HS1": (6, "Dissipador TO-220 · R<sub>θSA</sub> ≤ 64 K/W (Q1 dissipa 1,1 W; T<sub>j</sub> ≤ 0,8·150 = 120 °C, Aula 02) · cabe no footprint de 25 × 8,3 mm",
            "Qualquer dissipador TO-220 de até 64 K/W que caiba na área e prenda o Q1 (quanto menor, mais folga; sem dissipador o Q1 fica a 111 °C, só 9 °C abaixo do limite, por isso o dissipador é mantido)."),
    "ISO1": (6, "Mica/pad isolante TO-220 + bucha", "Só se o Q1 não for de encapsulamento isolado (FP)."),
    "R7": (6, "10 Ω · ¼ W", "4,7–22 Ω."),
    "D3": (6, "1N4148 (sinal, rápido)", "1N4148/1N914 ou Schottky de 1 A (1N5819, exige footprint maior)."),
    "R8": (6, "10 kΩ · ¼ W", "4,7–47 kΩ."),
    # 7. Sensor de corrente
    "R9": (7, "0,68 Ω · ≥ 0,5 W · filme/óxido metálico (não fio)", "R9 ∥ R10 = 0,30–0,36 Ω (ex.: 2 × 0,62–0,75 Ω, ou 1 × 0,33 Ω / 1 W). Resistor de fio tem indutância e distorce o sinal."),
    "R10": (7, "0,68 Ω · ≥ 0,5 W · filme/óxido metálico", "Igual ao R9."),
    "R11": (7, "1 kΩ · ¼ W", "470 Ω–1,5 kΩ (com C3, τ ≈ 50–150 ns)."),
    "C3": (7, "100 pF · C0G/NP0 · ≥ 50 V", "68–150 pF cerâmico C0G."),
    # 8. Grampo
    "R5": (8, "18 kΩ · ≥ 2 W (3 W recomendado) · tensão ≥ 200 V", "R5 ∥ R6 = 8–10 kΩ com potência total ≥ 4 W (ex.: 1 × 8,2–10 kΩ / 5 W). Montar afastado da placa."),
    "R6": (8, "18 kΩ · ≥ 2 W", "Igual ao R5."),
    "C2": (8, "Filme (polipropileno/poliéster) 17–47 nF · ≥ 400 V CC", "Filme de 22–47 nF / 400–630 V. Cerâmico só se for de alta tensão (≥ 1 kV)."),
    "D2": (8, "Diodo ultrarrápido · ≥ 800 V · t<sub>rr</sub> ≤ 100 ns · ≥ 1 A", "UF4006/UF4007, MUR180/MUR1100, BYV26E. Não usar 1N4007 (lento)."),
    # 10. Retificador de saída
    "D1": (10, "Schottky · V<sub>RRM</sub> ≥ 110 V · I<sub>F(AV)</sub> ≥ 10 A (total) · TO-220 duplo catodo comum",
           "Schottky de 100–200 V e 10–30 A, TO-220 (ex.: família xx20100CT, xx20150CT, xx30150CT). Conferir pinagem: anodos nos pinos 1 e 3, catodo no 2 e na aba."),
    "HS2": (10, "Dissipador TO-220 · R<sub>θSA</sub> ≤ 45 K/W (D1 dissipa 2,1 W; T<sub>j</sub> ≤ 0,8·175 = 140 °C, Aula 02) · footprint 25 × 8,3 mm", "Qualquer dissipador TO-220 de até 45 K/W (com mica)."),
    "ISO2": (10, "Mica/pad isolante TO-220 + bucha (aba do D1 = +12 V)", "Obrigatório se o dissipador encostar em outra parte do circuito."),
    "R15": (10, "15 Ω · 2 W", "10–33 Ω / 2 W."),
    "C9": (10, "2,2 nF · ≥ 200 V · filme ou cerâmico C0G", "1–3,3 nF / ≥ 200 V."),
    # 11. Filtro de saída
    "C10": (11, "Eletrolítico baixa RSE · 1000 µF · ≥ 16 V (25 V recomendado) · RSE ≤ 25 mΩ · ripple ≥ 1,5 A · Ø 10 mm, passo 5 mm",
            "3 × 680–1500 µF de baixa RSE (séries para fonte chaveada: ZLH, ZLJ, FR, FM, KZE...). Eletrolítico comum tem RSE alta e esquenta."),
    "C11": (11, "Igual ao C10", "Igual ao C10."),
    "C12": (11, "Igual ao C10", "Igual ao C10."),
    "L2": (11, "Indutor 2,2–4,7 µH · I<sub>sat</sub> ≥ 5 A · I<sub>rms</sub> ≥ 3 A", "Opcional: pode ser substituído por um jumper (o ripple sobe para ≈ 90 mV)."),
    "C13": (11, "Eletrolítico baixa RSE 220–470 µF · ≥ 16 V", "Opcional junto com o L2."),
    "J2": (11, "Borne 2 vias, passo 5,08 mm · ≥ 3 A", "Qualquer borne de placa de passo 5,08 mm."),
    # 12. Realimentação
    "U2": (12, "TL431 (±1 % ou ±0,5 %) · TO-92", "TL431A, TL431B, KA431, AZ431. Atenção: a pinagem do TO-92 muda entre fabricantes. A placa segue a do TL431 da TI (encapsulamento LP, footprint TL431_TI_LP): conferir catodo, anodo e REF no datasheet da peça antes de soldar."),
    "U3": (12, "Optoacoplador com CTR 80–160 % (rank A) · isolação ≥ 3750 V<sub>rms</sub> · DIP-4",
           "PC817A, LTV-817A, EL817A. Rank B/C (CTR maior) funciona, mas a margem de ganho cai para ≈ 5 dB. CNY17 também serve com R19 refeito."),
    "R16": (12, "9,53 kΩ 1 %", "Qualquer par com R16/R17 = 3,83 ± 1 % (ex.: 10 kΩ / 2,61 kΩ). 5 % muda V<sub>o</sub> em até ±0,4 V."),
    "R17": (12, "2,49 kΩ 1 %", "Ver R16."),
    "R18": (12, "21,5 kΩ 1 %", "20–22 kΩ."),
    "C14": (12, "270 nF · filme · ≥ 25 V", "220–330 nF de filme (poliéster). Evitar cerâmico X7R."),
    "R19": (12, "866 Ω 1 %", "820 Ω ou 910 Ω (5 %). Não voltar aos 2,74 kΩ antigos: o opto não regularia com CTR mínimo."),
    "R14": (12, "1,5 kΩ", "1,2–1,8 kΩ, mantendo R14/R19 ≈ 1,7."),
    "C8": (12, "3,3 nF · C0G/NP0 ou filme · ≥ 25 V", "2,7–4,7 nF."),
    "R20": (12, "1 kΩ · ¼ W", "820 Ω–1,2 kΩ."),
}
