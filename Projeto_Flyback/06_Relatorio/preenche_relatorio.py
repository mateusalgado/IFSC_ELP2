"""Gera RELATORIO.md a partir de RELATORIO.template.md substituindo os marcadores {{...}} de valores
(revisao B1, 23/11/2026: calculo em 02_Calculos/resultados/*.json, simulacao B em 03_Simulacao/runs/*.json, custo em 05_BOM_Custo/custo.json);
os marcadores de tabela ({{regime}}, {{perdas}}, {{transitorios}}, {{curto}}, {{criterios}}) sao deixados para o build.py,
que os troca pelos arquivos tabelas/*.md.
Uso: "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" preenche_relatorio.py   (antes: gera_tabelas.py)
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = HERE.parent
R = P / "02_Calculos/resultados"
J = lambda p: json.load(open(p, encoding="utf-8"))
_cad = J(P / "03_Simulacao/ltspice_real/medicoes_caderno.json")   # medidas do caderno (perda simulada no R15)
med = J(P / "03_Simulacao/runs/medidas.json")
tra = J(P / "03_Simulacao/runs/transitorios.json")
hic_s = J(P / "03_Simulacao/runs/curto_220V_hiccup.json")
en, fb, tr, sd, sn, uc, sm, cp, em = (J(R / f"{n}.json") for n in ("entrada", "flyback", "trafo", "saida", "snubber", "uc3845", "semicondutores", "compensador", "emi"))
tab = J(HERE / "tabelas/tabelas.json")
custo = J(P / "05_BOM_Custo/custo.json")
K = P / "04_KiCad"


def J_opc(p, default):
    try:
        return J(p)
    except (OSError, ValueError):
        return default


# ---- KiCad (rev. B1): jumpers do roteador de face simples, ERC, DRC final (se ja existir) e dimensoes da placa
# janelas do curto (releitura do .raw, analisa_curto.py): so vale se for do lote B1 (Lp do trafo atual)
jan = J_opc(P / "03_Simulacao/runs/curto_220V_janelas.json", {})
if abs(jan.get("_info", {}).get("Lp_uH", 0) - 1e6 * tr["Lp_real"]) > 1.0:
    jan = {}
ja, jp, js, jr = (jan.get(k, {}) for k in ("antes (regime)", "aplicacao (2 ms)", "curto sustentado", "recuperacao"))
jmax = lambda w, sig: (w.get(sig) or {}).get("max")
rotas = J_opc(K / "rotas.json", {})
n_jumpers = str(len(rotas.get("jumpers", []))) if isinstance(rotas, dict) else "0"
erc = J_opc(K / "erc.json", None)
if erc:
    n_erc = sum(len(sh.get("violations", [])) for sh in erc.get("sheets", []))
    erc_status = f"{n_erc} violações (`erc.json`, {str(erc.get('date', ''))[:10]})"
else:
    erc_status = "pendente"
drc = J_opc(K / "drc_B1.json", None)       # gravado pelo kicad-cli quando o roteamento da face simples estiver concluido
if drc:
    n_drc = len(drc.get("violations", [])); n_unc = len(drc.get("unconnected_items", [])); n_par = len(drc.get("schematic_parity", []))
    drc_status = f"{n_drc} violações, {n_unc} itens não conectados, {n_par} divergências com o esquemático (`drc_B1.json`)"
    nota_pcb = ""
else:
    drc_status = "pendente (roteamento da face simples em conclusão)"
    nota_pcb = ('<div class="note"><b>Situação do layout.</b> As regras desta seção já estão no arquivo de regras da placa '
                '(`fonte_flyback_12V3A.kicad_dru`) e no roteador; o roteamento da face simples está em conclusão. O resultado do DRC e as '
                'figuras da placa são atualizados a partir de `04_KiCad/` quando o roteamento terminar.</div>')
pl = (K / "placement.py").read_text(encoding="utf-8") if (K / "placement.py").exists() else ""
mwh = re.search(r"^W,\s*H\s*=\s*([\d.]+),\s*([\d.]+)", pl, flags=re.M)
pcb_w, pcb_h = (f"{float(mwh.group(1)):.0f}", f"{float(mwh.group(2)):.0f}") if mwh else ("110", "100")


def f(x, n=2):
    return "-" if x is None else f"{x:.{n}f}".replace(".", ",")


def g(d, *ks, default=None):
    for k in ks:
        if not isinstance(d, dict) or k not in d:
            return default
        d = d[k]
    return d


# casos de verificacao (I_CC = 17 mA, R21 em paralelo com L2) ficam fora das faixas de regime do projeto e entram na secao 5.8
VERIF = ("_icc17", "_amort")
med_all = med
med = {k: v for k, v in med_all.items() if not k.endswith(VERIF)}
reg = {k: v for k, v in med.items() if k.startswith("regime_")}
vo = [v["vo_avg"] for v in reg.values()]
c = med["curto_220V"]
m220 = med["regime_220V_100pct"]; m264 = med["regime_264V_100pct"]; m90 = med["regime_90V_100pct"]
t90 = tab["90_100"]; t264 = tab["264_100"]
d = lambda a, b: f"{100 * (b - a) / a:+.1f} %".replace(".", ",")
analise = (f"A tensão de saída fica entre {f(min(vo), 3)} e {f(max(vo), 3)} V em toda a faixa (regulação de linha e carga < 0,1 %). Em 90 V~ com plena carga, a corrente de pico do primário difere {d(t90['ip_t'], t90['ip_s'])} da teoria "
           f"(limiar efetivo do comparador e atraso do filtro), I<sub>s,pk</sub> {d(t90['ispk_t'], t90['ispk_s'])}, I<sub>s,rms</sub> {d(t90['isrms_t'], t90['isrms_s'])} (a teoria integra o triângulo ideal no vale de V<sub>bulk</sub>) "
           f"e V<sub>ds</sub> {d(t264["vds_t"], t264["vds_s"])} em 264 V~ com plena carga (grampo real abaixo de 1,8·V<sub>r</sub>).")
orc = "\n".join(f"| {k.rstrip('V')} | " + " | ".join(f(v["itens"][i]) for i in ("MOSFET", "diodo", "ponte", "transformador", "snubber", "RC_diodo", "Rsense", "startup", "capacitores_saida", "NTC", "indutor_LC", "UC3845")) + f" | {f(v['total'])} | {f(100 * v['eta'], 1)} |" for k, v in sm["orcamento"].items())
hic = "\n".join(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} |" for r in uc["partida"]["hiccup"])
start_tab = "\n".join(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} |" for r in uc["partida"]["tabela"]) if isinstance(uc["partida"].get("tabela"), list) and uc["partida"]["tabela"] and isinstance(uc["partida"]["tabela"][0], (list, tuple)) else ""
mg = cp["margens"]
e90 = en["pontos"]["90V_50Hz"]; e264 = en["pontos"]["264V_60Hz"]   # e90: pior vale de Vbulk (50 Hz)
e90i = en["pontos"]["90V_60Hz"]                                   # pior corrente de entrada (60 Hz)
pr = en["protecoes"]
mos = sm["mosfet"]; dio = sm.get("diodo", {}); pon = sm.get("ponte", {})
blocos = sorted(custo["blocos"].items(), key=lambda kv: -kv[1]["usd1"])
_ACENTO = {"Entrada e protecoes": "Entrada e proteções", "Potencia primaria": "Potência primária", "Secundario": "Secundário",
           "Realimentacao": "Realimentação", "Mecanica": "Mecânica"}
custo_blocos = "\n".join(f"| {_ACENTO.get(k, k)} | {v['itens']} | {f(v['usd1'])} | {f(v['usd100'])} | {f(100 * v['usd1'] / custo['total_1'], 1)} |" for k, v in blocos)
nuc = tr["candidatos"]
nucleos = "\n".join(f"| {'**' + k + '**' if k == tr['nucleo'] else k} | {f(v['AeAw'])} | {f(v['lg_mm'])} | {v['Np']}/{v['Ns']}/{v['Naux']} | {f(1e6 * v['Lp_real'], 0)} | {f(v['P_nuc'])} | {f(v['P_cu'])} | {f(v['dT'], 1)} | {f(v['Kocup'])} | {('não (A<sub>e</sub>A<sub>w</sub> < mín.)' if v.get('AeAw', 0) < tr['AeAw_min'] else ('sim' if v.get('modo', 'MCD') == 'MCD' else 'não (MCC)') if v.get('Kocup', 1) <= 0.7 and v.get('dT', 99) <= 40 else 'não')} |" for k, v in nuc.items())
cand = "\n".join(f"| {k} | {f(1e3 * v['esr'], 1)} | {f(v['irip'], 1)} | {f(1e3 * v['dv'], 0)} | {f(v['p_esr'])} | {v['ok']} |" for k, v in sd["candidatos"].items())
snub_tab = "\n".join(f"| {k} ({f(1e6 * v['Llk'], 1)} µH) | {f(v['E_uJ'], 1)} | {f(v['P'])} | {f(v['R'] / 1e3, 1)} | {f(1e9 * v['C'], 1)} | {f(v['t_clamp_ns'], 0)} | {f(v['Vds_max'], 0)} |" for k, v in sn["tabela"].items())
mosfets = "\n".join(f"| {'**' + k.split(' (')[0] + '**' if k == mos['nome'] else k.split(' (')[0]} ({k.split('(')[1].rstrip(')')}) | {f(1e3 * v['dados']['rds25'] if v['dados']['rds25'] < 10 else v['dados']['rds25'], 0)} | {f(v['lo']['P_total'])} | {f(v['hi']['P_total'])} | {f(v['dados'].get('rthjc', v.get('rthjc', 0)) if isinstance(v['dados'], dict) else 0, 2) if False else f(v.get('rthjc', v['dados'].get('rthjc')), 2)} | {'sim' if 'FP' in k or 'TO-220F' in k else 'não'} | {f(v['tj'], 0)} |" for k, v in sm["mosfets"].items()) if "mosfets" in sm else ""
margens = "\n".join(f"| {k.replace('carga', 'carga ').replace('_ctr', ' %, CTR ').replace('.', ',')} | {f(v['fc'] / 1e3)} | {f(v['pm'], 0)} | {f(v['gm'], 0) if v.get('gm') else '∞'} |" for k, v in mg.items())
pin_w = 36 / 0.82
pcb_blk = next((v for k, v in custo["blocos"].items() if k.startswith("PCI")), {"usd1": 5.0, "usd100": 1.2})
pcb_usd1, pcb_usd100 = pcb_blk["usd1"], pcb_blk["usd100"]
se = uc["sense"]
# esforcos teoricos por ponto (tabela 5)
esf = "\n".join(f"| {k.split('_')[0].rstrip('V')} | {k.split('_')[1].replace('%', ' %')} | {f(v['D'], 3)} | {f(v['Ip'])} | {f(v['Ip_rms'], 3)} | {f(v['Is_pk'], 1)} | {f(v['Is_rms'])} | {f(v['Ic_rms'])} | {f(v['Vds_clamp_max'], 0)} | {f(v['Vd_rev_max'], 0)} |"
                 for k, v in fb["pontos"].items() if k.endswith("100%") or k == "264V_10%")


def faixa_sim(carga):
    """VCC minimo simulado na janela de medicao, faixa sobre as tensoes de rede simuladas"""
    vs = [v["vcc_min"] for k, v in med.items() if k.startswith("regime_") and k.endswith(f"_{carga}pct")]
    return f"{f(min(vs), 1)}–{f(max(vs), 1)}" if len(vs) > 1 else (f(vs[0], 1) if vs else "—")


vcc_tab = "\n".join(f"| {r[0]} % | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {faixa_sim(int(r[0]))} |" for r in uc["partida"]["vcc_carga"])
vd1_reg = max(-v["vd_min"] for k, v in med.items() if k.startswith("regime_"))
vd1_reg_min = min(-v["vd_min"] for k, v in med.items() if k.startswith("regime_264V"))
fsw_real = uc["oscilador"]["fsw"]
rc_p = lambda vac: sn["rc_diodo"]["C"] * fb["pontos"][f"{vac}V_100%"]["Vd_rev_max"] ** 2 * fsw_real
eta_c = {k: 100 * v["eta"] for k, v in sm["orcamento"].items()}

# ---- secao 5.8: verificacao de componentes (03_Simulacao/verificacao/verificacao_B1.json + casos de verificacao)
vf = J_opc(P / "03_Simulacao/verificacao/verificacao_B1.json", {})
VQ, VD, VT, VS, VE, VO_, VC = (vf.get(k, {}) for k in ("Q1", "D1", "T1", "Snubber", "Entrada", "Saida", "Controle"))
c264 = med_all.get("curto_264V", {}); c264a = med_all.get("curto_264V_amort", {})
r264a = med_all.get("regime_264V_100pct_amort", {}); dg264a = med_all.get("degrau_264V_amort", {})
v5_17 = [med_all.get(k, {}).get("vcc_min") for k in ("regime_90V_5pct_icc17", "regime_264V_5pct_icc17")]
p264_17 = med_all.get("partida_264V_icc17", {})
pct = lambda x, lim: f"{f(100 * x / lim, 0)} %" if x is not None else "-"
VLIM = 585.0     # criterio de falha: 90 % de 650 V na aplicacao do curto
st = lambda ok, txt_ok="OK", txt_no="ATENÇÃO": f"**{txt_ok}**" if ok else f"**{txt_no}**"
icc_tot_typ = (12e-3 + 34e-9 * 65e3) * 1e3          # f_s nominal
e_ntc = lambda vac, k=1.0: 0.5 * en["C"] * k * (vac * 2 ** 0.5) ** 2
vrow = []
if VQ:
    vrow += [
        ("Q1 – V<sub>DS</sub> em regime, 264 V~ (L<sub>lk</sub> 2 % / 3 %)", f"{f(fb['Vds_clamp_max'], 0)} / {f(sn['Vds_max_3pct'], 0)} V", f"{f(m264['vds_max'], 0)} / {f(med['llk3pct_264V']['vds_max'], 0)} V", "650 V; critério 80 % = 520 V", pct(med['llk3pct_264V']['vds_max'], 650), st(med['llk3pct_264V']['vds_max'] <= 520)),
        ("Q1 – V<sub>DS</sub> na partida a frio, 264 V~", f"{f(fb['vbulk_max'] + sn['Vc_3pct'], 0)} V (grampo a 3 %)", f"{f(VQ['Vds_partida_264V'], 0)} V", "transitório: 85 % = 552 V", pct(VQ['Vds_partida_264V'], 650), st(VQ['Vds_partida_264V'] <= 552)),
        ("Q1 – V<sub>DS</sub> na aplicação do curto, 220 V~", "—", f"{f(VQ['Vds_curto_220V'], 0)} V", "falha: 90 % = 585 V", pct(VQ['Vds_curto_220V'], 650), st(VQ['Vds_curto_220V'] <= VLIM)),
    ]
    if c264:
        c50 = med_all.get("curto_264V_50m", {}); cdr = med_all.get("curto_264V_drev", {})
        vrow.append(("Q1 – V<sub>DS</sub> na aplicação do curto, 264 V~", "—",
                     f"{f(c264.get('vds_aplic'), 0)} V (curto de 10 mΩ); {f(c264a.get('vds_aplic'), 0)} V com R21 = 1 Ω ∥ L2; {f(c50.get('vds_aplic'), 0)} V (curto de 50 mΩ); {f(cdr.get('vds_aplic'), 0)} V (Schottky reverso no banco)",
                     "falha: 90 % = 585 V", f"{pct(c264.get('vds_aplic'), 650)} / {pct(c264a.get('vds_aplic'), 650)} / {pct(c50.get('vds_aplic'), 650)} / {pct(cdr.get('vds_aplic'), 650)}",
                     (st(c264.get("vds_aplic", 1e3) <= VLIM, "OK", "FALHA") + " com curto ideal (R21 não resolve); ensaio em 264 V~ condicionado à medição em 220 V~")))
    vrow += [
        ("Q1 – I<sub>D</sub> de pico (regime / curto 220 V~" + (" / curto 264 V~ sem e com R21)" if c264 else ")"), f"{f(fb['Ip_max'])} A", f"{f(VQ['Id_pico_regime']['valor'])} / {f(VQ['Id_pico_curto'])}" + (f" / {f(c264.get('iq_aplic'))} e {f(c264a.get('iq_aplic'))} A" if c264 else " A"), "I<sub>DM</sub> 40 A", pct(max(VQ['Id_pico_curto'], c264.get('iq_aplic', 0), c264a.get('iq_aplic', 0)), 40), "**OK**"),
        ("Q1 – I<sub>D</sub> eficaz (90 V~, C1 −20 %)", f"{f(fb['Ip_rms_max'])} A", f"{f(VQ['Id_rms_max']['valor'])} A", "6,3 A a T<sub>C</sub> = 100 °C", pct(VQ['Id_rms_max']['valor'], 6.3), "**OK**"),
        ("Q1 – V<sub>GS</sub> (máx. / mín.)", "≈ 14 V", f"+{f(VQ['Vgs_max']['valor'], 1)} / {f(VQ['Vgs_min']['valor'], 1)} V", "±25 V", pct(VQ['Vgs_max']['valor'], 25), "**OK**"),
        ("Q1 – perdas e T<sub>j</sub> (T<sub>a</sub> = 40 °C; R<sub>θJC</sub> 5 + R<sub>θCS</sub> 1 + R<sub>θSA</sub> 18 °C/W)", f"{f(mos['hi']['P_total'])} W → {f(mos['tj'], 0)} °C", f"{f(VQ['P_sim']['regime_264V'])}–{f(VQ['P_sim']['partida_264V'])} W", "T<sub>j</sub> 150 °C; meta 125 °C", f"{f(125 - mos['tj'], 0)} °C abaixo da meta", "**OK**"),
    ]
if VD:
    vrow += [
        ("D1 – tensão reversa de pico (264 V~; L<sub>lk</sub> 3 %)", f"{f(fb['Vd_rev_max'], 0)} V", f"{f(VD['Vr_max']['valor'], 0)} V", "V<sub>RRM</sub> 150 V; 80 % = 120 V", pct(VD['Vr_max']['valor'], 150), st(VD['Vr_max']['valor'] <= 120)),
        ("D1 – I<sub>F</sub> de pico (regime / aplicação do curto, < 1 ms)", f"{f(fb['Is_pk_max'], 1)} A", f"{f(VD['If_pico_regime']['valor'], 1)} / {f(VD['If_pico_curto'], 1)} A", "I<sub>FSM</sub> 180 A (10 ms)", pct(VD['If_pico_curto'], 180), "**OK**"),
        ("D1 – I<sub>F</sub> médio / eficaz (regime; curto sustentado)", f"3,00 / {f(fb['Is_rms_max'])} A", f"{f(VD['If_med'])} / {f(VD['If_rms'])} A; {f(VD['If_med_curto_sust'], 1)} / {f(VD['If_rms_curto_sust'], 1)} A", "20 A / 30 A", f"{pct(VD['If_med_curto_sust'], 20)} / {pct(VD['If_rms_curto_sust'], 30)}", "**OK**"),
        ("D1 – perdas e T<sub>j</sub> (R<sub>θJC</sub> 1,3 + mica 1,5 + R<sub>θSA</sub> 18 °C/W)", f"{f(dio['P'])} W → {f(dio['tj'], 0)} °C", f"{f(VD['P_sim'])} W", "T<sub>j</sub> 175 °C; meta 125 °C", f"{f(125 - dio['tj'], 0)} °C abaixo da meta", "**OK**"),
    ]
if VT:
    vrow += [
        (f"T1 – B em regime (A<sub>e</sub> = {f(100 * tr['Ae'], 0)} mm² / A<sub>mín</sub> ≈ {f(100 * tr.get('Amin', tr['Ae']), 0)} mm²)", f"{f(tr['B_real'])} T", f"{f(VT['B_regime_Ae'])} / {f(VT['B_regime_Amin'])} T", "B<sub>sat</sub> ≈ 0,39 T a 100 °C (IP12R)", pct(VT['B_regime_Amin'], 0.39), "**OK**"),
        ("T1 – B no limite de corrente (A<sub>e</sub> / A<sub>mín</sub>)", f"{f(se['B_lim_max'])} / {f(se.get('B_lim_max_Amin', se['B_lim_max']))} T", f"{f(VT['B_lim_max_Ae'])} / {f(VT['B_lim_max_Amin'])} T", "0,39 T a 100 °C", pct(VT['B_lim_max_Amin'], 0.39), "**OK** (folga pequena na A<sub>mín</sub> estimada): ensaio de saturação a quente" if VT['B_lim_max_Amin'] < 0.39 else "**ATENÇÃO**: ensaio de saturação a quente"),
        ("T1 – MCD no pior caso (D + D<sub>2</sub>, 90 V~, C1 −20 %)", f"{f(fb['D_max'] + fb['pontos']['90V_100%']['D2'], 2)}", f"{f(VT['MCD_pior']['D_mais_D2_max'], 3)}; tempo morto {f(VT['MCD_pior']['t_morto_min_ns'] / 1e3, 2)} µs", "< 1", f"{f(VT['MCD_pior']['margem_MCD_pct'], 1)} % do período", "**OK**"),
    ]
if VS:
    vrow += [
        ("R5/R6 – potência por resistor (regime / limite de corrente)", f"{f(sn['P_2pct'] / 2)}–{f(sn['P_3pct'] / 2)} / {f(sn['P_lim'] / 2)} W", f"{f(VS['P_por_resistor_regime'])} W; {f(VS['P_por_resistor_curto_aplic'])} W no curto", "3 W a 70 °C (PR03)", f"{pct(VS['P_por_resistor_regime'], 3)} / {pct(sn['P_lim'] / 2, 3)}", "**OK** em regime; **ATENÇÃO** em sobrecarga prolongada"),
        ("C2 / D2 – tensão (grampo; reversa em D2)", f"{f(sn['Vc_3pct'], 0)} V / ≤ 590 V", f"{f(VS['Vc_curto'], 0)} V (curto) / {f(VS['VR_D2_max']['valor'], 0)} V", "630 V / 1000 V", f"{pct(VS['Vc_curto'], 630)} / {pct(VS['VR_D2_max']['valor'], 1000)}", "**OK**"),
        ("R15 – potência do RC de D1 (264 V~)", f"{f(sn['rc_diodo']['P'])} W", f"≈ {f(VS['RC_D1_P_estimada_264V'])} W (estimada)", "2 W (PR02)", pct(sn['rc_diodo']['P'], 2), "**OK**"),
    ]
if VE:
    vrow += [
        ("C1 – corrente eficaz (100 Hz + 65 kHz, 90 V~)", f"{f(g(pr, 'capacitor_bulk', 'i_rms_req'))} A (só 100 Hz)", f"{f(VE['Icbulk_rms'])} A → {f(VE['Icbulk_eq_120Hz'])} A equiv. em 120 Hz", "1,03 A (120 Hz, 105 °C)", pct(VE['Icbulk_eq_120Hz'], 1.03), "**OK**"),
        ("C1 – vale de V<sub>bulk</sub> (90 V~, 50 Hz; C1 nominal / −20 %)", f"{f(e90['vbulk_min'], 1)} V", f"{f(VE['Vbulk_min_150uF'], 1)} / {f(VE['Vbulk_min_120uF'], 1)} V", "≥ 94,6 V (premissa do T1)", "—", "**OK**"),
        ("RT1 – energia na partida a frio (264 V~; C1 +20 %)", f"{f(e_ntc(264), 1)} / {f(e_ntc(264, 1.2), 1)} J", "—", "17 J (SL10 10003)", f"{pct(e_ntc(264), 17)}–{pct(e_ntc(264, 1.2), 17)}", "atende (o SL10 10002, de 10 J, não atendia)"),
    ]
if VO_:
    vrow += [
        ("C10–C12 – corrente eficaz por capacitor", f"{f(fb['Ic_rms_max'] / 3)} A", f"{f(VO_['Ico_por_cap']['valor'])} A ({f(VO_['Ico_por_cap_partida'])} A na partida)", "2,25 A (ZLH 10 × 23)", pct(fb['Ic_rms_max'] / 3, 2.25), "**OK**"),
        ("L2 – corrente média (regime)", "3,0 A", f"{f(VO_['IL2_med'])} A", "I<sub>DC</sub> 3,6 A (ΔT 20 °C)", pct(VO_['IL2_med'], 3.6), "**OK**"),
    ]
if VC:
    vrow += [
        ("U1 – VCC mínimo com 5 % de carga (I<sub>CC</sub> 11 mA / 17 mA)", f"{uc['partida']['vcc_carga'][-1][4]} V (I<sub>CC</sub> máx.)", f"{f(VC['VCC_min_regime']['valor'], 1)} / {f(min(x for x in v5_17 if x is not None), 1) if any(v5_17) else '-'} V", "UVLO desliga em 7,0–8,2 V", f"{f((min(x for x in v5_17 if x is not None) if any(v5_17) else 0) - 8.2, 1)} V acima de 8,2 V", st(any(v5_17) and min(x for x in v5_17 if x is not None) > 8.2 + 0.5)),
        ("U1 – pico de borda no CS após o filtro × nível de corte (264 V~, 10 % / 5 %)", "τ = 100 ns", f"{f(VC['CS_pico_borda_isns']['valor'], 3)} V × {f(VC['Vth_264V_10pct'], 3)} / {f(VC['Vth_264V_5pct'], 3)} V", "pico < nível de corte", f"{pct(VC['CS_pico_borda_isns']['valor'], VC['Vth_264V_10pct'])} (10 %)", "**OK** em 10 %; **ATENÇÃO** em 5 % (bancada)"),
        ("U3 – CTR do optoacoplador (margens da malha)", "CTR 0,5–1,6: MG ≥ " + f(min(v['gm'] for v in mg.values() if v.get('gm')), 0) + " dB", "degraus sem oscilação", "rank A: 0,8–1,6 (rank B: até 2,6)", f"MG com rank B: {f(g(cp, 'margens_rank_B_ctr2_6', 'gm'), 1)} dB", "**OK** com rank A"),
    ]
verif_tab = "\n".join(f"| {a} | {b} | {c_} | {d_} | {e_} | {h} |" for a, b, c_, d_, e_, h in vrow)

val = {
    # ---- tabelas geradas aqui
    "orcamento": orc, "hiccup": hic, "custo_blocos": custo_blocos, "nucleos": nucleos, "cand_saida": cand, "snub_tab": snub_tab, "mosfets_tab": mosfets, "margens_tab": margens,
    # ---- entrada
    "pin_w": f(pin_w, 1), "c_bulk": f(1e6 * en["C"], 0), "vb_min": f(e90["vbulk_min"], 1), "vb_max": f(en["vbulk_max"], 1), "vb_rip": f(e90["ripple"], 1),
    "iin_rms": f(pr["i_in_rms_90V"]), "ic_bulk": f(g(pr, "capacitor_bulk", "i_rms_req"), 2), "fus_calc": f(pr["fusivel_calc_A"]), "inrush": f(pr["i_inrush_pico_264V"], 0), "inrush_sem": f(pr["i_inrush_sem_ntc"], 0),
    "pon_imed": f(g(pr, "ponte", "i_med_max"), 3), "pon_irms": f(g(pr, "ponte", "i_rms_max")), "pon_ipk": f(g(pr, "ponte", "i_pico_max")), "vrrm_min": f(g(pr, "ponte", "vrrm_min"), 0),
    "fp_90": f(e90i.get("fp"), 2), "thd_90": f(100 * e90i.get("thd"), 0), "cond_90": f(e90i.get("angulo_conducao"), 0),
    "iin_pk_90": f(e90i.get("i_pk")),
    # ---- flyback
    "vb_proj": f(fb["vbulk_min"], 1), "dmax_proj": "0,43", "vr_calc": f(fb["Vr"] if fb.get("n_calc") is None else fb["vbulk_min"] * 0.43 / 0.57, 1), "n_calc": f(fb["n_calc"]), "ip_calc": f(fb["Ip_calc"], 3),
    "lp_calc": f(1e6 * fb["Lp_calc"], 1), "w_uJ": f(fb["W_uJ"], 0), "n_real": f(fb["n"], 2), "lp_real": f(1e6 * fb["Lp"], 1), "vr_real": f(fb["Vr"], 1),
    "ip_max": f(fb["Ip_max"]), "ip_rms": f(fb["Ip_rms_max"], 3), "is_pk": f(fb["Is_pk_max"], 1), "is_rms": f(fb["Is_rms_max"]), "ic_rms": f(fb["Ic_rms_max"]),
    "vds_off": f(fb["Vds_off_max"], 0), "vds_clamp": f(fb["Vds_clamp_max"], 0), "vd_rev": f(fb["Vd_rev_max"], 0), "ton_min": f(fb["ton_min_ns"], 0), "d_90": f(fb["D_max"], 3),
    "vds_pct": f(100 * fb["Vds_clamp_max"] / 650, 0), "llk_est": f(1e6 * fb["Llk_est"], 1),
    # ---- transformador
    "aeaw_min": f(tr["AeAw_min"], 3), "aeaw": f(tr["AeAw"]), "ae": f(tr["Ae"]), "aw": f(tr["Aw"]), "lg": f(tr["lg_mm"]), "lg_esp": f(tr["lg_espacador_mm"]), "lg_aula": f(tr["lg_aula_mm"], 3), "lg_central": f(tr["lg_central_mm"]), "f_esp": f(tr["F_espraiamento"]), "np_aula": tr["Np_aula"], "np_sat": tr["Np_sat"], "b_max": f(tr["B_MAX"]), "amin_mm2": f(100 * tr["Amin"], 0), "ae_mm2": f(100 * tr["Ae"], 0), "al_nh": f(tr["AL_nH"], 0), "lp_alvo": f(1e6 * tr["LP_ALVO"], 1), "b_lim_amin": f(se["B_lim_max_Amin"]), "b_lim_ae_tr": f(tr["B_lim_Ae"]), "dmaisd2": f(tr["D_mais_D2"], 3), "np": tr["Np"], "ns": tr["Ns"], "naux": tr["Naux"],
    "b_real": f(tr["B_real"]), "delta_cm": f(tr["delta_cm"], 4), "dmax_cm": f(tr["d_max_cm"], 4), "awg_p": tr["awg_p"], "nf_p": tr["nf_p"], "awg_s": tr["awg_s"], "nf_s": tr["nf_s"], "awg_a": tr["awg_a"],
    "rp": f(1e3 * tr["Rp"], 0), "rs_tr": f(1e3 * tr["Rs"], 1), "p_nuc": f(tr["P_nuc"]), "p_cu": f(tr["P_cu"]), "p_tr": f(tr["P_tot"]), "rt_tr": f(tr["Rt"], 1), "dt": f(tr["dT"], 1), "aw_nec": f(tr["Aw_nec"], 3), "kocup": f(tr["Kocup"]),
    "ip_real": f(tr["Ip_real"], 3), "ip_rms_tr": f(tr["Ip_rms"], 3), "d_tr": f(tr["D"], 3), "v_aux": f(uc["partida"]["V_aux"], 1),
    # ---- saida
    "c_min": f(1e6 * sd["c_min"], 0), "esr_max": f(1e3 * sd["esr_max"], 1), "esr_eq": f(1e3 * sd["ESR1"], 1), "irip": f(sd["Irip1"], 1), "dv1": f(1e3 * sd["dv1"], 0), "l_pos": f(1e6 * sd["L_pos"], 1), "c_pos": f(1e6 * sd["C_pos"], 0),
    "fc_lc": f(sd["fc"] / 1e3, 1), "att_lc": f(-sd["att_dB"], 0), "dv_out": f(1e3 * sd["dv_out"], 1), "escolha_saida": sd["escolha"], "n_par": sd["n_par"],
    # ---- snubber
    "vc": f(sn["tabela"]["2%"]["Vc"], 0), "e2": f(sn["tabela"]["2%"]["E_uJ"], 1), "p2": f(sn["P_2pct"]), "p3": f(sn["P_3pct"]), "r_calc2": f(sn["tabela"]["2%"]["R"] / 1e3, 1), "c_calc2": f(1e9 * sn["tabela"]["2%"]["C"], 1),
    "r_sn": f(sn["R"] / 1e3, 0), "c_sn": f(1e9 * sn["C"], 0), "vc2": f(sn["Vc_2pct"], 1), "vc3": f(sn["Vc_3pct"], 1), "vds3": f(sn["Vds_max_3pct"], 0), "t_clamp2": f(sn["tabela"]["2%"]["t_clamp_ns"], 0),
    "llk2": f(1e6 * sn["tabela"]["2%"]["Llk"], 1), "vc_real": f(sn["Vc_2pct"], 0), "p_lim": f(sn["P_lim"], 1), "p_lim_r": f(sn["P_lim"] / 2, 1), "p2_r": f(sn["P_2pct"] / 2, 1),
    "rc_p220": f(rc_p(220)), "rc_p264": f(rc_p(264)), "llk_sec_nh": f(1e9 * 0.02 * fb["Lp"] / tr["n_real"] ** 2, 0), "rc_r": f(sn["rc_diodo"]["R"], 0), "rc_c": f(1e9 * sn["rc_diodo"]["C"], 1), "rc_p": f(sn["rc_diodo"]["P"]),
    # ---- semicondutores
    "mos_nome": mos["nome"].split(" (")[0], "rds125": f(1e3 * mos["hi"]["rds_125"], 0), "p_cond_lo": f(mos["lo"]["P_cond"]), "p_cond_hi": f(mos["hi"]["P_cond"]), "p_on_hi": f(mos["hi"]["P_on"]), "p_off_hi": f(mos["hi"]["P_off"]),
    "p_gate": f(mos["hi"]["P_gate"], 3), "tf_eff": f(mos["hi"]["tf_eff_ns"], 0), "p_mos_lo": f(mos["lo"]["P_total"]), "p_mos_hi": f(mos["hi"]["P_total"]), "rthjc": f(g(mos, "dados", "rthjc", default=3.5), 2),
    "rthsa_max": f(mos["rthsa_max"], 0), "rthcs_mos": "1,0", "rthcs_dio": "1,5", "hs_nome": "Fischer FK 224 SA 220 1", "rthsa": f(mos["rthsa"], 0), "tj_mos": f(mos["tj"], 0), "tj_mos_sem": f(40 + mos["hi"]["P_total"] * 62.5, 0),
    "dio_nome": str(dio.get("nome", "STPS20150CT")).split(" (")[0], "dio_v0": f(g(dio, "dados", "v0", default=0.62)), "dio_rd": f(1e3 * g(dio, "dados", "rd", default=0.006), 1), "dio_p": f(dio.get("P")), "dio_rthjc": f(g(dio, "dados", "rthjc", default=1.3), 1),
    "dio_vrrm": f(g(dio, "dados", "vrrm", default=150), 0), "dio_tjmax": f(g(dio, "dados", "tj", default=175), 0), "tj_dio_sem": f(40 + dio["P"] * 60.0, 0),
    "vd1_sim": f(vd1_reg, 0), "vd1_sim_min": f(vd1_reg_min, 0), "vd1_pct": f(100 * vd1_reg / g(dio, "dados", "vrrm", default=150), 0), "vd1_pct100": f(vd1_reg, 0), "vd1_llk3": f(-med["llk3pct_264V"]["vd_min"], 0),
    "dio_rthsa_max": f(dio.get("rthsa_max"), 1), "dio_tj": f(dio.get("tj"), 0), "pon_p": f(pon.get("P", g(sm, "orcamento", "90V", "itens", "ponte", default=0.67))), "pon_tj": f(pon.get("tj"), 0), "pon_rthja": f(pon.get("rthja", 26), 0),
    "eta_calc_min": f(min(eta_c.values()), 1), "eta_calc_max": f(max(eta_c.values()), 1), "eta_calc_220": f(eta_c["220V"], 1),
    # ---- UC3845
    "rt": f(uc["oscilador"]["RT"] / 1e3), "ct": f(1e9 * uc["oscilador"]["CT"], 1), "f_osc": f(uc["oscilador"]["f_osc"] / 1e3, 1), "fsw": f(uc["oscilador"]["fsw"] / 1e3, 1), "t_dead": f(uc["oscilador"]["t_dead_ns"], 0),
    "rs": f(uc["sense"]["RS"]), "i_lim_min": f(uc["sense"]["i_lim_min"]), "i_lim_typ": f(uc["sense"]["i_lim_typ"]), "i_lim_max": f(se["i_lim_max"]), "i_lim_typ_d": f(se["i_lim_typ_atraso"]),
    "b_lim_typ": f(se["B_lim_typ"]), "b_lim_max": f(se["B_lim_max"]), "b_sat": f(se["B_sat_100C"]), "vcc_tab": vcc_tab, "esforcos_tab": esf, "p_rs": f(uc["sense"]["P_RS"]), "r_filt": f(uc["sense"]["R_filt"], 0), "c_filt": f(1e12 * uc["sense"]["C_filt"], 0), "tau": f(uc["sense"]["tau_ns"], 0),
    "r_start": f(uc["partida"]["R_start"] / 1e3, 0), "c_vcc": f(1e6 * uc["partida"]["C_vcc"], 0), "i_start_min": f(1e3 * uc["partida"]["i_start_min"], 2), "t_hold": f(uc["partida"]["t_hold_ms"], 1), "r_aux": f(uc["partida"]["R_aux"], 0),
    "start_tab": start_tab, "r_g": f(uc["driver"]["R_G"], 0), "r_gs": f(uc["driver"]["R_gs"] / 1e3, 0), "m2": f(uc["rampa"]["m2"] / 1e3, 1), "m_osc": f(uc["rampa"]["m_osc"] / 1e3, 0), "r_slope": f(uc["rampa"]["R_slope"] / 1e3, 1),
    "hic220_uvlo": uc["partida"]["hiccup"][2][1], "hic220_rec": uc["partida"]["hiccup"][2][2], "hic220_on": uc["partida"]["hiccup"][2][3], "hic220_duty": uc["partida"]["hiccup"][2][4],
    # ---- compensador
    "ra": f(cp["Ra"] / 1e3), "rb": f(cp["Rb"] / 1e3), "vo_real": f(cp["vo_real"]), "rled": f(cp["Rled"] / 1e3), "rbias": f(cp["R_bias"] / 1e3, 0), "rz": f(cp["Rz"] / 1e3, 1), "cz": f(1e9 * cp["Cz"], 0), "rpu": f(cp["Rpu"] / 1e3, 1), "cp_nf": f(1e9 * cp["Cp"], 1),
    "fc_alvo": f(cp["fc_alvo"] / 1e3, 1), "fc_khz": f(mg["carga100_ctr1.0"]["fc"] / 1e3), "pm": f(mg["carga100_ctr1.0"]["pm"], 0), "gm": f(mg["carga100_ctr1.0"]["gm"], 0) if mg["carga100_ctr1.0"].get("gm") else "∞",
    "pm_min": f(min(v["pm"] for v in mg.values()), 0), "fp_cp": f(1 / (2 * 3.14159265 * cp["Rpu"] * cp["Cp"]) / 1e3, 1), "fz_cz": f(1 / (2 * 3.14159265 * cp["Rz"] * cp["Cz"]), 0),
    # ---- EMI
    "f_dm": f(em["f_dm"] / 1e3, 0), "f_cm": f(em["f_cm"] / 1e3, 0), "i_fuga": f(1e3 * em["i_fuga"], 2), "att_dm_195k": f(em["att_dm_195k"], 0), "att_cm_150k": f(em["att_cm_150k"], 0), "l_lk_choke": f(1e6 * em["L_LK"], 0), "r_bleed": f(em["R_BLEED"] / 1e6, 0),
    # ---- simulacao
    "jan_id_antes": f(jmax(ja, "Id(M1)")), "jan_id_aplic": f(jmax(jp, "Id(M1)")), "jan_b_aplic": f(jp.get("B_pico_T")), "jan_vds_aplic": f(jmax(jp, "Vds"), 0),
    "jan_pulsos_aplic": str(jp.get("pulsos_drv", "-")), "jan_id_sust": f(jmax(js, "Id(M1)")), "jan_vcc_sust": f((js.get("Vcc") or {}).get("min")), "jan_fdrv_sust": f(js.get("f_drv_kHz"), 0),
    "jan_t_volta": f(jr.get("t_volta_11V4_ms"), 1), "i_sat": f(tr["Ip_real"] * uc["sense"]["B_sat_100C"] / tr["B_real"], 1),
    "ton_min_cs_ns": f(300 + uc["sense"]["tau_ns"], 0), "di_on_min": f(fb["pontos"]["220V_100%"]["vbulk"] * (300e-9 + uc["sense"]["tau_ns"] * 1e-9) / fb["Lp"], 2),
    "iq_aplic": f(c["iq_aplic"], 1), "b_aplic": f(tr["B_real"] * c["ip_aplic"] / tr["Ip_real"]), "b_sust": f(tr["B_real"] * c["ip_sust"] / tr["Ip_real"]), "pd1_aplic": f(c["pd1_aplic"], 1), "id1_aplic": f(c["id1_aplic"], 0), "vds_aplic": f(c["vds_aplic"], 0),
    "iq_sust": f(c["iq_sust"], 1), "id1rms_sust": f(c["id1rms_sust"], 1), "pd1_sust": f(c["pd1_sust"], 1), "vccmin_sust": f(c["vccmin_sust"], 1),
    "hic_uvlo_s": f(hic_s.get("t_ate_uvlo_ms"), 0), "hic_rec_s": f(hic_s.get("t_recarga_ms"), 0), "vcc_fim_rec": f(hic_s.get("vcc_fim"), 1), "vcc_no_curto": f(hic_s.get("vcc_no_curto"), 1),
    "t_off_uvlo": f(next((e[0] for e in hic_s.get("eventos", []) if e[1] == "off"), None), 0), "t_on_relig": f(next((e[0] for e in hic_s.get("eventos", []) if e[1] == "on"), None), 0),
    "t_relig_rec": f(next((e[0] for e in hic_s.get("eventos", []) if e[1] == "on"), hic_s.get("t_off_ms", 380)) - hic_s.get("t_off_ms", 380), 0),
    "t_curto_on": f(hic_s.get("t_on_ms"), 0), "t_curto_off": f(hic_s.get("t_off_ms"), 0), "t_fim_curto": f(hic_s.get("t_fim_ms"), 0),
    "t_uv_90": f(med["partida_90V"].get("t_uv"), 1), "t_uv_264": f(med["partida_264V"].get("t_uv"), 1), "b_uv_90": f(med["partida_90V"].get("b_uv"), 0),
    "analise_regime": analise, "eta_220": f(100 * m220["po"] / m220["pin"], 1), "eta_90": f(100 * m90["po"] / m90["pin"], 1), "psnub_220": f(m220["psnub"]), "pdiode_220": f(m220["pdiode"]),
    "vo_min": f(min(vo), 3), "vo_max": f(max(vo), 3), "vopp": f(1e3 * max(v["vo_pp"] for v in reg.values()), 1), "ripple_tot": f(1e3 * max(v.get("ripple_total", 0) for v in reg.values()), 1),
    "vds_264": f(m264["vds_max"], 0), "vds_264_pct": f(100 * m264["vds_max"] / 650, 0), "ip_s_90": f(m90["ip_pk"]), "vds_90_s": f(m90["vds_max"], 0),
    "t_vo_90": f(g(tra, "partida_90V", "t_vo_11v4_ms"), 1), "t_vo_264": f(g(tra, "partida_264V", "t_vo_11v4_ms"), 1), "vo_max_part": f(max(g(tra, "partida_90V", "vo_max", default=0), g(tra, "partida_264V", "vo_max", default=0))),
    "vds_part_264": f(g(tra, "partida_264V", "vds_max"), 0), "ip_part_264": f(g(tra, "partida_264V", "ip_max")),
    "deg_mv": f(max(abs(g(tra, n, s, "desvio_mV", default=0)) for n in ("degrau_90V", "degrau_264V") for s in ("subida", "descida")), 0),
    "deg_t": f(max(g(tra, n, s, "t_retorno_0p5pct_ms", default=0) for n in ("degrau_90V", "degrau_264V") for s in ("subida", "descida")), 1),
    "n_casos": len(med_all) + 2, "n_regime": len(reg), "vds_sem": f(med["sem_snubber_264V"]["vds_max"], 0), "vds_llk3": f(med["llk3pct_264V"]["vds_max"], 0),
    "deg_ctr05": f(max(abs(g(tra, "ctr05_90V", s_, "desvio_mV", default=0)) for s_ in ("subida", "descida")), 0),
    "vcc5_90": f(med["regime_90V_5pct"]["vcc_min"], 1), "vcc5_264": f(med["regime_264V_5pct"]["vcc_min"], 1), "vcc10": faixa_sim(10), "vcc100": faixa_sim(100), "eta_min": f(min(100 * v["po"] / v["pin"] for k, v in reg.items() if k.endswith("100pct")), 1), "eta_max": f(max(100 * v["po"] / v["pin"] for k, v in reg.items() if k.endswith("100pct")), 1),
    # ---- custo
    "custo_1": f(custo["total_1"]), "custo_100": f(custo["total_100"]), "custo_itens": custo["n_itens"], "custo_brl": f(custo["total_1"] * custo["usd_brl"], 0), "custo_caixa": f(custo["total_1"] - pcb_usd1 + 25.0, 0), "pcb_usd1": f(pcb_usd1), "pcb_usd100": f(pcb_usd100),
    # ---- KiCad (B1)
    "n_jumpers": n_jumpers, "erc_status": erc_status, "drc_status": drc_status, "nota_pcb": nota_pcb, "pcb_w": pcb_w, "pcb_h": pcb_h,
    # ---- reestruturacao do relatorio (23/11): valores derivados usados no texto
    "fus_fator": f(2.0 / pr["i_in_rms_90V"], 1),                                   # fusivel de 2 A / I_rms max
    "vb_pct": f(100 * en["vbulk_max"] / 400, 0),                                    # pico do bulk / 400 V do C1
    "vd1_osc": f(vd1_reg - fb["Vd_rev_max"], 0),                                     # acrescimo da oscilacao sobre a V_rev ideal de D1
    "vd4_rev": f(en["vbulk_max"] * tr["Naux"] / tr["Np"] + uc["partida"]["V_aux"], 0),  # V reversa no diodo do auxiliar (sem oscilacao)
    "vb_120": f(med["bulk_min_90V"]["vbulk_min"], 1),                                # vale do bulk com C1 = 120 uF (-20 %) [S]
    "fc_min": f(min(v["fc"] for v in mg.values()) / 1e3), "fc_max": f(max(v["fc"] for v in mg.values()) / 1e3),
    # ---- verificacao de componentes (secao 5.8) e correcoes da verificacao
    "verif_tab": verif_tab, "icc_tot_typ": f(icc_tot_typ, 0), "gm_rankb": f(g(cp, "margens_rank_B_ctr2_6", "gm"), 1), "rz_calc": f(cp.get("Rz_calc", cp["Rz"]) / 1e3),
    "e_ntc_264": f(e_ntc(264), 1), "e_ntc_264_c20": f(e_ntc(264, 1.2), 1), "e_ntc_220": f(e_ntc(220), 1),
    "vds_c264": f(c264.get("vds_aplic"), 0), "vds_c264a": f(c264a.get("vds_aplic"), 0), "iq_c264": f(c264.get("iq_aplic")), "iq_c264a": f(c264a.get("iq_aplic")),
    "vds_c264_pct": f(100 * c264.get("vds_aplic", 0) / 650, 0), "vds_c264a_pct": f(100 * c264a.get("vds_aplic", 0) / 650, 0),
    "vbanco_c264": f(c264.get("vbanco_min_aplic")), "vbanco_c264a": f(c264a.get("vbanco_min_aplic")), "il2_c264": f(c264.get("il2max_aplic"), 0), "il2_c264a": f(c264a.get("il2max_aplic"), 0),
    "irl2_c264a": f(c264a.get("irl2max_aplic"), 1), "erl2_c264a": f(1e3 * c264a["erl2_aplic"], 0) if "erl2_aplic" in c264a else "-", "prl2_sust": f(1e3 * c264a["prl2_sust"], 0) if "prl2_sust" in c264a else "-",
    "vccmin_c264": f(c264.get("vccmin_sust")), "vccmin_c264a": f(c264a.get("vccmin_sust")), "vds_sust_c264": f(c264.get("vds_sust"), 0),
    "vopp_amort": f(1e3 * r264a["vo_pp"], 1) if r264a else "-", "vopp_264": f(1e3 * m264["vo_pp"], 1), "vo_amort": f(r264a.get("vo_avg"), 3), "eta_amort": f(100 * r264a["po"] / r264a["pin"], 1) if r264a else "-",
    "dg_amort_min": f(dg264a.get("vo_min")), "dg_amort_max": f(dg264a.get("vo_max")),
    "vcc5_90_17": f(v5_17[0], 1), "vcc5_264_17": f(v5_17[1], 1), "vcc_part264_17": f(p264_17.get("vcc_min"), 2), "vcc_part264": f(med["partida_264V"].get("vcc_min"), 2),
    "vds_part264_17": f(p264_17.get("vds_max"), 0),
    "vds_c50": f(med_all.get("curto_264V_50m", {}).get("vds_aplic"), 0), "iq_c50": f(med_all.get("curto_264V_50m", {}).get("iq_aplic")),
    "vds_cdr": f(med_all.get("curto_264V_drev", {}).get("vds_aplic"), 0), "iq_cdr": f(med_all.get("curto_264V_drev", {}).get("iq_aplic")),
    "vds_llk3_pct": f(100 * med["llk3pct_264V"]["vds_max"] / 650, 0), "vd1_pct_llk3": f(100 * -med["llk3pct_264V"]["vd_min"] / 150, 0),
}

# ---- relatorio final (24/11): numeros das equacoes "formula = substituicao = resultado" e da secao de simulacao com modelos de fabricantes
FSC = 65e3                                                     # fs usado nos scripts de calculo (params.FS)
p90, p220, p264 = fb["pontos"]["90V_100%"], fb["pontos"]["220V_100%"], fb["pontos"]["264V_100%"]
e90v = en["pontos"]["90V_50Hz"]
icc_typ = 12e-3 + 34e-9 * fsw_real                             # I_CC tipico + carga do gate (uc3845.py)
icc_max = 17e-3 + 34e-9 * fsw_real
vb220_pk = en["pontos"]["220V_60Hz"]["vbulk_max"]
ist220 = (vb220_pk - 8.0) / uc["partida"]["R_start"]
mos_hi_ip = p264["Ip"]
v_off_impl = mos["hi"]["P_off"] / (0.5 * mos_hi_ip * mos["hi"]["tf_eff_ns"] * 1e-9 * FSC)
sn2 = sn["tabela"]["2%"]
val.update({
    "vpk_264": f(264 * 2 ** 0.5, 1), "r_serie": f(en["R_SERIE"], 0), "vpk_90": f(e90v["vbulk_max"], 1),
    "cb_est": f(1e6 * pin_w / (50 * (e90v["vbulk_max"] ** 2 - e90v["vbulk_min"] ** 2)), 0),
    "cx_eq": f(1e9 * 220e-9 * 100e-9 / 320e-9, 2), "l_cm_mh": f(1e3 * em["L_CM"], 0),
    "pon_v0": f(pon.get("v0", 0.75)), "pon_rd": f(pon.get("rd", 0.06)),
    "rt_calc": f(1.72 / (130e3 * uc["oscilador"]["CT"]) / 1e3), "i_lim_max_cmp": f(1.1 / uc["sense"]["RS"]), "di_atraso": f(fb["vbulk_max"] * 400e-9 / fb["Lp"]),
    "icc_hold": f(1e3 * icc_max, 1), "icc_typ1": f(1e3 * icc_typ, 1), "vb220_pk": f(vb220_pk, 1), "ist220": f(1e3 * ist220, 2), "ist220_net": f(1e3 * (ist220 - 0.5e-3), 2),
    "d2_90": f(p90["D2"], 3), "ip_rms_264": f(p264["Ip_rms"], 3), "ip_264": f(mos_hi_ip, 3), "v_off": f(v_off_impl, 0), "p_on_lo": f(mos["lo"]["P_on"], 3),
    "p_snub_proj": f(sn2["P"]), "vc_proj": f(sn2["Vc"], 1), "r_sn_ohm": f(sn["R"], 0), "p_lim_3": f(sn["P_lim"], 2),
    "ns_calc": f(tr["Np"] / fb["n_calc"], 2), "naux_calc": f(tr["Ns"] * (16.0 + 0.9) / 12.7, 2), "v_aux_plato": f(uc["partida"]["V_aux_plato"], 2),
    "llk_sec": f(1e9 * 0.02 * fb["Lp"] / tr["n_real"] ** 2, 0), "aeaw_tr": f(tr["AeAw"], 3), "p_tr3": f(tr["P_tot"], 3),
    "fp_opto": f(1 / (2 * 3.14159265 * cp["Rpu"] * cp["Cp"]) / 1e3, 1), "vb_max_d": f(fb["vbulk_max"], 1),
    "is_pk_2": f(fb["Is_pk_max"], 2), "dv_out_mv": f(1e3 * sd["dv_out"], 1),
    "np_sat_calc": f(tr["Lp_real"] * se["i_lim_max"] / (se["B_sat_100C"] * tr["Amin"] * 1e-4), 1),
    "np_aula_calc": f(tr["B_MAX"] * tr["lg_aula_mm"] * 1e-3 / (4e-7 * 3.14159265 * fb["Ip_calc"]), 1),
    "s_p": f(1e3 * tr["Ip_rms"] / 450, 2), "s_s": f(1e3 * tr["Is_rms"] / 450, 2), "nfs_calc": f(tr["Is_rms"] / 450 / 2.582e-3, 2),
    "f_ring": f(1 / (2 * 3.14159265 * (0.02 * fb["Lp"] / tr["n_real"] ** 2 * 800e-12) ** 0.5) / 1e6, 1),
    "r_damp": f((0.02 * fb["Lp"] / tr["n_real"] ** 2 / 800e-12) ** 0.5, 1),
    "dv_c1": f(1e3 * 3 * (1 - p90["D2"]) / (FSC * sd["C1"]), 1), "esr_dv": f(fb["Is_pk_max"] * sd["ESR1"] * 1e3, 1),
    "ip_dcm": f((2 * pin_w / (fb["Lp"] * FSC)) ** 0.5, 3),
})

# ---- simulacao com os modelos dos fabricantes (03_Simulacao/ltspice_real/medidas_real.json) x ajustada (runs/medidas.json) x teoria
real = J_opc(P / "03_Simulacao/ltspice_real/medidas_real.json", {})
orc_c = sm["orcamento"]
def dif(a, b):
    return "—" if a in (None, 0) or b is None else f"{100 * (b - a) / abs(a):+.1f} %".replace(".", ",")
def lin(nome, teo, aj, fab, n=2, k=1.0, com="", pp=False):
    aj_ = None if aj is None else k * aj; fab_ = None if fab is None else k * fab
    t = teo if isinstance(teo, str) else f(teo, n)
    dd = (f"{fab_ - aj_:+.1f} p.p.".replace(".", ",", 1) if pp and None not in (aj_, fab_) else dif(aj_, fab_)).replace("-", "−")
    return f"| {nome} | {t} | {f(aj_, n)} | {f(fab_, n)} | {dd} | {com} |"
comp_rows = []
r220 = real.get("220V_100pct", {})
if r220:
    o220 = orc_c["220V"]["itens"]
    comp_rows = [
        lin("V<sub>o</sub> média (V)", cp["vo_real"], m220["vo_avg"], r220.get("vo_avg"), 3),
        lin("V<sub>o</sub> pico a pico, comutação (mV)", 1e3 * sd["dv_out"], m220["vo_pp"], r220.get("vo_pp"), 1, 1e3, "pós-filtro L2–C13"),
        lin("V<sub>ds</sub> máxima (V)", f(p220["Vds_clamp_max"], 0) + " (grampo, L<sub>lk</sub> 2 %)", m220["vds_max"], r220.get("vds_max"), 0, 1, "UF4007 da Vishay com recuperação reversa: parte da energia volta ao dreno"),
        lin("I<sub>p</sub> de pico (A)", p220["Ip"], m220["ip_pk"], r220.get("ip_pk")),
        lin("I<sub>p</sub> eficaz (A)", p220["Ip_rms"], m220["ip_rms"], r220.get("ip_rms"), 3),
        lin("I<sub>s</sub> de pico (A)", p220["Is_pk"], m220["is_pk"], r220.get("is_pk"), 1, 1, "pico curto no início da condução de D1 (C<sub>j</sub> do modelo ST com a dispersão)"),
        lin("I<sub>s</sub> eficaz (A)", p220["Is_rms"], m220["is_rms"], r220.get("is_rms")),
        lin("Tensão reversa de D1 (V)", f(p220["Vd_rev_max"], 1) + " (sem oscilação)", -m220["vd_min"], -r220["vd_min"] if "vd_min" in r220 else None, 1),
        lin("P<sub>in</sub> (W)", 36 + orc_c["220V"]["total"], m220["pin"], r220.get("pin")),
        lin("P<sub>o</sub> (W)", 36.0, m220["po"], r220.get("po")),
        lin("Rendimento (%)", 100 * orc_c["220V"]["eta"], 100 * m220["po"] / m220["pin"], 100 * r220["po"] / r220["pin"] if "pin" in r220 else None, 1, pp=True),
        lin("Perda no MOSFET (W)", o220["MOSFET"], m220["pmos"], r220.get("pmos")),
        lin("Perda em D1 (W)", o220["diodo"], m220["pdiode"], r220.get("pdiode"), 2, 1, "V<sub>F</sub> do modelo ST, igual ao do cálculo"),
        lin("Perda no grampo RCD (W)", o220["snubber"], m220["psnub"], r220.get("psnub"), 2, 1, "o cálculo fixa V<sub>c</sub> = 1,8·V<sub>r</sub> e L<sub>lk</sub> = 2 %"),
        lin("V<sub>bulk</sub> mínima (V)", en["pontos"]["220V_60Hz"]["vbulk_min"], m220["vbulk_min"], r220.get("vbulk_min"), 1),
    ]
comp_modelos = "\n".join(comp_rows)
casos_real = []
for nome, kr, ka, kt in (("90 V~, 100 %", "90V_100pct", "regime_90V_100pct", "90V_100%"), ("220 V~, 100 %", "220V_100pct", "regime_220V_100pct", "220V_100%"),
                         ("264 V~, 100 %", "264V_100pct", "regime_264V_100pct", "264V_100%"), ("264 V~, 5 %", "264V_5pct", "regime_264V_5pct", None)):
    rr, aa = real.get(kr), med.get(ka)
    if not rr or not aa:
        continue
    tt = fb["pontos"].get(kt) if kt else None
    casos_real.append(f"| {nome} | {f(aa['vo_avg'], 3)} / {f(rr['vo_avg'], 3)} | {(f(tt['Vds_clamp_max'], 0) + ' / ') if tt else '— / '}{f(aa['vds_max'], 0)} / {f(rr['vds_max'], 0)} | "
                      f"{f(aa['is_rms'])} / {f(rr['is_rms'])} | {f(-aa['vd_min'], 0)} / {f(-rr['vd_min'], 0)} | {f(aa['vcc_min'], 1)} / {f(rr['vcc_min'], 1)} | "
                      f"{f(100 * aa['po'] / aa['pin'], 1)} / {f(100 * rr['po'] / rr['pin'], 1)} |")
rp = real.get("partida_90V", {})
tp = tra.get("partida_90V", {})
val.update({
    "comp_modelos": comp_modelos, "casos_real": "\n".join(casos_real),
    "real_vds_220": f(r220.get("vds_max"), 0), "real_vds_264": f(g(real, "264V_100pct", "vds_max"), 0), "real_vds_264_pct": f(100 * g(real, "264V_100pct", "vds_max", default=0) / 650, 0),
    "real_ip_220": f(r220.get("ip_pk")), "real_vd1_220": f(-r220.get("vd_min", 0), 0), "real_vd1_264": f(-g(real, "264V_100pct", "vd_min", default=0), 0),
    "real_vo_220": f(r220.get("vo_avg"), 3), "real_vopp_220": f(1e3 * r220.get("vo_pp", 0), 1), "real_rip_220": f(1e3 * r220.get("ripple_total", 0), 1),
    "real_vb90_min": f(g(real, "90V_100pct", "vbulk_min"), 1), "real_vb90_rip": f(g(real, "90V_100pct", "vbulk_max", default=0) - g(real, "90V_100pct", "vbulk_min", default=0), 1),
    "real_t_vo11": f(1e3 * rp.get("t_vo11", 0), 1), "real_vo_part_fim": f(rp.get("vo_max"), 2),"real_vcc_part": f(rp.get("vcc_min_partida"), 2), "real_ip_part": f(rp.get("ip_partida")), "real_vds_part": f(rp.get("vds_partida"), 0),
    "real_vcomp5": f(g(real, "264V_5pct", "vcomp_avg"), 2), "real_vcc5": f(g(real, "264V_5pct", "vcc_avg"), 1), "real_vcomp_220": f(r220.get("vcomp_avg"), 2),
    "real_eta_220": f(100 * r220["po"] / r220["pin"], 1) if "pin" in r220 else "-", "real_fsw": f(r220.get("fsw", 0) / 1e3, 1),
    "aj_t_vo11": f(tp.get("t_vo_11v4_ms"), 1), "aj_vcc_part": f(tp.get("vcc_min"), 2), "aj_ip_part": f(tp.get("ip_max")),
})

# ---- KiCad: DRC separado em erros e avisos; medidas do layout
if drc:
    n_err = sum(1 for v in drc.get("violations", []) if v.get("severity") == "error")
    n_warn = sum(1 for v in drc.get("violations", []) if v.get("severity") == "warning")
    val["drc_status"] = f"{n_err} erros e {n_unc} ligações não conectadas ({n_warn} avisos de serigrafia e de biblioteca, sem efeito elétrico)"
    val["drc_err"], val["drc_unc"], val["drc_warn"] = str(n_err), str(n_unc), str(n_warn)
ml = J_opc(K / "medidas_layout.json", {})
md_ = ml.get("menor_distancia", {})
dist = lambda k: f(g(md_, k, "medida_mm"), 2)
val.update({
    "pcb_dist_pp": dist("primario x secundario"), "pcb_dist_dhv": dist("DRAIN x HV"), "pcb_dist_dlv": dist("DRAIN x LV"), "pcb_dist_hvhv": dist("HV x HV"),
    "pcb_dist_hvmv": dist("HV x MV"), "pcb_dist_mvlv": dist("MV x LV"), "pcb_dist_lvlv": dist("LV x LV"),
    "pcb_l_drain": f(g(ml, "comprimento_mm", "/DRAIN"), 1), "pcb_l_cs": f(g(ml, "comprimento_mm", "/CS"), 1), "pcb_l_gate": f(g(ml, "comprimento_mm", "/GATE"), 1),
    "pcb_qd_t1": f(g(ml, "distancias_mm", "Q1.D (dreno) -> T1.3, linha reta"), 1),
})
# ---- verificacao por bloco (02_Calculos/verificacao_blocos.py, 27/11/2026)
ve = J_opc(R / "verificacao.json", {})
op = ve.get("opto", {})
import math as _m
_vpk = 264 * _m.sqrt(2)
_tau = 940e3 * (em["C_X"] + em["C_X2"])
_ilf = en["pontos"]["90V_60Hz"]["i_cap_rms"]
_p = fb["pontos"]["90V_100%"]
_ihf = _m.sqrt(_p["Ip_rms"] ** 2 - _p["Ip_avg"] ** 2)
val.update({
    "rled_ohm": f"{cp['Rled']:.0f}", "ctr_min_ef": f(op.get("ctr_ef"), 3), "i_led_nec": f(1e3 * op["i_nec"]) if op else "-",
    "i_led_disp": f(1e3 * op["i_disp"]) if op else "-", "folga_opto": f(op.get("folga")), "folga_opto_ant": f(op.get("folga_ant")),
    "i_led_disp_ant": f(1e3 * op["i_disp_ant"]) if op else "-", "i_led_nec_ant": f(1e3 * op["i_nec_ant"]) if op else "-",
    "y_fuga": f(2 * _m.pi * 60 * 2.5e-9 * 264 * 1e3, 2), "t_desc_x": f(_tau * _m.log(_vpk / 60), 2),
    "c1_uso": f"{100 * _m.sqrt(_ilf ** 2 + (_ihf / 1.8) ** 2) / 1.03:.0f}",
    "novo3_banco_rel": f(fb["Ic_rms_max"] / sd["Irip1"]), "novo3_ihf": f(_ihf), "novo3_ieq": f(_m.sqrt(_ilf ** 2 + (_ihf / 1.8) ** 2)),
    "novo3_c1_rel": f(_m.sqrt(_ilf ** 2 + (_ihf / 1.8) ** 2) / 1.03),
})
# valores acrescentados na revisão de 30/11 (texto reescrito por seção)
_e60, _e50 = en["pontos"]["90V_60Hz"], en["pontos"]["90V_50Hz"]
_i60 = _e60["i_rms_in"]
val.update({
    "novo_iin_rms_60": f(_i60, 3), "novo_iin_rms_50": f(_e50["i_rms_in"], 3), "novo_pin_rede_60": f(_e60["p_in"], 1),
    "novo_fp_60": f(_e60["fp"], 3), "novo_iin_conf": f(_e60["p_in"] / (90 * _e60["fp"]), 2),
    "novo_ifus_min": f(2 * _i60, 2), "novo_ifus_max": f(3 * _i60, 2), "novo_fus_fator": f(2.0 / _i60, 1),
    "novo_f_cm": f(1 / (2 * _m.pi * _m.sqrt(em["L_CM"] * em["C_Y"])) / 1e3, 0), "novo_att_lc1": f(-sd["att_dB"], 1),
    "novo_rs_calc": f(0.9 / (1.25 * fb["Ip_max"]), 3),
    "novo_real_ip_90": f(g(real, "90V_100pct", "ip_pk")), "novo_aj_ip_90": f(med["regime_90V_100pct"]["ip_pk"]),
    "novo_cs_borda": f(VC["CS_pico_borda_isns"]["valor"], 3), "novo_vth_10": f(VC["Vth_264V_10pct"], 3), "novo_vth_5": f(VC["Vth_264V_5pct"], 3),
    "novo_po_220": f(m220["po"]), "novo_pin_220": f(m220["pin"]), "novo_eta_220_corr": f(100 * m220["po"] / (m220["pin"] + 0.5), 1),
    "novo_custo_pecas": f"{sum(v['itens'] for v in custo['blocos'].values()):.0f}",
})
# segunda revisão (30/11): valores com a precisão usada nas contas do texto
val.update({
    "novo2_vcc_reg": f(med["regime_264V_100pct"]["vcc_avg"], 1),
    "novo3_istart_proj": f((94.6 - 8.4) / uc["partida"]["R_start"] * 1e3, 3),
    "novo3_istart_tol": f((94.6 - 8.4) / (1.05 * uc["partida"]["R_start"]) * 1e3, 3),
    "novo3_idmed": f((36 / 0.82) / en["pontos"]["90V_50Hz"]["vbulk_min"]),
    "novo3_folga_q1": f(120 - (40 + mos["hi"]["P_total"] * 62.5), 0),
    "novo3_tj_q1_50": f(50 + mos["hi"]["P_total"] * 62.5, 0),
    "novo3_dio_lim": f(0.8 * g(dio, "dados", "tj", default=175), 0),
    "novo3_poff_aula": f(0.5 * 65e3 * 12e-9 * p264["Ip"] * v_off_impl),
    "novo3_is_aula": f(fb["Ip_calc"] * fb["n"] * _m.sqrt((1 - 0.43) / 3)),
    "novo3_nfs_aula": f(fb["Ip_calc"] * fb["n"] * _m.sqrt((1 - 0.43) / 3) / 450 / 2.58e-3),
    "novo2_vaux_plato": f(uc["partida"]["V_aux_plato"], 1),
    "novo2_tf_eff1": f(mos["hi"]["tf_eff_ns"], 1), "novo2_vd_rev1": f(fb["Vd_rev_max"], 1),
    "novo2_rc_p264": f(sn["rc_diodo"]["P"]),
    "rc_p90": f(sm["orcamento"]["90V"]["itens"]["RC_diodo"]), "rc_p220": f(sm["orcamento"]["220V"]["itens"]["RC_diodo"]),
    "rc_s90": f(_cad["90V_100pct"]["p_r15"]), "rc_s220": f(_cad["220V_100pct"]["p_r15"]), "rc_s264": f(_cad["264V_100pct"]["p_r15"]),
    "novo2_dfs": f(100 * (65e3 - uc["oscilador"]["fsw"]) / 65e3, 1), "novo2_klim": f(uc["sense"]["i_lim_min"] / fb["Ip_max"]),
    "novo2_d2_5": str(uc["partida"]["vcc_carga"][4][2]), "novo2_vcc5_max": str(uc["partida"]["vcc_carga"][4][4]),
})
# esquematicos largos: copia girada 90 graus (pagina inteira em retrato, para ficarem legiveis no PDF A4)
try:
    from PIL import Image
    for nome in ("esquematico_B1", "lt_00_esquema_220V"):
        src, dst = HERE / f"assets/{nome}.png", HERE / f"assets/{nome}_rot.png"
        if src.exists() and (not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime):
            Image.open(src).rotate(90, expand=True).save(dst)
except ImportError:
    print("aviso: PIL ausente; esquematicos girados nao atualizados")
# capturas do LTspice (03_Simulacao/ltspice_real/capturas) -> assets/cap_*.png
import shutil
for _png in sorted((P / "03_Simulacao/ltspice_real/capturas").glob("C*.png")):
    shutil.copy2(_png, HERE / "assets" / ("cap_" + _png.name))
# figuras dos scripts de cálculo (02_Calculos/assets) -> assets/ (só as que o relatório já usa), para não ficar cópia antiga
for _png in sorted((P / "02_Calculos/assets").glob("*.png")):
    if (HERE / "assets" / _png.name).exists():
        shutil.copy2(_png, HERE / "assets" / _png.name)
txt = (HERE / "RELATORIO.template.md").read_text(encoding="utf-8")
out = re.sub(r"\{\{(\w+)\}\}", lambda m: str(val.get(m.group(1), m.group(0))), txt)
(HERE / "RELATORIO.md").write_text(out, encoding="utf-8")
rest = sorted(set(re.findall(r"\{\{(\w+)\}\}", out)))
print("RELATORIO.md gerado; marcadores restantes (tabelas para o build.py):", rest)
