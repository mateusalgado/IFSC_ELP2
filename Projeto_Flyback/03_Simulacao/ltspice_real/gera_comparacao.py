"""Regera as seções 2 (tabelas), 4 (tempo) e 6 (conclusões) de COMPARACAO.md a partir dos JSONs:
  teoria     -> 02_Calculos/resultados/*.json
  ajustada   -> 03_Simulacao/runs/medidas.json e transitorios.json
  fabricantes-> medidas_real.json (executa_real.py)
Assim a comparação acompanha qualquer mudança de projeto (ex.: T1 30/5/7) sem editar números à mão.
Uso: "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" gera_comparacao.py
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = HERE.parent.parent
R = P / "02_Calculos/resultados"
J = lambda p: json.load(open(p, encoding="utf-8"))
fb, sm, cp, sd, en, uc, tr = (J(R / f"{n}.json") for n in ("flyback", "semicondutores", "compensador", "saida", "entrada", "uc3845", "trafo"))
med = J(P / "03_Simulacao/runs/medidas.json")
tra = J(P / "03_Simulacao/runs/transitorios.json")
real = J(HERE / "medidas_real.json")


def f(x, n=2):
    return "—" if x is None else f"{x:.{n}f}".replace(".", ",").replace("-", "−")


def dif(a, b, pp=False):
    if a in (None, 0) or b is None:
        return "—"
    s = f"{b - a:+.1f} p.p." if pp else f"{100 * (b - a) / abs(a):+.1f} %"
    return s.replace(".", ",", 1).replace("-", "−")


def lin(nome, teo, aj, fab, n=2, com="", pp=False):
    t = teo if isinstance(teo, str) else f(teo, n)
    return f"| {nome} | {t} | {f(aj, n)} | {f(fab, n)} | {dif(aj, fab, pp)} | {com} |"


eta = lambda d: 100 * d["po"] / d["pin"]
orc = sm["orcamento"]
CAB = "| Grandeza | Teoria | Simulação ajustada | Modelos dos fabricantes | Diferença | Comentário |\n|---|---|---|---|---|---|"


def tabela(rede, kt, ko, ke, completa):
    a, r, t, o = med[f"regime_{rede}_100pct"], real[f"{rede}_100pct"], fb["pontos"][kt], orc[ko]
    e = en["pontos"][ke]
    L = [CAB,
         lin("Vo média (V)", cp["vo_real"], a["vo_avg"], r["vo_avg"], 3, "TL431 da TI (2,4956 V); o ajustado tem transcondutância ideal"),
         lin("Vo pico a pico, chaveamento (mV)", 1e3 * sd["dv_out"], 1e3 * a["vo_pp"], 1e3 * r["vo_pp"], 1, "depois do pós-filtro L2/C13"),
         lin("Vds máx. (V)", f(t["Vds_clamp_max"], 1) + " (grampo, Llk 2 %)", a["vds_max"], r["vds_max"], 1,
             f"{f(100 * r['vds_max'] / 650, 0)} % de 650 V; UF4007 da Vishay com recuperação reversa"),
         lin("Ip pico (A)", t["Ip"], a["ip_pk"], r["ip_pk"], 3),
         lin("Ip eficaz (A)", t["Ip_rms"], a["ip_rms"], r["ip_rms"], 3),
         lin("Is pico (A)", t["Is_pk"], a["is_pk"], r["is_pk"], 1, "pico curto no início da condução do D1: Cj do modelo ST com a dispersão do secundário"),
         lin("Is eficaz (A)", t["Is_rms"], a["is_rms"], r["is_rms"], 2, "a teoria integra o triângulo ideal no vale do bulk"),
         lin("Tensão reversa do D1 (V)", f(t["Vd_rev_max"], 1) + " (sem oscilação)", -a["vd_min"], -r["vd_min"], 1, f"{f(-100 * r['vd_min'] / 150, 0)} % de 150 V"),
         lin("VCC média (V)", uc["partida"]["V_aux"], a["vcc_avg"], r["vcc_avg"], 2),
         lin("Pin (W)", 36 + o["total"], a["pin"], r["pin"], 2),
         lin("Po (W)", 36.0, a["po"], r["po"], 2),
         lin("Rendimento (%)", 100 * o["eta"], eta(a), eta(r), 1, "", pp=True),
         lin("P MOSFET (W)", o["itens"]["MOSFET"], a["pmos"], r["pmos"], 2, "mesmo modelo do Q1 nas duas simulações"),
         lin("P diodo D1 (W)", o["itens"]["diodo"], a["pdiode"], r["pdiode"], 2, "VF do modelo ST"),
         lin("P grampo RCD (W)", f(o["itens"]["snubber"], 2) + " (Vc fixo)", a["psnub"], r["psnub"], 2, "o cálculo fixa Vc = 1,8·Vr e Llk = 2 %"),
         lin("Vbulk mín. (V)", e["vbulk_min"], a["vbulk_min"], r["vbulk_min"], 1),
         lin("Vbulk máx. (V)", e["vbulk_max"], a["vbulk_max"], r["vbulk_max"], 1)]
    if completa:
        L.insert(10, lin("VCOMP média (V)", "não calculada", a["vcomp_avg"], r["vcomp_avg"], 2))
        L.insert(-2, lin("f<sub>sw</sub> (kHz)", 1e-3 * uc["oscilador"].get("fsw", 64720) if isinstance(uc.get("oscilador"), dict) else 64.72,
                         None, 1e-3 * r["fsw"], 2, "a simulação ajustada não mede f<sub>sw</sub>"))
    return "\n".join(L)


a5, r5 = med["regime_264V_5pct"], real["264V_5pct"]
tp, rp = tra["partida_90V"], real["partida_90V"]
CAB2 = "| Grandeza | Teoria | Simulação ajustada | Modelos dos fabricantes | Diferença | Comentário |\n|---|---|---|---|---|---|"
leve = "\n".join([CAB2,
                  lin("Vo (V)", cp["vo_real"], a5["vo_avg"], r5["vo_avg"], 3),
                  lin("VCC média (V)", "> 10,7 (UVLO desliga 7,6 V)", a5["vcc_avg"], r5["vcc_avg"], 2, "o auxiliar mantém o VCC com 5 % de carga"),
                  lin("VCOMP (V)", "não calculada", a5["vcomp_avg"], r5["vcomp_avg"], 3),
                  lin("Ip pico (A)", fb["pontos"]["264V_10%"]["Ip"] * (0.5 ** 0.5), a5["ip_pk"], r5["ip_pk"], 3, "teoria: Ip ∝ √P"),
                  lin("Vds máx. (V)", "—", a5["vds_max"], r5["vds_max"], 1),
                  lin("Pin (W)", "não calculado", a5["pin"], r5["pin"], 2, "grampo e partida dominam as perdas"),
                  lin("Po (W)", 1.8, a5["po"], r5["po"], 2),
                  lin("P grampo (W)", "não calculada", a5["psnub"], r5["psnub"], 2)])
partida = "\n".join([CAB2,
                     lin("VCC mínima na partida (V)", "> 7,6 (UVLO desliga)", tp["vcc_min"], rp["vcc_min_partida"], 2, "o C5 segura o VCC até o auxiliar assumir (fig. 06)"),
                     lin("Tempo até Vo = 11,4 V (ms)", "não calculado", tp["t_vo_11v4_ms"], 1e3 * rp["t_vo11"], 1, f"sem sobressinal; Vo máx. = {f(rp['vo_pico'], 2)} V"),
                     lin("Ip pico na partida (A)", f"{f(uc['sense']['i_lim_min'], 1)} a {f(uc['sense']['i_lim_max'], 1)} (limite 1 V / 0,34 Ω)", tp["ip_max"], rp["ip_partida"], 2, "limite de corrente do UC3845"),
                     lin("Vds máx. na partida (V)", "não calculada", tp["vds_max"], rp["vds_partida"], 1)])

sec2 = f"""## 2. Tabela de comparação

