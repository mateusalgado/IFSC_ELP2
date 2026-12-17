"""Etapa pos-roteamento da placa de face simples (rev. B1), em uma tacada:
  1. gera_pcb.py (placa a partir do placement + rotas.json);
  2. DRC com as regras IPC-2221B B2 (drc_B1.json) e verificacao contra o esquematico (os jumpers W nao estao no
     esquematico de proposito: sao fio, nao componente eletrico);
  3. Gerbers de FACE SIMPLES (B.Cu, F.Silkscreen, Edge.Cuts) + furacao Excellon -> gerbers_B1/ e o .zip;
  4. imagens: cobre (B.Cu espelhado, como a face e vista por baixo), serigrafia + contornos, placa completa, cobre em
     preto e branco para transferencia termica (NAO espelhado: o papel vira sobre o cobre) e as folhas A4 em escala 1:1
     (imprime_placa.py -> imagens/pcb_B1_impressao_A4.pdf); 3D topo, fundo e isometrico;
  5. medidas do layout (mede_layout.py) -> medidas_layout.json.
Uso: "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" exporta_fab.py
"""
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PY = r"C:\Program Files\KiCad\10.0\bin\python.exe"
CLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PCB = HERE / "fonte_flyback_12V3A.kicad_pcb"
GB = HERE / "gerbers_B1"
IMG = HERE / "imagens"
D3 = HERE / "3d"


def run(args, **kw):
    r = subprocess.run([str(a) for a in args], capture_output=True, text=True, **kw)
    if r.returncode != 0:
        print("ERRO:", " ".join(str(a) for a in args)); print(r.stdout[-2000:], r.stderr[-2000:])
    return r


def svg_png(svg, png, w=1600, h=1450):
    html = svg.with_suffix(".html")
    html.write_text(f'<html><body style="margin:0;background:#fff"><img src="{svg.name}" style="width:100%"></body></html>', encoding="utf-8")
    run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--screenshot={png}", f"--window-size={w},{h}", html.resolve().as_uri()])
    html.unlink()


# 1. placa
print(run([PY, HERE / "gera_pcb.py"], cwd=HERE).stdout)
# 2. DRC
run([CLI, "pcb", "drc", "--severity-all", "--refill-zones", "--format", "json", "-o", HERE / "drc_B1.json", PCB])
run([CLI, "pcb", "drc", "--severity-all", "--schematic-parity", "--format", "json", "-o", HERE / "drc_B1_paridade.json", PCB])
d = json.loads((HERE / "drc_B1.json").read_text(encoding="utf-8"))
from collections import Counter
viol = [v for v in d.get("violations", []) if v.get("severity") == "error"]
avisos = [v for v in d.get("violations", []) if v.get("severity") != "error"]
print(f"DRC: {len(viol)} erros, {len(avisos)} avisos, {len(d.get('unconnected_items', []))} nao conectados")
print("  erros:", Counter(v["type"] for v in viol).most_common())
print("  avisos:", Counter(v["type"] for v in avisos).most_common())
p = json.loads((HERE / "drc_B1_paridade.json").read_text(encoding="utf-8"))
print(f"paridade com o esquematico: {len(p.get('schematic_parity', []))} itens (jumpers W esperados)")
for v in p.get("schematic_parity", [])[:12]:
    print("   ", v.get("description"), [i.get("description") for i in v.get("items", [])][:2])
# 3. Gerbers de face simples
if GB.exists():
    shutil.rmtree(GB)
GB.mkdir()
run([CLI, "pcb", "export", "gerbers", "-o", GB, "-l", "B.Cu,F.Silkscreen,Edge.Cuts", "--subtract-soldermask", PCB])
run([CLI, "pcb", "export", "drill", "-o", GB, "--format", "excellon", "--excellon-separate-th", "--generate-map", "--map-format", "gerberx2", PCB])
z = HERE / "gerbers_B1_face_simples.zip"
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
    for f in sorted(GB.iterdir()):
        zf.write(f, f.name)
print("Gerbers:", [f.name for f in sorted(GB.iterdir())], "->", z.name)
# 4. imagens
for nome, camadas, extra in (("pcb_B1_cobre", "B.Cu,Edge.Cuts", ["--mirror"]),
                             ("pcb_B1_serigrafia", "F.Silkscreen,F.Courtyard,Edge.Cuts", []),
                             ("pcb_B1_topo_pb", "F.Silkscreen,Edge.Cuts", ["--black-and-white"]),            # lado de cima em preto, para prensar (imprime_placa.py espelha)
                             ("pcb_B1_completa", "B.Cu,F.Silkscreen,Edge.Cuts", []),
                             ("pcb_B1_transferencia", "B.Cu,Edge.Cuts", ["--black-and-white"])):   # sem espelho: o papel vira sobre o cobre
    out = IMG / f"{nome}.svg"
    run([CLI, "pcb", "export", "svg", "-o", out, "-l", camadas, "--mode-single", "--page-size-mode", "2", "--exclude-drawing-sheet", *extra, PCB])
    if out.exists():
        svg_png(out, out.with_suffix(".png"))
print(run([PY, HERE / "imprime_placa.py"], cwd=HERE).stdout.strip())
for nome, args in (("pcb_B1_3d_topo", ["--side", "top"]), ("pcb_B1_3d_fundo", ["--side", "bottom"]),
                   ("pcb_B1_3d_iso", ["--rotate", "-45,0,45", "--perspective"])):
    run([CLI, "pcb", "render", "-o", D3 / f"{nome}.png", "--width", "1800", "--height", "1300", "--quality", "high", "--background", "opaque", *args, PCB])
print("imagens:", sorted(p.name for p in IMG.glob("pcb_B1_*.png")), sorted(p.name for p in D3.glob("pcb_B1_*.png")))
# 5. medidas
print(run([PY, HERE / "mede_layout.py"], cwd=HERE).stdout)
