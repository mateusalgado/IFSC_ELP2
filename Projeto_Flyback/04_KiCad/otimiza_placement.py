"""Refina o posicionamento do CONTROLE (primario) e da REALIMENTACAO (secundario) da placa de face simples por
recozimento simulado (simulated annealing). As partes de potencia, entrada e saida ficam onde placement.py as colocou
(escolha a mao, pelos lacos de corrente); so as partes listadas em MOVEIS mudam.

Custo minimizado:
  - cruzamentos do ratsnest (arvore geradora minima de cada rede) -> numero de jumpers que a face simples exigiria;
  - comprimento das ligacoes, com peso maior nas redes rapidas (gate, driver, CS, sensor) e nos desacoplamentos;
  - sobreposicao de contornos (courtyard + 0,3 mm) e saida da regiao permitida (primario a esquerda da faixa de
    isolacao, secundario a direita).
Saida: placement_otim.json (lido por placement.py). Uso: "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" otimiza_placement.py [iteracoes] [sementes]
"""
import json
import math
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import placement as PL
from sexp import parse, find, find_all

MOVEIS_P = ["U1", "R7", "D3", "R8", "R11", "C3", "C4", "R12", "R14", "C5", "C6", "C7", "C8", "D4", "R13", "R3", "R4",
            "TP3", "TP4", "TP5", "TP6", "TP7", "TP8", "TP9"]
MOVEIS_S = ["R19", "R16", "R20", "U2", "R17", "R18", "C14", "TP10", "TP11"]
PESO = {"/GATE": 3.0, "/DRV": 3.0, "/CS": 2.5, "/SW": 2.0, "/VCC": 1.5, "Net-(U1-RC)": 1.5, "/VREF": 1.2, "/COMP": 1.2,
        "Net-(U2-REF)": 1.5, "/KA": 1.2}
MARGEM = float(__import__("os").environ.get("OTIM_MARGEM", "0.3"))   # folga entre contornos (mm)
X_P_MAX = PL.BARREIRA_X - PL.ISOL / 2          # cobre do primario ate aqui
X_S_MIN = PL.BARREIRA_X + PL.ISOL / 2

info = json.loads((HERE / "fp_info.json").read_text(encoding="utf-8"))
doc = parse((HERE / "netlist.net").read_text(encoding="utf-8"))[0]
comps = {str(find(c, "ref")[1]): str(find(c, "footprint")[1]) for c in find_all(find(doc, "components"), "comp")}
comps.update({f"TP{i}": "TestPoint:TestPoint_THTPad_D2.0mm_Drill1.0mm" for i in range(1, 12)})
comps.update({f"H{i}": "MountingHole:MountingHole_3.2mm_M3" for i in range(1, 5)})
padnet = {}
for n in find_all(find(doc, "nets"), "net"):
    nm = str(find(n, "name")[1])
    for node in find_all(n, "node"):
        padnet[(str(find(node, "ref")[1]), str(find(node, "pin")[1]))] = nm
# pontos de teste: rede pelo nome do esquematico (TP1 BULK ... TP11 SGND) ja vem na netlist se existirem; senao, sem rede
refs = [r for r in comps if r in PL.POS and comps[r] in info]
MOVEIS = [r for r in MOVEIS_P + MOVEIS_S if r in refs]
idx = {r: i for i, r in enumerate(refs)}
LADO = {r: ("P" if r in MOVEIS_P else "S") for r in MOVEIS}
EXC = ({"Q1", "HS1"}, {"D1", "HS2"}, {"D2", "T1"})


def pads_de(ref, pos):
    fp = comps[ref]
    out = []
    for num, (x, y) in PL.pad_abs(fp, *pos, info).items():
        net = padnet.get((ref, num))
        if net and not net.startswith("unconnected"):
            out.append((net, x, y))
    return out


