"""Verificacao por bloco do esquematico (rev. B1): funcao, necessidade, calculo e referencia de cada componente.

Para cada circuito do esquematico refaz o dimensionamento de cada componente no formato
formula = substituicao = resultado, compara com o valor adotado e cita a fonte do criterio
(aula, datasheet do fabricante ou nota de aplicacao). Os dados de datasheet estao no dicionario
DS, cada um com a sua fonte (lista REF no fim do documento).

Entradas: resultados/*.json (calculos de projeto) e 03_Simulacao (medidas das simulacoes).
Saida: resultados/VERIFICACAO_POR_BLOCO.md e resultados/verificacao.json
Uso: python3 verificacao_blocos.py
"""
import json
import math
from pathlib import Path

from params import *

ROOT = HERE.parent
SIM = json.loads((ROOT / "03_Simulacao/runs/medidas.json").read_text(encoding="utf-8"))
SIMR = json.loads((ROOT / "03_Simulacao/ltspice_real/medidas_real.json").read_text(encoding="utf-8"))
CAD = json.loads((ROOT / "03_Simulacao/ltspice_real/medicoes_caderno.json").read_text(encoding="utf-8"))   # medidas do caderno (inclui a perda no R15)
ent, fb, tr, sd, sn, uc, cp, em = (load(n) for n in ("entrada", "flyback", "trafo", "saida", "snubber", "uc3845", "compensador", "emi"))

# ------------------------------------------------------------------------------------------------
# Referencias (numeradas no documento como [n])
# ------------------------------------------------------------------------------------------------
REF = {}


def ref(key, texto):
    REF[key] = (len(REF) + 1, texto)


ref("A03", "MOIA, J. Aula 03 – Metodologia de projeto de conversores estáticos. IFSC, 2026 (pré-escolha de semicondutores pela tensão e corrente, p. 6 e 12; dimensionamento e vida útil de capacitores, p. 6 e 37–49).")
ref("A04C", "MOIA, J. Aula 04C – Projeto de transformadores de alta frequência (flyback). IFSC, 2026.")
ref("A05", "MOIA, J. Aula 05 – Circuitos de comando. IFSC, 2026 (circuito básico não isolado com Rg de ligar/desligar e resistor gate–fonte, p. 11–12).")
ref("A07", "MOIA, J. Aula 07 – Fontes de alimentação chaveadas. IFSC, 2026 (fusível 2–3 × a corrente nominal, p. 18; NTC e varistor, p. 14 e 19; estágio UCx84x, p. 23; grampeamento RCD, p. 36–38).")
ref("A08", "MOIA, J. Aula 08 – Layout de PCI e DFM. IFSC, 2026.")
ref("ENUN", "IFSC. Enunciado do Projeto Semestral 2026-2, Tema II: proteções contra surtos, filtro de EMI, grampeamento no interruptor e malha fechada da tensão de saída.")
ref("TI_UC", "TEXAS INSTRUMENTS. UCx84x Current-Mode PWM Controllers, SLUS223 (aplicação típica 85–265 V~ → 12 V/4 A e procedimento de projeto).")
ref("ST_UC", "STMICROELECTRONICS. UC2842B/3B/4B/5B – UC3842B/3B/4B/5B High performance current mode PWM controller, datasheet.")
ref("ON_UC", "ONSEMI. UC3844B, UC3845B, UC2844B, UC2845B – High Performance Current Mode Controllers, datasheet.")
ref("TI_431", "TEXAS INSTRUMENTS. TL431, TL432 Precision Programmable Reference, SLVS543.")
ref("LTV", "LITE-ON. LTV-817 series photocoupler, datasheet (ranks de CTR e opção M de 0,4\").")
ref("ST_Q1", "STMICROELECTRONICS. STF13N65M2 – N-channel 650 V MDmesh M2 Power MOSFET in TO-220FP, datasheet.")
ref("ST_D1", "STMICROELECTRONICS. STPS20150C – 150 V power Schottky rectifier, datasheet.")
ref("VIS_GBU", "VISHAY. GBU4A … GBU4M Glass passivated single-phase bridge rectifier, doc. 88606.")
ref("VIS_UF", "VISHAY. UF4001 … UF4007 Ultrafast plastic rectifier, datasheet.")
ref("ON_4148", "ONSEMI. 1N914/1N4148 small signal diode, datasheet.")
ref("TDK_MOV", "TDK ELECTRONICS. SIOV metal oxide varistors, leaded, StandarD series (S14K275, B72214S0271K101), datasheet.")
ref("NTC", "VISHAY / AMETHERM. NTC thermistors for inrush current limiting SL10 (doc. 24503).")
ref("LF", "LITTELFUSE. TR5 time-lag subminiature fuses (séries 372/382/392) e Fuseology – fuse selection guide (fator de pulso e derating).")
ref("TDK_X2", "TDK ELECTRONICS. EMI suppression capacitors MKP B32921/B32922 (X2, 305 V~), datasheet.")
ref("VIS_Y1", "VISHAY. VY1 series ceramic disc safety capacitors class X1 400 V~ / Y1 500 V~, datasheet.")
ref("NCH", "NICHICON. UCY series aluminum electrolytic capacitors, datasheet (UCY2G151MHD).")
ref("RUB", "RUBYCON. ZLH series miniature aluminum electrolytic capacitors, datasheet.")
ref("PAN", "PANASONIC. Aluminum electrolytic capacitors FR series (EEU-FR1V221), datasheet.")
ref("FIS", "FISCHER ELEKTRONIK. FK 224 SA 220 – U-shaped heatsink for TO-220, datasheet.")
ref("BOU", "BOURNS. RLB0914 series radial lead power inductors, datasheet.")
ref("SCH", "SCHAFFNER (TE). RN series current-compensated chokes (RN214-1.2-02-10M), datasheet.")
ref("THO", "THORNTON. Catálogo de ferrites: núcleo NEE-30/15/14, material IP12R.")
ref("AN4147", "FAIRCHILD/ONSEMI. AN-4147 – Design guidelines for RCD snubber of flyback converters.")
ref("AN4137", "FAIRCHILD/ONSEMI. AN-4137 – Design guidelines for off-line flyback converters using FPS.")
ref("TODD", "TODD, P. Snubber circuits: theory, design and application. Unitrode/TI, SLUP100.")
ref("IEC62368", "IEC 62368-1: Audio/video, information and communication technology equipment – Safety requirements (descarga de capacitores e corrente de toque).")
ref("IPC2221", "IPC-2221B: Generic standard on printed board design, tabela 6-1.")
ref("RES", "VISHAY. PR01/PR02/PR03 power metal film resistors; TE ROX metal oxide resistors; YAGEO MFR/CFR-25, datasheets.")
ref("PHX", "PHOENIX CONTACT. MKDS 1,5/2-5,08 (1715721), datasheet.")
ref("TND381", "BASSO, C. The TL431 in the control of switching power supplies. onsemi, TND381/D (R<sub>LED,máx</sub> e ganho CTR·R<sub>pullup</sub>/R<sub>LED</sub>).")
ref("SIM", "Simulações deste projeto (03_Simulacao: modelo comportamental e esquemático com modelos dos fabricantes).")


def R(*keys):
    return "".join(f"[{REF[k][0]}]" for k in keys)


# ------------------------------------------------------------------------------------------------
# Dados de datasheet usados (preenchidos a partir das fontes primarias, ver REF)
# ------------------------------------------------------------------------------------------------
DS = dict(
    # UC3845B
    uc_istart_max=0.5e-3, uc_istart_typ=0.3e-3, uc_icc_typ=12e-3, uc_icc_max=17e-3,
    uc_on=8.4, uc_off=7.6, uc_on_max=9.0, uc_off_min=7.0, uc_vref=5.0, uc_vref_iload=20e-3,
    uc_vcs_min=0.9, uc_vcs_max=1.1, uc_tpd_max=300e-9, uc_isrc_typ=1.0e-3, uc_isrc_max=1.0e-3,  # fonte do AE: -0,5 min / -1,0 tip. (onsemi/ST), sem maximo -> valor de projeto 1,0 mA
    uc_rt_min=5e3, uc_idis=8.3e-3, uc_vcc_max=30.0, uc_iout_pk=1.0,
    # TL431A
    tl_vref=2.495, tl_vref_min=2.470, tl_vref_max=2.520, tl_iref_max=4e-6, tl_imin_max=0.6e-3, tl_ika_rec=1e-3,
    # LTV-817 rank A
    ctr_a_min=0.8, ctr_a_max=1.6, ctr_rel_2mA=0.83, ctr_envelhec=0.8, led_vf_min=1.0, led_vf_max=1.2,
    # Q1: ST DocID026893 Rev 2 (tab. 2, 3, 5, 6)
    q1_vdss=650.0, q1_vgs_max=25.0, q1_rthjc=5.0, q1_id=10.0, q1_rthja=62.5, q1_rgint=6.5, q1_viso=2500.0,
    # D1: ST DS2252 Rev 12 (tab. 1–3; P = 0,64·IF(AV) + 0,011·IF²(RMS) por diodo -> 5,5 mOhm com os dois em paralelo; Cj fig. 7)
    d1_vrrm=150.0, d1_rthjc=1.3, d1_ifav=20.0, d1_ifsm=180.0, d1_vto=0.64, d1_rd=0.0055, d1_cj=70e-12, d1_rthja=60.0,
    # ponte: Vishay doc. 88614 (RthJA 22 C/W em ar livre, ilhas 12 x 12 mm)
    br_vrrm=600.0, br_ifsm=150.0, br_rthja=22.0, br_i2t=93.0,
    # Vishay doc. 88755; onsemi 1N914/D Rev. 6
    uf4007_vrrm=1000.0, uf4004_vrrm=400.0, uf_trr=50e-9, uf4007_trr=75e-9, d4148_ifsm_1us=4.0, d4148_ifrm=0.4,
    # Fischer pág. C 11 (18 K/W, condição não informada); Bourns RLB REV. 02/26; TE RN214 (29/01/2025); Thornton
    fk_rth=18.0, rlb_irms=3.6, rlb_isat=11.3, rlb_dcr=0.027, l1_i=1.2, l1_rdc=0.195, l1_pinos="enrolamentos 1–2 e 3–4, pontos em 1 e 3 (confere com o footprint)",
    ip12r_bsat100=0.39, ip12r_b80=0.415,
    # TDK SIOV S14K275 (B72214S0271K101)
    mov_vrms=275.0, mov_v1ma=430.0, mov_vclamp=710.0, mov_iclass=50.0, mov_imax=4500.0, mov_wmax=71.0,
    # Vishay/Ametherm SL10 (doc. 24503, 13-Aug-2026; folha Ametherm 2008: 135 uF a 240 V~)
    ntc_emax=10.0, ntc_cmax240=135e-6, ntc_rhot=0.65, ntc_emax3=17.0, ntc_passo=5.1, ntc_passo3=7.8, ntc_imax3=3.0, ntc_r50_3=0.71, ntc_r100_3=0.28, ntc_kd3=11e-3,
    # IEC 62368-1: corrente de toque ES1 0,5 mA rms (o limite de 0,25 mA é o da IEC 60950-1); descarga medida a 2 s (cl. 5.5.2.2)
    y_ileak_lim=0.5e-3, y_ileak_60950=0.25e-3, iec_vlim=60.0, iec_tlim=2.0,
    # Littelfuse 383 (TR5, 300 V, PN 38312000000), porta-fusível 560 (250 V), Fuseology (22 % para 1e5 pulsos)
    lf_v=300.0, lf_i2t=17.8, lf_pulse=0.22, lf_holder_v=250.0,
    # Phoenix 1715721 (IEC); TDK B3292x; resistores Vishay doc. 28729, Yageo MFR/CFR, TE ROX
    phx_i=17.5, phx_v=400.0, x2_v=305.0, mfr_v=250.0, pr01_v=350.0,
    # Nichicon UCY CAT.8100M (1,03 A a 120 Hz/105 C; x1,8 a 10 kHz, x2,0 a >= 100 kHz; 12 000 h); Rubycon ZLH (2,25 A, 18 mOhm, 10 000 h)
    ucy_kf=1.8, ucy_ir=1.03, ucy_life=12000.0, zlh1000_z=0.018, zlh1000_ir=2.25, zlh_life=10000.0,
    uc_comp_skip=1.4, sim_vo_ant=12.61, sim_vo_novo=12.05, sim_vo_novoB=12.05, ltv_viso=5000.0, ltv_ifmax=50e-3, ltv_vceo=35.0,
)


