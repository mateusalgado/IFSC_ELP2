"""Caderno de medições da simulação com os modelos dos fabricantes (ltspice_real): mede, nos .raw do LTspice, as mesmas
grandezas que serão medidas na bancada (por ponto de teste), compara com a teoria (02_Calculos/resultados/*.json) e
prepara as vistas das capturas de tela do LTspice.

Saídas (nesta pasta):
  medicoes_caderno.json   medidas por caso (regime 90/220/264 V~ a 3 A, carga leve, partida)
  CADERNO_MEDICOES.md     tabelas teoria × simulação × bancada (coluna da bancada em branco) e lista das capturas
  capturas/vistas.json    janelas de tempo e traços de cada captura (lido por captura_ltspice.ps1)

Uso (Python do KiCad, tem numpy; sem LTspice em lote rodando):
  "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" 03_Simulacao/ltspice_real/caderno_medicoes.py
Depois: powershell -File 03_Simulacao/ltspice_real/captura_ltspice.ps1   (abre os .raw no LTspice e salva os PNG)
"""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from rawread import read_raw  # noqa: E402

RUNS = Path(r"C:\Users\mateu\ELP2_sim_runs\REAL")
RES = HERE.parent.parent / "02_Calculos" / "resultados"
CAP = HERE / "capturas"
CAP.mkdir(exist_ok=True)
RS = 0.34            # R9 // R10
N = 6.0              # Np/Ns
VF_D1 = 0.7          # queda do D1 usada no cálculo
R15 = 15.0           # resistor do amortecedor do D1
T_ATRASO = 250e-9    # atraso do comparador de corrente (150 ns típ.) + filtro R11·C3 (100 ns)


def J(nome):
    return json.loads((RES / f"{nome}.json").read_text(encoding="utf-8"))


def integ(y, t):
    return float(np.sum((y[1:] + y[:-1]) * np.diff(t)) / 2)


def media(y, t):
    return integ(y, t) / (t[-1] - t[0])


def rms(y, t):
    return math.sqrt(integ(y * y, t) / (t[-1] - t[0]))


def cruz(t, y, nivel, subida=True):
    s = y - nivel
    i = np.where((s[:-1] < 0) & (s[1:] >= 0))[0] if subida else np.where((s[:-1] > 0) & (s[1:] <= 0))[0]
    return t[i] + (t[i + 1] - t[i]) * (-s[i]) / (s[i + 1] - s[i])


def janela_log(nome):
    txt = (HERE / "logs" / f"flyback_real_{nome}.log").read_text(encoding="utf-8", errors="ignore")
    m = re.search(r"vo_avg:.*FROM ([\d.eE+-]+) TO ([\d.eE+-]+)", txt)
    return float(m.group(1)), float(m.group(2))


