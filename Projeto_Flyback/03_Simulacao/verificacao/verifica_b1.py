"""Verificacao tecnica da rev. B1 a partir das formas de onda (.raw) do LTspice.

Le cada .raw por memmap (so as colunas e a janela usadas), mede as grandezas de cada bloco
(MOSFET, diodo de saida, transformador/MCD, snubber, entrada, saida, controle) e grava
verificacao_B1_medidas.json + dados_figuras.npz (trechos decimados para as figuras).

Uso (Windows, Python do KiCad com numpy):
  "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" verifica_b1.py [caso ...]
Nao altera nenhum arquivo fora de 03_Simulacao/verificacao.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
sys.path.insert(0, str(SIM))
from gera_netlist import CASOS  # noqa: E402  (so le os parametros dos casos; nao grava netlists)

RAWDIR = Path(__import__("os").environ.get("ELP2_RUNS_WIN", str(Path.home() / "ELP2_sim_runs" / "REV_B")))   # lote de 28/11/2026 (R14/R19/C8 novos)
CALC = SIM.parent / "02_Calculos" / "resultados"
TR = json.loads((CALC / "trafo.json").read_text(encoding="utf-8"))
UC = json.loads((CALC / "uc3845.json").read_text(encoding="utf-8"))
SN = json.loads((CALC / "snubber.json").read_text(encoding="utf-8"))
LP, NP, AE = TR["Lp_real"], TR["Np"], TR["Ae"] * 1e-4      # H, espiras, m2
AMIN = TR.get("Amin", TR["Ae"]) * 1e-4                     # m2, secao minima do nucleo (trafo.json)
FSW = UC["oscilador"]["fsw"]
TS = 1.0 / FSW
R_SN = SN["R"]


def header(path):
    with open(path, "rb") as f:
        head = f.read(200000)
    if head[1:2] == b"\x00":
        enc = "utf-16-le"; mark = "Binary:\n".encode(enc)
    else:
        enc = "latin-1"; mark = b"Binary:\n"
    idx = head.find(mark)
    hdr = head[:idx].decode(enc)
    npts = int(re.search(r"No\. Points:\s*(\d+)", hdr).group(1))
    nvars = int(re.search(r"No\. Variables:\s*(\d+)", hdr).group(1))
    flags = re.search(r"Flags:\s*(.*)", hdr).group(1)
    names = []
    for line in hdr.split("Variables:")[-1].strip().splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[0].isdigit():
            names.append(parts[1].lower())
    return names, npts, nvars, "double" in flags, idx + len(mark)


class Raw:
    def __init__(self, path):
        names, npts, nvars, dbl, start = header(path)
        rec = np.dtype([("t", "<f8")] + [(f"v{i}", "<f8" if dbl else "<f4") for i in range(1, nvars)])
        self.mm = np.memmap(path, dtype=rec, mode="r", offset=start, shape=(npts,))
        self.t = np.abs(np.asarray(self.mm["t"], dtype=np.float64))
        self.col = {nm: f"v{i}" for i, nm in enumerate(names) if i > 0}
        self.i0, self.i1 = 0, npts

    def janela(self, t0, t1):
        self.i0 = int(np.searchsorted(self.t, t0))
        self.i1 = int(np.searchsorted(self.t, t1, side="right"))
        return self.t[self.i0:self.i1]

    def v(self, nm):
        return np.asarray(self.mm[self.col[nm]][self.i0:self.i1], dtype=np.float64)


_trapz = getattr(np, "trapezoid", None) or getattr(np, "trapz")


def trap_avg(x, t):
    return float(_trapz(x, t) / (t[-1] - t[0]))


def trap_rms(x, t):
    return float(np.sqrt(_trapz(x * x, t) / (t[-1] - t[0])))


def bordas(x, thr):
    """indices das bordas de subida e descida de x em torno de thr"""
    a = x > thr
    up = np.where(a[1:] & ~a[:-1])[0] + 1
    dn = np.where(~a[1:] & a[:-1])[0] + 1
    return up, dn


def uniforme(t, x, dt):
    tu = np.arange(t[0], t[-1], dt)
    return tu, np.interp(tu, t, x)


def media_movel(x, n):
    c = np.cumsum(np.insert(x, 0, 0.0))
    m = (c[n:] - c[:-n]) / n
    pad = n // 2
    return np.concatenate([np.full(pad, m[0]), m, np.full(len(x) - len(m) - pad, m[-1])])


def ciclos(t, drv, vd, ip, bulk):
    """razao ciclica, desmagnetizacao e tempo morto (MCD) por ciclo de comutacao"""
    up, dn = bordas(drv, 5.0)
    if len(up) < 3:
        return None
    res = []
    for k in range(len(up) - 1):
        a, b = up[k], up[k + 1]
        d = dn[(dn > a) & (dn < b)]
        if not len(d):
            continue
        off = d[0]
        ton = t[off] - t[a]
        seg = slice(off, b)
        cond = np.where(vd[seg] > 0.15)[0]       # diodo de saida diretamente polarizado
        if len(cond):
            t_dem_end = t[off + cond[-1]]
            tdem = t_dem_end - t[off]
            idle = t[b] - t_dem_end
        else:
            tdem, idle = 0.0, t[b] - t[off]
        per = t[b] - t[a]
        res.append((t[a], ton, tdem, idle, per, ip[a:off + 1].max(), bulk[a]))
    r = np.array(res)
    # ciclos "cheios" (sem pulo de ciclo): periodo ~ Ts
    cheio = r[:, 4] < 1.5 * TS
    rc = r[cheio] if cheio.any() else r
    D = rc[:, 1] / TS
    D2 = rc[:, 2] / TS
    k_idle = int(np.argmin(rc[:, 3]))
    k_D = int(np.argmax(D))
    return dict(
        n_ciclos=int(len(r)), n_ciclos_cheios=int(cheio.sum()),
        f_sw_kHz=float(1e-3 / np.median(rc[:, 4])),
        frac_ciclos_pulados=float(1 - cheio.mean()),
        D_max=float(D.max()), Vbulk_no_Dmax=float(rc[k_D, 6]), ton_max_ns=float(rc[:, 1].max() * 1e9), ton_min_ns=float(r[:, 1].min() * 1e9),
        D2_max=float(D2.max()), D_mais_D2_max=float((D + D2).max()),
        t_morto_min_ns=float(rc[k_idle, 3] * 1e9), Vbulk_no_t_morto_min=float(rc[k_idle, 6]),
        margem_MCD_pct=float(100 * (1 - (D + D2).max())),
    )


def mede(caso, cfg, raw):
    t_end = raw.t[-1]
    t0 = cfg.get("meas_from", t_end - 2 / cfg.get("fline", 60))
    t = raw.janela(t0, t_end)
    g = raw.v
    out = dict(janela_ms=[t0 * 1e3, t_end * 1e3], pontos=int(len(t)))
    drain, sw, gate, drv = g("v(drain)"), g("v(sw)"), g("v(gate)"), g("v(drv)")
    vds = drain - sw
    vgs = gate - sw
    idm = g("id(m1)")
    ip = g("i(l_p)")
    bulk = g("v(bulk)")
    # ---- MOSFET ----
    p = vds * idm
    cond = vds < 5.0
    out["Q1"] = dict(
        Vds_max=float(vds.max()), t_Vds_max_ms=float(t[vds.argmax()] * 1e3),
        Id_max=float(idm.max()), Id_rms=trap_rms(idm, t), Id_min=float(idm.min()),
        Vgs_max=float(vgs.max()), Vgs_min=float(vgs.min()),
        P_total=trap_avg(p, t), P_conducao=trap_avg(np.where(cond, p, 0.0), t), P_comutacao=trap_avg(np.where(cond, 0.0, p), t),
    )
    # platô de Miller e tempos de comutacao (bloqueio) nos 40 maiores ciclos
    up, dn = bordas(drv, 5.0)
    plat, trise, ton_iq = [], [], []
    for k in dn[-400:]:
        a = k; b = min(int(np.searchsorted(t, t[k] + 1e-6)), len(t) - 1)   # so depois da borda de descida do comando
        tt, vv, gg = t[a:b], vds[a:b], vgs[a:b]
        vtop = bulk[k] + TR["n_real"] * (12.06 + 0.6)      # patamar Vbulk + Vr (sem o pico do grampo)
        if vv.max() < 0.9 * vtop:
            continue
        i10 = np.where(vv > 0.1 * vtop)[0]; i90 = np.where(vv > 0.9 * vtop)[0]; i50 = np.where(vv > 0.5 * vtop)[0]
        if len(i10) and len(i90) and len(i50):
            trise.append(tt[i90[0]] - tt[i10[0]])
            plat.append(gg[i50[0]])
    out["Q1"]["Vgs_plato_Miller_V"] = float(np.median(plat)) if plat else None
    out["Q1"]["tr_Vds_bloqueio_ns"] = float(np.median(trise) * 1e9) if trise else None
    # pico de borda no sensor (antes do filtro, V(sw)) e depois do filtro (V(isns)) nos primeiros 200 ns
    isns = g("v(isns)")
    sp_sw, sp_is = [], []
    for k in up[-400:]:
        b = np.searchsorted(t, t[k] + 200e-9)
        if b > k + 1:
            sp_sw.append(sw[k:b].max()); sp_is.append(isns[k:b].max())
    out["CS"] = dict(Vsw_pico_borda_max=float(max(sp_sw)) if sp_sw else None, Visns_pico_borda_max=float(max(sp_is)) if sp_is else None,
                     Visns_max=float(isns.max()), Vth_comp_max=float(g("v(uc_th)").max()))
    # ---- Transformador ----
    out["T1"] = dict(Ip_max=float(ip.max()), Ip_rms=trap_rms(ip, t),
                     B_pico_Ae_T=float(LP * ip.max() / (NP * AE)), B_pico_Amin_T=float(LP * ip.max() / (NP * AMIN)))
    try:
        fl = g("l_p:flux")
        out["T1"]["fluxo_LTspice_max_Wb"] = float(fl.max())
    except KeyError:
        pass
    # ---- Diodo de saida ----
    secn, vout, sgnd = g("v(secn)"), g("v(vout)"), g("v(sgnd)")
    vd = secn - vout
    idd = g("i(d_out)")
    out["D1"] = dict(Vr_max=float(-vd.min()), If_max=float(idd.max()), If_avg=trap_avg(idd, t), If_rms=trap_rms(idd, t), P=trap_avg(vd * idd, t))
    c = ciclos(t, drv, vd, ip, bulk)
    if c:
        out["MCD"] = c
    # ---- Snubber RCD ----
    try:
        snub = g("v(snub)")
    except KeyError:                       # caso sem snubber
        snub = None
    vc = (snub - bulk) if snub is not None else np.zeros_like(bulk)
    if snub is not None:
      out["Snubber"] = dict(Vc_max=float(vc.max()), Vc_med=trap_avg(vc, t), P_Rsn_total=trap_avg(vc * vc, t) / R_SN,
                          VR_D2_max=float((snub - drain).max()), I_D2_max=float(g("i(d_sn)").max()))
      out["Snubber"]["P_por_resistor"] = out["Snubber"]["P_Rsn_total"] / 2
    # ---- Entrada ----
    icb = g("i(c_bulk)")
    iac = -g("i(v_ac)")
    ibr = g("i(d_br1)")
    dt = 25e-9 if (t[-1] - t[0]) < 0.06 else 50e-9
    tu, icu = uniforme(t, icb, dt)
    n = max(int(round(TS / dt)), 1)
    lf = media_movel(icu, n)
    hf = icu - lf
    out["Entrada"] = dict(Vbulk_min=float(bulk.min()), Vbulk_max=float(bulk.max()), dVbulk_pp=float(bulk.max() - bulk.min()),
                          Icbulk_rms=float(np.sqrt(np.mean(icu ** 2))), Icbulk_LF_rms=float(np.sqrt(np.mean(lf ** 2))), Icbulk_HF_rms=float(np.sqrt(np.mean(hf ** 2))),
                          Iin_rms=trap_rms(iac, t), Iin_pico=float(np.abs(iac).max()), Ibr_pico=float(ibr.max()))
    # ---- Saida ----
    vo = g("v(vo)") - sgnd
    ico1 = g("i(c_o1)")
    il2 = g("i(l_pos)")
    ild = g("i(rload)")
    tail = t >= t[-1] - 4 * TS
    out["Saida"] = dict(Vo_med=trap_avg(vo, t), Vo_min=float(vo.min()), Vo_max=float(vo.max()), Vo_pp_janela=float(vo.max() - vo.min()),
                        Vo_pp_comutacao=float(vo[tail].max() - vo[tail].min()),
                        Vbanco_pp_comutacao=float((vout - sgnd)[tail].max() - (vout - sgnd)[tail].min()),
                        Ico_banco_rms=trap_rms(ico1, t), Ico_por_cap_rms=trap_rms(ico1, t) / 3,
                        IL2_med=trap_avg(il2, t), IL2_rms=trap_rms(il2, t), IL2_max=float(il2.max()),
                        IC13_rms_est=trap_rms(il2 - ild, t))
    # ---- Controle ----
    vcc = g("v(vcc)"); comp = g("v(comp)")
    out["Controle"] = dict(VCC_min=float(vcc.min()), VCC_med=trap_avg(vcc, t), VCC_max=float(vcc.max()),
                           VCC_ini=float(vcc[0]), VCC_fim=float(vcc[-1]),
                           COMP_min=float(comp.min()), COMP_med=trap_avg(comp, t), COMP_max=float(comp.max()),
                           Vdrv_max=float(drv.max()))
    return out, dict(t=t, vds=vds, ip=ip, idd=idd, vgs=vgs, vcc=vcc, vo=vo, bulk=bulk, vc=vc, isns=isns, sw=sw, drv=drv, vout=vout - sgnd, il2=il2)


def trecho(d, t0, t1, chaves, passo=1):
    m = (d["t"] >= t0) & (d["t"] <= t1)
    return {k: d[k][m][::passo].astype(np.float32) for k in chaves}


def curto(raw):
    """janela de aplicacao do curto (60-62 ms): escada de corrente, grampo e tensao no banco"""
    t = raw.janela(59.9e-3, 62e-3)
    g = raw.v
    ip = g("i(l_p)"); vds = g("v(drain)") - g("v(sw)"); bulk = g("v(bulk)"); vc = g("v(snub)") - bulk
    vout = g("v(vout)") - g("v(sgnd)"); vo = g("v(vo)") - g("v(sgnd)"); il2 = g("i(l_pos)"); idd = g("i(d_out)"); drv = g("v(drv)")
    vd = g("v(secn)") - g("v(vout)")
    up, dn = bordas(drv, 5.0)
    picos = []
    for k in range(len(up)):
        a = up[k]; b = up[k + 1] if k + 1 < len(up) else len(t) - 1
        picos.append((t[a], ip[a:b].max(), ip[a], vout[a]))
    picos = np.array(picos)
    acima = picos[picos[:, 1] > 4.1]
    out = dict(
        Ip_max=float(ip.max()), t_Ip_max_ms=float(t[ip.argmax()] * 1e3),
        B_Ae_no_Ip_max_T=float(LP * ip.max() / (NP * AE)),
        n_ciclos_Ip_acima_4A1=int(len(acima)),
        intervalo_Ip_acima_4A1_ms=[float(acima[0, 0] * 1e3), float(acima[-1, 0] * 1e3)] if len(acima) else None,
        Vds_max=float(vds.max()), Vc_grampo_max=float(vc.max()), Vbulk_no_Vds_max=float(bulk[vds.argmax()]),
        Vbanco_min=float(vout.min()), t_Vbanco_min_ms=float(t[vout.argmin()] * 1e3), Vo_min=float(vo.min()),
        IL2_max=float(il2.max()), ID1_max=float(idd.max()),
        P_snub_media_aplic_W=trap_avg(vc * vc, t) / R_SN,
    )
    for nome, (a, b) in (("sust", (62e-3, 380e-3)), ("rec", (380e-3, 420e-3))):
        tt = raw.janela(a, b)
        vcs = raw.v("v(snub)") - raw.v("v(bulk)")
        out[f"P_snub_{nome}_W"] = trap_avg(vcs * vcs, tt) / R_SN
        out[f"Vc_max_{nome}"] = float(vcs.max())
        il = raw.v("i(l_pos)")
        out[f"IL2_med_{nome}"] = trap_avg(il, tt); out[f"IL2_rms_{nome}"] = trap_rms(il, tt)
        idm = raw.v("id(m1)"); vds2 = raw.v("v(drain)") - raw.v("v(sw)")
        out[f"Pmos_{nome}_W"] = trap_avg(vds2 * idm, tt)
        del vcs, il, idm, vds2
    fig = dict(t=t.astype(np.float64), ip=ip.astype(np.float32), vds=vds.astype(np.float32), vout=vout.astype(np.float32), vc=vc.astype(np.float32), il2=il2.astype(np.float32), idd=idd.astype(np.float32))
    return out, picos, fig


def main():
    sel = sys.argv[1:] or [c for c in CASOS if c != "curto_220V"] + ["curto_aplic"]
    res_path = HERE / "verificacao_B1_medidas.json"
    res = json.loads(res_path.read_text(encoding="utf-8")) if res_path.exists() else {}
    npz_path = HERE / "dados_figuras.npz"
    figs = dict(np.load(npz_path)) if npz_path.exists() else {}
    for caso in sel:
        if caso == "curto_aplic":
            raw = Raw(RAWDIR / "curto_220V.raw")
            o, picos, f = curto(raw)
            res["curto_220V_aplicacao"] = o
            figs["curto_picos"] = picos
            for k, v in f.items():
                figs[f"curto_{k}"] = v
            # envelope do VCC e de Vo no curto inteiro (decimado)
            t = raw.janela(0.0, raw.t[-1])
            step = max(len(t) // 200000, 1)
            figs["curto_env_t"] = t[::step]
            figs["curto_env_vcc"] = raw.v("v(vcc)")[::step].astype(np.float32)
            figs["curto_env_vo"] = (raw.v("v(vo)") - raw.v("v(sgnd)"))[::step].astype(np.float32)
            figs["curto_env_ip"] = raw.v("i(l_p)")[::step].astype(np.float32)
            print("curto_aplic", json.dumps(o, indent=1))
            del raw
            continue
        cfg = CASOS[caso]
        p = RAWDIR / f"{caso}.raw"
        if not p.exists():
            print("sem raw:", caso); continue
        raw = Raw(p)
        o, d = mede(caso, cfg, raw)
        res[caso] = o
        print(caso, "ok", o["Q1"]["Vds_max"], o["T1"]["Ip_max"], o.get("MCD", {}).get("margem_MCD_pct"))
        # trechos para figuras
        if caso in ("regime_90V_100pct", "regime_264V_100pct", "bulk_min_90V", "llk3pct_264V"):
            # 2 ciclos no vale do bulk (90 V) ou no pico (264 V)
            k = int(np.argmin(d["bulk"])) if "90V" in caso else int(np.argmax(d["vds"]))
            tc = d["t"][k]
            tr = trecho(d, tc - 1.2 * TS, tc + 1.2 * TS, ["t", "vds", "ip", "idd", "vgs", "vc", "isns", "sw", "drv"])
            for kk, v in tr.items():
                figs[f"{caso}_{kk}"] = v
        if caso.startswith("partida"):
            t = d["t"]; step = max(len(t) // 150000, 1)
            for kk in ("t", "vcc", "vo", "ip", "vds"):
                figs[f"{caso}_{kk}"] = d[kk][::step].astype(np.float32 if kk != "t" else np.float64)
        del raw, d
    res_path.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    np.savez_compressed(npz_path, **figs)
    print("gravado", res_path.name, npz_path.name)


if __name__ == "__main__":
    main()
