"""Gera a PCI de FACE SIMPLES (fonte_flyback_12V3A.kicad_pcb) com o Python do KiCad (pcbnew) - revisao B1, 23/11/2026.

  - fenolite FR-2 1,6 mm, cobre (35 um) so na face inferior (B.Cu); componentes PTH na face superior;
  - contorno W x H de placement.py, 4 furos M3, fendas de isolacao (placement.SLOTS) sob Y1+T1 e sob o opto;
  - footprints das bibliotecas oficiais + fonte.pretty; redes da netlist exportada pelo kicad-cli;
  - ilhas de no minimo 2,0 mm (placement.tamanho_ilha): aderencia do cobre do fenolite e solda manual;
  - SEM malha de terra na potencia: retornos por trilhas largas em estrela (router_1f.py); so ha ilha de terra de
    sinal sob o controle (UC3845 e desacoplamentos) e sob a realimentacao (TL431), presas ao terra local;
  - trilhas e jumpers de fio de rotas.json (router_1f.py); jumpers viram componentes W1, W2... (fio nu 0,6 mm);
  - area de regra "pinos_Q1" (passo 2,54 mm do TO-220, regra no .kicad_dru).
Uso: "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" gera_pcb.py
"""
import json
import sys
from pathlib import Path

import pcbnew
from pcbnew import VECTOR2I, FromMM

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import placement as PL
from placement import POS, W, H

LIBROOT = Path(r"C:\Program Files\KiCad\10.0\share\kicad\footprints")
PROJ = "fonte_flyback_12V3A"
KEEP = []
# ilhas de terra de sinal (Aula 08): (rede, referencias cuja caixa define a ilha)
ILHAS = [("PGND", PL.ILHA_REFS_P), ("SGND", PL.ILHA_REFS_S)]   # mesmas caixas que o roteador proibe ao terra de potencia


def mm(x, y):
    return VECTOR2I(FromMM(x), FromMM(y))


def parse_netlist(path):
    from sexp import parse, find, find_all
    doc = parse(Path(path).read_text(encoding="utf-8"))[0]
    comps = {}
    for c in find_all(find(doc, "components"), "comp"):
        fp = find(c, "footprint")
        comps[str(find(c, "ref")[1])] = (str(find(c, "value")[1]), str(fp[1]) if fp else "")
    nets = {}
    for n in find_all(find(doc, "nets"), "net"):
        name = str(find(n, "name")[1])
        for node in find_all(n, "node"):
            nets[(str(find(node, "ref")[1]), str(find(node, "pin")[1]))] = name
    return nets, comps


