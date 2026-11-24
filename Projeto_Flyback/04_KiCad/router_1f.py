"""Roteador de FACE SIMPLES (so B.Cu) por busca A* em grade de 0,25 mm, com distancias por classe de tensao
(IPC-2221B tabela 6-1, coluna B2, placa sem mascara), barreira primario/secundario de 6,4 mm, retornos de terra em
estrela (terra de potencia x terra de sinal unidos em um unico ponto), preferencia por dobras de 45 graus (90 graus
penalizado, 135 proibido) e remocao/re-roteamento (rip-up) quando uma ligacao fica bloqueada.

Saida: rotas.json (trilhas em B.Cu; nenhuma via) consumido por rotas.py/gera_pcb.py.
Uso: "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" router_1f.py
"""
import heapq
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import placement as PL
from sexp import parse, find, find_all

G = 0.25                                   # passo da grade (mm)
NX = int(round(PL.W / G)) + 1
NY = int(round(PL.H / G)) + 1
XX, YY = np.meshgrid(np.arange(NX) * G, np.arange(NY) * G)
EDGE = 1.0                                 # cobre a >= 1,0 mm da borda
FURO_R = 3.5                               # arruela M3 (diametro 7 mm) tratada como cobre de PE
LV = 0.4                                   # 0-30 V: IPC B2 pede 0,1 mm; 0,4 mm por processo (fenolite, corrosao caseira/industrial simples)

# ---------------- classes ----------------
DRAIN = {"/DRAIN"}
MV_SEC = {"Net-(T1-S2)"}


def lado(net):
    return "S" if (net in PL.SEC or net in PL.SEC_PWR or net.startswith("SGND")) else "P"


def classe(net):
    if net in DRAIN:
        return "DRAIN"
    if net in PL.HV:
        return "HV"
    if net in PL.MV or net in MV_SEC:
        return "MV"
    return "LV"


MARGEM_DRC = 0.1                           # folga sobre o minimo da regra (grade de 0,25 mm e pontas nas ilhas)


def clr(na, nb):
    """distancia minima (mm) entre cobre das redes na e nb (+ MARGEM_DRC)"""
    return _clr(na, nb) + MARGEM_DRC


def _clr(na, nb):
    if na is None and nb is None:
        return LV
    if na is None or nb is None:
        # cobre sem rede (pinos dos dissipadores, que flutuam): vale a classe da rede que passa perto
        c = classe(na or nb)
        return {"DRAIN": 2.8, "HV": 2.5, "MV": 0.6}.get(c, LV)
    if lado(na) != lado(nb):
        return PL.ISOL
    ca, cb = classe(na), classe(nb)
    if "DRAIN" in (ca, cb):
        return 2.8                         # B2 > 500 V: 2,5 mm + 0,005 mm/V acima de 500 V (560 V em falha)
    if "HV" in (ca, cb):
        return 2.5                         # B2 301-500 V
    if "MV" in (ca, cb):
        return 0.6                         # B2 31-100 V
    return LV


# larguras (mm) - IPC-2221 externo, 35 um, elevacao <= 10-20 C; sinais 0,5 mm (minimo do processo caseiro)
LARG = {"/BULK": 1.5, "/DRAIN": 1.2, "Net-(D2-K)": 1.0, "Net-(BR1-Pad2)": 1.2, "Net-(BR1-Pad3)": 1.2, "Net-(CX1-Pad1)": 1.2,
        "Net-(CX1-Pad2)": 1.2, "Net-(J1-Pin_1)": 1.2, "Net-(J1-Pin_2)": 1.2, "Net-(R1-Pad2)": 0.8, "Net-(R3-Pad2)": 0.8,
        "PGND_P": 2.0, "PGND_S": 1.0, "/SW": 1.2, "/GATE": 0.8, "/DRV": 0.8, "/VCC": 0.8, "/AUX": 0.8, "Net-(D4-K)": 0.8,
        "Net-(T1-S2)": 3.0, "Net-(D1-K)": 3.0, "SGND_P": 3.0, "/VO": 2.0, "SGND_S": 0.8, "Net-(C9-Pad1)": 0.8}
