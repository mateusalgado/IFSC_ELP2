"""Projeto fisico do transformador flyback - 14 passos da Aula 04C (Barbi).

Nucleos Thornton (tabela da aula; E-30/14 conferido no catalogo NEE-30/15/14) e fios AWG (tabela de Barbi,
rho a 20 C; rho a 100 C = 1,336 x). Saida: resultados/trafo.json, assets/trafo_nucleos.png

Rev. B1 (23/11/2026): nucleo adotado E-30/14 (NEE-30/15/14, o nucleo disponivel). Alem dos 14 passos da aula,
verifica B no limite de corrente do UC3845 na secao minima do nucleo (A_min) e fixa Lp no valor da rev. B1
(299,4 uH) para que limite de corrente, snubber, compensador e simulacoes continuem validos.
"""
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from params import *
from uc3845 import V_CS_TH_MAX, T_CS_DELAY_MAX, R_CS_FILT, C_CS_FILT, B_SAT_100C

B_MAX = 0.18        # T (passo 1 da aula). Rev. B1 (E-30/14): 0,18 T nominal deixa o B no limite de corrente do UC3845
                    # (Vth ate 1,1 V + atraso de 300 ns, ~3,7 A) abaixo de B_sat do IP12R a 100 C (~0,39 T) tambem na A_min.
LP_ALVO = 299.4e-6  # H. Lp da rev. B1 no E-30/7, mantido: o resto do circuito e as simulacoes dependem de Lp
RS_SENSE = 0.68 / 2  # ohm (R7 || R8, uc3845.py)
KW = 0.4            # fator de utilizacao da janela
KP = 0.3            # fator de ocupacao do primario (flyback)
J = 450.0           # A/cm2
KH, KE = 4e-5, 4e-10
MU0 = 4e-7 * math.pi
V_AUX = 16.0        # tensao do auxiliar. Rev. B1: folga para R_aux = 47 ohm manter VCC > UVLO em carga leve (ver uc3845.py)
VF_AUX = 0.9
I_AUX_RMS = 0.05    # A (consumo do UC3845 + gate) - estimativa
V_MOSFET = 650.0    # classe de tensao do MOSFET
V_DIODO = 150.0     # classe de tensao do diodo Schottky de saida (rev. B1: 100 -> 150 V, ver semicondutores.py)

# nucleo: Ae, Aw, le, lt, Ve, AeAw  (cm2, cm2, cm, cm, cm3, cm4)
NUCLEOS = {
    "E-20":    (0.312, 0.26, 4.28, 3.8, 1.34, 0.08),
    "E-30/7":  (0.60, 0.80, 6.7, 5.6, 4.00, 0.48),
    # rev. B1: catalogo Thornton NEE-30/15/14 (Ae 122,0 mm2, le 67,0 mm, Ve 8174 mm3) e carretel CE-30/15/14
    # (janela 85 mm2, 67 mm/espira); a tabela da aula da Ae 1,20 cm2 e Ve 8,00 cm3
    "E-30/14": (1.22, 0.85, 6.7, 6.7, 8.17, 1.22 * 0.85),
    "E-42/15": (1.81, 1.57, 9.7, 8.7, 17.10, 2.84),
    "E-42/20": (2.40, 1.57, 9.7, 10.5, 23.30, 3.77),
    "E-55":    (3.54, 2.50, 12.0, 11.6, 42.50, 8.85),
}
# secao minima (cm2), perna central com a largura minima de tolerancia (7,2 - 0,5 = 6,7 mm):
# NEE-30/15/7: 6,7 x 7,3 = 49 mm2 (TDK/Kolektor publicam 49 mm2); NEE-30/15/14: 6,7 x 14,6 = 97,8 mm2
# (a Thornton nao publica A_min do 30/15/14: "- - -" no catalogo) [estimado]. Sem dado: usa Ae.
AMIN = {"E-30/7": 0.49, "E-30/14": 0.978}
# altura da janela do par de nucleos (cm), para o fator de espraiamento do entreferro na perna central
G_JANELA = {"E-30/7": 1.94, "E-30/14": 1.94, "E-42/15": 2.96}
# AWG: diametro cobre (cm), Acu (cm2), S isolado (cm2), rho 20C (ohm/cm)
FIOS = {
    20: (0.081, 0.005176, 0.006244, 0.000333), 21: (0.072, 0.004105, 0.005004, 0.000420),
    22: (0.064, 0.003255, 0.004013, 0.000530), 23: (0.057, 0.002582, 0.003221, 0.000668),
    24: (0.051, 0.002047, 0.002586, 0.000842), 25: (0.045, 0.001624, 0.002078, 0.001062),
    26: (0.040, 0.001287, 0.001671, 0.001339), 27: (0.036, 0.001021, 0.001344, 0.001689),
    28: (0.032, 0.000810, 0.001083, 0.002129), 29: (0.029, 0.000642, 0.000872, 0.002685),
    30: (0.025, 0.000509, 0.000704, 0.003386),
}


