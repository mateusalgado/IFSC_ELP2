"""Gera o esquematico KiCad (fonte_flyback_12V3A.kicad_sch) da fonte flyback 12 V / 3 A com UC3845,
a partir dos valores finais de 02_Calculos/resultados/*.json.

Convencoes:
  - coordenadas em mm, grade de 1,27 mm; folha A3 paisagem;
  - simbolos das bibliotecas oficiais do KiCad 10 (embutidos em lib_symbols) + simbolo proprio do transformador;
  - transformacao biblioteca (Y para cima) -> esquema (Y para baixo) e rotacao CCW (como no KiCad);
  - ligacoes de potencia por fios; nos de controle por labels locais; terras por simbolos de alimentacao
    PGND (primario) e SGND (secundario).
Saida: fonte_flyback_12V3A.kicad_sch, fonte_flyback_12V3A.kicad_pro, fonte.kicad_sym, sym-lib-table, fp-lib-table,
       netlist_componentes.json
"""
import json
import math
import uuid
from pathlib import Path

from sexp import parse, dumps, QStr, find, find_all, load_symbol, symbol_pins

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "02_Calculos" / "resultados"
LIB = Path("C:/Program Files/KiCad/10.0/share/kicad/symbols") if __import__("os").name=="nt" else Path("/mnt/c/Program Files/KiCad/10.0/share/kicad/symbols")
PROJ = "fonte_flyback_12V3A"
ROOT_UUID = "0f4e2c6a-3b1d-4e0a-9c2d-5a6b7c8d9e01"


def j(name):
    return json.loads((RES / f"{name}.json").read_text(encoding="utf-8"))


ent, fb, tr, sd, sn, uc, sc, cp, em = (j(n) for n in ("entrada", "flyback", "trafo", "saida", "snubber", "uc3845", "semicondutores", "compensador", "emi"))


def U():
    return QStr(str(uuid.uuid4()))


def eng(x, unit):
    """notacao de engenharia com 3 algarismos significativos (serie E96: 6.04k, 21.5k, 9.53k...)"""
    if x >= 1e6:
        s = f"{x/1e6:.3g}M"
    elif x >= 1e3:
        s = f"{x/1e3:.3g}k"
    elif x >= 1:
        s = f"{x:.3g}"
    elif x >= 1e-3:
        s = f"{x*1e3:.3g}m"
    elif x >= 1e-6:
        s = f"{x*1e6:.3g}u"
    elif x >= 1e-9:
        s = f"{x*1e9:.3g}n"
    else:
        s = f"{x*1e12:.3g}p"
    return s + unit


# ------------------------------------------------------------------ footprints
FP = dict(
    R="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal",        # passo 7,62 mm: menor area, ainda cabe uma trilha sob o corpo
    R_V="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P5.08mm_Vertical",        # 1/4 W em pe (descarga do X2)
    R_V254="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P2.54mm_Vertical",     # 1/4 W em pe, passo 2,54 (R8, entre o gate e o sensor; R16, fora da sombra do L2)
    R1W_V="Resistor_THT:R_Axial_DIN0411_L9.9mm_D3.6mm_P5.08mm_Vertical",      # 1 W em pe (partida, sensor): dissipa melhor e ocupa 1/2 da area
    R2W_V="Resistor_THT:R_Axial_DIN0414_L11.9mm_D4.5mm_P5.08mm_Vertical",     # 2 W em pe (RC do diodo de saida)
    R3W_V="Resistor_THT:R_Axial_DIN0617_L17.0mm_D6.0mm_P5.08mm_Vertical",     # 3 W em pe (grampo RCD: 3 W cada no limite de corrente)
    R1W="Resistor_THT:R_Axial_DIN0411_L9.9mm_D3.6mm_P12.70mm_Horizontal",
    R2W="Resistor_THT:R_Axial_DIN0414_L11.9mm_D4.5mm_P15.24mm_Horizontal",
    C_cer="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm",
    C_cer_51="Capacitor_THT:C_Disc_D5.1mm_W3.2mm_P5.00mm",                      # KEMET C322 (esp. 3,18 mm): C6, C7
    C_cer_hv="Capacitor_THT:C_Disc_D7.5mm_W5.0mm_P10.00mm",
    C_film_hv="fonte:C_Rect_L18.0mm_W5.0mm_P15.00mm_ou_P20.00mm",              # grampo (33 nF / 1600 V em maos): passo 15 mm ou, na 2a ilha, 20 mm
    C_X2_10="fonte:C_Rect_L13.0mm_W6.0mm_P10.00mm_ou_P15.00mm",               # X2 68 nF MKP62: passo 10 mm ou, na 2a ilha, 15 mm
    C_film_lv="Capacitor_THT:C_Rect_L7.2mm_W3.5mm_P5.00mm_FKS2_FKP2_MKS2_MKP2",  # filme poliester (compensador)
    C_Y="Capacitor_THT:C_Disc_D12.5mm_W5.0mm_P10.00mm",                        # Vishay VY1 (D <= 12)
    C_X2="fonte:C_Rect_L18.0mm_W8.0mm_P15.00mm_ou_P22.50mm",                   # X2 0,22 uF: passo 15 mm ou, na 2a ilha, 22,5 mm
    C_film="Capacitor_THT:C_Rect_L7.0mm_W2.5mm_P5.00mm",
    C_fkp2="Capacitor_THT:C_Rect_L7.2mm_W4.5mm_P5.00mm_FKS2_FKP2_MKS2_MKP2",   # WIMA FKP2 2,2 nF 250 V (C9)
    CP_bulk="Capacitor_THT:CP_Radial_D22.0mm_P10.00mm_SnapIn",               # rev. B2: 220 uF / 450 V, D 22 mm, passo 10 mm (furo 2 mm: serve snap-in e terminal de fio)
    CP_out="Capacitor_THT:CP_Radial_D10.0mm_P5.00mm",
    CP_vcc="Capacitor_THT:CP_Radial_D8.0mm_P3.50mm",
    D41="Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal",
    D41_762="Diode_THT:D_DO-41_SOD81_P7.62mm_Horizontal",
    D35="Diode_THT:D_DO-35_SOD27_P7.62mm_Horizontal",
    TO220="fonte:TO-220-3_Vertical_Furo1.3",                                    # D1
    TO220F="fonte:TO-220F-3_Vertical_Furo1.3",                             # Q1 em TO-220FP (isolado)
    HS="fonte:Dissipador_FK224_SA220",                                           # Fischer FK 224 SA 220 1: 18 C/W, parafusado M3 (serve no TO-220FP)
    TO92="fonte:TL431_TI_LP",
    DIP8="Package_DIP:DIP-8_W7.62mm_LongPads",                                 # ilhas alongadas: melhor aderencia no fenolite
    DIP4="Package_DIP:DIP-4_W10.16mm",                                         # 400 mil: 8,6 mm entre ilhas (PC817 de 300 mil: abrir os terminais)
    GBU="Diode_THT:Diode_Bridge_Vishay_GBU",
    FUSE="Fuse:Fuseholder_TR5_Littelfuse_No560_No460",                          # fusivel TR5 em soquete: troca sem solda, 10 x 10 mm
    MOV="fonte:RV_Disc_D15.5mm_W5mm_P7.5mm_Furo1.2",                              # S14K275: disco 14 mm (D 15,5 max)
    NTC="fonte:NTC_Disc_D11mm_W5mm_P7.8mm_Furo1.2",                            # NTC 10R SL10 10003 (17 J, passo 7,8 mm, terminal 0,8 mm)
    CM="fonte:Choke_CM_17x19_ilhas_largas",                                    # choke em maos (corpo 17 x 19 mm): ilhas largas, furar onde o pino cair (utils/fp_tolerantes.py)
    L_pos="fonte:L_Toroide_T80_em_pe_P5.00mm",                                # 3,3 uH: 9 espiras de 20 AWG em toroide T80-26 (21 x 7 mm), em pe
    TERM="TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
    TP="TestPoint:TestPoint_THTPad_D2.0mm_Drill1.0mm",
    HOLE="MountingHole:MountingHole_3.2mm_M3",
    TRAFO="fonte:Trafo_EE30_15_14_12pin",                  # E-30/15/14 em carretel horizontal 6+6, fileiras a 23 mm, passo 5 mm (conferido no carretel em 10/12)
)

