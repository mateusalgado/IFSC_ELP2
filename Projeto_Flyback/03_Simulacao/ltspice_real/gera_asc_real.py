"""Gera o esquemático LTspice "como o real" da fonte flyback rev. B1 (ltspice_real/flyback_real_*.asc).

- Mesmos componentes, referências, valores e ligações do KiCad (04_KiCad/netlist.net, só leitura):
  cada peça do KiCad é UM símbolo (U1, U2, U3, T1, L1, Q1, D1, BR1, RV1...), sem desenhar o interior dos modelos.
- Modelos: oficiais dos fabricantes em modelos_oficiais/ (ST, TI, Vishay) e da biblioteca do LTspice;
  os que não existem estão em modelos_proprios/proprios.lib (T1, L1, RV1, U3, adaptador do U1).
- Parasitas (ESR, resistência CC, impedância da rede) ficam como parâmetro da própria peça (Rser/Rpar) ou dentro do modelo.
- Rótulos de rede com os nomes da placa (BULK, DRAIN, SW, GATE, VCC, VREF, COMP, CS, VO, SGND; PGND = terra 0)
  e os pontos de teste TP1..TP11 marcados no desenho.
- Desenho com a classe Esquema de ../gera_asc.py (mesma ideia: símbolos, fios, rótulos automáticos e conferência
  de conectividade antes de gravar).

Uso (Python do KiCad):
    python gera_asc_real.py              -> gera os 5 casos (.asc) e os símbolos (.asy)
    python gera_asc_real.py --verifica   -> também netlista cada .asc no LTspice (pasta fora do repositório) e
                                            confere peça a peça os nós contra o netlist do KiCad
"""
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import gera_asc as GA                                   # noqa: E402  (classe Esquema, SYM, tr)

KICAD_NET = HERE.parent.parent / "04_KiCad" / "netlist.net"
EXE = Path(os.getenv("LOCALAPPDATA", "")) / "Programs/ADI/LTspice/LTspice.exe"
RUNS = Path.home() / "ELP2_sim_runs" / "REAL"

# ===================================================================================== símbolos próprios (.asy)
# cada símbolo: (pinos em ordem SPICE [(nome, x, y, justificação)], desenho, texto do valor padrão)
PIN_DIR = {"LEFT": (-1, 0), "RIGHT": (1, 0), "TOP": (0, -1), "BOTTOM": (0, 1)}


def _asy(pinos, desenho, valor, desc, win0=(0, -16), win3=(0, 16)):
    L = ["Version 4", "SymbolType BLOCK"] + desenho
    L += [f"WINDOW 0 {win0[0]} {win0[1]} Left 2", f"WINDOW 3 {win3[0]} {win3[1]} Left 2",
          f"SYMATTR Value {valor}", "SYMATTR Prefix X", f"SYMATTR Description {desc}"]
    for i, (nome, x, y, j, num) in enumerate(pinos, 1):
        L += [f"PIN {x} {y} {'NONE' if j in ('TOP', 'BOTTOM') else j} 8", f"PINATTR PinName {nome}", f"PINATTR SpiceOrder {i}"]
    return "\r\n".join(L) + "\r\n"


def _t(x, y, s, j="Left", tam=1):
    return f"TEXT {x} {y} {j} {tam} {s}"


SIMBOLOS = {}
# U1 - UC3845BN DIP-8: ordem SPICE = COMP FB CS RT/CT GND OUT VCC VREF (pinos 1..8)
_u1 = [("COMP", -128, -48, "LEFT", 1), ("FB", -128, -16, "LEFT", 2), ("CS", -128, 16, "LEFT", 3), ("RC", -128, 48, "LEFT", 4),
       ("GND", 128, 48, "RIGHT", 5), ("OUT", 128, 16, "RIGHT", 6), ("VCC", 128, -16, "RIGHT", 7), ("VREF", 128, -48, "RIGHT", 8)]
_d = ["RECTANGLE Normal -96 -80 96 80"]
for nome, x, y, j, num in _u1:
    _d.append(f"LINE Normal {x} {y} {-96 if x < 0 else 96} {y}")
    _d.append(_t(x + (8 if x < 0 else -8), y - 8, str(num), "Left" if x < 0 else "Right", 0))
    _d.append(_t(-88 if x < 0 else 88, y, nome if nome != "RC" else "RT/CT", "Left" if x < 0 else "Right", 1))
_d.append(_t(0, -64, "UC3845BN", "Center", 1))
SIMBOLOS["UC3845BN_DIP8"] = (_u1, _d, "UC3845BN", "UC3845BN DIP-8 (modelo TI UCC28C45 + adaptador de consumo)", (-96, -112), (-96, 96))

# T1 - transformador: P1 P2 A1 A2 S1 S2 (pinos 1, 3, 4, 5, 6/7, 9/10 do carretel)
_t1 = [("P1", -96, -80, "LEFT", "1"), ("P2", -96, -16, "LEFT", "3"), ("A1", -96, 96, "LEFT", "4"), ("A2", -96, 32, "LEFT", "5"),
       ("S1", 96, -16, "RIGHT", "6/7"), ("S2", 96, -80, "RIGHT", "9/10")]
_d = ["RECTANGLE Normal -64 -96 64 112", "LINE Normal -4 -96 -4 112", "LINE Normal 4 -96 4 112"]
for nome, x, y, j, num in _t1:
    xi = -64 if x < 0 else 64
    _d.append(f"LINE Normal {x} {y} {xi} {y}")
    _d.append(_t(x + (8 if x < 0 else -8), y - 8, num, "Left" if x < 0 else "Right", 0))
