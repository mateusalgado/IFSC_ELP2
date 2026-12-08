"""BOM da montagem do protótipo (rev. B2, 07/12/2026): para cada posição, a peça do projeto (05_BOM_Custo/BOM.csv, rev. B1),
a peça que vai na placa e a situação (em mãos, comprar, confirmar). O esquemático e a placa da rev. B2 já trazem estes valores
(04_KiCad/gera_sch.py, VAL.update) e o C1 de 22 mm.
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
    "CX1": ("0,22 µF X2 275 V~", CONF, "Medir o passo: a placa tem 15 mm."),
    "CX2": ("68 nF X2 MKP62", CONF, "Medir o passo: a placa tem 10 mm. 68 nF em vez de 100 nF: filtro diferencial um pouco menor."),
    "L1": ("choke 1708V4 (2 × 10 mH)", CONF, "Pinos em retângulo de 12,5 × 10 mm; ≤ 0,5 Ω; conferir o sentido."),
    "CY1": ("não montado nos testes", FINAL, "Versão final: Y1 2,2 nF (222M Y1). O MKP62 é X2 e não serve como Y."),
    "R1,R2": ("470 kΩ", MAO, ""),
    "BR1": ("GBU08L", CONF, "Confirmar tensão ≥ 600 V na folha de dados do fabricante."),
    "C1": ("220 µF / 450 V, Ø 22 mm, passo 10 mm", MAO, "Placa B2 refeita para Ø 22 mm (ilhas com furo de 2 mm)."),
    "R3,R4": ("82 kΩ", CONF, "Precisam ser de 1 W (corpo ~10 mm). Se forem de 1/4 W: comprar 2 × 82 kΩ 1 W."),
    "D2": ("UF4007", MAO, ""),
    "C2": ("33 nF / 1600 V", CONF, "Medir o passo: a placa tem 15 mm."),
    "R5,R6": ("18 kΩ 3 W", COMPRA, ""),
    "Q1": ("6R190P6 (Infineon, 600 V)", FINAL,
           "Só em 127 e 220 V~, sem ensaio de curto. Aba de metal (IPP): mica + bucha. "
           "Versão final e 264 V~: STF13N65M2."),
    "HS1": ("FK 224 SA 220 1", COMPRA, ""),
    "ISO1": ("mica + bucha TO-220", COMPRA, "Só se o 6R190P6 for IPP (aba de metal)."),
    "R9,R10": ("0,68 Ω 1 W", MAO, ""),
    "R7": ("10 Ω", MAO, ""),
    "D3": ("1N4148", MAO, ""),
    "R8": ("10 kΩ", MAO, ""),
    "D1": ("MUR1020CT (2 × 5 A, 200 V, ultrarrápido)", MAO,
           "Mesma pinagem do STPS20150CT. Perde mais (≈ 2,6 a 3,0 W): FK 224 com mica dá Tj ≈ 100 °C, ok."),
    "HS2": ("FK 224 SA 220 1", COMPRA, ""),
    "ISO2": ("mica + bucha TO-220", COMPRA, "A aba do D1 é o catodo (+12 V)."),
    "R15": ("15 Ω", CONF, "Precisa ser de 2 W (corpo de 12 a 15 mm). Se não for: comprar 15 Ω 2 W."),
    "C9": ("2,2 nF 250 V filme (2E222K)", MAO, ""),
    "C10,C11,C12": ("1000 µF / 25 V", CONF, "Confirmar série de baixa ESR, Ø 10 mm, altura ≤ 23 mm."),
    "L2": ("3,3 µH ≥ 4 A (2,2 a 4,7 µH), DCR ≤ 30 mΩ", COMPRA, "Ou 10 espiras de 18 AWG em toroide T50-26."),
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
    "R16": ("9,1 kΩ", MAO, "Vo = 2,495 × (1 + 9,1/2,4) = 11,96 V."),
    "R17": ("2,4 kΩ", MAO, ""),
    "R18": ("22 kΩ", MAO, ""),
    "C14": ("270 nF filme ≥ 63 V (274J)", COMPRA, "Aceita 220 ou 330 nF."),
    "R19": ("910 Ω", MAO, "Vale para PC817 rank A; rank B: 1,5 kΩ."),
    "R20": ("1 kΩ", MAO, ""),
    "TP1-TP11": ("pino de teste ou barra de pinos", COMPRA, ""),
    "H1-H4": ("espaçador M3 + parafuso", COMPRA, ""),
    "PCB": ("placa rev. B2 (gerbers_B1_face_simples.zip, regerado em 07/12)", COMPRA, "Corroer só depois de medir os itens \"confirmar\" com passo."),
}

linhas = []
for r in bom:
    ref = r["Refs"]
    proj = f"{r['Valor / especificacao']}".strip()
    peca, sit, obs = AB.get(ref, (proj, COMPRA, ""))
    linhas.append(dict(Refs=ref, Qtd=r["Qtd"], Descricao=r["Descricao"], Projeto=proj, Montagem=peca, Situacao=sit, Obs=obs))

with open(HERE / "BOM_MONTAGEM_B2.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["Refs", "Qtd", "Descrição", "Projeto (rev. B1)", "Na montagem (rev. B2)", "Situação", "Observação"])
    for l in linhas:
        w.writerow([l["Refs"], l["Qtd"], l["Descricao"], l["Projeto"], l["Montagem"], l["Situacao"], l["Obs"]])

ORD = [(COMPRA, "Comprar"), (CONF, "Em mãos, falta confirmar"), (FINAL, "Em mãos para os testes, comprar para a versão final"), (MAO, "Em mãos")]
md = ["# BOM da montagem do protótipo – rev. B2 (07/12/2026)", "",
      "Peça do projeto (rev. B1) e peça que vai na placa. O esquemático e a placa da rev. B2 já têm estes valores e o C1 de Ø 22 mm.", ""]
for sit, tit in ORD:
    sel = [l for l in linhas if l["Situacao"] == sit]
    md += [f"## {tit} ({len(sel)})", "", "| Refs | Qtd | Na montagem | Projeto (B1) | Observação |", "|---|---|---|---|---|"]
    md += [f"| {l['Refs']} | {l['Qtd']} | {l['Montagem']} | {l['Projeto']} | {l['Obs']} |" for l in sel]
    md.append("")
(HERE / "BOM_MONTAGEM_B2.md").write_text("\n".join(md), encoding="utf-8")
print({tit: sum(1 for l in linhas if l["Situacao"] == s) for s, tit in ORD})