def mede(nome):
    d = read_raw(RUNS / f"flyback_real_{nome}.raw")
    t0, t1 = janela_log(nome)
    tt = d["time"]
    m = (tt >= t0) & (tt <= t1)
    t = tt[m]
    g = {k: v[m] for k, v in d.items() if k != "time"}
    sg = g["v(sgnd)"]
    vgs = g["v(gate)"] - g["v(sw)"]
    ip = g["ix(t1:p1)"]
    isec = -g["ix(d1:2)"]
    vd1 = g["v(t1_s2)"] - g["v(d1_k)"]
    vo = g["v(vo)"] - sg
    r = {"janela": [t0, t1]}

    def val(y, x):
        return float(np.interp(x, t, y))

    def trecho(a, b):
        return (t >= a) & (t <= b)

    sub = cruz(t, vgs, 5.0, True)
    des = cruz(t, vgs, 5.0, False)
    # ---- ciclo a ciclo ao longo da janela (um ciclo da rede)
    ciclos = []
    for k in range(len(sub) - 1):
        f = des[(des > sub[k]) & (des < sub[k + 1])]
        if len(f):
            ciclos.append((sub[k], f[0], sub[k + 1]))
    ton = np.array([c[1] - c[0] for c in ciclos])
    per = np.array([c[2] - c[0] for c in ciclos])
    ipk = np.array([val(ip, c[1] - 5e-9) for c in ciclos])            # fim da rampa (sem o pico numérico do desligamento)
    r.update(fsw=1 / float(np.median(per)), ton_max_ns=float(ton.max()) * 1e9, ton_min_ns=float(ton.min()) * 1e9,
             D_max=float((ton / per).max()), D_min=float((ton / per).min()), ip_pk_max=float(ipk.max()), ip_pk_min=float(ipk.min()))
    # ---- um ciclo de chaveamento no fim da janela (o que o osciloscópio mostra)
    tr, tf, tn = ciclos[-3]
    T = tn - tr
    r["ciclo"] = [tr, tf, tn]
    r["vbulk_ciclo"] = val(g["v(bulk)"], tf)
    r["ton_ns"] = (tf - tr) * 1e9
    r["D"] = (tf - tr) / T
    on = trecho(tr + 0.4 * (tf - tr), tf - 0.05e-6)
    r["vgs_plato"] = float(np.median(vgs[on]))
    r["vgate_plato"] = float(np.median(g["v(gate)"][on]))
    borda = trecho(tr - 0.3e-6, tr + 0.6 * (tf - tr))
    a, b = cruz(t[borda], vgs[borda], 0.1 * r["vgs_plato"]), cruz(t[borda], vgs[borda], 0.9 * r["vgs_plato"])
    r["gate_subida_ns"] = float(b[0] - a[0]) * 1e9 if len(a) and len(b) else None
    borda = trecho(tf - 0.3e-6, tf + 0.5e-6)
    a, b = cruz(t[borda], vgs[borda], 0.9 * r["vgs_plato"], False), cruz(t[borda], vgs[borda], 0.1 * r["vgs_plato"], False)
    r["gate_descida_ns"] = float(b[0] - a[0]) * 1e9 if len(a) and len(b) else None
    r["ip_pk"] = val(ip, tf - 5e-9)
    kv = int(np.argmax(ton))                                            # ciclo no vale do C1 (maior t_on)
    r["ciclo_vale"] = list(ciclos[kv])
    r["vbulk_vale"] = val(g["v(bulk)"], ciclos[kv][1])
    r["ip_pk_vale"] = float(ipk[kv])
    rampa = trecho(tr + 0.4e-6, tf - 0.05e-6)
    if rampa.sum() < 8:                                                 # pulso curto (carga leve)
        rampa = trecho(tr + 0.4 * (tf - tr), tf - 0.02e-6)
    r["didt_A_us"] = float(np.polyfit(t[rampa] - tr, ip[rampa], 1)[0]) * 1e-6
    r["lp_ef_uH"] = r["vbulk_ciclo"] / r["didt_A_us"]
    r["vsw_pk"] = float(g["v(sw)"][trecho(tr + 0.3e-6, tf + 0.2e-6)].max())
    r["vcs_pk"] = float(g["v(cs)"][trecho(tr + 0.3e-6, tf + 0.3e-6)].max())
    r["vsw_borda"] = float(g["v(sw)"][trecho(tr - 0.05e-6, tr + 0.3e-6)].max())
    r["vcs_borda"] = float(g["v(cs)"][trecho(tr - 0.05e-6, tr + 0.3e-6)].max())
    # desmagnetização: do desligamento até a corrente do D1 zerar
    pos = trecho(tf + 0.5e-6, tn)
    z = cruz(t[pos], isec[pos], 0.05, False)
    td = float(z[0]) if len(z) else tn
    r["D2"] = (td - tf) / T
    r["t_desmag_us"] = (td - tf) * 1e6
    r["t_morto_us"] = (tn - td) * 1e6
    plato = trecho(tf + 0.5 * (td - tf), td - 0.1 * (td - tf))
    r["vdrain_plato"] = float(np.median(g["v(drain)"][plato]))
    r["vr_sim"] = r["vdrain_plato"] - val(g["v(bulk)"], 0.5 * (tf + td))
    r["vdrain_pico_ciclo"] = float(g["v(drain)"][trecho(tf, tf + 2e-6)].max())
    r["is_pk_ciclo"] = float(isec[trecho(tf, td)].max())
    r["is_apos_1us"] = val(isec, tf + 1e-6)
    r["vaux_plato"] = float(np.median(g["v(aux)"][plato]))
    r["vaux_on"] = float(np.median(g["v(aux)"][on]))
    r["vd1_rev_plato"] = float(np.median(vd1[on]))
    r["vd1_rev_pico_ciclo"] = float(vd1[trecho(tr, tf)].min())
    # oscilação de MCD depois da desmagnetização (Lp com a capacitância do dreno)
    morto = trecho(td, tn - 0.1e-6)
    zc = cruz(t[morto], (g["v(drain)"] - g["v(bulk)"])[morto], 0.0, False)
    r["f_osc_mcd_kHz"] = float(1 / np.mean(np.diff(zc))) / 1e3 if len(zc) >= 2 else None
    r["c_dreno_pF"] = 1e12 / ((2 * math.pi * r["f_osc_mcd_kHz"] * 1e3) ** 2 * 300e-6) if r["f_osc_mcd_kHz"] else None
    r["vdrain_vale_mcd"] = float(g["v(drain)"][morto].min()) if morto.sum() > 3 else None
    # o modelo do U1 não reproduz o dente de serra do pino 4 (RT/CT): a frequência sai do período do gate
    r["vref"] = media(g["v(vref)"], t)
    # ---- ciclo da rede
    ult = trecho(t1 - 80 / 65e3, t1)                                    # mesma janela do .meas Vo_pp (80 períodos)
    r.update(vo_avg=media(vo, t), vo_min=float(vo.min()), vo_max=float(vo.max()),
             vo_pp_chav_mV=float(np.ptp(vo[ult])) * 1e3, vo_pp_rede_mV=float(np.ptp(vo)) * 1e3,
             vc_saida_pp_mV=float(np.ptp((g["v(d1_k)"] - sg)[ult])) * 1e3,
             io=media(g["i(rcarga)"], t),
             vcc_avg=media(g["v(vcc)"], t), vcc_pp=float(np.ptp(g["v(vcc)"])),
             vcomp_avg=media(g["v(comp)"], t), vcomp_min=float(g["v(comp)"].min()), vcomp_max=float(g["v(comp)"].max()),
             vref_tl431=media(g["v(u2_ref)"] - sg, t), vka=media(g["v(ka)"] - sg, t), vled_anodo=media(g["v(leda)"] - sg, t),
             i_led_mA=abs(media(g["ix(u3:a)"], t)) * 1e3, i_opto_c_mA=abs(media(g["ix(u3:c)"], t)) * 1e3,
             vbulk_min=float(g["v(bulk)"].min()), vbulk_max=float(g["v(bulk)"].max()),
             iin_rms=rms(g["i(vrede)"], t), iin_pk=float(np.abs(g["i(vrede)"]).max()),
             vclamp_avg=media(g["v(d2_k)"] - g["v(bulk)"], t), vclamp_max=float((g["v(d2_k)"] - g["v(bulk)"]).max()),
             vds_max=float((g["v(drain)"] - g["v(sw)"]).max()), vdrain_max=float(g["v(drain)"].max()),
             vd1_rev_max=float(-vd1.min()), ip_rms=rms(ip, t), is_rms=rms(isec, t), is_pk=float(isec.max()),
             ic_saida_rms=rms(isec - g["i(l2)"] if abs(media(g["i(l2)"], t) - 3) < 1 else isec - media(isec, t), t),
             vgs_max=float(vgs.max()), vcs_max=float(g["v(cs)"].max()), ip_max_janela=float(ip.max()))
    vin = g["v(j1_1)"] - g["v(j1_2)"]
    r["pin"] = abs(media(vin * g["i(vrede)"], t))
    r["vin_rms"] = rms(vin, t)
    r["fp"] = r["pin"] / (r["vin_rms"] * r["iin_rms"])
    r["po"] = media(vo * g["i(rcarga)"], t)
    r["eta"] = r["po"] / r["pin"]
    r["pmos"] = media((g["v(drain)"] - g["v(sw)"]) * g["ix(q1:drain)"], t)
    r["pd1"] = abs(media(vd1 * g["ix(d1:2)"], t))
    # corrente do ramo R15–C9 pelo nó do anodo: o que sai do secundário e não entra nos dois anodos do D1
    r["p_r15"] = R15 * media((g["ix(t1:s2)"] + g["ix(d1:1)"] + g["ix(d1:3)"]) ** 2, t)
    r["pgrampo"] = media((g["v(d2_k)"] - g["v(bulk)"]) * -(g["i(r5)"] + g["i(r6)"]), t)
    r["pgrampo"] = abs(r["pgrampo"])
    r["prs"] = RS * rms(g["ix(q1:source)"], t) ** 2
    r["i_cc_mA"] = abs(media(g["ix(u1:vcc)"], t)) * 1e3
    r["i_led_ctr"] = r["i_opto_c_mA"] / r["i_led_mA"] if r["i_led_mA"] else None
    return r, d