LARG_MIN = {"Net-(T1-S2)": 1.8, "Net-(D1-K)": 1.8, "SGND_P": 2.0, "/VO": 1.5, "PGND_P": 1.5, "/BULK": 1.0, "/DRAIN": 1.0, "/SW": 0.8}
# divisao das redes de terra (Aula 08: terra de sinal ligado ao de potencia em um unico ponto)
PGND_P_PADS = {("BR1", "4"), ("C1", "2"), ("R9", "2"), ("R10", "2")}
ESTRELA_P = ("R10", "2")                   # ponto unico primario: lado frio do Rsense
SGND_P_PADS = {("T1", "6"), ("T1", "7"), ("C10", "2"), ("C11", "2"), ("C12", "2"), ("C13", "2"), ("J2", "2"), ("CY1", "2")}
ESTRELA_S = ("C13", "2")                   # ponto unico secundario: capacitor de saida (realimentacao Kelvin)
# jumpers de fio (face de componentes) so em sinais de baixa tensao e baixa corrente, como ultimo recurso
SEM_JUMPER = {"PGND_P", "/SW", "/GATE", "/DRV", "/CS", "Net-(T1-S2)", "Net-(D1-K)", "SGND_P"}
JUMP_LEN = (30, 40, 50)                      # 7,5 / 10 / 12,5 mm (celulas de 0,25 mm)
JUMP_CUSTO = 120.0                           # equivale a 30 mm de trilha extra: so usa se nao houver caminho razoavel
JPAD = 2.0                                   # ilha do jumper (mm)


# variantes de ordem para o controle (ROTA_PRIMEIRO="rede1,rede2,..." entram logo depois de /DRV) e arquivo de saida
import os as _os
if _os.environ.get("ROTA_PRIMEIRO"):
    _pri = [n for n in _os.environ["ROTA_PRIMEIRO"].split(",") if n]
    _base = [n for n in ["/DRAIN", "/SW", "/BULK", "PGND_P", "/GATE", "/DRV", "/CS", "/VREF", "PGND_S", "Net-(D1-K)", "Net-(T1-S2)",
                         "SGND_P", "/VO", "SGND_S", "Net-(J1-Pin_2)", "Net-(J1-Pin_1)", "Net-(CX1-Pad1)", "Net-(CX1-Pad2)",
                         "Net-(BR1-Pad3)", "Net-(BR1-Pad2)", "Net-(D2-K)", "Net-(R1-Pad2)", "Net-(R3-Pad2)", "/AUX", "Net-(D4-K)",
                         "/VCC", "Net-(U1-RC)", "/COMP", "Net-(C9-Pad1)", "/LEDA", "/KA", "Net-(U2-REF)", "Net-(C14-Pad2)"] if n not in _pri]
    _k = _base.index("/DRV") + 1
    ORDEM_ENV = _base[:_k] + _pri + _base[_k:]
else:
    ORDEM_ENV = None
SAIDA = _os.environ.get("ROTA_SAIDA", "rotas.json")


_EXTRA = set(n for n in _os.environ.get("ROTA_JUMPER_EXTRA", "").split(",") if n)


def pode_jumper(net):
    return classe(net) in ("LV", "MV") and (net not in SEM_JUMPER or net in _EXTRA)


# ordem: potencia primeiro; os terras de sinal (PGND_S, SGND_S) logo depois, como espinha do controle e da
# realimentacao - os sinais contornam o terra (e usam jumper, se preciso), nunca o contrario
ORDEM = ["/DRAIN", "/SW", "/BULK", "PGND_P", "/GATE", "/DRV", "/CS", "/VREF", "PGND_S", "Net-(D1-K)", "Net-(T1-S2)", "SGND_P", "/VO",
         "SGND_S", "Net-(J1-Pin_2)", "Net-(J1-Pin_1)", "Net-(CX1-Pad1)", "Net-(CX1-Pad2)", "Net-(BR1-Pad3)", "Net-(BR1-Pad2)",
         "Net-(D2-K)", "Net-(R1-Pad2)", "Net-(R3-Pad2)", "/AUX", "Net-(D4-K)", "/VCC", "Net-(U1-RC)",
         "/COMP", "Net-(C9-Pad1)", "/LEDA", "/KA", "Net-(U2-REF)", "Net-(C14-Pad2)"]


class Item:
    __slots__ = ("x1", "y1", "x2", "y2", "r", "net", "ref", "num", "kind")

    def __init__(self, x1, y1, x2, y2, r, net, kind, ref=None, num=None):
        self.x1, self.y1, self.x2, self.y2, self.r, self.net, self.kind, self.ref, self.num = x1, y1, x2, y2, r, net, kind, ref, num


def dist_seg(x1, y1, x2, y2, xs, ys):
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy
    if L2 < 1e-12:
        return np.hypot(xs - x1, ys - y1)
    t = np.clip(((xs - x1) * dx + (ys - y1) * dy) / L2, 0, 1)
    return np.hypot(xs - (x1 + t * dx), ys - (y1 + t * dy))


