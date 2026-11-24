"""Medidas do layout de face simples (rev. B1) para a analise da PCI:
  - comprimento de cobre por rede (trilhas de rotas.json) e largura minima usada;
  - distancias entre o controle e a potencia (pino a pino, em linha reta) e comprimento das ligacoes rapidas;
  - menor distancia real entre cobres de redes diferentes, por par de classes (IPC-2221B B2), comparada ao exigido;
  - numero de jumpers.
Saida: medidas_layout.json + impressao. Uso: "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" mede_layout.py
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import placement as PL
import router_1f as R

rt = R.Router()
rot = json.loads((HERE / "rotas.json").read_text(encoding="utf-8"))
info = json.loads((HERE / "fp_info.json").read_text(encoding="utf-8"))
comps = {}
for it in rt.pads:
    comps.setdefault(it.ref, None)


def pad(ref, num):
    return next(((p.x1 + p.x2) / 2, (p.y1 + p.y2) / 2) for p in rt.pads if p.ref == ref and p.num == num)


# ---------------- comprimento por rede ----------------
porrede = {}
for t in rot["tracks"]:
    L = math.hypot(t["x2"] - t["x1"], t["y2"] - t["y1"])
    d = porrede.setdefault(t["sub"], [0.0, 99.0])
    d[0] += L; d[1] = min(d[1], t["w"])
# ---------------- distancias controle x potencia ----------------
dist = {
    "Q1.G (gate) -> U1.6 (OUT), linha reta": math.dist(pad("Q1", "1"), pad("U1", "6")),
    "Q1.S (fonte) -> U1.3 (CS), linha reta": math.dist(pad("Q1", "3"), pad("U1", "3")),
    "Q1.D (dreno) -> U1 (pino mais proximo)": min(math.dist(pad("Q1", "2"), pad("U1", str(k))) for k in range(1, 9)),
    "T1.3 (dreno) -> U1 (pino mais proximo)": min(math.dist(pad("T1", "3"), pad("U1", str(k))) for k in range(1, 9)),
    "Q1.D (dreno) -> T1.3, linha reta": math.dist(pad("Q1", "2"), pad("T1", "3")),
    "R10.2 (estrela) -> U1.5 (GND)": math.dist(pad("R10", "2"), pad("U1", "5")),
    "C6 (desacoplamento) -> U1.7 (VCC)": min(math.dist(pad("C6", k), pad("U1", "7")) for k in ("1", "2")),
}
# ---------------- menor distancia entre cobres por par de classes ----------------
itens = [(it, it.net) for it in rt.pads if it.net and not it.net.startswith("unconnected")]
for t in rot["tracks"]:
    itens.append((R.Item(t["x1"], t["y1"], t["x2"], t["y2"], t["w"] / 2, t["sub"], "trk"), t["sub"]))
for j in rot.get("jumpers", []):
    for (x, y) in ((j["x1"], j["y1"]), (j["x2"], j["y2"])):
        itens.append((R.Item(x, y, x, y, 1.0, j["net"], "pad"), j["net"]))


def dseg(a, b):
    """distancia entre dois segmentos com raio (borda a borda)"""
    import numpy as np
    pts = [(a.x1, a.y1), (a.x2, a.y2)]
    dd = min(float(R.dist_seg(b.x1, b.y1, b.x2, b.y2, np.array(x), np.array(y))) for x, y in pts)
    pts = [(b.x1, b.y1), (b.x2, b.y2)]
    dd = min(dd, min(float(R.dist_seg(a.x1, a.y1, a.x2, a.y2, np.array(x), np.array(y))) for x, y in pts))
    return dd - a.r - b.r


def mesma(n1, n2):
    b = lambda n: "PGND" if n.startswith("PGND") else ("SGND" if n.startswith("SGND") else n)
    return b(n1) == b(n2)


def rotulo(na, nb):
    if R.lado(na) != R.lado(nb):
        return "primario x secundario"
    c = sorted((R.classe(na), R.classe(nb)), key=["DRAIN", "HV", "MV", "LV"].index)
    return f"{c[0]} x {c[1]}"


def dentro_relax(a, b):
    for (x0, y0, x1, y1, _c, _r) in PL.RELAX:
        if all(x0 <= p[0] <= x1 and y0 <= p[1] <= y1 for p in ((a.x1, a.y1), (b.x1, b.y1))):
            return True
    return False


menor = {}
for i in range(len(itens)):
    a, na = itens[i]
    for k in range(i + 1, len(itens)):
        b, nb = itens[k]
        if mesma(na, nb):
            continue
        if a.kind == "pad" and b.kind == "pad" and a.ref and a.ref == b.ref:
            continue                     # ilhas do mesmo componente: passo do encapsulamento (excecao das regras)
        if abs(a.x1 - b.x1) > 30 and abs(a.x2 - b.x2) > 30:
            continue
        d = dseg(a, b)
        key = rotulo(na, nb) + (" (area dos pinos TO-220)" if dentro_relax(a, b) else "")
        if key not in menor or d < menor[key][0]:
            menor[key] = (d, na, nb, R._clr(na, nb))
out = dict(
    comprimento_mm={k: round(v[0], 1) for k, v in sorted(porrede.items())},
    largura_min_mm={k: v[1] for k, v in sorted(porrede.items())},
    distancias_mm={k: round(v, 1) for k, v in dist.items()},
    menor_distancia={k: dict(medida_mm=round(v[0], 2), exigido_mm=v[3], redes=f"{v[1]} / {v[2]}") for k, v in sorted(menor.items())},
    jumpers=rot.get("jumpers", []), falhas=rot.get("falhas", []), placa_mm=[PL.W, PL.H])
(HERE / "medidas_layout.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
print("comprimentos (mm):")
for k in ("/DRAIN", "/SW", "/GATE", "/DRV", "/CS", "PGND_P", "/BULK", "Net-(T1-S2)", "Net-(D1-K)"):
    if k in porrede:
        print(f"  {k:14s} {porrede[k][0]:6.1f}  (largura min {porrede[k][1]} mm)")
print("distancias (mm):")
for k, v in dist.items():
    print(f"  {k:45s} {v:5.1f}")
print("menor distancia entre cobres (medida / exigida):")
for k, v in sorted(menor.items()):
    print(f"  {k:45s} {v[0]:5.2f} / {v[3]:4.2f}  {'OK' if v[0] >= v[3] - 0.05 or 'TO-220' in k else 'VIOLA'}  ({v[1]} x {v[2]})")
print("jumpers:", len(out["jumpers"]), " falhas:", len(out["falhas"]))