def mede_partida():
    d = read_raw(RUNS / "flyback_real_partida_90V.raw")
    t = d["time"]
    sg = d["v(sgnd)"]
    vo = d["v(vo)"] - sg
    vgs = d["v(gate)"] - d["v(sw)"]
    r = {}
    c = cruz(t, vo, 11.4, True)
    r["t_vo_11V4_ms"] = float(c[0]) * 1e3 if len(c) else None
    c = cruz(t, vo, 0.1 * 12.04, True)
    c9 = cruz(t, vo, 0.9 * 12.04, True)
    r["t_subida_10_90_ms"] = float(c9[0] - c[0]) * 1e3 if len(c) and len(c9) else None
    r["vo_max"] = float(vo.max())
    r["vo_final"] = float(np.interp(t[-1], t, vo))
    r["vds_max"] = float((d["v(drain)"] - d["v(sw)"]).max())
    r["ip_max"] = float(d["ix(t1:p1)"].max())
    r["vsw_max"] = float(d["v(sw)"].max())
    r["vcc_ini"] = float(d["v(vcc)"][0])
    r["vcc_min"] = float(d["v(vcc)"].min())
    r["t_vcc_min_ms"] = float(t[int(np.argmin(d["v(vcc)"]))]) * 1e3
    r["vcomp_max"] = float(d["v(comp)"].max())
    c = cruz(t, d["v(comp)"], 5.0, False)
    r["t_comp_sai_saturacao_ms"] = float(c[0]) * 1e3 if len(c) else None
    r["is_max"] = float((-d["ix(d1:2)"]).max())
    r["vd1_rev_max"] = float(-(d["v(t1_s2)"] - d["v(d1_k)"]).min())
    c = cruz(t, vgs, 5.0, True)
    r["t_primeiro_pulso_us"] = float(c[0]) * 1e6 if len(c) else None
    r["tstop_ms"] = float(t[-1]) * 1e3
    return r, d


# ---------------------------------------------------------------- vistas das capturas (arquivos .plt do LTspice)
CORES = [2, 4, 5, 6, 7, 9]      # verde, vermelho, ciano, magenta, cinza (o azul do LTspice some no fundo preto); sem repetir na vista


def painel(tracos, y, unidade="Volts"):
    """tracos: lista de (expressão, 'V' ou 'I'); y = (mín, passo, máx, casas decimais)"""
    return dict(tracos=tracos, y=y, unidade=unidade)


def A(tracos, y):
    return painel(tracos, y, "Amps")


def plt_texto(paineis, x0, x1, passo, dec_x=3):
    out = ["[Transient Analysis]", "{", f"   Npanes: {len(paineis)}"]
    k = 0
    blocos = []
    for p in reversed(paineis):                      # no .plt o primeiro painel é o de baixo
        tr = []
        for expr, tipo in p["tracos"]:
            tr.append(f'{{{(524288 if tipo == "V" else 34603008) + CORES[k % len(CORES)]},0,"{expr}"}}')
            k += 1
        ymin, ypasso, ymax, dec = p["y"]
        b = ["   {", f"      traces: {len(tr)} " + " ".join(tr), f"      X: ('m',{dec_x},{x0:.9g},{passo:.9g},{x1:.9g})",
             f"      Y[0]: (' ',{dec},{ymin:.9g},{ypasso:.9g},{ymax:.9g})", "      Y[1]: ('m',1,1e+308,0.0001,-1e+308)",
             f"      {p['unidade']}: (' ',0,0,{dec},{ymin:.9g},{ypasso:.9g},{ymax:.9g})", "      Log: 0 0 0", "      GridStyle: 1", "   }"]
        blocos.append("\n".join(b))
    out.append(",\n".join(blocos))
    out.append("}")
    return "\n".join(out) + "\n"


def n(v, casas=2, un=""):
    if v is None:
        return "—"
    return f"{v:.{casas}f}".replace(".", ",") + (f" {un}" if un else "")


