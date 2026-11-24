"""Figuras da verificacao B1 a partir de dados_figuras.npz (gerado por verifica_b1.py).
Uso (WSL, com matplotlib): python3 plota_verificacao.py   -> fig_*.png nesta pasta.
"""
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
d = np.load(HERE / "dados_figuras.npz")
tr = json.loads((HERE.parent.parent / "02_Calculos" / "resultados" / "trafo.json").read_text(encoding="utf-8"))
LP, NP, AE = tr["Lp_real"], tr["Np"], tr["Ae"] * 1e-4
AMIN = tr.get("Amin", tr["Ae"]) * 1e-4          # secao minima (trafo.json)
plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": 0.3})


def us(t):
    return (t - t[0]) * 1e6


# 1) dreno + corrente do primario (90 V vale e 264 V), com gate
fig, ax = plt.subplots(3, 2, figsize=(11, 7.5), sharex="col")
for j, (caso, tit) in enumerate((("regime_90V_100pct", "90 V~, 100 % (vale do barramento)"), ("regime_264V_100pct", "264 V~, 100 % (pico de V_DS)"))):
    t = us(d[f"{caso}_t"])
    ax[0, j].plot(t, d[f"{caso}_vds"], "C3", lw=1); ax[0, j].axhline(650, color="k", ls="--", lw=0.8); ax[0, j].axhline(520, color="C1", ls=":", lw=0.8)
    ax[0, j].set_ylabel("v_DS (V)"); ax[0, j].set_title(tit)
    ax[1, j].plot(t, d[f"{caso}_ip"], "C0", lw=1, label="i_p (primário)"); ax[1, j].axhline(2.65, color="C1", ls=":", lw=0.8, label="limite mín. 2,65 A")
    ax[1, j].set_ylabel("A"); ax[1, j].legend(loc="upper right", fontsize=7)
    ax[2, j].plot(t, d[f"{caso}_vgs"], "C2", lw=1, label="v_GS"); ax[2, j].plot(t, d[f"{caso}_isns"] * 10, "C4", lw=1, label="v_ISENSE ×10")
    ax[2, j].set_ylabel("V"); ax[2, j].set_xlabel("tempo (µs)"); ax[2, j].legend(loc="upper right", fontsize=7)
ax[0, 0].text(0.01, 0.9, "650 V (V_(BR)DSS) / 520 V (80 %)", transform=ax[0, 0].transAxes, fontsize=7)
fig.suptitle("Q1 STF13N65M2 – tensão de dreno, corrente do primário e comando (LTspice, rev. B1)")
fig.tight_layout(); fig.savefig(HERE / "fig_dreno_corrente_primario.png", dpi=140); plt.close(fig)

# 2) corrente do secundario mostrando o MCD (pior caso: bulk_min_90V no vale)
fig, ax = plt.subplots(2, 1, figsize=(9, 5.5), sharex=True)
caso = "bulk_min_90V"
t = us(d[f"{caso}_t"])
ax[0].plot(t, d[f"{caso}_ip"], "C0", lw=1, label="i_p")
ax[0].plot(t, d[f"{caso}_idd"] / tr["n_real"], "C1", lw=1, label="i_D1 / n")
ax[0].set_ylabel("A"); ax[0].legend(loc="upper right", fontsize=8)
ax[0].set_title("90 V~, 100 %, C1 = 120 µF (−20 %), vale do barramento: corrente do secundário zera antes do próximo ciclo (MCD)")
ax[1].plot(t, d[f"{caso}_idd"], "C1", lw=1, label="i_D1 (secundário)")
ax[1].plot(t, d[f"{caso}_drv"] > 5, "k", lw=0.8, label="comando (1 = ligado)")
ax[1].set_ylabel("A"); ax[1].set_xlabel("tempo (µs)"); ax[1].legend(loc="upper right", fontsize=8)
fig.tight_layout(); fig.savefig(HERE / "fig_secundario_MCD.png", dpi=140); plt.close(fig)

# 3) B no nucleo: regime (90/264 V), partida 264 V e curto (modelo linear)
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
for caso, cor in (("regime_90V_100pct", "C0"), ("regime_264V_100pct", "C2")):
    t = us(d[f"{caso}_t"])
    ax[0].plot(t, LP * d[f"{caso}_ip"] / (NP * AE), cor, lw=1, label=caso)