for x0, y0, y1 in ((-40, -80, -16), (-40, 32, 96), (40, -80, -16)):      # enrolamentos (semicírculos)
    for k in range(4):
        ya = y0 + k * (y1 - y0) / 4
        yb = ya + (y1 - y0) / 4
        sx = -1 if x0 < 0 else 1
        _d.append(f"ARC Normal {x0 - 12} {int(ya)} {x0 + 12} {int(yb)} {x0} {int(yb)} {x0} {int(ya)}" if sx < 0 else
                  f"ARC Normal {x0 - 12} {int(ya)} {x0 + 12} {int(yb)} {x0} {int(ya)} {x0} {int(yb)}")
    _d.append(f"LINE Normal {-64 if x0 < 0 else 64} {y0} {x0} {y0}")
    _d.append(f"LINE Normal {-64 if x0 < 0 else 64} {y1} {x0} {y1}")
_d += ["CIRCLE Normal -60 -76 -52 -68", "CIRCLE Normal 52 -12 60 -4", "CIRCLE Normal -60 84 -52 92",
       _t(-20, -56, "53", "Right", 0), _t(20, -56, "9", "Left", 0), _t(-20, 56, "12", "Right", 0)]
SIMBOLOS["T1_EE30"] = (_t1, _d, "T1_EE30_15_14_30_5_7", "Transformador flyback E-30/15/14 30/5/7 (modelo próprio)", (-64, -128), (-64, 120))

# L1 - choke de modo comum: pinos 1 2 3 4 (pontos em 1 e 3)
_l1 = [("1", -64, -32, "LEFT", "1"), ("2", 64, -32, "RIGHT", "2"), ("3", -64, 32, "LEFT", "3"), ("4", 64, 32, "RIGHT", "4")]
_d = ["LINE Normal -64 -32 -48 -32", "LINE Normal 48 -32 64 -32", "LINE Normal -64 32 -48 32", "LINE Normal 48 32 64 32",
      "LINE Normal -48 -4 48 -4", "LINE Normal -48 4 48 4", "CIRCLE Normal -52 -52 -44 -44", "CIRCLE Normal -52 12 -44 20"]
for y, s in ((-32, 1), (32, -1)):
    for k in range(4):
        xa = -48 + 24 * k
        _d.append(f"ARC Normal {xa} {y - 12} {xa + 24} {y + 12} {xa + 24} {y} {xa} {y}" if s > 0 else
                  f"ARC Normal {xa} {y - 12} {xa + 24} {y + 12} {xa} {y} {xa + 24} {y}")
SIMBOLOS["L1_CHOKE_CM"] = (_l1, _d, "CHOKE_CM_RN214", "Choke de modo comum 2 x 10 mH (modelo próprio)", (-48, -80), (-48, 64))

# BR1 - ponte GBU: ordem SPICE do modelo Vishay = AC1 (pino 2), AC2 (pino 3), + (pino 1), - (pino 4)
_br = [("AC1", -64, 0, "LEFT", "2~"), ("AC2", 64, 0, "RIGHT", "3~"), ("POS", 0, -64, "TOP", "1+"), ("NEG", 0, 64, "BOTTOM", "4-")]
_d = ["LINE Normal 0 -64 -64 0", "LINE Normal -64 0 0 64", "LINE Normal 0 64 64 0", "LINE Normal 64 0 0 -64",
      "LINE Normal -40 -8 -24 -24", "LINE Normal 24 -24 40 -8", "LINE Normal -40 8 -24 24", "LINE Normal 24 24 40 8",
      _t(-56, -16, "2~", "Right", 0), _t(56, -16, "3~", "Left", 0), _t(8, -56, "1+", "Left", 0), _t(8, 56, "4-", "Left", 0)]
SIMBOLOS["BR1_GBU"] = (_br, _d, "gbu4m", "Ponte retificadora GBU (modelo Vishay)", (72, -48), (72, 40))

# D1 - Schottky duplo catodo comum TO-220: A1 (pino 1), K (pino 2 / aba), A2 (pino 3)
_d1 = [("A1", -64, -32, "LEFT", "1"), ("K", 64, 0, "RIGHT", "2"), ("A2", -64, 32, "LEFT", "3")]
_d = ["LINE Normal -64 -32 -16 -32", "LINE Normal -64 32 -16 32", "LINE Normal 16 -32 32 -32", "LINE Normal 16 32 32 32",
      "LINE Normal 32 -32 32 32", "LINE Normal 32 0 64 0"]
for y in (-32, 32):
    _d += [f"LINE Normal -16 {y - 16} -16 {y + 16}", f"LINE Normal -16 {y - 16} 16 {y}", f"LINE Normal -16 {y + 16} 16 {y}",
           f"LINE Normal 16 {y - 16} 16 {y + 16}", f"LINE Normal 16 {y - 16} 22 {y - 16}", f"LINE Normal 16 {y + 16} 10 {y + 16}"]
SIMBOLOS["D1_TO220_DUPLO"] = (_d1, _d, "STPS20150CT", "Schottky duplo catodo comum (modelo ST)", (-16, -80), (-16, 56))

# U2 - TL431 TO-92: K (1), A (2), REF (3) = ordem do modelo TI (K A FDBK)
_u2 = [("K", 0, -64, "TOP", "1"), ("A", 0, 64, "BOTTOM", "2"), ("REF", -64, 0, "LEFT", "3")]
_d = ["LINE Normal 0 -64 0 -16", "LINE Normal 0 16 0 64", "LINE Normal -16 16 16 16", "LINE Normal -16 16 0 -16",
      "LINE Normal 16 16 0 -16", "LINE Normal -16 -16 16 -16", "LINE Normal -16 -16 -16 -8", "LINE Normal 16 -16 16 -24",
      "LINE Normal -64 0 -8 0", _t(4, -48, "K", "Left", 0), _t(4, 48, "A", "Left", 0), _t(-56, -12, "REF", "Left", 0)]
