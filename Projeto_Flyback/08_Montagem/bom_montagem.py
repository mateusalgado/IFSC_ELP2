"""BOM da montagem do protótipo (rev. B5, 14/12/2026): para cada posição, a peça do projeto (05_BOM_Custo/BOM.csv, rev. B1),
a peça que vai na placa e a situação (em mãos, comprar, confirmar). O esquemático e a placa da rev. B5 já trazem estes valores
(04_KiCad/gera_sch.py, VAL.update), o C1 de 22 mm e as ilhas de passo alternativo. Os arquivos mantêm o nome B2.
Saída: BOM_MONTAGEM_B2.csv e BOM_MONTAGEM_B2.md
Uso: python bom_montagem.py
"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
bom = [r for r in csv.DictReader(open(HERE.parent / "05_BOM_Custo" / "BOM.csv", encoding="utf-8-sig"), delimiter=";")
       if r["Refs"] and not r["Refs"].startswith("TOTAL")]

MAO, COMPRA, FINAL, CONF = "em mãos", "comprar", "em mãos para os testes; comprar para a versão final", "em mãos; confirmar"
# ref: (peça na montagem, situação, observação). Refs ausentes: peça do projeto, situação "comprar".
AB = {
    "J1": ("borne 2 vias 5,08 mm", MAO, ""),
    "J2": ("borne 2 vias 5,08 mm", MAO, ""),
    "F1": ("F2,5AL250V (rápido, 250 V) em porta-fusível no cabo", FINAL,
           "Nos testes, só em 127 e 220 V~. Versão final: TR5 T 2 A ≥ 300 V no soquete da placa."),
    "F1h": ("soquete TR5", COMPRA, "Junto com o fusível da versão final."),
    "RV1": ("07D431K (disco 7 mm)", MAO, "Abrir as pernas até o passo de 7,5 mm da placa."),
    "RT1": ("NTC 10D-11", FINAL,
            "Com o C1 de 220 µF: 127 V~ tranquilo; 220 V~ no limite (esperar ~2 min entre partidas). "
            "264 V~: NTC de ≥ 20 J (10D-20) ou C1 de 150 µF."),
    "CX1": ("0,22 µF X2 275 V~", CONF, "Placa B5: duas ilhas, para passo de 15 mm ou de 22,5 mm. Só conferir se é um dos dois."),
    "CX2": ("68 nF X2 MKP62", CONF, "Placa B5: duas ilhas, para passo de 10 mm ou de 15 mm. 68 nF em vez de 100 nF: filtro diferencial um pouco menor."),
    "L1": ("choke 1708V4 (2 × 10 mH), corpo 17 × 19 mm", CONF,
           "Placa B5: ilhas largas de 4,0 × 5,1 mm em torno de 10 × 12,5 mm (aceitam 8 a 12 mm entre os enrolamentos e 9,5 a 15,5 mm "
           "ao longo deles); furar onde o pino cair. Cada enrolamento fica no sentido de 12,5 mm (do CX1 para o CX2): conferir com o "
           "multímetro, ≤ 0,5 Ω por enrolamento."),
    "CY1": ("não montado nos testes", FINAL, "Versão final: Y1 2,2 nF (222M Y1). O MKP62 é X2 e não serve como Y."),
    "R1,R2": ("470 kΩ", MAO, ""),
    "BR1": ("GBU08L", CONF, "Confirmar tensão ≥ 600 V na folha de dados do fabricante."),
    "C1": ("220 µF / 450 V, Ø 22 mm, passo 10 mm", MAO, "Placa B2 refeita para Ø 22 mm (ilhas com furo de 2 mm)."),
    "R3,R4": ("82 kΩ", CONF, "Precisam ser de 1 W (corpo ~10 mm). Se forem de 1/4 W: comprar 2 × 82 kΩ 1 W. "
              "Placa B5: R3 em pé junto ao +BULK, R4 deitado (passo 12,7 mm) ao lado do C5."),
    "D2": ("UF4007", MAO, ""),
    "C2": ("33 nF / 1600 V", CONF, "Placa B5: duas ilhas, para passo de 15 mm ou de 20 mm; corpo de até 7 mm de espessura entre a borda e R5/R6."),
    "R5,R6": ("18 kΩ 3 W", COMPRA, ""),
    "Q1": ("6R190P6 (Infineon, 600 V)", FINAL,
           "Só em 127 e 220 V~, sem ensaio de curto. Aba de metal (IPP): mica + bucha. "
           "Versão final e 264 V~: STF13N65M2."),
    "HS1": ("FK 224 SA 220 1", COMPRA, "Espaço na placa: 27,4 × 9,7 mm (perfil U de 25 × 8,3 mm); os vizinhos (R9, R10, R8, D3, R7, D4) ficam fora desse contorno."),
    "ISO1": ("mica + bucha TO-220", COMPRA, "Só se o 6R190P6 for IPP (aba de metal)."),
    "R9,R10": ("0,68 Ω 1 W", MAO, ""),
    "R7": ("10 Ω", MAO, "Placa B5: deitado ao lado da parede do dissipador do Q1 (0,6 mm de folga): montar antes do dissipador."),
    "D3": ("1N4148", MAO, ""),
    "R8": ("10 kΩ", MAO, "Placa B5: montado em pé (furos a 2,54 mm), entre o R7 e o D3; o corpo fica no furo de baixo (lado do gate)."),
    "D1": ("MUR1020CT (2 × 5 A, 200 V, ultrarrápido)", MAO,
           "Mesma pinagem do STPS20150CT. Perde mais (≈ 2,6 a 3,0 W): FK 224 com mica dá Tj ≈ 100 °C, ok."),
    "HS2": ("FK 224 SA 220 1", COMPRA, "Mesmo espaço do HS1, entre o T1 e a borda."),
    "ISO2": ("mica + bucha TO-220", COMPRA, "A aba do D1 é o catodo (+12 V)."),
    "R15": ("15 Ω", CONF, "Precisa ser de 2 W (corpo de 12 a 15 mm). Se não for: comprar 15 Ω 2 W."),
    "C9": ("2,2 nF 250 V filme (2E222K)", MAO, ""),
    "C10,C11,C12": ("1000 µF / 25 V", CONF, "Confirmar série de baixa ESR, Ø 10 mm, altura ≤ 23 mm."),
    "L2": ("toroide de pó de ferro −26 (amarelo/branco), 21 × 7 mm (T80-26), 9 espiras de fio 20 AWG", MAO,
           "Placa B5: em pé e atravessado entre C12 e J2 (23,5 × 9,5 mm reservados), nos dois furos de passo 5 mm, uma ponta por face. "
           "3,7 µH sem carga e ≈ 3,6 µH com 3 A, DCR ≈ 8 mΩ (02_Calculos/saida.py). Precisa de 40 cm de fio 20 AWG; servem dois fios 23 AWG "
           "em paralelo (o do T1). Montar depois de R16, R17, R19 e W1 e prender com cola quente."),
    "C13": ("470 µF / 25 V", MAO, ""),
    "U1": ("UC3845AN", MAO, "Partida 0,5 mA máx., igual à versão B."),
    "U1s": ("soquete DIP-8", COMPRA, ""),
    "R12": ("6,2 kΩ", MAO, "f_sw = 63 kHz (projeto 65 kHz)."),
    "C4": ("2,2 nF (222)", CONF, "Precisa ser C0G/NP0 (cerâmico de disco comum deriva com a temperatura)."),
    "R11": ("1 kΩ", MAO, ""),
    "C3": ("100 pF C0G (101)", MAO, ""),
    "C6": ("100 nF (104)", MAO, ""),
    "C7": ("100 nF filme (u1k63)", MAO, "100 nF no VREF atende o mínimo da folha de dados."),
    "C5": ("220 µF / 35 V", MAO, ""),
    "D4": ("UF4007", MAO, ""),
    "R13": ("47 Ω", MAO, ""),
    "R14": ("1,5 kΩ", MAO, ""),
    "C8": ("3,3 nF C0G (332)", MAO, ""),
    "U3": ("PC817 Sharp", CONF,
           "Ver a letra do rank no corpo: A monta com R19 = 910 Ω; B troca R19 por 1,5 kΩ; C, D ou sem letra: comprar LTV-817M-A. "
           "Passo de 7,62 mm: abrir as pernas até 10,16 mm."),
    "U2": ("TL431", MAO, ""),
    "R16": ("9,1 kΩ", MAO, "Vo = 2,495 × (1 + 9,1/2,4) = 11,96 V. Placa B5: em pé (furos a 2,54 mm), ao lado do U2, corpo no furo da direita."),
    "R17": ("2,4 kΩ", MAO, ""),
    "R18": ("22 kΩ", MAO, ""),
    "C14": ("270 nF filme ≥ 63 V (274J)", COMPRA, "Aceita 220 ou 330 nF."),
    "R19": ("910 Ω", MAO, "Vale para PC817 rank A; rank B: 1,5 kΩ."),
    "R20": ("1 kΩ", MAO, ""),
    "TP1-TP11": ("pino de teste ou barra de pinos", COMPRA, ""),
    "H1-H4": ("espaçador M3 + parafuso", COMPRA, ""),
    "PCB": ("placa rev. B5 (14/12): imprimir 04_KiCad/imagens/pcb_B1_impressao_A4.pdf; Gerbers em gerbers_B1_face_simples.zip", COMPRA,
            "Página 1 do PDF em 100 %, sem espelhar (transferência térmica). Um jumper de fio só (W1, 7,5 mm, na realimentação)."),
}

linhas = []
for r in bom:
    ref = r["Refs"]
    proj = f"{r['Valor / especificacao']}".strip()
    peca, sit, obs = AB.get(ref, (proj, COMPRA, ""))
    linhas.append(dict(Refs=ref, Qtd=r["Qtd"], Descricao=r["Descricao"], Projeto=proj, Montagem=peca, Situacao=sit, Obs=obs))

with open(HERE / "BOM_MONTAGEM_B2.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["Refs", "Qtd", "Descrição", "Projeto (rev. B1)", "Na montagem (rev. B5)", "Situação", "Observação"])
    for l in linhas:
        w.writerow([l["Refs"], l["Qtd"], l["Descricao"], l["Projeto"], l["Montagem"], l["Situacao"], l["Obs"]])

ORD = [(COMPRA, "Comprar"), (CONF, "Em mãos, falta confirmar"), (FINAL, "Em mãos para os testes, comprar para a versão final"), (MAO, "Em mãos")]
md = ["# BOM da montagem do protótipo – rev. B5 (14/12/2026)", "",
      "Peça do projeto (rev. B1) e peça que vai na placa. O esquemático e a placa da rev. B5 já têm estes valores, o C1 de Ø 22 mm e as ilhas de passo alternativo (L1, CX1, CX2, C2).", ""]
for sit, tit in ORD:
    sel = [l for l in linhas if l["Situacao"] == sit]
    md += [f"## {tit} ({len(sel)})", "", "| Refs | Qtd | Na montagem | Projeto (B1) | Observação |", "|---|---|---|---|---|"]
    md += [f"| {l['Refs']} | {l['Qtd']} | {l['Montagem']} | {l['Projeto']} | {l['Obs']} |" for l in sel]
    md.append("")
(HERE / "BOM_MONTAGEM_B2.md").write_text("\n".join(md), encoding="utf-8")
print({tit: sum(1 for l in linhas if l["Situacao"] == s) for s, tit in ORD})
