"""Posicionamento da placa de FACE SIMPLES (fenolite FR-2, cobre so na face inferior) - revisao B1, 23/11/2026.
Coordenadas em mm, origem no canto superior esquerdo, y para baixo, rotacao CCW (convencao do KiCad).

Criterios (Aula 08; IPC-2221B; UC3845 SLUS223 sec. 10 "Layout"; Power Integrations AN-18/AN-57; TI SLUP254):
  - fluxo de potencia linear: rede (esquerda) -> filtro -> ponte -> C1 -> T1 (centro) -> secundario -> saida (direita);
  - laco de alta di/dt do primario (C1+ -> T1.1 -> T1.3 -> Q1 -> Rsense -> C1-) o menor possivel: C1 ao lado de T1,
    Q1 entre C1 e T1 com o dreno voltado para T1.3, Rsense junto a fonte de Q1;
  - transistor junto ao controle: UC3845 logo abaixo de Q1 (gate e CS curtos, sinais de medida longe de T1);
  - sem malha de terra na potencia: retornos por trilhas largas em estrela no lado frio do Rsense; so o controle
    (UC3845) e a realimentacao (TL431) tem ilha de terra de sinal;
  - isolacao primario/secundario de 6,4 mm (faixa ISOL) com fendas sob T1 e sob o opto/Y1;
  - distancias IPC-2221B tabela 6-1, coluna B2 (externo, sem mascara): ver classe_rede() e fonte_flyback_12V3A.kicad_dru.
"""
import json
import math
from pathlib import Path

W, H = 110.0, 100.0
BARREIRA_X = 74.0                 # eixo da barreira de isolacao (fendas e faixa de 6,4 mm)
SLOT_X = BARREIRA_X
ISOL = 6.4                        # mm entre cobre do primario e cobre do secundario
SLOTS = [(BARREIRA_X, 6.0, 54.0), (BARREIRA_X, 64.0, 78.0)]   # (x, y0, y1) fendas de 1,2 mm: sob Y1+T1 e sob o opto

# redes por classe de tensao (IPC-2221B B2): HV 301-500 V (2,5 mm), DRENO ate 560 V (2,8 mm), MV 31-100 V (0,6 mm)
HV = {"/BULK", "/DRAIN", "Net-(D2-K)", "Net-(BR1-Pad2)", "Net-(BR1-Pad3)", "Net-(CX1-Pad1)", "Net-(CX1-Pad2)",
      "Net-(J1-Pin_1)", "Net-(J1-Pin_2)", "Net-(R1-Pad2)", "Net-(R3-Pad2)", "unconnected-(T1-PT-Pad2)"}
MV = {"/AUX", "Net-(T1-S2)"}
SEC = {"SGND", "/VO", "Net-(D1-K)", "Net-(T1-S2)", "Net-(U2-REF)", "Net-(C14-Pad2)", "Net-(C9-Pad1)", "/KA", "/LEDA", "unconnected-(T1-SH-Pad8)"}
SEC_PWR = {"SGND", "/VO", "Net-(D1-K)", "Net-(T1-S2)"}


def classe_rede(net):
    if net in SEC_PWR:
        return "SEC_PWR"
    if net in SEC:
        return "SEC"
    if net in HV:
        return "HV"
    if net in MV:
        return "MV"
    return "LVP"


