"""Lista para pedir orçamento a fornecedores, gerada de PEDIDO_COMPRA.csv (pedido_compra.py).
Diferenças para o pedido de compra: sem preços de referência nem motivos internos, itens de mesmo código somados,
coluna com o equivalente aceito e colunas em branco para o fornecedor (preço, prazo). Separada em lotes:
A) componentes eletrônicos (distribuidor), B) transformador e mecânica (loja nacional), C) placa de circuito impresso.
Saída: LISTA_ORCAMENTO.csv (vira .xlsx pelo LibreOffice) e LISTA_ORCAMENTO.md (vira PDF em gera_pdfs_montagem.py).
Uso: python lista_orcamento.py
"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ped = list(csv.DictReader(open(HERE / "PEDIDO_COMPRA.csv", encoding="utf-8-sig"), delimiter=";"))
ped = [p for p in ped if p["Refs"] and p["Refs"] != "TOTAL" and int(p["Qtd_comprar"] or 0) > 0]

R14 = "resistor axial 1/4 W 5 %, qualquer marca"
R1P = "resistor de filme metálico axial 1/4 W 1 %, qualquer marca"
C0G = "cerâmico C0G/NP0 50 V, radial passo 5 mm, qualquer marca"
EQ = {
    "J1": "borne 2 vias passo 5,08 mm, ≥ 250 V / 10 A",
    "F1": "somente fusível TR5 2 A ação lenta (T) com tensão nominal ≥ 300 VCA",
    "F1h": "soquete TR5 passo 5,08 mm",
    "RV1": "varistor 275 VCA, disco 14 mm, passo 7,5 mm",
    "RT1": "NTC 10 Ω, ≥ 3 A, energia ≥ 15 J, Ø ≤ 11 mm, passo 7,5 a 7,8 mm",
    "CX1": "X2 220 nF ≥ 275 VCA, passo 15 mm",
    "CX2": "X2 100 nF ≥ 275 VCA, passo 10 mm",
    "L1": "somente com a mesma pinagem e passo do RN214 (2 × 10 mH, ≥ 1,2 A); consultar antes",
    "CY1": "cerâmico Y1 2,2 nF ≥ 400 VCA, passo 10 mm, Ø ≤ 12 mm",
    "R1,R2": "resistor axial 470 kΩ 1/4 W 1 %, tensão ≥ 350 V",
    "BR1": "ponte 600 V ≥ 4 A em encapsulamento GBU",
    "C1": "150 µF / 400 V, 105 °C, Ø 18 mm, passo 7,5 mm, altura ≤ 40 mm",
    "R3,R4": "resistor axial 82 kΩ 1 W 5 %",
    "D2": "UF4007 de qualquer fabricante",
    "C2": "filme polipropileno 22 nF ≥ 630 VCC, passo 15 mm",
    "R5,R6": "resistor axial 18 kΩ 3 W 5 % (corpo ≤ 6 × 17 mm)",
    "Q1": "somente STF13N65M2, IPA65R400CE ou FCPF190N65S3 (TO-220FP isolado)",
    "HS1": "somente Fischer FK 224 SA 220 1 (versão com pinos de solda; a placa foi feita para ele)",
    "ISO2": "kit mica + bucha isolante para TO-220",
    "R9,R10": "resistor axial 0,68 Ω 1 W 5 %",
    "R7": R14, "R8": R14, "R13": R14, "R11": R14, "R14": R14,
    "R12": R1P, "R16": R1P, "R17": R1P, "R18": R1P, "R19": R1P,
    "D3": "1N4148 de qualquer fabricante",
    "D1": "somente STPS20150CT ou Schottky duplo catodo comum ≥ 150 V / 2 × 10 A em TO-220AB",
    "R15": "resistor axial 15 Ω 2 W 5 %",
    "C9": "filme polipropileno 2,2 nF ≥ 250 V, passo 5 mm",
    "C10,C11,C12": "outra série de baixa ESR só com ESR e corrente de ondulação iguais ou melhores, Ø 10 mm, passo 5 mm, altura ≤ 23 mm; consultar antes",
    "L2": "3,3 µH ≥ 3,6 A, radial Ø ≤ 9,5 mm, passo 5 mm",
    "C13": "470 µF 25 V baixa ESR, Ø 10 mm, passo 5 mm, altura ≤ 12,5 mm",
    "U1": "somente UC3845B (UC3845BN ou UC3845BNG); a versão sem B não serve",
    "U1s": "soquete DIP-8 de qualquer marca",
    "C4": C0G, "C3": C0G, "C8": C0G,
    "C6": "cerâmico X7R 100 nF 50 V, radial passo 5 mm",
    "C7": "cerâmico X7R 1 µF 50 V, radial passo 5 mm, corpo ≤ 5,5 × 3,5 mm",
    "C5": "220 µF 35 V 105 °C, Ø 8 mm, passo 3,5 mm",
    "U3": "somente LTV-817M-A (rank A e terminais de 400 mil); rank B, C ou D não serve",
    "U2": "TL431A em TO-92 de qualquer fabricante",
    "C14": "filme poliéster 270 nF ≥ 63 V, passo 5 mm",
    "TP1-TP11": "terminal de teste PTH ou barra de pinos 2,54 mm",
}
LOTE_B = {"T1", "T1w", "T1i", "H1-H4"}

# soma itens com o mesmo código de fabricante (J1+J2, HS1+HS2, R11+R20)
itens = {}
for p in ped:
    chave = (p["Fabricante"], p["PN"]) if p["PN"].strip() not in ("", "-") else (p["Refs"],)
    if chave in itens:
        it = itens[chave]
        it["Refs"] += ", " + p["Refs"]
        it["Qtd"] += int(p["Qtd_comprar"])
        continue
    lote = "B" if p["Refs"] in LOTE_B else ("C" if p["Refs"] == "PCB" else "A")
    itens[chave] = dict(Lote=lote, Refs=p["Refs"], Qtd=int(p["Qtd_comprar"]), Descricao=p["Descricao"], Valor=p["Valor"],
                        Fabricante=p["Fabricante"], PN=p["PN"], Ref_distribuidor=p["Fornecedor"], Equivalente=EQ.get(p["Refs"], ""))

# itens de metragem e de loja nacional: unidade de compra e equivalente
for it in itens.values():
    if it["Refs"] == "T1w":
        it["Qtd"] = 1
        it["Valor"] = "16 m de 23 AWG + 2 m de 28 AWG (esmaltado, classe ≥ 155 °C)"
        it["Equivalente"] = "qualquer marca, classe térmica ≥ 155 °C"
    if it["Refs"] == "T1":
        it["Equivalente"] = ("núcleo E-30/15/14 de ferrite de potência equivalente ao IP12R; carretel 12 pinos (6 + 6), "
                             "passo 5 mm, fileiras a 23 mm (enviar desenho)")
    if it["Refs"] == "T1i":
        it["Equivalente"] = "fita de poliéster para transformador, classe ≥ 130 °C"
    if it["Refs"] == "H1-H4":
        it["Equivalente"] = "espaçador M3 × 10 mm (náilon ou latão) com parafuso e porca"
    if it["Refs"] == "PCB":
        it["Descricao"] = "Placa de circuito impresso face simples, 110 × 100 mm"
        it["Valor"] = "Gerbers em gerbers_B1_face_simples.zip (cobre B.Cu, contorno Edge.Cuts e furação)"
        it["Fabricante"], it["PN"], it["Ref_distribuidor"] = "-", "", "cotação on-line com os Gerbers"
        it["Equivalente"] = "fenolite FR-2 ou FR-4, 1,6 mm, cobre 35 µm, face simples; sem máscara aceito"

extras_b = [dict(Lote="B", Refs="Q1, D1", Qtd=2, Descricao="Parafuso M3 × 10 mm com porca e arruela (fixação nos dissipadores)",
                 Valor="M3 × 10", Fabricante="diversos", PN="-", Ref_distribuidor="lojas BR", Equivalente="qualquer marca"),
            dict(Lote="B", Refs="Q1, D1", Qtd=1, Descricao="Pasta térmica (bisnaga pequena)", Valor="pasta de silicone",
                 Fabricante="diversos", PN="-", Ref_distribuidor="lojas BR", Equivalente="qualquer marca"),
            dict(Lote="B", Refs="W1…Wn", Qtd=1, Descricao="Fio de cobre estanhado nu 0,6 mm (jumpers da placa de face simples)",
                 Valor="≈ 1 m", Fabricante="diversos", PN="-", Ref_distribuidor="lojas BR", Equivalente="22 AWG estanhado, qualquer marca")]
lista = sorted(list(itens.values()) + extras_b, key=lambda i: i["Lote"])
for n, it in enumerate(lista, 1):
    it["Item"] = n

COLS = ["Item", "Lote", "Qtd", "Descricao", "Valor", "Fabricante", "PN", "Ref_distribuidor", "Equivalente", "Refs"]
CAB = ["Item", "Lote", "Qtd", "Descrição", "Valor / especificação", "Fabricante", "Código do fabricante", "Código de referência (distribuidor)",
       "Equivalente aceito", "Posição na placa", "Preço unit. (fornecedor)", "Prazo / estoque (fornecedor)", "Código ofertado (fornecedor)"]
with open(HERE / "LISTA_ORCAMENTO.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(CAB)
    for it in lista:
        w.writerow([it[c] for c in COLS] + ["", "", ""])

NOME = {"A": "Lote A – componentes eletrônicos (distribuidor: Mouser, Digi-Key, Farnell, TME ou nacional)",
        "B": "Lote B – transformador e mecânica (loja nacional: Thornton, Eletrodex, Soldafria etc.)",
        "C": "Lote C – placa de circuito impresso (fabricante de PCI, com os Gerbers anexos)"}
tot = {l: sum(1 for i in lista if i["Lote"] == l) for l in "ABC"}
md = ["# Solicitação de orçamento – componentes de 1 protótipo de fonte flyback 12 V / 3 A", "",
      "Peço, por favor, orçamento dos itens abaixo com **preço unitário, disponibilidade ou prazo de entrega e frete**. "
      "Se o código exato não estiver disponível, a coluna *Equivalente aceito* diz o que pode ser ofertado no lugar; "
      "nos itens marcados com \"somente\" não aceito substituto sem consulta. As quantidades já incluem reserva.", "",
      f"Itens: {len(lista)} ({tot['A']} no lote A, {tot['B']} no lote B, {tot['C']} no lote C). "
      "Os lotes podem ser orçados por fornecedores diferentes.", ""]
for l in "ABC":
    md += [f"## {NOME[l]}", "",
           "| Item | Qtd | Descrição | Valor / especificação | Fabricante e código | Ref. distribuidor | Equivalente aceito |",
           "|---|---|---|---|---|---|---|"]
    for it in [i for i in lista if i["Lote"] == l]:
        md.append(f"| {it['Item']} | {it['Qtd']} | {it['Descricao']} | {it['Valor']} | {it['Fabricante']} {it['PN']} | "
                  f"{it['Ref_distribuidor']} | {it['Equivalente']} |")
    md.append("")
md += ["## Observações para o fornecedor", "",
       "- Fusível (F1): a tensão nominal tem de ser ≥ 300 VCA; fusível de 250 V não serve.",
       "- Optoacoplador (U3): só o rank A (CTR 80 a 160 %), com terminais de 400 mil (opção M).",
       "- Controlador (U1): só a versão B do UC3845 (corrente de partida ≤ 0,5 mA).",
       "- Dissipadores: Fischer FK 224 SA 220 1, a versão com pinos de solda; a placa foi furada para ele.",
       "- Transformador (lote B): enviar o desenho do carretel (número de pinos, passo e distância entre fileiras) junto com o orçamento.",
       "- Placa (lote C): face simples, 110 × 100 mm, 5 unidades (lote mínimo); Gerbers anexos (gerbers_B1_face_simples.zip)."]
(HERE / "LISTA_ORCAMENTO.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print(len(lista), "itens", tot)
