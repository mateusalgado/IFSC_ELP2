"""Filtro de saida: capacitores (6 criterios da Aula 03) + pos-filtro LC.

Saida: resultados/saida.json, assets/saida_ripple.png
"""
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from params import *

# candidatos (dados de catalogo a 105 C / 100 kHz)
CAPS = {
    "Rubycon ZLH 1000µF/25V (10x23)": dict(C=1000e-6, ESR=0.019, Irip=2.25, V=25),   # 1000 µF/25 V so existe em 10 x 23 no catalogo ZLH (2,25 A a 100 kHz, 105 C)
    "Nichicon UPW 1000µF/25V (10x20)": dict(C=1000e-6, ESR=0.030, Irip=1.66, V=25),
    "Rubycon ZLH 1500µF/25V (12.5x20)": dict(C=1500e-6, ESR=0.015, Irip=2.55, V=25),
}
ESCOLHA = "Rubycon ZLH 1000µF/25V (10x23)"   # C10, C11, C12 (25ZLH1000MEFC10X23)
N_PAR = 3
L_POS = 3.3e-6      # H, L2 = Bourns RLB0914-3R3ML (IDC 3,6 A, DCR 27 mOhm max.)
C_POS = 470e-6      # F, C13 = Rubycon ZLH 470 µF/25 V 10 x 12,5 (1,33 A)
ESR_POS = 0.040
# L2 enrolado a mao (alternativa ao radial comprado): toroides de po de ferro, material -26 (amarelo/branco, Micrometals)
# nome: AL (nH/esp^2), le (cm), Ae (cm^2), De, Di, altura (mm)
TOROIDES = {
    "T37-26": dict(AL=28.5, le=2.31, Ae=0.064, De=9.53, Di=5.21, h=3.25),
    "T44-26": dict(AL=37.0, le=2.68, Ae=0.099, De=11.2, Di=5.82, h=4.04),
    "T50-26": dict(AL=33.0, le=3.19, Ae=0.112, De=12.7, Di=7.70, h=4.83),
    "T80-26": dict(AL=46.0, le=5.14, Ae=0.231, De=20.2, Di=12.6, h=6.35, n=9),   # nucleo em maos (21 x 7 mm com a tinta)
}
NUCLEO_L2 = "T80-26"
MU_26 = [(0, 1.00), (5, 0.97), (10, 0.92), (20, 0.80), (30, 0.70), (50, 0.51), (100, 0.27)]   # H (Oe), mu/mu_i: curva tipica do -26 com CC (estimativa)
FIO_L2 = dict(awg=20, d=0.87, r_m=0.0333)    # 20 AWG: diametro com esmalte (mm), ohm/m a 20 C
ESPACO_L2 = 23.5    # mm reservados na placa B5 para o toroide em pe, atravessado (do R19 ate a borda), entre C12 e J2


def l2_toroide(nome, n=None):
    t = TOROIDES[nome]
    n = n or t.get("n") or round(math.sqrt(L_POS * 1e9 / t["AL"]))
    l0 = t["AL"] * n * n * 1e-9
    h_oe = 0.4 * math.pi * n * IO / t["le"]
    mu = float(np.interp(h_oe, [a for a, _ in MU_26], [b for _, b in MU_26]))
    d = FIO_L2["d"]
    n_max = int(math.pi * (t["Di"] - d) / d)                 # espiras em uma camada (limite do furo)
    mlt = 2 * (t["h"] + (t["De"] - t["Di"]) / 2) + 4 * d      # mm por espira
    dcr = (n * mlt + 30) * 1e-3 * FIO_L2["r_m"]              # + 30 mm de terminais
    b = l0 * mu * IO / (n * t["Ae"] * 1e-4)
    return dict(n=n, L0=l0, H=h_oe, mu=mu, L=l0 * mu, n_max=n_max, dcr=dcr, p=dcr * IO ** 2, B=b,
                diam=t["De"] + 2 * d, esp=t["h"] + 2 * d, cabe=bool(t["De"] + 2 * d <= ESPACO_L2))