def fmtn(x, nd=2):
    s = f"{x:.{nd}f}".replace(".", ",")
    return s


# ------------------------------------------------------------------------------------------------
# Geracao do documento
# ------------------------------------------------------------------------------------------------
OUT = []
SUM = []          # (bloco, ref, situacao, nota)


def P(s=""):
    OUT.append(s)


def item(refs, valor, funcao, calculo, criterio, situacao, nota_resumo=""):
    """refs: 'R3, R4'; calculo: lista de linhas (formula = substituicao = resultado)."""
    P(f"#### {refs} — {valor}")
    P("")
    P(f"- **Função e necessidade:** {funcao}")
    if calculo:
        P("- **Cálculo:**")
        for c in calculo:
            P(f"  - {c}")
    P(f"- **Critério e referência:** {criterio}")
    P(f"- **Situação:** {situacao}")
    P("")
    SUM.append((BLOCO[0], refs, situacao.split(".")[0], nota_resumo))
    MEM[-1]["itens"].append(dict(refs=refs, valor=valor, funcao=funcao, calculo=list(calculo or []), criterio=criterio, situacao=situacao))


BLOCO = [""]
MEM = []          # estrutura para o memorial de cálculo (09_Memorial)


def bloco(n, titulo, texto):
    BLOCO[0] = f"{n}. {titulo.split(' (')[0]}"
    MEM.append(dict(n=n, titulo=titulo, texto=texto, itens=[]))
    P(f"## {n}. {titulo}")
    P("")
    P(texto)
    P("")


f = fmtn
OK, AJ, ER = "✓ atende", "⚠ ajustar", "✗ não atende"
sc = load("semicondutores")
VPK_MAX = VAC_MAX * math.sqrt(2)
VPK_MIN = VAC_MIN * math.sqrt(2) - 2 * VF_BRIDGE
I_IN = ent["protecoes"]["i_in_rms_90V"]
C1 = ent["C"]
FSW = FS          # f_s nominal de 65 kHz em todas as contas (o oscilador montado dá 64,7 kHz: item R12, C4)


def main():
    P("# Verificação dos componentes por bloco do esquemático (rev. B1)")
    P("")
    P("Gerado por `02_Calculos/verificacao_blocos.py`. Para cada circuito do esquemático: a função do bloco, se cada componente é "
      "necessário (o que acontece sem ele), o cálculo no formato fórmula = substituição = resultado, o critério com a fonte e a situação. "
      "Os dados de componentes vêm dos datasheets dos fabricantes; os critérios, das Aulas, das notas de aplicação e das normas "
      "(lista de referências no fim). Pior caso: 90 V~ para corrente, 264 V~ para tensão, T<sub>a</sub> = 40 °C.")
    P("")
    P("SUMARIO_AQUI")
    P("")
    bloco_entrada()
    bloco_emi()
    bloco_barramento()
    bloco_partida()
    bloco_oscilador()
    bloco_chave()
    bloco_sensor()
    bloco_grampo()
    bloco_trafo()
    bloco_retificador_saida()
    bloco_filtro_saida()
    bloco_realimentacao()
    fecha()


# ================================================================================================
def bloco_entrada():
    bloco(1, "Entrada e proteções (J1, F1, RT1, RV1)",
          "Recebe a rede (90–264 V~), interrompe sobrecorrente (F1), limita o pico de carga do C1 na ligação (RT1) e grampeia surtos "
          f"da rede (RV1). O enunciado exige proteção contra surtos {R('ENUN')}; a Aula 07 mostra fusível, NTC e varistor como o estágio de entrada típico {R('A07')}.")
    item("J1", "borne MKDS 1,5/2-5,08",
         "conexão da rede; sem ele a placa seria soldada direto no cabo.",
         [f"I = I<sub>in,rms</sub>(90 V~) = {f(I_IN, 3)} A ; V = {VAC_MAX:.0f} V~"],
         f"corrente e tensão nominais do borne: {f(DS['phx_i'], 1)} A / {DS['phx_v']:.0f} V {R('PHX')}",
         OK + f". {I_IN/DS['phx_i']*100:.0f} % da corrente nominal.")
    i_pk_ntc = VPK_MAX / (10 + ent["R_SERIE"]); tau = (10 + ent["R_SERIE"]) * C1; i2t = i_pk_ntc ** 2 * tau / 2
    i2t_req = i2t / DS["lf_pulse"]
    item("F1", "T 2 A, TR5, ≥ 300 V~",
         "abre em curto interno (MOSFET, ponte ou C1 em curto) e evita incêndio; é a única proteção contra sobrecorrente da rede. Necessário.",
         [f"I<sub>F</sub> = (2 a 3)·I<sub>in,rms</sub> = (2 a 3)·{f(I_IN, 3)} = {f(2*I_IN)} a {f(3*I_IN)} A → **2 A** {R('A07')}",
          f"V<sub>F</sub> ≥ V<sub>ac,máx</sub> = {VAC_MAX:.0f} V~ → fusível de {DS['lf_v']:.0f} V~",
          f"Pico de ligação com o NTC frio: I<sub>pk</sub> = V<sub>pk</sub>/(R<sub>NTC</sub> + R<sub>s</sub>) = {f(VPK_MAX, 1)}/(10 + {f(ent['R_SERIE'], 1)}) = {f(i_pk_ntc, 1)} A ; "
          f"τ = (R<sub>NTC</sub> + R<sub>s</sub>)·C1 = {f(10+ent['R_SERIE'], 1)}·{C1*1e6:.0f} µF = {f(tau*1e3)} ms",
          f"I²t do pulso = I<sub>pk</sub>²·τ/2 = {f(i_pk_ntc, 1)}²·{f(tau*1e3)} m/2 = **{f(i2t)} A²s** ; com o fator de pulso {f(DS['lf_pulse'])} (Littelfuse, ~10⁵ ligações) o fusível precisa de I²t ≥ {f(i2t)}/{f(DS['lf_pulse'])} = **{f(i2t_req, 1)} A²s**"],
         f"Aula 07: 2 a 3 × a corrente nominal e ação lenta quando há corrente de partida {R('A07')}; Littelfuse 383 (TR5, 300 V~, PN 38312000000): I²t de fusão {f(DS['lf_i2t'], 1)} A²s, ruptura 100 A a 300 V~ {R('LF')}",
         AJ + f". O fusível atende (I²t {f(DS['lf_i2t'], 1)} A²s ≥ {f(i2t_req, 1)} A²s); a série certa é a **383** (as 372/382 são de 250 V). "
         f"Porém o porta-fusível 560 é de {DS['lf_holder_v']:.0f} V: para trabalhar até 264 V~ soldar o fusível direto nas ilhas (o passo é o mesmo, 5,08 mm); com o soquete, limitar a {DS['lf_holder_v']:.0f} V~.",
         "F1 = Littelfuse 383 (38312000000); soquete só até 250 V~")
    e_ntc = 0.5 * C1 * VPK_MAX ** 2
    n_ntc = math.log(DS['ntc_r50_3'] / DS['ntc_r100_3']) / math.log(2.0)
    r_ntc_q = DS['ntc_r50_3'] * (1.5 / I_IN) ** n_ntc
    v220 = 220 * math.sqrt(2); e220 = 0.5 * C1 * v220 ** 2
    item("RT1", "NTC 10 Ω (SL10 10003)",
         f"limita o pico de carga do C1 ao ligar. Sem ele, I<sub>pk</sub> = V<sub>pk</sub>/R<sub>s</sub> = {f(VPK_MAX, 1)}/{f(ent['R_SERIE'], 1)} = {VPK_MAX/ent['R_SERIE']:.0f} A, "
         f"acima do I<sub>FSM</sub> da ponte ({DS['br_ifsm']:.0f} A). Necessário.",
         [f"Com o NTC: I<sub>pk</sub> = {f(i_pk_ntc, 1)} A ; no R<sub>25</sub> mínimo (10 Ω − 20 % = 8 Ω): {f(VPK_MAX, 1)}/(8 + {f(ent['R_SERIE'], 1)}) = {f(VPK_MAX/(8+ent['R_SERIE']), 1)} A < I<sub>FSM</sub> = {DS['br_ifsm']:.0f} A",
          f"Energia em cada ligação a 264 V~: E = ½·C1·V<sub>pk</sub>² = ½·{C1*1e6:.0f} µF·{f(VPK_MAX, 1)}² = **{f(e_ntc, 1)} J** (com C1 +20 %: {f(1.2*e_ntc, 1)} J) ≤ {f(DS['ntc_emax3'], 0)} J do SL10 10003 "
          f"(folga de {100*(DS['ntc_emax3']/(1.2*e_ntc)-1):.0f} % no pior caso)",
          f"O SL10 10002 (o anterior, {f(DS['ntc_emax'], 0)} J e no máximo {DS['ntc_cmax240']*1e6:.0f} µF a 240 V~) não atendia: {f(e_ntc, 1)} J > {f(DS['ntc_emax'], 0)} J; só serviria até ≈ 230 V~ "
          f"(a 220 V~: ½·{C1*1e6:.0f} µ·{f(v220, 0)}² = {f(e220, 1)} J)",
          f"Corrente em regime: I<sub>in,rms</sub> = {f(I_IN, 3)} A ≤ {f(DS['ntc_imax3'], 0)} A (máx. a 65 °C)",
          f"Perda a quente: R = {f(DS['ntc_r50_3'], 2)} Ω a 1,5 A e {f(DS['ntc_r100_3'], 2)} Ω a 3 A (datasheet); a {f(I_IN, 2)} A, com R ∝ I<sup>−n</sup> ajustado nesses dois pontos "
          f"(n = {f(n_ntc, 2)}): R ≈ {f(r_ntc_q, 1)} Ω → P = {f(I_IN, 3)}²·{f(r_ntc_q, 1)} = {f(I_IN**2*r_ntc_q, 1)} W (estimativa). A simulação com os modelos dos fabricantes usa 1,9 Ω, acima disso"],
         f"E<sub>máx</sub> ≥ ½CV² (método da Ametherm, sem derating) {R('NTC')}: SL10 10003 = {f(DS['ntc_emax3'], 0)} J, 3 A, D 10 ± 1 mm, passo {f(DS['ntc_passo3'], 1)} mm, terminal 0,8 mm",
         OK + f". Footprint próprio `NTC_Disc_D11mm_W5mm_P7.8mm_Furo1.2` (passo {f(DS['ntc_passo3'], 1)} mm, furo 1,2 mm para o terminal de 0,8 ± 0,1 mm), com a placa ajustada (DRC sem erros). "
         f"O NTC trabalha quente (≈ 100 °C acima do ambiente: {f(I_IN**2*r_ntc_q, 1)} W / {f(DS['ntc_kd3']*1e3, 0)} mW/°C): montar afastado ~2 mm da placa e não religar logo após desligar.",
         "SL10 10003 (17 J), footprint de passo 7,8 mm")
    item("RV1", "varistor S14K275",
         f"grampeia surtos da rede entre fase e neutro antes do filtro; exigido pelo enunciado {R('ENUN')}. Necessário.",
         [f"V<sub>rms,máx</sub> do varistor ≥ V<sub>ac,máx</sub>: {DS['mov_vrms']:.0f} V ≥ {VAC_MAX:.0f} V",
          f"V<sub>1 mA</sub> = {DS['mov_v1ma']:.0f} V > V<sub>pk</sub> = {f(VPK_MAX, 0)} V (não conduz em regime)",
          f"V<sub>grampo</sub> = {DS['mov_vclamp']:.0f} V a {DS['mov_iclass']:.0f} A ; surto máx. (8/20 µs) {DS['mov_imax']:.0f} A ; energia {DS['mov_wmax']:.0f} J"],
         f"tensão nominal acima da máxima da rede, disco de 14 mm para a corrente de surto {R('TDK_MOV')}",
         OK + ".")