SIMBOLOS["TL431_TO92"] = (_u2, _d, "TL431", "TL431 (modelo TI)", (24, -16), (24, 16))

# U3 - LTV-817M: A (1), K (2), E (3), C (4)
_u3 = [("A", -64, -32, "LEFT", "1"), ("K", -64, 32, "LEFT", "2"), ("E", 64, 32, "RIGHT", "3"), ("C", 64, -32, "RIGHT", "4")]
_d = ["RECTANGLE Normal -48 -48 48 48", "LINE Normal -64 -32 -24 -32", "LINE Normal -64 32 -24 32", "LINE Normal -24 -32 -24 32",
      "LINE Normal -36 8 -12 8", "LINE Normal -36 -8 -12 -8", "LINE Normal -36 -8 -24 8", "LINE Normal -12 -8 -24 8",
      "LINE Normal 16 -20 16 20", "LINE Normal 16 -8 64 -32", "LINE Normal 16 8 64 32", "LINE Normal -4 -4 8 0", "LINE Normal -4 4 8 0",
      _t(-56, -40, "1", "Left", 0), _t(-56, 24, "2", "Left", 0), _t(56, 24, "3", "Right", 0), _t(56, -40, "4", "Right", 0)]
SIMBOLOS["LTV817"] = (_u3, _d, "LTV817M_A", "Optoacoplador LTV-817M (modelo PC817 do LTspice, CTR do rank A)", (-48, -80), (-48, 64))

# RV1 - varistor
_rv = [("1", 0, -48, "TOP", "1"), ("2", 0, 48, "BOTTOM", "2")]
_d = ["RECTANGLE Normal -10 -28 10 28", "LINE Normal 0 -48 0 -28", "LINE Normal 0 28 0 48", "LINE Normal -20 24 20 -24",
      "LINE Normal 20 -24 26 -24"]
SIMBOLOS["VARISTOR"] = (_rv, _d, "VAR_S14K275", "Varistor S14K275 (modelo próprio)", (24, -16), (24, 16))

for _nome, (_pins, *_r) in SIMBOLOS.items():
    GA.SYM[_nome] = ([(x, y) for _, x, y, _, _ in _pins], [PIN_DIR[j] for _, _, _, j, _ in _pins])
GA.SYM["polcap"] = GA.SYM["cap"]
GA.SYM["ind"] = GA.SYM["ind2"]
GA.TXT_H["polcap"] = GA.TXT_H["cap"]
GA.TXT_H["ind"] = GA.TXT_H["ind2"]

# ===================================================================================== circuito (= KiCad)
# nós com o nome da rede do KiCad; redes sem nome no KiCad recebem o nome dos pinos (J1_1, R3_2, T1_S2, D1_K...)
# PGND = nó 0 do LTspice.
C = {}
# Modelos do Q1 e do U1 (mesmos pinos; troca só o Value do símbolo). Ver LEIA-ME, "Modelos usados".
#   Q1: "STF13N65M2_AJ" (VDMOS ajustado ao datasheet ST, PADRÃO) ou "STF13N65M2_V2" (oficial ST)
#   U1: "UC3845_AJ" (comportamental, PADRÃO) ou "UC3845BN" (oficial TI UCC28C45 + adaptador de consumo)
# Os dois oficiais funcionam sozinhos (testes/), mas no circuito completo o LTspice 26.1.1 diverge ou trava
# (ST: em 2-12 ms, na oscilação do dreno em MCD; TI: passo de tempo travado logo no início) - ver COMPARACAO.md.
MODELO_Q1 = os.environ.get("ELP2_Q1", "STF13N65M2_AJ")
MODELO_U1 = os.environ.get("ELP2_U1", "UC3845_AJ")


def P(ref, nos, valor, sym, linha=None):
    C[ref] = dict(nos=nos, valor=valor, sym=sym, linha=linha)


