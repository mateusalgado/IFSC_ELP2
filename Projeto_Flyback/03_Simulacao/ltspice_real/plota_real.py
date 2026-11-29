"""Figuras "tela de osciloscópio" das simulações com os modelos dos fabricantes (ltspice_real/prints/*.png).

Lê os .raw de C:\\Users\\<user>\\ELP2_sim_runs\\REAL (fora do repositório) com ../rawread.py.
Os .raw da simulação ajustada (ELP2_RUNS_LOCAL, padrão REV_B) entram só nas figuras de comparação.
Roda no Python do WSL (tem matplotlib):  python3 plota_real.py
Sem ponto de prova diferencial: as tensões do primário são medidas contra o PGND (TP9), as do secundário contra o
SGND (TP11), como na bancada com o osciloscópio aterrado (primário via transformador isolador).
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt          # noqa: E402
import numpy as np                       # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from rawread import read_raw             # noqa: E402

RUNS = Path("/mnt/c/Users/mateu/ELP2_sim_runs/REAL")
RUNS_AJ = Path(__import__("os").environ.get("ELP2_RUNS_LOCAL", "/mnt/c/Users/mateu/ELP2_sim_runs/REV_B"))
OUT = HERE / "prints"
OUT.mkdir(exist_ok=True)
COR = ["#f5e050", "#3fd8f0", "#f060d8", "#58f070"]          # CH1 amarelo, CH2 ciano, CH3 magenta, CH4 verde
_cache = {}


def raw(nome, pasta=RUNS):
    p = pasta / (nome if nome.endswith(".raw") else f"flyback_real_{nome}.raw")
    if p not in _cache:
        _cache.clear()
        _cache[p] = read_raw(p)
    return _cache[p]


def sinal(d, expr):
    """expr: nome do .raw, 'a-b' (diferença de tensões) ou '-nome'"""
    if expr.startswith("-"):
        return -sinal(d, expr[1:])
    if "|" in expr:
        a, b = expr.split("|")
        return d[a] - d[b]
    return d[expr]


def eng(v, u):
    for f, p in ((1e-9, "n"), (1e-6, "µ"), (1e-3, "m"), (1, ""), (1e3, "k")):
        if abs(v) < f * 1000:
            s = f"{v / f:g}"
            return f"{s} {p}{u}"
    return f"{v:g} {u}"


def borda(d, t0, t1, nivel=5.0, expr="v(gate)|v(sw)"):
    """instantes de subida do gate entre t0 e t1"""
    t = d["time"]
    m = (t >= t0) & (t <= t1)
    v = sinal(d, expr)[m]
    tt = t[m]
    i = np.where((v[:-1] < nivel) & (v[1:] >= nivel))[0]
    return tt[i]


def tela(ax, d, canais, t0, tdiv, titulo, medidas=(), ndiv=10, extra=None):
    """canais: [(expr, V/div, posição em div, rótulo, unidade, acoplamento 'DC'/'AC')]"""
    ax.set_facecolor("#06090c")
    for k in range(1, ndiv):
        ax.axvline(k, color="#2a3a40", lw=0.6)
    for k in range(-3, 4):
        ax.axhline(k, color="#2a3a40", lw=0.6)
    ax.axhline(0, color="#3c5560", lw=0.9)
    ax.axvline(ndiv / 2, color="#3c5560", lw=0.9)
    t = d["time"]
    m = (t >= t0) & (t <= t0 + ndiv * tdiv)
    x = (t[m] - t0) / tdiv
    leg = []
    for i, (expr, vdiv, pos, rot, un, acop) in enumerate(canais):
        y = sinal(d, expr)[m]
        if acop == "AC":
            y = y - np.mean(y)
        ax.plot(x, y / vdiv + pos, color=COR[i], lw=1.0)
        ax.annotate(f"{i + 1}▶", (0, pos), xytext=(-18, 0), textcoords="offset points", color=COR[i],
                    fontsize=8, va="center", annotation_clip=False)
        leg.append((f"CH{i + 1} {rot}  {eng(vdiv, un)}/div {acop}", COR[i]))
    if extra:
        extra(ax, t0, tdiv)
    ax.set_xlim(0, ndiv)
    ax.set_ylim(-4, 4)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color("#5a6a70")
    ax.set_title(titulo, color="w", fontsize=9.5, loc="left")
    yy = -0.075
    for k, (s, c) in enumerate(leg):
        ax.text(0.0 + 0.5 * (k % 2), yy - 0.06 * (k // 2), s, transform=ax.transAxes, color=c, fontsize=8, va="top")
    ax.text(1.0, yy, f"{eng(tdiv, 's')}/div", transform=ax.transAxes, color="w", fontsize=8.5, ha="right", va="top")
    if medidas:
        ax.text(0.995, 0.985, "\n".join(medidas), transform=ax.transAxes, color="#e8e8e8", fontsize=7.5,
                ha="right", va="top", family="monospace",
                bbox=dict(facecolor="#101820", edgecolor="#5a6a70", alpha=0.85, pad=3))


def fig(n=1, largura=7.2):
    f, axs = plt.subplots(1, n, figsize=(largura * n, 4.6), facecolor="#1a1f24")
    f.subplots_adjust(left=0.04, right=0.98, top=0.9, bottom=0.2, wspace=0.12)
    return f, (axs if n > 1 else [axs])


def salva(f, nome):
    f.savefig(OUT / nome, dpi=130, facecolor=f.get_facecolor())
    plt.close(f)
    print("gerado", nome)


def janela(d, n=3):
    t = d["time"]
    e = borda(d, t[-1] - 200e-6, t[-1])
    return e[-n - 1] - 1.5e-6, e


def vmax(d, expr, t0, t1):
    t = d["time"]
    m = (t >= t0) & (t <= t1)
    return sinal(d, expr)[m].max()


# ------------------------------------------------------------------ (a) dreno + corrente do primário
def fig_a():
    f, axs = fig(2)
    for ax, caso, vac in zip(axs, ("220V_100pct", "264V_100pct"), (220, 264)):
        d = raw(caso)
        t0, e = janela(d)
        tdiv = 5e-6
        med = [f"Vds máx {vmax(d, 'v(drain)', t0, t0 + 50e-6):6.1f} V",
               f"Ip pico {vmax(d, 'ix(t1:p1)', t0, t0 + 50e-6):6.2f} A",
               f"f       {1 / np.mean(np.diff(e[-4:])) / 1e3:6.1f} kHz"]
        tela(ax, d, [("v(drain)", 100, -3, "TP2 DRAIN", "V", "DC"), ("ix(t1:p1)", 0.5, -3.5, "I primário T1", "A", "DC")],
             t0, tdiv, f"(a) {vac} V~ / 100 %: dreno (TP2) e corrente do primário", med)
    salva(f, "a_dreno_corrente_primario.png")


# ------------------------------------------------------------------ (b) gate, CS (TP8) e SW (TP3)
def fig_b():
    d = raw("220V_100pct")
    t0, e = janela(d)
    f, axs = fig(2)
    tela(axs[0], d, [("v(gate)", 5, 0.5, "TP4 GATE", "V", "DC"), ("v(cs)", 0.5, -3.5, "TP8 CS", "V", "DC"),
                     ("v(sw)", 0.5, -3.5, "TP3 SW (R9//R10)", "V", "DC")],
         e[-2] - 1e-6, 1e-6, "(b) 220 V~ / 100 %: gate, sensor antes (SW) e depois do filtro RC (CS)",
         [f"Vgs máx {vmax(d, 'v(gate)|v(sw)', e[-2], e[-1]):5.2f} V", f"V(CS) máx {vmax(d, 'v(cs)', e[-2], e[-1]):5.3f} V",
          f"V(SW) máx {vmax(d, 'v(sw)', e[-2], e[-1]):5.3f} V"])
    tela(axs[1], d, [("v(gate)", 5, 0.5, "TP4 GATE", "V", "DC"), ("v(cs)", 0.2, -3.5, "TP8 CS", "V", "DC"),
                     ("v(sw)", 0.2, -3.5, "TP3 SW", "V", "DC")],
         e[-2] - 100e-9, 50e-9, "(b) zoom na entrada em condução: pico de borda (leading edge) filtrado por R11/C3")
    salva(f, "b_gate_cs_leading_edge.png")


# ------------------------------------------------------------------ (c) diodo de saída
def fig_c():
    f, axs = fig(2)
    for ax, caso, vac in zip(axs, ("220V_100pct", "264V_100pct"), (220, 264)):
        d = raw(caso)
        t0, e = janela(d)
        t = d["time"]
        m = (t >= t0) & (t <= t0 + 50e-6)
        vr = (d["v(t1_s2)"] - d["v(d1_k)"])[m]
        tela(ax, d, [("-ix(d1:2)", 5, -3, "I(D1) anodo→catodo", "A", "DC"), ("v(t1_s2)|v(d1_k)", 20, 2, "V(D1) A-K", "V", "DC")],
             t0, 5e-6, f"(c) {vac} V~ / 100 %: corrente e tensão no D1 (MCD: corrente zera antes do novo ciclo)",
             [f"Id pico {(-d['ix(d1:2)'][m]).max():5.2f} A", f"Vr máx  {-vr.min():5.1f} V"])
    salva(f, "c_diodo_saida_dcm.png")


# ------------------------------------------------------------------ (d) ripple de Vo e Vo na partida
def fig_d():
    f, axs = fig(2)
    d = raw("220V_100pct")
    t = d["time"]
    t1 = t[-1]
    vo = d["v(vo)"] - d["v(sgnd)"]
    m = t >= t1 - 16e-3
    tela(axs[0], d, [("v(vo)|v(sgnd)", 5e-3, 1.5, "TP10 VO (TP11)", "V", "AC"), ("v(d1_k)|v(sgnd)", 50e-3, -1.5, "C10-C12 (antes do L2)", "V", "AC")],
         t1 - 16e-3, 2e-3, "(d) 220 V~ / 100 %: ondulação de saída (acoplamento AC, 1 ciclo da rede)",
         [f"Vo média {vo[m].mean():7.3f} V", f"Vo pp    {1e3 * np.ptp(vo[m]):6.2f} mV"])
    d = raw("partida_90V")
    tela(axs[1], d, [("v(vo)|v(sgnd)", 2, -3, "TP10 VO", "V", "DC"), ("v(vcc)", 5, -2, "TP5 VCC", "V", "DC"),
                     ("v(comp)", 2, 1, "TP7 COMP", "V", "DC")],
         0, 2e-3, "(d) partida a 90 V~ / 100 %: tensão de saída, VCC e COMP",
         [f"Vo máx   {vmax(d, 'v(vo)|v(sgnd)', 0, 1):6.2f} V"])
    salva(f, "d_vo_ripple_e_partida.png")


# ------------------------------------------------------------------ (e) VCC na partida (UVLO)
def fig_e():
    d = raw("partida_90V")

    def linhas(ax, t0, tdiv):
        for v, s in ((8.4, "UVLO liga 8,4 V"), (7.6, "desliga 7,6 V")):
            y = v / 2 - 3
            ax.axhline(y, color="#f5e050", ls=":", lw=0.8)
            ax.text(9.9, y + 0.08, s, color="#f5e050", fontsize=7, ha="right")
    f, axs = fig(2)
    tela(axs[0], d, [("v(vcc)", 2, -3, "TP5 VCC", "V", "DC"), ("v(gate)", 10, 1.5, "TP4 GATE", "V", "DC")],
         0, 2e-3, "(e) partida a 90 V~: VCC (UVLO) e comando do gate", [f"VCC mín {d['v(vcc)'].min():5.2f} V"], extra=linhas)
    tela(axs[1], d, [("v(vcc)", 2, -3, "TP5 VCC", "V", "DC"), ("v(gate)", 10, 1.5, "TP4 GATE", "V", "DC"),
                     ("v(vref)", 2, -1, "TP6 VREF", "V", "DC")],
         0, 200e-6, "(e) primeiros 2 ms: UVLO ligado, VREF sobe e o gate começa a chavear", extra=linhas)
    salva(f, "e_vcc_partida_uvlo.png")


# ------------------------------------------------------------------ (f) bulk a 90 V
def fig_f():
    d = raw("90V_100pct")
    t = d["time"]
    t1 = t[-1]
    m = t >= t1 - 20e-3
    f, axs = fig(1, 9)
    tela(axs[0], d, [("v(bulk)", 20, -3, "TP1 BULK", "V", "DC"), ("-i(vrede)", 1, -0.5, "corrente da rede (J1)", "A", "DC")],
         t1 - 20e-3, 2e-3, "(f) 90 V~ / 50 Hz / 100 %: tensão no C1 (bulk) e corrente de entrada",
         [f"Vbulk mín {d['v(bulk)'][m].min():6.1f} V", f"Vbulk máx {d['v(bulk)'][m].max():6.1f} V",
          f"ondulação {np.ptp(d['v(bulk)'][m]):6.1f} V"])
    salva(f, "f_bulk_90V.png")


# ------------------------------------------------------------------ (g) comparação: modelos oficiais x modelo ajustado
def fig_g():
    f, axs = plt.subplots(2, 2, figsize=(13, 7.2), facecolor="w")
    for col, (caso, aj) in enumerate((("220V_100pct", "regime_220V_100pct.raw"), ("264V_100pct", "regime_264V_100pct.raw"))):
        d = raw(caso)
        _, e = janela(d)
        tr = e[-3]
        t = d["time"]
        m = (t >= tr - 2e-6) & (t <= tr + 30e-6)
        ser = {"of": (t[m] - tr, d["v(drain)"][m], d["ix(t1:p1)"][m], -d["ix(d1:2)"][m])}
        a = raw(aj, RUNS_AJ)
        ta = a["time"]
        ea = borda(a, ta[-1] - 200e-6, ta[-1], expr="v(gate)|v(sw)")
        tra = ea[-3]
        ma = (ta >= tra - 2e-6) & (ta <= tra + 30e-6)
        ser["aj"] = (ta[ma] - tra, a["v(drain)"][ma], a["i(l_p)"][ma], a["i(d_out)"][ma])
        for k, (lab, est) in enumerate((("modelos dos fabricantes", "-"), ("modelo ajustado (gera_netlist.py)", "--"))):
            x, vd, ip, isd = ser[("of", "aj")[k]]
            axs[0, col].plot(x * 1e6, vd, est, lw=1.1, color=("#c0392b", "#2c3e50")[k], label=lab)
            axs[1, col].plot(x * 1e6, ip, est, lw=1.1, color=("#c0392b", "#2c3e50")[k], label="Ip " + lab)
            axs[1, col].plot(x * 1e6, isd / 5.889, est, lw=0.9, color=("#e67e22", "#7f8c8d")[k], label="Is/n " + lab)
        axs[0, col].set_title(f"{caso.replace('_', ' / ').replace('pct', ' %')}: V(dreno)", fontsize=10)
        axs[1, col].set_title("corrente do primário e do secundário refletida (Is/n)", fontsize=10)
        for r in (0, 1):
            axs[r, col].grid(alpha=0.3)
            axs[r, col].set_xlabel("t a partir da subida do gate (µs)")
        axs[0, col].set_ylabel("V")
        axs[1, col].set_ylabel("A")
        axs[0, col].legend(fontsize=8)
        axs[1, col].legend(fontsize=7)
    f.tight_layout()
    f.savefig(OUT / "g_comparacao_modelos.png", dpi=130)
    plt.close(f)
    print("gerado g_comparacao_modelos.png")


if __name__ == "__main__":
    sel = sys.argv[1:] or ["a", "b", "c", "d", "e", "f", "g"]
    for s in sel:
        try:
            globals()[f"fig_{s}"]()
        except Exception as ex:          # noqa: BLE001
            print("FALHA", s, repr(ex))