def janela(it, m):
    i0 = max(0, int((min(it.x1, it.x2) - it.r - m) / G) - 1); i1 = min(NX, int((max(it.x1, it.x2) + it.r + m) / G) + 2)
    j0 = max(0, int((min(it.y1, it.y2) - it.r - m) / G) - 1); j1 = min(NY, int((max(it.y1, it.y2) + it.r + m) / G) + 2)
    return j0, j1, i0, i1


class Router:
    def __init__(self):
        info = json.loads((HERE / "fp_info.json").read_text(encoding="utf-8"))
        doc = parse((HERE / "netlist.net").read_text(encoding="utf-8"))[0]
        comps = {str(find(c, "ref")[1]): str(find(c, "footprint")[1]) for c in find_all(find(doc, "components"), "comp")}
        padnet = {}
        for n in find_all(find(doc, "nets"), "net"):
            nm = str(find(n, "name")[1])
            for node in find_all(n, "node"):
                padnet[(str(find(node, "ref")[1]), str(find(node, "pin")[1]))] = nm
        PL.ILHA_CONTROLE, PL.ILHA_REALIM = PL.ilhas(info, comps)
        self.pads = []
        self.nets = {}
        for ref, fp in comps.items():
            if ref not in PL.POS or fp not in info:
                continue
            for p in PL.pads_abs_todos(fp, *PL.POS[ref], info):
                sx, sy = PL.tamanho_ilha(fp, p["sx"], p["sy"])
                net = padnet.get((ref, p["num"]))
                if net == "PGND":
                    net = "PGND_P" if (ref, p["num"]) in PGND_P_PADS else "PGND_S"
                if net == "SGND":
                    net = "SGND_P" if (ref, p["num"]) in SGND_P_PADS else "SGND_S"
                r = min(sx, sy) / 2; h = (max(sx, sy) - min(sx, sy)) / 2
                if p.get("quadrada"):
                    h = h + 0.3 * r; r = r * 1.12  # ilha retangular: capsula um pouco maior cobre os cantos (erro < 0,1 mm)
                if sx >= sy:
                    it = Item(p["x"] - h, p["y"], p["x"] + h, p["y"], r + 0.02, net, "pad", ref, p["num"])
                else:
                    it = Item(p["x"], p["y"] - h, p["x"], p["y"] + h, r + 0.02, net, "pad", ref, p["num"])
                self.pads.append(it)
                if net and not net.startswith("unconnected"):
                    self.nets.setdefault(net, []).append(it)
        # as estrelas pertencem as duas sub-redes
        for star, a, b in ((ESTRELA_P, "PGND_P", "PGND_S"), (ESTRELA_S, "SGND_P", "SGND_S")):
            sp = next(p for p in self.pads if (p.ref, p.num) == star)
            if sp not in self.nets.get(b, []):
                self.nets.setdefault(b, []).append(sp)
        self.fixos = []
        for ref in ("H1", "H2", "H3", "H4"):
            x, y, _ = PL.POS[ref]
            self.fixos.append(Item(x, y, x, y, FURO_R, None, "furo"))
        for (x, y0, y1) in PL.SLOTS:
            self.fixos.append(Item(x, y0, x, y1, 0.6, None, "fenda"))
        self.corpo = np.zeros((NY, NX), dtype=bool)   # contornos dos componentes: o fio do jumper nao passa por baixo deles
        for ref, fp in comps.items():
            if ref not in PL.POS or fp not in info:
                continue
            x0, y0, x1, y1 = PL.bbox(fp, *PL.POS[ref], info)
            self.corpo |= (XX > x0 - 0.8) & (XX < x1 + 0.8) & (YY > y0 - 0.8) & (YY < y1 + 0.8)
        self.jumpers = {}                   # net -> lista de (x1, y1, x2, y2)
        self.jpads = {}                     # net -> lista de Item (ilhas dos jumpers)
        self.tracks = {}                    # net -> lista de Item (kind 'trk')
        self.fail = []
        self.ripped = {}

    # ------------------------------------------------------------ mascara de bloqueio para uma rede
    def irmaos(self, net):
        """sub-redes que sao a mesma rede eletrica (nao exigem afastamento entre si fora da estrela)"""
        return {net}

    def mascara(self, net, w, soft=False):
        blk = np.zeros((NY, NX), dtype=bool)
        pen = np.zeros((NY, NX), dtype=np.uint8) if soft else None
        own = {net}
        # borda
        e = EDGE + w / 2 + (1.0 if classe(net) in ("HV", "DRAIN") else 0.0)
        blk |= (XX < e) | (YY < e) | (XX > PL.W - e) | (YY > PL.H - e)
        # barreira de isolacao (cobre-cobre >= 6,4 mm)
        if lado(net) == "P":
            blk |= XX > PL.BARREIRA_X - PL.ISOL / 2 - w / 2
        else:
            blk |= XX < PL.BARREIRA_X + PL.ISOL / 2 + w / 2
        # ilhas de terra de sinal (controle e realimentacao): o terra de potencia fica fora delas (Aula 08)
        ilha = {"PGND_P": PL.ILHA_CONTROLE, "SGND_P": PL.ILHA_REALIM}.get(net)
        if ilha:
            x0, y0, x1, y1 = ilha
            blk |= (XX > x0 - w / 2 - LV) & (XX < x1 + w / 2 + LV) & (YY > y0 - w / 2 - LV) & (YY < y1 + w / 2 + LV)
        for it in self.fixos:
            c = (2.5 if classe(net) in ("HV", "DRAIN") else LV) if it.kind == "furo" else 0.5
            thr = it.r + w / 2 + c
            j0, j1, i0, i1 = janela(it, thr)
            d = dist_seg(it.x1, it.y1, it.x2, it.y2, XX[j0:j1, i0:i1], YY[j0:j1, i0:i1])
            blk[j0:j1, i0:i1] |= d < thr
        relax = getattr(PL, "RELAX", [])
        par = {"PGND_S": "PGND_P", "PGND_P": "PGND_S", "SGND_S": "SGND_P", "SGND_P": "SGND_S"}.get(net)
        sref = (ESTRELA_P if net.startswith("PGND") else ESTRELA_S) if par else None
        for it in self.pads:
            if it.net in own or (sref and (it.ref, it.num) == sref):
                continue
            c = clr(net, it.net)
            thr = it.r + w / 2 + c
            j0, j1, i0, i1 = janela(it, thr)
            xs, ys = XX[j0:j1, i0:i1], YY[j0:j1, i0:i1]
            d = dist_seg(it.x1, it.y1, it.x2, it.y2, xs, ys)
            t = np.full(d.shape, thr)
            for (rx0, ry0, rx1, ry1, rc, refs) in relax:
                if it.ref in refs:
                    dentro = (xs >= rx0) & (xs <= rx1) & (ys >= ry0) & (ys <= ry1)
                    t = np.where(dentro, it.r + w / 2 + min(c, rc + MARGEM_DRC), t)
            blk[j0:j1, i0:i1] |= d < t
        for onet, jps in self.jpads.items():
            if onet in own:
                continue
            c = clr(net, onet)
            for it in jps:
                thr = it.r + w / 2 + c
                j0, j1, i0, i1 = janela(it, thr)
                d = dist_seg(it.x1, it.y1, it.x2, it.y2, XX[j0:j1, i0:i1], YY[j0:j1, i0:i1])
                blk[j0:j1, i0:i1] |= d < thr
        # estrela: o terra de sinal e o de potencia (PGND_S/PGND_P, SGND_S/SGND_P) se encontram SO num raio de 4 mm em
        # volta do ponto unico; fora dele um nao pode encostar no outro
        estrela = None
        if par:
            sp = next(p for p in self.pads if (p.ref, p.num) == sref)
            estrela = ((sp.x1 + sp.x2) / 2, (sp.y1 + sp.y2) / 2)
        for onet, trks in self.tracks.items():
            if onet in own:
                continue
            c = clr(net, onet)
            for it in trks:
                thr = it.r + w / 2 + c
                j0, j1, i0, i1 = janela(it, thr)
                xs, ys = XX[j0:j1, i0:i1], YY[j0:j1, i0:i1]
                d = dist_seg(it.x1, it.y1, it.x2, it.y2, xs, ys)
                if onet == par and estrela is not None:
                    d = np.where(np.hypot(xs - estrela[0], ys - estrela[1]) < 4.0, 1e9, d)
                t = np.full(d.shape, thr)
                for (rx0, ry0, rx1, ry1, rc, refs) in relax:      # junto aos pinos de passo fixo vale a distancia reduzida
                    dentro = (xs >= rx0) & (xs <= rx1) & (ys >= ry0) & (ys <= ry1)
                    t = np.where(dentro, it.r + w / 2 + min(c, rc + MARGEM_DRC), t)
                if soft:
                    pen[j0:j1, i0:i1] |= (d < t)
                else:
                    blk[j0:j1, i0:i1] |= d < t
        # cobre proprio ja existente: livre
        for it in self.nets.get(net, []) + self.tracks.get(net, []) + self.jpads.get(net, []):
            j0, j1, i0, i1 = janela(it, 0)
            d = dist_seg(it.x1, it.y1, it.x2, it.y2, XX[j0:j1, i0:i1], YY[j0:j1, i0:i1])
            blk[j0:j1, i0:i1] &= ~(d < it.r)
        return blk, pen

    # ------------------------------------------------------------ busca A* com custo de dobra
    def astar(self, blk, start, alvo_mask, alvo_pt, pen=None, margem=None, jblk=None):
        DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
        si, sj = start
        tx, ty = alvo_pt
        if margem is not None:
            x0 = max(0, min(si * G, tx) - margem); x1 = min(PL.W, max(si * G, tx) + margem)
            y0 = max(0, min(sj * G, ty) - margem); y1 = min(PL.H, max(sj * G, ty) + margem)
            ilo, ihi, jlo, jhi = int(x0 / G), int(x1 / G), int(y0 / G), int(y1 / G)
        else:
            ilo, ihi, jlo, jhi = 0, NX - 1, 0, NY - 1
        gbest = {}
        par = {}
        tgi, tgj = tx / G, ty / G

        def h(i, j):
            dx, dy = abs(i - tgi), abs(j - tgj)
            return (max(dx, dy) + 0.4142 * min(dx, dy))
        heap = [(h(si, sj), 0.0, si, sj, 8)]
        gbest[(si, sj, 8)] = 0.0
        fim = None
        nexp = 0
        while heap:
            f, g, i, j, d = heapq.heappop(heap)
            if gbest.get((i, j, d), 1e18) < g:
                continue
            if alvo_mask[j, i] and not (i == si and j == sj):
                fim = (i, j, d); break
            nexp += 1
            if nexp > 400000:
                break
            for nd, (di, dj) in enumerate(DIRS):
                if d != 8:
                    turn = min(abs(nd - d), 8 - abs(nd - d))
                    if turn >= 3:
                        continue
                    tc = (0.0, 0.3, 3.0)[turn]
                else:
                    tc = 0.0
                ni, nj = i + di, j + dj
                if ni < ilo or ni > ihi or nj < jlo or nj > jhi:
                    continue
                if blk[nj, ni] and not alvo_mask[nj, ni]:
                    continue
                step = 1.41421 if (di and dj) else 1.0
                if pen is not None and pen[nj, ni]:
                    step += 25.0
                ng = g + step + tc
                key = (ni, nj, nd)
                if ng < gbest.get(key, 1e18):
                    gbest[key] = ng
                    par[key] = (i, j, d)
                    heapq.heappush(heap, (ng + h(ni, nj), ng, ni, nj, nd))
            # salto (jumper de fio) em linha reta horizontal ou vertical, ilhas livres e fio fora dos corpos
            if jblk is not None and g > 0 and not jblk[j, i]:
                for nd in (0, 2, 4, 6):
                    di, dj = DIRS[nd]
                    if d != 8 and min(abs(nd - d), 8 - abs(nd - d)) >= 3:
                        continue
                    for L in JUMP_LEN:
                        ni, nj = i + di * L, j + dj * L
                        if ni < ilo or ni > ihi or nj < jlo or nj > jhi or jblk[nj, ni] or alvo_mask[nj, ni]:
                            continue
                        if di:
                            lin = self.corpo[j, min(i, ni):max(i, ni) + 1]
                        else:
                            lin = self.corpo[min(j, nj):max(j, nj) + 1, i]
                        if lin.any():
                            continue
                        ng = g + L * G / G + JUMP_CUSTO
                        key = (ni, nj, nd)
                        if ng < gbest.get(key, 1e18):
                            gbest[key] = ng
                            par[key] = (i, j, d)
                            heapq.heappush(heap, (ng + h(ni, nj), ng, ni, nj, nd))
        if fim is None:
            return None
        cam = [fim]
        while cam[-1] in par:
            cam.append(par[cam[-1]])
        cam.reverse()
        return [(i, j) for i, j, _ in cam]

    # ------------------------------------------------------------ ligacao de uma ilha a arvore da rede
    def alvo(self, net, w, arvore):
        m = np.zeros((NY, NX), dtype=bool)
        for it in arvore:
            j0, j1, i0, i1 = janela(it, 0)
            d = dist_seg(it.x1, it.y1, it.x2, it.y2, XX[j0:j1, i0:i1], YY[j0:j1, i0:i1])
            m[j0:j1, i0:i1] |= d < max(it.r - 0.05, 0.1)
        return m

    def simplifica(self, pts):
        out = [pts[0]]
        for k in range(1, len(pts) - 1):
            a, b, c = out[-1], pts[k], pts[k + 1]
            if (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) == 0:
                continue
            out.append(b)
        out.append(pts[-1])
        return out

    def chanfra(self, pts, blk):
        """troca cantos de 90 graus por dois de 45 quando a diagonal fica em cobre livre"""
        out = [pts[0]]
        for k in range(1, len(pts) - 1):
            a, b, c = out[-1], pts[k], pts[k + 1]
            v1 = (b[0] - a[0], b[1] - a[1]); v2 = (c[0] - b[0], c[1] - b[1])
            l1, l2 = math.hypot(*v1), math.hypot(*v2)
            if l1 > 0.3 and l2 > 0.3 and abs(v1[0] * v2[0] + v1[1] * v2[1]) < 1e-6 * l1 * l2:
                feito = False
                for dd in (1.5, 1.0, 0.5):
                    dd = min(dd, l1 / 2, l2 / 2)
                    p1 = (b[0] - v1[0] / l1 * dd, b[1] - v1[1] / l1 * dd); p2 = (b[0] + v2[0] / l2 * dd, b[1] + v2[1] / l2 * dd)
                    ok = True
                    for s in np.linspace(0, 1, 9):
                        x = p1[0] + (p2[0] - p1[0]) * s; y = p1[1] + (p2[1] - p1[1]) * s
                        if blk[int(round(y / G)), int(round(x / G))]:
                            ok = False; break
                    if ok:
                        out += [p1, p2]; feito = True; break
                if not feito:
                    out.append(b)
            else:
                out.append(b)
        out.append(pts[-1])
        return out

    def liga(self, net, w, src, arvore, soft=False):
        blk, pen = self.mascara(net, w, soft=soft)
        jblk = None
        if getattr(self, "usa_jumper", False) and pode_jumper(net):
            jblk, _ = self.mascara(net, JPAD)
            jblk = jblk | self.corpo
        alvo = self.alvo(net, w, arvore)
        si, sj = int(round(src.x1 / G)), int(round(src.y1 / G))
        # ponto-alvo para a heuristica: a ilha/trilha da arvore mais proxima
        best = min(arvore, key=lambda it: math.hypot(it.x1 - src.x1, it.y1 - src.y1))
        cam = None
        for m in (12.0, 30.0, None):
            cam = self.astar(blk, (si, sj), alvo, (best.x1, best.y1), pen=pen, margem=m, jblk=jblk)
            if cam:
                break
        if not cam:
            return None, None
        pts = [(i * G, j * G) for i, j in cam]
        # extremidades exatas: centro da ilha de origem; no destino, centro da ilha ou projecao sobre a trilha
        fim = pts[-1]
        dest = min(arvore, key=lambda it: float(dist_seg(it.x1, it.y1, it.x2, it.y2, np.array(fim[0]), np.array(fim[1]))))
        if dest.kind == "pad":
            pe = ((dest.x1 + dest.x2) / 2, (dest.y1 + dest.y2) / 2)
        else:
            dx, dy = dest.x2 - dest.x1, dest.y2 - dest.y1
            L2 = dx * dx + dy * dy
            t = 0 if L2 == 0 else max(0, min(1, ((fim[0] - dest.x1) * dx + (fim[1] - dest.y1) * dy) / L2))
            pe = (dest.x1 + t * dx, dest.y1 + t * dy)
        ps = ((src.x1 + src.x2) / 2, (src.y1 + src.y2) / 2)
        pts = [ps] + pts[1:-1] + [pe] if len(pts) > 2 else [ps, pe]
        # divide nos saltos (jumpers): pedacos de trilha + fios
        pecas = [[pts[0]]]; saltos = []
        for a, b in zip(pts[:-1], pts[1:]):
            if math.hypot(b[0] - a[0], b[1] - a[1]) > 5.0:          # saltos reais tem 7,5-12,5 mm
                saltos.append((a, b)); pecas.append([b])
            else:
                pecas[-1].append(b)
        pecas = [self.chanfra(self.simplifica(pc), blk) if len(pc) > 1 else pc for pc in pecas]
        self._saltos = saltos
        pts = [p for pc in pecas for p in pc + [None]][:-1]
        bloqueadores = set()
        if soft:
            for onet, trks in self.tracks.items():
                if onet == net:
                    continue
                c = clr(net, onet)
                for it in trks:
                    for a, b in zip(pts[:-1], pts[1:]):
                        if a is None or b is None:
                            continue
                        for s in np.linspace(0, 1, 7):
                            x = a[0] + (b[0] - a[0]) * s; y = a[1] + (b[1] - a[1]) * s
                            if float(dist_seg(it.x1, it.y1, it.x2, it.y2, np.array(x), np.array(y))) < it.r + w / 2 + c:
                                bloqueadores.add(onet); break
        return pts, bloqueadores

    def adiciona(self, net, pts, w, saltos=()):
        lst = self.tracks.setdefault(net, [])
        for a, b in zip(pts[:-1], pts[1:]):
            if a is None or b is None or math.hypot(b[0] - a[0], b[1] - a[1]) < 1e-6:
                continue
            lst.append(Item(a[0], a[1], b[0], b[1], w / 2, net, "trk"))
        for a, b in saltos:
            self.jumpers.setdefault(net, []).append((a[0], a[1], b[0], b[1]))
            for (x, y) in (a, b):
                self.jpads.setdefault(net, []).append(Item(x, y, x, y, JPAD / 2, net, "pad"))
            # o fio ocupa a face de componentes: outro jumper nao cruza
            self.corpo |= (dist_seg(a[0], a[1], b[0], b[1], XX, YY) < 1.0)

    def rota_rede(self, net):
        pads = list(self.nets.get(net, []))
        if len(pads) < 2:
            return True
        w = LARG.get(net, 0.5)
        star = ESTRELA_P if net.startswith("PGND") else (ESTRELA_S if net.startswith("SGND") else None)
        cx = sum(p.x1 for p in pads) / len(pads); cy = sum(p.y1 for p in pads) / len(pads)
        ini = next((p for p in pads if (p.ref, p.num) == star), None) or min(pads, key=lambda p: math.hypot(p.x1 - cx, p.y1 - cy))
        arvore = [ini]
        resto = [p for p in pads if p is not ini]
        ok = True
        while resto:
            pts_arv = arvore + self.tracks.get(net, [])
            p = min(resto, key=lambda q: min(float(dist_seg(a.x1, a.y1, a.x2, a.y2, np.array(q.x1), np.array(q.y1))) for a in pts_arv))
            resto.remove(p)
            pts = None
            for ww in (w, LARG_MIN.get(net, w)):
                pts, _ = self.liga(net, ww, p, pts_arv + self.jpads.get(net, []))
                if pts:
                    self.adiciona(net, pts, ww, self._saltos); break
            if pts:
                arvore.append(p)
            else:
                self.fail.append((net, f"{p.ref}.{p.num}"))
                ok = False
        return ok

    def remove(self, net):
        self.tracks.pop(net, None)
        for (x1, y1, x2, y2) in self.jumpers.pop(net, []):
            self.corpo &= ~(dist_seg(x1, y1, x2, y2, XX, YY) < 1.0)
        self.jpads.pop(net, None)

    def run(self, ordem, rodadas=4):
        fila = [n for n in ordem if n in self.nets] + [n for n in self.nets if n not in ordem and len(self.nets[n]) > 1]
        feitos = []
        for net in fila:
            t0 = time.time()
            self.fail = [f for f in self.fail if f[0] != net]
            ok = self.rota_rede(net)
            print(f"  {net:22s} {'ok' if ok else 'FALHA'} ({time.time() - t0:.1f} s)", flush=True)
            feitos.append(net)
        for rodada in range(rodadas):
            falhas = sorted({f[0] for f in self.fail})
            if not falhas:
                break
            print(f"rodada {rodada + 1} de remocao/re-roteamento: {falhas}", flush=True)
            for net in falhas:
                # descobre quem bloqueia (busca 'macia' atravessando trilhas alheias com penalidade)
                w = LARG_MIN.get(net, LARG.get(net, 0.5))
                pads = self.nets[net]
                arvore = pads[:1] + self.tracks.get(net, [])
                culpados = set()
                for (n, pref) in [f for f in self.fail if f[0] == net]:
                    p = next(q for q in pads if f"{q.ref}.{q.num}" == pref)
                    _, bl = self.liga(net, w, p, arvore, soft=True)
                    culpados |= (bl or set())
                culpados = [c for c in culpados if self.ripped.get(c, 0) < 3]
                for c in culpados:
                    self.remove(c); self.ripped[c] = self.ripped.get(c, 0) + 1
                self.remove(net)
                self.fail = [f for f in self.fail if f[0] not in culpados and f[0] != net]
                for n in [net] + culpados:
                    ok = self.rota_rede(n)
                    print(f"  re-roteada {n:22s} {'ok' if ok else 'FALHA'}", flush=True)