def vistas(M):
    fb, en, uc, sn, sd, tr, cp, sc = (J(x) for x in ("flyback", "entrada", "uc3845", "snubber", "saida", "trafo", "compensador", "semicondutores"))
    V = []

    def add(arq, caso, titulo, comp, x, passo, paineis, medidas, dec_x=3):
        x0 = math.floor(x[0] / passo + 1e-9) * passo
        x1 = math.ceil(x[1] / passo - 1e-9) * passo
        V.append(dict(arquivo=arq, caso=caso, titulo=titulo, componentes=comp, raw=str(RUNS / f"flyback_real_{caso}.raw"), x=[x0, x1],
                      plt=plt_texto(paineis, x0, x1, passo, dec_x),
                      medidas=[dict(grandeza=a, sim=b, teoria=c, onde=d) for a, b, c, d in medidas],
                      faixa=[f"{a}:  simulação {b}   |   teoria {c}" for a, b, c, d in medidas]))

    def ciclos2(m, chave="ciclo"):
        c = m[chave]
        T = c[2] - c[0]
        return (c[0] - T - 2e-6, c[2] + T + 2e-6)

    m90, m220, m264, mll, mp = M["90V_100pct"], M["220V_100pct"], M["264V_100pct"], M["264V_5pct"], M["partida_90V"]
    f90, f220, f264 = (fb["pontos"][k] for k in ("90V_100%", "220V_100%", "264V_100%"))
    e90, e220, e264 = en["pontos"]["90V_50Hz"], en["pontos"]["220V_60Hz"], en["pontos"]["264V_60Hz"]
    o220, o264 = (sc["orcamento"][k]["itens"] for k in ("220V", "264V"))
    Vr = fb["Vr"]
    Lp = tr["Lp_real"]
    fsw = uc["oscilador"]["fsw"]
    # 1) entrada: C1, BR1, F1, RT1, L1
    add("C01_entrada_90V.png", "90V_100pct", "Entrada a 90 V~ / 50 Hz, 3 A: tensão no C1 (TP1) e corrente da rede", "C1, BR1, F1, RT1, L1",
        m90["janela"], 2e-3, [painel([("V(bulk)", "V")], (90, 5, 130, 0)), A([("I(VREDE)", "I")], (-3, 0.5, 3, 1))],
        [("Vbulk mínimo (vale)", n(m90["vbulk_min"], 1, "V"), n(e90["vbulk_min"], 1, "V"), "TP1–TP9"),
         ("Ondulação do C1", n(m90["vbulk_max"] - m90["vbulk_min"], 1, "V"), n(e90["ripple"], 1, "V"), "TP1–TP9"),
         ("Corrente de rede, pico", n(m90["iin_pk"], 2, "A"), n(e90["i_pk"], 2, "A"), "ponteira de corrente em J1"),
         ("Corrente de rede, eficaz", n(m90["iin_rms"], 3, "A"), n(e90["i_rms_in"], 3, "A"), "wattímetro"),
         ("Fator de potência", n(m90["fp"], 2), n(e90["fp"], 2), "wattímetro")])
    add("C02_entrada_264V.png", "264V_100pct", "Entrada a 264 V~ / 60 Hz, 3 A: tensão máxima no C1 (TP1) e corrente da rede", "C1 (400 V), BR1, RV1",
        m264["janela"], 2e-3, [painel([("V(bulk)", "V")], (350, 5, 380, 0)), A([("I(VREDE)", "I")], (-2, 0.5, 2, 1))],
        [("Vbulk máximo", n(m264["vbulk_max"], 1, "V"), n(e264["vbulk_max"], 1, "V"), "TP1–TP9"),
         ("Vbulk mínimo", n(m264["vbulk_min"], 1, "V"), n(e264["vbulk_min"], 1, "V"), "TP1–TP9"),
         ("Corrente de rede, eficaz", n(m264["iin_rms"], 3, "A"), n(e264["i_rms_in"], 3, "A"), "wattímetro"),
         ("Potência de entrada", n(m264["pin"], 1, "W"), n(e264["p_in"], 1, "W"), "wattímetro")])
    # 2) T1: rampa do primário no vale de 90 V (maior razão cíclica)
    add("C03_T1_primario_90V.png", "90V_100pct", "T1 a 90 V~ no vale do C1: corrente do primário e tensão de dreno (maior razão cíclica)", "T1 (Lp, Np), R9/R10",
        ciclos2(m90, "ciclo_vale"), 5e-6, [A([("Ix(T1:P1)", "I")], (-0.3, 0.3, 2.4, 1)), painel([("V(drain)", "V")], (0, 30, 300, 0))],
        [("Corrente no fim da rampa (pico que o TP3 mostra)", n(m90["ip_pk_max"], 2, "A"), n(f90["Ip"], 2, "A"), "TP3 ÷ 0,34 Ω"),
         ("Corrente máxima, com o pico estreito do desligamento", n(m90["ip_max_janela"], 2, "A"), "não calculada", "ponteira de corrente"),
         ("Tempo de condução no vale", n(m90["ton_max_ns"] / 1e3, 2, "µs"), n(f90["ton_ns"] / 1e3, 2, "µs"), "TP4 (gate)"),
         ("Razão cíclica máxima", n(m90["D_max"], 3), n(f90["D"], 3), "TP4 (gate)"),
         ("Lp pela inclinação da rampa (Vbulk ÷ di/dt)", n(m90["lp_ef_uH"], 0, "µH"), n(Lp * 1e6, 0, "µH"), "TP3 e TP1"),
         ("Corrente eficaz do primário", n(m90["ip_rms"], 3, "A"), n(f90["Ip_rms"], 3, "A"), "ponteira de corrente")])
    # 3) Q1: tensão de dreno
    for arq, caso, m, f, tag, ymax in (("C04_Q1_dreno_264V.png", "264V_100pct", m264, f264, "264 V~", 550), ("C05_Q1_dreno_220V.png", "220V_100pct", m220, f220, "220 V~", 500)):
        add(arq, caso, f"Q1 a {tag}, 3 A: tensão de dreno (TP2), tensão do grampo e corrente do primário", "Q1 (650 V), T1 (n = 6), grampo RCD",
            ciclos2(m), 5e-6, [painel([("V(drain)", "V"), ("V(d2_k)", "V")], (0, ymax / 10, ymax, 0)), A([("Ix(T1:P1)", "I")], (-0.3, 0.3, 2.4, 1))],
            [("Vds máximo", n(m["vds_max"], 0, "V") + f" ({m['vds_max'] / 650 * 100:.0f} % de 650 V)", n(f["Vds_clamp_max"], 0, "V"), "TP2–TP9, ponteira ×100"),
             ("Platô de dreno (Vbulk + Vr)", n(m["vdrain_plato"], 0, "V"), n(m["vbulk_ciclo"] + Vr, 0, "V"), "TP2–TP9"),
             ("Tensão refletida Vr = n·(Vo + VF)", n(m["vr_sim"], 1, "V"), n(Vr, 1, "V"), "platô − Vbulk"),
             ("Corrente de pico do primário", n(m["ip_max_janela"], 2, "A"), n(f["Ip"], 2, "A"), "TP3 ÷ 0,34 Ω"),
             ("Tempo de condução (Lp·Ip/Vbulk)", n(m["ton_ns"] / 1e3, 2, "µs"), n(Lp * f["Ip"] / m["vbulk_ciclo"] * 1e6, 2, "µs"), "TP4"),
             ("Frequência de chaveamento", n(m["fsw"] / 1e3, 2, "kHz"), n(fsw / 1e3, 2, "kHz"), "TP4"),
             ("Oscilação em MCD (Lp com a capacitância do dreno)", n(m["f_osc_mcd_kHz"], 0, "kHz") + f" (C ≈ {m['c_dreno_pF']:.0f} pF)", "não calculada", "TP2")])
    # 4) grampo RCD no desligamento (264 V)
    tf = m264["ciclo"][1]
    add("C06_grampo_RCD_264V.png", "264V_100pct", "Grampo RCD a 264 V~: desligamento do Q1, tensão no C2 e corrente no D2", "R5/R6, C2, D2",
        (tf - 0.2e-6, tf + 1.8e-6), 0.2e-6, [painel([("V(drain)", "V"), ("V(d2_k)", "V")], (0, 55, 550, 0)), A([("I(D2)", "I"), ("Ix(T1:P1)", "I")], (-1, 0.5, 2.5, 1))],
        [("Tensão do grampo acima do Vbulk, média", n(m264["vclamp_avg"], 0, "V"), n(sn["Vc_2pct"], 0, "V") + " (Llk 2 %)", "sobre C2 (ponteira diferencial)"),
         ("Tensão do grampo, pico", n(m264["vclamp_max"], 0, "V"), n(sn["Vc_3pct"], 0, "V") + " (Llk 3 %)", "sobre C2"),
         ("Potência no grampo (R5 + R6)", n(m264["pgrampo"], 2, "W"), n(sn["P_2pct"], 2, "W"), "tensão em C2: P = Vc²/9 kΩ"),
         ("Vds máximo", n(m264["vds_max"], 0, "V"), n(f264["Vds_clamp_max"], 0, "V"), "TP2–TP9")], dec_x=4)
    # 5) sensor de corrente e COMP
    vth = (m220["vcomp_avg"] - 1.4) / 3
    add("C07_sensor_corrente_220V.png", "220V_100pct", "Sensor de corrente a 220 V~: tensão em R9//R10 (TP3), no pino CS (TP8) e COMP (TP7)", "R9/R10, R11, C3",
        ciclos2(m220), 5e-6, [painel([("V(sw)", "V"), ("V(cs)", "V")], (-0.2, 0.1, 0.8, 1)), painel([("V(comp)", "V")], (3.0, 0.05, 3.5, 2))],
        [("Tensão de pico em R9//R10 (Ip·0,34 Ω)", n(m220["vsw_pk"], 3, "V"), n(f220["Ip"] * RS, 3, "V"), "TP3–TP9"),
         ("Tensão de pico no pino CS", n(m220["vcs_pk"], 3, "V"), "(COMP − 1,4)/3 = " + n(vth, 3, "V") + " + atraso", "TP8–TP9"),
         ("COMP", n(m220["vcomp_avg"], 2, "V"), n(1.4 + 3 * RS * (f220["Ip"] - m220["vbulk_ciclo"] / Lp * T_ATRASO), 2, "V") + " (estimado)", "TP7–TP9"),
         ("Potência em R9//R10", n(m220["prs"], 3, "W"), n(o220["Rsense"], 3, "W"), "—"),
         ("Limite de corrente (CS = 1 V)", "—", n(uc["sense"]["i_lim_typ"], 2, "A") + " típ.", "TP3 na partida")])
    tr0, tf0 = m220["ciclo"][0], m220["ciclo"][1]
    add("C08_gate_entrada_conducao_220V.png", "220V_100pct", "Entrada em condução a 220 V~: gate (TP4), pico de borda em TP3 e depois do filtro R11/C3 (TP8)", "R7, R11, C3",
        (tr0 - 0.2e-6, tr0 + 0.8e-6), 0.1e-6, [painel([("V(drv)", "V"), ("V(gate)", "V")], (-2, 2, 18, 0)), painel([("V(sw)", "V"), ("V(cs)", "V")], (-0.3, 0.1, 0.7, 1)),
                                               painel([("V(drain)", "V")], (0, 50, 400, 0))],
        [("Tensão de gate em condução", n(m220["vgate_plato"], 1, "V"), "VCC − queda do driver ≈ " + n(m220["vcc_avg"] - 1.5, 1, "V"), "TP4–TP9"),
         ("Tempo de subida do gate (10–90 %)", n(m220["gate_subida_ns"], 0, "ns"), "não calculado", "TP4"),
         ("Pico de borda em TP3", n(m220["vsw_borda"], 2, "V"), "—", "TP3"),
         ("Pico de borda no CS, depois do filtro", n(m220["vcs_borda"], 2, "V") + " (limiar " + n(vth, 2, "V") + ")", "τ = R11·C3 = 100 ns", "TP8")], dec_x=4)
    add("C09_gate_desligamento_220V.png", "220V_100pct", "Desligamento a 220 V~: gate (TP4), subida do dreno (TP2) e corrente do primário", "R7, D3, R8, Q1",
        (tf0 - 0.2e-6, tf0 + 0.8e-6), 0.1e-6, [painel([("V(drv)", "V"), ("V(gate)", "V")], (-2, 2, 18, 0)), painel([("V(drain)", "V")], (0, 50, 500, 0)),
                                               A([("Ix(T1:P1)", "I"), ("Ix(Q1:drain)", "I")], (-1, 0.5, 2.5, 1))],
        [("Tempo de descida do gate (90–10 %)", n(m220["gate_descida_ns"], 0, "ns"), "não calculado", "TP4"),
         ("Vgs máximo", n(m220["vgs_max"], 1, "V"), "≤ 25 V (limite do Q1)", "TP4–TP3"),
         ("Vds máximo no desligamento", n(m220["vdrain_pico_ciclo"], 0, "V"), n(f220["Vds_clamp_max"], 0, "V"), "TP2"),
         ("Perda no Q1", n(m220["pmos"], 2, "W"), n(o220["MOSFET"], 2, "W"), "temperatura do dissipador")], dec_x=4)
    # 6) D1 e amortecedor R15/C9
    for arq, caso, m, f, o, tag in (("C10_D1_secundario_264V.png", "264V_100pct", m264, f264, o264, "264 V~"), ("C10b_D1_secundario_220V.png", "220V_100pct", m220, f220, o220, "220 V~")):
        add(arq, caso, f"D1 a {tag}, 3 A: corrente do secundário e tensão sobre o diodo (anodo − catodo)", "D1 (150 V), R15, C9",
            ciclos2(m), 5e-6, [A([("-Ix(D1:2)", "I")], (-2, 2, 18, 0)), painel([("V(t1_s2,d1_k)", "V")], (-100, 10, 10, 0))],
            [("Tensão reversa máxima no D1", n(m["vd1_rev_max"], 1, "V") + f" ({m['vd1_rev_max'] / 150 * 100:.0f} % de 150 V)", n(f["Vd_rev_max"], 1, "V") + " (sem oscilação)", "sobre D1"),
             ("Platô reverso (Vbulk/n + Vo)", n(-m["vd1_rev_plato"], 1, "V"), n(m["vbulk_ciclo"] / N + 12.04, 1, "V"), "sobre D1"),
             ("Corrente de pico do secundário", n(m["is_pk"], 1, "A") + " (" + n(m["is_apos_1us"], 1, "A") + " após 1 µs)", n(f["Is_pk"], 1, "A"), "ponteira de corrente"),
             ("Corrente eficaz do secundário", n(m["is_rms"], 2, "A"), n(f["Is_rms"], 2, "A"), "ponteira de corrente"),
             ("Tempo de desmagnetização", n(m["t_desmag_us"], 2, "µs") + " (D2 = " + n(m["D2"], 2) + ")", n(f["D2"] / fsw * 1e6, 2, "µs"), "TP2"),
             ("Perda no D1", n(m["pd1"], 2, "W"), n(o["diodo"], 2, "W"), "temperatura do dissipador"),
             ("Perda no R15 (amortecedor)", n(m["p_r15"], 2, "W"), n(o["RC_diodo"], 2, "W") + " (C·V²·fs, limite superior)", "temperatura do corpo do R15")])
    # 7) saída: C10–C12, L2, C13
    vo = m220["vo_avg"]
    add("C11_saida_ondulacao_220V.png", "220V_100pct", "Saída a 220 V~, 3 A: ondulação em C10–C12, na saída depois de L2/C13 (TP10) e corrente nos capacitores", "C10–C12, L2, C13",
        ciclos2(m220), 5e-6, [painel([("V(d1_k,sgnd)", "V")], (round(vo, 2) - 0.06, 0.02, round(vo, 2) + 0.14, 2)),
                             painel([("V(vo,sgnd)", "V")], (round(vo, 3) - 0.004, 0.001, round(vo, 3) + 0.004, 3)),
                             A([("-Ix(D1:2)-I(L2)", "I")], (-4, 2, 14, 0))],
        [("Ondulação em C10–C12 (antes do L2)", n(m220["vc_saida_pp_mV"], 0, "mV"), n(sd["dv1"] * 1e3, 0, "mV"), "sobre C12"),
         ("Ondulação de chaveamento na saída", n(m220["vo_pp_chav_mV"], 1, "mV"), n(sd["dv_out"] * 1e3, 1, "mV") + " (limite 120 mV)", "TP10–TP11, ponteira curta"),
         ("Corrente eficaz em C10–C12", n(m220["ic_saida_rms"], 2, "A"), n(f220["Ic_rms"], 2, "A") + " (3 × 2,25 A)", "—"),
         ("Tensão de saída média", n(vo, 3, "V"), n(cp["vo_real"], 3, "V"), "TP10–TP11")])
    # 8) alimentação do CI
    add("C12_vcc_auxiliar_220V.png", "220V_100pct", "Alimentação do U1 a 220 V~: enrolamento auxiliar e VCC (TP5)", "D4, R13, C5, C6",
        ciclos2(m220), 5e-6, [painel([("V(aux)", "V")], (-80, 10, 30, 0)), painel([("V(vcc)", "V")], (15.5, 0.1, 16.5, 1))],
        [("Platô do auxiliar na desmagnetização", n(m220["vaux_plato"], 1, "V"), n(uc["partida"]["V_aux_plato"], 1, "V"), "anodo do D4"),
         ("VCC média", n(m220["vcc_avg"], 2, "V"), n(uc["partida"]["V_aux"], 2, "V"), "TP5–TP9"),
         ("Ondulação de VCC", n(m220["vcc_pp"] * 1e3, 0, "mV"), "não calculada", "TP5"),
         ("Corrente de alimentação do U1", n(m220["i_cc_mA"], 0, "mA"), "11 a 17 mA (datasheet)", "queda em R13")])
    # 9) malha de tensão
    add("C13_malha_tensao_220V.png", "220V_100pct", "Malha de tensão a 220 V~ em um ciclo da rede: COMP (TP7), TL431 e LED do opto", "R16/R17, U2, R18/C14, R19, R20, U3, R14, C8",
        m220["janela"], 2e-3, [painel([("V(comp)", "V")], (3.1, 0.05, 3.4, 2)), painel([("V(u2_ref,sgnd)", "V")], (2.49, 0.002, 2.5, 3)),
                              painel([("V(ka,sgnd)", "V"), ("V(leda,sgnd)", "V")], (7, 0.5, 11, 1))],
        [("Referência do TL431 (divisor R16/R17)", n(m220["vref_tl431"], 3, "V"), "2,495 V", "nó R16/R17–TP11"),
         ("Tensão de saída", n(m220["vo_avg"], 3, "V"), n(cp["vo_real"], 3, "V"), "TP10–TP11"),
         ("Catodo do TL431", n(m220["vka"], 2, "V"), "≥ 2,5 V", "catodo de U2–TP11"),
         ("Corrente no LED do opto", n(m220["i_led_mA"], 2, "mA"), "(Vo − VLED − VKA)/R19", "queda em R19"),
         ("Corrente no transistor do opto", n(m220["i_opto_c_mA"], 2, "mA"), "(5 − COMP)/R14 + 1 mA = " + n((5 - m220["vcomp_avg"]) / 1.5 + 1, 2, "mA"), "queda em R14"),
         ("COMP: excursão no ciclo da rede", n((m220["vcomp_max"] - m220["vcomp_min"]) * 1e3, 0, "mV"), "—", "TP7")])
    # 10) visão geral em um ciclo da rede
    add("C14_ciclo_rede_220V.png", "220V_100pct", "Um ciclo da rede a 220 V~, 3 A: C1 (TP1), corrente de rede, saída (TP10) e VCC (TP5)", "conjunto",
        m220["janela"], 2e-3, [painel([("V(bulk)", "V")], (290, 5, 315, 0)), A([("I(VREDE)", "I")], (-2, 0.5, 2, 1)),
                              painel([("V(vo,sgnd)", "V")], (12.03, 0.005, 12.07, 3)), painel([("V(vcc)", "V")], (15, 0.5, 17, 1))],
        [("Vbulk mín. / máx.", n(m220["vbulk_min"], 1) + " / " + n(m220["vbulk_max"], 1, "V"), n(e220["vbulk_min"], 1) + " / " + n(e220["vbulk_max"], 1, "V"), "TP1–TP9"),
         ("Excursão de Vo no ciclo da rede", n(m220["vo_pp_rede_mV"], 1, "mV"), "limite 120 mV", "TP10–TP11"),
         ("Potência de entrada", n(m220["pin"], 1, "W"), n(e220["p_in"], 1, "W"), "wattímetro"),
         ("Potência de saída", n(m220["po"], 1, "W"), "36,0 W", "Vo × Io"),
         ("Rendimento", n(m220["eta"] * 100, 1, "%"), n(sc["orcamento"]["220V"]["eta"] * 100, 1, "%"), "wattímetro")])
    # 11) carga leve
    add("C15_carga_leve_264V.png", "264V_5pct", "Carga leve (5 %, 0,15 A) a 264 V~: dreno, corrente do primário, COMP e VCC", "R13, C5, R14, U3",
        ciclos2(mll), 5e-6, [painel([("V(drain)", "V")], (0, 55, 550, 0)), A([("Ix(T1:P1)", "I")], (-0.2, 0.1, 0.8, 1)),
                            painel([("V(comp)", "V"), ("V(vcc)", "V")], (0, 2, 14, 0))],
        [("Tensão de saída", n(mll["vo_avg"], 3, "V"), n(cp["vo_real"], 3, "V"), "TP10–TP11"),
         ("VCC (não pode cair abaixo de 7,6 V)", n(mll["vcc_avg"], 1, "V"), "> 7,6 V", "TP5–TP9"),
         ("COMP (mínimo com o opto: 1,4 V)", n(mll["vcomp_avg"], 2, "V"), "> " + n(cp["opto"]["Vcomp_min"], 1, "V"), "TP7–TP9"),
         ("Corrente de pico do primário", n(mll["ip_max_janela"], 2, "A"), "≥ " + n(math.sqrt(2 * mll["po"] / (Lp * fsw)), 2, "A") + " (√(2·Po/(Lp·fs)), sem perdas)", "TP3 ÷ 0,34 Ω"),
         ("Tempo de condução", n(mll["ton_ns"], 0, "ns"), "> 250 ns (atraso + filtro)", "TP4"),
         ("Vds máximo", n(mll["vds_max"], 0, "V"), "≤ " + n(f264["Vds_clamp_max"], 0, "V"), "TP2")])
    # 12) partida
    add("C16_partida_90V.png", "partida_90V", "Partida a 90 V~ com 3 A, a partir do instante em que o UVLO libera o U1", "R3/R4, C5, D4, R13, R9/R10",
        (0, mp["tstop_ms"] * 1e-3), 2.5e-3, [painel([("V(vo,sgnd)", "V")], (0, 2, 14, 0)), painel([("V(vcc)", "V"), ("V(comp)", "V")], (0, 2, 12, 0)),
                                           A([("Ix(T1:P1)", "I")], (-0.4, 0.4, 3.6, 1))],
        [("Tempo até Vo = 11,4 V", n(mp["t_vo_11V4_ms"], 1, "ms"), "< 50 ms", "TP10, disparo em TP5"),
         ("Vo máximo na partida", n(mp["vo_max"], 2, "V"), "≤ 12,6 V", "TP10"),
         ("VCC mínimo depois do UVLO", n(mp["vcc_min"], 2, "V"), "> 7,6 V", "TP5"),
         ("Corrente de pico limitada pelo U1", n(mp["ip_max"], 2, "A"), n(uc["sense"]["i_lim_typ"], 2) + " a " + n(uc["sense"]["i_lim_typ_atraso"], 2, "A"), "TP3 ÷ 0,34 Ω"),
         ("Tempo com COMP saturado", n(mp["t_comp_sai_saturacao_ms"], 1, "ms"), "—", "TP7"),
         ("Vds máximo na partida", n(mp["vds_max"], 0, "V"), "≤ 552 V (85 %)", "TP2")])
    return V