def i_lim_max(lp, vb_max):
    """corrente no limite do UC3845 no pior caso (mesma conta de uc3845.py): Vth max + (atraso max + tau do filtro)·di/dt"""
    return V_CS_TH_MAX / RS_SENSE + vb_max / lp * (T_CS_DELAY_MAX + R_CS_FILT * C_CS_FILT)


def espraiamento(lg_cm, Ae, G):
    """fator de espraiamento F = 1 + lg/sqrt(Ae)·ln(2G/lg) (McLyman) e entreferro na perna central que da o mesmo Lp"""
    lgc = lg_cm
    for _ in range(30):
        F = 1 + lgc / math.sqrt(Ae) * math.log(2 * G / lgc)
        lgc = lg_cm * F
    return F, lgc


def projeto(nucleo, fb, B=B_MAX, Np_fix=None, Ns_fix=None):
    Ae, Aw, le, lt, Ve, AeAw = NUCLEOS[nucleo]
    Amin = AMIN.get(nucleo, Ae)
    vb_min = fb["vbulk_min"]; vb_max = fb["vbulk_max"]
    Ip = fb["Ip_calc"]; n_calc = fb["n_calc"]
    W = PO / (ETA * FS)
    lg_aula = 2 * MU0 * W / (B ** 2 * Ae * 1e-4)          # m (total), passo 4
    Np_aula = math.ceil(B * lg_aula / (MU0 * Ip))         # passo 5
    # rev. B1: Np minimo para B no limite de corrente < B_sat (100 C) na secao minima, com Lp = LP_ALVO
    ilim = i_lim_max(LP_ALVO, vb_max)
    Np_sat = math.floor(LP_ALVO * ilim / (B_SAT_100C * Amin * 1e-4)) + 1
    Np = Np_fix or max(Np_aula, Np_sat)
    lg = MU0 * Np ** 2 * Ae * 1e-4 / LP_ALVO              # entreferro recalculado para Lp = LP_ALVO com Np inteiro
    # Ns: entre floor e ceil de Np/n, escolhe o que equilibra as margens de tensao
    # do MOSFET (classe 650 V) e do diodo Schottky (classe 150 V) na maior tensao de rede
    def margem(ns):
        nr = Np / ns
        vds = vb_max + 1.8 * nr * (VO + VF_DIODE_OUT)        # grampo a K_CLAMP = 1,8·Vr (mesmo de flyback.py e snubber.py)
        vd = VO + vb_max / nr
        return max(vds / V_MOSFET, vd / V_DIODO)
    cands_ns = sorted({max(1, math.floor(Np / n_calc)), max(1, math.ceil(Np / n_calc))})
    # rev. B1: so aceita Ns que mantem a operacao em MCD no vale de projeto (D + D2 < 1)
    def mcd(ns):
        ip = math.sqrt(2 * PIN / (LP_ALVO * FS))
        return ip * LP_ALVO * FS * (1 / vb_min + 1 / ((Np / ns) * (VO + VF_DIODE_OUT))) < 1.0
    cands_ns = [c for c in cands_ns if mcd(c)] or cands_ns
    Ns = Ns_fix or min(cands_ns, key=margem)
    n_real = Np / Ns
    Naux = max(1, round(Ns * (V_AUX + VF_AUX) / (VO + VF_DIODE_OUT)))
    Lp_real = MU0 * Np ** 2 * Ae * 1e-4 / lg
    vr = n_real * (VO + VF_DIODE_OUT)
    d_bcm = vr / (vb_min + vr)
    ip_bcm = 2 * PIN / (vb_min * d_bcm)
    lp_bcm = vb_min * d_bcm / (ip_bcm * FS)
    if Lp_real <= lp_bcm:
        Ip_real = math.sqrt(2 * PIN / (Lp_real * FS)); D = Ip_real * Lp_real * FS / vb_min; modo = "MCD"
    else:
        D = d_bcm; dip = vb_min * D / (Lp_real * FS); Ip_real = PIN / (vb_min * D) + dip / 2; modo = "MCC"
    B_real = MU0 * Np * Ip_real / lg
    B_real_Amin = B_real * Ae / Amin
    B_lim_Ae = Lp_real * ilim / (Np * Ae * 1e-4); B_lim_Amin = Lp_real * ilim / (Np * Amin * 1e-4)
    D2 = Ip_real * Lp_real * FS / vr
    Ip_rms = Ip_real * math.sqrt(D / 3)
    Is_pk = n_real * Ip_real
    Is_rms = Is_pk * math.sqrt(D2 / 3)
    P_nuc = B_real ** 2.4 * (KH * FS + KE * FS ** 2) * Ve
    delta = 7.5 / math.sqrt(FS)
    d_max = 2 * delta
    awg_max = min(a for a, f in FIOS.items() if f[0] <= d_max)
    F_esp, lg_central = espraiamento(lg * 1e2, Ae, G_JANELA.get(nucleo, 2.0))

    def fios(I_rms, awg):
        S = I_rms / J
        return max(1, math.ceil(S / FIOS[awg][1])), S
    awg_p = awg_max; nf_p, Sp = fios(Ip_rms, awg_p)
    awg_s = awg_max; nf_s, Ss = fios(Is_rms, awg_s)
    awg_a = 28;      nf_a, Sa = fios(I_AUX_RMS, awg_a)

    def R(N, awg, nf):
        return N * FIOS[awg][3] * 1.336 * lt / nf
    Rp, Rs, Ra = R(Np, awg_p, nf_p), R(Ns, awg_s, nf_s), R(Naux, awg_a, nf_a)
    P_cu = Rp * Ip_rms ** 2 + Rs * Is_rms ** 2 + Ra * I_AUX_RMS ** 2
    P_tot = P_nuc + P_cu
    Rt = 23 * AeAw ** -0.37
    dT = Rt * P_tot
    Aw_nec = (Np * nf_p * FIOS[awg_p][2] + Ns * nf_s * FIOS[awg_s][2] + Naux * nf_a * FIOS[awg_a][2]) / 0.7
    Kocup = Aw_nec / Aw
    Llk = 0.03 * Lp_real
    return dict(nucleo=nucleo, Ae=Ae, Amin=Amin, Aw=Aw, le=le, lt=lt, Ve=Ve, AeAw=AeAw, B=B, B_real=B_real, B_real_Amin=B_real_Amin,
                lg_aula_mm=lg_aula * 1e3, Np_aula=Np_aula, Np_sat=Np_sat, i_lim_max=ilim, B_lim_Ae=B_lim_Ae, B_lim_Amin=B_lim_Amin,
                lg_mm=lg * 1e3, lg_espacador_mm=lg * 1e3 / 2, F_espraiamento=F_esp, lg_central_mm=lg_central * 10,
                AL_nH=Lp_real / Np ** 2 * 1e9, Np=Np, Ns=Ns, Naux=Naux, n_real=n_real, Lp_real=Lp_real,
                Ip_real=Ip_real, D=D, D2=D2, D_mais_D2=D + D2, modo=modo, Ip_rms=Ip_rms, Is_pk=Is_pk, Is_rms=Is_rms, Vr=vr,
                Vds_grampo=vb_max + 1.8 * vr, Vd_rev=VO + vb_max / n_real,
                V_aux=Naux / Ns * (VO + VF_DIODE_OUT) - VF_AUX,
                delta_cm=delta, d_max_cm=d_max, awg_p=awg_p, nf_p=nf_p, awg_s=awg_s, nf_s=nf_s, awg_a=awg_a, nf_a=nf_a,
                Rp=Rp, Rs=Rs, Ra=Ra, P_nuc=P_nuc, P_cu=P_cu, P_tot=P_tot, Rt=Rt, dT=dT, Aw_nec=Aw_nec, Kocup=Kocup,
                Llk_est=Llk, W_uJ=W * 1e6, AeAw_min=1.1 * PO * 1e4 / (KW * KP * J * FS * B))


