"""Trata as fotos do protótipo montado para o relatório e para o guia de ensaio.

Entrada: originais/placa_topo_*.webp e originais/placa_cobre_*.webp (fotos como vieram do celular).
Saída (06_Relatorio/assets/): foto_prototipo_topo.jpg, foto_prototipo_cobre.jpg (endireitadas e recortadas),
foto_prototipo_blocos.jpg (blocos identificados) e foto_prototipo_pontos_teste.jpg (TP1 a TP11 marcados).

Cada foto é endireitada por uma homografia ajustada a pontos de coordenada conhecida na placa (furos de fixação,
pontos de teste e ilhas vazias), lidos na foto com uma grade ampliada. As coordenadas em mm são as do
fonte_flyback_12V3A.kicad_pcb (rev. B5). Para uma foto nova: trocar o arquivo e reler os pontos em REFS.

Uso (precisa de Pillow e numpy; no Windows deste projeto eles estão no WSL):
    wsl python3 08_Montagem/fotos/trata_fotos.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

AQUI = Path(__file__).resolve().parent
SAIDA = AQUI.parent.parent / "06_Relatorio" / "assets"
ESC = 12.0          # px por mm na imagem de saída (a foto original tem ≈ 5,7 a 6,4 px/mm)
LARG, ALT = 110.0, 100.0   # contorno da placa no KiCad, mm

# (x, y) em mm na placa -> (coluna, linha) em pixels na foto original
REFS_TOPO = {
    "H1": ((4.0, 4.0), (198.4, 502.0)), "H3": ((26.0, 96.0), (307.3, 1016.6)), "H4": ((84.0, 96.0), (642.5, 1019.5)),
    "TP10": ((95.75, 97.75), (713.0, 1032.0)), "TP7": ((68.9, 76.0), (553.0, 898.8)), "TP11": ((85.0, 78.75), (646.4, 916.8)),
    "TP6": ((57.3, 68.8), (483.8, 855.3)), "TP5": ((58.75, 60.9), (492.9, 809.3)), "TP8": ((27.0, 47.5), (317.3, 735.3)),
    "TP4": ((33.6, 42.0), (353.9, 704.0)), "CX1.2b": ((27.5, 64.5), (316.0, 832.4)),
    "CY1.1": ((69.0, 10.5), (547.9, 535.3)), "CY1.2": ((79.0, 10.5), (603.4, 533.0)),
}
REFS_COBRE = {
    "H1": ((4.0, 4.0), (908.0, 818.0)), "H2": ((106.0, 4.0), (902.0, 213.0)), "H3": ((26.0, 96.0), (347.0, 705.7)),
    "H4": ((84.0, 96.0), (349.5, 331.8)), "T1.11": ((62.5, 50.0), (641.4, 469.4)), "T1.12": ((85.5, 50.0), (639.9, 328.4)),
    "T1.10": ((85.5, 25.0), (787.1, 332.1)), "CY1.2": ((79.0, 10.5), (871.1, 373.1)), "TP7": ((68.9, 76.0), (477.6, 428.4)),
}

# pontos de teste (mm) e o que se mede em cada um
TPS = {"TP1": (35.5, 3.5, "BULK"), "TP2": (55.5, 28.0, "DRENO"), "TP3": (42.3, 25.9, "SW"), "TP4": (33.6, 42.0, "GATE"),
       "TP5": (58.75, 60.9, "VCC"), "TP6": (57.3, 68.8, "VREF"), "TP7": (68.9, 76.0, "COMP"), "TP8": (27.0, 47.5, "CS"),
       "TP9": (32.6, 35.5, "PGND"), "TP10": (95.75, 97.75, "VO"), "TP11": (85.0, 78.75, "SGND")}


def homografia(orig, dest):
    """Mínimos quadrados (DLT): orig (mm) -> dest (px)."""
    a = []
    for (x, y), (u, v) in zip(orig, dest):
        a.append([x, y, 1, 0, 0, 0, -u * x, -u * y, -u])
        a.append([0, 0, 0, x, y, 1, -v * x, -v * y, -v])
    _, _, vt = np.linalg.svd(np.array(a, float))
    return vt[-1].reshape(3, 3)


def aplica(h, p):
    q = h @ np.array([p[0], p[1], 1.0])
    return q[0] / q[2], q[1] / q[2]


def ajusta(refs, nome):
    h = homografia([v[0] for v in refs.values()], [v[1] for v in refs.values()])
    res = [np.hypot(*(np.array(aplica(h, mm)) - np.array(px))) for mm, px in refs.values()]
    print(f"{nome}: {len(refs)} pontos, resíduo médio {np.mean(res):.1f} px, máximo {max(res):.1f} px "
          f"({max(refs, key=lambda k: np.hypot(*(np.array(aplica(h, refs[k][0])) - np.array(refs[k][1]))))})")
    return h


def endireita(foto, h, margens, espelha=False):
    """margens = (esq, cima, dir, baixo) em mm além do contorno. espelha=True: vista por baixo (x invertido)."""
    me, mc, md, mb = margens
    w, alt = round((LARG + me + md) * ESC), round((ALT + mc + mb) * ESC)
    if espelha:      # u cresce com x decrescente
        a = np.array([[-1 / ESC, 0, LARG + me], [0, 1 / ESC, -mc], [0, 0, 1]])
    else:
        a = np.array([[1 / ESC, 0, -me], [0, 1 / ESC, -mc], [0, 0, 1]])
    m = h @ a
    m = m / m[2, 2]
    im = Image.open(foto).convert("RGB")
    return im.transform((w, alt), Image.PERSPECTIVE, tuple(m.flatten()[:8]), resample=Image.BICUBIC, fillcolor=(235, 235, 235))


def realca(im, fundo=None):
    """Balanço de branco pelo fundo (mesa), níveis, um pouco de cor e nitidez."""
    a = np.asarray(im).astype(float)
    if fundo is not None:
        x0, y0, x1, y1 = fundo
        ref = np.median(a[y0:y1, x0:x1].reshape(-1, 3), axis=0)
        a *= ref.mean() / ref          # neutraliza a cor da mesa
    lo, hi = np.percentile(a, 0.6), np.percentile(a, 99.6)
    a = np.clip((a - lo) / (hi - lo), 0, 1) ** 0.92 * 255
    im = Image.fromarray(a.astype(np.uint8))
    im = ImageEnhance.Color(im).enhance(1.12)
    return im.filter(ImageFilter.UnsharpMask(radius=2.2, percent=70, threshold=2))


def fonte(tam, negrito=True):
    for p in ("/mnt/c/Windows/Fonts/segoeuib.ttf" if negrito else "/mnt/c/Windows/Fonts/segoeui.ttf",
              "C:/Windows/Fonts/segoeuib.ttf" if negrito else "C:/Windows/Fonts/segoeui.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, tam)
    return ImageFont.load_default()


def etiqueta(d, xy, texto, f, alvo=None, cor=(20, 20, 20), fundo=(255, 255, 255), borda=(20, 20, 20)):
    """Caixa de texto centrada em xy, com linha até o alvo (px)."""
    linhas = texto.split("\n")
    larg = max(d.textlength(t, font=f) for t in linhas)
    hl = f.size + 4
    w, h = larg + 16, hl * len(linhas) + 10
    x0, y0 = xy[0] - w / 2, xy[1] - h / 2
    if alvo is not None:
        d.line([xy, alvo], fill=(255, 255, 255), width=6)
        d.line([xy, alvo], fill=borda, width=3)
        d.ellipse([alvo[0] - 6, alvo[1] - 6, alvo[0] + 6, alvo[1] + 6], fill=borda, outline=(255, 255, 255), width=2)
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=7, fill=fundo, outline=borda, width=2)
    for i, t in enumerate(linhas):
        d.text((xy[0] - d.textlength(t, font=f) / 2, y0 + 4 + i * hl), t, fill=cor, font=f)


# blocos identificados na foto de cima: número -> (x, y em mm de onde a peça APARECE na foto, legenda)
BLOCOS = [
    (1, (4.5, 94.5), "J1, entrada da rede"), (2, (1.0, 87.0), "F1, fusível"), (3, (16.0, 90.0), "RT1, NTC"),
    (4, (9.0, 74.0), "RV1, varistor"), (5, (10.0, 65.0), "CX1, capacitor X2"), (6, (7.5, 42.5), "L1, choke de modo comum"),
    (7, (14.0, 30.0), "CX2, capacitor X2"), (8, (14.5, 17.0), "BR1, ponte retificadora"), (9, (24.0, 3.0), "C1, capacitor de bulk"),
    (10, (52.0, -4.5), "C2, R5/R6 e D2, grampo RCD"), (11, (45.0, 33.5), "Q1 no dissipador"), (12, (76.0, 33.5), "T1, transformador"),
    (13, (108.0, 22.5), "D1 no dissipador"), (14, (93.5, 5.5), "R15 e C9, amortecedor do D1"), (15, (107.0, 56.5), "C10 a C12, banco de saída"),
    (16, (102.0, 80.0), "L2, indutor do pós-filtro"), (17, (94.0, 92.5), "C13"), (18, (105.5, 92.0), "J2, saída de 12 V"),
    (19, (40.5, 59.0), "U1, UC3845"), (20, (64.5, 57.5), "C5, capacitor do VCC"), (21, (74.5, 71.5), "U3, optoacoplador"),
    (22, (95.0, 64.0), "U2 (TL431) e C14, realimentação"),
]
# onde escrever cada ponto de teste (deslocamento da etiqueta em mm) e se ele fica encoberto na foto
TP_ETIQ = {"TP1": (9, -9, True), "TP2": (10, -7, True), "TP3": (-4, -11, True), "TP9": (-13, -3, False), "TP4": (-13, 2, False),
           "TP8": (-12, 6, False), "TP5": (11, -5, False), "TP6": (4, 8, False), "TP7": (-6, 9, False), "TP11": (-9, 8, False),
           "TP10": (-14, -2, False)}


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    topo_src = sorted((AQUI / "originais").glob("placa_topo_*.webp"))[-1]
    cobre_src = sorted((AQUI / "originais").glob("placa_cobre_*.webp"))[-1]

    # ---------- face dos componentes ----------
    ht = ajusta(REFS_TOPO, "topo")
    mt = (8.0, 17.5, 17.0, 5.0)       # L1 passa da borda esquerda; C1 e C2, da de cima; o dissipador do D1, da direita
    topo = realca(endireita(topo_src, ht, mt), fundo=(700, 10, 1100, 110))
    topo.save(SAIDA / "foto_prototipo_topo.jpg", quality=90)
    print("ok: foto_prototipo_topo.jpg", topo.size)

    def px(x, y):
        return ((x + mt[0]) * ESC, (y + mt[1]) * ESC)

    # blocos numerados (a legenda vai na legenda da figura, no relatório)
    im = topo.copy()
    d = ImageDraw.Draw(im)
    f = fonte(30)
    for n, (x, y), _ in BLOCOS:
        cx, cy = px(x, y)
        r = 25
        d.ellipse([cx - r - 3, cy - r - 3, cx + r + 3, cy + r + 3], fill=(255, 255, 255))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(17, 17, 17))
        t = str(n)
        caixa = d.textbbox((0, 0), t, font=f)
        d.text((cx - (caixa[0] + caixa[2]) / 2, cy - (caixa[1] + caixa[3]) / 2), t, fill=(255, 255, 255), font=f)
    im.save(SAIDA / "foto_prototipo_blocos.jpg", quality=90)
    print("ok: foto_prototipo_blocos.jpg", im.size)
    (AQUI / "legenda_blocos.txt").write_text(" · ".join(f"{n} {t}" for n, _, t in BLOCOS) + "\n", encoding="utf-8")

    # pontos de teste
    im = topo.copy()
    d = ImageDraw.Draw(im)
    f = fonte(26)
    for nome, (x, y, sinal) in TPS.items():
        dx, dy, encoberto = TP_ETIQ[nome]
        cor = (180, 30, 30) if nome in ("TP1", "TP2", "TP3", "TP4", "TP5", "TP6", "TP7", "TP8", "TP9") else (20, 80, 170)
        alvo = px(x, y)
        d.ellipse([alvo[0] - 13, alvo[1] - 13, alvo[0] + 13, alvo[1] + 13], outline=(255, 255, 255), width=7)
        d.ellipse([alvo[0] - 13, alvo[1] - 13, alvo[0] + 13, alvo[1] + 13], outline=cor, width=4)
        etiqueta(d, px(x + dx, y + dy), f"{nome}  {sinal}" + ("\n(encoberto na foto)" if encoberto else ""), f, alvo=alvo, cor=cor, borda=cor)
    im.save(SAIDA / "foto_prototipo_pontos_teste.jpg", quality=90)
    print("ok: foto_prototipo_pontos_teste.jpg", im.size)

    # ---------- face do cobre (vista por baixo: x invertido, como na figura da face de cobre) ----------
    hc = ajusta(REFS_COBRE, "cobre")
    mcb = (0.5, 3.2, 3.6, 4.0)        # esq = lado x = 110 (dedos de fora), dir = lado x = 0
    cobre = realca(endireita(cobre_src, hc, mcb, espelha=True))
    cobre.save(SAIDA / "foto_prototipo_cobre.jpg", quality=90)
    print("ok: foto_prototipo_cobre.jpg", cobre.size)


if __name__ == "__main__":
    main()
