"""Roteia de novo so as redes pedidas, partindo de um roteamento salvo; o resto fica fixo.
Redes a refazer: as listadas em ROTA_REDES (separadas por virgula) ou, sem isso, todas as que tocam os
componentes de ROTA_REFS. Usa a ordem de router_1f.ORDEM, com remocao/re-roteamento e jumpers so no fim.
ROTA_GUIA: arquivo JSON com trilhas tracadas a mao (ficam fixas).
Uso: "C:\Program Files\KiCad\10.0\bin\python.exe" reroteia_parcial.py rotas_entrada.json rotas_saida.json
"""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import router_1f as R

entrada, saida = sys.argv[1], sys.argv[2]
d = json.loads((HERE / entrada).read_text(encoding="utf-8"))
r = R.Router()
redes = [n for n in os.environ.get("ROTA_REDES", "").split(",") if n]
if not redes:
    refs = set(os.environ.get("ROTA_REFS", "").split(","))
    redes = sorted({p.net for p in r.pads if p.ref in refs and p.net and not p.net.startswith("unconnected")})
ordem = [n for n in (R.ORDEM_ENV or R.ORDEM) if n in redes] + [n for n in redes if n not in (R.ORDEM_ENV or R.ORDEM)]
print("redes a refazer:", ordem, flush=True)
for t in d["tracks"]:
    if t["sub"] not in redes:
        r.adiciona(t["sub"], [(t["x1"], t["y1"]), (t["x2"], t["y2"])], t["w"])
for j in d.get("jumpers", []):
    net = j["net"]
    if net in ("PGND", "SGND"):
        # sub-rede do jumper: a da trilha original (refeita ou nao) mais proxima de uma das pontas
        cand = [t for t in d["tracks"] if t["sub"].startswith(net)]
        if not cand:
            continue
        net = min(cand, key=lambda t: min(abs(t[a] - j["x1"]) + abs(t[b] - j["y1"]) for a, b in (("x1", "y1"), ("x2", "y2"))))["sub"]
    if net not in redes:
        r.adiciona(net, [], 0.5, [((j["x1"], j["y1"]), (j["x2"], j["y2"]))])
# trilhas-guia (tracadas a mao): {rede: [{"w": largura, "pts": [[x, y], ...]}, ...]}; o roteador so completa o que faltar
guia = json.loads((HERE / os.environ["ROTA_GUIA"]).read_text(encoding="utf-8")) if os.environ.get("ROTA_GUIA") else {}
for net, pols in guia.items():
    if net.startswith("_"):
        continue
    for pol in pols:
        r.adiciona(net, [tuple(p) for p in pol["pts"]], pol["w"])
for t in d["tracks"]:                      # trechos do roteamento anterior que a guia manda manter
    for (net, x0, y0, x1, y1) in guia.get("_mantem", []):
        if t["sub"] == net and x0 <= min(t["x1"], t["x2"]) and max(t["x1"], t["x2"]) <= x1 and y0 <= min(t["y1"], t["y2"]) and max(t["y1"], t["y2"]) <= y1:
            r.adiciona(net, [(t["x1"], t["y1"]), (t["x2"], t["y2"])], t["w"])
r.usa_jumper = False
fixas = [n for n in r.tracks if n not in redes or n in guia]
for n in fixas:
    r.ripped[n] = 99                      # as redes fixas nao podem ser arrancadas
r.run(ordem, rodadas=int(os.environ.get("ROTA_RODADAS", "4")))
if r.fail and os.environ.get("ROTA_SEM_JUMPER") != "1":
    r.usa_jumper = True
    for net in sorted({f[0] for f in r.fail}):
        r.remove(net)
        r.fail = [f for f in r.fail if f[0] != net]
        ok = r.rota_rede(net)
        print(f"  com jumper {net:22s} {'ok' if ok else 'FALHA'}", flush=True)
tracks = []
for net, lst in r.tracks.items():
    knet = "PGND" if net.startswith("PGND") else ("SGND" if net.startswith("SGND") else net)
    for it in lst:
        tracks.append(dict(net=knet, sub=net, layer="B.Cu", x1=round(it.x1, 4), y1=round(it.y1, 4), x2=round(it.x2, 4), y2=round(it.y2, 4), w=round(2 * it.r, 3)))
tracks = R.acabamento(r, tracks)
jumpers = [dict(net="PGND" if n.startswith("PGND") else ("SGND" if n.startswith("SGND") else n), x1=round(a, 3), y1=round(b, 3), x2=round(c, 3), y2=round(e, 3))
           for n, lst in r.jumpers.items() for (a, b, c, e) in lst]
(HERE / saida).write_text(json.dumps(dict(tracks=tracks, vias=[], jumpers=jumpers, falhas=r.fail), indent=1), encoding="utf-8")
print(f"trilhas: {len(tracks)}  jumpers: {len(jumpers)}  falhas: {len(r.fail)}")
for j in jumpers:
    print("  JUMPER", j)
for f in r.fail:
    print("  FALHA", f)