Diferença = (fabricantes − ajustada) / ajustada. T1 E-30/15/14 com Np/Ns/Naux = {tr.get('Np', 30)}/{tr.get('Ns', 5)}/{tr.get('Naux', 7)} nas três colunas.

### 220 V~ / 60 Hz, carga 4 Ω (3 A)

{tabela("220V", "220V_100%", "220V", "220V_60Hz", True)}

### 264 V~ / 60 Hz, 4 Ω

{tabela("264V", "264V_100%", "264V", "264V_60Hz", False)}

### 90 V~ / 50 Hz, 4 Ω

{tabela("90V", "90V_100%", "90V", "90V_50Hz", False)}

### 264 V~, carga leve 5 % (80 Ω)

{leve}

### Partida a 90 V~ (carga plena; começa com o C1 carregado e VCC logo acima do UVLO)

{partida}

"""

NOMES = {"220V_100pct": ("220 V / 100 %", 21.7), "90V_100pct": ("90 V / 100 %", 25), "264V_100pct": ("264 V / 100 %", 21.7),
         "264V_5pct": ("264 V / 5 %", 26.7), "partida_90V": ("partida 90 V", 25)}
linhas_t = "\n".join(f"| {NOMES[k][0]} | {f(NOMES[k][1], 1)} ms | {f(real[k]['tempo_s'], 0)} s |" for k in NOMES if k in real)
sec4 = f"""## 4. Tempo de simulação