ESTREITA = {"Net-(D1-K)": 1.4, "Net-(T1-S2)": 1.4}   # largura maxima junto aos pinos do D1 (TO-220, passo 2,54 mm)
# pescoco junto a ponte GBU (passo 5,08 mm, ilhas de 3,2 mm): o retorno de 2 mm afina para 1,5 mm ao sair do pino -
ESTREITA_BR1 = {"PGND_P": 1.5}


def acabamento(r, tracks):
    """1) pescoco: trilhas largas afinam ao sair dos pinos de passo fixo (D1); 2) a trilha que nasce no CENTRO de uma ilha
    comeca na borda interna dela (o corpo largo da trilha nao avanca sobre o vao entre ilhas vizinhas)"""
    import math as _m
    d1 = [((p.x1 + p.x2) / 2, (p.y1 + p.y2) / 2) for p in r.pads if p.ref == "D1"]
    br1 = [((p.x1 + p.x2) / 2, (p.y1 + p.y2) / 2) for p in r.pads if p.ref == "BR1"]
    out = []
    for t in tracks:
        t = dict(t)
        if t["sub"] in ESTREITA_BR1 and any(min(_m.hypot(t["x1"] - x, t["y1"] - y), _m.hypot(t["x2"] - x, t["y2"] - y)) < 4.0 for x, y in br1):
            t["w"] = min(t["w"], ESTREITA_BR1[t["sub"]])
        if t["sub"] in ESTREITA and any(min(_m.hypot(t["x1"] - x, t["y1"] - y), _m.hypot(t["x2"] - x, t["y2"] - y)) < 4.0 for x, y in d1):
            # divide o segmento: os primeiros 3 mm a partir do pino do D1 ficam com a largura reduzida
            out.append(dict(t, w=min(t["w"], ESTREITA[t["sub"]])))
            continue
        for k in (1, 2):
            x, y = t[f"x{k}"], t[f"y{k}"]
            o = (t["x2"], t["y2"]) if k == 1 else (t["x1"], t["y1"])
            L = _m.hypot(o[0] - x, o[1] - y)
            if L < 1e-6:
                continue
            for p in r.pads:
                if p.net and (p.net == t["sub"] or (p.net.split("_")[0] == t["net"])) and _m.hypot((p.x1 + p.x2) / 2 - x, (p.y1 + p.y2) / 2 - y) < 0.05:
                    d = min(L * 0.6, max(0.0, p.r - 0.35))
                    t[f"x{k}"] = round(x + (o[0] - x) / L * d, 4); t[f"y{k}"] = round(y + (o[1] - y) / L * d, 4)
                    break
        out.append(t)
    return out