# ================================================================================================
def bloco_emi():
    bloco(2, "Filtro de EMI (CX1, R1, R2, L1, CX2, CY1)",
          "Reduz o ruído de alta frequência que a fonte devolve à rede (modo diferencial: CX1, CX2 e a dispersão do L1; modo comum: L1 e CY1). "
          f"Exigido pelo enunciado {R('ENUN')}. As faixas de condução começam em 150 kHz; a 3.ª harmônica de 65 kHz (195 kHz) é a primeira dentro delas.")
    item("CX1", "220 nF X2 305 V~",
         "capacitor de modo diferencial antes do choke; com a dispersão do L1 forma o filtro diferencial. Classe X2 entre fases (falha aberta e autorregeneração).",
         [f"f<sub>DM</sub> = {f(em['f_dm']/1e3, 1)} kHz ; atenuação diferencial em 195 kHz ≈ {f(em['att_dm_195k'], 0)} dB (emi.py)",
          f"V<sub>R</sub> = {DS['x2_v']:.0f} V~ ≥ {VAC_MAX:.0f} V~"],
         f"capacitor X2 de 305 V~ {R('TDK_X2', 'IEC62368')}", OK + ".")
    item("L1", "choke de modo comum 2 × 10 mH, 1,2 A",
         "bloqueia a corrente de modo comum (que volta pelo terra através das capacitâncias do transformador e do dissipador); a dispersão faz o filtro diferencial.",
         [f"f<sub>CM</sub> = {f(em['f_cm']/1e3, 1)} kHz ; atenuação de modo comum em 150 kHz ≈ {f(em['att_cm_150k'], 0)} dB",
          f"I<sub>rms</sub> = {f(I_IN, 3)} A ≤ {f(DS['l1_i'], 1)} A ; perda = 2·R<sub>dc</sub>·I² = 2·{f(DS['l1_rdc'], 3)}·{f(I_IN, 3)}² = {f(2*DS['l1_rdc']*I_IN**2)} W"],
         f"corrente nominal do choke ≥ corrente eficaz de entrada {R('SCH')}",
         OK + f". Pinagem: {DS['l1_pinos']}.")
    item("CX2", "100 nF X2 305 V~",
         "segundo capacitor diferencial, depois do choke: fecha perto da ponte o laço de corrente pulsada e completa o filtro π.",
         [f"V<sub>R</sub> = {DS['x2_v']:.0f} V~ ≥ {VAC_MAX:.0f} V~"], f"{R('TDK_X2')}", OK + ".")
    rb = 2 * 470e3; tau_x = rb * (em["C_X"] + em["C_X2"]); t_x = tau_x * math.log(VPK_MAX / DS["iec_vlim"])
    item("R1, R2", "2 × 470 kΩ em série",
         "descarregam CX1 e CX2 quando a fonte é desligada, para o pino do plugue não dar choque. Necessários (norma).",
         [f"τ = (R1 + R2)·(CX1 + CX2) = {rb/1e3:.0f} kΩ·{(em['C_X']+em['C_X2'])*1e9:.0f} nF = {f(tau_x, 3)} s",
          f"t até {DS['iec_vlim']:.0f} V = τ·ln(V<sub>pk</sub>/{DS['iec_vlim']:.0f}) = {f(tau_x, 3)}·ln({f(VPK_MAX, 0)}/{DS['iec_vlim']:.0f}) = **{f(t_x)} s** ≤ {f(DS['iec_tlim'], 0)} s",
          f"Tensão em cada resistor = V<sub>pk</sub>/2 = {f(VPK_MAX/2, 0)} V ≤ {DS['mfr_v']:.0f} V (MFR-25) ; P = V<sub>ac</sub>²/R = {VAC_MAX:.0f}²/{rb/1e3:.0f} k = {VAC_MAX**2/rb*1e3:.0f} mW"],
         f"descarga a ≤ {DS['iec_vlim']:.0f} V em {f(DS['iec_tlim'], 0)} s {R('IEC62368')}; tensão de trabalho do resistor {R('RES')}", OK + ".")
    i_y = 2 * math.pi * 60 * 2.2e-9 * 1.1 * VAC_MAX
    item("CY1", "2,2 nF Y1 (±10 %)",
         "devolve ao primário, pelo caminho mais curto, a corrente de modo comum que atravessa a capacitância entre enrolamentos do T1; sem ele essa corrente volta pela saída e pelo terra e o ruído de modo comum sobe. Classe Y1 porque liga primário e secundário (isolação reforçada).",
         [f"Corrente de fuga = 2π·f·C<sub>máx</sub>·V = 2π·60·{f(2.2*1.1, 2)} nF·{VAC_MAX:.0f} V = **{f(i_y*1e3, 3)} mA** ≤ {f(DS['y_ileak_lim']*1e3, 1)} mA (ES1 da IEC 62368-1) ; atende também o limite antigo de {f(DS['y_ileak_60950']*1e3, 2)} mA da IEC 60950-1 porque a tolerância é ±10 % (com ±20 % daria {f(i_y/1.1*1.2*1e3, 3)} mA)"],
         f"corrente de toque de equipamento sem aterramento {R('IEC62368')}; capacitor Y1 {R('VIS_Y1')}",
         (OK if i_y <= DS["y_ileak_lim"] else AJ) + ".")


# ================================================================================================
def bloco_barramento():
    pt = sc["ponte"]
    i_pk_ntc = VPK_MAX / (10 + ent["R_SERIE"])
    bloco(3, "Retificador e barramento (BR1, C1)",
          "Converte a rede em tensão contínua (104–370 V) para o flyback. Sem C1 o barramento cairia a zero a cada semiciclo e a saída não se manteria.")
    item("BR1", "ponte GBU4J (4 A / 600 V)",
         "retificação de onda completa. Necessária.",
         [f"V<sub>RRM</sub> ≥ V<sub>pk</sub>/0,8 = {f(VPK_MAX, 0)}/0,8 = {VPK_MAX/0.8:.0f} V → **600 V** ({VPK_MAX/DS['br_vrrm']*100:.0f} % do nominal)",
          f"I<sub>med</sub> por diodo = {f(ent['protecoes']['ponte']['i_med_max'], 3)} A ; I<sub>pk</sub> = {f(ent['protecoes']['ponte']['i_pico_max'])} A ; pico de ligação {f(i_pk_ntc, 1)} A ≤ I<sub>FSM</sub> = {DS['br_ifsm']:.0f} A",
          f"P = 4·(V<sub>0</sub>·I<sub>med</sub> + r<sub>d</sub>·I<sub>rms</sub>²) = {f(pt['P'])} W → T<sub>j</sub> = T<sub>a</sub> + P·R<sub>θJA</sub> = 40 + {f(pt['P'])}·{DS['br_rthja']:.0f} = **{40+pt['P']*DS['br_rthja']:.0f} °C** (sem dissipador)"],
         f"pré-escolha pela tensão de bloqueio {R('A03')} com tensão ≤ 80 % (critério do projeto); I<sub>FSM</sub> acima do pico de ligação {R('VIS_GBU')}", OK + ".")
    vmin_c = 94.6
    c_min = PIN / (50 * (VPK_MIN ** 2 - vmin_c ** 2))
    i_lf = ent["pontos"]["90V_60Hz"]["i_cap_rms"]      # pior corrente de baixa frequência (90 V~, 60 Hz)
    ipr, ipa = fb["pontos"]["90V_100%"]["Ip_rms"], fb["pontos"]["90V_100%"]["Ip_avg"]
    i_hf = math.sqrt(ipr ** 2 - ipa ** 2)
    i_eq = math.sqrt(i_lf ** 2 + (i_hf / DS["ucy_kf"]) ** 2)
    item("C1", "150 µF / 400 V, 105 °C (Nichicon UCY)",
         "reservatório do barramento: mantém a tensão entre os picos da rede. Necessário.",
         [f"C ≥ P<sub>in</sub>/[f<sub>rede</sub>·(V<sub>pk</sub>² − V<sub>mín</sub>²)] = {f(PIN, 1)}/[50·({f(VPK_MIN, 1)}² − {f(vmin_c, 1)}²)] = **{c_min*1e6:.0f} µF** → 150 µF "
          f"({f(C1*1e6/PO, 1)} µF/W; a AN-4137 sugere 2–3 µF/W em entrada universal) {R('AN4137')}",
          f"Tensão: V<sub>pk</sub> = {f(VPK_MAX, 0)} V ≤ 400 V ({VPK_MAX/400*100:.0f} % do nominal; operação contínua até V<sub>R</sub>, Aula 03, slide 43)",
          f"vida (Aula 03, slide 39): com I/I<sub>R</sub> = {f(i_eq/DS['ucy_ir'])} e T<sub>A</sub> = 40 °C o ponto fica abaixo da curva de 200 000 h (L<sub>0</sub> do UCY = {DS['ucy_life']:.0f} h a 105 °C)",
          f"Corrente eficaz: da rede I<sub>LF</sub> = {f(i_lf)} A ; do chaveamento I<sub>HF</sub> = √(I<sub>p,rms</sub>² − I<sub>p,med</sub>²) = √({f(ipr, 3)}² − {f(ipa, 3)}²) = {f(i_hf)} A",
          f"Equivalente em 120 Hz: I<sub>eq</sub> = √(I<sub>LF</sub>² + (I<sub>HF</sub>/k<sub>f</sub>)²) = √({f(i_lf)}² + ({f(i_hf)}/{f(DS['ucy_kf'])})²) = **{f(i_eq)} A** ≤ I<sub>R</sub> = {f(DS['ucy_ir'])} A"],
         f"capacitância pelo vale adotado no projeto do T1; tensão nominal ≥ pico; corrente eficaz ≤ nominal com o multiplicador de frequência {R('A03', 'NCH')}",
         (OK if i_eq <= DS["ucy_ir"] else AJ) + f". {i_eq/DS['ucy_ir']*100:.0f} % da corrente nominal.")