# --- rede (bancada): fonte 220 V / 60 Hz com impedância da rede como Rser da própria fonte
P("VREDE", ["J1_1", "J1_2"], "SINE(0 {VPK} {FREDE} 0 0 {FASE})", "voltage", "Rser={RREDE}")
# --- entrada e proteções (KiCad)
P("F1", ["J1_1", "LF"], "0.08", "res")                                   # fusível T 2 A (resistência a frio)
P("RT1", ["J1_2", "NF"], "{RNTC}", "res")                                # NTC 10 ohm a frio / ~1,9 ohm aquecido
P("RV1", ["LF", "NF"], "VAR_S14K275", "VARISTOR")
P("CX1", ["LF", "NF"], "220n", "cap")
P("R1", ["LF", "R1_2"], "470k", "res")
P("R2", ["R1_2", "NF"], "470k", "res")
P("L1", ["LF", "ACL", "NF", "ACN"], "CHOKE_CM_RN214", "L1_CHOKE_CM")
P("CX2", ["ACL", "ACN"], "100n", "cap")
P("BR1", ["ACL", "ACN", "BULK", "0"], "gbu4m", "BR1_GBU")
P("C1", ["BULK", "0"], "150u", "polcap", "Rser=0.8")                     # Nichicon UCY 150 uF/400 V
P("CY1", ["BULK", "SGND"], "2.2n", "cap")                                # Y1 (a referência CC do SGND é a RISO do T1)
# --- partida do UC3845
P("R3", ["BULK", "R3_2"], "82k", "res")
P("R4", ["R3_2", "VCC"], "82k", "res")
# --- grampo RCD
P("C2", ["BULK", "D2_K"], "22n", "cap")
P("R5", ["BULK", "D2_K"], "18k", "res")
P("R6", ["BULK", "D2_K"], "18k", "res")
P("D2", ["DRAIN", "D2_K"], "UF4007", "diode")
# --- transformador, chave, gate, sensor
P("T1", ["BULK", "DRAIN", "0", "AUX", "SGND", "T1_S2"], "T1_EE30_15_14_30_5_7", "T1_EE30")
P("Q1", ["DRAIN", "GATE", "SW", "SW"], MODELO_Q1, "nmos")
P("R7", ["DRV", "GATE"], "10", "res")
P("D3", ["GATE", "DRV"], "1N4148", "diode")
P("R8", ["GATE", "SW"], "10k", "res")
P("R9", ["SW", "0"], "0.68", "res")
P("R10", ["SW", "0"], "0.68", "res")
P("R11", ["SW", "CS"], "1k", "res")
P("C3", ["CS", "0"], "100p", "cap")
# --- UC3845 e periféricos
P("U1", ["COMP", "0", "CS", "RC", "0", "DRV", "VCC", "VREF"], MODELO_U1, "UC3845BN_DIP8")
P("R12", ["VREF", "RC"], "6.04k", "res")
P("C4", ["RC", "0"], "2.2n", "cap")
P("C5", ["VCC", "0"], "220u", "polcap", "Rser=0.08")                    # Panasonic FR 220 uF/35 V
P("C6", ["VCC", "0"], "100n", "cap")
P("C7", ["VREF", "0"], "1u", "cap")
P("R14", ["VREF", "COMP"], "1.5k", "res")
P("C8", ["COMP", "0"], "3.3n", "cap")
P("D4", ["AUX", "D4_K"], "UF4004", "diode")
P("R13", ["D4_K", "VCC"], "47", "res")
# --- secundário
P("D1", ["T1_S2", "D1_K", "T1_S2"], "STPS20150CT", "D1_TO220_DUPLO")
P("R15", ["T1_S2", "C9_1"], "15", "res")
P("C9", ["C9_1", "D1_K"], "2.2n", "cap")
P("C10", ["D1_K", "SGND"], "1000u", "polcap", "Rser=0.019")             # Rubycon ZLH 1000 uF/25 V
P("C11", ["D1_K", "SGND"], "1000u", "polcap", "Rser=0.019")
P("C12", ["D1_K", "SGND"], "1000u", "polcap", "Rser=0.019")
P("L2", ["D1_K", "VO"], "3.3u", "ind", "Rser=0.027")                     # Bourns RLB0914-3R3ML (DCR máx.)
P("C13", ["VO", "SGND"], "470u", "polcap", "Rser=0.04")                 # Rubycon ZLH 470 uF/25 V
P("RCARGA", ["VO", "SGND"], "{RLOAD}", "res")                            # carga eletrônica/resistor de bancada em J2
# --- realimentação
P("R16", ["VO", "U2_REF"], "9.53k", "res")
P("R17", ["U2_REF", "SGND"], "2.49k", "res")
P("R18", ["U2_REF", "C14_2"], "21.5k", "res")
P("C14", ["C14_2", "KA"], "270n", "cap")
P("U2", ["KA", "SGND", "U2_REF"], "TL431", "TL431_TO92")
P("R19", ["VO", "LEDA"], "866", "res")
P("R20", ["LEDA", "KA"], "1k", "res")
P("U3", ["LEDA", "KA", "0", "COMP"], "LTV817M_A", "LTV817")

# mapeamento peça LTspice -> pinos do KiCad (para a conferência com 04_KiCad/netlist.net)
KICAD_PINOS = {
    "T1": ["1", "3", "4", "5", "6", "9"], "Q1": ["2", "1", "3"], "U1": [str(i) for i in range(1, 9)], "U2": ["1", "2", "3"],
    "U3": ["1", "2", "3", "4"], "L1": ["1", "2", "3", "4"], "BR1": ["2", "3", "1", "4"], "D1": ["1", "2", "3"],
    "D2": ["2", "1"], "D3": ["2", "1"], "D4": ["2", "1"],
}
SO_SIM = {"VREDE", "RCARGA"}                     # peças de bancada (não estão na placa)

# ===================================================================================== desenho