ax[0].axhline(0.39, color="k", ls="--", lw=0.8, label="B_sat ≈ 0,39 T (100 °C, adotado)")
ax[0].set_ylabel("B (T) na seção A_e"); ax[0].set_xlabel("tempo (µs)"); ax[0].legend(fontsize=7); ax[0].set_title("Regime: B = L_p·i_p/(N_p·A_e)")
tp = d["partida_264V_t"] * 1e3
ax[1].plot(tp, LP * d["partida_264V_ip"] / (NP * AE), "C3", lw=0.6, label="partida 264 V (A_e)")
ax[1].plot(tp, LP * d["partida_264V_ip"] / (NP * AMIN), "C1", lw=0.4, alpha=0.6, label=f"partida 264 V (A_mín = {AMIN*1e6:.0f} mm²)")
ax[1].axhline(0.39, color="k", ls="--", lw=0.8)
ax[1].set_xlim(0, 12); ax[1].set_xlabel("tempo (ms)"); ax[1].set_ylabel("B (T)"); ax[1].legend(fontsize=7); ax[1].set_title("Partida em 264 V: ciclos no limite de corrente")
fig.tight_layout(); fig.savefig(HERE / "fig_B_nucleo.png", dpi=140); plt.close(fig)

# 4) VCC na partida
fig, ax = plt.subplots(2, 1, figsize=(9, 5.5), sharex=True)
for caso, cor in (("partida_90V", "C0"), ("partida_264V", "C3")):
    t = d[f"{caso}_t"] * 1e3
    ax[0].plot(t, d[f"{caso}_vcc"], cor, lw=1, label=caso)
    ax[1].plot(t, d[f"{caso}_vo"], cor, lw=1, label=caso)
for y, txt in ((8.4, "liga 8,4 V"), (7.6, "desliga 7,6 V típ."), (8.2, "desliga 8,2 V máx. (datasheet)")):
    ax[0].axhline(y, color="k", ls="--" if y != 8.2 else ":", lw=0.8); ax[0].text(80, y + 0.1, txt, fontsize=7)
ax[0].set_ylabel("VCC (V)"); ax[0].legend(fontsize=8, loc="lower right")
ax[1].set_ylabel("v_o (V)"); ax[1].set_xlabel("tempo após o UVLO (ms)"); ax[1].axhline(11.4, color="k", ls=":", lw=0.8)
ax[0].set_title("Partida: afundamento do VCC até o auxiliar assumir e subida de v_o")
fig.tight_layout(); fig.savefig(HERE / "fig_VCC_partida.png", dpi=140); plt.close(fig)

# 5) curto: aplicação (escada) e envelope do hiccup
fig, ax = plt.subplots(3, 1, figsize=(10, 8))
t = (d["curto_t"] - 60e-3) * 1e3
ax[0].plot(t, d["curto_ip"], "C0", lw=0.6, label="i_p"); ax[0].axhline(4.1, color="k", ls="--", lw=0.8, label="≈ 4,1 A: B_sat a 100 °C (A_e)")
ax[0].axhline(3.73, color="C1", ls=":", lw=0.8, label="limite máx. do CI 3,73 A")
ax[0].set_ylabel("A"); ax[0].legend(fontsize=7, loc="upper right"); ax[0].set_xlim(-0.05, 1.5)
ax[0].set_title("Aplicação do curto em 220 V (t = 0): escada de corrente no primário")
ax[1].plot(t, d["curto_vds"], "C3", lw=0.6, label="v_DS"); ax[1].plot(t, d["curto_vout"] * 20, "C2", lw=0.8, label="v no banco C10–C12 ×20")
ax[1].axhline(650, color="k", ls="--", lw=0.8); ax[1].set_ylabel("V"); ax[1].legend(fontsize=7, loc="upper right"); ax[1].set_xlim(-0.05, 1.5); ax[1].set_xlabel("tempo após o curto (ms)")
te = d["curto_env_t"] * 1e3
ax[2].plot(te, d["curto_env_vcc"], "C4", lw=0.8, label="VCC"); ax[2].plot(te, d["curto_env_vo"], "C5", lw=0.8, label="v_o")
ax[2].axvspan(60, 380, color="C3", alpha=0.08, label="saída em curto")
ax[2].axhline(7.6, color="k", ls="--", lw=0.8); ax[2].set_ylabel("V"); ax[2].set_xlabel("tempo (ms)"); ax[2].legend(fontsize=7, loc="upper right")
ax[2].set_title("Curto sustentado: VCC cai até o UVLO (hiccup) e a fonte religa após a remoção")
fig.tight_layout(); fig.savefig(HERE / "fig_curto.png", dpi=140); plt.close(fig)
print("figuras gravadas")