# ------------------------------------------------------------------ valores finais
R_SN2 = 2 * sn["R"]
VAL = dict(
    F1="T 2A 300V TR5", RV1="S14K275", RT1="NTC 10R", CX1=eng(em["C_X"], "F") + " X2", CX2=eng(em["C_X2"], "F") + " X2",
    L1="10mH CM", BR1="GBU4J", C1=eng(ent["C"], "F") + " 400V", R1="470k", R2="470k",
    R3="82k 1W", R4="82k 1W", T1=f"{tr['nucleo']} Np{tr['Np']} Ns{tr['Ns']} Na{tr['Naux']}",
    D2="UF4007", C2=eng(sn["C"], "F") + " 630V", R5=eng(R_SN2, "") + " 3W", R6=eng(R_SN2, "") + " 3W",
    Q1="STF13N65M2", R7=eng(uc["driver"]["R_G"], ""), D3="1N4148", R8="10k", R9=eng(2 * uc["sense"]["RS"], "") + " 1W", R10=eng(2 * uc["sense"]["RS"], "") + " 1W",
    R11=eng(uc["sense"]["R_filt"], ""), C3=eng(uc["sense"]["C_filt"], "F"), U1="UC3845BN", R12=eng(uc["oscilador"]["RT"], ""), C4=eng(uc["oscilador"]["CT"], "F"),
    C5=eng(uc["partida"]["C_vcc"], "F") + " 35V", C6="100n", C7="1u", D4="UF4004", R13=eng(uc["partida"]["R_aux"], "R"), R14=eng(cp["Rpu"], ""), C8=eng(cp["Cp"], "F"),
    D1="STPS20150CT", R15=eng(sn["rc_diodo"]["R"], "") + " 2W", C9=eng(sn["rc_diodo"]["C"], "F") + " 250V",
    C10="1000u 25V", C11="1000u 25V", C12="1000u 25V", L2=eng(sd["L_pos"], "H"), C13=eng(sd["C_pos"], "F") + " 25V",
    R16=eng(cp["Ra"], ""), R17=eng(cp["Rb"], ""), U2="TL431ACLPR", C14=eng(cp["Cz"], "F"),
    R18="21.5k",   # Rz E96 da BOM (MFR-25FBF52-21K5); compensador.json ainda guarda Rz = 21000 (arredondado)
    R19=eng(cp["Rled"], ""), R20=eng(cp["R_bias"], ""), U3="LTV-817M", CY1=eng(em["C_Y"], "F") + " Y1",
    J1="ENTRADA CA", J2="SAIDA 12V",
)
# rev. B2 (montagem do prototipo, 07/12/2026): pecas que o aluno tem em maos no lugar das da B1.
# Malha conferida com Ra/Rb/Rz/Rled de E24 (MF 85-90 graus, MG 9-23 dB); f_sw = 1,72/(6,2k x 2,2n)/2 = 63 kHz.
VAL.update(
    U1="UC3845AN", Q1="6R190P6", D1="MUR1020CT", D4="UF4007", BR1="GBU08L",
    RV1="07D431K", RT1="NTC 10D-11", C1="220u 450V", C2="33n 1600V", C7="100n", CX2="68n X2",
    U3="PC817", R12="6.2k", R16="9.1k", R17="2.4k", R18="22k", R19="910",
    F1="F 2.5A 250V",                                  # fusível rápido de vidro (ensaios só em 127 e 220 V~)
    CY1=eng(em["C_Y"], "F") + " Y1 NM",                # NM = não montado no protótipo (símbolo marcado DNP)
)
DNP = {"CY1"}

# ------------------------------------------------------------------ simbolos
_cache = {}


def lib_sym(lib, name):
    key = f"{lib}:{name}"
    if key in _cache:
        return _cache[key]
    sym = load_symbol(LIB / f"{lib}.kicad_sym", name)
    ext = find(sym, "extends")
    if ext:
        base = parse(dumps(load_symbol(LIB / f"{lib}.kicad_sym", ext[1])))[0]
        base[1] = QStr(name)
        for sub in find_all(base, "symbol"):
            sub[1] = QStr(sub[1].replace(ext[1], name, 1))
        props = {p[1]: p for p in find_all(base, "property")}
        for p in find_all(sym, "property"):
            if p[1] in props:
                props[p[1]][2] = p[2]
            else:
                base.append(p)
        sym = base
    sym = parse(dumps(sym))[0]
    sym[1] = QStr(key)
    _cache[key] = sym
    return sym


def tl431_symbol():
    part = parse(dumps(lib_sym("Reference_Voltage","TL431LP")))[0]
    part[1] = QStr("fonte:TL431_TI_LP")
    for unit in find_all(part, "symbol"):
        unit[1] = QStr(str(unit[1]).replace("TL431LP","TL431_TI_LP"))
        for pin in find_all(unit,"pin"):
            number=find(pin,"number")
            number[1] = QStr({"1":"3","2":"2","3":"1"}[str(number[1])])
    return part

def trafo_symbol():
    """simbolo proprio: primario (esq.) e auxiliar (esq., embaixo, pinos para baixo) do lado do primario;
    secundario (dir., 2 pinos por terminal) do lado do secundario - o nucleo desenha a barreira de isolacao.
    Pontos: P1 (primario, lado do bulk), S1 (secundario, lado do SGND), A1 (auxiliar, lado do PGND).
    Pino 2 (PT) e pino 8 (SH) sem ligacao."""
    pins = [  # numero, nome, x, y (Y para cima), rot
        ("1", "P1", -10.16, 7.62, 0), ("2", "PT", -10.16, 0, 0), ("3", "P2", -10.16, -7.62, 0),
        ("9", "S2", 10.16, 10.16, 180), ("10", "S2b", 10.16, 7.62, 180), ("6", "S1", 10.16, 2.54, 180), ("7", "S1b", 10.16, 0, 180),
        ("5", "A2", -7.62, -20.32, 90), ("4", "A1", -2.54, -20.32, 90), ("8", "SH", 10.16, -7.62, 180),
    ]
    body = [
        "symbol", QStr("fonte:T_Flyback"),
        ["pin_names", ["offset", 1.016], ["hide", "yes"]], ["exclude_from_sim", "no"], ["in_bom", "yes"], ["on_board", "yes"],
        ["property", QStr("Reference"), QStr("T"), ["at", 0, 17.78, 0], ["effects", ["font", ["size", 1.27, 1.27]]]],
        ["property", QStr("Value"), QStr("T_Flyback"), ["at", 0, 15.24, 0], ["effects", ["font", ["size", 1.27, 1.27]]]],
        ["property", QStr("Footprint"), QStr(FP["TRAFO"]), ["at", 0, 0, 0], ["hide", "yes"], ["effects", ["font", ["size", 1.27, 1.27]]]],
        ["property", QStr("Datasheet"), QStr(""), ["at", 0, 0, 0], ["hide", "yes"], ["effects", ["font", ["size", 1.27, 1.27]]]],
    ]
    g = ["symbol", QStr("T_Flyback_0_1")]

    def stroke():
        return ["stroke", ["width", 0.254], ["type", "default"]]

    def coil(x, y0, y1, n, dirn):
        step = (y1 - y0) / n
        for k in range(n):
            ya, yb = y0 + k * step, y0 + (k + 1) * step
            g.append(["arc", ["start", x, ya], ["mid", x + dirn * abs(step) / 2, (ya + yb) / 2], ["end", x, yb], stroke(), ["fill", ["type", "none"]]])
    coil(-2.54, 7.62, -7.62, 6, -1)        # primario
    coil(2.54, 10.16, 2.54, 3, 1)          # secundario
    coil(-2.54, -10.16, -15.24, 2, -1)     # auxiliar (lado do primario)
    for x in (-0.508, 0.508):
        g.append(["polyline", ["pts", ["xy", x, 12.7], ["xy", x, -16.51]], stroke(), ["fill", ["type", "none"]]])
    for pts in [[(-7.62, 7.62), (-2.54, 7.62)], [(-7.62, -7.62), (-2.54, -7.62)], [(-7.62, 0), (-5.08, 0)],
                [(7.62, 10.16), (2.54, 10.16)], [(7.62, 7.62), (7.62, 10.16)], [(7.62, 2.54), (2.54, 2.54)], [(7.62, 0), (7.62, 2.54)],
                [(7.62, -7.62), (5.08, -7.62)],
                [(-2.54, -10.16), (-7.62, -10.16), (-7.62, -17.78)], [(-2.54, -15.24), (-2.54, -17.78)]]:
        g.append(["polyline", ["pts"] + [["xy", a, b] for a, b in pts], stroke(), ["fill", ["type", "none"]]])
    for (x, y) in [(-3.81, 8.89), (3.81, 1.27), (-3.81, -16.51)]:
        g.append(["circle", ["center", x, y], ["radius", 0.381], stroke(), ["fill", ["type", "outline"]]])
    body.append(g)
    p = ["symbol", QStr("T_Flyback_1_1")]
    for num, nm, x, y, rot in pins:
        p.append(["pin", "passive", "line", ["at", x, y, rot], ["length", 2.54], ["name", QStr(nm), ["effects", ["font", ["size", 1.0, 1.0]]]],
                  ["number", QStr(num), ["effects", ["font", ["size", 1.0, 1.0]]]]])
    body.append(p)
    return body


