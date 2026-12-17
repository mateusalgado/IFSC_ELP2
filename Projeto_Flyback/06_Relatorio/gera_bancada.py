"""Monta as tabelas e figuras da seção 7 (protótipo e resultados experimentais): teoria [C] x simulação [S] x bancada [M].

Entradas:
  08_Montagem/medicoes.json            medições da bancada (null = ainda não medido)
  08_Montagem/medicoes/osc/Cnn_*.png   telas do osciloscópio (código Cnn do GUIA_ENSAIO_BANCADA.md)
  06_Relatorio/tabelas/tabelas.json    teoria e simulação por ponto de regime (gera_tabelas.py)
  03_Simulacao/ltspice_real/medicoes_caderno.json e 03_Simulacao/runs/transitorios.json
Saídas (lidas pelo build.py nos marcadores {{bancada_...}} do relatório):
  tabelas/bancada_regime.md, bancada_linha_carga.md, bancada_capturas.md, bancada_dinamico.md, bancada_estado.md, bancada_conclusao.md
  assets/osc_Cnn.png (cópias das telas)
Uso: "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" 06_Relatorio/gera_bancada.py
"""
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = HERE.parent
MED = P / "08_Montagem" / "medicoes.json"
OSC = P / "08_Montagem" / "medicoes" / "osc"
PRIMEIRA_FIGURA = 34          # as figuras 32 e 33 são as fotos do protótipo (seção 7.1)

# limites do protótipo montado (Q1 de 600 V e D1 de 200 V: seção 7.1)
VDS_LIM, VREV_LIM, VO_MIN, VO_MAX, RIPPLE_LIM = 480.0, 160.0, 11.4, 12.6, 120.0


def carrega(p, padrao=None):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return padrao if padrao is not None else {}


def n(x, casas=2, un=""):
    """Número com vírgula decimal; traço se não houver valor."""
    if x is None:
        return "—"
    return f"{x:.{casas}f}".replace(".", ",") + (f" {un}" if un else "")


def desvio(m, ref):
    if m is None or ref in (None, 0):
        return "—"
    return f"{100 * (m - ref) / ref:+.1f} %".replace(".", ",").replace("-", "−")


def situacao(m, ok):
    if m is None:
        return "a medir"
    return "atende" if ok(m) else "NÃO atende"


