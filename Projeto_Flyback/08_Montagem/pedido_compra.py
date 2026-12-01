"""Pedido de compra para UM protótipo (Possibilidade II) a partir da BOM B1 (05_BOM_Custo/BOM.csv).
Regras de sobressalentes: semicondutores, CI, opto, TL431 e fusível +1; resistores e cerâmicos +2 (minimos de loja);
eletroliticos +1; mica +1 (trinca no aperto); PCI = lote minimo de 5; transformador = 2 núcleos/carreteis (um para errar);
fio e fita: metragem/rolo da BOM + 1 lote (cobre o rebobinamento).
Saida: PEDIDO_COMPRA.csv e PEDIDO_COMPRA.md (quantidades, fornecedor sugerido, custo estimado da compra).
Uso: python pedido_compra.py
"""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BOM = HERE.parent / "05_BOM_Custo" / "BOM.csv"
rows = list(csv.DictReader(open(BOM, encoding="utf-8-sig"), delimiter=";"))
rows = [r for r in rows if r["Refs"] and not r["Refs"].startswith("TOTAL")]


def sobressalente(r):
    d = (r["Descricao"] + " " + r["Bloco"]).lower()
    ref = r["Refs"]
    if "pci" in d:
        return 5, "lote mínimo do fabricante (5 placas)"
    if "fita" in d:
        return 0, "um rolo cobre os 2 trafos"
    if "fio" in d:
        return 1, "metragem extra para rebobinar (2º trafo)"
    if "mica" in d and r["Qtd"].strip() not in ("0", ""):
        return 1, "reserva (a mica trinca no aperto)"
    if ref.startswith("T1") or "transformador" in d or "núcleo" in d or "nucleo" in d or "carretel" in d:
        return 1, "2 núcleos/carretéis: um para errar o enrolamento"
    if any(k in d for k in ("mosfet", "diodo", "schottky", "ponte", "uc3845", "tl431", "opto", "fusível", "fusivel", "varistor", "ntc")):
        return 1, "sobressalente (componente sensível a erro de montagem/ensaio)"
    if any(k in d for k in ("resistor", "cerâmic", "ceramic", "filme", "x2", "y1")):
        return 2, "mínimo de loja / reserva"
    if "eletrol" in d or "capacitor" in d:
        return 1, "reserva"
    return 0, ""


out = []
total = 0.0
for r in rows:
    try:
        q = int(float(r["Qtd"].replace(",", ".")))
    except ValueError:
        q = 1
    extra, motivo = sobressalente(r)
    if "pci" in (r["Descricao"] + r["Bloco"]).lower():
        qc = extra; preco = float(r["US$ unit. (1)"]) * 5  # lote de 5 = preco unit. rateado x 5
    else:
        qc = q + extra; preco = float(r["US$ unit. (1)"]) * qc
    total += preco
    out.append(dict(Refs=r["Refs"], Descricao=r["Descricao"], Valor=r["Valor / especificacao"], Fabricante=r["Fabricante"], PN=r["Part number"],
                    Fornecedor=r["Distribuidor / codigo"], Qtd_placa=q, Qtd_comprar=qc, Motivo=motivo, USD=round(preco, 2), Obs=r["Observacao"]))