# ------------------------------------------------------------------ esquematico
TITULO = "Fonte flyback 12 V / 3 A – UC3845 – rev. B5 (montagem) – 14/12/2026 – IFSC EPO II"
GREY = [110, 110, 110, 1]


def _k(p):
    return (round(p[0], 2), round(p[1], 2))


class Sch:
    def __init__(self):
        self.items = []
        self.libs = {}
        self.inst = {}
        self.comps = []
        self.nflag = 0
        self.segs = []          # fios (para juncoes automaticas)

    def place(self, ref, lib_id, value, footprint, x, y, rot=0, lib_node=None, in_bom=True, mirror=None, fr=None, fv=None, hide_val=False):
        """fr/fv: (x, y, justificacao) absolutos do Reference/Value ('L', 'R' ou 'C'); texto sempre na horizontal.
        mirror 'y' (espelho horizontal) aplicado depois da rotacao."""
        if lib_node is None:
            lib, name = lib_id.split(":")
            lib_node = lib_sym(lib, name)
        self.libs.setdefault(lib_id, lib_node)
        pins = symbol_pins(lib_node)
        th = math.radians(rot)
        pos = {}
        for p in pins:
            qx, qy = p["x"], -p["y"]
            sx = x + qx * math.cos(th) + qy * math.sin(th)
            sy = y - qx * math.sin(th) + qy * math.cos(th)
            if mirror == "y":
                sx = 2 * x - sx
            elif mirror == "x":
                sy = 2 * y - sy
            pos[p["number"]] = (round(sx, 2), round(sy, 2))
        self.inst[ref] = dict(lib_id=lib_id, at=(x, y), rot=rot, mirror=mirror, pins=pos)
        prot = (360 - rot) % 360 if rot in (90, 270) else 0     # texto dos campos sempre na horizontal e de pe
        if mirror and rot in (90, 270):
            prot = rot                       # espelho inverte o sentido da rotacao do texto
        if fr is None:
            fr = (x + 2.54, y - 1.27, "L") if rot in (0, 180) else (x, y - 3.3, "C")
        if fv is None:
            fv = (x + 2.54, y + 1.27, "L") if rot in (0, 180) else (x, y + 3.3, "C")

        def just(j):
            if j == "C":
                return []
            jj = {"L": "left", "R": "right"}[j]
            if (mirror == "y") != (rot == 180):       # espelho ou 180 graus invertem a justificacao horizontal
                jj = {"left": "right", "right": "left"}[jj]
            return [["justify", jj]]
        hide_ref = [["hide", "yes"]] if ref.startswith("#") else []
        hv = [["hide", "yes"]] if hide_val else []
        sym = ["symbol", ["lib_id", QStr(lib_id)], ["at", x, y, rot]] + ([["mirror", mirror]] if mirror else []) + [
               ["unit", 1], ["exclude_from_sim", "no"], ["in_bom", "yes" if in_bom else "no"],
               ["on_board", "yes"], ["dnp", "yes" if ref in DNP else "no"], ["uuid", U()],
               ["property", QStr("Reference"), QStr(ref), ["at", fr[0], fr[1], prot]] + hide_ref + [["effects", ["font", ["size", 1.27, 1.27]]] + just(fr[2])],
               ["property", QStr("Value"), QStr(value), ["at", fv[0], fv[1], prot]] + hv + [["effects", ["font", ["size", 1.0, 1.0]]] + just(fv[2])],
               ["property", QStr("Footprint"), QStr(footprint), ["at", x, y, 0], ["hide", "yes"], ["effects", ["font", ["size", 1.27, 1.27]]]],
               ["property", QStr("Datasheet"), QStr(""), ["at", x, y, 0], ["hide", "yes"], ["effects", ["font", ["size", 1.27, 1.27]]]]]
        for p in pins:
            sym.append(["pin", QStr(p["number"]), ["uuid", U()]])
        sym.append(["instances", ["project", QStr(PROJ), ["path", QStr("/" + ROOT_UUID), ["reference", QStr(ref)], ["unit", 1]]]])
        self.items.append(sym)
        if in_bom:
            self.comps.append(dict(ref=ref, value=value, footprint=footprint, lib_id=lib_id))
        return self

    def pin(self, ref, num):
        return self.inst[ref]["pins"][str(num)]

    def wire(self, *pts):
        for a, b in zip(pts[:-1], pts[1:]):
            a, b = _k(a), _k(b)
            if a == b:
                continue
            assert a[0] == b[0] or a[1] == b[1], f"fio diagonal {a} -> {b}"
            self.segs.append((a, b))
            self.items.append(["wire", ["pts", ["xy", a[0], a[1]], ["xy", b[0], b[1]]], ["stroke", ["width", 0.1524], ["type", "default"]], ["uuid", U()]])
        return self

    def junction(self, p):
        self.items.append(["junction", ["at", p[0], p[1]], ["diameter", 0], ["color", 0, 0, 0, 0], ["uuid", U()]])

    def auto_junctions(self):
        """ponto de juncao onde se encontram 3 ou mais pontas (fios + pinos) ou onde um fio termina no meio de outro"""
        from collections import Counter
        ends = Counter()
        for a, b in self.segs:
            ends[a] += 1; ends[b] += 1
        pins = Counter(_k(p) for ins in self.inst.values() for p in ins["pins"].values())
        cand = set(ends) | set(p for p in pins if ends[p])
        for p in sorted(cand):
            n = ends[p] + pins[p]
            for a, b in self.segs:
                if a[0] == b[0] == p[0] and min(a[1], b[1]) < p[1] < max(a[1], b[1]):
                    n += 2
                elif a[1] == b[1] == p[1] and min(a[0], b[0]) < p[0] < max(a[0], b[0]):
                    n += 2
            if n >= 3:
                self.junction(p)

    def label(self, name, p, rot=0):
        just = {0: ["justify", "left", "bottom"], 180: ["justify", "right", "bottom"], 90: ["justify", "left", "bottom"], 270: ["justify", "right", "bottom"]}[rot]
        self.items.append(["label", QStr(name), ["at", p[0], p[1], rot], ["effects", ["font", ["size", 1.27, 1.27]], just], ["uuid", U()]])

    def text(self, s, x, y, size=1.27, bold=False, just="left"):
        eff = ["effects", ["font", ["size", size, size]] + ([["bold", "yes"]] if bold else []), ["justify", just, "bottom"]]
        self.items.append(["text", QStr(s), ["exclude_from_sim", "no"], ["at", x, y, 0], eff, ["uuid", U()]])

    def frame(self, x0, y0, x1, y1, title):
        """moldura tracejada (cinza) de um bloco funcional com o titulo no canto superior esquerdo"""
        self.items.append(["rectangle", ["start", x0, y0], ["end", x1, y1], ["stroke", ["width", 0.254], ["type", "dash"], ["color"] + GREY],
                           ["fill", ["type", "none"]], ["uuid", U()]])
        self.text(title, x0 + 1.905, y0 + 3.81, 1.778, True)

    def dashed(self, *pts):
        self.items.append(["polyline", ["pts"] + [["xy", a, b] for a, b in pts], ["stroke", ["width", 0.254], ["type", "dash_dot"], ["color"] + GREY],
                           ["fill", ["type", "none"]], ["uuid", U()]])

    def nc(self, p):
        self.items.append(["no_connect", ["at", p[0], p[1]], ["uuid", U()]])

    def power(self, net, x, y, rot=0, fv=None):
        """simbolo de terra (PGND/SGND); o nome fica centrado abaixo do simbolo (rot 0) ou onde fv indicar"""
        self.nflag += 1
        if fv is None:
            fv = (x, y + 3.81, "C") if rot == 0 else (x, y, "C")
        self.place(f"#PWR{self.nflag:02d}", "power:GND", net, "", x, y, rot, in_bom=False, fr=(x, y, "C"), fv=fv)

    def flag(self, x, y):
        self.nflag += 1
        self.place(f"#FLG{self.nflag:02d}", "power:PWR_FLAG", "PWR_FLAG", "", x, y, 0, in_bom=False, fr=(x, y, "C"), fv=(x, y - 4.445, "C"))

    def dump(self):
        libs = ["lib_symbols"] + list(self.libs.values())
        doc = ["kicad_sch", ["version", 20260101], ["generator", QStr("eeschema")], ["generator_version", QStr("10.0")], ["uuid", QStr(ROOT_UUID)],
               ["paper", QStr("A3")],
               ["title_block", ["title", QStr(TITULO.rsplit(" – ", 1)[0])],     # o campo Title do A3 comporta ~60 caracteres
                ["date", QStr("2026-12-14")], ["rev", QStr("B5")],
                ["company", QStr("IFSC EPO II - Eletronica de Potencia II - Mateus Salgado Barboza Costa")],
                ["comment", 1, QStr("Gerado por 04_KiCad/gera_sch.py (rev. B5: pecas da montagem, R8 e R16 em pe, L2 em toroide)")]],
               libs] + self.items + [["sheet_instances", ["path", QStr("/"), ["page", QStr("1")]]]]
        return dumps(doc)