# ================================================================================================
def bloco_partida():
    pa = uc["partida"]
    bloco(4, "Partida e alimentação do UC3845 (R3, R4, C5, C6, D4, R13, enrolamento auxiliar)",
          "Na ligação o UC3845 é alimentado pelo barramento através de R3 + R4, que carregam C5 até o limiar de partida (UVLO). "
          "Depois o enrolamento auxiliar do T1, retificado por D4, assume o VCC. É o arranjo do circuito de referência da TI reproduzido na Aula 07 "
          f"{R('TI_UC', 'A07')}.")
    rst = pa["R_start"]
    r_max = (VPK_MIN - DS["uc_on_max"]) / DS["uc_istart_max"]
    i_90 = (VPK_MIN - DS["uc_on"]) / rst
    p_264 = (VPK_MAX - 16) ** 2 / rst
    t_90_typ = pa["C_vcc"] * DS["uc_on"] / (i_90 - DS["uc_istart_typ"])
    t_90_max = pa["C_vcc"] * DS["uc_on"] / (i_90 - DS["uc_istart_max"])
    item("R3, R4", "2 × 82 kΩ / 1 W em série (164 kΩ)",
         "fornecem a corrente de partida ao C5 antes de o auxiliar existir. Sem eles o CI nunca liga. Dois em série dividem a tensão (373 V) e a potência.",
         [f"R<sub>start</sub> ≤ (V<sub>bulk,mín</sub> − V<sub>on,máx</sub>)/I<sub>start,máx</sub> = ({f(VPK_MIN, 1)} − {f(DS['uc_on_max'], 1)})/{f(DS['uc_istart_max']*1e3, 1)} mA = **{r_max/1e3:.0f} kΩ** → 164 kΩ",
          f"Corrente a 90 V~: I = ({f(VPK_MIN, 1)} − {f(DS['uc_on'], 1)})/164 k = {f(i_90*1e3)} mA > {f(DS['uc_istart_max']*1e3, 1)} mA",
          f"Tempo de partida a 90 V~: t = C5·V<sub>on</sub>/(I − I<sub>start</sub>) = 220 µ·{f(DS['uc_on'], 1)}/({f(i_90*1e3)} − {f(DS['uc_istart_typ']*1e3, 1)}) m = {f(t_90_typ, 1)} s (típ.) a {f(t_90_max, 1)} s (I<sub>start</sub> máx.) ; simulado {f(SIM['partida_90V']['t_uv'], 1)} s",
          f"Potência a 264 V~: P = (V<sub>pk</sub> − V<sub>CC</sub>)²/R = ({f(VPK_MAX, 0)} − 16)²/164 k = {f(p_264)} W → {f(p_264/2)} W por resistor ({p_264/2*100:.0f} % de 1 W) ; tensão por resistor {f(VPK_MAX/2, 0)} V ≤ {DS['pr01_v']:.0f} V"],
         f"I<sub>start,máx</sub> = {f(DS['uc_istart_max']*1e3, 1)} mA e V<sub>on</sub> = {f(DS['uc_on'], 1)} V ({f(DS['uc_on_max'], 1)} V máx.) da versão B {R('ON_UC', 'ST_UC')}; equação do resistor de partida {R('TI_UC')}; PR01 {R('RES')}",
         OK + ". Exige o UC3845**B** (I<sub>start</sub> ≤ 0,5 mA); partida lenta em 90 V~ é aceitável para o protótipo.")
    vccmin = SIM["partida_90V"]["vcc_min"]
    q_drop = pa["C_vcc"] * (DS["uc_on"] - vccmin)
    t_aux = q_drop / (DS["uc_icc_max"] + 17e-9 * FSW)
    c_min = (DS["uc_icc_max"] + 17e-9 * FSW) * t_aux / (DS["uc_on"] - DS["uc_off_max"]) if "uc_off_max" in DS else None
    item("C5", "220 µF / 35 V eletrolítico",
         "segura o VCC desde o liga do CI até o auxiliar assumir (o CI passa a consumir I<sub>CC</sub> + Q<sub>g</sub>·f<sub>s</sub> e o R<sub>start</sub> não dá conta). Também define o período do hiccup em curto. Necessário.",
         [f"Sustentação sem o auxiliar: t = C5·(V<sub>on</sub> − V<sub>off</sub>)/(I<sub>CC</sub> + Q<sub>g</sub>·f<sub>s</sub>) = 220 µ·({f(DS['uc_on'], 1)} − {f(DS['uc_off'], 1)})/({DS['uc_icc_max']*1e3:.0f} m + 17 n·{f(FSW/1e3, 1)} k) = **{f(pa['C_vcc']*(DS['uc_on']-DS['uc_off'])/(DS['uc_icc_max']+17e-9*FSW)*1e3, 1)} ms**",
          f"Simulação da partida a 90 V~ com carga plena: o VCC cai de {f(DS['uc_on'], 1)} V a {f(vccmin)} V antes do auxiliar assumir (queda de {f((DS['uc_on']-vccmin)*1e3, 0)} mV, {f(t_aux*1e3, 1)} ms de consumo): sobra {f(vccmin-DS['uc_off'])} V até o UVLO",
          f"Tensão: VCC ≤ {f(SIM['regime_264V_100pct']['vcc_avg'], 1)} V em regime → 35 V ({SIM['regime_264V_100pct']['vcc_avg']/35*100:.0f} %)"],
         f"capacitor de VCC dimensionado pela queda admissível entre V<sub>on</sub> e V<sub>off</sub> {R('TI_UC')}; tensão ≤ 80 % (critério do projeto)",
         OK + ". Atende com folga; um valor menor (47–100 µF) partiria mais rápido, mas foi mantido pela margem no ensaio (ver avaliação de simplificações).")
    item("C6", "100 nF X7R junto aos pinos 7 e 5",
         "desacoplamento de alta frequência do VCC: fornece os picos de 1 A do driver de gate, que o eletrolítico (indutância e RSE) não entrega. Necessário.",
         [f"ΔV no VCC por pulso de gate sem C6: Q<sub>g</sub>/C = 17 nC/100 nF = 0,17 V (com C6) ; o eletrolítico sozinho tem ~10–20 nH de laço"],
         f"capacitor cerâmico de 0,1 µF junto ao CI recomendado pelo fabricante {R('TI_UC', 'ON_UC')}", OK + ".")
    v_d4 = fb["vbulk_max"] * tr["Naux"] / tr["Np"] + SIM["regime_264V_100pct"]["vcc_avg"]
    item("D4", "UF4004 (400 V, ultrarrápido)",
         "retifica o enrolamento auxiliar (conduz junto com o secundário, durante a desmagnetização). Necessário.",
         [f"V<sub>R</sub> = V<sub>bulk,máx</sub>·N<sub>aux</sub>/N<sub>p</sub> + V<sub>CC</sub> = {f(fb['vbulk_max'], 0)}·{tr['Naux']}/{tr['Np']} + {f(SIM['regime_264V_100pct']['vcc_avg'], 1)} = **{f(v_d4, 0)} V** → 400 V ({v_d4/DS['uf4004_vrrm']*100:.0f} %)",
          f"t<sub>rr</sub> = {DS['uf_trr']*1e9:.0f} ns ≪ T<sub>s</sub> = {f(1e6/FSW, 1)} µs (diodo de 50/60 Hz, como o 1N4004, não serve)"],
         f"tensão ≤ 80 % (critério do projeto); recuperação rápida {R('VIS_UF')}", OK + ".")
    rows = pa["vcc_carga"]
    item("R13", "47 Ω",
         "limita o pico de dispersão que o auxiliar entrega ao C5. Com a saída em curto o auxiliar cai a ~1 V e, sem o pico, não sustenta o VCC: o CI desliga por UVLO e entra em hiccup. Sem R13 o pico de dispersão poderia manter o VCC e o curto ficaria permanente. Necessário.",
         [f"VCC ≈ V<sub>aux</sub> − V<sub>D4</sub> − I<sub>CC</sub>·R13/D<sub>2</sub> = {f(pa['V_aux_plato'], 1)} − 0,9 − I<sub>CC</sub>·47/D<sub>2</sub>",
          "; ".join(f"{r[0]} % de carga: {r[3]} V (I<sub>CC</sub> típ.) / {r[4]} V (máx.)" for r in rows),
          f"Simulado: {f(SIM['regime_264V_5pct']['vcc_avg'], 1)} V (264 V~, 5 %) e {f(SIM['regime_90V_5pct_icc17']['vcc_avg'], 1)} V (90 V~, 5 %, I<sub>CC</sub> = 17 mA) > V<sub>off</sub> + 1 V ; curto: hiccup confirmado (03_Simulacao, casos curto_*)"],
         f"VCC > UVLO + 1 V em carga leve e hiccup no curto {R('TI_UC', 'SIM')}", OK + ".")
    item("T1 (auxiliar)", f"N<sub>aux</sub> = {tr['Naux']} espiras",
         "gera o VCC em regime a partir da tensão de saída refletida.",
         [f"V<sub>aux</sub> = (V<sub>o</sub> + V<sub>F</sub>)·N<sub>aux</sub>/N<sub>s</sub> = (12 + 0,7)·{tr['Naux']}/{tr['Ns']} = **{f(pa['V_aux_plato'], 1)} V**",
          f"{f(DS['uc_off'], 1)} V + 1 V < VCC < {DS['uc_vcc_max']:.0f} V (máx. do CI) e < V<sub>GS,máx</sub> = {DS['q1_vgs_max']:.0f} V do Q1 (a saída do CI é o próprio VCC)"],
         f"{R('ON_UC', 'ST_Q1')}", OK + ".")