POS = {
    # ===== potencia (posicionada a mao; v3 - laco fechado C1 -> T1 -> Q1 -> Rsense -> C1) =====
    # transformador sobre a barreira: primario a esquerda (1 BULK, 3 DRENO, 4 retorno aux, 5 AUX), secundario a direita
    # E-30/15/14 em carretel de 12 pinos (fileiras a 23 mm, passo 5): centro em y = 37,5 deixa os pinos usados
    # (1 BULK y 25, 3 DRENO y 35, 4 y 40, 5 AUX y 45; 10/9 S2 y 25/30; 7/6 SGND y 40/45) nas mesmas posicoes do carretel de 10 pinos
    "T1": (74.0, 37.5, 0),
    # MOSFET com o dreno alinhado ao T1.3; dissipador FK 224 atras do MOSFET. O dorso do TO-220F fica 3,05 mm atras da
    # linha dos pinos e a face interna da base do FK 224 a 6,45 mm dos pinos de solda: Q1 recua 3,4 mm para encostar
    # (auditoria de footprints, 23/11; conferir na montagem)
    "Q1": (48.6, 37.54, 90), "HS1": (52.0, 23.1, 270),
    # sensor de corrente a esquerda do dissipador (fonte -> Rsense por baixo do dissipador); estrela = R10.2
    "R9": (41.9, 30.0, 180), "R10": (41.9, 35.0, 180),
    # capacitor de barramento e ponte: + no tronco BULK (y = 14), - na estrela
    "C1": (32.6, 11.6, 270), "BR1": (19.0, 9.0, 270),   # rev. B2: C1 de 22 mm (220 uF / 450 V); ponte 3 mm a esquerda
    # grampo RCD acima do tronco BULK; D2 em pe atravessando o tronco (anodo desce direto ao dreno)
    "R5": (49.0, 14.0, 90), "R6": (55.55, 14.0, 90), "C2": (41.5, 3.5, 0), "D2": (60.5, 9.0, 270),   # rev. B2: 3 mm a direita (C1 de 22 mm)
    "TP1": (35.5, 3.5, 0), "TP2": (55.5, 28.0, 0),
    # ===== entrada (coluna esquerda, de baixo para cima: borne -> fusivel/NTC -> varistor -> X1 -> descarga -> choke -> X2 -> ponte)
    "J1": (6.5, 91.0, 270), "F1": (6.5, 84.0, 90), "RT1": (18.0, 92.0, 90), "RV1": (8.0, 72.0, 0),
    "CX1": (5.0, 64.5, 0), "R1": (8.0, 55.5, 0), "R2": (13.08, 58.6, 0),
    "L1": (8.0, 52.0, 90), "CX2": (8.0, 32.0, 0),
    # ===== controle (posicao inicial; refinada por otimiza_placement.py) =====
    "U1": (45.0, 62.0, 0), "R7": (57.0, 62.0, 90), "D3": (60.0, 62.0, 90), "R8": (54.0, 51.0, 180),
    "R11": (41.0, 63.0, 90), "C3": (41.0, 70.0, 180), "C4": (45.0, 75.0, 0), "R12": (52.0, 79.0, 0),
    "R14": (52.62, 58.0, 180), "C5": (62.0, 72.0, 270), "C6": (55.5, 64.54, 270), "C7": (55.0, 83.0, 0), "C8": (38.0, 77.0, 0),
    "D4": (62.0, 53.0, 0), "R13": (62.0, 58.0, 0), "R3": (68.5, 60.0, 90), "R4": (68.5, 70.0, 90),
    "TP3": (38.5, 39.5, 0), "TP4": (61.0, 49.0, 0), "TP5": (64.0, 78.0, 0), "TP6": (58.0, 88.0, 0), "TP7": (50.0, 88.0, 0),
    "TP8": (36.0, 62.0, 0), "TP9": (60.0, 94.0, 0),
    # ===== opto e Y1 sobre a barreira =====
    "U3": (79.08, 72.0, 180),
    # Y1 acima do T1: do barramento (BULK, tronco y = 14) ao retorno do secundario (desce pelo canal ao T1.7) - laco de modo comum minimo
    "CY1": (69.0, 12.0, 0),
    # ===== secundario: D1 com anodos alinhados a T1.10/T1.9, dissipador para a borda; capacitores em escada K | SGND
    # D1 avanca 3,3 mm: aba (com mica) encostada na base do FK 224
    "D1": (95.8, 25.0, 270), "HS2": (92.5, 39.44, 90), "R15": (88.0, 9.0, 0), "C9": (96.0, 9.0, 0),
    "C10": (106.0, 47.0, 180), "C11": (106.0, 57.6, 180), "C12": (106.0, 68.2, 180),
    "L2": (104.5, 76.0, 270), "J2": (104.0, 93.0, 90), "C13": (92.9, 93.0, 90),
    # realimentacao (posicao inicial; refinada por otimiza_placement.py)
    "R19": (90.0, 62.0, 0), "R16": (90.0, 66.0, 0), "R20": (84.0, 60.0, 90), "U2": (86.0, 76.0, 0),
    "R17": (84.0, 82.0, 0), "R18": (84.0, 86.0, 0), "C14": (84.0, 90.0, 0),
    "TP10": (100.0, 86.0, 0), "TP11": (86.0, 96.0, 0),
    # ===== furos M3 =====
    "H1": (4.0, 4.0, 0), "H2": (106.0, 4.0, 0), "H3": (26.0, 96.0, 0), "H4": (84.0, 96.0, 0),
}