LTspice 26.1.1 em lote, com `.tran` de 5-10 ms de acomodação mais 1 ciclo da rede, reltol 0,003, gear e compressão padrão.

| Caso | Tempo simulado | Tempo de execução |
|---|---|---|
{linhas_t}

Os três casos de plena carga rodaram em paralelo enquanto outra simulação do LTspice (interface gráfica) ocupava a CPU, por isso levaram mais de uma hora.
O número de iterações foi o mesmo da rodada anterior (≈ 4,3 milhões), que levou 35-60 s por caso com a máquina livre.
Antes das mudanças (50 ms simulados, opções da simulação ajustada, modelos ST e TI), 2 ms levavam cerca de 10 s com a máquina livre.
O caso completo levaria cerca de 4 min, e a simulação divergia antes do fim.

"""

r220, r264, r90 = real["220V_100pct"], real["264V_100pct"], real["90V_100pct"]
a220, a264 = med["regime_220V_100pct"], med["regime_264V_100pct"]
vos = [real[k]["vo_avg"] for k in ("90V_100pct", "220V_100pct", "264V_100pct", "264V_5pct")]
sec6 = f"""## 6. Conclusões

1. **Os modelos dos fabricantes confirmam a simulação ajustada.**
   - Tensões, correntes eficazes, perdas e rendimento ficam dentro de poucos por cento (tabelas da seção 2).
   - A saída regula entre {f(min(vos), 3)} e {f(max(vos), 3)} V nos três extremos de rede e com 5 % de carga.
   - A f<sub>sw</sub> fica em {f(r220['fsw'] / 1e3, 1)} kHz, em MCD em todos os casos.
2. **As diferenças vêm dos modelos dos diodos.**
   - O Schottky da ST tem C<sub>j</sub> maior: aparece um pico de corrente curto e oscilante no início da condução do D1 (Is pico {dif(a220['is_pk'], r220['is_pk'])} a 220 V).
     A corrente eficaz e a perda praticamente não mudam: P(D1) = {f(r220['pdiode'])} W contra {f(orc['220V']['itens']['diodo'])} W da teoria.
   - O UF4007 da Vishay tem recuperação reversa de 185 ns: o pico de dreno fica {f(a264['vds_max'] - r264['vds_max'], 0)} V abaixo e a perda no grampo {dif(a220['psnub'], r220['psnub'])}.
   - O TL431 da TI regula em {f(r220['vo_avg'], 3)} V, mais perto da teoria ({f(cp['vo_real'], 3)} V) que o modelo ajustado ({f(a220['vo_avg'], 3)} V).
3. **Nenhuma decisão de projeto muda.**
   - O pior Vds fica em {f(r264['vds_max'], 0)} V, {f(100 * r264['vds_max'] / 650, 0)} % dos 650 V do STF13N65M2. Na partida a 90 V o dreno chega a {f(real['partida_90V']['vds_partida'], 0)} V, longe do pior caso.
   - A tensão reversa do D1 fica em {f(-r264['vd_min'], 0)} V, {f(-100 * r264['vd_min'] / 150, 0)} % de 150 V.
   - O R5//R6 dissipa menos do que o previsto: {f(min(r220['psnub'], r264['psnub'], r90['psnub']), 1)}-{f(max(r220['psnub'], r264['psnub'], r90['psnub']), 1)} W contra {f(orc['220V']['itens']['snubber'])} W.
   - O VCC fica em {f(r5['vcc_avg'], 1)} V com carga leve e não cai abaixo de {f(rp['vcc_min_partida'], 2)} V na partida.
   - O dissipador do D1 (FK 224) foi dimensionado para {f(orc['220V']['itens']['diodo'])} W; o modelo ST dá {f(r220['pdiode'])} W.
   - Na bancada, vale conferir a oscilação no início da condução do D1, que o RC R15/C9 amortece, com a ponta no TP10/anodo do D1.
4. **Limitação**: o MOSFET e o UC3845 oficiais não convergiram no circuito completo do LTspice.
   Por isso essas duas peças continuam com os modelos ajustados do datasheet, e essa parte do resultado não é uma verificação independente.
   O UC3845 oficial da TI foi conferido sozinho: UVLO, frequência e ciclo máximo iguais ao modelo ajustado.
"""

doc = (HERE / "COMPARACAO.md").read_text(encoding="utf-8")
doc = re.sub(r"(?s)## 2\. Tabela de comparação.*?(?=## 3\.)", lambda m: sec2, doc)
doc = re.sub(r"(?s)## 4\. Tempo de simulação.*?(?=## 5\.)", lambda m: sec4, doc)
doc = re.sub(r"(?s)## 6\. Conclusões.*", lambda m: sec6, doc)
(HERE / "COMPARACAO.md").write_text(doc, encoding="utf-8")
print("COMPARACAO.md atualizado")
