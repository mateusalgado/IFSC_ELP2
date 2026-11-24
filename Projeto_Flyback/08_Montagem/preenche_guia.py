"""Preenche os marcadores {{...}} do GUIA_MONTAGEM.md com os valores da simulacao B1
(runs/medidas.json, runs/transitorios.json, runs/curto_220V_hiccup.json) e do calculo (uc3845.json). Mantem o GUIA_MONTAGEM.md como fonte (os marcadores sao
substituidos no proprio arquivo; o template fica em GUIA_MONTAGEM.template.md). Uso: python preenche_guia.py
(python do KiCad no Windows ou python3 no WSL; so usa json/re).
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = HERE.parent
med = json.load(open(P / "03_Simulacao/runs/medidas.json", encoding="utf-8"))
tra = json.load(open(P / "03_Simulacao/runs/transitorios.json", encoding="utf-8"))
uc = json.load(open(P / "02_Calculos/resultados/uc3845.json", encoding="utf-8"))
tpl = HERE / "GUIA_MONTAGEM.template.md"
src = HERE / "GUIA_MONTAGEM.md"
if not tpl.exists():
    tpl.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
txt = tpl.read_text(encoding="utf-8")


def f(x, n=2):
    return "-" if x is None else f"{x:.{n}f}".replace(".", ",")


reg_all = {k: v for k, v in med.items() if k.startswith("regime_") and not k.endswith(("_icc17", "_amort"))}   # casos de verificacao fora das faixas
# faixa especificada 10-100 %: os casos de 5 % (verificacao do VCC em carga leve, rev. B1) ficam fora das faixas de Vo/ondulacao
reg = {k: v for k, v in reg_all.items() if not k.endswith("_5pct")}


def faixa(xs, n=1):
    return f"{f(min(xs), n)}–{f(max(xs), n)}" if xs else "-"


vo = [v["vo_avg"] for v in reg.values()]
c = med.get("curto_220V", {})
d90, d264 = tra.get("degrau_90V", {}), tra.get("degrau_264V", {})
hic = {r[0]: r for r in uc["partida"].get("hiccup", [])}
def _t_degrau():
    if not (d90 and d264):
        return "-"
    xs = [x[s] for x in (d90, d264) for s in ("subida", "descida")]
    t1 = max(x["t_retorno_1pct_ms"] for x in xs)
    t05 = max(x["t_retorno_0p5pct_ms"] for x in xs)
    dv = max(abs(x["desvio_mV"]) for x in xs)
    if t1 == 0:
        return f"não sai de ± 1 % (desvio máx. {f(dv, 0)} mV); ± 0,5 % em {f(t05, 1)} ms"
    return f"{f(t1, 1)} ms (± 1 %); {f(t05, 1)} ms (± 0,5 %)"


hic_s = json.load(open(P / "03_Simulacao/runs/curto_220V_hiccup.json", encoding="utf-8")) if (P / "03_Simulacao/runs/curto_220V_hiccup.json").exists() else {}
val = {
    "vo_min": f(min(vo)), "vo_max": f(max(vo)), "vopp": f(1e3 * max(v["vo_pp"] for v in reg.values()), 1),
    "ripple_total": f(1e3 * max(v.get("ripple_total", 0) for v in reg.values()), 1),
    "vbulk_min_90": f(med["regime_90V_100pct"]["vbulk_min"], 1), "ip_90": f(med["regime_90V_100pct"]["ip_pk"]),
    "vds_264": f(med["regime_264V_100pct"]["vds_max"], 0), "vd_264": f(-med["regime_264V_100pct"]["vd_min"], 0),
    "eta_220": f(100 * med["regime_220V_100pct"]["po"] / med["regime_220V_100pct"]["pin"], 1), "vcc_220": f(med["regime_220V_100pct"]["vcc_avg"], 1),
    "t_uv_90": f(med["partida_90V"].get("t_uv"), 2), "t_uv_264": f(med["partida_264V"].get("t_uv"), 2),
    "t_vo_90": f(tra["partida_90V"]["t_vo_11v4_ms"], 1), "t_vo_264": f(tra["partida_264V"]["t_vo_11v4_ms"], 1),
    "vds_part_264": f(med["partida_264V"]["vds_max"], 0), "ip_part": f(max(med["partida_90V"]["ip_pk"], med["partida_264V"]["ip_pk"])),
    "degrau": f"90 V: {f(d90['subida']['desvio_mV'], 0)} mV na subida / +{f(d90['descida']['desvio_mV'], 0)} mV na descida; 264 V: {f(d264['subida']['desvio_mV'], 0)} / +{f(d264['descida']['desvio_mV'], 0)} mV" if d90 and d264 else "-",
    "t_degrau": _t_degrau(),
    "iq_aplic": f(c.get("iq_aplic"), 1), "vds_aplic": f(c.get("vds_aplic"), 0), "iq_sust": f(c.get("iq_sust"), 1), "id1rms_sust": f(c.get("id1rms_sust"), 1),
    "t_uvlo": hic.get("220", ["", "-"])[1],
    "hic_uvlo_s": f(hic_s.get("t_ate_uvlo_ms"), 0), "hic_rec_s": f(hic_s.get("t_recarga_ms"), 0), "hic_on_s": f(hic_s.get("t_ligado_ms"), 0), "hic_duty_s": f(hic_s.get("duty_falha_pct"), 0),
    "hic_rec_c": hic.get("220", ["", "", "-"])[2], "hic_on_c": hic.get("220", ["", "", "", "-"])[3], "hic_duty_c": hic.get("220", ["", "", "", "", "-"])[4],
    "ilim_min": f(uc["sense"]["i_lim_min"]), "ilim_max": f(uc["sense"]["i_lim_max"]), "b_lim_max": f(uc["sense"]["B_lim_max"]),
    "vcc_100": faixa([v["vcc_avg"] for k, v in reg_all.items() if k.endswith("_100pct")]),
    "vcc_10": faixa([v["vcc_min"] for k, v in reg_all.items() if k.endswith("_10pct")]),
    "vcc_5": f(min([v["vcc_min"] for k, v in reg_all.items() if k.endswith("_5pct")] or [float("nan")]), 1),
    "eta_s": faixa([100 * v["po"] / v["pin"] for k, v in reg_all.items() if k.endswith("_100pct")]),
    "iq_rec": f(c.get("iq_rec"), 1), "vccmin_rec": f(c.get("vccmin_rec"), 1), "vomax_rec": f(c.get("vomax_rec"), 2), "vds_sust": f(c.get("vds_sust"), 0),
}
# ---- verificacao de componentes (23/11/2026): casos *_icc17, curto em 264 V sem/com R21, verificacao_B1.json, semicondutores.json
sm = json.load(open(P / "02_Calculos/resultados/semicondutores.json", encoding="utf-8"))
vf = json.load(open(P / "03_Simulacao/verificacao/verificacao_B1.json", encoding="utf-8")) if (P / "03_Simulacao/verificacao/verificacao_B1.json").exists() else {}
vc = vf.get("Controle", {})
c264, c264a, c50, cdr = (med.get(k, {}) for k in ("curto_264V", "curto_264V_amort", "curto_264V_50m", "curto_264V_drev"))
eta_c = {k: 100 * v["eta"] for k, v in sm["orcamento"].items()}
vcc_carga = {r[0]: r for r in uc["partida"]["vcc_carga"]}
LIM = 585.0
if c264 and c264a:
    if c264.get("vds_aplic", 1e3) <= LIM:
        dec = "Sem amortecimento o critério já é atendido: **R21 não é necessário**."
    elif c264a.get("vds_aplic", 1e3) <= LIM:
        dec = "O R21 leva o dreno abaixo do critério: **montar R21 antes de qualquer curto em 264 V**."
    else:
        dec = (f"**O R21 de 1 Ω não resolve** (o banco C10–C12 ainda vai a {f(c264a.get('vbanco_min_aplic'))} V: a impedância característica do laço banco–L2–curto, √(L2/C) ≈ 33 mΩ, é muito menor que 1 Ω, "
               f"e o resistor quase não amortece) e **não foi adotado**. Com um curto de 50 mΩ, mais próximo da chave e do fio da bancada, não há escada: V<sub>ds</sub> = {f(c50.get('vds_aplic'), 0)} V e I<sub>p</sub> = {f(c50.get('iq_aplic'))} A. "
               f"Um Schottky reverso no banco (1N5822, anodo em SGND e catodo em VOUT, soldado nas ilhas de C12) limita o banco a {f(cdr.get('vbanco_min_aplic'))} V e o dreno a {f(cdr.get('vds_aplic'), 0)} V; fica como alternativa, não montada. "
               "Portanto o curto em 264 V continua condicionado à medição em 220 V (abaixo).")
else:
    dec = "[simulação de verificação não encontrada]"
val.update({
    "vds_llk3": f(med["llk3pct_264V"]["vds_max"], 0), "vd_llk3": f(-med["llk3pct_264V"]["vd_min"], 0),
    "eta_c": f"{f(min(eta_c.values()), 1)}–{f(max(eta_c.values()), 1)}", "eta_c220": f(eta_c["220V"], 1),
    "vcc10_c": f"{vcc_carga['10'][4]}–{vcc_carga['10'][3]}", "vcc5_c": f"{vcc_carga['5'][4]}–{vcc_carga['5'][3]}",
    "vcc5_icc17": f(min(med.get(k, {}).get("vcc_min", 99) for k in ("regime_90V_5pct_icc17", "regime_264V_5pct_icc17")), 1),
    "cs_pico": f(vc.get("CS_pico_borda_isns", {}).get("valor"), 3), "vth10": f(vc.get("Vth_264V_10pct"), 3), "vth5": f(vc.get("Vth_264V_5pct"), 3),
    "tj_q1": f(sm["mosfet"]["tj"], 0), "tj_d1": f(sm["diodo"]["tj"], 0),
    "vcc_part": f(min(med["partida_90V"]["vcc_min"], med["partida_264V"]["vcc_min"]), 2), "vcc_part_icc17": f(med.get("partida_264V_icc17", {}).get("vcc_min"), 2),
    "vds_aplic_264": f(c264.get("vds_aplic"), 0), "iq_aplic_264": f(c264.get("iq_aplic")), "vds_aplic_264_pct": f(100 * c264.get("vds_aplic", 0) / 650, 0),
    "vds_aplic_264_amort": f(c264a.get("vds_aplic"), 0), "iq_aplic_264_amort": f(c264a.get("iq_aplic")), "vds_aplic_264_amort_pct": f(100 * c264a.get("vds_aplic", 0) / 650, 0),
    "decisao_r21": dec,
    "nota_r21_compra": "**R21 (1 Ω em paralelo com L2): não comprar.** A simulação de verificação mostrou que ele não amortece o transitório do curto (seção 5.4).",
})
out = re.sub(r"\{\{(\w+)\}\}", lambda m: val.get(m.group(1), m.group(0)), txt)
src.write_text(out, encoding="utf-8")
faltam = re.findall(r"\{\{(\w+)\}\}", out)
print("guia preenchido;", "marcadores restantes:", faltam)