def custo(P, detalhe=False):
    # --- ratsnest
    porrede = {}
    for r in refs:
        for net, x, y in pads_de(r, P[r]):
            porrede.setdefault(net, []).append((x, y))
    segs = []; nets = []; comp = 0.0
    for net, pts in porrede.items():
        if len(pts) < 2:
            continue
        dentro = [pts[0]]; fora = pts[1:]
        w = PESO.get(net, 1.0)
        while fora:
            d, a, b = min(((math.hypot(a[0] - b[0], a[1] - b[1]), a, b) for a in dentro for b in fora), key=lambda t: t[0])
            segs.append((a[0], a[1], b[0], b[1])); nets.append(net); comp += w * d
            dentro.append(b); fora.remove(b)
    S = np.array(segs); N = np.array(nets)
    ax, ay, bx, by = S[:, 0][:, None], S[:, 1][:, None], S[:, 2][:, None], S[:, 3][:, None]
    cx, cy, dx, dy = S[:, 0][None, :], S[:, 1][None, :], S[:, 2][None, :], S[:, 3][None, :]

    def o(px, py, qx, qy, rx, ry):
        return (qx - px) * (ry - py) - (qy - py) * (rx - px)
    o1 = o(ax, ay, bx, by, cx, cy); o2 = o(ax, ay, bx, by, dx, dy)
    o3 = o(cx, cy, dx, dy, ax, ay); o4 = o(cx, cy, dx, dy, bx, by)
    cr = ((o1 > 1e-9) != (o2 > 1e-9)) & ((o3 > 1e-9) != (o4 > 1e-9)) & (np.abs(o1) > 1e-9) & (np.abs(o2) > 1e-9) & (np.abs(o3) > 1e-9) & (np.abs(o4) > 1e-9)
    cr &= N[:, None] != N[None, :]
    ncr = int(np.triu(cr, 1).sum())
    # --- sobreposicao e regiao
    B = {r: PL.bbox(comps[r], *P[r], info) for r in refs}
    pen = 0.0; nov = 0
    for a in MOVEIS:
        ax0, ay0, ax1, ay1 = B[a]
        if ax0 < 0.5 or ay0 < 0.5 or ax1 > PL.W - 0.5 or ay1 > PL.H - 0.5:
            pen += 200
        if LADO[a] == "P" and ax1 > X_P_MAX + 0.5:
            pen += 100 + 50 * (ax1 - X_P_MAX)
        if LADO[a] == "S" and ax0 < X_S_MIN - 0.5:
            pen += 100 + 50 * (X_S_MIN - ax0)
        for net, x, y in pads_de(a, P[a]):
            if LADO[a] == "P" and x > X_P_MAX - 1.5:
                pen += 100
            if LADO[a] == "S" and x < X_S_MIN + 1.5:
                pen += 100
        for b in refs:
            if b == a or (b in MOVEIS and b < a) or {a, b} in EXC:
                continue
            bx0, by0, bx1, by1 = B[b]
            ox = min(ax1, bx1) - max(ax0, bx0) + MARGEM; oy = min(ay1, by1) - max(ay0, by0) + MARGEM
            if ox > 0 and oy > 0:
                pen += 30 + 20 * ox * oy; nov += 1
    total = float(__import__("os").environ.get("OTIM_PESO_CR", "12")) * ncr + 0.25 * comp + pen
    if detalhe:
        return total, ncr, comp, pen, nov
    return total


def otimiza(it, semente):
    random.seed(semente)
    P = {r: tuple(PL.POS[r]) for r in refs}
    atual = custo(P); melhor = (atual, dict(P))
    T0, T1 = float(sys.argv[3]) if len(sys.argv) > 3 else 40.0, 0.2
    for k in range(it):
        T = T0 * (T1 / T0) ** (k / it)
        sig = 0.5 + min(8.0, T0 / 5) * (1 - k / it)
        Q = dict(P)
        u = random.random()
        if u < 0.12:
            a = random.choice(MOVEIS); x, y, r = Q[a]; Q[a] = (x, y, (r + random.choice((90, 180, 270))) % 360)
        elif u < 0.22:
            a = random.choice(MOVEIS); cand = [b for b in MOVEIS if b != a and LADO[b] == LADO[a]]
            b = random.choice(cand); (xa, ya, ra), (xb, yb, rb) = Q[a], Q[b]; Q[a] = (xb, yb, ra); Q[b] = (xa, ya, rb)
        else:
            a = random.choice(MOVEIS); x, y, r = Q[a]
            Q[a] = (round((x + random.gauss(0, sig)) * 4) / 4, round((y + random.gauss(0, sig)) * 4) / 4, r)
        c = custo(Q)
        if c < atual or random.random() < math.exp((atual - c) / T):
            P, atual = Q, c
            if c < melhor[0]:
                melhor = (c, dict(Q))
        if k % 5000 == 0:
            print(f"  semente {semente} it {k:6d} T {T:6.2f} atual {atual:8.1f} melhor {melhor[0]:8.1f}", flush=True)
    return melhor


if __name__ == "__main__":
    it = int(sys.argv[1]) if len(sys.argv) > 1 else 30000
    sementes = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    print("inicial:", custo({r: tuple(PL.POS[r]) for r in refs}, True))
    res = [otimiza(it, s) for s in range(sementes)]
    c, P = min(res, key=lambda t: t[0])
    print("melhor:", custo(P, True), "(total, cruzamentos, comprimento ponderado, penalidade, sobreposicoes)")
    out = {r: [round(P[r][0], 2), round(P[r][1], 2), int(P[r][2])] for r in MOVEIS}
    saida = __import__("os").environ.get("OTIM_SAIDA", "placement_otim.json")
    (HERE / saida).write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("->", saida)