def build():
    nets, comps = parse_netlist(HERE / "netlist.net")
    out = HERE / f"{PROJ}.kicad_pcb"
    board = pcbnew.NewBoard(str(out))
    ds = board.GetDesignSettings()
    ds.m_MinClearance = FromMM(0.4)
    ds.m_TrackMinWidth = FromMM(0.4)
    ds.m_MinThroughDrill = FromMM(0.6)
    ds.SetCopperLayerCount(2)                 # minimo do KiCad; F.Cu so recebe as ilhas dos PTH (regra "face_simples")
    tb = board.GetTitleBlock(); tb.SetRevision("B5"); tb.SetDate("2026-12-14")   # B5: L2 em toroide de 21 x 7 mm em pe (R16 em pe); B4: U1 logo abaixo de R7/D3, R8 em pe, 1 jumper
    tb.SetTitle("Fonte flyback 12 V / 3 A - UC3845 - face simples"); tb.SetCompany("IFSC - EPO II 2026-2")
    board.SetTitleBlock(tb)

    def line(x0, y0, x1, y1, layer=pcbnew.Edge_Cuts, w=0.1, parent=None):
        s = pcbnew.PCB_SHAPE(parent or board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(mm(x0, y0)); s.SetEnd(mm(x1, y1)); s.SetLayer(layer); s.SetWidth(FromMM(w))
        (parent or board).Add(s)
    line(0, 0, W, 0); line(W, 0, W, H); line(W, H, 0, H); line(0, H, 0, 0)
    for (x, y0, y1) in PL.SLOTS:            # fendas de 1,2 mm (IEC 60664-1: ranhura >= 1 mm interrompe a linha de fuga)
        line(x - 0.6, y0, x - 0.6, y1); line(x + 0.6, y0, x + 0.6, y1); line(x - 0.6, y0, x + 0.6, y0); line(x - 0.6, y1, x + 0.6, y1)
    netinfo = {}
    for name in sorted(set(nets.values())):
        ni = pcbnew.NETINFO_ITEM(board, name); board.Add(ni); netinfo[name] = ni
    # --- footprints ---
    fps = {}
    for ref, (value, fp) in comps.items():
        if not fp:
            continue
        lib, name = fp.split(":")
        libpath = str(HERE / "fonte.pretty") if lib == "fonte" else str(LIBROOT / f"{lib}.pretty")
        m = pcbnew.FootprintLoad(libpath, name)
        if m is None:
            print("footprint nao encontrado:", fp); continue
        m.SetFPID(pcbnew.LIB_ID(lib, name)); m.SetReference(ref); m.SetValue(value)
        if value.endswith(" NM"):          # NM = não montado no protótipo (igual ao DNP do símbolo no esquemático)
            m.SetDNP(True)
        x, y, rot = POS.get(ref, (W / 2, H / 2, 0))
        m.SetPosition(mm(x, y)); m.SetOrientationDegrees(rot)
        for pad in m.Pads():
            key = (ref, pad.GetNumber())
            if key in nets:
                pad.SetNet(netinfo[nets[key]])
            if pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                sz = pad.GetSize()
                sx, sy = sz.x / 1e6, sz.y / 1e6
                nx, ny = PL.tamanho_ilha(fp, sx, sy)
                if (nx, ny) != (sx, sy):
                    pad.SetSize(VECTOR2I(FromMM(nx), FromMM(ny)))
        r = m.Reference()
        r.SetTextSize(VECTOR2I(FromMM(0.8), FromMM(0.8))); r.SetTextThickness(FromMM(0.12))
        if ref.startswith("H"):
            r.SetVisible(False)
        m.Value().SetVisible(False)
        if ref.startswith("HS"):
            # o TO-220 e parafusado DENTRO do perfil U: o patio do dissipador envolve o transistor de proposito
            for g in list(m.GraphicalItems()):
                if g.GetLayer() in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
                    m.Remove(g)
        board.Add(m); fps[ref] = m
    # --- jumpers de fio (rotas.json): componentes W1, W2... com duas ilhas de 2,0 mm (furo 0,8 mm) ---
    rot = json.loads((HERE / "rotas.json").read_text(encoding="utf-8"))
    for k, j in enumerate(rot.get("jumpers", []), start=1):
        m = pcbnew.FOOTPRINT(board)
        m.SetFPID(pcbnew.LIB_ID("fonte", "Jumper_Fio")); m.SetReference(f"W{k}")
        L = ((j["x2"] - j["x1"]) ** 2 + (j["y2"] - j["y1"]) ** 2) ** 0.5
        m.SetValue(f"fio {L:.1f} mm")
        m.SetDuplicatePadNumbersAreJumpers(True)            # KiCad 10: as duas ilhas sao ligadas pelo fio
        m.SetPosition(mm((j["x1"] + j["x2"]) / 2, (j["y1"] + j["y2"]) / 2))
        board.Add(m)
        for n, (x, y) in enumerate(((j["x1"], j["y1"]), (j["x2"], j["y2"])), start=1):
            p = pcbnew.PAD(m)
            p.SetNumber("1"); p.SetAttribute(pcbnew.PAD_ATTRIB_PTH); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)   # mesmo numero: jumper
            p.SetSize(VECTOR2I(FromMM(2.0), FromMM(2.0))); p.SetDrillSize(VECTOR2I(FromMM(0.8), FromMM(0.8)))
            p.SetLayerSet(pcbnew.PAD.PTHMask())
            m.Add(p); p.SetPosition(mm(x, y))
            if j["net"] in netinfo:
                p.SetNet(netinfo[j["net"]])
        line(j["x1"], j["y1"], j["x2"], j["y2"], pcbnew.F_SilkS, 0.6, parent=m)
        m.Reference().SetTextSize(VECTOR2I(FromMM(0.8), FromMM(0.8))); m.Reference().SetTextThickness(FromMM(0.12))
        m.Value().SetVisible(False)
        fps[f"W{k}"] = m
    # --- referencias onde nao colidem (silk limpo) ---
    boxes = {}
    for ref, m in fps.items():
        bb = m.GetBoundingBox(False, False)
        boxes[ref] = (bb.GetX() / 1e6, bb.GetY() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6)

    def livre(ref, rect):
        x0, y0, x1, y1 = rect
        if x0 < 1.5 or y0 < 1.5 or x1 > W - 1.5 or y1 > H - 1.5:
            return False
        for (sx, sy0, sy1) in PL.SLOTS:
            if x0 < sx + 1.0 and x1 > sx - 1.0 and y0 < sy1 and y1 > sy0:
                return False
        for o, (a0, b0, a1, b1) in boxes.items():
            if o != ref and x0 < a1 + 0.25 and x1 > a0 - 0.25 and y0 < b1 + 0.25 and y1 > b0 - 0.25:
                return False
        return True
    for ref, m in fps.items():
        if ref.startswith("H"):
            continue
        tw, th = 0.75 * len(ref) + 0.3, 1.0
        a0, b0, a1, b1 = boxes[ref]
        cx, cy = (a0 + a1) / 2, (b0 + b1) / 2
        cands = [(cx, b0 - 0.8), (cx, b1 + 0.8), (a0 - tw / 2 - 0.5, cy), (a1 + tw / 2 + 0.5, cy),
                 (a0 + tw / 2, b0 - 0.8), (a1 - tw / 2, b0 - 0.8), (a0 + tw / 2, b1 + 0.8), (a1 - tw / 2, b1 + 0.8),
                 (a0 - tw / 2 - 0.5, b0 + th / 2), (a1 + tw / 2 + 0.5, b0 + th / 2), (a0 - tw / 2 - 0.5, b1 - th / 2),
                 (a1 + tw / 2 + 0.5, b1 - th / 2), (cx, b0 - 1.9), (cx, b1 + 1.9), (cx, cy)]
        pos = next(((x, y) for (x, y) in cands if livre(ref, (x - tw / 2, y - th / 2, x + tw / 2, y + th / 2))), None)
        if pos is None:
            pos = (cx, cy); print("referencia sem lugar livre (fica sobre o corpo):", ref)
        r = m.Reference(); r.SetTextAngleDegrees(0); r.SetPosition(mm(*pos))
        boxes[ref + "#"] = (pos[0] - tw / 2, pos[1] - th / 2, pos[0] + tw / 2, pos[1] + th / 2)

    def poligono(pts):
        poly = pcbnew.SHAPE_POLY_SET(); poly.NewOutline()
        for (x, y) in pts:
            poly.Append(FromMM(x), FromMM(y))
        KEEP.append(poly)
        return poly
    # --- area de regra dos pinos do TO-220 (passo 2,54 mm fixado pelo encapsulamento) ---
    for (x0, y0, x1, y1, _c, refs) in PL.RELAX:
        ra = pcbnew.ZONE(board); ra.SetIsRuleArea(True); ra.SetZoneName("pinos_" + sorted(refs)[0])
        ls = pcbnew.LSET(); ls.AddLayer(pcbnew.B_Cu); ra.SetLayerSet(ls)
        for setter in ("SetDoNotAllowCopperPour", "SetDoNotAllowTracks", "SetDoNotAllowVias", "SetDoNotAllowPads", "SetDoNotAllowFootprints"):
            if hasattr(ra, setter):
                getattr(ra, setter)(False)
        ra.SetOutline(poligono([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])); KEEP.append(ra); board.Add(ra)
    # --- ilhas de terra de sinal (so no controle e na realimentacao; nenhuma malha na potencia) ---
    fpinfo = json.loads((HERE / "fp_info.json").read_text(encoding="utf-8"))
    caixas = PL.ilhas(fpinfo, {r: v[1] for r, v in comps.items()})     # as mesmas caixas usadas pelo roteador
    for (net, refs), (x0, y0, x1, y1) in zip(ILHAS, caixas):
        z = pcbnew.ZONE(board); z.SetLayer(pcbnew.B_Cu); z.SetNet(netinfo[net])
        z.SetZoneName(f"ilha_{net}")
        z.SetMinThickness(FromMM(0.5))
        z.SetThermalReliefGap(FromMM(0.5)); z.SetThermalReliefSpokeWidth(FromMM(0.6))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        try:
            z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        except Exception:
            pass
        z.SetOutline(poligono([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])); KEEP.append(z); board.Add(z)
    # --- trilhas ---
    n = 0
    for t in rot["tracks"]:
        tr = pcbnew.PCB_TRACK(board)
        tr.SetStart(mm(t["x1"], t["y1"])); tr.SetEnd(mm(t["x2"], t["y2"]))
        tr.SetWidth(FromMM(t["w"])); tr.SetLayer(pcbnew.B_Cu)
        if t["net"] in netinfo:
            tr.SetNet(netinfo[t["net"]])
        board.Add(tr); n += 1
    print(f"rotas: {n} trilhas, {len(rot.get('jumpers', []))} jumpers, falhas: {len(rot.get('falhas', []))}")

    # --- textos de seguranca e identificacao (F.SilkS) ---
    def silk(s, x, y, size=0.9, bold=False):
        tt = pcbnew.PCB_TEXT(board); tt.SetText(s); tt.SetPosition(mm(x, y)); tt.SetLayer(pcbnew.F_SilkS)
        tt.SetTextSize(VECTOR2I(FromMM(size), FromMM(size))); tt.SetTextThickness(FromMM(0.15 if bold else 0.12)); board.Add(tt)

    def pad_xy(ref, num):
        x, y, r = POS[ref]
        info = json.loads((HERE / "fp_info.json").read_text(encoding="utf-8"))
        return PL.pad_abs(comps[ref][1], x, y, r, info)[num]
    jx, jy = pad_xy("J1", "1"); silk("L", jx + 3.8, jy, 1.2, True)
    jx, jy = pad_xy("J1", "2"); silk("N", jx + 3.8, jy, 1.2, True)
    jx, jy = pad_xy("J2", "1"); silk("+12V", jx - 6.5, jy, 1.2, True)
    jx, jy = pad_xy("J2", "2"); silk("0V", jx - 5.5, jy, 1.2, True)
    x, y, _ = POS["F1"]; silk("T2A 300V", x, y - 2.54, 0.7)          # dentro do contorno do porta-fusivel
    x, y, _ = POS["C1"]; silk("450V", x - 3.5, y + 1.0, 0.8, True); silk("DESCARREGAR", x - 3.5, y + 2.4, 0.6)   # dentro do contorno do C1
    silk("PRIMARIO - ALTA TENSAO", 13.0, 2.2, 0.9, True)
    silk("SECUNDARIO 12V", 92.0, 2.2, 1.0, True)
    silk("FLYBACK 12V 3A UC3845 - IFSC EPO II - REV B5 14/12/2026", 74.0, H - 1.6, 0.7)
    pcbnew.SaveBoard(str(out), board)
    print("ok:", out.name, len(fps), "footprints", len(netinfo), "redes")
    try:
        b2 = pcbnew.LoadBoard(str(out))
        pcbnew.ZONE_FILLER(b2).Fill(b2.Zones())
        pcbnew.SaveBoard(str(out), b2)
        print("ilhas preenchidas")
    except Exception as e:
        print("ilhas nao preenchidas:", e)


if __name__ == "__main__":
    build()
