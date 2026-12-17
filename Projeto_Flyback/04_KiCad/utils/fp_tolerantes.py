"""Gera em fonte.pretty os footprints "tolerantes" da rev. B3 (pecas em maos com passo ainda nao medido):
  - Choke_CM_17x19_ilhas_largas: choke de modo comum de corpo 17 x 19 mm (pinos 10 x 12,5 mm nominais); ilhas de
    5,1 x 4,0 mm aceitam pinos de 8 a 12 mm (entre enrolamentos) por 9,5 a 15,5 mm (ao longo do enrolamento): furar
    onde o pino cair. Contorno de 19,5 x 19,5 mm (o corpo cabe nos dois sentidos).
  - C_Rect_*_ou_P*: capacitor de filme com uma segunda ilha "2" no passo alternativo (ligada a primeira por trilha).
Trabalha no texto dos .kicad_mod (um bloco por filho do footprint); nao precisa do pcbnew.
Uso: python utils/fp_tolerantes.py  (a partir de 04_KiCad)
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
LIBROOT = Path(r"C:\Program Files\KiCad\10.0\share\kicad\footprints")
DEST = HERE / "fonte.pretty"


def le(arq):
    s = arq.read_text(encoding="utf-8").rstrip()
    assert s.endswith(")")
    partes = re.split(r"\n\t(?=\()", s[:-1].rstrip())
    return partes[0], partes[1:]                      # cabecalho '(footprint "nome"', filhos


def grava(nome, filhos, descr):
    out = []
    for f in filhos:
        if f.startswith("(descr "):
            f = '(descr "%s")' % descr
        if f.startswith('(property "Value"'):
            f = re.sub(r'\(property "Value" "[^"]*"', '(property "Value" "%s"' % nome, f)
        out.append(f)
    (DEST / f"{nome}.kicad_mod").write_text('(footprint "%s"\n\t' % nome + "\n\t".join(out) + "\n)\n", encoding="utf-8")


def ret(x0, y0, x1, y1, camada, w):
    return ('(fp_rect\n\t\t(start %g %g)\n\t\t(end %g %g)\n\t\t(stroke\n\t\t\t(width %g)\n\t\t\t(type solid)\n\t\t)\n\t\t(fill no)\n'
            '\t\t(layer "%s")\n\t)' % (x0, y0, x1, y1, w, camada))


def linha(x0, y0, x1, y1, camada, w):
    return ('(fp_line\n\t\t(start %g %g)\n\t\t(end %g %g)\n\t\t(stroke\n\t\t\t(width %g)\n\t\t\t(type solid)\n\t\t)\n'
            '\t\t(layer "%s")\n\t)' % (x0, y0, x1, y1, w, camada))


def ilha(num, forma, x, y, sx, sy, furo):
    rr = "\n\t\t(roundrect_rratio 0.25)" if forma == "roundrect" else ""
    return ('(pad "%s" thru_hole %s\n\t\t(at %g %g)\n\t\t(size %g %g)\n\t\t(drill %g)\n\t\t(layers "*.Cu" "*.Mask")\n'
            '\t\t(remove_unused_layers no)%s\n\t)' % (num, forma, x, y, sx, sy, furo, rr))


def e_grafico(f, camadas):
    return f.startswith(("(fp_line", "(fp_rect", "(fp_circle", "(fp_poly", "(fp_arc")) and any('(layer "%s")' % c in f for c in camadas)


def insere(filhos, novos):
    """novos graficos antes das ilhas; novas ilhas depois da ultima ilha"""
    i = next(k for k, f in enumerate(filhos) if f.startswith("(pad "))
    j = max(k for k, f in enumerate(filhos) if f.startswith("(pad ")) + 1
    graf = [n for n in novos if not n.startswith("(pad ")]; pads = [n for n in novos if n.startswith("(pad ")]
    return filhos[:i] + graf + filhos[i:j] + pads + filhos[j:]


def cap(lib, nome, novo, passo2, corpo2, descr):
    """corpo2 = (comprimento, largura) do corpo no passo alternativo"""
    _, filhos = le(LIBROOT / f"{lib}.pretty" / f"{nome}.kicad_mod")
    p2 = next(f for f in filhos if f.startswith('(pad "2"'))
    passo = float(re.search(r"\(at ([-\d.]+)", p2).group(1)); tam = float(re.search(r"\(size ([-\d.]+)", p2).group(1))
    crt = next(f for f in filhos if e_grafico(f, ("F.CrtYd",)))
    x0, y0 = map(float, re.search(r"\(start ([-\d.]+) ([-\d.]+)\)", crt).groups()); x1, y1 = map(float, re.search(r"\(end ([-\d.]+) ([-\d.]+)\)", crt).groups())
    assert sum(1 for f in filhos if e_grafico(f, ("F.CrtYd",))) == 1 and crt.startswith("(fp_rect")
    L2, W2 = corpo2
    xa = min(x0, passo2 / 2 - L2 / 2 - 0.25); xb = max(passo2 + tam / 2 + 0.55, passo2 / 2 + L2 / 2 + 0.25)
    filhos = [f for f in filhos if not e_grafico(f, ("F.CrtYd",))]
    xd = passo2 / 2 + L2 / 2; ys = min(W2 / 2, y1 - 0.15)
    novos = [ret(xa, y0, xb, y1, "F.CrtYd", 0.05),
             linha(xd - 2.0, -ys, xd, -ys, "F.SilkS", 0.12), linha(xd - 2.0, ys, xd, ys, "F.SilkS", 0.12), linha(xd, -ys, xd, ys, "F.SilkS", 0.12),
             p2.replace("(at %g 0)" % passo, "(at %g 0)" % passo2)]
    assert novos[-1] != p2
    grava(novo, insere(filhos, novos), descr)
    print(novo, "passos", passo, passo2, "contorno x", round(xa, 2), round(xb, 2), "y", y0, y1)


def choke():
    _, filhos = le(DEST / "Choke_Schaffner_RN214_Furo1.3.kicad_mod")
    filhos = [f for f in filhos if not e_grafico(f, ("F.CrtYd", "F.SilkS", "F.Fab")) and not f.startswith(("(pad ", "(model "))]
    cx, cy, a = 6.25, 5.0, 9.5            # centro dos 4 pinos; meio lado do envelope (19 x 19: corpo 17 x 19 nos dois sentidos)
    novos = [ret(cx - a - 0.25, cy - a - 0.25, cx + a + 0.25, cy + a + 0.25, "F.CrtYd", 0.05),
             ret(cx - a, cy - a, cx + a, cy + a, "F.Fab", 0.1),
             ret(cx - a - 0.12, cy - a - 0.12, cx + a + 0.12, cy + a + 0.12, "F.SilkS", 0.12),
             linha(cx - a - 0.5, cy - a - 0.5, cx - a - 0.5, cy - a + 2.5, "F.SilkS", 0.12)]   # marca do pino 1
    pads = [ilha(n, "rect" if n == "1" else "roundrect", x, y, 5.1, 4.0, 1.3) for n, x, y in (("1", 0, 0), ("2", 12.5, 0), ("3", 0, 10), ("4", 12.5, 10))]
    k = next(i for i, f in enumerate(filhos) if f.startswith("(embedded_fonts"))
    modelo = ('(model "${KIPRJMOD}/fonte.3dshapes/Choke_CM_17x19.wrl"\n\t\t(offset\n\t\t\t(xyz 0 0 0)\n\t\t)\n\t\t(scale\n\t\t\t(xyz 1 1 1)\n\t\t)\n'
              '\t\t(rotate\n\t\t\t(xyz 0 0 0)\n\t\t)\n\t)')
    filhos = filhos[:k] + novos + pads + filhos[k:] + [modelo]
    grava("Choke_CM_17x19_ilhas_largas", filhos,
          "Choke de modo comum, corpo 17 x 19 mm (UU10,5), pinos 10 x 12,5 mm nominais; ilhas largas de 5,1 x 4,0 mm "
          "aceitam 8 a 12 mm por 9,5 a 15,5 mm: furar onde o pino cair")
    print("Choke_CM_17x19_ilhas_largas")


choke()
cap("Capacitor_THT", "C_Rect_L18.0mm_W8.0mm_P15.00mm_FKS3_FKP3", "C_Rect_L18.0mm_W8.0mm_P15.00mm_ou_P22.50mm", 22.5, (26.5, 8.5),
    "Capacitor X2 de filme: passo 15 mm (corpo 18 x 8) ou 22,5 mm (corpo 26,5 x 8,5); a ilha 2 repete no passo alternativo")
cap("Capacitor_THT", "C_Rect_L13.0mm_W6.0mm_P10.00mm_FKS3_FKP3_MKS4", "C_Rect_L13.0mm_W6.0mm_P10.00mm_ou_P15.00mm", 15.0, (18.0, 6.0),
    "Capacitor X2 de filme: passo 10 mm (corpo 13 x 6) ou 15 mm (corpo 18 x 6); a ilha 2 repete no passo alternativo")
cap("Capacitor_THT", "C_Rect_L18.0mm_W5.0mm_P15.00mm_FKS3_FKP3", "C_Rect_L18.0mm_W5.0mm_P15.00mm_ou_P20.00mm", 20.0, (23.0, 5.0),
    "Capacitor de filme de alta tensao: passo 15 mm (corpo 18) ou 20 mm (corpo 23); a ilha 2 repete no passo alternativo")


def dissipador():
    """FK 224 SA 220: o footprint da biblioteca aponta para um modelo STEP que nao vem com o KiCad; copia com modelo proprio"""
    _, filhos = le(LIBROOT / "Heatsink.pretty" / "Heatsink_Fischer_FK224xx2201_25x8.3mm.kicad_mod")
    filhos = [f for f in filhos if not f.startswith("(model ")]
    filhos.append('(model "${KIPRJMOD}/fonte.3dshapes/Dissipador_FK224.wrl"\n\t\t(offset\n\t\t\t(xyz 0 0 0)\n\t\t)\n\t\t(scale\n\t\t\t(xyz 1 1 1)\n\t\t)\n'
                  '\t\t(rotate\n\t\t\t(xyz 0 0 0)\n\t\t)\n\t)')
    grava("Dissipador_FK224_SA220", filhos, "Fischer FK 224 SA 220 1 (perfil U de 25 x 8,3 mm, 18 K/W, 2 pinos de solda a 23,8 mm), com modelo 3D proprio")
    print("Dissipador_FK224_SA220")


dissipador()


def toroide():
    """L2 enrolado em toroide T80-26 (21 x 7 mm; ~22 x 8,5 mm com o fio 20 AWG), em pe e atravessado: mesmas ilhas do radial
    de passo 5 mm (uma ponta do fio sai por cada face do nucleo). O toroide fica com o centro a 6,5 mm das ilhas (eixo y do
    footprint); o contorno completo (23,5 x 9,5 mm) vai na serigrafia e o de montagem (F.CrtYd) so cobre a parte baixa,
    onde ele fica a menos de ~1,5 mm da placa: fora dela passa por cima dos terminais das pecas deitadas."""
    _, filhos = le(LIBROOT / "Inductor_THT.pretty" / "L_Radial_D9.5mm_P5.00mm_Fastron_07HVP.kicad_mod")
    filhos = [f for f in filhos if not e_grafico(f, ("F.CrtYd", "F.SilkS", "F.Fab")) and not f.startswith("(model ")]
    cx, cy, e, r = 2.5, 6.5, 4.75, 11.75           # centro do toroide, meia espessura e raio (com folga)
    novos = [ret(cx - e + 0.25, cy - r, cx + e - 0.35, cy + 5.5, "F.CrtYd", 0.05),
             ret(cx - e, cy - r, cx + e, cy + r, "F.Fab", 0.1),
             ret(cx - e, cy - r, cx + e, cy + r, "F.SilkS", 0.12),
             linha(cx, cy - r, cx, cy + r, "F.Fab", 0.1)]
    modelo = ('(model "${KIPRJMOD}/fonte.3dshapes/L_Toroide_T80_em_pe.wrl"\n\t\t(offset\n\t\t\t(xyz 0 0 0)\n\t\t)\n\t\t(scale\n\t\t\t(xyz 1 1 1)\n\t\t)\n'
              '\t\t(rotate\n\t\t\t(xyz 0 0 0)\n\t\t)\n\t)')
    grava("L_Toroide_T80_em_pe_P5.00mm", insere(filhos, novos) + [modelo],
          "Indutor em toroide T80 (21 x 7 mm), 9 espiras de 20 AWG, em pe; ilhas de passo 5 mm, centro do toroide a 6,5 mm delas; "
          "contorno de 23,5 x 9,5 mm")
    print("L_Toroide_T80_em_pe_P5.00mm")


toroide()
