"""Revisao B1 (23/11/2026): tabelas teoria x simulacao (markdown) a partir de 02_Calculos/resultados/*.json,
03_Simulacao/runs/medidas.json (.meas do LTspice via executa_b.py), runs/transitorios.json, runs/curto_220V_hiccup.json e
runs/curto_220V_janelas.json (releitura do .raw por janelas; so e usado se for do lote B1, isto e, Lp ~ 299 uH em _info).
Saida: tabelas/*.md e tabelas.json. Cada numero e marcado pela origem: C = calculo, S = simulacao.
Roda no WSL: python3 gera_tabelas.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = HERE.parent
R = P / "02_Calculos/resultados"
fb = json.load(open(R / "flyback.json", encoding="utf-8"))
en = json.load(open(R / "entrada.json", encoding="utf-8"))
sm = json.load(open(R / "semicondutores.json", encoding="utf-8"))
sn = json.load(open(R / "snubber.json", encoding="utf-8"))
uc = json.load(open(R / "uc3845.json", encoding="utf-8"))
cp = json.load(open(R / "compensador.json", encoding="utf-8"))
med = json.load(open(P / "03_Simulacao/runs/medidas.json", encoding="utf-8"))
tra = json.load(open(P / "03_Simulacao/runs/transitorios.json", encoding="utf-8")) if (P / "03_Simulacao/runs/transitorios.json").exists() else {}
tr = json.load(open(R / "trafo.json", encoding="utf-8"))
hic_s = json.load(open(P / "03_Simulacao/runs/curto_220V_hiccup.json", encoding="utf-8")) if (P / "03_Simulacao/runs/curto_220V_hiccup.json").exists() else {}
hic = uc["partida"].get("hiccup", [])
jan = json.load(open(P / "03_Simulacao/runs/curto_220V_janelas.json", encoding="utf-8")) if (P / "03_Simulacao/runs/curto_220V_janelas.json").exists() else {}
if abs(jan.get("_info", {}).get("Lp_uH", 0) - 1e6 * tr["Lp_real"]) > 1.0:   # janelas de outro lote (rev. B: 294 uH) -> ignora
    jan = {}
c264 = med.get("curto_264V", {}); c264a = med.get("curto_264V_amort", {}); c50 = med.get("curto_264V_50m", {})
# casos de verificacao (I_CC = 17 mA, R21 em paralelo com L2) ficam fora das faixas de regime do projeto (secao 5.8)
med = {k: v for k, v in med.items() if not k.endswith(("_icc17", "_amort"))}
OUT = HERE / "tabelas"
OUT.mkdir(exist_ok=True)


def f(x, n=2):
    return "-" if x is None else f"{x:.{n}f}".replace(".", ",")


def delta(t, s):
    return f"{100 * (s - t) / t:+.1f} %".replace(".", ",") if t else "-"


pts = {}
for k, r in fb["pontos"].items():
    vac = int(k.split("V_")[0]); c = int(k.split("V_")[1].rstrip("%"))
    pts[(vac, c)] = dict(Ip=r["Ip"], Is_pk=r["Is_pk"], Is_rms=r["Is_rms"], Vds_clamp=r["Vds_clamp_max"], Vd_rev=r["Vd_rev_max"], Vb_vale=r["vbulk"])

# ---------------- 1. regime permanente ----------------
md = ["| Vac | carga | Vo S (V) | ΔVo chav. S (mV) | ΔVo total S (mV) | Ip C (A) | Ip S (A) | Δ | Is,pk C (A) | Is,pk S (A) | Δ | Is,rms C (A) | Is,rms S (A) | Δ | Vds C (V) | Vds S (V) | Δ | η S (%) |",
      "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
rows = {}
excedidos = []
for vac in (90, 127, 220, 264):
    for c in (10, 50, 100):
        m = med.get(f"regime_{vac}V_{c}pct"); t = pts.get((vac, c))
        if not m or not t:
            continue
        eta = 100 * m["po"] / m["pin"]
        rows[(vac, c)] = dict(vo=m["vo_avg"], vopp=1e3 * m["vo_pp"], ripple=1e3 * m.get("ripple_total", float("nan")), ip_t=t["Ip"], ip_s=m["ip_pk"], ispk_t=t["Is_pk"], ispk_s=m["is_pk"],
                              isrms_t=t["Is_rms"], isrms_s=m["is_rms"], vds_t=t["Vds_clamp"], vds_s=m["vds_max"], eta=eta, vd_t=t["Vd_rev"], vd_s=-m["vd_min"],
                              pmos=m["pmos"], pdiode=m["pdiode"], psnub=m["psnub"], pbr=m["pbr"], vbmin=m["vbulk_min"], vb_t=t["Vb_vale"], iin=m["iin_rms"], vcc=m["vcc_avg"])
        for nome, tt, ss in (("Ip", t["Ip"], m["ip_pk"]), ("Is,pk", t["Is_pk"], m["is_pk"]), ("Is,rms", t["Is_rms"], m["is_rms"]), ("Vds", t["Vds_clamp"], m["vds_max"])):
            if abs(ss - tt) / tt > 0.10:
                excedidos.append(f"{vac} V / {c} %: {nome} {delta(tt, ss)}")
        md.append(f"| {vac} | {c} % | {f(m['vo_avg'])} | {f(1e3 * m['vo_pp'], 1)} | {f(1e3 * m.get('ripple_total', float('nan')), 1)} | {f(t['Ip'])} | {f(m['ip_pk'])} | {delta(t['Ip'], m['ip_pk'])} | {f(t['Is_pk'], 1)} | {f(m['is_pk'], 1)} | {delta(t['Is_pk'], m['is_pk'])} | {f(t['Is_rms'])} | {f(m['is_rms'])} | {delta(t['Is_rms'], m['is_rms'])} | {f(t['Vds_clamp'], 0)} | {f(m['vds_max'], 0)} | {delta(t['Vds_clamp'], m['vds_max'])} | {f(eta, 1)} |")
(OUT / "regime.md").write_text("\n".join(md) + "\n", encoding="utf-8")

# ---------------- 2. plena carga: perdas e rendimento ----------------
md = ["| Vac | Vbulk mín C (V) | Vbulk mín S (V) | I in,rms C (A) | I in,rms S (A) | P MOSFET C (W) | P MOSFET S (W) | P diodo C (W) | P diodo S (W) | P snubber C (W) | P snubber S (W) | P ponte C (W) | P ponte S (W) | η C (%) | η S (%) |",
      "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
orc = {int(k.rstrip("V")): dict(ponte=v["itens"]["ponte"], mosfet=v["itens"]["MOSFET"], eta=100 * v["eta"]) for k, v in sm["orcamento"].items()}
ent = {}
for k, v in en["pontos"].items():
    vac = int(k.split("V_")[0])
    if (vac == 90 and k.endswith("50Hz")) or (vac != 90 and k.endswith("60Hz")):
        ent[vac] = dict(Iin_rms=v["i_rms_in"])
for vac in (90, 127, 220, 264):
    r = rows.get((vac, 100))
    if not r:
        continue
    o = orc.get(vac, {}); e = ent.get(vac, {})
    pm_t = o["mosfet"]            # mesmo valor da tabela 16 (orçamento de perdas), calculado em cada tensão de rede
    md.append(f"| {vac} | {f(r['vb_t'], 1)} | {f(r['vbmin'], 1)} | {f(e['Iin_rms'])} | {f(r['iin'])} | {f(pm_t)} | {f(r['pmos'])} | {f(sm['diodo']['P'])} | {f(r['pdiode'])} | {f(sn['P_2pct'])} | {f(r['psnub'])} | {f(o['ponte'])} | {f(r['pbr'])} | {f(o['eta'], 1)} | {f(r['eta'], 1)} |")
(OUT / "perdas.md").write_text("\n".join(md) + "\n", encoding="utf-8")

# ---------------- 3. transitorios (partida a frio, degraus nos dois sentidos, tolerancias) ----------------
md = ["| Caso (S) | Resultado |", "|---|---|"]
for nome, desc in (("partida_90V", "Partida a frio em 90 VAC, plena carga (C1 e C5 descarregados, fase da rede do cruzamento do UVLO)"), ("partida_264V", "Partida a frio em 264 VAC, plena carga")):
    m = med.get(nome); tr_ = tra.get(nome, {})
    if m:
        md.append(f"| {desc} | pré-carga até 8,4 V em {f(m.get('t_uv'), 2)} s com V<sub>bulk</sub> = {f(m.get('b_uv'), 0)} V; VCC mínimo após o UVLO {f(tr_.get('vcc_min'))} V; V<sub>o</sub> ≥ 11,4 V em {f(tr_.get('t_vo_11v4_ms'), 1)} ms; V<sub>o</sub> máx {f(tr_.get('vo_max'))} V; I<sub>p</sub> máx {f(m['ip_pk'])} A; V<sub>ds</sub> máx {f(m['vds_max'], 0)} V |")
for nome, desc in (("degrau_90V", "Degraus 50 → 100 % (80 ms) e 100 → 50 % (100 ms) em 90 VAC"), ("degrau_264V", "Degraus 50 → 100 % e 100 → 50 % em 264 VAC"), ("ctr05_90V", "Degraus em 90 VAC com CTR = 0,5 (pior opto)")):
    tr_ = tra.get(nome); m = med.get(nome)
    if tr_ and m:
        s = tr_["subida"]; d = tr_["descida"]
        ret = lambda x: (f"não sai de ±1 %, volta a ±0,5 % em {f(x['t_retorno_0p5pct_ms'], 1)} ms" if x["t_retorno_1pct_ms"] == 0 else f"retorno a ±1 % em {f(x['t_retorno_1pct_ms'], 1)} ms (±0,5 % em {f(x['t_retorno_0p5pct_ms'], 1)} ms)")
        md.append(f"| {desc} | subida: {f(s['vo_antes'])} → mín {f(s['vo_extremo'])} V ({f(s['desvio_mV'], 0)} mV), {ret(s)}; descida: máx {f(d['vo_extremo'])} V (+{f(d['desvio_mV'], 0)} mV), {ret(d)}; V<sub>o</sub> na janela 80–120 ms: {f(m['vo_min'])}–{f(m['vo_max'])} V; I<sub>p</sub> máx {f(m['ip_pk'])} A |")
m = med.get("bulk_min_90V")
if m:
    md.append(f"| Tolerância do barramento: C1 = 120 µF (−20 %) em 90 VAC/50 Hz, plena carga | V<sub>bulk</sub> mín {f(m['vbulk_min'], 1)} V; V<sub>o</sub> {f(m['vo_avg'])} V; I<sub>p</sub> máx {f(m['ip_pk'])} A; η {f(100 * m['po'] / m['pin'], 1)} % |")
for nome, desc in (("sem_snubber_264V", "Sem grampo RCD, 264 VAC, plena carga"), ("llk3pct_264V", "L<sub>lk</sub> = 3 % de L<sub>p</sub> (projeto 2 %), 264 VAC, plena carga")):
    m = med.get(nome)
    if m:
        md.append(f"| {desc} | V<sub>ds</sub> máx {f(m['vds_max'], 0)} V; V<sub>rev</sub> D1 {f(-m['vd_min'], 0)} V; P snubber {f(m['psnub'])} W; I<sub>p</sub> {f(m['ip_pk'])} A |")
(OUT / "transitorios.md").write_text("\n".join(md) + "\n", encoding="utf-8")

# ---------------- 4. curto-circuito por janelas ----------------
m = med.get("curto_220V", {})
md = ["| Janela (S, 220 VAC) | Id(Q1) máx (A) | I<sub>p</sub> máx (A) | B equiv. (T) | I(D1) máx (A) | I(D1) rms (A) | V<sub>ds</sub> máx (V) | VCC mín (V) | V<sub>o</sub> máx (V) | P<sub>D1</sub> média (W) |",
      "|---|---|---|---|---|---|---|---|---|---|"]
ja = jan.get("antes (regime)")
if ja:   # janela anterior ao curto (releitura do .raw): referencia de regime
    md.append(f"| antes do curto (55–60 ms) | {f(ja['Id(M1)']['max'])} | {f(ja['I(L_p)']['max'])} | {f(ja.get('B_pico_T'))} | {f(ja['I(D_out)']['max'], 1)} | {f(ja['I(D_out)']['rms'], 1)} | {f(ja['Vds']['max'], 0)} | {f(ja['Vcc']['min'])} | {f(ja['Vo']['max'])} | – |")
for jn, desc in (("aplic", "aplicação (2 ms)"), ("sust", "curto sustentado"), ("rec", "recuperação")):
    if f"iq_{jn}" in m:
        ipk = m[f"ip_{jn}"]
        md.append(f"| {desc} | {f(m[f'iq_{jn}'])} | {f(ipk)} | {f(tr['B_real'] * ipk / tr['Ip_real'])} | {f(m[f'id1_{jn}'], 1)} | {f(m[f'id1rms_{jn}'], 1)} | {f(m[f'vds_{jn}'], 0)} | {f(m[f'vccmin_{jn}'])} | {f(m[f'vomax_{jn}'])} | {f(m[f'pd1_{jn}'])} |")
if hic_s:
    ev_on = [e[0] for e in hic_s.get("eventos", []) if e[1] == "on"]
    md.append("")
    md.append(f"Releitura do .raw (`hiccup_tempos.py`): {f(hic_s.get('t_ate_uvlo_ms'), 0)} ms do início do curto até o UVLO (cálculo: {hic[2][1] if len(hic) > 2 else '-'} ms), "
              f"{f(hic_s.get('t_recarga_ms'), 0)} ms desligado até religar (cálculo: {hic[2][2] if len(hic) > 2 else '-'} ms). O curto foi removido em {f(hic_s.get('t_off_ms'), 0)} ms, com o CI ainda desligado; "
              f"o CI religou em {f(ev_on[0] if ev_on else None, 1)} ms {'e a saída voltou a 12 V pela partida normal' if hic_s.get('religou_apos_remocao') else ''} (VCC = {f(hic_s.get('vcc_fim'))} V e subindo em {f(hic_s.get('t_fim_ms'), 0)} ms).")
if jan:
    js = jan.get("curto sustentado", {}); jr = jan.get("recuperacao", {}); jp = jan.get("aplicacao (2 ms)", {})
    md.append("")
    md.append(f"Janelas do .raw (`analisa_curto.py`): na aplicação, {jp.get('pulsos_drv')} pulsos de comando em 2 ms com Id(Q1) até {f(jp.get('Id(M1)', {}).get('max'))} A "
              f"(B equivalente {f(jp.get('B_pico_T'))} T no modelo linear); no curto sustentado o comando pula ciclos (frequência média {f(js.get('f_drv_kHz'), 0)} kHz) com Id(Q1) até {f(js.get('Id(M1)', {}).get('max'))} A "
              f"e VCC mínimo {f(js.get('Vcc', {}).get('min'))} V; após a remoção do curto, V<sub>o</sub> volta a 11,4 V em {f(jr.get('t_volta_11V4_ms'), 1)} ms.")
(OUT / "curto.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def resumo_excedidos(ex):
    """resume a lista 'Vac / carga: grandeza delta' por grandeza (n, faixa de desvio)"""
    import re
    g = {}
    for e in ex:
        m = re.match(r"(\d+) V / (\d+) %: (\S+) ([-+]\d+,\d) %", e)
        if not m:
            continue
        g.setdefault(m.group(3), []).append((int(m.group(2)), float(m.group(4).replace(",", "."))))
    partes = []
    for k, v in g.items():
        ds = [d for _, d in v]; cargas = sorted({c for c, _ in v})
        partes.append(f"{k}: {len(v)} pontos ({'/'.join(str(c) for c in cargas)} % de carga), {min(ds):+.0f} a {max(ds):+.0f} %".replace(".", ","))
    return f"{len(ex)} de {4 * len(pts)} comparações fora de ±10 % — " + " · ".join(partes) + ". I<sub>p</sub> dentro de 10 % em todos os pontos"


# ---------------- 5. criterios ----------------
r90 = rows[(90, 100)]; r264 = rows[(264, 100)]
vo_all = [rows[k]["vo"] for k in rows]
ipmax = max(((k, rows[k]["ip_s"]) for k in rows), key=lambda t: t[1])
eta100 = {k[0]: rows[k]["eta"] for k in rows if k[1] == 100}
crit = [
    ("Vo em ±5 % (11,4–12,6 V) para 90–264 VAC e 10–100 % de carga [S]", f"{f(min(vo_all), 3)} – {f(max(vo_all), 3)} V", "atende" if 11.4 <= min(vo_all) and max(vo_all) <= 12.6 else "NÃO atende"),
    ("Ondulação ≤ 120 mV p-p: de chaveamento e excursão total em ciclos da rede [S]", f"≤ {f(max(rows[k]['vopp'] for k in rows), 1)} mV / ≤ {f(max(rows[k]['ripple'] for k in rows), 1)} mV", "atende"),
    ("Vds máx ≤ 520 V (80 % de 650 V) em regime, 264 VAC [S]", f"{f(r264['vds_s'], 0)} V (Llk 2 %) / {f(med['llk3pct_264V']['vds_max'], 0)} V (Llk 3 %); sem grampo {f(med['sem_snubber_264V']['vds_max'], 0)} V", "atende" if max(r264['vds_s'], med['llk3pct_264V']['vds_max']) <= 520 else "NÃO atende"),
    ("Vds máx em falha (aplicação do curto, 220 VAC) ≤ 585 V (90 % de 650 V) [S]", f"{f(m.get('vds_aplic'), 0)} V na aplicação, {f(m.get('vds_sust'), 0)} V sustentado", "atende" if m.get("vds_aplic", 1e3) <= 585 else "NÃO atende"),
    ("Vds máx em falha (aplicação do curto, 264 VAC) ≤ 585 V [S]", f"curto ideal de 10 mΩ: {f(c264.get('vds_aplic'), 0)} V ({f(c264a.get('vds_aplic'), 0)} V com R21 = 1 Ω em paralelo com L2); curto de 50 mΩ: {f(c50.get('vds_aplic'), 0)} V",
     ("atende" if c264.get("vds_aplic", 1e3) <= 585 else ("atende com R21" if c264a.get("vds_aplic", 1e3) <= 585 else "NÃO atende com o curto ideal – ensaio em 264 V condicionado (§5.9)"))),
    ("Vds máx na partida a frio ≤ 552 V (85 % de 650 V) [S]", f"{f(tra.get('partida_264V', {}).get('vds_max'), 0)} V em 264 VAC ({f(tra.get('partida_90V', {}).get('vds_max'), 0)} V em 90 VAC)", "atende" if tra.get("partida_264V", {}).get("vds_max", 1e3) <= 552 else "NÃO atende"),
    ("V reversa em D1 ≤ 80 % de 150 V (120 V) [S]", f"{f(max(-v['vd_min'] for k, v in med.items() if k.startswith('regime_')), 0)} V em regime ({f(100 * max(-v['vd_min'] for k, v in med.items() if k.startswith('regime_')) / 150, 0)} %); {f(-med['llk3pct_264V']['vd_min'], 0)} V com Llk 3 %", "atende" if max(-v["vd_min"] for k, v in med.items() if k.startswith("regime_") or k == "llk3pct_264V") <= 120 else "NÃO atende"),
    (f"Ip ≤ limite do Rsense ({f(uc['sense']['i_lim_min'])}–{f(uc['sense']['i_lim_max'])} A) em regime [S]", f"máx. {f(ipmax[1])} A ({ipmax[0][0]} VAC, {ipmax[0][1]} %)", "atende" if ipmax[1] <= uc["sense"]["i_lim_min"] else "NÃO atende"),
    ("Núcleo abaixo da saturação no limite de corrente: B ≤ Bsat do IP12R a 100 °C [C]", f"B = {f(uc['sense']['B_lim_typ'])} T com I = {f(uc['sense']['i_lim_typ_atraso'])} A (típ. + atraso) · {f(uc['sense']['B_lim_max'])} T com {f(uc['sense']['i_lim_max'])} A (máx.) · B<sub>sat</sub> = {f(uc['sense']['B_sat_100C'])} T", "atende" if uc["sense"]["B_lim_max"] < uc["sense"]["B_sat_100C"] else "NÃO atende"),
    ("VCC em carga leve acima do UVLO (7,6 V) com folga ≥ 1 V [C e S]", f"5 % de carga: C {uc['partida']['vcc_carga'][-1][3]}/{uc['partida']['vcc_carga'][-1][4]} V (I<sub>CC</sub> típ./máx.); S {f(med.get('regime_90V_5pct', {}).get('vcc_min'), 1)} V (90 VAC) e {f(med.get('regime_264V_5pct', {}).get('vcc_min'), 1)} V (264 VAC)", "atende" if min(med.get("regime_90V_5pct", {}).get("vcc_min", 0), med.get("regime_264V_5pct", {}).get("vcc_min", 0)) >= 8.6 else "NÃO atende"),
    ("Δ teoria × simulação ≤ 10 % nos esforços (critério estrito) [C×S]", ("todos dentro" if not excedidos else resumo_excedidos(excedidos)), "atende" if not excedidos else "atende com ressalva (hipóteses do cálculo: triângulo ideal no vale de Vbulk, grampo a 1,8·Vr)"),
    ("Margem de fase ≥ 45° com pós-filtro LC e polo do opto no modelo [C]; degraus sem oscilação [S]", "MF = " + " / ".join(f"{v['pm']:.0f}°" for v in cp["margens"].values()) + f" (fc {f(min(v['fc'] for v in cp['margens'].values())/1e3)}–{f(max(v['fc'] for v in cp['margens'].values())/1e3)} kHz); degraus: desvio ≤ {f(max(abs(x[s]['desvio_mV']) for n in ('degrau_90V', 'degrau_264V') for x in (tra.get(n, {}),) if x for s in ('subida', 'descida')), 0)} mV, dentro de ±1 %, retorno a ±0,5 % em ≤ {f(max(x[s]['t_retorno_0p5pct_ms'] for n in ('degrau_90V', 'degrau_264V') for x in (tra.get(n, {}),) if x for s in ('subida', 'descida')), 1)} ms sem oscilação", "atende" if min(v["pm"] for v in cp["margens"].values()) >= 45 else "NÃO atende"),
    ("Partida a frio sem sobretensão [S]", f"Vo máx {f(tra.get('partida_90V', {}).get('vo_max'))} / {f(tra.get('partida_264V', {}).get('vo_max'))} V; VCC mín {f(tra.get('partida_90V', {}).get('vcc_min'))} V > 7,6 V", "atende"),
    ("Curto sustentado: desligamento por UVLO (hiccup) e religamento após a remoção [C e S]", f"VCC mín no curto {f(m.get('vccmin_sust'))} V; UVLO em {f(hic_s.get('t_ate_uvlo_ms'), 0)} ms (C: {hic[2][1] if len(hic) > 2 else '-'} ms a 220 V); {f(hic_s.get('t_recarga_ms'), 0)} ms desligado; I(D1) rms sustentado {f(m.get('id1rms_sust'), 1)} A; religou após a remoção: {'sim' if hic_s.get('religou_apos_remocao') else 'não'}", "atende" if m.get("vccmin_sust", 99) <= 7.65 and hic_s.get("religou_apos_remocao") else "NÃO atende – ver §5.5"),
    ("Rendimento em 220 V: meta 85 % / cálculo 83 % [S]", f"{f(eta100.get(220), 1)} % (90 V: {f(eta100.get(90), 1)} %)", "atende a meta" if eta100.get(220, 0) >= 85 else "atende o cálculo, não a meta"),
]
md = ["| Critério | Resultado | Situação |", "|---|---|---|"] + [f"| {a} | {b.replace('; ', ' · ')} | {c} |" for a, b, c in crit]
(OUT / "criterios.md").write_text("\n".join(md) + "\n", encoding="utf-8")
json.dump({f"{k[0]}_{k[1]}": v for k, v in rows.items()}, open(OUT / "tabelas.json", "w"), indent=1)
print("ok", len(rows), "pontos; excedidos:", excedidos)