# ================================================================================================
def bloco_oscilador():
    o = uc["oscilador"]
    bloco(5, "Controlador, oscilador e referência (U1, R12, C4, C7)",
          "R12 (R<sub>T</sub>) e C4 (C<sub>T</sub>) fixam a frequência do oscilador; no UC3845 um flip-flop interno divide por 2 (f<sub>s</sub> = f<sub>osc</sub>/2) e limita a razão cíclica a < 50 %. "
          f"C7 estabiliza a referência de 5 V {R('TI_UC', 'ON_UC')}.")
    qg = sc["mosfet"]["dados"]["qg"]
    vcc_r = SIM["regime_264V_100pct"]["vcc_avg"]
    i_drv_pk = vcc_r / (uc["driver"]["R_G"] + uc["driver"]["R_drv_src"])
    item("U1", "UC3845BN (DIP-8), controlador PWM modo corrente",
         f"gera o PWM, lê a corrente do primário (CS), recebe o erro pelo COMP e aciona o gate do Q1. Necessário: o enunciado exige um dos CIs UC3845, FAN7554, UCC28712 ou NCP12400 {R('ENUN')}.",
         [f"Por que o UC3845 e não o UC3842/43/44: UVLO de {f(DS['uc_on'], 1)} V liga / {f(DS['uc_off'], 1)} V desliga (o 3842/3844 usa 16/10 V), "
          f"compatível com a partida por resistor e com o auxiliar de ≈ {f(uc['partida']['V_aux_plato'], 1)} V",
          f"Razão cíclica limitada a < 50 % pelo flip-flop interno (3844/3845): D do projeto = {f(tr['D']*100, 1)} % no pior caso, o que garante a desmagnetização do T1 a cada ciclo",
          f"Alimentação: V<sub>CC</sub> simulado em regime = {f(vcc_r, 1)} V ≤ {f(DS['uc_vcc_max'], 0)} V (máximo absoluto)",
          f"Driver: I<sub>pk</sub> ≈ V<sub>CC</sub>/(R<sub>7</sub> + R<sub>saída</sub>) = {f(vcc_r, 1)}/({f(uc['driver']['R_G'], 0)} + {f(uc['driver']['R_drv_src'], 0)}) = {f(i_drv_pk, 2)} A ≤ {f(DS['uc_iout_pk'], 1)} A",
          f"Potência do gate: P = Q<sub>g</sub>·V<sub>CC</sub>·f<sub>s</sub> = {f(qg*1e9, 0)} n·{f(vcc_r, 1)}·{f(FSW/1e3, 1)} k = {f(qg*vcc_r*FSW*1e3, 0)} mW",
          f"Consumo: P ≈ V<sub>CC</sub>·I<sub>CC</sub> + P<sub>gate</sub> = {f(vcc_r, 1)}·{f(DS['uc_icc_typ']*1e3, 0)} m + {f(qg*vcc_r*FSW*1e3, 0)} m = {f((vcc_r*DS['uc_icc_typ']+qg*vcc_r*FSW)*1e3, 0)} mW (DIP-8 sem dissipador)",
          f"Versão B: corrente de partida ≤ {f(DS['uc_istart_max']*1e3, 1)} mA, o que permite R3 + R4 = 164 kΩ (bloco 4)"],
         f"datasheets {R('TI_UC', 'ON_UC', 'ST_UC')}; Aula 07 (controle por corrente de pico) {R('A07')}",
         OK + ". Componente pedido no enunciado; os blocos 4 a 7 e 12 dimensionam o que fica em volta dele.",
         "UC3845BN")
    dmax = 0.5 * (1 - o["t_dead_ns"] * 1e-9 * o["f_osc"])
    item("R12, C4", "6,04 kΩ 1 % e 2,2 nF C0G",
         "definem f<sub>s</sub>. Necessários (sem eles o CI não oscila).",
         [f"f<sub>osc</sub> = 1,72/(R<sub>T</sub>·C<sub>T</sub>) = 1,72/(6,04 k·2,2 n) = {f(o['f_osc']/1e3, 1)} kHz → f<sub>s</sub> = f<sub>osc</sub>/2 = **{f(o['fsw']/1e3, 1)} kHz** (simulado {f(SIMR['220V_100pct']['fsw']/1e3, 1)} kHz)",
          f"R<sub>T</sub> = 6,04 kΩ ≥ {DS['uc_rt_min']/1e3:.0f} kΩ (validade da fórmula)",
          f"Tempo morto: t<sub>d</sub> = C<sub>T</sub>·ΔV/I<sub>dis</sub> = 2,2 n·1,6/{f(DS['uc_idis']*1e3, 1)} m = {o['t_dead_ns']:.0f} ns → D<sub>máx</sub> = 0,5·(1 − t<sub>d</sub>·f<sub>osc</sub>) = **{f(dmax*100, 1)} %** ≥ D do projeto ({f(tr['D']*100, 1)} % no vale de 90 V~)",
          "C0G porque a capacitância não varia com tensão e temperatura (X7R deslocaria a frequência)"],
         f"equação do oscilador {R('TI_UC')}; descarga e D<sub>máx</sub> {R('ON_UC')}", OK + ".")
    item("C7", "1 µF X7R no VREF",
         "estabiliza a referência de 5 V (que alimenta o pull-up do COMP e o oscilador) e absorve o ruído de comutação. Necessário (o fabricante exige).",
         [f"C ≥ 0,1 µF recomendado; 1 µF como no circuito de referência da TI ; carga no VREF: R14 + oscilador ≈ {f(5/cp['Rpu']*1e3+2, 1)} mA (R14 = {f(cp['Rpu']/1e3, 1)} kΩ) ≤ {DS['uc_vref_iload']*1e3:.0f} mA"],
         f"{R('TI_UC', 'ON_UC')}", OK + ".")


# ================================================================================================
def bloco_chave():
    m = sc["mosfet"]
    bloco(6, "Chave e acionamento (Q1, HS1, R7, D3, R8)",
          f"O UC3845 aciona o MOSFET diretamente pela saída totem-pole (±1 A), sem driver externo: fonte do MOSFET e terra do CI estão na mesma referência (circuito de comando básico não isolado da Aula 05 {R('A05')}).")
    item("Q1", "STF13N65M2 (650 V, 0,43 Ω, TO-220FP)",
         "interruptor do flyback. Necessário.",
         [f"V<sub>DS,máx</sub> calculado = V<sub>bulk,máx</sub> + V<sub>grampo</sub> = {f(sn['Vds_max_3pct'], 0)} V ({sn['Vds_max_3pct']/DS['q1_vdss']*100:.0f} % de 650 V) ; simulado {f(SIMR['264V_100pct']['vds_max'], 0)} V ({SIMR['264V_100pct']['vds_max']/DS['q1_vdss']*100:.0f} %)",
          f"I<sub>p</sub> = {f(fb['Ip_max'])} A ; I<sub>p,rms</sub> = {f(fb['Ip_rms_max'], 3)} A ≪ I<sub>D</sub> = {DS['q1_id']:.0f} A",
          f"P = P<sub>cond</sub> + P<sub>on</sub> + P<sub>off</sub> = {f(m['pior']['P_cond'])} + {f(m['pior']['P_on'])} + {f(m['pior']['P_off'])} = {f(m['pior']['P_total'])} W (264 V~)"],
         f"≤ 80 % da tensão em regime (critério do projeto; pré-escolha da Aula 03 {R('A03')}); dados {R('ST_Q1')}", OK + ".")
    tj = 40 + m["pior"]["P_total"] * (DS["q1_rthjc"] + 1.0 + DS["fk_rth"])
    tj_sem = 40 + m["pior"]["P_total"] * DS["q1_rthja"]
    item("HS1", "dissipador Fischer FK 224 SA 220",
         f"sem dissipador T<sub>j</sub> = T<sub>a</sub> + P·R<sub>θJA</sub> = 40 + {f(m['pior']['P_total'])}·{f(DS['q1_rthja'], 1)} = {tj_sem:.0f} °C, abaixo do limite de 0,8·T<sub>j,máx</sub> = 120 °C da Aula 02 (slide 71), mas com folga de só {120 - tj_sem:.0f} °C, que depende do t<sub>f</sub> estimado; com T<sub>a</sub> = 50 °C (gabinete) passaria do limite. Mantido por margem.",
         [f"T<sub>j</sub> = T<sub>a</sub> + P·(R<sub>θJC</sub> + R<sub>θCS</sub> + R<sub>θSA</sub>) = 40 + {f(m['pior']['P_total'])}·({f(DS['q1_rthjc'], 1)} + 1,0 + {f(DS['fk_rth'], 0)}) = **{tj:.0f} °C**"],
         f"Aula 02 (cálculo térmico) e R<sub>θSA</sub> do FK 224 {R('FIS')}",
         AJ + ". A temperatura atende, mas o catálogo da Fischer (pág. C 11) mostra o FK 224 como dissipador de encaixe em chapa, preso por lingueta de mola, sem furo M3 desenhado, "
         "e com variantes “220 1” e “220 2” (o PN da BOM está sem o sufixo). Conferir na peça comprada se ela prende o TO-220FP (mais grosso que o TO-220) e onde ficam as patas de solda antes de fabricar a placa.",
         "conferir variante e fixação do FK 224")
    vgs = SIM["regime_264V_100pct"]["vcc_avg"] - 1.5
    ig = vgs / (10 + DS["q1_rgint"])
    item("R7", "10 Ω",
         "limita o pico de corrente do driver e amortece a oscilação do laço de gate (indutância do laço + C<sub>iss</sub>). Sem ele o pico passaria de 1 A e o gate oscilaria. Necessário.",
         [f"I<sub>g,pk</sub> = (V<sub>OH</sub>)/(R7 + R<sub>g,int</sub>) = {f(vgs, 1)}/(10 + {f(DS['q1_rgint'], 1)}) = **{f(ig)} A** ≤ {f(DS['uc_iout_pk'], 1)} A (saída do UC3845)",
          f"t<sub>on</sub> ≈ Q<sub>g</sub>·(R7 + R<sub>g,int</sub>)/V<sub>OH</sub> = 17 n·{f(10+DS['q1_rgint'], 1)}/{f(vgs, 1)} = {17e-9*(10+DS['q1_rgint'])/vgs*1e9:.0f} ns ≪ t<sub>on,mín</sub> = {fb['ton_min_ns']:.0f} ns"],
         f"10 Ω no circuito de referência {R('TI_UC')}; Rg de ligar na Aula 05 {R('A05')}", OK + ".")
    item("D3", "1N4148 em antiparalelo com R7",
         "desvia R7 no desligamento (desliga mais rápido que liga, como os Rg1/Rg2 independentes da Aula 05): reduz a perda de desligamento, que é a maior do Q1. Não é obrigatório (o circuito funciona sem ele), mas reduz P<sub>off</sub>.",
         [f"t<sub>f</sub> efetivo com D3 = {m['pior']['tf_eff_ns']:.0f} ns ; P<sub>off</sub> = {f(m['pior']['P_off'])} W (sem D3 o caminho de descarga incluiria os 10 Ω e P<sub>off</sub> subiria ~40 %)",
          f"Pulso de descarga: I<sub>pk</sub> ≈ (V<sub>GS</sub> − V<sub>F</sub>)/(R<sub>sink</sub> + R<sub>g,int</sub>) = ({f(vgs, 1)} − 0,7)/(10 + {f(DS['q1_rgint'], 1)}) = {f((vgs-0.7)/(10+DS['q1_rgint']))} A por ~20 ns (0,13 % do período) ; "
          f"acima do pico repetitivo de {DS['d4148_ifrm']*1e3:.0f} mA do datasheet, mas abaixo do I<sub>FSM</sub>(1 µs) = {DS['d4148_ifsm_1us']:.0f} A, com corrente média de ~{f((vgs-0.7)/(10+DS['q1_rgint'])*20e-9*FSW*1e3, 1)} mA"],
         f"{R('A05', 'ON_4148')}", OK + ". Uso comum em drivers de gate; se quiser margem formal no pico repetitivo, trocar por um Schottky de 1 A (1N5819, DO-41: exige footprint de 10 mm).")
    item("R8", "10 kΩ gate–fonte",
         "mantém o gate descarregado quando o UC3845 está desligado (partida, UVLO): sem ele o gate flutuaria e o dv/dt do dreno (via C<sub>gd</sub>) poderia ligar o Q1. Necessário por segurança.",
         [f"P = V<sub>GS</sub>²·D/R = {f(vgs, 1)}²·0,44/10 k = {vgs**2*0.44/1e4*1e3:.0f} mW"],
         f"R<sub>bleeder</sub> = 10 kΩ no circuito de referência {R('TI_UC')}; resistor gate–fonte da Aula 05 {R('A05')}", OK + ".")