def desenha():
    elem = {r: (d["nos"], d["valor"]) for r, d in C.items()}
    e = GA.Esquema(elem)
    W, F = e.W, e.F

    def S(ref, at, orient="baixo", **kw):
        d = C[ref]
        return e.S(ref, d["sym"], at, orient=orient, valor=d["valor"], linha=d["linha"],
                   prefixo="X" if d["sym"] in ("nmos",) else None, **kw)

    # ===== 1) entrada: J1, F1, RT1, RV1, CX1, R1/R2, L1, CX2
    a, b = S("VREDE", (0, 112))
    W(a, (0, 0), (64, 0)); W(b, (0, 320), (64, 320))
    F((0, 0), "J1_1"); F((0, 320), "J1_2")
    S("F1", (64, 0), "dir"); W((144, 0), (576, 0))
    S("RT1", (64, 320), "dir"); W((144, 320), (576, 320))
    F((192, 0), "LF"); F((192, 320), "NF")
    S("RV1", (256, 112)); W((256, 0), (256, 112)); W((256, 208), (256, 320))
    S("CX1", (352, 128)); W((352, 0), (352, 128)); W((352, 192), (352, 320))
    S("R1", (464, 32)); S("R2", (464, 224))
    W((464, 0), (464, 32)); W((464, 112), (464, 224)); W((464, 304), (464, 320)); F((464, 160), "R1_2")
    S("L1", (576, 128)); W((576, 0), (576, 128)); W((576, 192), (576, 320))
    S("CX2", (800, 128)); W((704, 128), (800, 128)); W((704, 192), (800, 192))
    F((752, 128), "ACL"); F((752, 192), "ACN")
    # ===== 2) ponte + C1 (bulk) + CY1
    S("BR1", (896, 128)); W((800, 128), (896, 128))
    S("C1", (1104, 96))
    # ===== 3) grampo RCD, primário, chave, gate, sensor
    S("C2", (1280, 96)); S("R5", (1360, 96)); S("R6", (1440, 96))
    W((1280, 96), (1280, 64), (1440, 64)); W((1360, 64), (1360, 96)); W((1440, 64), (1440, 96))
    W((1280, 160), (1280, 192), (1440, 192)); W((1360, 176), (1360, 192)); W((1440, 176), (1440, 192))
    F((1280, 64), "BULK"); F((1440, 192), "D2_K")
    S("D2", (1552, 224), "cima")
    S("T1", (1760, 80))
    S("Q1", (1760, 400)); W((1760, 496), (1760, 560))
    S("R7", (1504, 480), "dir"); W((1584, 480), (1712, 480))
    S("D3", (1632, 416), "esq"); W((1632, 416), (1632, 480)); W((1568, 416), (1488, 416), (1488, 480), (1504, 480))
    F((1488, 480), "DRV"); F((1712, 480), "GATE")
    S("R8", (1680, 480))
    W((1680, 560), (1872, 560))
    S("R9", (1792, 560)); S("R10", (1840, 560))
    F((1760, 560), "SW")
    S("R11", (1872, 560), "dir"); W((1952, 560), (2000, 560))
    S("C3", (2000, 560)); F((2000, 560), "CS")
    S("CY1", (2032, 192))
    e.off = (0, 0)
    # ===== 4) secundário: D1 + RC, C10-C12, L2, C13, J2 (carga)
    S("D1", (2208, 48)); W((2208, 48), (2208, 112)); W((1952, 80), (2208, 80)); F((2080, 80), "T1_S2")
    S("R15", (2112, -32), "dir"); S("C9", (2224, -32), "dir")
    W((2112, -32), (2112, 80)); W((2192, -32), (2224, -32)); F((2208, -32), "C9_1")
    W((2288, -32), (2368, -32), (2368, 80)); W((2336, 80), (2672, 80)); F((2400, 80), "D1_K")
    S("C10", (2432, 80)); S("C11", (2512, 80)); S("C12", (2592, 80))
    S("L2", (2672, 80), "dir"); W((2752, 80), (3488, 80))
    S("C13", (2800, 80)); S("RCARGA", (2896, 80))
    F((2992, 80), "VO")
    # ===== 5) realimentação: divisor, TL431, compensador, LED do opto
    S("R16", (3104, 80)); W((3104, 160), (3104, 208)); S("R17", (3104, 208))
    F((3104, 176), "U2_REF")
    S("U2", (3264, 144)); W((3200, 208), (3104, 208))
    S("R18", (3120, 0), "dir"); S("C14", (3232, 0), "dir"); W((3200, 0), (3232, 0)); F((3216, 0), "C14_2")
    S("R19", (3488, 80)); S("R20", (3488, 208)); W((3488, 144), (3488, 208)); F((3488, 176), "LEDA")
    # ===== 6) optoacoplador
    S("U3", (3616, 176)); W((3488, 176), (3616, 176))
    # ===== 7) alimentação do CI: partida (R3, R4) + auxiliar (D4, R13) + C5, C6
    y = 896
    S("R3", (64, y), "dir"); S("R4", (176, y), "dir"); W((144, y), (176, y)); F((160, y), "R3_2")
    W((256, y), (640, y)); F((640, y), "VCC")
    S("C5", (384, y)); S("C6", (480, y))
    S("D4", (64, y + 128), "dir"); S("R13", (176, y + 128), "dir")
    W((128, y + 128), (176, y + 128)); F((144, y + 128), "D4_K")
    W((256, y + 128), (288, y + 128), (288, y))
    # ===== 8) UC3845 + RT/CT, VREF, COMP
    S("U1", (976, 960))
    S("R12", (1360, 912)); S("C4", (1360, 1024)); W((1360, 992), (1360, 1024)); F((1360, 992), "RC")
    S("C7", (1472, 912)); S("R14", (1568, 912)); S("C8", (1664, 992))
    W((1360, 912), (1568, 912)); F((1520, 912), "VREF")
    W((1568, 992), (1664, 992)); F((1616, 992), "COMP")
    e.rotula()
    return e


TPS = [("TP1", "BULK"), ("TP2", "DRAIN"), ("TP3", "SW"), ("TP4", "GATE"), ("TP5", "VCC"), ("TP6", "VREF"),
       ("TP7", "COMP"), ("TP8", "CS"), ("TP9", "0"), ("TP10", "VO"), ("TP11", "SGND")]