def build():
    """Organizacao da folha (A3): linha de cima = caminho de potencia, da esquerda para a direita
    (entrada e protecoes | filtro EMI | retificador e barramento | grampo RCD + T1 | secundario e filtro);
    linha do meio = controle UC3845 | chave e sensor (logo abaixo do T1) | realimentacao (abaixo do secundario);
    faixa de baixo = pontos de teste, sinalizadores de ERC e itens mecanicos.
    A netlist e a mesma da versao anterior (mesmos pinos por rede e os mesmos nomes de label)."""
    s = Sch()
    tsym = trafo_symbol()
    P = s.pin
    W = s.wire
    yL, yN, yB = 50.8, 81.28, 35.56          # fase (L), neutro (N) e barramento CC (BULK)

    # ============================ POSICOES (ordem de place() = ordem do netlist_componentes.json) ============================
    # entrada e protecoes
    s.place("J1", "Connector:Screw_Terminal_01x02", VAL["J1"], FP["TERM"], 22.86, 64.77, 0, mirror="y",
            fr=(22.86, 60.96, "C"), fv=(22.86, 72.39, "C"))                     # pinos a direita: 1 = L (cima), 2 = N (baixo)
    s.place("F1", "Device:Fuse", VAL["F1"], FP["FUSE"], 43.18, yL, 90, fr=(43.18, 47.63, "C"), fv=(43.18, 54.61, "C"))
    s.place("RT1", "Device:Thermistor_NTC", VAL["RT1"], FP["NTC"], 43.18, yN, 90, fr=(43.18, 76.2, "C"), fv=(43.18, 86.36, "C"))
    s.place("RV1", "Device:Varistor", VAL["RV1"], FP["MOV"], 58.42, 66.04, 0)
    # filtro EMI
    s.place("CX1", "Device:C", VAL["CX1"], FP["C_X2"], 76.2, 66.04, 0)
    s.place("R1", "Device:R", VAL["R1"], FP["R_V"], 91.44, 58.42, 0)
    s.place("R2", "Device:R", VAL["R2"], FP["R_V"], 91.44, 73.66, 0)
    s.place("L1", "Device:L_Coupled", VAL["L1"], FP["CM"], 111.76, 66.04, 0, fr=(111.76, 59.69, "C"), fv=(111.76, 73.66, "C"))
    s.place("CX2", "Device:C", VAL["CX2"], FP["C_X2_10"], 121.92, 66.04, 0)
    # retificador e barramento
    s.place("BR1", "Device:D_Bridge_+AA-", VAL["BR1"], FP["GBU"], 147.32, 63.5, 90, fr=(141.6, 55.88, "C"), fv=(141.6, 58.17, "C"))  # + cima, - baixo, CA esq/dir
    s.place("C1", "Device:C_Polarized", VAL["C1"], FP["CP_bulk"], 167.64, 45.72, 0)
    # partida (desenhados no bloco de controle)
    s.place("R3", "Device:R", VAL["R3"], FP["R1W_V"], 33.02, 111.76, 90, fr=(33.02, 108.71, "C"), fv=(33.02, 114.55, "C"))
    s.place("R4", "Device:R", VAL["R4"], FP["R1W"], 45.72, 111.76, 90, fr=(45.72, 108.71, "C"), fv=(45.72, 114.55, "C"))
    # grampo RCD + transformador
    s.place("R5", "Device:R", VAL["R5"], FP["R3W_V"], 190.5, 45.72, 0)
    s.place("R6", "Device:R", VAL["R6"], FP["R3W_V"], 203.2, 45.72, 0)
    s.place("C2", "Device:C", VAL["C2"], FP["C_film_hv"], 215.9, 45.72, 0)
    s.place("D2", "Device:D", VAL["D2"], FP["D41"], 226.06, 57.15, 270, fr=(231.78, 55.88, "C"), fv=(231.78, 58.42, "C"))  # K em cima, A embaixo
    s.place("T1", "fonte:T_Flyback", VAL["T1"], FP["TRAFO"], 251.46, 50.8, 0, lib_node=tsym, fr=(251.46, 30.48, "C"), fv=(251.46, 33.02, "C"))
    # chave e sensor de corrente
    s.place("Q1", "Transistor_FET:Q_NMOS_GDS", VAL["Q1"], FP["TO220F"], 236.22, 116.84, 0, fr=(241.3, 115.57, "L"), fv=(241.3, 118.11, "L"))
    s.place("R7", "Device:R", VAL["R7"], FP["R"], 215.9, 116.84, 90, fr=(215.9, 120.02, "C"), fv=(215.9, 121.92, "C"))
    s.place("D3", "Device:D", VAL["D3"], FP["D35"], 215.9, 110.49, 0, fr=(215.9, 106.68, "C"), fv=(215.9, 108.33, "C"))   # K esq, A dir
    s.place("R8", "Device:R", VAL["R8"], FP["R_V254"], 226.06, 124.46, 0)
    s.place("R9", "Device:R", VAL["R9"], FP["R1W_V"], 238.76, 142.24, 0)
    s.place("R10", "Device:R", VAL["R10"], FP["R1W_V"], 251.46, 142.24, 0)
    # secundario e filtro de saida
    s.place("D1", "Device:D_Schottky_Dual_CommonCathode_AKA", VAL["D1"], FP["TO220"], 281.94, 40.64, 0, fr=(294.64, 38.1, "L"), fv=(294.64, 40.64, "L"))
    s.place("R15", "Device:R", VAL["R15"], FP["R2W_V"], 279.4, 30.48, 90, fr=(279.4, 27.43, "C"), fv=(279.4, 33.27, "C"))
    s.place("C9", "Device:C", VAL["C9"], FP["C_fkp2"], 290.83, 30.48, 90, fr=(290.83, 26.67, "C"), fv=(290.83, 34.04, "C"))
    s.place("C10", "Device:C_Polarized", VAL["C10"], FP["CP_out"], 322.58, 53.34, 0)
    s.place("C11", "Device:C_Polarized", VAL["C11"], FP["CP_out"], 337.82, 53.34, 0)
    s.place("C12", "Device:C_Polarized", VAL["C12"], FP["CP_out"], 353.06, 53.34, 0)
    s.place("L2", "Device:L", VAL["L2"], FP["L_pos"], 365.76, 45.72, 90, fr=(365.76, 42.67, "C"), fv=(365.76, 48.77, "C"))
    s.place("C13", "Device:C_Polarized", VAL["C13"], FP["CP_out"], 378.46, 53.34, 0)
    s.place("J2", "Connector:Screw_Terminal_01x02", VAL["J2"], FP["TERM"], 398.78, 45.72, 0, fr=(398.78, 41.91, "C"), fv=(398.78, 52.07, "C"))  # pinos a esquerda
    # ============================ CONTROLE ============================
    ux, uy = 106.68, 139.7
    s.place("U1", "Regulator_Controller:UC3845_DIP8", VAL["U1"], FP["DIP8"], ux, uy, 0, fr=(ux + 2.54, uy - 8.89, "L"), fv=(ux + 2.54, uy + 11.43, "L"))
    s.place("R12", "Device:R", VAL["R12"], FP["R"], 81.28, 146.05, 0)
    s.place("C4", "Device:C", VAL["C4"], FP["C_cer"], 81.28, 160.02, 0)
    s.place("C7", "Device:C", VAL["C7"], FP["C_cer_51"], 71.12, 146.05, 0)
    s.place("R14", "Device:R", VAL["R14"], FP["R"], 68.58, 128.27, 0)
    s.place("C8", "Device:C", VAL["C8"], FP["C_cer"], 50.8, 138.43, 0)
    s.place("U3", "Isolator:PC817", VAL["U3"], FP["DIP4"], 287.02, 127.0, 0, mirror="y", fr=(287.02, 119.38, "C"), fv=(287.02, 121.29, "C"))  # LED a direita (secundario)
    s.place("R11", "Device:R", VAL["R11"], FP["R"], 132.08, 144.78, 90, fr=(132.08, 141.73, "C"), fv=(132.08, 147.57, "C"))
    s.place("C3", "Device:C", VAL["C3"], FP["C_cer"], 124.46, 148.59, 0, fr=(121.92, 147.32, "R"), fv=(121.92, 149.86, "R"))
    s.place("C5", "Device:C_Polarized", VAL["C5"], FP["CP_vcc"], 81.28, 116.84, 0)
    s.place("C6", "Device:C", VAL["C6"], FP["C_cer_51"], 96.52, 116.84, 0)
    s.place("R13", "Device:R", VAL["R13"], FP["R"], 121.92, 111.76, 90, fr=(121.92, 108.71, "C"), fv=(121.92, 114.55, "C"))
    s.place("D4", "Device:D", VAL["D4"], FP["D41_762"], 134.62, 111.76, 0, fr=(134.62, 108.2, "C"), fv=(134.62, 114.81, "C"))  # K esq, A dir
    # ============================ REALIMENTACAO ============================
    s.place("R16", "Device:R", VAL["R16"], FP["R_V254"], 342.9, 132.08, 0)
    s.place("R17", "Device:R", VAL["R17"], FP["R"], 342.9, 147.32, 0)
    s.place("U2", "fonte:TL431_TI_LP", VAL["U2"], FP["TO92"], 325.12, 139.7, 90, lib_node=tl431_symbol(), mirror="y",
            fr=(318.77, 140.97, "C"), fv=(318.77, 143.51, "C"))                  # K cima, A baixo, REF a direita
    s.place("R18", "Device:R", VAL["R18"], FP["R"], 331.47, 129.54, 90, fr=(331.47, 126.49, "C"), fv=(331.47, 132.33, "C"))
    s.place("C14", "Device:C", VAL["C14"], FP["C_film_lv"], 323.85, 129.54, 90, fr=(323.85, 125.73, "C"), fv=(323.85, 133.1, "C"))
    s.place("R19", "Device:R", VAL["R19"], FP["R"], 302.26, 116.84, 0)
    s.place("R20", "Device:R", VAL["R20"], FP["R"], 309.88, 128.27, 0)
    s.place("CY1", "Device:C", VAL["CY1"], FP["C_Y"], 274.32, 66.04, 180, fr=(279.4, 64.77, "C"), fv=(280.67, 67.31, "C"))  # pino 2 (SGND) em cima
    # pontos de teste e furos
    TPS = ["BULK", "DRAIN", "SW", "GATE", "VCC", "VREF", "COMP", "CS", "PGND", "VO", "SGND"]
    ytp = 220.98
    for i, nm in enumerate(TPS, start=1):
        x = 22.86 + (i - 1) * 17.78
        s.place(f"TP{i}", "Connector:TestPoint", nm, FP["TP"], x, ytp, 0, in_bom=False, fr=(x + 1.905, ytp - 3.81, "L"), fv=(x + 1.905, ytp - 1.524, "L"))
    s.place("HS1", "Mechanical:Heatsink", "FK224 18C/W (Q1)", FP["HS"], 241.3, 222.25, 0)
    s.place("HS2", "Mechanical:Heatsink", "FK224 18C/W (D1)", FP["HS"], 276.86, 222.25, 0)
    for i in range(1, 5):
        s.place(f"H{i}", "Mechanical:MountingHole", "M3", FP["HOLE"], 312.42 + (i - 1) * 20.32, 222.25, 0, in_bom=False)

    # ============================ FIOS ============================
    # ---- entrada: J1 -> F1 (L) / RT1 (N) -> varistor
    j1a, j1b = P("J1", 1), P("J1", 2)          # rev. B1 (face simples): pino 1 = L (fusivel), pino 2 = N (NTC)
    W(j1a, (33.02, j1a[1]), (33.02, yL), P("F1", 1))
    W(j1b, (35.56, j1b[1]), (35.56, yN), P("RT1", 1))
    rv1, rv2 = P("RV1", 1), P("RV1", 2)
    cx1a, cx1b = P("CX1", 1), P("CX1", 2)
    r1a, r1b, r2a, r2b = P("R1", 1), P("R1", 2), P("R2", 1), P("R2", 2)
    l1_1, l1_2, l1_3, l1_4 = P("L1", 1), P("L1", 2), P("L1", 3), P("L1", 4)
    jl = l1_1[0] - 2.54                          # descida dos trilhos ate o choke
    W(P("F1", 2), (rv1[0], yL), (cx1a[0], yL), (r1a[0], yL), (jl, yL))
    W(P("RT1", 2), (rv2[0], yN), (cx1b[0], yN), (r2b[0], yN), (jl, yN))
    W((rv1[0], yL), rv1); W((rv2[0], yN), rv2)
    W((cx1a[0], yL), cx1a); W((cx1b[0], yN), cx1b)
    W((r1a[0], yL), r1a); W(r1b, r2a); W(r2b, (r2b[0], yN))
    W((jl, yL), (jl, l1_1[1]), l1_1)
    W((jl, yN), (jl, l1_3[1]), l1_3)
    # ---- depois do choke: CX2 e ponte
    jo = l1_2[0] + 2.54
    cx2a, cx2b = P("CX2", 1), P("CX2", 2)
    brp, brac_l, brac_r, brm = P("BR1", 1), P("BR1", 2), P("BR1", 3), P("BR1", 4)
    W(l1_2, (jo, l1_2[1]), (jo, yL), (cx2a[0], yL), (brac_l[0] - 2.54, yL), (brac_l[0] - 2.54, brac_l[1]), brac_l)
    W(l1_4, (jo, l1_4[1]), (jo, yN), (cx2b[0], yN), (brac_r[0] + 2.54, yN), (brac_r[0] + 2.54, brac_r[1]), brac_r)
    W((cx2a[0], yL), cx2a); W((cx2b[0], yN), cx2b)
    W(brm, (brm[0], brm[1] + 2.54)); s.power("PGND", brm[0], brm[1] + 2.54)
    # ---- barramento CC (BULK)
    c1a, c1b = P("C1", 1), P("C1", 2)
    r5a, r5b, r6a, r6b = P("R5", 1), P("R5", 2), P("R6", 1), P("R6", 2)
    c2a, c2b = P("C2", 1), P("C2", 2)
    d2k, d2a = P("D2", 1), P("D2", 2)
    t1p1, t1pt, t1p2 = P("T1", 1), P("T1", 2), P("T1", 3)
    xp = t1p1[0] - 2.54                          # coluna dos fios do primario (BULK em cima, DRAIN embaixo)
    W((brp[0] - 5.08, yB), (brp[0], yB), (c1a[0], yB), (r5a[0], yB), (r6a[0], yB), (c2a[0], yB), (xp, yB), (xp, t1p1[1]), t1p1)
    s.label("BULK", (brp[0] - 5.08, yB), 180)
    W(brp, (brp[0], yB))
    W((c1a[0], yB), c1a); W(c1b, (c1b[0], c1b[1] + 2.54)); s.power("PGND", c1b[0], c1b[1] + 2.54)
    # ---- grampo RCD
    yc = d2k[1]
    W((r5a[0], yB), r5a); W((r6a[0], yB), r6a); W((c2a[0], yB), c2a)
    W(r5b, (r5b[0], yc)); W(r6b, (r6b[0], yc)); W(c2b, (c2b[0], yc))
    W((r5b[0], yc), (r6b[0], yc), (c2b[0], yc), d2k)
    # ---- primario: P2 -> dreno (fio direto ate o Q1, abaixo)
    s.nc(t1pt)
    qg, qd, qs = P("Q1", 1), P("Q1", 2), P("Q1", 3)
    ydd = d2a[1] + 5.08
    W(t1p2, (xp, t1p2[1]), (xp, ydd), (xp, 86.36), qd)
    W(d2a, (d2a[0], ydd), (xp, ydd))
    W((xp, 86.36), (xp - 5.08, 86.36)); s.label("DRAIN", (xp - 5.08, 86.36), 180)
    # ---- auxiliar: A2 -> AUX (label), A1 (ponto) -> PGND
    t1a2, t1a1 = P("T1", 5), P("T1", 4)
    W(t1a2, (t1a2[0], t1a2[1] + 5.08)); s.label("AUX", (t1a2[0], t1a2[1] + 5.08), 270)
    W(t1a1, (t1a1[0], t1a1[1] + 2.54)); s.power("PGND", t1a1[0], t1a1[1] + 2.54)
    # ---- secundario: S2/S2b -> anodos do D1 ; S1/S1b (ponto) -> SGND
    t1s2, t1s2b, t1s1, t1s1b, t1sh = P("T1", 9), P("T1", 10), P("T1", 6), P("T1", 7), P("T1", 8)
    s.nc(t1sh)
    d1a1, d1k, d1a2 = P("D1", 1), P("D1", 2), P("D1", 3)
    xs1, xs2, xlp = t1s1[0] + 5.08, t1s2[0] + 7.62, t1s2[0] + 10.16
    ylp = d1a1[1] - 5.08
    W(t1s2, (xs2, t1s2[1]), (xlp, t1s2[1]), d1a1)
    W(t1s2b, (xs2, t1s2b[1]), (xs2, t1s2[1]))
    W(d1a2, (d1a2[0] + 2.54, d1a2[1]), (d1a2[0] + 2.54, ylp), (xlp, ylp), (xlp, t1s2[1]))
    r15a, r15b, c9a, c9b = P("R15", 1), P("R15", 2), P("C9", 1), P("C9", 2)
    xrc = 309.88                                  # retorno do RC do diodo ao catodo
    W((xlp, ylp), (xlp, r15a[1]), r15a); W(r15b, c9a); W(c9b, (xrc, c9b[1]), (xrc, d1k[1]))
    ygs = 60.96                                   # trilho do SGND
    W(t1s1, (xs1, t1s1[1]), (xs1, ygs)); W(t1s1b, (xs1, t1s1b[1]))
    W((xs1, ygs), (xs1, ygs + 2.54)); s.power("SGND", xs1, ygs + 2.54)
    cy1, cy2 = P("CY1", 1), P("CY1", 2)          # rev. B1: Y1 do barramento CC ao retorno do secundario, junto ao T1
    W(cy2, (cy2[0], ygs)); W(cy1, (cy1[0], cy1[1] + 2.54)); s.label("BULK", (cy1[0], cy1[1] + 2.54), 270)
    # ---- banco de capacitores + LC + saida
    l2a, l2b = P("L2", 1), P("L2", 2)
    c13a, c13b = P("C13", 1), P("C13", 2)
    j2a, j2b = P("J2", 1), P("J2", 2)
    yo = d1k[1]
    caps = [P(r, 1) for r in ("C10", "C11", "C12")]
    W(d1k, (xrc, yo), *[(c[0], yo) for c in caps], l2a)
    xj2 = j2b[0] - 2.54
    W(l2b, (c13a[0], yo), (xj2 - 5.08, yo), j2a)
    W((c13a[0], yo), c13a)
    W((xj2 - 5.08, yo), (xj2 - 5.08, yo - 2.54)); s.label("VO", (xj2 - 5.08, yo - 2.54), 90)
    gnd_x = [xs1, cy2[0]]
    for ref in ("C10", "C11", "C12"):
        a, b = P(ref, 1), P(ref, 2)
        W((a[0], yo), a); W(b, (b[0], ygs)); gnd_x.append(b[0])
    W(c13b, (c13b[0], ygs)); gnd_x.append(c13b[0])
    W(j2b, (xj2, j2b[1]), (xj2, ygs))
    W(*[(x, ygs) for x in sorted(set(gnd_x + [xj2]))])
    s.text("C10-C12: 3 x 1000 uF 25 V (baixa ESR) + filtro LC 3,3 uH / 470 uF", 318.77, 67.31, 1.27)
    s.text("CY1 (Y1): BULK -> SGND junto ao T1", 281.94, 74.93, 1.27)

    # ---- chave: gate (Rg || D de desligamento, Rgs) e sensor de corrente
    r7a, r7b = P("R7", 1), P("R7", 2)
    d3k, d3a = P("D3", 1), P("D3", 2)
    xa, xb = r7a[0] - 2.54, r7b[0] + 2.54
    r8a, r8b = P("R8", 1), P("R8", 2)
    W((r7a[0] - 8.89, r7a[1]), (xa, r7a[1]), r7a); s.label("DRV", (r7a[0] - 8.89, r7a[1]), 180)
    W(d3k, (xa, d3k[1]), (xa, r7a[1]))
    W(d3a, (xb, d3a[1]), (xb, r7b[1]))
    xgl = r8a[0] + 2.54
    W(r7b, (xb, r7b[1]), (r8a[0], r7b[1]), (xgl, r7b[1]), qg)
    W(r8a, (r8a[0], qg[1]))
    W((xgl, qg[1]), (xgl, qg[1] - 3.81)); s.label("GATE", (xgl, qg[1] - 3.81), 90)
    r9a, r9b, r10a, r10b = P("R9", 1), P("R9", 2), P("R10", 1), P("R10", 2)
    ys8 = r8b[1] + 2.54
    ysw = r9a[1] - 3.81
    W(qs, (qs[0], ys8), (qs[0], ysw), r9a)
    W(r8b, (r8b[0], ys8), (qs[0], ys8))
    W((qs[0], ysw), (r10a[0], ysw), (r10a[0] + 5.08, ysw)); W((r10a[0], ysw), r10a)
    s.label("SW", (r10a[0] + 5.08, ysw))
    yrs = r9b[1] + 2.54
    W(r9b, (r9b[0], yrs), (r10b[0], yrs), r10b)
    W((r9b[0], yrs), (r9b[0], yrs + 2.54)); s.power("PGND", r9b[0], yrs + 2.54)
    s.text("Rsense = R9 || R10 = 0,34 ohm (0,68 ohm 1 W cada)", 196.85, 161.29, 1.27)
    s.text("Desligamento rapido: D3 em paralelo com R7", 196.85, 164.59, 1.27)

    # ---- controle: VCC (partida + auxiliar)
    comp, fbp, cs, rc, gnd, out, vcc, vref = (P("U1", n) for n in ("1", "2", "3", "4", "5", "6", "7", "8"))
    yv = P("R3", 1)[1]
    r3a, r3b, r4a, r4b = P("R3", 1), P("R3", 2), P("R4", 1), P("R4", 2)
    c5a, c5b, c6a, c6b = P("C5", 1), P("C5", 2), P("C6", 1), P("C6", 2)
    r13a, r13b, d4k, d4a = P("R13", 1), P("R13", 2), P("D4", 1), P("D4", 2)
    W((r3a[0] - 3.81, yv), r3a); s.label("BULK", (r3a[0] - 3.81, yv), 180)
    W(r3b, r4a)
    xvl = 60.96
    W(r4b, (xvl, yv), (c5a[0], yv), (c6a[0], yv), (vcc[0], yv), r13a)
    W((xvl, yv), (xvl, yv - 2.54)); s.label("VCC", (xvl, yv - 2.54), 90)
    W((c5a[0], yv), c5a); W((c6a[0], yv), c6a); W((vcc[0], yv), vcc)
    W(c5b, (c5b[0], c5b[1] + 2.54)); s.power("PGND", c5b[0], c5b[1] + 2.54)
    W(c6b, (c6b[0], c6b[1] + 2.54)); s.power("PGND", c6b[0], c6b[1] + 2.54)
    W(r13b, d4k)
    W(d4a, (d4a[0] + 5.08, d4a[1])); s.label("AUX", (d4a[0] + 5.08, d4a[1]))
    # ---- COMP (pull-up R14, polo C8) e FB aterrado
    r14a, r14b, c8a, c8b = P("R14", 1), P("R14", 2), P("C8", 1), P("C8", 2)
    xcl = c8a[0] - 10.16
    W(comp, (r14b[0], comp[1]), (c8a[0], comp[1]), (xcl, comp[1])); s.label("COMP", (xcl, comp[1]), 180)
    W(r14b, (r14b[0], comp[1]))
    W(r14a, (r14a[0], r14a[1] - 2.54)); s.label("VREF", (r14a[0], r14a[1] - 2.54), 90)
    W(c8b, (c8b[0], c8b[1] + 2.54)); s.power("PGND", c8b[0], c8b[1] + 2.54)
    W(fbp, (fbp[0] - 2.54, fbp[1])); s.power("PGND", fbp[0] - 2.54, fbp[1], 270, fv=(fbp[0] - 8.26, fbp[1], "C"))
    # ---- VREF (C7) e oscilador (RT R12 / CT C4)
    r12a, r12b, c4a, c4b = P("R12", 1), P("R12", 2), P("C4", 1), P("C4", 2)
    c7a, c7b = P("C7", 1), P("C7", 2)
    xvr = c7a[0] - 5.08
    W(vref, (r12a[0], vref[1]), (c7a[0], vref[1]), (xvr, vref[1])); s.label("VREF", (xvr, vref[1]), 180)
    W(c7b, (c7b[0], c7b[1] + 2.54)); s.power("PGND", c7b[0], c7b[1] + 2.54)
    xrc2 = rc[0] - 2.54
    yrc = r12b[1] + 5.08
    W(rc, (xrc2, rc[1]), (xrc2, yrc), (r12b[0], yrc), r12b)
    W((r12b[0], yrc), c4a)
    W(c4b, (c4b[0], c4b[1] + 2.54)); s.power("PGND", c4b[0], c4b[1] + 2.54)
    # ---- saida, CS (filtro RC junto ao pino 3) e GND
    W(out, (out[0] + 7.62, out[1])); s.label("DRV", (out[0] + 7.62, out[1]))
    r11a, r11b, c3a, c3b = P("R11", 1), P("R11", 2), P("C3", 1), P("C3", 2)
    W(cs, c3a, r11a)
    W(c3a, (c3a[0], c3a[1] - 2.54)); s.label("CS", (c3a[0], c3a[1] - 2.54), 90)
    W(r11b, (r11b[0] + 6.35, r11b[1])); s.label("SW", (r11b[0] + 6.35, r11b[1]))
    W(c3b, (c3b[0], c3b[1] + 2.54)); s.power("PGND", c3b[0], c3b[1] + 2.54)
    W(gnd, (gnd[0], gnd[1] + 2.54)); s.power("PGND", gnd[0], gnd[1] + 2.54)
    xt = 20.32
    s.text("RT/CT = 6,2 k / 2,2 nF: f_osc = 126 kHz, f_sw = 63 kHz (UC3845: D <= 50 %)", xt, 175.26)
    s.text("FB (pino 2) aterrado: o erro vem do TL431 pelo opto U3, que puxa o COMP", xt, 179.07)
    s.text("Partida: R3 + R4 = 164 k do BULK ao VCC; regime: enrolamento auxiliar (Na = 12) por D4 e R13", xt, 182.88)
    s.text("Filtro do ISENSE (R11 1 k / C3 100 pF) e C6 100 nF junto aos pinos 3 e 7 do U1", xt, 186.69)

    # ---- realimentacao: opto + TL431 + divisor
    o1, o2, o3, o4 = P("U3", 1), P("U3", 2), P("U3", 3), P("U3", 4)
    W(o4, (o4[0] - 5.08, o4[1])); s.label("COMP", (o4[0] - 5.08, o4[1]), 180)
    W(o3, (o3[0] - 2.54, o3[1]), (o3[0] - 2.54, o3[1] + 2.54)); s.power("PGND", o3[0] - 2.54, o3[1] + 2.54)
    rl1, rl2, rbias1, rbias2 = P("R19", 1), P("R19", 2), P("R20", 1), P("R20", 2)
    W(o1, (rl1[0], o1[1]), rbias1); W(rl2, (rl1[0], o1[1]))
    s.label("LEDA", (rl1[0], o1[1]), 180)
    W(rl1, (rl1[0], rl1[1] - 2.54)); s.label("VO", (rl1[0], rl1[1] - 2.54), 90)
    ra1, ra2, rb1, rb2 = P("R16", 1), P("R16", 2), P("R17", 1), P("R17", 2)
    tref, ta, tk = P("U2", 3), P("U2", 2), P("U2", 1)
    rz1, rz2, cz1, cz2 = P("R18", 1), P("R18", 2), P("C14", 1), P("C14", 2)
    yka = tk[1]
    xka = o2[0] + 2.54
    W(o2, (xka, o2[1]), (xka, yka), (rbias2[0], yka), (cz1[0], yka), tk)
    W(rbias2, (rbias2[0], yka))
    s.label("KA", (xka, yka))
    W((cz1[0], yka), cz1)
    W(rz2, (rz2[0], tref[1]))
    W(tref, (rz2[0], tref[1]), (ra2[0], tref[1]))
    W(ra2, (ra2[0], tref[1]), rb1)
    W(ta, (ta[0], ta[1] + 2.54)); s.power("SGND", ta[0], ta[1] + 2.54)
    W(rb2, (rb2[0], rb2[1] + 2.54)); s.power("SGND", rb2[0], rb2[1] + 2.54)
    W(ra1, (ra1[0], ra1[1] - 2.54)); s.label("VO", (ra1[0], ra1[1] - 2.54), 90)
    xb8 = P("U3", 1)[0] - 7.62                   # eixo do opto = barreira de isolacao
    s.dashed((xb8, 104.14), (xb8, 117.48))
    s.dashed((xb8, 134.62), (xb8, 160.02))
    s.text("primario", xb8 - 1.27, 106.68, 1.27, just="right")
    s.text("secundario", xb8 + 1.27, 106.68, 1.27)
    xt = 300.99
    s.text("Vo = 2,495 V x (1 + R16/R17) = 11,96 V", xt, 165.1)
    s.text("Compensador tipo 2: R18 + C14 entre K e REF do TL431; polo C8 no COMP", xt, 168.91)
    s.text("R19: corrente do LED do opto; R20: polarizacao minima do TL431", xt, 172.72)
    s.text("TL431 (TI, TO-92 LP): pinos 1-2-3 = K-A-REF", xt, 176.53)

    # ---- pontos de teste (labels com o nome da rede) e sinalizadores de ERC
    for i, nm in enumerate(TPS, start=1):
        p = P(f"TP{i}", 1)
        W(p, (p[0], p[1] + 3.81))
        if nm in ("PGND", "SGND"):
            s.power(nm, p[0], p[1] + 3.81)
        else:
            s.label(nm, (p[0], p[1] + 3.81))
    yfl = 238.76
    W((25.4, yfl), (30.48, yfl)); s.label("VCC", (25.4, yfl), 180); s.flag(30.48, yfl)
    for x, net in ((55.88, "PGND"), (81.28, "SGND")):
        W((x, yfl), (x, yfl + 2.54)); s.flag(x, yfl); s.power(net, x, yfl + 2.54)
    s.text("PWR_FLAG (ERC): VCC, PGND e SGND", 96.52, 240.03)

    # ---- molduras dos blocos funcionais
    r1y0, r1y1, r2y0, r2y1, r3y0, r3y1 = 17.78, 91.44, 96.52, 194.31, 200.66, 247.65
    s.frame(14.605, r1y0, 68.58, r1y1, "ENTRADA E PROTECOES")
    s.frame(70.485, r1y0, 134.62, r1y1, "FILTRO EMI")
    s.frame(136.525, r1y0, 183.515, r1y1, "RETIFICADOR E BARRAMENTO CC")
    s.frame(185.42, r1y0, 263.525, r1y1, "GRAMPO RCD + TRANSFORMADOR T1")
    s.frame(265.43, r1y0, 405.13, r1y1, "SECUNDARIO E FILTRO DE SAIDA")
    s.frame(14.605, r2y0, 188.595, r2y1, "CONTROLE UC3845 (modo corrente de pico, 65 kHz)")
    s.frame(190.5, r2y0, 263.525, r2y1, "CHAVE E SENSOR DE CORRENTE")
    s.frame(265.43, r2y0, 405.13, r2y1, "REALIMENTACAO (TL431 + optoacoplador)")
    s.frame(14.605, r3y0, 228.6, r3y1, "PONTOS DE TESTE E SINALIZADORES DE ERC")
    s.frame(230.505, r3y0, 405.13, r3y1, "MECANICOS (dissipadores e furos M3)")
    s.text(TITULO, 15.24, 256.54, 2.54, True)
    s.text("PGND = retorno do primario (- do barramento); SGND = retorno do secundario. Ligados apenas por CY1 (Y1).", 15.24, 262.89, 1.27)
    s.text("Rev. B5: pecas da montagem sobre os valores da B1 (02_Calculos/resultados/*.json). Pontos (.) do T1: P1, S1 e A1 - flyback: secundario e auxiliar em fase.", 15.24, 266.7, 1.27)
    s.auto_junctions()
    return s


