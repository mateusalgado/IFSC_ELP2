"""Escreve as classes de rede (IPC-2221B B2) e as atribuicoes por nome no fonte_flyback_12V3A.kicad_pro (rev. B1).
Uso: "C:\Program Files\KiCad\10.0\bin\python.exe" atualiza_classes.py"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import placement as PL

pro = HERE / "fonte_flyback_12V3A.kicad_pro"
d = json.loads(pro.read_text(encoding="utf-8"))


def cl(nome, clr, larg, prio):
    return {"clearance": clr, "name": nome, "pcb_color": "rgba(0, 0, 0, 0.000)", "priority": prio,
            "schematic_color": "rgba(0, 0, 0, 0.000)", "track_width": larg, "tuning_profile": "",
            "via_diameter": 0.8, "via_drill": 0.4}


d["net_settings"]["classes"] = [cl("Default", 0.4, 0.5, -1), cl("MV", 0.6, 0.8, 0), cl("HV", 2.5, 1.0, 1),
                                cl("DRAIN", 2.8, 1.2, 2), cl("SEC", 0.4, 0.5, 3), cl("SEC_MV", 0.6, 2.0, 4),
                                cl("SEC_PWR", 0.4, 2.0, 5)]
pad = []
for n in sorted(PL.HV - {"/DRAIN"}):
    pad.append({"netclass": "HV", "pattern": n})
pad.append({"netclass": "DRAIN", "pattern": "/DRAIN"})
pad.append({"netclass": "MV", "pattern": "/AUX"})
pad.append({"netclass": "SEC_MV", "pattern": "Net-(T1-S2)"})
for n in sorted(PL.SEC_PWR - {"Net-(T1-S2)"}):
    pad.append({"netclass": "SEC_PWR", "pattern": n})
for n in sorted(PL.SEC - PL.SEC_PWR):
    pad.append({"netclass": "SEC", "pattern": n})
d["net_settings"]["netclass_patterns"] = pad
d["net_settings"]["netclass_assignments"] = {}
pro.write_text(json.dumps(d, indent=2), encoding="utf-8")
print(len(pad), "atribuicoes")
for p in pad:
    print(" ", p["netclass"], p["pattern"])
