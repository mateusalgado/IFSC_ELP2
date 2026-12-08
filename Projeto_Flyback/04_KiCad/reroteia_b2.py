"""Rev. B2 (montagem): C1 passou a 22 mm (220 uF / 450 V) e BR1, R5, R6 e D2 andaram 3 mm. Parte do roteamento da B1
(rotas.json), apaga so as redes que tocam essas pecas e roteia de novo essas redes, com o resto fixo.
Uso: "C:\Program Files\KiCad\10.0\bin\python.exe" reroteia_b2.py rotas_entrada.json rotas.json
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import router_1f as R

REDES = ["/DRAIN", "/BULK", "PGND_P", "Net-(BR1-Pad3)", "Net-(BR1-Pad2)", "Net-(D2-K)"]
entrada, saida = sys.argv[1], sys.argv[2]
d = json.loads((HERE / entrada).read_text(encoding="utf-8"))
r = R.Router()
for t in d["tracks"]:
    if t["sub"] not in REDES:
        r.adiciona(t["sub"], [(t["x1"], t["y1"]), (t["x2"], t["y2"])], t["w"])
for j in d.get("jumpers", []):
    net = j["net"]
    if net in ("PGND", "SGND"):
        cand = [k for k in r.tracks if k.startswith(net)]
        net = min(cand, key=lambda k: min(abs(it.x1 - j["x1"]) + abs(it.y1 - j["y1"]) for it in r.tracks[k]))
    if net not in REDES:
        r.adiciona(net, [], 0.5, [((j["x1"], j["y1"]), (j["x2"], j["y2"]))])
r.usa_jumper = False
for net in REDES:
    ok = r.rota_rede(net)
    print(f"  {net:22s} {'ok' if ok else 'FALHA'}", flush=True)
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
for f in r.fail:
    print("  FALHA", f)