def textos(e, caso, diret):
    T, R, D = e.T, e.R, e.D
    T((0, -400), f"Fonte flyback 12 V / 3 A com UC3845BN (rev. B1) - esquemático \"como o real\", modelos dos fabricantes - caso {caso['nome']}", 4)
    T((0, -336), "Gerado por 03_Simulacao/ltspice_real/gera_asc_real.py a partir do mesmo circuito do KiCad (04_KiCad/netlist.net). "
      "Não editar à mão: rode o script de novo.", 2)
    T((0, -296), "Referências e valores iguais aos da placa. Ligações por fio e por rótulo com o nome da rede da placa "
      "(BULK, DRAIN, SW, GATE, VCC, VREF, COMP, CS, VO, SGND; PGND = terra 0).", 2)
    T((0, -256), "Modelos: modelos_oficiais/ (ST, TI, Vishay) e biblioteca do LTspice (1N4148, PC817); "
      "modelos_proprios/ (T1, L1, RV1, U3, adaptador do U1). Ver LEIA-ME.md.", 2)
    blocos = [
        ((-64, -160), (848, 416), "1) Rede (bancada), J1, F1, RT1, RV1, CX1, R1/R2, L1, CX2"),
        ((864, -160), (1184, 416), "2) BR1 + C1 (bulk)"),
        ((1200, -160), (2112, 688), "3) Grampo RCD, T1, Q1, gate e sensor de corrente"),
        ((2128, -160), (3024, 416), "4) Secundário: D1 + RC, C10-C13, L2, J2 (carga)"),
        ((3040, -160), (3552, 416), "5) Realimentação: R16-R20, U2"),
        ((3568, -160), (3872, 416), "6) U3 (opto)"),
        ((-64, 768), (720, 1216), "7) Alimentação do CI: R3/R4, D4, R13, C5, C6"),
        ((736, 768), (1760, 1216), "8) U1 UC3845BN, RT/CT, VREF, COMP"),
    ]
    for a, b, t in blocos:
        R(a, b)
        T((a[0] + 16, a[1] + 32), t, 2)
    T((0, 448), "J1 (entrada CA): pino 1 = J1_1 (fase), pino 2 = J1_2 (neutro). VREDE = rede de bancada (com Rser = impedância da rede).", 2)
    T((2144, 448), "J2 (saída 12 V): pino 1 = VO, pino 2 = SGND. RCARGA = carga de bancada {RLOAD} (4 ohm = 3 A).", 2)
    # pontos de teste: tabela + marca junto de um rótulo de cada rede
    T((1792, 768), "Pontos de teste (como na placa):", 3)
    for i, (tp, net) in enumerate(TPS):
        T((1792, 816 + 32 * i), f"{tp} = {net if net != '0' else 'PGND (terra 0 do LTspice)'}", 2)
    usados = set()
    for tp, net in TPS:
        for x, y, n in e.flags:
            if n.lower() == net.lower() and (x, y) not in usados and n != "0":
                usados.add((x, y))
                T((x + 8, y - 40), tp, 1)
                break
    # diretivas
    y = 1312
    T((0, y), "Diretivas (modelos, parâmetros do caso, condições iniciais, análise, medições):", 3)
    yy = y + 48
    for d in diret:
        D((0, yy), d)
        yy += 32 * (d.count("\\n") + 1) + 16


# ===================================================================================== casos
LIBS = [".lib modelos_oficiais/st_stf13n65m2/STF13N65M2_V2.LIB",
        ".lib modelos_oficiais/st_stps20150ct/ST_POWER_SCHOTTKY_V10.LIB",
        ".lib modelos_proprios/tl431_ltspice.lib",
        ".lib modelos_oficiais/vishay_gbu4m/gbu4m.txt",
        ".include modelos_oficiais/vishay_uf4007/uf4007.txt",
        ".lib modelos_proprios/ucc28c45_ltspice.lib",
        ".lib modelos_proprios/proprios.lib",
        ".lib PC817.sub",
        ".lib standard.dio"]

FS = 64.7e3


# Condições iniciais dos casos de regime (para começar perto do regime e simular pouco):
#   V(bulk) em t = 0 (fase 0 da rede): Vmax - 0,6 (Vmax - Vmin), com Vmin/Vmax de 02_Calculos/resultados/entrada.json;
#   tensão do grampo (sqrt(Psnub x 9 k)) da simulação ajustada rev. B1 (03_Simulacao/runs/medidas.json, 23/11/2026);
#   VCC, COMP, KA e LEDA (contra o SGND) do fim de uma primeira rodada deste esquemático. O KA importa: ele fixa a
#   tensão inicial do C14 (integrador do compensador, R18·C14 = 5,8 ms); errado, a saída leva ~20 ms para acomodar.
IC0 = {  # nome: (V(bulk), V(grampo) acima do bulk, V(vcc), V(comp), V(ka), V(leda))  (rodada de 28/11, R19 866 Ω, opto rank A)
    "220V_100pct": (303.2, 109, 15.9, 3.22, 8.31, 9.35), "90V_100pct": (111.1, 117, 15.9, 3.38, 8.39, 9.42),
    "264V_100pct": (366.0, 107, 15.9, 3.17, 8.29, 9.32), "264V_5pct": (370.5, 73, 12.3, 1.68, 7.58, 8.62)}