# ponto de teste do no SW junto ao Rsense (o otimizador o levou para longe)
POS["TP3"] = (38.5, 40.0, 0)
# refinamento do controle e da realimentacao por otimiza_placement.py (recozimento simulado), se existir
_otim = Path(__file__).resolve().parent / __import__("os").environ.get("PLACEMENT_OTIM", "placement_otim.json")
if _otim.exists():
    POS.update({k: tuple(v) for k, v in json.loads(_otim.read_text(encoding="utf-8")).items()})


MANTEM_ILHA = ("DIP", "TO-220", "MKDS", "GBU", "Trafo", "TL431", "TestPoint", "MountingHole")


def tamanho_ilha(fp, sx, sy):
    """fenolite: ilhas de no minimo 2,0 mm (aderencia do cobre e solda manual), exceto encapsulamentos de passo fixo"""
    if any(k in fp for k in MANTEM_ILHA):
        return sx, sy
    if max(sx, sy) < 2.0:
        return 2.0, 2.0
    return sx, sy


def _q1_relax(m=3.5):
    """caixa dos 3 pinos do TO-220 (passo 2,54 mm) + m: dentro dela vale 0,6 mm entre os pinos de Q1 e o cobre que sai deles"""
    x, y, rot = POS["Q1"]
    th = math.radians(rot)
    pts = [(x + px * math.cos(th), y - px * math.sin(th)) for px in (0.0, 2.54, 5.08)]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (min(xs) - m, min(ys) - m, max(xs) + m, max(ys) + m, 0.8, {"Q1"})


# area dos pinos do TO-220 (passo 2,54 mm fixado pelo encapsulamento): dentro dela vale 0,6 mm entre os proprios pinos
# e as trilhas que saem deles (regra "pinos_Q1" no .kicad_dru; IPC-2221 6.3: distancias entre terminais de um componente
# sao as do proprio componente)
RELAX = []
# ilhas de terra de SINAL (Aula 08): sob o UC3845 + desacoplamentos e sob o TL431 + divisor. O terra de POTENCIA
# (PGND_P / SGND_P) e proibido dentro delas: os dois terras so se tocam na estrela (R10.2 no primario, C13- no secundario)
# malha de terra de SINAL cobre todo o bloco do controle e todo o da realimentacao (pedido do usuario, 23/11)
ILHA_REFS_P = ["U1", "C3", "C4", "C5", "C6", "C7", "C8", "R11", "R12", "R14", "R7", "D3", "TP6", "TP7", "TP8", "TP9"]
ILHA_REFS_S = ["U2", "R16", "R17", "R18", "R19", "R20", "C14", "TP11"]
ILHA_CONTROLE = None   # calculadas em ilhas() a partir das posicoes
ILHA_REALIM = None