def main():
    fb = load("flyback"); assert fb
    p = fb["pontos"]["90V_100%"]
    T = 1 / FS
    d, d2 = p["D"], p["D2"]
    is_pk, ic_rms = p["Is_pk"], p["Ic_rms"]
    print("# Filtro de saída\n")
    print(f"Pior caso (90 VAC, plena carga): Is,pk = {is_pk:.1f} A, D = {d:.3f}, D2 = {d2:.3f}, Ic,rms = {ic_rms:.2f} A\n")
    dv_cap = 0.05
    c_min = IO * (1 - d2) * T / dv_cap
    esr_max = (DVO_PP_MAX - dv_cap) / is_pk
    print("## Critérios (Aula 03)\n")
    print(f"1. Capacitância mínima (ΔV_C = {dv_cap*1e3:.0f} mV): C ≥ Io·(1−D2)·T/ΔV = {c_min*1e6:.0f} µF")
    print(f"2. RSE máxima para ΔVo ≤ {DVO_PP_MAX*1e3:.0f} mV sem pós-filtro: RSE ≤ {esr_max*1e3:.1f} mΩ → impraticável com 1 eletrolítico ⇒ banco em paralelo + pós-filtro LC")
    print(f"3. Corrente eficaz: Ic,rms = {ic_rms:.2f} A (dado de catálogo a 105 °C, 100 kHz)")
    print(f"4. Tensão: ≥ 1,5–2 × Vo → 25 V")
    print(f"5. Temperatura: 105 °C, vida ≥ 5000 h; operação a Ta = 40 °C prolonga a vida")
    print(f"6. Custo/volume: eletrolítico de baixa impedância 10 × 23 mm\n")
    rows = []; res = {}
    for nome, c in CAPS.items():
        for npar in (2, 3):
            esr = c["ESR"] / npar; irip = c["Irip"] * npar
            dv_esr = is_pk * esr
            dv_c = IO * (1 - d2) * T / (c["C"] * npar)
            dv = dv_esr + dv_c
            p_esr = esr * ic_rms ** 2
            ok = "sim" if irip >= ic_rms else "não"
            res[f"{nome} x{npar}"] = dict(esr=esr, irip=irip, dv=dv, p_esr=p_esr, ok=ok)
            rows.append([nome, npar, fmt(esr * 1e3, 1), fmt(irip, 2), ok, fmt(dv_esr * 1e3, 0), fmt(dv_c * 1e3, 0), fmt(dv * 1e3, 0), fmt(p_esr, 2)])
    print(md_table(["Capacitor", "n paralelo", "RSE eq (mΩ)", "I ripple (A)", "I ripple ≥ Ic,rms", "ΔV RSE (mV)", "ΔV C (mV)", "ΔV1 total (mV)", "P RSE (W)"], rows))
    c = CAPS[ESCOLHA]; esr1 = c["ESR"] / N_PAR; c1 = c["C"] * N_PAR
    dv1 = is_pk * esr1 + IO * (1 - d2) * T / c1
    fc = 1 / (2 * math.pi * math.sqrt(L_POS * C_POS))
    w = 2 * math.pi * FS
    zc = complex(ESR_POS, -1 / (w * C_POS)); zl = complex(0.01, w * L_POS)
    att = abs(zc / (zc + zl))
    dv2 = dv1 * att
    print(f"\n## Escolha: **C10–C12 = {N_PAR} × {ESCOLHA}** → RSE eq = {esr1*1e3:.1f} mΩ, I ripple = {c['Irip']*N_PAR:.1f} A ≥ {ic_rms:.2f} A, ΔV1 = {dv1*1e3:.0f} mV")
    print(f"## Pós-filtro LC: L2 = {L_POS*1e6:.1f} µH, C13 = {C_POS*1e6:.0f} µF (RSE {ESR_POS*1e3:.0f} mΩ) → fc = {fc/1e3:.1f} kHz, atenuação em {FS/1e3:.0f} kHz = {20*math.log10(att):.0f} dB → ΔVo ≈ **{dv2*1e3:.1f} mV** (meta {DVO_PP_MAX*1e3:.0f} mV)")
    print(f"- L2: {L_POS*1e6:.1f} µH, I_DC = {IO} A → indutor radial Bourns RLB0914-3R3ML (I_DC 3,6 A para ΔT 20 °C, DCR ≤ 27 mΩ → {IO**2*0.027:.2f} W) ; C13: Rubycon ZLH 470 µF/25 V")
    print(f"\n## L2 enrolado à mão (alternativa ao radial): toroide de pó de ferro, material −26, fio {FIO_L2['awg']} AWG\n")
    rows = []; l2 = {}
    for nome in TOROIDES:
        r = l2_toroide(nome); l2[nome] = r
        zl2 = complex(r["dcr"], w * r["L"]); dvt = dv1 * abs(zc / (zc + zl2))
        r["fc"] = 1 / (2 * math.pi * math.sqrt(r["L"] * C_POS)); r["dv_out"] = dvt
        rows.append([nome, r["n"], r["n_max"], fmt(r["L0"] * 1e6, 2), fmt(r["H"], 1), fmt(r["mu"] * 100, 0), fmt(r["L"] * 1e6, 2), fmt(r["B"] * 1e3, 0),
                     fmt(r["dcr"] * 1e3, 1), fmt(r["p"] * 1e3, 0), f"{fmt(r['diam'], 1)} × {fmt(r['esp'], 1)}", "sim" if r["cabe"] else "não", fmt(r["fc"] / 1e3, 1), fmt(dvt * 1e3, 1)])
    print(md_table(["Núcleo", "Espiras", "Máx. em 1 camada", "L a 0 A (µH)", f"H a {IO:.0f} A (Oe)", "µ restante (%)", f"L a {IO:.0f} A (µH)", "B CC (mT)",
                    "DCR (mΩ)", "P cobre (mW)", "Enrolado: Ø × esp. (mm)", f"Cabe em {fmt(ESPACO_L2, 1)} mm", "fc (kHz)", "ΔVo (mV)"], rows))
    rn = l2[NUCLEO_L2]
    print(f"\n- **Núcleo usado: {NUCLEO_L2}** (o toroide em mãos, amarelo com uma face branca, 21 × 7 mm) com **{rn['n']} espiras de {FIO_L2['awg']} AWG** em uma camada, "
          f"espalhadas pela volta toda, montado em pé e atravessado entre C12 e J2 (placa B5), com os dois terminais nos furos de passo 5 mm. "
          f"Sem carga dá {fmt(rn['L0']*1e6, 1)} µH e com {IO:.0f} A cai para {fmt(rn['L']*1e6, 1)} µH (curva típica do −26, a conferir com medidor LCR), "
          f"dentro da faixa aceita (2,2 a 4,7 µH); DCR ≈ {fmt(rn['dcr']*1e3, 0)} mΩ, {fmt(rn['p']*1e3, 0)} mW no cobre.")
    print(f"- Com 8 espiras ficaria em {fmt(l2_toroide(NUCLEO_L2, 8)['L']*1e6, 1)} µH e com 10 em {fmt(l2_toroide(NUCLEO_L2, 10)['L']*1e6, 1)} µH (com {IO:.0f} A): uma espira a mais ou a menos não tira o filtro da faixa.")
    print("- Os núcleos menores (T37, T44, T50) também serviriam, com o radial comprado ou enrolados; núcleos de ferrite sem entreferro "
          "(toroide de filtro de modo comum, cinza ou todo verde) não servem: saturam com 3 A CC.")
    save("saida", dict(L2_toroide=l2, L2_nucleo=NUCLEO_L2, escolha=ESCOLHA, n_par=N_PAR, C1=c1, ESR1=esr1, Irip1=c["Irip"] * N_PAR, dv1=dv1, L_pos=L_POS, C_pos=C_POS,
                       ESR_pos=ESR_POS, fc=fc, att_dB=20 * math.log10(att), dv_out=dv2, c_min=c_min, esr_max=esr_max, candidatos=res))

    t = np.linspace(0, 2 * T, 2000); tt = t % T
    ton = d * T; t2 = d2 * T
    isec = np.where((tt >= ton) & (tt < ton + t2), is_pk * (1 - (tt - ton) / t2), 0)
    ic = isec - IO
    v1 = ic * esr1 + np.cumsum(ic) * (t[1] - t[0]) / c1
    v1 -= v1.mean()
    fig, ax = plt.subplots(2, 1, figsize=(9, 5.5), sharex=True)
    ax[0].plot(t * 1e6, isec, label="i_D (A)"); ax[0].plot(t * 1e6, ic, label="i_C1 (A)"); ax[0].legend(); ax[0].grid(alpha=.3)
    ax[1].plot(t * 1e6, v1 * 1e3, label=f"ΔV no banco C1 ({N_PAR}×{c['C']*1e6:.0f} µF, RSE {esr1*1e3:.1f} mΩ)")
    ax[1].axhline(dv2 * 1e3 / 2, color="C3", ls="--", label=f"após LC: ±{dv2*1e3/2:.1f} mV"); ax[1].axhline(-dv2 * 1e3 / 2, color="C3", ls="--")
    ax[1].set_ylabel("mV"); ax[1].set_xlabel("tempo (µs)"); ax[1].legend(); ax[1].grid(alpha=.3)
    fig.suptitle("Ondulação de saída estimada (90 VAC, plena carga)"); fig.tight_layout()
    fig.savefig(ASSETS / "saida_ripple.png", dpi=150)
    print("\nFigura: assets/saida_ripple.png")


if __name__ == "__main__":
    main()
