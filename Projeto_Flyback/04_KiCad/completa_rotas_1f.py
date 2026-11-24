"""Completa um roteamento salvo (rotas JSON) re-roteando SO as redes que ficaram com falha, sem mexer no resto.
Usado para fechar a variante escolhida (variantes/rotas_v1.json): a unica falha era /DRV (U1.6 OUT ate R7/D3); aqui ela
pode usar um jumper de fio curto, so como ultimo recurso.
Uso: "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" completa_rotas_1f.py variantes/rotas_v1.json rotas.json [/DRV,...]
"""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
entrada, saida = sys.argv[1], sys.argv[2]
extra = sys.argv[3] if len(sys.argv) > 3 else ""
os.environ["ROTA_JUMPER_EXTRA"] = extra
import router_1f as R

d = json.loads((HERE / entrada).read_text(encoding="utf-8"))
r = R.Router()
for t in d["tracks"]:
    r.adiciona(t["sub"], [(t["x1"], t["y1"]), (t["x2"], t["y2"])], t["w"])
for j in d.get("jumpers", []):
    net = j["net"]
    if net == "PGND" or net == "SGND":            # descobre a sub-rede pelo trecho mais proximo
        cand = [k for k in r.tracks if k.startswith(net)]
        net = min(cand, key=lambda k: min(abs(it.x1 - j["x1"]) + abs(it.y1 - j["y1"]) for it in r.tracks[k]))
    r.adiciona(net, [], 0.5, [((j["x1"], j["y1"]), (j["x2"], j["y2"]))])
falhas = sorted({f[0] for f in d.get("falhas", [])})
print("redes com falha:", falhas)
r.usa_jumper = True
for net in falhas:
    r.remove(net)
    ok = r.rota_rede(net)
    print(f"  {net}: {'ok' if ok else 'FALHA'}")
tracks = []
for net, lst in r.tracks.items():
    knet = "PGND" if net.startswith("PGND") else ("SGND" if net.startswith("SGND") else net)
    for it in lst:
        tracks.append(dict(net=knet, sub=net, layer="B.Cu", x1=round(it.x1, 4), y1=round(it.y1, 4), x2=round(it.x2, 4), y2=round(it.y2, 4), w=round(2 * it.r, 3)))
jumpers = [dict(net="PGND" if n.startswith("PGND") else ("SGND" if n.startswith("SGND") else n), x1=round(a, 3), y1=round(b, 3), x2=round(c, 3), y2=round(e, 3))
           for n, lst in r.jumpers.items() for (a, b, c, e) in lst]
(HERE / saida).write_text(json.dumps(dict(tracks=tracks, vias=[], jumpers=jumpers, falhas=r.fail), indent=1), encoding="utf-8")
print(f"trilhas: {len(tracks)}  jumpers: {len(jumpers)}  falhas: {len(r.fail)}")
for j in jumpers:
    print("  JUMPER", j)
for f in r.fail:
    print("  FALHA", f)