# ================================================================================================
def bloco_sensor():
    s = uc["sense"]
    bloco(7, "Sensor de corrente (R9, R10, R11, C3)",
          "No modo corrente o UC3845 desliga o MOSFET quando a tensão no resistor de fonte atinge o nível pedido pelo COMP (máx. 1 V): R9 ∥ R10 medem a corrente do primário e R11/C3 filtram o pico de ligação.")
    item("R9, R10", "2 × 0,68 Ω / 1 W em paralelo (0,34 Ω)",
         "convertem a corrente do primário em tensão para o pino CS e definem o limite de corrente (proteção de sobrecarga). Necessários.",
         [f"R<sub>s</sub> = V<sub>cs,mín</sub>/(1,25·I<sub>p</sub>) = {f(DS['uc_vcs_min'], 1)}/(1,25·{f(fb['Ip_max'])}) = {f(DS['uc_vcs_min']/(1.25*fb['Ip_max']), 3)} Ω → **0,34 Ω**",
          f"Limite: I<sub>lim</sub> = V<sub>cs</sub>/R<sub>s</sub> = {f(DS['uc_vcs_min'], 1)}–{f(DS['uc_vcs_max'], 1)}/0,34 = {f(DS['uc_vcs_min']/0.34)}–{f(DS['uc_vcs_max']/0.34)} A (+ atraso: até {f(s['i_lim_max'])} A) ≥ I<sub>p</sub> = {f(fb['Ip_max'])} A",
          f"P = I<sub>p,rms</sub>²·R<sub>s</sub> = {f(fb['Ip_rms_max'], 3)}²·0,34 = {f(s['P_RS'])} W → {f(s['P_RS']/2)} W por resistor (1 W)",
          f"Simulado (220 V~): V<sub>cs,pk</sub> = {f(SIMR['220V_100pct']['vcs_max'])} V < {f(DS['uc_vcs_min'], 1)} V"],
         f"R<sub>s</sub> = V<sub>cs</sub>/I<sub>pk</sub> {R('TI_UC')}; limiar 0,9–1,1 V {R('ON_UC', 'ST_UC')}", OK + ".")
    item("R11, C3", "1 kΩ e 100 pF C0G",
         "filtro RC do pino CS: o UC3845 não tem apagamento de borda e o pico de ligação (descarga de C<sub>oss</sub> e das capacitâncias do T1) desligaria o MOSFET logo no início. Necessário.",
         [f"τ = R11·C3 = 1 k·100 p = **{s['tau_ns']:.0f} ns** ; ≥ duração do pico (~50–100 ns) e ≤ t<sub>on,mín</sub>/2 = {fb['ton_min_ns']/2:.0f} ns",
          f"Atraso extra no limite: ΔI = (V<sub>bulk</sub>/L<sub>p</sub>)·τ = ({f(fb['vbulk_max'], 0)}/{f(tr['Lp_real']*1e6, 0)} µ)·100 n = {f(fb['vbulk_max']/tr['Lp_real']*s['tau_ns']*1e-9, 2)} A (incluído na faixa do limite)"],
         f"filtro RC no CS recomendado pelo fabricante {R('TI_UC', 'ON_UC')}", OK + ". Ajuste fino na bancada (TP8).")


# ================================================================================================
def bloco_grampo():
    bloco(8, "Grampeamento RCD (D2, R5, R6, C2)",
          f"Quando o Q1 desliga, a energia da indutância de dispersão do T1 não passa ao secundário e geraria um pico destrutivo no dreno. O grampo RCD a recolhe em C2 e a dissipa em R5 ∥ R6. "
          f"Exigido pelo enunciado {R('ENUN')} e apresentado na Aula 07 {R('A07')}; equações da AN-4147 {R('AN4147')}.")
    llk = 0.02 * tr["Lp_real"]; vc = sn["K_CLAMP"] * tr["Vr"]
    p_sn = 0.5 * llk * tr["Ip_real"] ** 2 * FSW * vc / (vc - tr["Vr"])
    r_sn = vc ** 2 / p_sn; c_sn = 1 / (0.1 * 9e3 * FSW)
    item("R5, R6", "2 × 18 kΩ / 3 W em paralelo (9 kΩ)",
         f"dissipam a energia da dispersão. Sem o grampo o pico passaria de {SIM['sem_snubber_264V']['vds_max']:.0f} V (simulado sem snubber, 264 V~) e destruiria o Q1. Necessários.",
         [f"V<sub>c</sub> = 1,8·V<sub>r</sub> = 1,8·{f(tr['Vr'], 1)} = {f(vc, 0)} V",
          f"P = ½·L<sub>lk</sub>·I<sub>p</sub>²·f<sub>s</sub>·V<sub>c</sub>/(V<sub>c</sub> − V<sub>r</sub>) = ½·{f(llk*1e6, 1)} µ·{f(tr['Ip_real'])}²·{f(FSW/1e3, 1)} k·{f(vc, 0)}/({f(vc, 0)} − {f(tr['Vr'], 1)}) = **{f(p_sn)} W** (L<sub>lk</sub> = 2 %)",
          f"R = V<sub>c</sub>²/P = {f(vc, 0)}²/{f(p_sn)} = **{f(r_sn/1e3, 1)} kΩ** → 9 kΩ (2 × 18 kΩ)",
          f"Por resistor: {f(sn['P_2pct']/2)} W (L<sub>lk</sub> 2 %) a {f(sn['P_3pct']/2)} W (3 %) em regime; {f(sn['P_lim']/2)} W no pior caso de sobrecarga no limite de corrente → 3 W"],
         f"{R('AN4147', 'A07')}", OK + f". No pior caso de sobrecarga contínua cada resistor chega a {sn['P_lim']/2/3*100:.0f} % de 3 W (montar afastado da placa).")
    item("C2", "22 nF / 630 V polipropileno",
         "absorve a energia de cada pulso com pouca variação de tensão. Necessário.",
         [f"C ≥ 1/(ΔV<sub>c</sub>/V<sub>c</sub>·R·f<sub>s</sub>) = 1/(0,1·9 k·{f(FSW/1e3, 1)} k) = **{c_sn*1e9:.0f} nF** → 22 nF (ondulação de 8 %)",
          f"Tensão: V<sub>c</sub> ≤ {f(sn['Vc_3pct'], 0)} V ≪ 630 V ; polipropileno pela corrente de pulso (Aula 03)"],
         f"{R('AN4147', 'A03')}", OK + ".")
    item("D2", "UF4007 (1000 V, 75 ns)",
         "conduz só durante o pico de dispersão. Necessário.",
         [f"V<sub>R</sub> = V<sub>bulk,máx</sub> + V<sub>c</sub> = {f(fb['vbulk_max'], 0)} + {f(sn['Vc_3pct'], 0)} = **{f(fb['vbulk_max']+sn['Vc_3pct'], 0)} V** ({(fb['vbulk_max']+sn['Vc_3pct'])/DS['uf4007_vrrm']*100:.0f} % de 1000 V)",
          f"I<sub>pk</sub> = I<sub>p</sub> = {f(tr['Ip_real'])} A por ~200 ns ; recuperação rápida (t<sub>rr</sub> = {DS['uf4007_trr']*1e9:.0f} ns) para não devolver carga ao dreno"],
         f"{R('VIS_UF', 'A03')}", OK + ".")


# ================================================================================================
def bloco_trafo():
    bloco(9, "Transformador T1 (E-30/15/14, 30/5/7 espiras)",
          f"Armazena energia durante t<sub>on</sub> e a entrega ao secundário em t<sub>off</sub>, com isolação reforçada entre primário e secundário. Projeto pelo método da Aula 04C {R('A04C')}; dados do núcleo {R('THO')}.")
    item("T1", "Lp = 299 µH, Np/Ns/Naux = 30/5/7, entreferro 0,46 mm",
         "elemento magnético do flyback. Necessário.",
         [f"A<sub>e</sub>A<sub>w</sub> ≥ 1,1·P<sub>o</sub>·10⁴/(k<sub>w</sub>·k<sub>p</sub>·J·f<sub>s</sub>·B) = {f(tr['AeAw_min'], 3)} cm⁴ ≤ {f(tr['AeAw'], 2)} cm⁴ (E-30/15/14)",
          f"n = N<sub>p</sub>/N<sub>s</sub> = 30/5 = {f(tr['n_real'], 1)} → V<sub>r</sub> = n·(V<sub>o</sub> + V<sub>F</sub>) = {f(tr['Vr'], 1)} V",
          f"L<sub>p</sub> = V<sub>bulk,mín</sub>·D<sub>máx</sub>/(I<sub>p</sub>·f<sub>s</sub>) = {f(fb['Lp_calc']*1e6, 1)} µH → 299 µH ; l<sub>g</sub> = µ<sub>0</sub>·N<sub>p</sub>²·A<sub>e</sub>/L<sub>p</sub> = {f(tr['lg_mm'], 2)} mm",
          f"B<sub>pk</sub> = L<sub>p</sub>·I<sub>p</sub>/(N<sub>p</sub>·A<sub>e</sub>) = {f(tr['B_real'], 3)} T ; no limite de corrente {f(tr['B_lim_Ae'], 2)} T (A<sub>e</sub>) / {f(tr['B_lim_Amin'], 2)} T (A<sub>mín</sub>) < {f(DS['ip12r_bsat100'], 2)} T. A Thornton publica a curva B×H do IP12R só a 23 °C (≈ 0,50 T) e a 80 °C (≈ {f(DS['ip12r_b80'], 3)} T a 10 Oe); os {f(DS['ip12r_bsat100'], 2)} T a 100 °C são extrapolação (o núcleo opera a ~{40+tr['dT']:.0f} °C)",
          f"MCD no vale de 90 V~: D + D<sub>2</sub> = {f(tr['D_mais_D2'], 3)} < 1 ; K<sub>ocup</sub> = {f(tr['Kocup'], 2)} ; ΔT = {f(tr['dT'], 0)} °C ; fios 23 AWG (≤ 2Δ = {f(tr['d_max_cm']*10, 2)} mm)"],
         f"{R('A04C', 'THO')}", OK + ". Medir L<sub>p</sub> e ajustar o entreferro na montagem; o carretel do catálogo Thornton (CE-30/15/14) não tem pinos: medir o carretel comprado antes de fabricar a placa.",
         "medir carretel e Lp")