def caderno_md(M, V):
    L = ["# Caderno de medições da simulação (LTspice, modelos dos fabricantes)", "",
         "Fonte flyback 12 V / 3 A com UC3845BN, rev. B1. Cada figura é uma captura da janela de curvas do LTspice 26.1.1, aberta sobre o",
         "resultado da simulação com os modelos dos fabricantes (`flyback_real_*.asc`). A faixa branca embaixo traz os valores medidos na",
         "simulação e os de cálculo. As tabelas repetem esses valores, dizem onde medir na placa e deixam a coluna da bancada em branco.", "",
         "- **Teoria:** `02_Calculos/resultados/*.json`.",
         "- **Simulação:** `medicoes_caderno.json`, medido por `caderno_medicoes.py` nos `.raw` do LTspice.",
         "- **Bancada:** a preencher com a placa montada (mesmos pontos de teste TP1 a TP11).",
         "- Q1 e U1 usam os modelos ajustados ao datasheet, porque os oficiais não convergem no circuito completo (`COMPARACAO.md`).",
         "  O modelo do U1 não reproduz o dente de serra do pino 4; a frequência é medida no gate.", ""]
    for i, v in enumerate(V, 1):
        L += [f"## {i}. {v['titulo']}", "", f"Componentes verificados: {v['componentes']}.", "", f"![{v['titulo']}](capturas/{v['arquivo']})", "",
              "| Grandeza | Teoria | Simulação | Bancada [M] | Onde medir |", "|---|---|---|---|---|"]
        L += [f"| {m['grandeza']} | {m['teoria']} | {m['sim']} | | {m['onde']} |" for m in v["medidas"]]
        L.append("")
    # valores esperados nos pontos de regime do registro de bancada (simulação ajustada, 32 casos em runs/medidas.json)
    med = json.loads((HERE.parent / "runs" / "medidas.json").read_text(encoding="utf-8"))
    L += [f"## {len(V) + 1}. Valores esperados nos pontos de regime da bancada", "",
          "Mesmos pontos da tabela 3 de `08_Montagem/REGISTRO_MEDICOES.md`. Os valores vêm da simulação com os modelos ajustados",
          "(`03_Simulacao/runs/medidas.json`), que cobre as quatro tensões de rede e as cargas de 5 a 100 %. Onde há o caso com os modelos",
          "dos fabricantes, ele aparece entre parênteses.", "",
          "| Vac (V) | Carga | Vo (V) | ΔVo chav. (mV) | Ip pico (A) | TP3 pico (V) | Vds máx (V) | Vrev D1 (V) | VCC (V) | COMP (V) | Pin (W) | η (%) | Vbulk mín (V) |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for vac in (90, 127, 220, 264):
        for pct in (5, 10, 50, 100):
            m = med.get(f"regime_{vac}V_{pct}pct")
            if not m:
                continue
            real = M.get(f"{vac}V_{pct}pct")

            def c(v, casas, vr=None):
                return n(v, casas) + (f" ({n(vr, casas)})" if real else "")
            r = real or {}
            L.append(f"| {vac} | {pct} % | {c(m['vo_avg'], 2, r.get('vo_avg'))} | {c(m['vo_pp'] * 1e3, 1, r.get('vo_pp_chav_mV'))} | "
                     f"{c(m['ip_pk'], 2, r.get('ip_max_janela'))} | {c(m['ip_pk'] * RS, 2, r.get('vsw_pk'))} | {c(m['vds_max'], 0, r.get('vds_max'))} | "
                     f"{c(-m['vd_min'], 0, r.get('vd1_rev_max'))} | {c(m['vcc_avg'], 1, r.get('vcc_avg'))} | {c(m['vcomp_avg'], 2, r.get('vcomp_avg'))} | "
                     f"{c(m['pin'], 1, r.get('pin'))} | {c(m['po'] / m['pin'] * 100, 1, r.get('eta', 0) * 100)} | {c(m['vbulk_min'], 0, r.get('vbulk_min'))} |")
    L.append("")
    (HERE / "CADERNO_MEDICOES.md").write_text("\n".join(L), encoding="utf-8")
    # ---- blocos para o relatório (06_Relatorio/tabelas/*.md, lidos pelo build.py nos marcadores {{nome}})
    tab = HERE.parent.parent / "06_Relatorio" / "tabelas"
    i0 = next(i for i, x in enumerate(L) if x.startswith("| Vac (V) |"))
    (tab / "pontos_bancada.md").write_text("\n".join(x for x in L[i0:] if x) + "\n", encoding="utf-8")
    # capturas que não substituem figuras já numeradas do relatório (as outras entram direto no template, figuras 16 a 24)
    extra = ["C02_entrada_264V.png", "C03_T1_primario_90V.png", "C06_grampo_RCD_264V.png", "C07_sensor_corrente_220V.png",
             "C09_gate_desligamento_220V.png", "C10_D1_secundario_264V.png", "C12_vcc_auxiliar_220V.png", "C14_ciclo_rede_220V.png"]
    por_arq = {v["arquivo"]: v for v in V}
    B = []
    for letra, arq in zip("abcdefgh", extra):
        v = por_arq[arq]
        B += ['<div class="wide">', "",
              f"![Figura 25{letra} – Captura do LTspice: {v['titulo'][0].lower() + v['titulo'][1:]}. Componentes verificados: {v['componentes']} [S].](assets/cap_{arq})",
              "", "</div>", ""]
    (tab / "caderno_capturas.md").write_text("\n".join(B), encoding="utf-8")


def main():
    M = {}
    for nome in ("90V_100pct", "220V_100pct", "264V_100pct", "264V_5pct"):
        M[nome], _ = mede(nome)
        print("medido:", nome)
    M["partida_90V"], _ = mede_partida()
    (HERE / "medicoes_caderno.json").write_text(json.dumps(M, indent=1, ensure_ascii=False), encoding="utf-8")
    V = vistas(M)
    (CAP / "vistas.json").write_text(json.dumps(V, indent=1, ensure_ascii=False), encoding="utf-8")
    caderno_md(M, V)
    print("ok: medicoes_caderno.json, CADERNO_MEDICOES.md,", len(V), "vistas")


if __name__ == "__main__":
    main()
