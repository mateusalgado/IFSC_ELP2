"""Resumo da verificacao B1: junta as medidas dos .raw (verificacao_B1_medidas.json), as .meas do LTspice
(runs/medidas.json, runs/transitorios.json, runs/curto_220V_*.json), os resultados do calculo (02_Calculos/resultados)
e os limites de datasheet; calcula margens, Tj e rendimento e grava verificacao_B1.json.
Uso: "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" resumo_b1.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
CALC = SIM.parent / "02_Calculos" / "resultados"


def jl(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


M = jl(HERE / "verificacao_B1_medidas.json")
MEAS = jl(SIM / "runs" / "medidas.json")
TRANS = jl(SIM / "runs" / "transitorios.json")
JAN = jl(SIM / "runs" / "curto_220V_janelas.json")
HIC = jl(SIM / "runs" / "curto_220V_hiccup.json")
TR, UC, SN, SC, CP, ENT = (jl(CALC / f"{n}.json") for n in ("trafo", "uc3845", "snubber", "semicondutores", "compensador", "entrada"))

# ---- limites de datasheet (fonte no VERIFICACAO_B1.md) ----
DS = dict(
    Q1=dict(VBRDSS=650, IDM=40, ID_100C=6.3, VGS_max=25, RthJC=5.0, Tj_max=150, IAR=1.8, EAS_mJ=350,
            fonte="ST DocID026893 rev 2 (STF13N65M2), copia Farnell https://www.farnell.com/datasheets/2819066.pdf"),
    D1=dict(VRRM=150, IFAV_dispositivo=20, IF_RMS=30, IFSM=180, RthJC_total=1.3, Tj_max=175,
            fonte="ST STPS20150CT rev 8, copia RS https://docs.rs-online.com/1eb1/0900766b80ed0413.pdf"),
    D2=dict(VRRM=1000, IFSM=30, fonte="Vishay UF4007 https://www.vishay.com/docs/88755/uf4001.pdf"),
    U1=dict(UVLO_on=(7.8, 8.4, 9.0), UVLO_off=(7.0, 7.6, 8.2), Istart_max_mA=0.5, ICC_mA=(12, 17), Vth_CS=(0.9, 1.0, 1.1), t_atraso_ns=(150, 300), Dmax=(0.47, 0.48, 0.50),
            fonte="onsemi UC3844B/UC3845B https://www.onsemi.com/download/data-sheet/pdf/uc3844b-d.pdf"),
    C1=dict(Iripple_120Hz_105C=1.03, mult_100Hz=0.94, mult_65kHz=1.9, vida_h_105C=12000,
            fonte="Nichicon UCY CAT.8100M https://www.nichicon.co.jp/english/series_items/catalog_pdf/e-ucy.pdf"),
    Cout=dict(Iripple_1000uF_10x23=2.25, Iripple_470uF_10x12_5=1.33, fonte="Rubycon ZLH https://www.rubycon.co.jp/wp-content/uploads/catalog-aluminum/ZLH.pdf"),
    L2=dict(IDC=3.6, Isat=11.3, DCR=0.027, fonte="Bourns RLB0914 (Farnell https://www.farnell.com/datasheets/1647944.pdf); Isat de distribuidor [nao verificado]"),
    HS=dict(RthSA=18.0, fonte="Fischer FK 224 SA 220, listagem element14/elpro [nao verificado na fonte primaria]"),
    T1=dict(Ae_mm2=122.0, Amin_mm2=97.8, Bsat_23C=0.50, Bsat_80C=0.415, Bsat_100C_adotado=0.39,
            fonte="Thornton NEE-30/15/14 https://www.thornton.com.br/pdf/nee_30_15_14.pdf (A_min nao publicada: 6,7 x 14,6 mm estimada) ; IP12R https://www.thornton.com.br/materiais_ip12r.htm (curva B-H lida a olho)"),
    RT1=dict(Emax_J=10.0, I_max=2.0, fonte="Vishay/Ametherm SL10 https://www.vishay.com/docs/24503/sl10.pdf"),
    F1=dict(V=250, Icu_A_250V=35, I2t_A2s=(23, 30), fonte="Littelfuse 372 (Farnell https://www.farnell.com/datasheets/2243708.pdf)"),
    BR1=dict(IFSM=150, I2t=93, fonte="Vishay GBU4 https://www.vishay.com/docs/88614/gbu4a.pdf"),
    R5R6=dict(P=3.0, fonte="Vishay PR03 https://www.vishay.com/docs/28729/pr010203.pdf"),
    R15=dict(P=2.0, fonte="Vishay PR02 https://www.vishay.com/docs/28729/pr010203.pdf"),
    U3=dict(CTR_A=(0.8, 1.6), CTR_B=(1.3, 2.6), fonte="Lite-On LTV-8X7 DS-70-96-0016"),
)

reg = [c for c in M if c.startswith("regime_")]
todos = [c for c in M if "Q1" in c and c != "sem_snubber_264V"] if False else [c for c in M if "Q1" in M[c] and c != "sem_snubber_264V"]


def pior(bloco, chave, casos=None, fn=max):
    casos = casos or todos
    c = fn(casos, key=lambda k: M[k][bloco][chave])
    return dict(valor=M[c][bloco][chave], caso=c)


R = {}
# ---------------- Q1 ----------------
P_calc = SC["mosfet"]["pior"]["P_total"]
rthcs_q1 = 1.0
tj = lambda P, ta: ta + P * (DS["Q1"]["RthJC"] + rthcs_q1 + DS["HS"]["RthSA"])
vds_reg = pior("Q1", "Vds_max", reg + ["llk3pct_264V"])
vds_part = M["partida_264V"]["Q1"]["Vds_max"]
cur = M["curto_220V_aplicacao"]
vds_curto_264_est = 373.0 + cur["Vc_grampo_max"]
R["Q1"] = dict(
    Vds_regime=vds_reg, Vds_partida_264V=vds_part, Vds_curto_220V=cur["Vds_max"], Vds_curto_264V_estimado=vds_curto_264_est,
    Vds_sem_snubber=M["sem_snubber_264V"]["Q1"]["Vds_max"],
    uso_Vds_pct=dict(regime=100 * vds_reg["valor"] / 650, partida=100 * vds_part / 650, curto_220=100 * cur["Vds_max"] / 650, curto_264_est=100 * vds_curto_264_est / 650),
    Id_pico_regime=pior("Q1", "Id_max", reg), Id_pico_partida=M["partida_264V"]["Q1"]["Id_max"], Id_pico_curto=cur["Ip_max"],
    Id_rms_max=pior("Q1", "Id_rms", reg + ["bulk_min_90V"]),
    Vgs_max=pior("Q1", "Vgs_max"), Vgs_min=pior("Q1", "Vgs_min", fn=min),
    Vgs_em_Vds50pct_bloqueio=M["regime_264V_100pct"]["Q1"]["Vgs_plato_Miller_V"], tr_Vds_264V_ns=M["regime_264V_100pct"]["Q1"]["tr_Vds_bloqueio_ns"],
    P_sim=dict(regime_264V=M["regime_264V_100pct"]["Q1"]["P_total"], llk3=M["llk3pct_264V"]["Q1"]["P_total"], partida_264V=M["partida_264V"]["Q1"]["P_total"],
               regime_90V=M["regime_90V_100pct"]["Q1"]["P_total"], comut_264V=M["regime_264V_100pct"]["Q1"]["P_comutacao"], cond_90V=M["regime_90V_100pct"]["Q1"]["P_conducao"]),
    P_calc=P_calc, Tj_calc_script=SC["mosfet"]["tj"],
    Tj_recalc_Ta40=tj(P_calc, 40), Tj_recalc_Ta50=tj(P_calc, 50), premissas_Tj="RthJC 5,0 (datasheet) + RthCS 1,0 (TO-220FP parafusado com pasta) + RthSA 18 (FK 224)",
)
# ---------------- D1 ----------------
vr = pior("D1", "Vr_max")
P_d = SC["diodo"]["P"]
tjd = lambda P, ta, cs: ta + P * (DS["D1"]["RthJC_total"] + cs + DS["HS"]["RthSA"])
R["D1"] = dict(Vr_max=vr, uso_VRRM_pct=100 * vr["valor"] / 150, Vr_curto=-MEAS["curto_220V"]["vd_min"],
               If_pico_regime=pior("D1", "If_max", reg), If_pico_partida=M["partida_264V"]["D1"]["If_max"], If_pico_curto=cur["ID1_max"],
               If_med=M["regime_90V_100pct"]["D1"]["If_avg"], If_rms=M["regime_90V_100pct"]["D1"]["If_rms"], If_rms_curto_sust=JAN["curto sustentado"]["I(D_out)"]["rms"],
               If_med_curto_sust=JAN["curto sustentado"]["I(D_out)"]["avg"],
               P_sim=M["regime_90V_100pct"]["D1"]["P"], P_calc=P_d, P_curto_sust=MEAS["curto_220V"]["pd1_sust"],
               Tj_calc_script=SC["diodo"]["tj"], Tj_recalc_mica_Ta40=tjd(P_d, 40, 1.5), Tj_recalc_mica_Ta50=tjd(P_d, 50, 1.5),
               premissas_Tj="RthJC 1,3 total + RthCS 1,5 (mica + pasta, aba no catodo) + RthSA 18")
# ---------------- T1 ----------------
Lp, Np, Ae = TR["Lp_real"], TR["Np"], TR["Ae"] * 1e-4
Amin = TR.get("Amin", TR["Ae"]) * 1e-4
B = lambda i, a=Ae: Lp * i / (Np * a)
ilim = UC["sense"]
mcd = min((c for c in M if "MCD" in M[c] and not c.startswith(("partida", "sem_", "curto"))), key=lambda c: M[c]["MCD"]["margem_MCD_pct"])
R["T1"] = dict(
    Ip_regime=pior("T1", "Ip_max", reg + ["bulk_min_90V"]), Ip_calc=TR["Ip_real"], Ip_partida_264V=M["partida_264V"]["T1"]["Ip_max"],
    Ip_curto_aplic=cur["Ip_max"], Ip_curto_sust=JAN["curto sustentado"]["I(L_p)"]["max"],
    I_lim_faixa=[ilim["i_lim_min"], ilim["i_lim_max"]],
    B_regime_Ae=B(M["regime_90V_100pct"]["T1"]["Ip_max"]), B_regime_Amin=B(M["regime_90V_100pct"]["T1"]["Ip_max"], Amin),
    B_partida264_Ae=B(M["partida_264V"]["T1"]["Ip_max"]), B_partida264_Amin=B(M["partida_264V"]["T1"]["Ip_max"], Amin),
    B_lim_max_Ae=B(ilim["i_lim_max"]), B_lim_max_Amin=B(ilim["i_lim_max"], Amin),
    I_sat_100C_Ae=0.39 * Np * Ae / Lp, I_sat_100C_Amin=0.39 * Np * Amin / Lp,
    MCD_pior=dict(caso=mcd, **{k: M[mcd]["MCD"][k] for k in ("D_max", "D2_max", "D_mais_D2_max", "t_morto_min_ns", "Vbulk_no_t_morto_min", "margem_MCD_pct")}),
    D_max_regime=pior("MCD", "D_max", reg + ["bulk_min_90V"]), D_calc=0.397, f_sw_kHz=M["regime_90V_100pct"]["MCD"]["f_sw_kHz"],
    Ip_rms=pior("T1", "Ip_rms", reg + ["bulk_min_90V"]), Is_rms=pior("D1", "If_rms", reg + ["bulk_min_90V"]),
    J_prim_A_cm2=M["bulk_min_90V"]["T1"]["Ip_rms"] / (TR["nf_p"] * 0.002582), J_sec_A_cm2=M["bulk_min_90V"]["D1"]["If_rms"] / (TR["nf_s"] * 0.002582),
)
# ---------------- Snubber e RC ----------------
vc = pior("Snubber", "Vc_max", reg + ["llk3pct_264V", "bulk_min_90V"])
R["Snubber"] = dict(Vc_max_regime=vc, Vc_partida=max(M["partida_90V"]["Snubber"]["Vc_max"], M["partida_264V"]["Snubber"]["Vc_max"]), Vc_curto=cur["Vc_grampo_max"],
                    Vc_calc=[SN["Vc_2pct"], SN["Vc_3pct"]],
                    P_total_regime=pior("Snubber", "P_Rsn_total", reg + ["llk3pct_264V", "bulk_min_90V"]), P_calc=[SN["P_2pct"], SN["P_3pct"]], P_calc_limite=SN["P_lim"],
                    P_por_resistor_regime=pior("Snubber", "P_por_resistor", reg + ["llk3pct_264V", "bulk_min_90V"])["valor"],
                    P_por_resistor_curto_aplic=cur["P_snub_media_aplic_W"] / 2, P_por_resistor_limite_calc=SN["P_lim"] / 2,
                    VR_D2_max=pior("Snubber", "VR_D2_max"), I_D2_max=pior("Snubber", "I_D2_max"),
                    RC_D1_P_estimada_264V=2.2e-9 * (370 / TR["n_real"] + 12.06) ** 2 * 64.7e3, RC_D1_P_calc=SN["rc_diodo"]["P"], C9_V_max=vr["valor"])
# ---------------- Entrada ----------------
def ieq(c):
    e = M[c]["Entrada"]
    return ((e["Icbulk_LF_rms"] / DS["C1"]["mult_100Hz"]) ** 2 + (e["Icbulk_HF_rms"] / DS["C1"]["mult_65kHz"]) ** 2) ** 0.5


cb = max(("regime_90V_100pct", "bulk_min_90V", "partida_90V"), key=ieq)
R["Entrada"] = dict(Vbulk_min_150uF=M["regime_90V_100pct"]["Entrada"]["Vbulk_min"], Vbulk_min_120uF=M["bulk_min_90V"]["Entrada"]["Vbulk_min"], Vbulk_calc=ENT["vbulk_min"] if "vbulk_min" in ENT else 104.1,
                    dVbulk_pp=M["bulk_min_90V"]["Entrada"]["dVbulk_pp"],
                    Icbulk_rms=M[cb]["Entrada"]["Icbulk_rms"], Icbulk_LF=M[cb]["Entrada"]["Icbulk_LF_rms"], Icbulk_HF=M[cb]["Entrada"]["Icbulk_HF_rms"], Icbulk_eq_120Hz=ieq(cb), caso=cb,
                    uso_ripple_C1_pct=100 * ieq(cb) / DS["C1"]["Iripple_120Hz_105C"],
                    Iin_rms_90V=M["regime_90V_100pct"]["Entrada"]["Iin_rms"], fusivel_razao=2.0 / M["regime_90V_100pct"]["Entrada"]["Iin_rms"],
                    Iin_pico=pior("Entrada", "Iin_pico"), Ibr_pico=pior("Entrada", "Ibr_pico"),
                    inrush_pico_est_264V=373.0 / (10 + 0.39 + 0.8 + 0.06), E_NTC_264V_J=0.5 * 150e-6 * 373.0 ** 2, E_NTC_264V_C1mais20_J=0.5 * 180e-6 * 373.0 ** 2,
                    I2t_inrush_est=(373.0 / 11.25) ** 2 * 11.25 * 150e-6 / 2)
# ---------------- Saida ----------------
R["Saida"] = dict(Vo_regime=[min(M[c]["Saida"]["Vo_med"] for c in reg), max(M[c]["Saida"]["Vo_med"] for c in reg)],
                  Vo_pp_comut_max=pior("Saida", "Vo_pp_comutacao", reg), Vo_pp_total_100pct=max(MEAS[c]["ripple_total"] for c in reg if c.endswith("100pct")),
                  Vbanco_pp=pior("Saida", "Vbanco_pp_comutacao", reg),
                  Ico_por_cap=pior("Saida", "Ico_por_cap_rms", reg + ["bulk_min_90V"]), Ico_por_cap_partida=M["partida_90V"]["Saida"]["Ico_por_cap_rms"],
                  IC13_rms=pior("Saida", "IC13_rms_est", reg),
                  IL2_med=M["regime_90V_100pct"]["Saida"]["IL2_med"], IL2_pico_partida=M["partida_264V"]["Saida"]["IL2_max"], IL2_med_curto=cur["IL2_med_sust"], IL2_pico_curto_aplic=cur["IL2_max"],
                  degrau=TRANS["degrau_90V"], degrau_264=TRANS["degrau_264V"], ctr05=TRANS["ctr05_90V"],
                  MF_calc=CP["margens"])
# ---------------- Controle ----------------
R["Controle"] = dict(VCC_min_regime=pior("Controle", "VCC_min", reg, fn=min), VCC_5pct_fim=[M["regime_90V_5pct"]["Controle"]["VCC_fim"], M["regime_264V_5pct"]["Controle"]["VCC_fim"]],
                     VCC_max=pior("Controle", "VCC_max"), partida=dict(t_UVLO_90V_s=MEAS["partida_90V"]["t_uv"], t_UVLO_264V_s=MEAS["partida_264V"]["t_uv"],
                                                                     VCC_min_90V=TRANS["partida_90V"]["vcc_min"], VCC_min_264V=TRANS["partida_264V"]["vcc_min"],
                                                                     t_Vo_11V4_ms=[TRANS["partida_90V"]["t_vo_11v4_ms"], TRANS["partida_264V"]["t_vo_11v4_ms"]]),
                     COMP_regime=[min(M[c]["Controle"]["COMP_min"] for c in reg), max(M[c]["Controle"]["COMP_max"] for c in reg)],
                     CS_pico_borda_sw=pior("CS", "Vsw_pico_borda_max"), CS_pico_borda_isns=pior("CS", "Visns_pico_borda_max"),
                     Vth_264V_5pct=M["regime_264V_5pct"]["CS"]["Vth_comp_max"], Vth_264V_10pct=M["regime_264V_10pct"]["CS"]["Vth_comp_max"],
                     f_sw_kHz=M["regime_264V_100pct"]["MCD"]["f_sw_kHz"], ton_min_ns=pior("MCD", "ton_min_ns", reg, fn=min),
                     modelo_ICC_mA=11.0)
# ---------------- Curto ----------------
R["Curto"] = dict(aplicacao=cur, janelas={k: {kk: (vv if not isinstance(vv, dict) else {"max": vv["max"], "rms": vv["rms"], "avg": vv["avg"]}) for kk, vv in v.items()} for k, v in JAN.items() if not k.startswith("_")},
                  hiccup=HIC)
# ---------------- Rendimento ----------------
eta = {c: 100 * MEAS[c]["po"] / MEAS[c]["pin"] for c in reg}
corr = 0.36 + 9 * (0.027 - 0.010)          # perda no nucleo (trafo.json) + DCR real de L2, ausentes no modelo
R["Rendimento"] = dict(sim_pct=eta, sim_corrigido_100pct={c: 100 * MEAS[c]["po"] / (MEAS[c]["pin"] + corr) for c in reg if c.endswith("100pct")},
                       correcao_W=corr, calc_pct={k: 100 * v["eta"] for k, v in SC["orcamento"].items()}, meta_pct=85.0)
R["_datasheets"] = DS
(HERE / "verificacao_B1.json").write_text(json.dumps(R, indent=1, ensure_ascii=False), encoding="utf-8")
for k, v in R.items():
    if not k.startswith("_") and k not in ("Curto",):
        print("==", k); print(json.dumps(v, ensure_ascii=False)[:1800])