def main():
    t0 = time.time()
    r = Router()
    r.usa_jumper = "--sem-jumper" not in sys.argv
    r.run(ORDEM_ENV or ORDEM, rodadas=int(_os.environ.get("ROTA_RODADAS", "4")))
    if r.fail:
        # ultimo recurso: as ligacoes que falharam podem usar jumper de fio (so sinais de baixa tensao/corrente)
        r.usa_jumper = True
        print("com jumpers para:", sorted({f[0] for f in r.fail}), flush=True)
        for net in sorted({f[0] for f in r.fail}):
            r.remove(net)
            r.fail = [f for f in r.fail if f[0] != net]
            ok = r.rota_rede(net)
            print(f"  com jumper {net:22s} {'ok' if ok else 'FALHA'}", flush=True)
    tracks = []
    for net, lst in r.tracks.items():
        knet = "PGND" if net.startswith("PGND") else ("SGND" if net.startswith("SGND") else net)
        for it in lst:
            tracks.append(dict(net=knet, sub=net, layer="B.Cu", x1=round(it.x1, 4), y1=round(it.y1, 4), x2=round(it.x2, 4), y2=round(it.y2, 4), w=round(2 * it.r, 3)))
    tracks = acabamento(r, tracks)
    jumpers = [dict(net="PGND" if n.startswith("PGND") else ("SGND" if n.startswith("SGND") else n), x1=round(a, 3), y1=round(b, 3), x2=round(c, 3), y2=round(d, 3))
               for n, lst in r.jumpers.items() for (a, b, c, d) in lst]
    out = dict(tracks=tracks, vias=[], jumpers=jumpers, falhas=r.fail)
    (HERE / SAIDA).write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"trilhas: {len(tracks)}  jumpers: {len(jumpers)}  falhas: {len(r.fail)}  tempo: {time.time() - t0:.0f} s")
    for j in jumpers:
        print("  JUMPER", j)
    for f in r.fail:
        print("  FALHA", f)


if __name__ == "__main__":
    main()