def bbox(fp, x, y, rot, info):
    f = info[fp]
    cx0, cy0, cw, ch = f["cx0"], f["cy0"], f["cw"], f["ch"]
    corners = [(cx0, cy0), (cx0 + cw, cy0), (cx0, cy0 + ch), (cx0 + cw, cy0 + ch)]
    th = math.radians(rot)
    pts = [(x + px * math.cos(th) + py * math.sin(th), y - px * math.sin(th) + py * math.cos(th)) for px, py in corners]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def pad_abs(fp, x, y, rot, info):
    th = math.radians(rot)
    out = {}
    for p in info[fp]["pads"]:
        px, py = p["x"], p["y"]
        out.setdefault(p["num"], (round(x + px * math.cos(th) + py * math.sin(th), 3), round(y - px * math.sin(th) + py * math.cos(th), 3)))
    return out


def pads_abs_todos(fp, x, y, rot, info):
    """todas as ilhas (inclusive numeros repetidos) com tamanho"""
    th = math.radians(rot)
    out = []
    for p in info[fp]["pads"]:
        px, py = p["x"], p["y"]
        out.append(dict(num=p["num"], x=round(x + px * math.cos(th) + py * math.sin(th), 3), y=round(y - px * math.sin(th) + py * math.cos(th), 3),
                        sx=p["sx"] if rot % 180 == 0 else p["sy"], sy=p["sy"] if rot % 180 == 0 else p["sx"], drill=p.get("drill", 0),
                        quadrada=p.get("quadrada", False)))
    return out


def checa(comps, info, margem=0.0):
    boxes = {}
    for ref, fp in comps.items():
        if ref not in POS or fp not in info:
            continue
        boxes[ref] = bbox(fp, *POS[ref], info)
    probs = []
    refs = sorted(boxes)
    for i, a in enumerate(refs):
        ax0, ay0, ax1, ay1 = boxes[a]
        if ax0 < 0 or ay0 < 0 or ax1 > W or ay1 > H:
            probs.append(f"{a} fora da placa {tuple(round(v, 2) for v in boxes[a])}")
        for b in refs[i + 1:]:
            if {a, b} in ({"Q1", "HS1"}, {"D1", "HS2"}, {"D2", "T1"}):
                continue
            bx0, by0, bx1, by1 = boxes[b]
            if ax0 < bx1 + margem and bx0 < ax1 + margem and ay0 < by1 + margem and by0 < ay1 + margem:
                ox = min(ax1, bx1) - max(ax0, bx0); oy = min(ay1, by1) - max(ay0, by0)
                probs.append(f"{a} x {b}: sobreposicao {ox:.2f} x {oy:.2f} mm")
    return probs, boxes


def _d1_relax(m=2.5):
    """TO-220 do D1: anodos a 2,54 mm do catodo (encapsulamento); 0,5 mm junto aos pinos"""
    x, y, rot = POS["D1"]
    th = math.radians(rot)
    pts = [(x + px * math.cos(th), y - px * math.sin(th)) for px in (0.0, 2.54, 5.08)]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (min(xs) - m, min(ys) - m, max(xs) + m, max(ys) + m, 0.6, {"D1"})


RELAX = [_q1_relax(), _d1_relax()]


def ilhas(info, comps, m=0.5):
    """caixas (x0, y0, x1, y1) das ilhas de terra de sinal, a partir dos contornos dos componentes"""
    out = []
    for refs in (ILHA_REFS_P, ILHA_REFS_S):
        bb = [bbox(comps[r], *POS[r], info) for r in refs if r in POS and r in comps]
        out.append((min(b[0] for b in bb) - m, min(b[1] for b in bb) - m, max(b[2] for b in bb) + m, max(b[3] for b in bb) + m))
    return out

if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    info = json.loads((here / "fp_info.json").read_text(encoding="utf-8"))
    comps = {c["ref"]: c["footprint"] for c in json.loads((here / "netlist_componentes.json").read_text(encoding="utf-8"))}
    comps.update({f"TP{i}": "TestPoint:TestPoint_THTPad_D2.0mm_Drill1.0mm" for i in range(1, 12)})
    comps.update({f"H{i}": "MountingHole:MountingHole_3.2mm_M3" for i in range(1, 5)})
    print("sem posicao:", [r for r in comps if r not in POS])
    probs, boxes = checa(comps, info)
    print("problemas:", len(probs))
    for p in probs:
        print("  ", p)