with open(HERE / "PEDIDO_COMPRA.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()), delimiter=";")
    w.writeheader(); w.writerows(out)
    w.writerow(dict(Refs="TOTAL", USD=round(total, 2)))

pci = next((float(r["US$ unit. (1)"]) * 5 for r in rows if "pci" in (r["Descricao"] + r["Bloco"]).lower()), 0.0)
md = ["# Pedido de compra – 1 protótipo (Possibilidade II) – revisão B1 (lista final de 30/11/2026)", "",
      f"Gerado de `05_BOM_Custo/BOM.csv` por `pedido_compra.py`. Quantidades = por placa + sobressalentes; preços de referência (orçamento de engenharia, out/nov 2026), sem frete nem impostos. "
      f"**Total estimado: US$ {total:.2f} (≈ R$ {total * 5.5:.0f} a R$ 5,50/US$)** — a PCI de face simples (fenolite FR-2, 110 × 100 mm, cobre só embaixo) entra pelo lote mínimo de 5 placas (US$ {pci:.0f} com frete) ou é corroída no laboratório.", "",
      "> **Substitui o pedido da revisão B (09/11).** Não comprar mais: STPS20H100CT (→ STPS20150CT), PC817X2NSZ9F (→ LTV-817M, 400 mil), fusível 5 × 20 com clipes Keystone 3517 (→ TR5 em soquete Littelfuse 560), dissipadores clip 574502B (→ Fischer FK 224, parafusados), resistores de grampo de 2 W (→ 3 W) e R15 de 1/2 W (→ 2 W). Os Gerbers de 2 camadas (140 × 90 mm) estão superados: pedir/corroer a placa B1 de face simples.", "",
      "Prioridade de compra (prazo de chegada): 1) PCI B1 de face simples (Gerbers B1 em `04_KiCad/gerbers_B1_face_simples.zip`: B.Cu + Edge.Cuts + furação; ou corrosão no laboratório); 2) importados de prazo longo (STF13N65M2, STPS20150CT, choke Schaffner, Rubycon ZLH, UC3845BN, LTV-817M, fusível TR5 + soquete 560, dissipadores Fischer FK 224); "
      "3) núcleo/carretel/fio (Thornton ou loja nacional); 4) passivos comuns e mecânica (loja nacional).", "",
      "| Refs | Descrição | Valor | Fabricante / PN | Fornecedor | por placa | comprar | motivo | US$ |", "|---|---|---|---|---|---|---|---|---|"]
for o in out:
    md.append(f"| {o['Refs']} | {o['Descricao']} | {o['Valor']} | {o['Fabricante']} {o['PN']} | {o['Fornecedor']} | {o['Qtd_placa']} | {o['Qtd_comprar']} | {o['Motivo']} | {o['USD']:.2f} |")
md.append(f"| **Total** | | | | | | | | **{total:.2f}** |")
md += ["", "## Itens fora da BOM (bancada e montagem)", "",
       "| Item | Para quê | Observação |",
       "|---|---|---|",
       "| Resistor de fio 4,7 kΩ / 10 W com cabos isolados | descarga de C1 (10 J) | obrigatório antes de tocar na placa |",
       "| Resistores de carga 4 Ω / 40 W e 8 Ω / 20 W (ou carga eletrônica) | 100 % e 50 % de carga | com dissipador |",
       "| Fio nu (estanhado) 0,6 mm, ≈ 1 m | jumpers de fio W1…Wn da PCI de face simples | lista de jumpers em `04_KiCad/rotas.json`; soldar rentes à placa antes dos componentes |",
       "| 2 parafusos M3 × 10 + porcas + arruelas, pasta térmica | fixação de Q1 e D1 nos dissipadores FK 224 | a mica + bucha do D1 já está na BOM (ISO2) |",
       "| Verniz para transformador (opcional) e fita de poliéster extra | T1 | a fita de 3 camadas e a de margem já estão na BOM (T1i) |",
       "| Percloreto de ferro, verniz/estanho químico, broca 0,8–1,3 mm, serra/fresa de 1,2 mm | PCI de face simples feita no laboratório | sem máscara: estanhar ou envernizar após a corrosão; fendas de isolação sob Y1 + T1 e sob o opto |",
       "| Soquete DIP-8 | U1 | já na BOM (mecânica) — conferir |",
       "| Estanho 0,8 mm, fluxo, isopropílico | montagem | |",
       "| Chave de curto com fio curto ≤ 50 mΩ | ensaio de curto (seção 5.4 do guia) | só após liberar os limites |",
       "| Termopar ou termômetro IR | térmico de Q1, D1, R5/R6, T1 | |",
       "| Transformador isolador, variac, sonda diferencial ≥ 700 V, multímetro CAT II 600 V, LCR, wattímetro | laboratório | confirmar disponibilidade com o professor antes de comprar |"]
(HERE / "PEDIDO_COMPRA.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print(f"{len(out)} itens; total US$ {total:.2f} (R$ {total * 5.5:.0f})")