def main():
    fb = load("flyback")
    assert fb, "rode flyback.py antes"
    print("# Projeto fisico do transformador flyback (Aula 04C)\n")
    aeaw_min = 1.1 * PO * 1e4 / (KW * KP * J * FS * B_MAX)
    print(f"Dados: Po = {PO:.0f} W, fs = {FS/1e3:.0f} kHz, Vbulk,min = {fb['vbulk_min']:.1f} V, η = {ETA}, B = {B_MAX} T, kw = {KW}, kp = {KP}, J = {J:.0f} A/cm², Dmax = {DMAX}")
    print(f"\n- Ip = {fb['Ip_calc']:.3f} A ; W = Po/(η·fs) = {PO/(ETA*FS)*1e6:.0f} µJ")
    print(f"- AeAw mín = 1,1·Po·10⁴/(kw·kp·J·fs·B) = **{aeaw_min:.3f} cm⁴**")
    ilim = i_lim_max(LP_ALVO, fb["vbulk_max"])
    print(f"- Rev. B1: Lp fixado em **{LP_ALVO*1e6:.1f} µH** (o da rev. B1, para manter limite de corrente, snubber, compensador e simulações) ; "
          f"corrente no limite do UC3845 no pior caso (1,1 V/{RS_SENSE:.2f} Ω + {T_CS_DELAY_MAX*1e9:.0f} ns + τ, 264 V~) = **{ilim:.2f} A** ; "
          f"critério extra: B no limite < B_sat do IP12R a 100 °C ({B_SAT_100C} T) também na seção mínima A_mín\n")

    rows = []; cands = {}
    for nome in ("E-30/7", "E-30/14", "E-42/15"):
        r = projeto(nome, fb)
        cands[nome] = r
        ok = ("sim" if (r["Kocup"] <= 0.7 and r["dT"] <= 40 and r["AeAw"] >= aeaw_min) else
              "sim (Kocup e ΔT)" if (r["Kocup"] <= 0.7 and r["dT"] <= 40) else "não")
        rows.append([nome, fmt(r["AeAw"], 2), fmt(r["lg_mm"], 2), r["Np"], r["Ns"], r["Naux"], fmt(r["n_real"], 2),
                     fmt(r["Lp_real"] * 1e6, 0), fmt(r["B_real"], 3), f"{fmt(r['B_lim_Ae'], 2)} / {fmt(r['B_lim_Amin'], 2)}",
                     f"{r['nf_p']}×{r['awg_p']}", f"{r['nf_s']}×{r['awg_s']}",
                     fmt(r["P_nuc"], 2), fmt(r["P_cu"], 2), fmt(r["dT"], 1), fmt(r["Kocup"], 2), ok])
    print("## Comparação de núcleos Thornton\n")
    print(md_table(["Núcleo", "AeAw", "lg (mm)", "Np", "Ns", "Naux", "n", "Lp (µH)", "B pico (T)", "B no limite Ae / Amín (T)", "fio prim.", "fio sec.",
                    "P núcleo (W)", "P cobre (W)", "ΔT (°C)", "Kocup", "atende"], rows))
    print(f"\n(Np = maior entre o do passo 5 da aula e o mínimo para B no limite < {B_SAT_100C} T na A_mín; lg recalculado para Lp = {LP_ALVO*1e6:.1f} µH. "
          f"E-42/15 sem A_mín publicada na tabela: usa Ae.)")

    # rev. B1: E-30/14 (NEE-30/15/14) e o nucleo disponivel. Com a rev. B1 no E-30/7 (53 espiras, B = 0,20 T) o B no limite de corrente
    # chegava a 0,35 T na Ae e 0,43 T na A_min (VERIFICACAO_B1.md): acima de 0,39 T. Com o dobro de Ae o E-30/14 resolve com 30 espiras.
    NUCLEO_ADOTADO = "E-30/14"
    if cands[NUCLEO_ADOTADO]["Kocup"] <= 0.7 and cands[NUCLEO_ADOTADO]["dT"] <= 40:
        escolhido = NUCLEO_ADOTADO
    else:
        escolhido = next(nome for nome in ("E-30/7", "E-30/14", "E-42/15")
                         if cands[nome]["Kocup"] <= 0.7 and cands[nome]["dT"] <= 40 and cands[nome]["AeAw"] >= aeaw_min)
    r = cands[escolhido]
    c7, c42 = cands["E-30/7"], cands["E-42/15"]
    print(f"\n> Nota (rev. B1, escolha do núcleo): adota-se o **{escolhido}** (Thornton NEE-30/15/14, o núcleo disponível; é o empilhamento duplo do E-30/15/7, "
          f"mesmo tamanho de 30 mm e mesma altura de 15 mm). (i) Com o dobro de Ae ele resolve a ressalva de saturação da verificação B1: no E-30/7 com 53 espiras "
          f"o B no limite de corrente chegava a 0,35 T na Ae e 0,43 T na A_mín (49 mm²), acima de {B_SAT_100C} T; no {escolhido} com {r['Np']} espiras fica em "
          f"{r['B_lim_Ae']:.2f} T na Ae e {r['B_lim_Amin']:.2f} T na A_mín ({r['Amin']*100:.0f} mm²). (ii) Menos espiras ({r['Np']}/{r['Ns']}/{r['Naux']} contra "
          f"{c7['Np']}/{c7['Ns']}/{c7['Naux']} que o E-30/7 precisaria para o mesmo critério), K_ocup {r['Kocup']:.2f} contra {c7['Kocup']:.2f} e ΔT {r['dT']:.0f} °C contra "
          f"{c7['dT']:.0f} °C. (iii) AeAw = {r['AeAw']:.2f} cm⁴ atende a estimativa inicial ({aeaw_min:.2f} cm⁴), o que o E-30/7 não fazia. "
          f"O E-42/15 (classe E-40/E-42) atende com folga, mas é superdimensionado para 36 W: AeAw {c42['AeAw']:.1f} cm⁴ ({c42['AeAw']/aeaw_min:.0f}× o necessário), "
          f"ΔT {c42['dT']:.0f} °C, maior área na placa e o T1 da PCI já é para carretel E-30.")
    print(f"\n## Núcleo escolhido: **{escolhido}** (Thornton NEE-{escolhido[2:4]}/15/{escolhido[5:]}, material IP12R)\n")
    print(f"- Ae = {r['Ae']*100:.0f} mm², A_mín ≈ {r['Amin']*100:.0f} mm² (perna central 6,7 × 14,6 mm; a Thornton não publica) ; Aw = {r['Aw']*100:.0f} mm² (carretel CE-30/15/14) ; lt = {r['lt']*10:.0f} mm/espira ; Ve = {r['Ve']:.2f} cm³")
    print(f"- Passo 4 (aula): lg = 2·µ0·W/(B²·Ae) = {r['lg_aula_mm']:.3f} mm ; passo 5: Np = B·lg/(µ0·Ip) = {r['Np_aula']} espiras")
    print(f"- Rev. B1: B no limite de corrente = Lp·I_lim/(Np·A) → Np ≥ {r['Np_sat']} para ficar abaixo de {B_SAT_100C} T na A_mín ({r['Np_aula']} espiras dariam "
          f"{LP_ALVO*r['i_lim_max']/(r['Np_aula']*r['Amin']*1e-4):.3f} T) → **Np = {r['Np']} espiras** ; Ns = Np/n = **{r['Ns']}** ; Naux = **{r['Naux']}** "
          f"(Vaux ≈ {r['V_aux']:.1f} V em plena carga, antes de R13) → n real = {r['n_real']:.3f}")
    print(f"- Entreferro para Lp = {LP_ALVO*1e6:.1f} µH com {r['Np']} espiras: lg = µ0·Np²·Ae/Lp = **{r['lg_mm']:.2f} mm** (total; espaçador de {r['lg_espacador_mm']:.2f} mm "
          f"nas três pernas, como na aula) ; só na perna central, com o espraiamento do fluxo (F = 1 + lg/√Ae·ln(2G/lg) = {r['F_espraiamento']:.2f}, G = 19,4 mm): "
          f"**≈ {r['lg_central_mm']:.2f} mm** ; A_L = Lp/Np² = {r['AL_nH']:.0f} nH (Thornton vende NEE-30/15/14-325-IP12R, A_L 325 nH ±15 %, g ≈ 0,43 mm na perna central → "
          f"Lp ≈ {325e-9*r['Np']**2*1e6:.0f} µH). Ajuste final medindo Lp")
    print(f"- Lp real = µ0·Np²·Ae/lg = **{r['Lp_real']*1e6:.0f} µH** ; Ip real (90 VAC, 100 %) = {r['Ip_real']:.3f} A ({r['modo']}, D = {r['D']:.3f}, D + D2 = {r['D_mais_D2']:.3f} < 1) ; "
          f"B pico real = {r['B_real']:.3f} T (Ae) / {r['B_real_Amin']:.3f} T (A_mín)")
    print(f"- B no limite de corrente ({r['i_lim_max']:.2f} A): **{r['B_lim_Ae']:.3f} T (Ae) / {r['B_lim_Amin']:.3f} T (A_mín)** < {B_SAT_100C} T ✓")
    print(f"- Tensões: Vr = n·(Vo+Vd) = {r['Vr']:.1f} V → Vds com grampo a 1,8·Vr = {r['Vds_grampo']:.0f} V ({100*r['Vds_grampo']/V_MOSFET:.0f} % de 650 V) ; "
          f"D1 reverso = Vin,máx/n + Vo = {r['Vd_rev']:.0f} V ({100*r['Vd_rev']/V_DIODO:.0f} % de 150 V)")
    print(f"- Profundidade de penetração Δ = 7,5/√fs = {r['delta_cm']:.4f} cm → d máx = {r['d_max_cm']:.3f} cm → fio ≤ {r['awg_p']} AWG")
    print(f"- Primário: Ip,rms = {r['Ip_rms']:.3f} A → {r['nf_p']} × {r['awg_p']} AWG ; Secundário: Is,rms = {r['Is_rms']:.2f} A → {r['nf_s']} × {r['awg_s']} AWG ; Auxiliar: {r['nf_a']} × {r['awg_a']} AWG")
    print(f"- Resistências (100 °C): Rp = {r['Rp']*1e3:.1f} mΩ, Rs = {r['Rs']*1e3:.2f} mΩ")
    print(f"- Perdas: núcleo {r['P_nuc']:.2f} W + cobre {r['P_cu']:.2f} W = **{r['P_tot']:.2f} W** ; Rt = {r['Rt']:.1f} °C/W → **ΔT = {r['dT']:.1f} °C**")
    print(f"- Ocupação: Aw,nec = {r['Aw_nec']:.3f} cm² / Aw = {r['Aw']} cm² → **Kocup = {r['Kocup']:.2f}**")
    print(f"- Llk estimada (3 %) = {r['Llk_est']*1e6:.1f} µH ; tensão refletida Vr = {r['Vr']:.1f} V")

    rows = []
    for np_ in range(r["Np_aula"] - 1, r["Np"] + 4):
        rb = projeto(escolhido, fb, Np_fix=np_)
        rows.append([f"**{np_}**" if np_ == r["Np"] else np_, rb["Ns"], rb["Naux"], fmt(rb["n_real"], 2), fmt(rb["lg_mm"], 2), fmt(rb["B_real"], 3),
                     f"{fmt(rb['B_lim_Ae'], 3)} / {fmt(rb['B_lim_Amin'], 3)}", fmt(rb["Vds_grampo"], 0), fmt(rb["Vd_rev"], 0), fmt(rb["D_mais_D2"], 3),
                     fmt(rb["V_aux"], 1), fmt(rb["P_nuc"], 2), fmt(rb["P_cu"], 2), fmt(rb["dT"], 1), fmt(rb["Kocup"], 2)])
    print(f"\n## Escolha de Np ({escolhido}, Lp = {LP_ALVO*1e6:.1f} µH fixo)\n")
    print(md_table(["Np", "Ns", "Naux", "n", "lg (mm)", "B pico (T)", "B no limite Ae / Amín (T)", "Vds grampo (V)", "Vd rev (V)", "D + D2 (90 V)",
                    "Vaux (V)", "P núcleo (W)", "P cobre (W)", "ΔT (°C)", "Kocup"], rows))
    print(f"\nCom {r['Np']} espiras: menor Np que atende B < {B_SAT_100C} T na A_mín; n = {r['n_real']:.1f} mantém Vds e o MCD da rev. B1; "
          f"mais espiras reduzem B mas aumentam o entreferro e o cobre, e n > 6 sobe o Vds.")

    r["candidatos"] = {k: dict(v) for k, v in cands.items()}
    r["B_MAX"] = B_MAX; r["KW"] = KW; r["KP"] = KP; r["J"] = J; r["V_AUX"] = V_AUX; r["LP_ALVO"] = LP_ALVO; r["B_sat_100C"] = B_SAT_100C
    r["ordem_enrolamento"] = (f"1) metade do primário ({r['Np']//2} esp.) junto ao carretel; 2) auxiliar ({r['Naux']} esp.); 3) secundário ({r['Ns']} esp.) com fio triplo-isolado "
                              f"(ou 3 camadas de fita de poliéster); 4) outra metade do primário ({r['Np'] - r['Np']//2} esp., sanduíche, reduz Llk). "
                              "Blindagem de cobre opcional entre primário e secundário ligada ao pino 1 (BULK, ponto quieto do primário), como no guia de montagem.")
    save("trafo", r)

    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    nomes = list(cands)
    ax[0].bar(nomes, [cands[k]["Kocup"] for k in nomes], color=["C0" if k == escolhido else "0.7" for k in nomes])
    ax[0].axhline(0.7, color="C3", ls="--", label="limite (Kocup = 0,7)"); ax[0].set_ylabel("Kocup"); ax[0].legend(); ax[0].grid(alpha=.3, axis="y")
    w = 0.35; x = np.arange(len(nomes))
    ax[1].bar(x - w / 2, [cands[k]["P_nuc"] for k in nomes], w, label="núcleo")
    ax[1].bar(x + w / 2, [cands[k]["P_cu"] for k in nomes], w, label="cobre")
    ax2 = ax[1].twinx(); ax2.plot(x, [cands[k]["dT"] for k in nomes], "k.-", label="ΔT"); ax2.set_ylabel("ΔT (°C)")
    ax[1].set_xticks(x); ax[1].set_xticklabels([f"{k}\n{cands[k]['Np']}/{cands[k]['Ns']}/{cands[k]['Naux']}" for k in nomes]); ax[1].set_ylabel("perdas (W)")
    ax[1].legend(loc="upper left"); ax[1].grid(alpha=.3, axis="y")
    fig.suptitle(f"Transformador flyback – comparação de núcleos (B = {B_MAX} T, Lp = {LP_ALVO*1e6:.0f} µH, fs = {FS/1e3:.0f} kHz)")
    fig.tight_layout(); fig.savefig(ASSETS / "trafo_nucleos.png", dpi=150)
    print("\nFigura: assets/trafo_nucleos.png")


if __name__ == "__main__":
    main()
