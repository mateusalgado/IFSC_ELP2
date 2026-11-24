"""Gera o esquemático DESENHADO do LTspice (.asc) do caso de regime a partir do netlist de gera_netlist.py.

Fonte única dos valores: netlists/<caso>.net (gerado por gera_netlist.py com os resultados de 02_Calculos).
Este script só posiciona os símbolos, fios e rótulos; nós, valores, modelos e diretivas são copiados do .net,
portanto o .asc é sempre o MESMO circuito do netlist. Não editar o .asc à mão: rode de novo este script.

Uso:
    python gera_asc.py                         -> ltspice/flyback_regime_220V_100pct.asc
    python gera_asc.py regime_220V_100pct --verifica
        --verifica: roda "LTspice -netlist" no .asc (numa pasta fora do repositório) e compara, elemento a
        elemento, com o netlist original (nós na mesma ordem, mesmos valores) e as diretivas.
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
NET = HERE / "netlists"
OUT = HERE / "ltspice"
EXE = Path(os.getenv("LOCALAPPDATA", "")) / "Programs/ADI/LTspice/LTspice.exe"
TMP = Path.home() / "ELP2_sim_runs" / "REV_B1_asc"
TR = __import__("json").loads((HERE.parent / "02_Calculos" / "resultados" / "trafo.json").read_text(encoding="utf-8"))

# ---------------------------------------------------------------- leitura do netlist
N_NOS = {"A": 8, "M": 4}


def le_net(path):
    elem, diret = {}, []
    for ln in path.read_text(encoding="utf-8").splitlines():
        s = ln.strip()
        if not s or s.startswith("*"):
            continue
        if s.startswith("."):
            if s.lower() != ".end":
                diret.append(s)
            continue
        tok = s.split()
        nome = tok[0]
        if nome[0].upper() == "K":
            diret.append(s)
            continue
        nn = N_NOS.get(nome[0].upper(), 2)
        elem[nome] = (tok[1:1 + nn], " ".join(tok[1 + nn:]))
    return elem, diret


# ---------------------------------------------------------------- símbolos (pinos em R0, ordem SPICE)
# direção "para fora" de cada pino em R0 (para o toco de fio + rótulo)
SYM = {
    "res": ([(16, 16), (16, 96)], [(0, -1), (0, 1)]),
    "ind2": ([(16, 16), (16, 96)], [(0, -1), (0, 1)]),
    "cap": ([(16, 0), (16, 64)], [(0, -1), (0, 1)]),
    "diode": ([(16, 0), (16, 64)], [(0, -1), (0, 1)]),
    "schottky": ([(16, 0), (16, 64)], [(0, -1), (0, 1)]),
    "zener": ([(16, 0), (16, 64)], [(0, -1), (0, 1)]),
    "LED": ([(16, 0), (16, 64)], [(0, -1), (0, 1)]),
    "voltage": ([(0, 16), (0, 96)], [(0, -1), (0, 1)]),
    "bv": ([(0, 16), (0, 96)], [(0, -1), (0, 1)]),
    "bi": ([(0, 0), (0, 80)], [(0, -1), (0, 1)]),
    # D G S (o 4o nó do netlist, corpo = fonte, é acrescentado pelo próprio LTspice)
    "nmos": ([(48, 0), (0, 80), (48, 96)], [(0, -1), (-1, 0), (0, 1)]),
    # dispositivos A: ordem 1..8; None = nó 0 colocado pelo LTspice (pinos 2..5 inexistentes no símbolo)
    "Digital\\schmitt": ([(0, 64), None, None, None, None, (64, 80), (64, 48), (0, 96)],
                         [(-1, 0), None, None, None, None, (1, 0), (1, 0), (-1, 0)]),
    "Digital\\srflop": ([(-48, 48), (-48, 96), None, None, None, (64, 96), (48, 48), (-48, 128)],
                        [(-1, 0), (-1, 0), None, None, None, (1, 0), (1, 0), (-1, 0)]),
}
DOIS_LARGO = {"res", "ind2"}          # textos de símbolos deitados
TXT_H = {  # (R270, R90) -> janelas 0 (nome) e 3 (valor) com texto horizontal
    "res": (["WINDOW 0 32 56 VTop 2", "WINDOW 3 0 56 VBottom 2"], ["WINDOW 0 0 56 VBottom 2", "WINDOW 3 32 56 VTop 2"]),
    "ind2": (["WINDOW 0 32 56 VTop 2", "WINDOW 3 4 56 VBottom 2"], ["WINDOW 0 0 56 VBottom 2", "WINDOW 3 32 56 VTop 2"]),
    "cap": (["WINDOW 0 32 32 VTop 2", "WINDOW 3 0 32 VBottom 2"], ["WINDOW 0 0 32 VBottom 2", "WINDOW 3 32 32 VTop 2"]),
}
for _d in ("diode", "schottky", "zener", "LED"):
    TXT_H[_d] = TXT_H["cap"]


def tr(rot, p):
    x, y = p
    return {"R0": (x, y), "R90": (-y, x), "R180": (-x, -y), "R270": (y, -x),
            "M0": (-x, y), "M180": (x, -y)}[rot]


ORIENT = {"baixo": "R0", "cima": "M180", "dir": "R270", "esq": "R90"}


class Esquema:
    def __init__(self, elem):
        self.elem = elem
        self.L = []           # linhas do .asc (símbolos / textos)
        self.wires = []       # (x1, y1, x2, y2)
        self.flags = []       # (x, y, nome)
        self.pins = []        # (x, y, nó, elemento, dir_fora)
        self.usados = set()
        self.off = (0, 0)     # deslocamento aplicado a S/W/F (para mover blocos inteiros)

    # -- desenho básico
    def W(self, *pts):
        pts = [(x + self.off[0], y + self.off[1]) for x, y in pts]
        for a, b in zip(pts, pts[1:]):
            assert a[0] == b[0] or a[1] == b[1], (a, b)
            self.wires.append((*a, *b))

    def F(self, p, nome):
        self.flags.append((p[0] + self.off[0], p[1] + self.off[1], nome))

    def T(self, p, txt, tam=2, just="Left"):
        self.L.append(f"TEXT {p[0]} {p[1]} {just} {tam} ;{txt}")

    def D(self, p, txt, tam=2):
        self.L.append(f"TEXT {p[0]} {p[1]} Left {tam} !{txt}")

    def R(self, a, b, estilo=2):
        self.L.append(f"RECTANGLE Normal {a[0]} {a[1]} {b[0]} {b[1]} {estilo}")

    # -- símbolos
    def S(self, nome, sym, ref, ancora=0, orient="baixo", rot=None, janelas=(), valor=None, linha=None, prefixo=None):
        """posiciona o símbolo 'sym' do elemento 'nome' com o pino 'ancora' no ponto 'ref'"""
        nos, resto = self.elem[nome]
        pins, dirs = SYM[sym]
        rot = rot or ORIENT[orient]
        px, py = tr(rot, pins[ancora])
        ox, oy = ref[0] + self.off[0] - px, ref[1] + self.off[1] - py
        self.L.append(f"SYMBOL {sym} {ox} {oy} {rot}")
        jan = list(janelas)
        if not jan and sym in TXT_H and rot in ("R270", "R90"):
            jan = TXT_H[sym][0 if rot == "R270" else 1]
        self.L += jan
        self.L.append(f"SYMATTR InstName {nome}")
        if prefixo:
            self.L.append(f"SYMATTR Prefix {prefixo}")
        if sym.startswith("Digital"):
            m = resto.split(None, 1)
            if len(m) > 1:
                self.L.append(f"SYMATTR SpiceLine {m[1]}")
        else:
            self.L.append(f"SYMATTR Value {valor if valor is not None else resto}")
        if linha:
            self.L.append(f"SYMATTR SpiceLine {linha}")
        out = []
        for i, (p, d) in enumerate(zip(pins, dirs)):
            if p is None:
                assert nos[i] == "0", (nome, i, nos[i])
                out.append(None)
                continue
            q = tr(rot, p)
            q = (ox + q[0], oy + q[1])
            dd = tr(rot, d)
            self.pins.append((q[0], q[1], nos[i], nome, dd))
            out.append(q)
        if sym == "nmos":
            assert nos[3] == nos[2], "VDMOS: corpo deve ser a fonte"
        self.usados.add(nome)
        return out

    # -- rótulos automáticos nos pinos que não têm fio
    def rotula(self):
        pontos = {(w[0], w[1]) for w in self.wires} | {(w[2], w[3]) for w in self.wires}
        pontos |= {(f[0], f[1]) for f in self.flags}
        cont = {}
        for x, y, *_ in self.pins:
            cont[(x, y)] = cont.get((x, y), 0) + 1
        for x, y, no, nome, (dx, dy) in self.pins:
            if (x, y) in pontos or cont[(x, y)] > 1 or self._no_fio(x, y):
                continue
            if no == "0" and (dx, dy) == (0, 1):
                self.F((x, y), "0")
                continue
            k = 16 if no == "0" else 32
            e = (x + dx * k, y + dy * k)
            self.W((x, y), e)
            self.F(e, no)

    def _no_fio(self, x, y):
        for x1, y1, x2, y2 in self.wires:
            if (x1 == x2 == x and min(y1, y2) < y < max(y1, y2)) or (y1 == y2 == y and min(x1, x2) < x < max(x1, x2)):
                return True
        return False

    # -- conferência da conectividade desenhada (antes do LTspice)
    def confere(self):
        pts = set()
        for w in self.wires:
            pts |= {(w[0], w[1]), (w[2], w[3])}
        pts |= {(f[0], f[1]) for f in self.flags} | {(p[0], p[1]) for p in self.pins}
        pai = {p: p for p in pts}

        def raiz(p):
            while pai[p] != p:
                pai[p] = pai[pai[p]]
                p = pai[p]
            return p

        def une(a, b):
            pai[raiz(a)] = raiz(b)

        for x1, y1, x2, y2 in self.wires:
            une((x1, y1), (x2, y2))
            for p in pts:
                if (x1 == x2 == p[0] and min(y1, y2) < p[1] < max(y1, y2)) or (y1 == y2 == p[1] and min(x1, x2) < p[0] < max(x1, x2)):
                    une(p, (x1, y1))
        grupos = {}
        for x, y, no, nome, _ in self.pins:
            grupos.setdefault(raiz((x, y)), set()).add(("pino", no.lower(), nome))
        for x, y, f in self.flags:
            grupos.setdefault(raiz((x, y)), set()).add(("flag", f.lower(), ""))
        erros = []
        for g in grupos.values():
            nos = {n for _, n, _ in g}
            if len(nos) > 1:
                erros.append(f"curto entre nós {sorted(nos)}: {sorted(g)}")
            if not any(t == "flag" for t, _, _ in g) and any(t == "pino" for t, _, _ in g):
                n = next(iter(nos))
                if sum(1 for t, *_ in g if t == "pino") > 0:
                    erros.append(f"grupo sem rótulo (nó {n}): {sorted(g)}")
        falta = set(self.elem) - self.usados
        if falta:
            erros.append(f"elementos não desenhados: {sorted(falta)}")
        return erros

    def fios_divididos(self):
        pts = {(w[0], w[1]) for w in self.wires} | {(w[2], w[3]) for w in self.wires}
        pts |= {(f[0], f[1]) for f in self.flags} | {(p[0], p[1]) for p in self.pins}
        out = []
        for x1, y1, x2, y2 in self.wires:
            meio = sorted(p for p in pts if (x1 == x2 == p[0] and min(y1, y2) < p[1] < max(y1, y2))
                          or (y1 == y2 == p[1] and min(x1, x2) < p[0] < max(x1, x2)))
            seq = [(x1, y1)] + (meio if (x1, y1) < (x2, y2) else meio[::-1]) + [(x2, y2)]
            out += [(*a, *b) for a, b in zip(seq, seq[1:])]
        return out

    def texto(self, largura, altura):
        lin = ["Version 4", f"SHEET 1 {largura} {altura}"]
        lin += [f"WIRE {a} {b} {c} {d}" for a, b, c, d in self.fios_divididos()]
        lin += [f"FLAG {x} {y} {n}" for x, y, n in self.flags]
        lin += self.L
        return "\r\n".join(lin) + "\r\n"


# ---------------------------------------------------------------- desenho
def desenha(elem, diret, caso):
    e = Esquema(elem)
    W, F, S, T = e.W, e.F, e.S, e.T

    # ===== 1) entrada: rede, NTC, filtro EMI (modo diferencial) =====
    a, b = S("V_ac", "voltage", (0, 112))
    W(a, (0, 0), (64, 0)); W(b, (0, 320))
    a, b = S("R_ntc", "res", (64, 0), orient="dir")
    W(b, (160, 0), (256, 0))
    S("C_x1", "cap", (224, 128))
    W((224, 0), (224, 128)); W((224, 192), (224, 320))
    a, b = S("L_dm", "ind2", (256, 0), orient="dir")
    W(b, (448, 0), (448, 160), (576, 160))
    S("C_x2", "cap", (400, 128))
    W((400, 0), (400, 128)); W((400, 192), (400, 320))
    W((0, 320), (400, 320))
    F((0, 0), "L"); F((160, 0), "L1"); F((448, 0), "L2"); F((400, 320), "N")
    # ===== 2) ponte retificadora e capacitor de entrada (bulk) =====
    S("D_br1", "diode", (576, 160), orient="cima")      # anodo L2 embaixo, catodo bulk em cima
    S("D_br3", "diode", (576, 224), orient="cima")      # anodo 0, catodo L2
    S("D_br2", "diode", (704, 160), orient="cima")
    S("D_br4", "diode", (704, 224), orient="cima")
    W((576, 96), (576, 0), (704, 0)); W((704, 96), (704, 0), (1200, 0))
    W((576, 224), (576, 288), (704, 288), (704, 224))
    F((576, 288), "0")
    W((704, 160), (752, 160)); F((752, 160), "N")
    S("R_bulk", "res", (816, 64))
    S("C_bulk", "cap", (816, 144))
    W((816, 0), (816, 64)); F((816, 208), "0"); F((816, 144), "bulkc")
    F((1200, 0), "bulk")
    # ===== 3) grampo RCD + primário + chave + sensor de corrente =====
    S("C_sn", "cap", (944, 144), orient="cima")        # C_sn snub bulk (pino 1 = snub embaixo)
    W((944, 0), (944, 80)); W((944, 144), (944, 176))
    S("R_sn", "res", (1040, 176), orient="cima")
    W((1040, 0), (1040, 96))
    S("D_sn", "diode", (1104, 240), orient="cima")     # anodo drain, catodo snub
    W((944, 176), (1040, 176), (1104, 176)); F((1104, 176), "snub")
    S("L_p", "ind2", (1200, 80))
    W((1200, 0), (1200, 80))
    W((1200, 160), (1200, 272), (1104, 272), (1104, 240))
    W((1200, 272), (1200, 336)); F((1200, 272), "drain")
    S("M1", "nmos", (1200, 336))                        # dreno no pino 0
    # gate: R_g // D_g (descarga rápida) + R_gs
    S("R_g", "res", (992, 416), orient="dir")           # drv -> gate
    W((1072, 416), (1152, 416)); F((1152, 416), "gate")
    S("D_g", "diode", (1072, 320), orient="esq")        # anodo gate (dir.), catodo drv (esq.)
    W((1072, 320), (1072, 416)); W((1008, 320), (992, 320), (992, 416)); F((992, 416), "drv")
    S("R_gs", "res", (1120, 416))
    W((1120, 496), (1120, 512))
    W((1200, 432), (1200, 512)); W((1120, 512), (1296, 512))
    S("R_s1", "res", (1200, 512)); S("R_s2", "res", (1296, 512))
    F((1200, 512), "sw")
    S("R_cs", "res", (1120, 512), orient="esq")         # sw -> isns (para a esquerda)
    W((1040, 512), (960, 512))
    S("C_cs", "cap", (960, 512))
    F((960, 512), "isns")
    e.off = (192, 0)      # blocos 4 a 6 deslocados para a direita (espaço para o texto de L_p)
    # ===== 4) secundário: Schottky + RC, banco de saída, pós-filtro LC, carga =====
    S("L_s", "ind2", (1360, 160), orient="cima")       # pino 1 sgnd embaixo, secn em cima
    W((1360, 80), (1360, 0), (1456, 0)); F((1360, 0), "secn")
    S("D_out", "schottky", (1456, 0), orient="dir")
    S("R_d", "res", (1408, -96), orient="dir")
    S("C_d", "cap", (1488, -96), orient="dir")
    W((1408, -96), (1408, 0)); W((1552, -96), (1552, 0)); F((1488, -96), "nrc")
    W((1520, 0), (1712, 0))
    F((1712, 0), "vout")
    S("R_o1", "res", (1648, 48)); W((1648, 0), (1648, 48))
    S("C_o1", "cap", (1648, 128)); F((1648, 128), "voutc")
    S("L_pos", "ind2", (1712, 0), orient="dir")
    W((1792, 0), (2160, 0), (2656, 0))
    S("R_o2", "res", (1856, 48)); W((1856, 0), (1856, 48))
    S("C_o2", "cap", (1856, 128)); F((1856, 128), "voc")
    S("Rload", "res", (1968, 48)); W((1968, 0), (1968, 48))
    W((1968, 128), (1968, 256))
    W((1360, 160), (1360, 256), (1968, 256))
    W((1648, 192), (1648, 256)); W((1856, 192), (1856, 256))
    F((2160, 0), "vo")
    F((1968, 256), "sgnd")
    S("C_y", "cap", (1440, 288)); W((1440, 256), (1440, 288))
    S("R_sg", "res", (1536, 288)); W((1536, 256), (1536, 288))
    # ===== 5) realimentação: divisor, TL431 (comportamental), LED do PC817 =====
    S("R_a", "res", (2160, 32)); W((2160, 0), (2160, 32))
    S("R_b", "res", (2160, 112))
    W((2160, 192), (2160, 288), (2544, 288)); F((2544, 288), "sgnd")
    F((2160, 112), "ref")
    W((2160, 112), (2208, 112))
    S("R_z", "res", (2208, 112), orient="dir")
    W((2288, 112), (2320, 112)); F((2288, 112), "nz")
    S("C_z", "cap", (2320, 112), orient="dir")
    W((2384, 112), (2592, 112), (2592, 256), (2656, 256))
    F((2384, 112), "ka")
    S("B_431", "bi", (2432, 160), janelas=["WINDOW 3 -224 152 Left 2"]); W((2432, 112), (2432, 160)); W((2432, 240), (2432, 288))
    S("D_431", "diode", (2544, 240), orient="cima")    # anodo sgnd, catodo ka
    W((2544, 112), (2544, 176)); W((2544, 240), (2544, 288))
    S("R_led", "res", (2656, 32)); W((2656, 0), (2656, 32))
    S("D_led", "LED", (2656, 144))
    W((2656, 112), (2656, 144)); W((2656, 128), (2752, 128), (2752, 144))
    S("R_bias", "res", (2752, 144))
    W((2656, 208), (2656, 256), (2752, 256), (2752, 224))
    F((2656, 128), "ledk")
    # ===== 6) PC817: corrente do LED -> fototransistor (CTR, polo) no COMP =====
    S("B_if", "bv", (2176, 528))
    W((2176, 528), (2176, 480), (2272, 480))
    F((2176, 480), "uc_if")
    S("R_if", "res", (2272, 480), orient="dir")
    W((2352, 480), (2432, 480), (2432, 512)); F((2432, 480), "uc_iff")
    S("C_if", "cap", (2432, 512))
    S("G_opto", "bi", (2624, 512), prefixo="G")
    W((2624, 512), (2624, 480), (3168, 480))
    S("D_oc", "diode", (2896, 576), orient="cima")     # anodo 0, catodo comp
    W((2896, 480), (2896, 512))
    S("C_pc", "cap", (3024, 512)); W((3024, 480), (3024, 512))
    S("R_pu", "res", (3168, 400))                       # R_pu vref comp: vref em cima, comp embaixo
    F((3168, 480), "comp")

    e.off = (0, 0)

    # ===== 7) alimentação do CI: partida pelo bulk + enrolamento auxiliar =====
    y = 896
    W((32, y), (64, y)); F((32, y), "bulk")
    S("R_st1", "res", (64, y), orient="dir")
    S("R_st2", "res", (176, y), orient="dir")
    W((144, y), (176, y)); F((144, y), "nst")
    W((256, y), (576, y)); F((576, y), "vcc")
    S("L_a", "ind2", (64, y + 160), orient="cima")     # pino 1 = 0 (embaixo), auxn em cima
    W((64, y + 80), (64, y + 64), (112, y + 64))
    F((64, y + 64), "auxn")
    S("D_aux", "diode", (112, y + 64), orient="dir")
    S("R_aux", "res", (208, y + 64), orient="dir")
    W((176, y + 64), (208, y + 64)); F((176, y + 64), "nax")
    W((288, y + 64), (288, y))
    S("R_vcc", "res", (384, y + 32)); W((384, y), (384, y + 32))
    S("C_vcc", "cap", (384, y + 144)); W((384, y + 112), (384, y + 144)); F((384, y + 112), "vccc")
    S("C_vcc2", "cap", (496, y + 32)); W((496, y), (496, y + 32))

    # ===== 8) UC3845 comportamental =====
    y1 = 944
    S("A_uvlo", "Digital\\schmitt", (848, y1 + 64), janelas=["WINDOW 39 -16 136 Left 2"])
    S("B_icc", "bi", (1616, y1))
    S("D_z", "zener", (2048, y1 + 64), orient="cima")
    S("B_ref", "bv", (2224, y1))
    S("R_ref", "res", (2640, y1)); S("C_ref", "cap", (2768, y1))
    y2 = y1 + 352
    S("V_clk", "voltage", (848, y2))
    S("V_half", "voltage", (1616, y2))
    S("B_th", "bv", (2400, y2))
    y3 = y2 + 352
    S("B_cmp", "bv", (848, y3))
    S("R_cmp", "res", (1472, y3), orient="dir")
    W((1552, y3), (1600, y3)); F((1600, y3), "uc_rst")
    S("C_cmp", "cap", (1600, y3))
    S("A_latch", "Digital\\srflop", (1904, y3 + 48))
    S("B_drv", "bv", (2224, y3))
    y4 = y3 + 352
    S("B_out", "bv", (848, y4 + 32))
    W((848, y4 + 32), (848, y4), (1312, y4))
    F((1024, y4), "uc_outi")
    S("R_out", "res", (1312, y4), orient="dir")

    e.rotula()
    return e


def titulos(e, caso, diret):
    T, R, D = e.T, e.R, e.D
    T((0, -400), f"Fonte flyback 12 V / 3 A com UC3845 (rev. B1) - caso {caso}: rede 220 V / 60 Hz, carga 100 % (4 ohm)", 4)
    T((0, -336), "Esquemático gerado por 03_Simulacao/gera_asc.py a partir de netlists/" + caso +
      ".net (gera_netlist.py). Não editar à mão: rode o script de novo.", 2)
    T((0, -296), "Ligações por fio e por rótulo (nome do nó igual ao do netlist: drain, gate, sw, isns, vcc, comp, vo...).", 2)
    blocos = [
        ((-64, -160), (496, 416), "1) Entrada: rede, NTC, filtro EMI"),
        ((528, -160), (896, 416), "2) Ponte + C1 (bulk)"),
        ((912, -160), (1520, 640), "3) Grampo RCD, primário, chave e sensor"),
        ((1536, -224), (2288, 416), "4) Secundário, Schottky + RC, saída e pós-filtro LC"),
        ((2304, -160), (3072, 352), "5) Realimentação: divisor + TL431 + LED do PC817"),
        ((2304, 384), (3472, 656), "6) PC817: fototransistor (CTR, polo ~10 kHz) no pino COMP"),
        ((-64, 768), (656, 1216), "7) Alimentação do CI: partida + auxiliar"),
        ((720, 768), (3472, 2176), "8) UC3845 comportamental (UVLO, ref. 5 V, oscilador, comparador de corrente, latch, driver)"),
    ]
    for a, b, t in blocos:
        R(a, b)
        T((a[0] + 16, a[1] + 32), t, 3)
    T((912, 688), f"Transformador {TR['nucleo']} ({TR['Np']}/{TR['Ns']}/{TR['Naux']}): Lp {1e6 * TR['Lp_real']:.0f} uH, "
      f"n = Np/Ns = {TR['n_real']:.3f}, Naux/Np = {TR['Naux'] / TR['Np']:.3f}".replace(".", ",")
      + "; K -> Llk = 2 % de Lp. Pontos de fase no pino 'B' de L_p, L_s e L_a (coerentes).", 2)
    for i, d in enumerate(x for x in diret if x[0].upper() == "K"):
        D((912, 720 + 32 * i), d)
    T((0, 1168), "L_a: enrolamento auxiliar (acoplado por K1)", 2)
    T((736, 848), "UVLO 8,4 / 7,6 V (Schmitt); I_CC 0,5 / 11 mA; zener 34 V; VREF 5 V quando ligado", 2)
    T((736, 1200), "oscilador: V_clk = pulso de descarga (tempo morto) a f_osc; V_half = f_osc / 2 -> Dmax < 50 %", 2)
    T((736, 1552), "limiar (COMP - 1,4)/3 limitado a 1 V; atraso do comparador ~150 ns (R_cmp, C_cmp);"
      " latch: set no clock, reset pelo comparador", 2)
    T((736, 1904), "driver totem-pole: VCC - 1,5 V com 10 ohm de saída -> drv", 2)
    # diretivas, na mesma ordem do netlist
    y = 2272
    T((0, y), "Diretivas (copiadas do netlist, mesma ordem):", 3)
    y += 48
    modelos = [d for d in diret if d.lower().startswith(".model")]
    meas = [d for d in diret if d.lower().startswith(".meas")]
    outros = [d for d in diret if d not in modelos and d not in meas and d[0].upper() != "K"]
    yy = y
    for d in outros:
        if d.lower().startswith(".save"):
            tok = d.split()
            linhas, cur = [], tok[0]
            for t in tok[1:]:
                if len(cur) + len(t) > 90:
                    linhas.append(cur)
                    cur = "+"
                cur += " " + t
            linhas.append(cur)
            D((0, yy), "\\n".join(linhas))
            yy += 32 * len(linhas) + 16
        else:
            D((0, yy), d)
            yy += 48
    D((0, yy + 16), "\\n".join(modelos))
    T((2400, y), "Medições (.meas): resultados no .log (View > SPICE Error Log)", 3)
    D((2400, y + 48), "\\n".join(meas))


def gera(caso="regime_220V_100pct"):
    elem, diret = le_net(NET / f"{caso}.net")
    e = desenha(elem, diret, caso)
    titulos(e, caso, diret)
    erros = e.confere()
    if erros:
        raise SystemExit("ERROS de conectividade no desenho:\n  " + "\n  ".join(erros))
    OUT.mkdir(exist_ok=True)
    dest = OUT / f"flyback_{caso}.asc"
    dest.write_bytes(e.texto(4000, 3600).encode("cp1252"))   # LTspice lê o .asc em ANSI (cp1252)
    print("gerado", dest)
    return dest, elem, diret


# ---------------------------------------------------------------- verificação pelo próprio LTspice
def norm(s):
    return re.sub(r"\s+", " ", s.strip().replace("µ", "u")).lower()   # o LTspice escreve 1u como 1µ


def verifica(dest, elem, diret):
    TMP.mkdir(parents=True, exist_ok=True)
    w = TMP / dest.name
    shutil.copyfile(dest, w)
    w.with_suffix(".net").unlink(missing_ok=True)
    subprocess.run([str(EXE), "-netlist", str(w)], check=True)
    txt = w.with_suffix(".net").read_bytes().decode("utf-8", errors="replace")
    txt = re.sub(r"\n\+", " ", txt.replace("\r", ""))          # junta linhas de continuação (.save)
    gen, gdir = {}, []
    for ln in txt.splitlines():
        s = ln.strip()
        if not s or s.startswith("*"):
            continue
        if s.startswith(".") or s[0].upper() == "K":
            gdir.append(s)
            continue
        tok = s.split()
        nn = N_NOS.get(tok[0][0].upper(), 2)
        gen[tok[0]] = (tok[1:1 + nn], " ".join(tok[1 + nn:]))
    dif = []
    for n, (nos, val) in elem.items():
        if n not in gen:
            dif.append(f"{n}: ausente no .asc")
            continue
        gnos, gval = gen[n]
        if [x.lower() for x in nos] != [x.lower() for x in gnos]:
            dif.append(f"{n}: nós {nos} != {gnos}")
        if norm(val) != norm(gval):
            dif.append(f"{n}: valor '{val}' != '{gval}'")
    for n in set(gen) - set(elem):
        dif.append(f"{n}: só no .asc")
    gd = {norm(d) for d in gdir}
    for d in diret:
        if norm(d) not in gd:
            dif.append(f"diretiva ausente: {d[:80]}")
    extra = [d for d in gdir if norm(d) not in {norm(x) for x in diret}]
    print(f"{len(elem)} elementos e {len(diret)} diretivas conferidos; diferenças: {len(dif)}")
    for d in dif:
        print("  ", d)
    print("diretivas extras do LTspice (inofensivas):", extra)
    return not dif


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dest, elem, diret = gera(*(args[:1] or []))
    if "--verifica" in sys.argv and not verifica(dest, elem, diret):
        sys.exit(1)