def caso(nome, vac, fl, carga, tstop, meas_from, partida=False, handoff=None, fase=0.0, rntc=1.9):
    rload = 12.0 ** 2 / (36.0 * carga)
    vpk = vac * math.sqrt(2)
    d = []
    d += LIBS
    d.append(f".param VAC={vac} FREDE={fl} VPK={{VAC*sqrt(2)}} RLOAD={rload:.4g} RNTC={rntc} RREDE=0.3 FASE={fase:.2f}")
    if partida:
        d.append(f".ic V(bulk)={handoff:.4f} V(d2_k)={handoff:.4f} V(vcc)=8.45 V(rc)=1.5 V(vo)=0 V(d1_k)=0 V(sgnd)=0")
    else:
        vb, vg, vcc, vcomp, vka, vleda = IC0[nome]
        d.append(f".ic V(bulk)={vb} V(d2_k)={vb + vg:.1f} V(vo)=12.04 V(d1_k)=12.06 V(vcc)={vcc} V(vref)=5 "
                 f"V(rc)=1.5 V(comp)={vcomp} V(sgnd)=0 V(u2_ref)=2.4956 V(c14_2)=2.4956 V(ka)={vka} V(leda)={vleda}")
    # .ic: ponto de partida perto do regime; V(rc) = 1,5 V fixa o oscilador do UC3845 no ponto de operação inicial
    # (sem isso o oscilador não tem solução CC e o LTspice não acha o ponto de operação). Sem "uic": o modelo da ST
    # calcula as capacitâncias por derivada e precisa partir de um ponto de operação coerente.
    # tempo curto (acomodação de 5-10 ms + 1 ciclo da rede medido) e compressão padrão do .raw. Passo máximo 100 ns.
    # reltol = 0,003: com 0,005 (20 % mais rápido) o modelo da ST divergiu numa oscilação do dreno em MCD (teste de 23/11).
    d.append(f".tran 0 {tstop:.6g} 0 100n")
    d.append(".options reltol=0.003 method=gear")      # abstol/vntol/gmin/itl4 alterados faziam o modelo ST divergir
    d.append(".save V(j1_1) V(j1_2) V(bulk) V(drain) V(sw) V(gate) V(drv) V(cs) V(vcc) V(vref) V(comp) V(rc) V(aux) "
             "V(d2_k) V(t1_s2) V(d1_k) V(vo) V(sgnd) V(ka) V(u2_ref) V(leda) I(VREDE) I(RCARGA) I(C1) I(R5) I(R6) I(D2) I(L2) "
             "Ix(*)")       # Ix(*) = correntes nos pinos dos subcircuitos (T1, Q1, D1, U1...); Ix(T1:P1) sozinho não é aceito
    t0, t1 = meas_from, tstop
    w = f"FROM {t0:.6g} TO {t1:.6g}"
    m = [f"Vo_avg AVG V(vo,sgnd) {w}", f"Vo_pp PP V(vo,sgnd) FROM {t1 - 20 / FS * 4:.6g} TO {t1:.6g}",
         f"Ripple_total PP V(vo,sgnd) {w}", f"Vo_min MIN V(vo,sgnd) {w}", f"Vo_max MAX V(vo,sgnd) {w}",
         f"Vbulk_min MIN V(bulk) {w}", f"Vbulk_max MAX V(bulk) {w}",
         f"Ip_pk MAX Ix(T1:P1) {w}", f"Ip_rms RMS Ix(T1:P1) {w}",
         f"Is_pk MAX -Ix(D1:2) {w}", f"Is_rms RMS Ix(D1:2) {w}", f"Is_avg AVG -Ix(D1:2) {w}",
         f"Vds_max MAX V(drain,sw) {w}", f"Vd_min MIN V(t1_s2,d1_k) {w}",
         f"Vcc_avg AVG V(vcc) {w}", f"Vcc_min MIN V(vcc) {w}", f"Vcc_max MAX V(vcc) {w}", f"Vcomp_avg AVG V(comp) {w}",
         f"Vgs_max MAX V(gate,sw) {w}", f"Vcs_max MAX V(cs) {w}",
         f"Iin_rms RMS I(VREDE) {w}", f"Pin AVG -V(j1_1,j1_2)*I(VREDE) {w}", f"Po AVG V(vo,sgnd)*I(RCARGA) {w}",
         f"Pmos AVG V(drain,sw)*Ix(Q1:drain) {w}", f"Pdiode AVG -V(t1_s2,d1_k)*Ix(D1:2) {w}",
         f"Psnub AVG V(bulk,d2_k)*(I(R5)+I(R6)) {w}",
         f"Tsw10 TRIG V(gate,sw) VAL=5 TD={t1 - 40 / FS:.6g} RISE=1 TARG V(gate,sw) VAL=5 TD={t1 - 40 / FS:.6g} RISE=11",
         "fsw PARAM 10/Tsw10", "Eff PARAM Po/Pin"]
    if partida:
        m += ["t_vo11 FIND time WHEN V(vo,sgnd)=11.4 RISE=1", f"Vo_pico MAX V(vo,sgnd) FROM 0 TO {t1:.6g}",
              f"Vds_partida MAX V(drain,sw) FROM 0 TO {t1:.6g}", f"Ip_partida MAX Ix(T1:P1) FROM 0 TO {t1:.6g}",
              f"Vcc_min_partida MIN V(vcc) FROM 0 TO {t1:.6g}"]
    d += [".meas TRAN " + x for x in m]
    return dict(nome=nome, diret=d, partida=partida, vac=vac, fl=fl, carga=carga, tstop=tstop)


def casos():
    # condições do início da partida: as mesmas do caso partida_90V da simulação ajustada (pré-carga do bulk até o UVLO)
    import json
    med = json.loads((HERE.parent / "runs" / "medidas.json").read_text(encoding="utf-8"))
    p90 = med.get("partida_90V", {})
    fase = (360 * 50 * p90.get("t_uv", 7.3389)) % 360
    return [
        caso("220V_100pct", 220, 60, 1.0, 5e-3 + 1 / 60, 5e-3),
        caso("90V_100pct", 90, 50, 1.0, 5e-3 + 1 / 50, 5e-3),
        caso("264V_100pct", 264, 60, 1.0, 5e-3 + 1 / 60, 5e-3),
        caso("264V_5pct", 264, 60, 0.05, 10e-3 + 1 / 60, 10e-3),
        caso("partida_90V", 90, 50, 1.0, 25e-3, 20e-3, partida=True, handoff=p90.get("b_uv", 125.73), fase=fase, rntc=10),
    ]