if __name__ == "__main__":
    s = build()
    (HERE / f"{PROJ}.kicad_sch").write_text(s.dump(), encoding="utf-8")
    lib = ["kicad_symbol_lib", ["version", 20241209], ["generator", QStr("kicad_symbol_editor")], ["generator_version", QStr("9.0")]]
    t = parse(dumps(trafo_symbol()))[0]; t[1] = QStr("T_Flyback")
    lib.append(t)
    u=tl431_symbol(); u[1]=QStr("TL431_TI_LP"); lib.append(u)
    (HERE / "fonte.kicad_sym").write_text(dumps(lib), encoding="utf-8")
    pro = {"board": {"design_settings": {}, "layer_presets": [], "viewports": []}, "libraries": {"pinned_footprint_libs": [], "pinned_symbol_libs": []},
           "meta": {"filename": f"{PROJ}.kicad_pro", "version": 3}, "net_settings": {"classes": [{"name": "Default", "clearance": 0.3, "track_width": 0.5, "via_diameter": 0.8, "via_drill": 0.4}]},
           "pcbnew": {"page_layout_descr_file": ""}, "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []}, "sheets": [[ROOT_UUID, "Root"]], "text_variables": {}}
    if not (HERE / f"{PROJ}.kicad_pro").exists(): (HERE / f"{PROJ}.kicad_pro").write_text(json.dumps(pro, indent=2), encoding="utf-8")
    (HERE / "sym-lib-table").write_text('(sym_lib_table\n  (version 7)\n  (lib (name "fonte")(type "KiCad")(uri "${KIPRJMOD}/fonte.kicad_sym")(options "")(descr "simbolos do projeto"))\n)\n', encoding="utf-8")
    (HERE / "fp-lib-table").write_text('(fp_lib_table\n  (version 7)\n  (lib (name "fonte")(type "KiCad")(uri "${KIPRJMOD}/fonte.pretty")(options "")(descr "footprints do projeto"))\n)\n', encoding="utf-8")
    (HERE / "netlist_componentes.json").write_text(json.dumps(s.comps, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"ok: {len(s.comps)} componentes, {sum(1 for i in s.items if i[0]=='wire')} fios")
