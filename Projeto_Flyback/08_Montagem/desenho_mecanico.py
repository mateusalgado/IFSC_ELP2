"""Desenhos do manual de montagem mecanica (rev. B1): vista superior da placa com furos/fendas/dissipadores,
chapa de base e vista lateral do conjunto. Coordenadas da placa em mm a partir do canto superior esquerdo,
olhando pelo lado dos componentes (mesma orientacao da serigrafia: "PRIMARIO" em cima a esquerda).
Os dados vem de 04_KiCad/fonte_flyback_12V3A.kicad_pcb (posicoes extraidas com pcbnew em 28/11/2026).
Uso (WSL): python3 08_Montagem/desenho_mecanico.py  ->  08_Montagem/assets/mec_*.png
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                       # noqa: E402
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch  # noqa: E402

OUT = Path(__file__).resolve().parent / "assets"
OUT.mkdir(exist_ok=True)
W, H = 110.0, 100.0                                    # placa
FUROS = {"H1": (4.0, 4.0), "H2": (106.0, 4.0), "H3": (26.1, 96.0), "H4": (84.0, 96.0)}
FENDAS = [(73.3, 74.5, 6.0, 54.0), (73.3, 74.5, 64.0, 78.0)]     # x0, x1, y0, y1 (fresar 1,2 mm)
HS = {"HS1 (Q1)": (52.0, 23.1, 46.9, 44.3, 52.7, 22.45, 47.55), "HS2 (D1)": (92.5, 15.64, 39.44, 91.8, 100.2, 14.99, 40.09)}
# patas: x, y1, y2; contorno (camada F.Fab do footprint Fischer FK224xx2201): x0, x1, y0, y1
SEMI = {"Q1": (48.6, [32.46, 35.0, 37.54]), "D1": (95.8, [25.0, 27.54, 30.08])}
T1_PINOS = [(62.5, y) for y in (25, 30, 35, 40, 45, 50)] + [(85.5, y) for y in (25, 30, 35, 40, 45, 50)]
GRANDES = {"C1": ("c", 33.3, 17.25, 9.0, "Ø18 × 40"), "C10": ("c", 106.0 - 2.5, 47.0, 5.0, ""), "C11": ("c", 103.5, 57.6, 5.0, ""),
           "C12": ("c", 103.5, 68.2, 5.0, ""), "C13": ("c", 93.0, 95.5, 5.0, "")}
BORNES = {"J1 (rede)": (1.4, 87.9, 10.9, 11.3), "J2 (12 V)": (98.2, 84.8, 10.9, 11.3)}
L1 = (1.2, 37.7, 23.6, 16.1)
T1 = (57.5, 21.0, 33.1, 33.1)
CINZA, PRETO = "#555b63", "#111111"


def cota(ax, x0, y0, x1, y1, txt, off=0.0, horiz=True, fs=7):
    if horiz:
        ax.annotate("", (x0, y0 + off), (x1, y1 + off), arrowprops=dict(arrowstyle="<->", lw=0.6, color=CINZA))
        ax.text((x0 + x1) / 2, y0 + off - 1.2, txt, ha="center", va="bottom", fontsize=fs, color=CINZA)
    else:
        ax.annotate("", (x0 + off, y0), (x1 + off, y1), arrowprops=dict(arrowstyle="<->", lw=0.6, color=CINZA))
        ax.text(x0 + off - 1.0, (y0 + y1) / 2, txt, ha="right", va="center", fontsize=fs, color=CINZA, rotation=90)


def vista_superior():
    fig, ax = plt.subplots(figsize=(8.2, 7.8))
    ax.add_patch(Rectangle((0, 0), W, H, fill=False, lw=1.4, ec=PRETO))
    # barreira primario x secundario
    ax.axvspan(73.3, 74.5, color="#e8e8ea", zorder=0)
    ax.text(36, 50, "PRIMÁRIO\n(rede, até 370 V)", ha="center", va="center", fontsize=9, color="#b0b4ba", weight="bold")
    ax.text(88, 88, "SECUNDÁRIO\n12 V", ha="center", va="center", fontsize=9, color="#b0b4ba", weight="bold")
    for (x0, x1, y0, y1) in FENDAS:
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=PRETO, ec=PRETO))
    ax.annotate("fendas 1,2 mm\n(48 mm e 14 mm)", (74.5, 71), (78, 66), fontsize=7, color=PRETO,
                arrowprops=dict(arrowstyle="->", lw=0.6))
    # furos de fixacao
    for n, (x, y) in FUROS.items():
        ax.add_patch(Circle((x, y), 1.6, fc="white", ec=PRETO, lw=1.2))
        ax.add_patch(Circle((x, y), 3.5, fill=False, ec=CINZA, lw=0.5, ls="--"))
        ax.text(x + (4.5 if x < 55 else -4.5), y + (0.0), f"{n}\n({x:g}; {y:g})", fontsize=7,
                ha="left" if x < 55 else "right", va="center")
    # dissipadores (contorno 25 x 8,3 mm, patas de solda Ø 2,0 mm)
    for n, (x, ya, yb, x0, x1, y0, y1) in HS.items():
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="#d9dadd", ec=PRETO, lw=0.9))
        for yy in (ya, yb):
            ax.add_patch(Circle((x, yy), 1.0, fc=PRETO))
        ax.text((x0 + x1) / 2, y0 - 1.0, n, ha="center", va="bottom", fontsize=7.5, weight="bold")
        xc = x0 - 2.5 if n.startswith("HS2") else x1 + 2.5
        cota(ax, xc, ya, xc, yb, f"patas {abs(yb - ya):.1f}", horiz=False, off=0, fs=6.5)
    for n, (x, ys) in SEMI.items():
        for yy in ys:
            ax.add_patch(Circle((x, yy), 0.65, fc="white", ec=PRETO, lw=0.7))
        ax.text(x, ys[0] - 1.2 if n == "Q1" else ys[-1] + 1.2, n, ha="center", va="bottom" if n == "Q1" else "top", fontsize=7)
    # T1
    ax.add_patch(Rectangle(T1[:2], T1[2], T1[3], fill=False, ec=PRETO, lw=0.9, ls="-"))
    for (x, y) in T1_PINOS:
        ax.add_patch(Circle((x, y), 0.6, fc="white", ec=PRETO, lw=0.7))
    ax.text(T1[0] + T1[2] / 2, T1[1] + T1[3] + 1.2, "T1 – carretel 12 pinos (fileiras a 23 mm, passo 5 mm)", ha="center", va="top", fontsize=7)
    cota(ax, 62.5, 18.5, 85.5, 18.5, "23,0", fs=6.5)
    # grandes / pesados
    ax.add_patch(Circle((33.3, 17.25), 9.0, fill=False, ec=PRETO, lw=0.9))
    ax.text(33.3, 17.25, "C1\nØ18 × 40", ha="center", va="center", fontsize=7)
    for n in ("C10", "C11", "C12"):
        _, x, y, r, _ = GRANDES[n]
        ax.add_patch(Circle((106.0 - 2.5, y), 5.0, fill=False, ec=CINZA, lw=0.6))
    ax.add_patch(Rectangle(L1[:2], L1[2], L1[3], fill=False, ec=PRETO, lw=0.9))
    ax.text(L1[0] + L1[2] / 2, L1[1] + L1[3] / 2, "L1 (choke)", ha="center", va="center", fontsize=7)
    for n, (x, y, w, h) in BORNES.items():
        ax.add_patch(Rectangle((x, y), w, h, fc="#c9e7c9", ec=PRETO, lw=0.8))
        ax.text(x + w / 2, y - 0.8, n, ha="center", va="bottom", fontsize=7, weight="bold")
    ax.annotate("cabo da rede", (1.4, 93.5), (-12, 93.5), fontsize=7, va="center", arrowprops=dict(arrowstyle="<-", lw=0.8))
    ax.annotate("cabo 12 V", (109.1, 90.4), (122, 90.4), fontsize=7, va="center", ha="right", arrowprops=dict(arrowstyle="<-", lw=0.8))
    # cotas gerais
    cota(ax, 0, -4, W, -4, "110,0")
    cota(ax, -5, 0, -5, H, "100,0", horiz=False)
    ax.set_xlim(-14, 124)
    ax.set_ylim(106, -10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Vista superior (lado dos componentes) – cotas em mm a partir do canto superior esquerdo", fontsize=9)
    fig.tight_layout()
    fig.savefig(OUT / "mec_vista_superior.png", dpi=200)
    plt.close(fig)


def chapa_base():
    B, BW, BH = 10.0, W + 20.0, H + 20.0                # margem de 10 mm em volta da placa
    fig, ax = plt.subplots(figsize=(7.6, 7.0))
    ax.add_patch(FancyBboxPatch((0, 0), BW, BH, boxstyle="round,pad=0,rounding_size=4", fill=False, lw=1.4, ec=PRETO))
    ax.add_patch(Rectangle((B, B), W, H, fill=False, lw=0.7, ec=CINZA, ls="--"))
    ax.text(B + W / 2, B + H / 2, "projeção da placa\n110 × 100", ha="center", va="center", fontsize=8, color=CINZA)
    for n, (x, y) in FUROS.items():
        ax.add_patch(Circle((x + B, y + B), 1.6, fc="white", ec=PRETO, lw=1.2))
        ax.text(x + B + (3 if x < 55 else -3), y + B + 3.2, f"Ø3,2 ({x + B:g}; {y + B:g})", fontsize=7,
                ha="left" if x < 55 else "right")
    pes = [(6, 6), (BW - 6, 6), (6, BH - 6), (BW - 6, BH - 6)]
    for (x, y) in pes:
        ax.add_patch(Circle((x, y), 4.0, fill=False, ec=CINZA, lw=0.6, ls=":"))
    ax.text(12, BH - 6, "pé de borracha (4×)", fontsize=6.5, color=CINZA, ha="left", va="center")
    # passa-cabos (abracadeira) junto aos bornes: 2 furos Ø4 por cabo, 8 mm entre centros
    for (x, y, lbl) in [(4.0, B + 89.5, "rede"), (BW - 4.0, B + 86.4, "12 V")]:
        for dy in (-4.0, 4.0):
            ax.add_patch(Circle((x, y + dy), 2.0, fc="white", ec=PRETO, lw=1.0))
        ax.text(x + (3.5 if x < 60 else -3.5), y, f"Ø4 ×2\n({x:g}; {y - 4:g}/{y + 4:g})\nabraçadeira – {lbl}", fontsize=6.5,
                ha="left" if x < 60 else "right", va="center")
    cota(ax, 0, -4, BW, -4, f"{BW:.0f}")
    cota(ax, -5, 0, -5, BH, f"{BH:.0f}", horiz=False)
    ax.set_xlim(-12, BW + 6)
    ax.set_ylim(BH + 6, -10)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Chapa de base (acrílico ou fenolite 3 mm) – furação, cotas em mm", fontsize=9)
    fig.tight_layout()
    fig.savefig(OUT / "mec_chapa_base.png", dpi=200)
    plt.close(fig)


def vista_lateral():
    fig, ax = plt.subplots(figsize=(8.4, 3.6))
    z_base, t_base, esp, t_pci = 0.0, 3.0, 10.0, 1.6
    zb = z_base + t_base + esp                          # face de baixo da placa
    zt = zb + t_pci                                     # face de cima
    ax.add_patch(Rectangle((-10, z_base), W + 20, t_base, fc="#cfd3d8", ec=PRETO, lw=0.8))
    ax.text(-8, z_base + 1.5, "base 3 mm", fontsize=7, va="center")
    ax.add_patch(Rectangle((0, zb), W, t_pci, fc="#b8a36a", ec=PRETO, lw=0.8))
    for x in (4.0, 106.0):
        ax.add_patch(Rectangle((x - 2.75, z_base + t_base), 5.5, esp, fc="#efefef", ec=PRETO, lw=0.8))
        ax.plot([x, x], [z_base - 1.5, zt + 2.0], color=PRETO, lw=0.6, ls="-.")
    ax.text(-1.0, z_base + t_base + esp / 2, "espaçador M3 × 10\n(náilon)", fontsize=6.5, ha="right", va="center")
    # componentes mais altos (alturas acima da placa)
    itens = [("C1", 24.3, 18.0, 40.0), ("HS1 + Q1", 44.3, 8.4, 25.4), ("T1", 57.5, 33.1, 34.0), ("HS2 + D1", 91.8, 8.4, 25.4),
             ("C10–C12", 101.0, 9.0, 20.0)]
    for (n, x, w, h) in itens:
        ax.add_patch(Rectangle((x, zt), w, h, fc="#e9eaec", ec=PRETO, lw=0.7))
        txt = f"{n}  {h:g}" + (" *" if n in ("T1", "C10–C12") else "")
        if w < 12:
            ax.text(x + w / 2, zt + h / 2, txt, fontsize=6.5, ha="center", va="center", rotation=90)
        else:
            ax.text(x + w / 2, zt + h + 1.0, txt, fontsize=6.5, ha="center", va="bottom")
    # pernas cortadas embaixo
    ax.add_patch(Rectangle((0, zb - 2.0), W, 2.0, fc="none", ec=CINZA, lw=0.5, ls="--"))
    ax.text(W / 2, zb - 1.0, "terminais cortados ≤ 2 mm + solda (lado do cobre)", fontsize=6.5, ha="center", va="center", color=CINZA)
    alt = zt + 40.0
    cota(ax, W + 13, z_base, W + 13, alt, f"≈ {alt:.0f}", horiz=False, fs=7)
    ax.annotate("", (W + 2, zb - 2.0), (W + 2, z_base + t_base), arrowprops=dict(arrowstyle="<->", lw=0.6, color=CINZA))
    ax.text(W + 3.0, (zb + t_base) / 2 - 1, "8 mm\nde ar", fontsize=6.5, ha="left", va="center", color=CINZA)
    ax.text(-10, alt + 6, "* altura estimada: medir a peça comprada", fontsize=6.5, color=CINZA)
    ax.set_xlim(-22, W + 16)
    ax.set_ylim(-3, alt + 12)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Vista lateral do conjunto (corte no sentido do comprimento) – alturas em mm acima da placa", fontsize=9)
    fig.tight_layout()
    fig.savefig(OUT / "mec_vista_lateral.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    vista_superior()
    chapa_base()
    vista_lateral()
    print("ok:", ", ".join(sorted(p.name for p in OUT.glob("mec_*.png"))))