def main():
    med = carrega(MED)
    tab = carrega(HERE / "tabelas" / "tabelas.json")
    cad = carrega(P / "03_Simulacao" / "ltspice_real" / "medicoes_caderno.json")
    tra = carrega(P / "03_Simulacao" / "runs" / "transitorios.json")
    reg = med.get("regime", {})
    medidos = total = 0

    def m(ponto, campo):
        nonlocal medidos, total
        total += 1
        v = (reg.get(ponto) or {}).get(campo)
        medidos += v is not None
        return v

    # ---------------- regime em plena carga: uma tabela por tensão de rede ----------------
    saida = []
    for vac, sim_cad in (("220", cad.get("220V_100pct", {})), ("127", {}), ("90", cad.get("90V_100pct", {}))):
        t = tab.get(f"{vac}_100", {})
        pt = f"{vac}V_100pct"
        vo, io, pin = m(pt, "vo"), m(pt, "io"), m(pt, "pin")
        eta_m = 100 * vo * io / pin if None not in (vo, io, pin) and pin else None
        ip_m = (m(pt, "tp3_pk") or 0) / 0.34 or None
        vds_m, vrev_m, vcc_m, rip_m, fs_m, vb_m = (m(pt, k) for k in ("vds_max", "vd_rev", "vcc", "vo_pp_mV", "fsw_kHz", "vbulk_min"))
        fs_s = sim_cad.get("fsw", 0) / 1e3 or None
        linhas = [
            ("V<sub>o</sub> (V)", None, t.get("vo"), vo, 2, f"{n(VO_MIN, 1)} a {n(VO_MAX, 1)}", lambda x: VO_MIN <= x <= VO_MAX),
            ("I<sub>p</sub> de pico (A), TP3 ÷ 0,34 Ω", t.get("ip_t"), t.get("ip_s"), ip_m, 2, "≤ 2,65 (limite do CI)", lambda x: x <= 2.65),
            ("V<sub>ds</sub> máximo (V)", t.get("vds_t"), t.get("vds_s"), vds_m, 0, f"≤ {VDS_LIM:.0f} (80 % de 600 V)", lambda x: x <= VDS_LIM),
            ("V<sub>rev</sub> em D1 (V)", t.get("vd_t"), t.get("vd_s"), vrev_m, 0, f"≤ {VREV_LIM:.0f} (80 % de 200 V)", lambda x: x <= VREV_LIM),
            ("Ondulação de V<sub>o</sub> (mV pico a pico)", None, t.get("ripple"), rip_m, 1, f"≤ {RIPPLE_LIM:.0f}", lambda x: x <= RIPPLE_LIM),
            ("VCC (V)", None, t.get("vcc"), vcc_m, 1, "12 a 18", lambda x: 12 <= x <= 18),
            ("f<sub>s</sub> (kHz)", 63.0 if fs_s else None, fs_s, fs_m, 1, "60 a 70", lambda x: 60 <= x <= 70),
            ("V<sub>bulk</sub> mínimo (V)", t.get("vb_t"), t.get("vbmin"), vb_m, 0, "≥ 95 em 90 V~" if vac == "90" else "—", lambda x: x >= 95),
            ("Rendimento (%)", None, t.get("eta"), eta_m, 1, "meta 85 · esperado 82 a 83 com o D1 montado", lambda x: x >= 81.0),
        ]
        saida.append(f"**{vac} V~, 3 A**\n")
        saida.append("| Grandeza | Teoria [C] | Simulação [S] | Bancada [M] | Desvio M × S | Critério no protótipo | Situação |")
        saida.append("|---|---|---|---|---|---|---|")
        for nome, teo, sim, bm, casas, crit, ok in linhas:
            if teo is None and sim is None:
                continue
            saida.append(f"| {nome} | {n(teo, casas)} | {n(sim, casas)} | {n(bm, casas)} | {'—' if 'Ondulação' in nome else desvio(bm, sim)} | {crit} | {situacao(bm, ok)} |")
        saida.append("")
    saida.append("Teoria e simulação são as do projeto (seções 4 e 5: V<sub>o</sub> = 12,07 V, f<sub>s</sub> = 64,7 kHz, C1 = 150 µF, D1 Schottky). "
                 "No protótipo esperam-se V<sub>o</sub> = 11,96 V, f<sub>s</sub> ≈ 63 kHz, vale do *bulk* mais alto e rendimento 1 a 2 pontos menor (seção 7.1). "
                 "A ondulação simulada não tem os picos de comutação que a ponteira capta, por isso não se calcula desvio para ela.")
    (HERE / "tabelas" / "bancada_regime.md").write_text("\n".join(saida) + "\n", encoding="utf-8")

    # ---------------- regulação de linha e de carga, rendimento ----------------
    pontos = [("90", "100"), ("127", "10"), ("127", "50"), ("127", "100"), ("220", "5"), ("220", "10"), ("220", "50"), ("220", "100")]
    lin = ["| V~ | Carga | V<sub>o</sub> [S] (V) | V<sub>o</sub> [M] (V) | Desvio de 12 V | η [S] (%) | P<sub>in</sub> [M] (W) | η [M] (%) | VCC [M] (V) |", "|---|---|---|---|---|---|---|---|---|"]
    vos = []
    for vac, c in pontos:
        t = tab.get(f"{vac}_{c}", {})
        pt = f"{vac}V_{c}pct"
        vo, io, pin, vcc = m(pt, "vo"), m(pt, "io"), m(pt, "pin"), m(pt, "vcc")
        eta_m = 100 * vo * io / pin if None not in (vo, io, pin) and pin else None
        if vo is not None:
            vos.append(vo)
        lin.append(f"| {vac} | {c} % | {n(t.get('vo'))} | {n(vo)} | {desvio(vo, 12.0)} | {n(t.get('eta'), 1)} | {n(pin, 1)} | {n(eta_m, 1)} | {n(vcc, 1)} |")
    lin.append("")
    if len(vos) >= 2:
        med_vo = sum(vos) / len(vos)
        lin.append(f"V<sub>o</sub> medido entre {n(min(vos))} e {n(max(vos))} V em {len(vos)} pontos: regulação de linha e carga de "
                   f"{n(100 * (max(vos) - min(vos)) / 2 / med_vo, 2)} % em torno de {n(med_vo)} V (requisito: ± 2 % e 11,4 a 12,6 V) [M].")
    else:
        lin.append("A regulação de linha e de carga [M] é calculada com os pontos desta tabela quando houver pelo menos dois medidos.")
    (HERE / "tabelas" / "bancada_linha_carga.md").write_text("\n".join(lin) + "\n", encoding="utf-8")

    # ---------------- formas de onda: simulação ao lado do osciloscópio ----------------
    caps = [
        ("C01", "Oscilador (pino 4) e *gate* (TP4), U1 em 15 V de bancada", None, "—", "f<sub>s</sub> ≈ 63 kHz, D máx. ≈ 48 %"),
        ("C02", "Dreno (TP2) e corrente (TP3), 127 V~, 3 A", None, "—", "V<sub>ds</sub> ≈ 300 a 315 V, I<sub>p</sub> ≈ 2,1 A"),
        ("C03", "Ondulação de V<sub>o</sub> (TP10), 127 V~, 3 A", None, "—", "≤ 120 mV"),
        ("C04", "Dreno (TP2) e corrente (TP3), 220 V~, 3 A", "cap_C05_Q1_dreno_220V.png", "16", "V<sub>ds</sub> ≤ 480 V, patamar ≈ 382 V"),
        ("C05", "*Gate* (TP4) e sensor de corrente (TP3, TP8), 220 V~, 3 A", "cap_C08_gate_entrada_conducao_220V.png", "18", "*gate* ≈ 14 V, pico de borda < 0,1 V em TP8"),
        ("C06", "Anodo de D1, 220 V~, 3 A", "cap_C10b_D1_secundario_220V.png", "19", "V<sub>rev</sub> ≈ 74 V, limite 160 V"),
        ("C07", "Ondulação de V<sub>o</sub> (TP10) na comutação, 220 V~, 3 A", "cap_C11_saida_ondulacao_220V.png", "20", "≤ 120 mV"),
        ("C08", "V<sub>o</sub> (TP10) em ciclos da rede, 220 V~, 3 A", "cap_C14_ciclo_rede_220V.png", "25h", "excursão ≤ 120 mV"),
        ("C09", "VCC (TP5) e COMP (TP7), 220 V~, 3 A", "cap_C12_vcc_auxiliar_220V.png", "25g", "VCC 14 a 18 V, COMP ≈ 3,2 V"),
        ("C10", "*Bulk* (TP1), 90 V~, 3 A", "cap_C01_entrada_90V.png", "21", "vale ≥ 95 V"),
        ("C11", "Dreno (TP2) e corrente (TP3), 90 V~, 3 A", "cap_C03_T1_primario_90V.png", "25b", "D ≈ 0,33 a 0,39"),
        ("C12", "Dreno e CS em carga leve, 220 V~, 0,15 A", "cap_C15_carga_leve_264V.png", "22 (264 V~)", "VCC > 9 V, sem pulsos truncados"),
        ("C13", "Partida: V<sub>o</sub> (TP10), 3 A", "cap_C16_partida_90V.png", "23 (90 V~)", "< 50 ms, sem sobressinal"),
        ("C14", "Partida: VCC (TP5)", None, "—", "UVLO em < 10 s, mínimo > 7,6 V"),
        ("C15", "Degrau de carga 50 ↔ 100 %: V<sub>o</sub> (TP10)", "degrau_90V_rede.png", "13 (90 V~)", "≈ ± 110 mV, retorno < 5 ms"),
    ]
    blocos, linhas_tab, fig, feitas = [], [], PRIMEIRA_FIGURA, 0
    bancada = sorted((HERE / "assets").glob("foto_bancada.*"))
    if bancada:
        blocos.append(f"![Figura {fig} – Bancada de ensaio: isolador, variac, protótipo, carga e instrumentos [M].](assets/{bancada[0].name})\n")
        fig += 1
    for cod, titulo, sim_png, fig_sim, esperado in caps:
        telas = sorted(OSC.glob(f"{cod}_*.png")) + sorted(OSC.glob(f"{cod}_*.jpg")) + sorted(OSC.glob(f"{cod}_*.bmp")) if OSC.exists() else []
        if not telas:
            linhas_tab.append(f"| {cod} | {titulo} | {fig_sim} | {esperado} | a capturar |")
            continue
        feitas += 1
        letras = "abcdefgh"
        partes = []
        if sim_png and (HERE / "assets" / sim_png).exists():
            partes.append(f"![Figura {fig}a – Simulação [S] (figura {fig_sim}).](assets/{sim_png})")
        for i, tela in enumerate(telas[:3]):
            dest = HERE / "assets" / f"osc_{tela.stem}{tela.suffix.lower()}"
            shutil.copy2(tela, dest)
            letra = letras[i + (1 if partes else 0)]
            rot = f"Figura {fig}{letra}" if (partes or len(telas) > 1) else f"Figura {fig}"
            partes.append(f"![{rot} – Osciloscópio [M]: {titulo}. Esperado: {esperado}.](assets/{dest.name})")
        if len(partes) >= 2:
            blocos.append('<div class="fig2">\n\n' + "\n\n".join(partes[:2]) + "\n\n</div>\n")
            blocos.extend(p + "\n" for p in partes[2:])
        else:
            blocos.append('<div class="wide">\n\n' + partes[0] + "\n\n</div>\n")
        linhas_tab.append(f"| {cod} | {titulo} | {fig_sim} | {esperado} | figura {fig} |")
        fig += 1
    cab = ["| Tela | Sinal e condição | Figura de simulação | Esperado | Situação |", "|---|---|---|---|---|"]
    (HERE / "tabelas" / "bancada_capturas.md").write_text("\n".join(cab + linhas_tab) + "\n\n" + "\n".join(blocos), encoding="utf-8")

    # ---------------- partida, degrau e aquecimento ----------------
    par, deg, ter = med.get("partida", {}), med.get("degrau", {}), med.get("termico_220V_3A_30min", {})

    def mm(d, *ks):
        nonlocal medidos, total
        total += 1
        for k in ks:
            d = (d or {}).get(k) if isinstance(d, dict) else None
        medidos += d is not None
        return d

    s90 = tra.get("partida_90V", {})
    sub = (tra.get("degrau_90V", {}).get("subida") or {})
    des = (tra.get("degrau_90V", {}).get("descida") or {})
    d = ["| Grandeza | Simulação [S] | Bancada [M], 127 V~ | Bancada [M], 220 V~ | Critério | Situação |", "|---|---|---|---|---|---|"]
    for nome, sim, campo, casas, crit, ok in (
            ("Partida: tempo até V<sub>o</sub> = 11,4 V (ms)", s90.get("t_vo_11v4_ms"), "t_vo_ms", 1, "< 50", lambda x: x < 50),
            ("Partida: V<sub>o</sub> máximo (V)", s90.get("vo_max"), "vo_max", 2, "≤ 12,6", lambda x: x <= 12.6),
            ("Partida: tempo até o UVLO, VCC = 8,4 V (s)", None, "t_uvlo_s", 1, "< 10", lambda x: x < 10),
            ("Partida: VCC mínimo após ligar (V)", s90.get("vcc_min"), "vcc_min", 2, "> 7,6", lambda x: x > 7.6)):
        a, b = mm(par, "127V", campo), mm(par, "220V", campo)
        vals = [x for x in (a, b) if x is not None]
        d.append(f"| {nome} | {n(sim, casas)} | {n(a, casas)} | {n(b, casas)} | {crit} | {'a medir' if not vals else ('atende' if all(ok(x) for x in vals) else 'NÃO atende')} |")
    for nome, sim, campo, casas, crit, ok in (
            ("Degrau 50 → 100 %: afundamento (mV)", sub.get("desvio_mV"), "subida_mV", 0, "V<sub>o</sub> dentro de 11,4 a 12,6 V", lambda x: abs(x) <= 560),
            ("Degrau 100 → 50 %: sobressinal (mV)", des.get("desvio_mV"), "descida_mV", 0, "V<sub>o</sub> dentro de 11,4 a 12,6 V", lambda x: abs(x) <= 560),
            ("Degrau: retorno a ± 0,5 % (ms)", sub.get("t_retorno_0p5pct_ms"), "retorno_ms", 1, "< 5, sem oscilação", lambda x: x < 5)):
        a, b = mm(deg, "127V", campo), mm(deg, "220V", campo)
        vals = [x for x in (a, b) if x is not None]
        d.append(f"| {nome} | {n(sim, casas)} | {n(a, casas)} | {n(b, casas)} | {crit} | {'a medir' if not vals else ('atende' if all(ok(x) for x in vals) else 'NÃO atende')} |")
    d += ["", "A simulação de partida e de degrau é a de 90 V~ (seção 5.4). Aquecimento após 30 min em 220 V~ e 3 A:", "",
          "| Componente | Previsto [C] | Medido [M] (°C) | Limite | Situação |", "|---|---|---|---|---|"]
    ta = mm(ter, "ta")
    for nome, campo, prev, lim, ok in (
            ("Dissipador de Q1", "q1", "≈ 1,5 W no 6R190P6", "≤ 80 °C", lambda x: x <= 80),
            ("Dissipador de D1", "d1", "2,6 a 3,0 W no MUR1020CT", "≤ 80 °C", lambda x: x <= 80),
            ("T1 (núcleo)", "t1", "elevação ≈ 20 °C", "elevação ≤ 40 °C", lambda x: ta is None or x - ta <= 40),
            ("R5 / R6 (grampo)", "r5_r6", "≈ 1 W cada", "< 100 °C", lambda x: x < 100),
            ("R15", "r15", "≤ 0,9 W", "< 100 °C", lambda x: x < 100),
            ("C1 e C10 a C12", "capacitores", "—", "< 60 °C", lambda x: x < 60)):
        v = mm(ter, campo)
        d.append(f"| {nome} | {prev} | {n(v, 0)} | {lim} | {situacao(v, ok)} |")
    d.append("")
    d.append(f"Temperatura ambiente no ensaio: {n(ta, 0, '°C')}.")
    (HERE / "tabelas" / "bancada_dinamico.md").write_text("\n".join(d) + "\n", encoding="utf-8")

    # ---------------- situação ----------------
    ident = med.get("identificacao", {})
    data = ident.get("data") or "sem data registrada"
    if medidos == 0 and feitas == 0:
        est = ("**Situação em 17/12/2026:** protótipo montado e conferido com multímetro; nenhuma grandeza energizada foi medida ainda. "
               "As colunas [M] das tabelas 35 a 38 e as telas do osciloscópio são preenchidas a partir de `08_Montagem/medicoes.json` e de "
               "`08_Montagem/medicoes/osc/` a cada geração do relatório.")
    else:
        est = (f"**Situação das medições ({data}):** {medidos} de {total} grandezas medidas e {feitas} de {len(caps)} telas de osciloscópio "
               f"capturadas. As células com traço ainda não foram medidas.")
    (HERE / "tabelas" / "bancada_estado.md").write_text(est + "\n", encoding="utf-8")

    # ---------------- parágrafo da conclusão (seção 8) ----------------
    limites = ("Com o Q1 de 600 V montado, os ensaios vão até 220 V~ e não incluem curto-circuito: 264 V~, curto e EMI conduzida ficam "
               "verificados só por cálculo e simulação.")
    if medidos == 0 and feitas == 0:
        con = ("O protótipo foi montado em 17/12/2026 com o layout da revisão B5 e as peças da tabela 33 (seção 7.1), e conferido com multímetro. "
               + limites + " As medições de bancada entram nas tabelas 35 a 38 (seção 7), ao lado da teoria e da simulação.")
    else:
        r220 = reg.get("220V_100pct") or {}
        frases = []
        if vos:
            frases.append(f"V<sub>o</sub> medido entre {n(min(vos))} e {n(max(vos))} V em {len(vos)} pontos de linha e carga (faixa de 11,4 a 12,6 V)")
        if None not in (r220.get("vo"), r220.get("io"), r220.get("pin")) and r220.get("pin"):
            frases.append(f"rendimento de {n(100 * r220['vo'] * r220['io'] / r220['pin'], 1)} % em 220 V~ com 3 A (simulado {n(tab.get('220_100', {}).get('eta'), 1)} %)")
        if r220.get("vds_max") is not None:
            frases.append(f"V<sub>ds</sub> máximo de {n(r220['vds_max'], 0)} V em 220 V~ (limite de {VDS_LIM:.0f} V; simulado {n(tab.get('220_100', {}).get('vds_s'), 0)} V)")
        if r220.get("vo_pp_mV") is not None:
            frases.append(f"ondulação de {n(r220['vo_pp_mV'], 0)} mV pico a pico (limite de {RIPPLE_LIM:.0f} mV)")
        con = ("O protótipo (layout rev. B5, peças da tabela 33) foi ensaiado em bancada [M]: " + ("; ".join(frases) if frases else "medições parciais")
               + f". Foram medidas {medidos} de {total} grandezas e capturadas {feitas} de {len(caps)} telas (tabelas 35 a 38, seção 7). " + limites)
    (HERE / "tabelas" / "bancada_conclusao.md").write_text(con + "\n", encoding="utf-8")
    print(f"bancada: {medidos}/{total} grandezas medidas, {feitas}/{len(caps)} telas; tabelas/bancada_*.md gravadas")


if __name__ == "__main__":
    main()