# ================================================================================================
def bloco_retificador_saida():
    d = sc["diodo"]
    bloco(10, "Retificador de saída (D1, HS2, R15, C9)",
          "D1 conduz a corrente do secundário durante a desmagnetização; R15–C9 amortecem a oscilação da dispersão com a capacitância do diodo quando ele bloqueia.")
    item("D1", "STPS20150CT (Schottky 2 × 10 A, 150 V)",
         "retificador do secundário. Schottky porque não tem recuperação reversa (Aula 02) e tem V<sub>F</sub> baixo. Necessário.",
         [f"V<sub>R</sub> = V<sub>bulk,máx</sub>/n + V<sub>o</sub> = {f(fb['vbulk_max'], 0)}/6 + 12 = {f(fb['Vd_rev_max'], 1)} V ; simulado com a oscilação: {f(-SIMR['264V_100pct']['vd_min'], 0)} V → **{-SIMR['264V_100pct']['vd_min']/DS['d1_vrrm']*100:.0f} % de 150 V**",
          f"I<sub>F,med</sub> = 3 A ; I<sub>s,rms</sub> = {f(fb['Is_rms_max'])} A ; I<sub>s,pk</sub> = {f(fb['Is_pk_max'], 1)} A ≤ {DS['d1_ifav']:.0f} A (2 × 10 A)",
          f"P = V<sub>TO</sub>·I<sub>F</sub> + r<sub>d</sub>·I<sub>rms</sub>² = {f(DS['d1_vto'])}·3 + {f(DS['d1_rd'], 4)}·{f(fb['Is_rms_max'])}² = **{f(DS['d1_vto']*3 + DS['d1_rd']*fb['Is_rms_max']**2)} W**"],
         f"tensão ≤ 80 % (critério do projeto); modelo de perdas do fabricante {R('ST_D1')}", OK + ".")
    pd = DS["d1_vto"] * 3 + DS["d1_rd"] * fb["Is_rms_max"] ** 2
    tj = 40 + pd * (DS["d1_rthjc"] + 1.5 + DS["fk_rth"])
    item("HS2", "dissipador FK 224 com mica (aba = +12 V)",
         f"sem dissipador T<sub>j</sub> = 40 + {f(pd)}·{DS['d1_rthja']:.0f} = {40+pd*DS['d1_rthja']:.0f} °C. Necessário.",
         [f"T<sub>j</sub> = 40 + {f(pd)}·({f(DS['d1_rthjc'], 1)} + 1,5 + {f(DS['fk_rth'], 0)}) = **{tj:.0f} °C** ≤ 0,8·175 = 140 °C (Aula 02, slide 71)"],
         f"{R('ST_D1', 'FIS')}", OK + ". Mesma ressalva de fixação do FK 224 (ver HS1); a aba do D1 é o catodo: mica e bucha.")
    rc = sn["rc_diodo"]
    item("R15, C9", "15 Ω / 2 W e 2,2 nF / 250 V PP",
         "amortecem a oscilação (~14 MHz) entre a dispersão refletida e a capacitância do diodo. Sem eles o pico reverso no D1 sobe e a EMI irradiada aumenta. Recomendados.",
         [f"Projeto original: C<sub>j</sub> ≈ 800 pF (2 × 400 pF, medido a baixa tensão) → R = √(L<sub>lk,s</sub>/C<sub>j</sub>) = √(166 n/800 p) = 14 Ω → 15 Ω ; C ≈ 3·C<sub>j</sub> → 2,2 nF",
          f"Com a curva do datasheet, C<sub>j</sub> a ~75 V ≈ 2 × {DS['d1_cj']*1e12:.0f} pF = {2*DS['d1_cj']*1e12:.0f} pF (mais a capacitância do enrolamento): o R ótimo seria √(166 n/{2*DS['d1_cj']*1e12:.0f} p) ≈ {math.sqrt(166e-9/(2*DS['d1_cj'])):.0f} Ω. "
          f"O RC adotado é mais capacitivo que o necessário (perde mais), mas amortece: o pico simulado no D1 fica {f(-SIMR['264V_100pct']['vd_min'] - fb['Vd_rev_max'], 0)} V acima do valor sem oscilação",
          f"P<sub>R</sub> ≈ C·V<sub>D,rev</sub>²·f<sub>s</sub> = 2,2 n·{f(fb['Vd_rev_max'], 1)}²·65 k = {f(rc['P'])} W em 264 V~ (simulado: {f(CAD['264V_100pct']['p_r15'])} W) ≤ 2 W. Entra no orçamento de perdas",
          f"V<sub>C9</sub> ≤ {f(-SIMR['264V_100pct']['vd_min'], 0)} V ≤ 250 V"],
         f"{R('TODD', 'AN4137')}", OK + ".")


# ================================================================================================
def bloco_filtro_saida():
    bloco(11, "Filtro de saída (C10–C12, L2, C13, J2)",
          f"O banco C10–C12 absorve a corrente pulsada do secundário; o pós-filtro L2–C13 tira os picos de comutação que a RSE do banco deixa passar. Critérios da Aula 03 {R('A03')}.")
    ic = fb["Ic_rms_max"]
    item("C10, C11, C12", "3 × 1000 µF / 25 V Rubycon ZLH",
         "filtro principal: sem eles a saída seria pulsada. Necessários; três em paralelo pela corrente eficaz e pela RSE.",
         [f"C ≥ I<sub>o</sub>·(1 − D<sub>2</sub>)·T<sub>s</sub>/ΔV = {f(sd['c_min']*1e6, 0)} µF ≤ 3000 µF",
          f"RSE ≤ ΔV/I<sub>s,pk</sub> → {f(sd['esr_max']*1e3, 1)} mΩ ; banco: {f(DS['zlh1000_z']*1e3, 0)}/3 = {f(DS['zlh1000_z']/3*1e3, 1)} mΩ → ΔV<sub>1</sub> = {f(sd['dv1']*1e3, 0)} mV",
          f"I<sub>C,rms</sub> = {f(ic)} A ≤ 3·{f(DS['zlh1000_ir'])} = {f(3*DS['zlh1000_ir'])} A ({ic/(3*DS['zlh1000_ir'])*100:.0f} %)",
          f"Tensão 25 V ≥ 2·V<sub>o</sub> ; vida (Aula 03, slide 39): com I/I<sub>R</sub> = {f(ic/(3*DS['zlh1000_ir']))} e T<sub>A</sub> = 40 °C o ponto fica abaixo da curva de 200 000 h (L<sub>0</sub> do ZLH = {DS['zlh_life']:.0f} h a 105 °C)"],
         f"{R('A03', 'RUB')}", OK + ".")
    item("L2, C13", "3,3 µH (RLB0914) e 470 µF / 25 V (ZLH)",
         f"pós-filtro LC. Pela conta de RSE o banco sozinho dá {f(sd['dv1']*1e3, 0)} mV, já abaixo da meta de 120 mV; o LC reduz para {f(sd['dv_out']*1e3, 1)} mV e corta os picos de comutação (que a conta não mostra). Opcional: placa prevê montar ou jumpear (avaliação de simplificações).",
         [f"f<sub>c</sub> = 1/(2π·√(L·C)) = 1/(2π·√(3,3 µ·470 µ)) = **{f(sd['fc']/1e3, 2)} kHz** ≤ f<sub>s</sub>/10 ; atenuação em 65 kHz = {f(sd['att_dB'], 0)} dB",
          f"L2: I<sub>rms</sub> = 3 A ≤ {f(DS['rlb_irms'], 1)} A ; I<sub>sat</sub> = {f(DS['rlb_isat'], 1)} A ; P = I²·DCR = 3²·{f(DS['rlb_dcr']*1e3, 0)} m = {f(9*DS['rlb_dcr'])} W"],
         f"{R('A03', 'BOU', 'RUB')}", OK + ". Medir o ripple com e sem L2/C13 na bancada.")
    item("J2", "borne MKDS 1,5/2-5,08", "conexão da carga.",
         [f"I = 3 A ≤ {f(DS['phx_i'], 1)} A"], f"{R('PHX')}", OK + ".")