# ===================================================================================== gravação
def grava_simbolos():
    for nome, (pins, desenho, valor, desc, w0, w3) in SIMBOLOS.items():
        (HERE / f"{nome}.asy").write_bytes(_asy(pins, desenho, valor, desc, w0, w3).encode("cp1252"))


def gera_caso(cs):
    e = desenha()
    if cs["partida"] and MODELO_U1 == "UC3845BN":
        e.L = [l.replace("SYMATTR Value UC3845BN", "SYMATTR Value UC3845BN_ST") for l in e.L]
    textos(e, cs, cs["diret"])
    erros = e.confere()
    if erros:
        raise SystemExit("ERROS de conectividade no desenho:\n  " + "\n  ".join(erros))
    dest = HERE / f"flyback_real_{cs['nome']}.asc"
    dest.write_bytes(e.texto(4000, 3200).encode("cp1252"))
    print("gerado", dest.name)
    return dest


# ===================================================================================== conferência
def le_kicad():
    t = KICAD_NET.read_text(encoding="utf-8")
    nets = t[t.find("(nets"):]
    pino = {}
    for m in re.finditer(r'\(net\s+\(code "\d+"\)\s+\(name "([^"]*)"\)(.*?)\n\t\t\)', nets, re.S):
        for r, p in re.findall(r'\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)', m.group(2)):
            pino[(r, p)] = m.group(1)
    vals = dict(re.findall(r'\(comp\s+\(ref "([^"]+)"\)\s+\(value "([^"]*)"\)', t))
    return pino, vals


def copia_para_execucao(destino=RUNS):
    """copia .asc/.asy e as pastas de modelos para a pasta de execução (fora do repositório)"""
    destino.mkdir(parents=True, exist_ok=True)
    for p in list(HERE.glob("*.asc")) + list(HERE.glob("*.asy")):
        shutil.copy2(p, destino / p.name)
    for d in ("modelos_oficiais", "modelos_proprios"):
        for f in (HERE / d).rglob("*"):
            if f.is_file() and f.suffix.lower() not in (".zip", ".olb"):
                g = destino / f.relative_to(HERE)
                g.parent.mkdir(parents=True, exist_ok=True)
                if g.exists():
                    g.chmod(0o666)
                shutil.copyfile(f, g)
    return destino


def verifica(asc):
    """netlista o .asc no LTspice e confere: (1) mesmas ligações que o modelo C; (2) C igual ao KiCad"""
    pino, vals = le_kicad()
    dif = []
    # (2) C x KiCad: cada pino de cada peça na mesma rede (rede KiCad <-> nó LTspice, mapeamento 1:1)
    mapa = {}
    for ref, d in C.items():
        if ref in SO_SIM:
            continue
        nos = d["nos"][:3] if ref == "Q1" else d["nos"]
        pins = KICAD_PINOS.get(ref, ["1", "2"])
        if ref not in vals:
            dif.append(f"{ref}: não existe no KiCad")
            continue
        if ref not in KICAD_PINOS and not d["sym"].startswith("pol"):
            # bipolo sem polaridade: a ordem dos pinos não importa; usa a ordem que bate com o KiCad
            k1, k2 = pino.get((ref, "1")), pino.get((ref, "2"))
            if mapa.get(k1) == nos[1].lower() or mapa.get(k2) == nos[0].lower():
                pins = ["2", "1"]
        for p, n in zip(pins, nos):
            k = pino.get((ref, p))
            if k is None:
                dif.append(f"{ref}.{p}: pino não encontrado no KiCad")
                continue
            if mapa.setdefault(k, n.lower()) != n.lower():
                dif.append(f"{ref}.{p}: rede KiCad {k} -> nó {n}, mas já mapeada para {mapa[k]}")
    if len(set(mapa.values())) != len(mapa):
        dif.append("duas redes do KiCad caíram no mesmo nó do LTspice")
    faltam = sorted({r for r, _ in pino} - set(C) - {"J1", "J2"} - {r for r in vals if r.startswith(("TP", "H", "HS"))})
    if faltam:
        dif.append(f"peças do KiCad sem símbolo no LTspice: {faltam}")
    # (1) netlist do LTspice
    w = copia_para_execucao(RUNS / "verifica")
    a = w / asc.name
    a.with_suffix(".net").unlink(missing_ok=True)
    subprocess.run([str(EXE), "-netlist", str(a)], check=True)
    txt = a.with_suffix(".net").read_bytes().decode("utf-8", errors="replace").replace("\r", "")
    gen = {}
    for ln in txt.splitlines():
        s = ln.strip()
        if not s or s[0] in "*.+":
            continue
        tok = s.split()
        gen[tok[0].split("§")[-1].upper()] = tok[1:]
    for ref, d in C.items():
        nos = d["nos"][:3] if ref == "Q1" else d["nos"]
        g = gen.get(ref.upper()) or gen.get(ref.upper()[1:])
        if g is None:
            dif.append(f"{ref}: ausente no netlist do .asc")
            continue
        if [x.lower() for x in g[:len(nos)]] != [x.lower() for x in nos]:
            dif.append(f"{ref}: nós no .asc {g[:len(nos)]} != {nos}")
    print(f"{asc.name}: {len(C)} peças conferidas (LTspice x modelo x KiCad); diferenças: {len(dif)}")
    for x in dif:
        print("   ", x)
    return not dif


if __name__ == "__main__":
    grava_simbolos()
    lista = [gera_caso(c) for c in casos()]
    if "--verifica" in sys.argv:
        ok = all(verifica(a) for a in lista[:1]) and all(verifica(a) for a in lista[-1:])
        sys.exit(0 if ok else 1)
