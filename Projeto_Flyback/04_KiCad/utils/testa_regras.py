"""Ensaio de cobertura do DRC (placa de face simples): prova que cada regra do .kicad_dru e cada classe de rede
(IPC-2221B B2) realmente DISPARA. Para cada regra, numa COPIA da placa, coloca um par de trilhas que viola so aquela
regra FORA do contorno da placa (longe do cobre roteado, para o KiCad nao fundir a trilha de teste com uma rede vizinha),
roda o DRC do kicad-cli e confere a mensagem.
  1. classe HV (2,5 mm)      /BULK  x /VCC a 1,0 mm
  2. classe DRAIN (2,8 mm)   /DRAIN x /VCC a 2,0 mm
  3. classe MV (0,6 mm)      /AUX   x /VCC a 0,45 mm
  4. isolacao_prim_sec       SGND   x PGND a 3,0 mm
  5. face_simples            trilha /VCC na face de componentes (F.Cu)
  6. largura_HV              /BULK com 0,5 mm
  7. largura_SEC_potencia    /VO com 0,5 mm (minimo 0,8 mm)
  8. borda                   /VCC a 0,2 mm da borda
Uso: "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" utils\\testa_regras.py   (gera teste_regras/ e resultado.json)
"""
import json
import shutil
import subprocess
from pathlib import Path

import pcbnew

HERE = Path(__file__).resolve().parent.parent
T = HERE / "teste_regras"
T.mkdir(exist_ok=True)
CLI = "C:/Program Files/KiCad/10.0/bin/kicad-cli.exe"
for f in ("fonte_flyback_12V3A.kicad_pcb", "fonte_flyback_12V3A.kicad_pro", "fonte_flyback_12V3A.kicad_dru", "fp-lib-table"):
    shutil.copy(HERE / f, T / f)
if not (T / "fonte.pretty").exists():
    shutil.copytree(HERE / "fonte.pretty", T / "fonte.pretty")
mm = lambda x, y: pcbnew.VECTOR2I(int(x * 1e6), int(y * 1e6))


def area_livre(b, lado=6.0):
    """canto superior esquerdo de um quadrado lado x lado sem cobre nem contorno de componente (busca em grade de 1 mm)"""
    caixas = []
    for t in b.GetTracks():
        bb = t.GetBoundingBox(); caixas.append((bb.GetX() / 1e6, bb.GetY() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6))
    for f in b.GetFootprints():
        bb = f.GetBoundingBox(False, False); caixas.append((bb.GetX() / 1e6, bb.GetY() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6))
    for z in b.Zones():
        bb = z.GetBoundingBox(); caixas.append((bb.GetX() / 1e6, bb.GetY() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6))
    W, H = 110, 100
    for y in range(3, int(H - lado - 3)):
        for x in range(3, int(W - lado - 3)):
            x0, y0, x1, y1 = x - 3, y - 3, x + lado + 3, y + lado + 3
            if all(x1 < a0 or x0 > a1 or y1 < b0 or y0 > b1 for (a0, b0, a1, b1) in caixas):
                return float(x), float(y)
    raise RuntimeError("sem area livre")


TESTES = [
    ("HV (2,5 mm)", "'HV'", [("/BULK", 0, 0, 5, 0, 1.0), ("/VCC", 0, 1.0 + 0.5 + 0.25, 5, 1.0 + 0.5 + 0.25, 0.5)]),
    ("DRAIN (2,8 mm)", "'DRAIN'", [("/DRAIN", 0, 0, 5, 0, 1.2), ("/VCC", 0, 2.0 + 0.6 + 0.25, 5, 2.0 + 0.6 + 0.25, 0.5)]),
    ("MV (0,6 mm)", "'MV'", [("/AUX", 0, 0, 5, 0, 0.8), ("/VCC", 0, 0.45 + 0.4 + 0.25, 5, 0.45 + 0.4 + 0.25, 0.5)]),
    ("isolacao_prim_sec", "'isolacao_prim_sec'", [("PGND", 0, 0, 5, 0, 0.8), ("SGND", 0, 3.0 + 0.8, 5, 3.0 + 0.8, 0.8)]),
    ("face_simples", "'face_simples'", [("/VCC", 0, 0, 5, 0, 0.5, "F")]),
    ("largura_HV", "'largura_HV'", [("/BULK", 0, 0, 5, 0, 0.5)]),
    ("largura_SEC_potencia", "'largura_SEC_potencia'", [("/VO", 0, 0, 5, 0, 0.5)]),
    ("borda", "'borda'", None),
]
res = {}
# a placa e densa: os pares de teste ficam FORA do contorno (x = 125 mm); distancia e largura valem em qualquer lugar
x0, y0 = 125.0, 40.0
print(f"pares de teste em ({x0:.0f}, {y0:.0f}) mm, fora do contorno")
for nome, chave, trilhas in TESTES:
    b = pcbnew.LoadBoard(str(HERE / "fonte_flyback_12V3A.kicad_pcb"))
    nets = {}
    for i in range(b.GetNetCount()):
        n = b.FindNet(i)
        if n:
            nets[n.GetNetname()] = n
    itens = trilhas if trilhas else [("/VCC", 40 - x0, 99.55 - y0 - 1, 44 - x0, 99.55 - y0 - 1, 0.5)]
    for it in itens:
        net, ax, ay, bx, by, w = it[:6]
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(mm(x0 + ax, y0 + ay + 1)); t.SetEnd(mm(x0 + bx, y0 + by + 1)); t.SetWidth(int(w * 1e6))
        t.SetLayer(pcbnew.F_Cu if len(it) > 6 else pcbnew.B_Cu); t.SetNet(nets[net]); b.Add(t)
    arq = T / "teste.kicad_pcb"
    pcbnew.SaveBoard(str(arq), b)
    shutil.copy(T / "fonte_flyback_12V3A.kicad_pro", T / "teste.kicad_pro")
    shutil.copy(T / "fonte_flyback_12V3A.kicad_dru", T / "teste.kicad_dru")
    subprocess.run([CLI, "pcb", "drc", "--severity-error", "--format", "json", "-o", str(T / "drc_teste.json"), str(arq)], capture_output=True, text=True)
    d = json.loads((T / "drc_teste.json").read_text(encoding="utf-8"))
    achou = [v["description"] for v in d["violations"] if chave in v["description"]]
    res[nome] = achou[:2]
    print(f"  {nome:24s} {'DISPAROU' if achou else 'NAO DISPAROU'}  {achou[0][:90] if achou else ''}")
(T / "resultado.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
print("faltou disparar:", [k for k, v in res.items() if not v])