# ================================================================================================
def bloco_realimentacao():
    bloco(12, "Realimentação isolada (U2, R16, R17, R18, C14, R19, R20, U3, R14, C8)",
          "O TL431 compara a saída dividida com 2,495 V e controla a corrente do LED do opto; o transistor do opto puxa o pino COMP do UC3845 para baixo contra o pull-up R14. "
          f"O pino VFB está aterrado: o amplificador de erro interno fica saturado em nível alto e fornece corrente ao COMP, que o opto também precisa absorver {R('ON_UC')}. Exigido pelo enunciado (malha fechada) {R('ENUN')}.")
    vo = cp["vo_real"] + DS["tl_iref_max"] / 2 * cp["Ra"]
    item("R16, R17", "9,53 kΩ e 2,49 kΩ (1 %)",
         "divisor que define V<sub>o</sub>. Necessários.",
         [f"V<sub>o</sub> = V<sub>ref</sub>·(1 + R16/R17) + I<sub>ref</sub>·R16 = 2,495·(1 + 9,53/2,49) + {DS['tl_iref_max']/2*1e6:.0f} µ·9,53 k = **{f(vo, 3)} V** (simulado {f(SIMR['220V_100pct']['vo_avg'], 2)} V)",
          f"Faixa com V<sub>ref</sub> {f(DS['tl_vref_min'], 3)}–{f(DS['tl_vref_max'], 3)} V e resistores 1 %: {f(DS['tl_vref_min']*(1+9.53*0.99/(2.49*1.01)), 2)}–{f(DS['tl_vref_max']*(1+9.53*1.01/(2.49*0.99)), 2)} V",
          f"Corrente do divisor {f(12/(9.53e3+2.49e3)*1e3, 2)} mA ≫ I<sub>ref</sub> = {DS['tl_iref_max']*1e6:.0f} µA ; os mesmos valores do circuito de referência da TI (9,53 k / 2,49 k)"],
         f"{R('TI_431', 'TI_UC')}", OK + ".")
    # ---- corrente do LED: disponivel x necessaria ----
    R19, R20, R14, C8 = cp["Rled"], cp["R_bias"], cp["Rpu"], cp["Cp"]
    vf = DS["led_vf_max"]
    ctr_ef = DS["ctr_a_min"] * DS["ctr_rel_2mA"] * DS["ctr_envelhec"]
    vcomp = DS["uc_comp_skip"]

    def disp(r19):
        return (cp["vo_real"] - DS["tl_vref"] - vf) / r19 - vf / R20

    def nec(r14):
        return ((DS["uc_vref"] - vcomp) / r14 + DS["uc_isrc_max"]) / ctr_ef

    ANT = dict(R14=4.7e3, R19=2.74e3, C8=1e-9)          # valores da rev. B1 antes desta verificacao
    i_nec_ant, i_disp_ant = nec(ANT["R14"]), disp(ANT["R19"])
    vo_pior = DS["tl_vref"] + vf + ANT["R19"] * (i_nec_ant + vf / R20)
    i_disp, i_nec = disp(R19), nec(R14)
    folga = i_disp / i_nec
    ctr_txt = (f"CTR efetivo mínimo = CTR<sub>mín,rank A</sub>·CTR<sub>rel</sub>(I<sub>F</sub> baixo)·envelhecimento = {f(DS['ctr_a_min'], 2)}·{f(DS['ctr_rel_2mA'], 2)}·{f(DS['ctr_envelhec'], 2)} = **{f(ctr_ef, 2)}** "
               f"(CTR relativo da curva do modelo PC817 calibrado para o rank A: 0,82 a 5 mA e 0,68 a 2 mA; envelhecimento e temperatura: margem adotada)")
    calc = [f"Com VFB aterrado o amplificador de erro do UC3845 fica saturado em nível alto e **fornece** corrente ao COMP: −0,5 mA mín., −1,0 mA típ. (onsemi/ST), sem máximo no datasheet. "
            f"O fototransistor tem que absorver essa corrente mais a do pull-up para baixar o COMP até {f(vcomp, 1)} V (carga mínima)",
            ctr_txt,
            f"**Valores anteriores** (R14 = 4,7 kΩ, R19 = 2,74 kΩ, C8 = 1 nF): I<sub>C</sub> = (V<sub>REF</sub> − V<sub>COMP</sub>)/R14 + I<sub>AE</sub> = ({f(DS['uc_vref'], 1)} − {f(vcomp, 1)})/4,7 k + {f(DS['uc_isrc_max']*1e3, 1)} m = {f(((DS['uc_vref']-vcomp)/ANT['R14'] + DS['uc_isrc_max'])*1e3)} mA → I<sub>LED,nec</sub> = {f(i_nec_ant*1e3)} mA ; "
            f"I<sub>LED,disp</sub> = (V<sub>o</sub> − V<sub>KA,mín</sub> − V<sub>F</sub>)/R19 − V<sub>F</sub>/R20 = ({f(cp['vo_real'])} − {f(DS['tl_vref'], 3)} − {f(vf, 1)})/2,74 k − {f(vf, 1)}/1 k = {f(i_disp_ant*1e3)} mA → "
            f"**folga {f(i_disp_ant/i_nec_ant)}**: com CTR mínimo a saída sobe até o LED ter corrente suficiente (≈ {f(vo_pior, 1)} V pela conta)",
            f"Simulação com modelos dos fabricantes (264 V~, 5 % de carga, opto calibrado no CTR mínimo do rank A): valores anteriores → **V<sub>o</sub> = {f(DS['sim_vo_ant'], 2)} V** (fora de regulação); valores novos → **{f(DS['sim_vo_novo'], 2)} V** ; com CTR do rank B (1,9) os dois regulam ({f(DS['sim_vo_novoB'], 2)} V)",
            f"**Valores adotados** (R14, R19 e C8 escalados juntos: o ganho do opto CTR·R14/R19 e o polo R14·C8 ficam iguais, então a malha e as margens não mudam): "
            f"I<sub>C</sub> = ({f(DS['uc_vref'], 1)} − {f(vcomp, 1)})/{f(R14/1e3, 1)} k + {f(DS['uc_isrc_max']*1e3, 1)} m = {f(((DS['uc_vref']-vcomp)/R14 + DS['uc_isrc_max'])*1e3)} mA → I<sub>LED,nec</sub> = {f(i_nec*1e3)} mA ; "
            f"I<sub>LED,disp</sub> = ({f(cp['vo_real'])} − {f(DS['tl_vref'], 3)} − {f(vf, 1)})/{R19:.0f} − {f(vf, 1)}/1 k = {f(i_disp*1e3)} mA → **folga {f(folga)}**",
            f"R14/R19 = {f(R14/R19, 3)} (antes {f(ANT['R14']/ANT['R19'], 3)}) ; polo do COMP 1/(2π·R14·C8) = {f(1/(2*math.pi*R14*C8)/1e3, 1)} kHz (antes {f(1/(2*math.pi*ANT['R14']*ANT['C8'])/1e3, 1)} kHz) ; "
            f"VREF fornece até {f(5/R14*1e3, 1)} mA (≤ 20 mA) ; P<sub>R19</sub> = ({f(cp['vo_real']-DS['tl_vref'], 1)})²/{R19:.0f} = {(cp['vo_real']-DS['tl_vref'])**2/R19*1e3:.0f} mW ; I<sub>F</sub> ≤ {f(i_disp*1e3, 1)} mA ≪ 50 mA"]
    item("R19, R14, C8", f"{R19:.0f} Ω, {f(R14/1e3, 1)} kΩ, {f(C8*1e9, 1)} nF (corrigidos)",
         "R19 define a corrente do LED (e o ganho do opto, CTR·R14/R19); R14 é o pull-up do COMP a partir do VREF; C8 com R14 faz o polo de alta frequência e filtra o ruído no COMP. Necessários.",
         calc,
         f"V<sub>F</sub> e ranks de CTR {R('LTV')}; corrente de fonte do amplificador de erro e ligação do opto no COMP {R('ON_UC', 'TI_UC')}; I<sub>KA</sub> {R('TI_431')}; R<sub>LED,máx</sub> {R('TND381')}; simulação {R('SIM')}",
         (OK if folga >= 1.25 else AJ) + ". Corrigido nesta verificação (antes: 4,7 kΩ / 2,74 kΩ / 1 nF).",
         "corrigido: R14 4,7k→1,5k, R19 2,74k→866, C8 1n→3,3n")
    VERIF["opto"] = dict(i_disp=i_disp, i_nec=i_nec, folga=folga, i_disp_ant=i_disp_ant, i_nec_ant=i_nec_ant, folga_ant=i_disp_ant / i_nec_ant, vo_pior_ant=vo_pior, ctr_ef=ctr_ef)
    ika_min = DS["led_vf_min"] / R20
    item("R20", "1 kΩ em paralelo com o LED",
         "garante a corrente mínima de regulação do TL431 mesmo quando o LED quase não conduz (plena carga, CTR alto). Sem ele o TL431 sairia de regulação em plena carga. Necessário.",
         [f"I<sub>KA</sub> ≥ V<sub>F,mín</sub>/R20 = {f(DS['led_vf_min'], 1)}/1 k = **{f(ika_min*1e3, 2)} mA** ≥ I<sub>mín,máx</sub> = {f(DS['tl_imin_max']*1e3, 1)} mA e ≥ {f(DS['tl_ika_rec']*1e3, 0)} mA recomendado (+ a corrente do LED)"],
         f"R<sub>bias</sub> = V<sub>F</sub>/I<sub>KA,mín</sub>; 1 kΩ no circuito de referência da TI {R('TI_431', 'TI_UC')}", OK + ".")
    item("R18, C14", "21,5 kΩ e 270 nF (filme)",
         "compensador tipo 2 no TL431: integrador (erro estático nulo) com zero sobre o polo da carga. Necessários para a estabilidade.",
         [f"f<sub>z</sub> = 1/(2π·R18·C14) = 1/(2π·21,5 k·270 n) = **{f(cp['fz'], 1)} Hz** ≈ polo da carga plena (26,5 Hz)",
          "Margens (compensador.py): " + " ; ".join(f"{k.replace('carga', '').replace('_ctr', ' %, CTR ').replace('.', ',')}: f<sub>c</sub> {f(v['fc']/1e3, 2)} kHz, MF {v['pm']:.0f}°, MG {v['gm']:.0f} dB" for k, v in cp["margens"].items()),
          "Filme (e não X7R): a capacitância não cai com tensão e temperatura, então f<sub>z</sub> não se desloca"],
         f"MF ≥ 45° e MG ≥ 6 dB {R('TI_431', 'A03')}", OK + ".")
    item("U2", "TL431ACLP (±1 %)", "referência e amplificador de erro do secundário. Necessário.",
         [f"V<sub>ref</sub> = {f(DS['tl_vref_min'], 3)}–{f(DS['tl_vref_max'], 3)} V ; V<sub>KA</sub> ≤ V<sub>o</sub> = 12 V ≤ 36 V ; I<sub>KA</sub> ≤ {f((cp['vo_real']-DS['tl_vref'])/R19*1e3+1.2, 1)} mA ≪ 100 mA"],
         f"{R('TI_431')}", OK + ".")
    item("U3", "LTV-817M rank A (CTR 80–160 %, 0,4\")",
         "isola o sinal de erro entre secundário e primário. Rank A para limitar o ganho (com o rank B, CTR até 2,6, a margem de ganho cai a 5 dB); opção M (terminais de 10,16 mm) para a distância de 6,4 mm entre primário e secundário.",
         [f"Isolação {DS['ltv_viso']:.0f} V<sub>rms</sub> ; I<sub>F</sub> ≤ {f(i_disp*1e3, 1)} mA ≪ {DS['ltv_ifmax']*1e3:.0f} mA ; V<sub>CEO</sub> = {DS['ltv_vceo']:.0f} V ≥ 5 V"],
         f"{R('LTV', 'IPC2221')}", OK + ".")


def e96(x):
    E96 = [1.00, 1.02, 1.05, 1.07, 1.10, 1.13, 1.15, 1.18, 1.21, 1.24, 1.27, 1.30, 1.33, 1.37, 1.40, 1.43, 1.47, 1.50, 1.54, 1.58, 1.62, 1.65, 1.69, 1.74, 1.78, 1.82, 1.87, 1.91, 1.96, 2.00, 2.05, 2.10, 2.15, 2.21, 2.26, 2.32, 2.37, 2.43, 2.49, 2.55, 2.61, 2.67, 2.74, 2.80, 2.87, 2.94, 3.01, 3.09, 3.16, 3.24, 3.32, 3.40, 3.48, 3.57, 3.65, 3.74, 3.83, 3.92, 4.02, 4.12, 4.22, 4.32, 4.42, 4.53, 4.64, 4.75, 4.87, 4.99, 5.11, 5.23, 5.36, 5.49, 5.62, 5.76, 5.90, 6.04, 6.19, 6.34, 6.49, 6.65, 6.81, 6.98, 7.15, 7.32, 7.50, 7.68, 7.87, 8.06, 8.25, 8.45, 8.66, 8.87, 9.09, 9.31, 9.53, 9.76]
    dec = 10 ** math.floor(math.log10(x))
    return min((v * dec for v in E96 + [10.0]), key=lambda v: abs(math.log(v / x)))


def e12c(x):
    E12 = [1.0, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2]
    dec = 10 ** math.floor(math.log10(x))
    return min((v * dec for v in E12 + [10.0]), key=lambda v: abs(math.log(v / x)))


VERIF = {}


def fecha():
    linhas = ["## Resumo", "", "| Bloco | Componentes | Situação | Ação |", "|---|---|---|---|"]
    for b, refs, sit, nota in SUM:
        linhas.append(f"| {b} | {refs} | {sit} | {nota or '—'} |")
    n_aj = sum(1 for s in SUM if s[2].startswith("⚠") or s[2].startswith("✗"))
    linhas += ["", f"{len(SUM)} itens verificados; {n_aj} com ajuste."]
    txt = "\n".join(OUT).replace("SUMARIO_AQUI", "\n".join(linhas))
    txt += "\n## Referências\n\n" + "\n".join(f"{n}. {t}" for n, t in sorted(REF.values())) + "\n"
    (RES / "VERIFICACAO_POR_BLOCO.md").write_text(txt, encoding="utf-8")
    # versao para o apendice do relatorio (marcador {{verificacao}} trocado pelo build.py)
    import re
    rel = txt.split("\n", 2)[2]                                       # sem o titulo de nivel 1
    rel = rel.replace("## Resumo", "### A.0 Resumo").replace("## Referências", "### Referências deste apêndice")
    rel = re.sub(r"^## (\d+)\. ", r"### A.\1 ", rel, flags=re.M)
    (ROOT / "06_Relatorio/tabelas/verificacao.md").write_text(rel, encoding="utf-8")
    save("memorial", dict(blocos=MEM, referencias=[dict(n=n, texto=t) for n, t in sorted(REF.values())]))
    save("verificacao", dict(itens=[dict(bloco=b, refs=r, situacao=s, acao=n) for b, r, s, n in SUM], **VERIF))
    print(txt[:3000])
    print(f"... {len(txt)} caracteres -> resultados/VERIFICACAO_POR_BLOCO.md")


if __name__ == "__main__":
    main()
