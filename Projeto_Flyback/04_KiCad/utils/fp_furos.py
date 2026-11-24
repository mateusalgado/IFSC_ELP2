"""Copias de footprints da biblioteca do KiCad para fonte.pretty com FURO e ILHA ajustados as pecas compradas
(auditoria de footprints da rev. B1, 23/11/2026; fenolite: furo = terminal + 0,1-0,5 mm, anel >= 0,3 mm).
  - Varistor S14K275: terminal 0,8 mm (furo da biblioteca 0,8) -> furo 1,2, ilha 2,2 (TDK SIOV leaded)
  - Choke RN214: pino 0,8 +-0,1 (furo 0,9) -> furo 1,3, ilha 2,4 (Schaffner RN)
  - TO-220F (Q1) e TO-220AB (D1): terminal ate 1,0 x 0,7 (diagonal 1,22) -> furo 1,3, ilha oval 2,0 x 2,6
  - TL431 LP (U2): furo recomendado pela TI 0,9 (desenho LP0003A) -> furo 0,9, ilha 1,5
Uso: "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" utils\\fp_furos.py
"""
import re
from pathlib import Path

LIB = Path(r"C:\Program Files\KiCad\10.0\share\kicad\footprints")
OUT = Path(__file__).resolve().parent.parent / "fonte.pretty"

COPIAS = [
    # (biblioteca, nome original, nome novo, furo, (ilha x, ilha y) ou None para manter)
    ("Varistor", "RV_Disc_D15.5mm_W5mm_P7.5mm", "RV_Disc_D15.5mm_W5mm_P7.5mm_Furo1.2", 1.2, (2.2, 2.2)),
    ("Inductor_THT", "Choke_Schaffner_RN214-04-15.5x23.0mm", "Choke_Schaffner_RN214_Furo1.3", 1.3, (2.4, 2.4)),
    ("Package_TO_SOT_THT", "TO-220F-3_Vertical", "TO-220F-3_Vertical_Furo1.3", 1.3, (2.0, 2.6)),
    ("Package_TO_SOT_THT", "TO-220-3_Vertical", "TO-220-3_Vertical_Furo1.3", 1.2, (1.8, 3.0)),   # D1: terminal 0,88 x 0,70 (diag. 1,12): furo 1,2; ilha estreita no passo (catodo largo passa entre os anodos a 0,64 mm)
]


def ajusta(txt, novo, furo, ilha):
    txt = re.sub(r'^\(footprint "[^"]+"', f'(footprint "{novo}"', txt, count=1)
    txt = re.sub(r'\(drill (oval )?[0-9.]+( [0-9.]+)?\)', f'(drill {furo})', txt)
    if ilha:
        # so as ilhas (pad ... (size a b)): troca o primeiro (size ..) depois de cada "(pad "
        partes = txt.split("(pad ")
        for k in range(1, len(partes)):
            partes[k] = re.sub(r'\(size [0-9.]+ [0-9.]+\)', f'(size {ilha[0]} {ilha[1]})', partes[k], count=1)
        txt = "(pad ".join(partes)
    return txt


for lib, nome, novo, furo, ilha in COPIAS:
    src = (LIB / f"{lib}.pretty" / f"{nome}.kicad_mod").read_text(encoding="utf-8")
    (OUT / f"{novo}.kicad_mod").write_text(ajusta(src, novo, furo, ilha), encoding="utf-8")
    print("ok", novo)

# TL431 LP (proprio): furo 0,8 -> 0,9 e ilha 1,5
p = OUT / "TL431_TI_LP.kicad_mod"
t = p.read_text(encoding="utf-8")
partes = t.split("(pad ")
for k in range(1, len(partes)):
    partes[k] = re.sub(r'\(drill [0-9.]+\)', '(drill 0.9)', partes[k], count=1)
    partes[k] = re.sub(r'\(size [0-9.]+ [0-9.]+\)', '(size 1.5 1.5)', partes[k], count=1)
p.write_text("(pad ".join(partes), encoding="utf-8")
print("ok TL431_TI_LP (furo 0,9, ilha 1,5)")
