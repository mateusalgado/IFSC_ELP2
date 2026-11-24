"""Aplicacao do curto em 264 V~ sem e com R21 = 1 ohm em paralelo com L2 (casos curto_264V e curto_264V_amort).
Le os .raw por memmap (so a janela t_on-0,3 ms .. t_on+1,2 ms) e grava fig_curto_264V_amort.png nesta pasta.
Uso (WSL, LTspice fechado): ELP2_RUNS_LOCAL=/mnt/c/Users/mateu/ELP2_sim_runs/REV_B1 python3 plota_curto_264.py
"""
import re
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from runs_dir import raw_path

T_ON = 60e-3
T0, T1 = T_ON - 0.3e-3, T_ON + 1.2e-3


def header(path):
    with open(path, "rb") as f:
        head = f.read(200000)
    if head[1:2] == b"\x00":
        enc = "utf-16-le"; mark = "Binary:\n".encode(enc)
    else:
        enc = "latin-1"; mark = b"Binary:\n"
    idx = head.find(mark)
    hdr = head[:idx].decode(enc)
    npts = int(re.search(r"No\. Points:\s*(\d+)", hdr).group(1))
    nvars = int(re.search(r"No\. Variables:\s*(\d+)", hdr).group(1))
    flags = re.search(r"Flags:\s*(.*)", hdr).group(1)
    names = [l.split()[1].lower() for l in hdr.split("Variables:")[-1].strip().splitlines() if len(l.split()) >= 2 and l.split()[0].isdigit()]
    return names, npts, nvars, "double" in flags, idx + len(mark)


def janela(case):
    path = raw_path(case)
    names, npts, nvars, dbl, start = header(path)
    rec = np.dtype([("t", "<f8")] + [(f"v{i}", "<f8" if dbl else "<f4") for i in range(1, nvars)])
    mm = np.memmap(path, dtype=rec, mode="r", offset=start, shape=(npts,))
    t = np.abs(np.asarray(mm["t"]))
    i0, i1 = np.searchsorted(t, T0), np.searchsorted(t, T1)
    col = {nm: f"v{i}" for i, nm in enumerate(names) if i > 0}
    v = lambda nm: np.asarray(mm[col[nm]][i0:i1], dtype=np.float64)
    return dict(t=t[i0:i1], vds=v("v(drain)") - v("v(sw)"), ip=v("i(l_p)"), vb=v("v(vout)") - v("v(sgnd)"))


casos = (("curto_264V", "sem amortecimento", "C3"), ("curto_264V_amort", "R21 = 1 Ω em paralelo com L2", "C0"))
fig, ax = plt.subplots(3, 1, figsize=(9, 7.2), sharex=True)
for case, lab, cor in casos:
    d = janela(case)
    tm = (d["t"] - T_ON) * 1e3
    ax[0].plot(tm, d["vds"], cor, lw=0.6, label=f"{lab}: máx {d['vds'][tm >= 0].max():.0f} V")
    ax[1].plot(tm, d["ip"], cor, lw=0.6, label=f"{lab}: máx {d['ip'][tm >= 0].max():.2f} A")
    ax[2].plot(tm, d["vb"], cor, lw=0.8, label=f"{lab}: mín {d['vb'][tm >= 0].min():.2f} V")
ax[0].axhline(585, color="k", ls="--", lw=0.8); ax[0].text(-0.28, 590, "585 V (90 % de 650 V)", fontsize=8)
ax[0].set_ylabel("V$_{DS}$ (V)"); ax[1].set_ylabel("I$_p$ (A)"); ax[2].set_ylabel("V(banco C10–C12) (V)")
ax[2].axhline(0, color="k", lw=0.6); ax[2].set_xlabel("tempo após a aplicação do curto (ms)")
for a in ax:
    a.grid(alpha=.3); a.legend(fontsize=8, loc="upper right")
fig.suptitle("Aplicação do curto na saída em 264 V~ (curto de 10 mΩ, modelo linear) [S]")
fig.tight_layout(); fig.savefig(HERE / "fig_curto_264V_amort.png", dpi=140)
print("fig_curto_264V_amort.png")
