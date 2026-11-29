"""Figuras no estilo da janela de formas de onda do LTspice (painéis empilhados, fundo preto, nome do traço no topo).

Para a seção de simulação do relatório: resultados da simulação com os modelos dos fabricantes (ltspice_real).
Não são capturas de tela do LTspice: são desenhadas a partir dos .raw que o LTspice gravou (mesmos dados).
Saída: prints/NN_*.png e prints/LEGENDAS.md é escrito à mão.
Uso (Python do WSL, sem LTspice rodando):  python3 prints_ltspice.py [numeros...]
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                       # noqa: E402
import numpy as np                                    # noqa: E402
from matplotlib.ticker import FuncFormatter, MaxNLocator  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from rawread import read_raw                          # noqa: E402

RUNS = Path("/mnt/c/Users/mateu/ELP2_sim_runs/REAL")
RUNS_AJ = Path(__import__("os").environ.get("ELP2_RUNS_LOCAL", "/mnt/c/Users/mateu/ELP2_sim_runs/REV_B"))
OUT = HERE / "prints"
OUT.mkdir(exist_ok=True)
# cores padrão dos traços do LTspice (verde, azul, vermelho, ciano, magenta, amarelo)
COR = ["#00c800", "#3c64ff", "#ff2828", "#00c8c8", "#ff28ff", "#c8c800"]
_cache = {}


def raw(nome, pasta=RUNS):
    p = pasta / (nome if nome.endswith(".raw") else f"flyback_real_{nome}.raw")
    if p not in _cache:
        _cache.clear()
        _cache[p] = read_raw(p)
    return _cache[p]


def sinal(d, expr):
    """'v(a)', 'v(a)|v(b)' = diferença, '-x' = negativo"""
    if expr.startswith("-"):
        return -sinal(d, expr[1:])
    if "|" in expr:
        a, b = expr.split("|")
        return d[a] - d[b]
    return d[expr]


def fmt_eng(u):
    def f(v, _):
        a = abs(v)
        for k, p in ((1e-9, "n"), (1e-6, "µ"), (1e-3, "m"), (1, ""), (1e3, "K")):
            if a < k * 999.5 or k == 1e3:
                if a == 0:
                    return f"0{u}"
                s = f"{v / k:.5g}"
                return f"{s}{p}{u}"
        return f"{v:g}{u}"
    return FuncFormatter(f)


def bordas(d, t0, t1, nivel=5.0):
    t = d["time"]
    m = (t >= t0) & (t <= t1)
    v = (d["v(gate)"] - d["v(sw)"])[m]
    tt = t[m]
    i = np.where((v[:-1] < nivel) & (v[1:] >= nivel))[0]
    return tt[i]


def janela_final(d, n=2, antes=1.0e-6):
    t = d["time"]
    e = bordas(d, t[-1] - 120e-6, t[-1])
    return e[-n - 1] - antes, e[-1] - antes, e


def ltspice(nome, d, t0, t1, paineis, titulo, nota=None, tunid="s", tdesloc=0.0):
    """paineis: lista de listas de (expr, rótulo, unidade); cada painel com seu eixo y (como no LTspice)"""
    n = len(paineis)
    f, axs = plt.subplots(n, 1, figsize=(10, 2.15 * n + 0.6), sharex=True, facecolor="#f0f0f0")
    axs = np.atleast_1d(axs)
    t = d["time"]
    m = (t >= t0) & (t <= t1)
    x = t[m] - t0 + tdesloc
    k = 0
    for ax, painel in zip(axs, paineis):
        ax.set_facecolor("black")
        ax.grid(True, color="#6e6e6e", ls=":", lw=0.7)
        unid = painel[0][2]
        for j, (expr, rot, u) in enumerate(painel):
            y = sinal(d, expr)[m]
            c = COR[k % len(COR)]
            k += 1
            ax.plot(x, y, color=c, lw=1.0)
            ax.text(0.5 + (j - (len(painel) - 1) / 2) * 0.28, 1.02, rot, transform=ax.transAxes, color=c,
                    ha="center", va="bottom", fontsize=9, family="DejaVu Sans Mono")
        ax.yaxis.set_major_formatter(fmt_eng(unid))
        ax.yaxis.set_major_locator(MaxNLocator(7))
        ax.tick_params(colors="black", labelsize=8, length=0)
        for s in ax.spines.values():
            s.set_color("#808080")
    axs[-1].xaxis.set_major_formatter(fmt_eng(tunid))
    axs[-1].xaxis.set_major_locator(MaxNLocator(11))
    axs[-1].set_xlim(x[0], x[-1])
    f.suptitle(titulo, fontsize=10, x=0.01, ha="left", y=0.995)
    if nota:
        f.text(0.99, 0.005, nota, ha="right", va="bottom", fontsize=7.5, color="#333")
    f.tight_layout(rect=(0, 0.02, 1, 0.97))
    f.savefig(OUT / nome, dpi=140, facecolor=f.get_facecolor())
    plt.close(f)
    print("gerado", nome)


def p01():
    for nome, caso, vac in (("01_vds_ip_220V.png", "220V_100pct", 220), ("02_vds_ip_264V.png", "264V_100pct", 264)):
        d = raw(caso)
        t0, t1, _ = janela_final(d)
        ltspice(nome, d, t0, t1, [[("v(drain)", "V(drain)  [TP2]", "V"), ("v(d2_k)", "V(d2_k)  [grampo]", "V"), ("v(bulk)", "V(bulk)  [TP1]", "V")],
                                  [("ix(t1:p1)", "Ix(T1:P1)  [primário]", "A"), ("ix(q1:drain)", "Ix(Q1:drain)", "A")]],
                f"{vac} V~ / 60 Hz, carga 4 Ω: tensão de dreno e corrente do primário (2 períodos de chaveamento)",
                f"flyback_real_{caso}.asc - modelos ST/TI/Vishay")


def p03():
    d = raw("220V_100pct")
    t0, t1, e = janela_final(d, 1)
    ltspice("03_gate_cs_220V.png", d, e[-2] - 0.5e-6, e[-2] + 4e-6,
            [[("v(gate)", "V(gate)  [TP4]", "V"), ("v(drv)", "V(drv)  [U1 pino 6]", "V")],
             [("v(sw)", "V(sw)  [TP3, R9//R10]", "V"), ("v(cs)", "V(cs)  [TP8, pino 3]", "V")]],
            "220 V~ / 100 %: comando do gate e sensor de corrente antes (SW) e depois (CS) do filtro R11/C3",
            "pico de borda na entrada em condução em V(sw), atenuado em V(cs)")


def p04():
    d = raw("220V_100pct")
    t0, t1, _ = janela_final(d)
    ltspice("04_diodo_d1_220V.png", d, t0, t1,
            [[("-ix(d1:2)", "-Ix(D1:2)  [corrente do D1]", "A")],
             [("v(t1_s2)|v(d1_k)", "V(t1_s2,d1_k)  [anodo-catodo do D1]", "V")]],
            "220 V~ / 100 %: corrente e tensão do diodo de saída D1 (modo descontínuo)")


def p05():
    d = raw("220V_100pct")
    t = d["time"]
    ltspice("05_vo_ripple_220V.png", d, t[-1] - 1 / 60, t[-1],
            [[("v(vo)|v(sgnd)", "V(vo,sgnd)  [TP10-TP11]", "V")], [("v(d1_k)|v(sgnd)", "V(d1_k,sgnd)  [C10-C12]", "V")],
             [("i(rcarga)", "I(RCARGA)", "A")]],
            "220 V~ / 100 %: tensão de saída e ondulação ao longo de um ciclo da rede")


def p06():
    d = raw("partida_90V")
    t = d["time"]
    ltspice("06_partida_90V.png", d, 0, t[-1],
            [[("v(vo)|v(sgnd)", "V(vo,sgnd)", "V")], [("v(vcc)", "V(vcc)  [TP5]", "V"), ("v(vref)", "V(vref)  [TP6]", "V")],
             [("v(comp)", "V(comp)  [TP7]", "V")], [("ix(t1:p1)", "Ix(T1:P1)", "A")]],
            "Partida a 90 V~ / 50 Hz com carga plena: saída, VCC (UVLO 8,4/7,6 V), COMP e corrente do primário",
            "começa com C1 carregado e VCC = 8,45 V (logo após o UVLO ligar)")


def p07():
    d = raw("90V_100pct")
    t = d["time"]
    ltspice("07_bulk_90V.png", d, t[-1] - 1 / 50, t[-1],
            [[("v(bulk)", "V(bulk)  [TP1]", "V")], [("-i(vrede)", "-I(VREDE)  [corrente da rede]", "A")]],
            "90 V~ / 50 Hz / 100 %: tensão no capacitor de entrada C1 e corrente de rede (1 ciclo)")


def p08():
    d = raw("264V_5pct")
    t = d["time"]
    ltspice("08_carga_leve_264V.png", d, t[-1] - 200e-6, t[-1],
            [[("v(drain)", "V(drain)", "V")], [("v(gate)", "V(gate)", "V"), ("v(vcc)", "V(vcc)", "V")],
             [("v(comp)", "V(comp)", "V"), ("v(cs)", "V(cs)", "V")]],
            "264 V~ / 5 % (80 Ω): chaveamento com carga leve e VCC do auxiliar")


def p09():
    d = raw("220V_100pct")
    t = d["time"]
    ltspice("09_malha_220V.png", d, t[-1] - 1 / 60, t[-1],
            [[("v(comp)", "V(comp)  [TP7]", "V")], [("v(u2_ref)|v(sgnd)", "V(u2_ref,sgnd)  [REF do U2]", "V")],
             [("v(ka)|v(sgnd)", "V(ka,sgnd)  [catodo do U2]", "V"), ("v(leda)|v(sgnd)", "V(leda,sgnd)", "V")]],
            "220 V~ / 100 %: malha de realimentação (COMP, TL431, LED do opto)")


def p10():
    """comparação com o modelo ajustado (gráfico comum, não estilo LTspice)"""
    f, axs = plt.subplots(2, 2, figsize=(13, 7.2))
    for col, (caso, aj) in enumerate((("220V_100pct", "regime_220V_100pct.raw"), ("264V_100pct", "regime_264V_100pct.raw"))):
        series = []
        for d, ip, isd in ((raw(caso), "ix(t1:p1)", "-ix(d1:2)"), (raw(aj, RUNS_AJ), "i(l_p)", "i(d_out)")):
            t = d["time"]
            e = bordas(d, t[-1] - 120e-6, t[-1])
            tr = e[-3]
            m = (t >= tr - 1e-6) & (t <= tr + 30e-6)
            series.append(((t[m] - tr) * 1e6, d["v(drain)"][m], sinal(d, ip)[m], sinal(d, isd)[m]))
        for k, (lab, est, c1, c2) in enumerate((("modelos dos fabricantes", "-", "#c0392b", "#e67e22"),
                                                ("modelo ajustado", "--", "#2c3e50", "#7f8c8d"))):
            x, vd, ip, isd = series[k]
            axs[0, col].plot(x, vd, est, color=c1, lw=1.1, label=lab)
            axs[1, col].plot(x, ip, est, color=c1, lw=1.1, label="Ip, " + lab)
            axs[1, col].plot(x, isd / (53 / 9), est, color=c2, lw=0.9, label="Is/n, " + lab)
        axs[0, col].set_title(f"{caso[:3]} V~ / 100 %: V(dreno)", fontsize=10)
        axs[1, col].set_title("corrente do primário e do secundário refletida (Is·Ns/Np)", fontsize=10)
        for r in (0, 1):
            axs[r, col].grid(alpha=0.3)
            axs[r, col].set_xlabel("tempo desde a subida do gate (µs)")
        axs[0, col].set_ylabel("V")
        axs[1, col].set_ylabel("A")
        axs[0, col].legend(fontsize=8)
        axs[1, col].legend(fontsize=7)
    f.tight_layout()
    f.savefig(OUT / "10_comparacao_modelos.png", dpi=130)
    plt.close(f)
    print("gerado 10_comparacao_modelos.png")


if __name__ == "__main__":
    sel = sys.argv[1:] or ["01", "03", "04", "05", "06", "07", "08", "09", "10"]
    for s in sel:
        try:
            globals()[f"p{s}"]()
        except Exception as ex:                       # noqa: BLE001
            print("FALHA", s, repr(ex))
