"""Previa do placement (face simples): contornos dos componentes, ilhas coloridas pela classe de tensao, barreira de
isolacao, furos, ratsnest (arvore geradora minima por rede) e numero de cruzamentos do ratsnest - indicador de quantos
jumpers uma placa de face simples exigiria. Saida: imagens/preview_placement.svg (+ .png via Chrome headless).
Uso: "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" preview_placement.py
"""
import json
import math
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from placement import POS, W, H, SLOTS, bbox, pad_abs, checa, classe_rede, BARREIRA_X, ISOL
from sexp import parse, find, find_all

info = json.loads((HERE / "fp_info.json").read_text(encoding="utf-8"))
doc = parse((HERE / "netlist.net").read_text(encoding="utf-8"))[0]
comps = {str(find(c, "ref")[1]): str(find(c, "footprint")[1]) for c in find_all(find(doc, "components"), "comp")}
padnet = {}
for n in find_all(find(doc, "nets"), "net"):
    nm = str(find(n, "name")[1])
    for node in find_all(n, "node"):
        padnet[(str(find(node, "ref")[1]), str(find(node, "pin")[1]))] = nm

COR = {"HV": "#d62728", "MV": "#ff7f0e", "LVP": "#1f77b4", "SEC": "#2ca02c", "SEC_PWR": "#17becf", "NC": "#999999"}
S = 8.0  # px por mm
els = []


def L(x0, y0, x1, y1, c="#999", w=1, dash=""):
    els.append(f'<line x1="{x0*S:.1f}" y1="{y0*S:.1f}" x2="{x1*S:.1f}" y2="{y1*S:.1f}" stroke="{c}" stroke-width="{w}" {dash}/>')


els.append(f'<rect x="0" y="0" width="{W*S}" height="{H*S}" fill="#fbfaf3" stroke="#000" stroke-width="2"/>')
# faixa de isolacao
els.append(f'<rect x="{(BARREIRA_X-ISOL/2)*S}" y="0" width="{ISOL*S}" height="{H*S}" fill="#ffe9e9"/>')
for (x, y0, y1) in SLOTS:
    els.append(f'<rect x="{(x-0.6)*S}" y="{y0*S}" width="{1.2*S}" height="{(y1-y0)*S}" fill="#444"/>')
pads = {}
for ref, fp in comps.items():
    if ref not in POS or fp not in info:
        continue
    x0, y0, x1, y1 = bbox(fp, *POS[ref], info)
    els.append(f'<rect x="{x0*S:.1f}" y="{y0*S:.1f}" width="{(x1-x0)*S:.1f}" height="{(y1-y0)*S:.1f}" fill="none" stroke="#777" stroke-width="1"/>')
    els.append(f'<text x="{(x0+x1)/2*S:.1f}" y="{(y0+y1)/2*S+4:.1f}" font-size="11" text-anchor="middle" font-family="Arial" fill="#333">{ref}</text>')
    sz = {p["num"]: max(p["sx"], p["sy"]) / 2 for p in info[fp]["pads"]}
    for num, (px, py) in pad_abs(fp, *POS[ref], info).items():
        net = padnet.get((ref, num), "")
        cl = classe_rede(net) if net else "NC"
        els.append(f'<circle cx="{px*S:.1f}" cy="{py*S:.1f}" r="{sz.get(num,1)*S:.1f}" fill="{COR[cl]}" fill-opacity="0.75"/>')
        if net and not net.startswith("unconnected"):
            pads.setdefault(net, []).append((px, py))
# ratsnest: arvore geradora minima por rede
segs = []
for net, pts in pads.items():
    if len(pts) < 2:
        continue
    dentro = [pts[0]]; fora = pts[1:]
    while fora:
        d, a, b = min(((math.dist(a, b), a, b) for a in dentro for b in fora), key=lambda t: t[0])
        segs.append((net, a, b)); dentro.append(b); fora.remove(b)


def cruza(p1, p2, p3, p4):
    def o(a, b, c):
        return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])
    if {p1, p2} & {p3, p4}:
        return False
    return (o(p1, p2, p3) > 0) != (o(p1, p2, p4) > 0) and (o(p3, p4, p1) > 0) != (o(p3, p4, p2) > 0)


nx = 0
pares = []
for i in range(len(segs)):
    for j in range(i + 1, len(segs)):
        if segs[i][0] != segs[j][0] and cruza(segs[i][1], segs[i][2], segs[j][1], segs[j][2]):
            nx += 1; pares.append((segs[i][0], segs[j][0]))
ROTAS = "--rotas" in sys.argv
if ROTAS:
    # trilhas roteadas (rotas.json) por cima, na cor da classe; jumpers em preto tracejado; falhas em magenta
    r = json.loads((HERE / "rotas.json").read_text(encoding="utf-8"))
    for t in r["tracks"]:
        cl = classe_rede(t["net"]) if t["net"] in padnet.values() else "LVP"
        els.append(f'<line x1="{t["x1"]*S:.1f}" y1="{t["y1"]*S:.1f}" x2="{t["x2"]*S:.1f}" y2="{t["y2"]*S:.1f}" stroke="{COR[cl]}" stroke-width="{t["w"]*S:.1f}" stroke-linecap="round" stroke-opacity="0.85"/>')
    for j in r.get("jumpers", []):
        L(j["x1"], j["y1"], j["x2"], j["y2"], "#000", 3, 'stroke-dasharray="6,3"')
    for (net, pref) in r.get("falhas", []):
        ref, num = pref.split(".")
        if ref in POS and comps.get(ref) in info:
            px, py = pad_abs(comps[ref], *POS[ref], info)[num]
            els.append(f'<circle cx="{px*S:.1f}" cy="{py*S:.1f}" r="14" fill="none" stroke="#e0f" stroke-width="3"/>')
else:
    for net, a, b in segs:
        L(a[0], a[1], b[0], b[1], COR[classe_rede(net)], 1.2)
probs, _ = checa(comps, info)
els.append(f'<text x="8" y="{H*S-8}" font-size="14" font-family="Arial" fill="#000">{W:.0f} x {H:.0f} mm | cruzamentos do ratsnest: {nx} | sobreposicoes: {len(probs)}</text>')
svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*S}" height="{H*S}" viewBox="0 0 {W*S} {H*S}">' + "".join(els) + "</svg>"
out = HERE / "imagens" / ("preview_rotas.svg" if ROTAS else "preview_placement.svg")
out.write_text(svg, encoding="utf-8")
html = out.with_suffix(".html")
html.write_text(f'<html><body style="margin:0">{svg}</body></html>', encoding="utf-8")
chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--screenshot={out.with_suffix('.png')}", f"--window-size={int(W*S)},{int(H*S)}", html.resolve().as_uri()], capture_output=True)
html.unlink()
from collections import Counter
print(f"cruzamentos: {nx}; sobreposicoes: {len(probs)}")
for p in probs[:20]:
    print("  ", p)
print("pares que mais cruzam:", Counter(tuple(sorted(p)) for p in pares).most_common(12))
