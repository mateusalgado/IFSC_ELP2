"""Desenha um .asc do LTspice em PNG (para o relatório e para conferir o desenho sem abrir o LTspice).

Lê fios, rótulos, retângulos, textos e símbolos (.asy desta pasta ou da biblioteca do LTspice).
Não é uma captura de tela do LTspice: fontes e posição dos textos podem diferir um pouco.
Uso (Python do WSL):  python3 desenha_esquema.py flyback_real_220V_100pct.asc [saida.png]
"""
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                  # noqa: E402
from matplotlib.patches import Arc               # noqa: E402

HERE = Path(__file__).resolve().parent
LIBSYM = Path("/mnt/c/Users/mateu/AppData/Local/LTspice/lib/sym")
YMAX = 1250                                     # não desenha as diretivas (abaixo disso)


def tr(rot, x, y):
    return {"R0": (x, y), "R90": (-y, x), "R180": (-x, -y), "R270": (y, -x), "M0": (-x, y), "M90": (y, x),
            "M180": (x, -y), "M270": (-y, -x)}[rot]


def le_asy(nome):
    for p in (HERE / f"{nome}.asy", LIBSYM / f"{nome.replace(chr(92), '/')}.asy"):
        if p.exists():
            return p.read_bytes().decode("latin-1").splitlines()
    return []


def desenha(asc, png):
    linhas = Path(asc).read_bytes().decode("cp1252").splitlines()
    f, ax = plt.subplots(figsize=(26, 9.5))
    ax.set_aspect("equal")
    ax.invert_yaxis()
    ax.axis("off")
    simb = None
    pend = []

    def fecha():
        if not simb:
            return
        nome, x0, y0, rot, attrs, wins = simb
        asy = le_asy(nome)
        wdef = {}
        for ln in asy:
            t = ln.split()
            if not t:
                continue
            if t[0] == "LINE":
                a = tr(rot, int(t[2]), int(t[3])); b = tr(rot, int(t[4]), int(t[5]))
                ax.plot([x0 + a[0], x0 + b[0]], [y0 + a[1], y0 + b[1]], color="#0b3d91", lw=1.0)
            elif t[0] == "RECTANGLE":
                xs = [int(t[2]), int(t[4]), int(t[4]), int(t[2]), int(t[2])]
                ys = [int(t[3]), int(t[3]), int(t[5]), int(t[5]), int(t[3])]
                pts = [tr(rot, a, b) for a, b in zip(xs, ys)]
                ax.plot([x0 + p[0] for p in pts], [y0 + p[1] for p in pts], color="#0b3d91", lw=1.0)
            elif t[0] in ("CIRCLE", "ARC"):
                a = tr(rot, int(t[2]), int(t[3])); b = tr(rot, int(t[4]), int(t[5]))
                cx, cy = x0 + (a[0] + b[0]) / 2, y0 + (a[1] + b[1]) / 2
                w, h = abs(a[0] - b[0]), abs(a[1] - b[1])
                if t[0] == "CIRCLE":
                    ax.add_patch(Arc((cx, cy), w, h, color="#0b3d91", lw=1.0))
                else:
                    p1 = tr(rot, int(t[6]), int(t[7])); p2 = tr(rot, int(t[8]), int(t[9]))
                    a1 = math.degrees(math.atan2(-(y0 + p1[1] - cy) * w / max(h, 1), x0 + p1[0] - cx))
                    a2 = math.degrees(math.atan2(-(y0 + p2[1] - cy) * w / max(h, 1), x0 + p2[0] - cx))
                    ax.add_patch(Arc((cx, cy), w, h, theta1=-a1, theta2=-a2, color="#0b3d91", lw=1.0))
            elif t[0] == "TEXT" and len(t) >= 6:
                p = tr(rot, int(t[1]), int(t[2]))
                ax.text(x0 + p[0], y0 + p[1], " ".join(t[5:]), fontsize=4, color="#0b3d91", ha="center", va="center")
            elif t[0] == "WINDOW":
                wdef[int(t[1])] = (int(t[2]), int(t[3]))
            elif t[0] == "PIN":
                p = tr(rot, int(t[1]), int(t[2]))
                ax.plot(x0 + p[0], y0 + p[1], "s", ms=1.5, color="#7a1f1f")
        wdef.update(wins)
        for k, txt in ((0, attrs.get("InstName", "")), (3, attrs.get("Value", ""))):
            if k in wdef and txt:
                p = tr(rot, *wdef[k]) if k not in wins else wins[k]
                if k not in wins:
                    p = tr(rot, *wdef[k])
                ax.text(x0 + p[0], y0 + p[1], txt[:28], fontsize=5 if k == 0 else 4.2,
                        color="#000" if k == 0 else "#444", ha="left", va="center", fontweight="bold" if k == 0 else None)

    for ln in linhas:
        t = ln.split()
        if not t:
            continue
        if t[0] != "SYMATTR" and t[0] != "WINDOW":
            fecha()
            simb = None
        if t[0] == "WIRE":
            x1, y1, x2, y2 = map(int, t[1:5])
            if max(y1, y2) < YMAX:
                ax.plot([x1, x2], [y1, y2], color="#1a7f37", lw=0.9)
        elif t[0] == "FLAG":
            x, y, n = int(t[1]), int(t[2]), t[3]
            if n == "0":
                ax.plot([x - 12, x + 12, x, x - 12], [y, y, y + 12, y], color="#1a7f37", lw=0.9)
            else:
                ax.text(x, y - 4, n, fontsize=4.6, color="#8a2be2", ha="center", va="bottom")
                ax.plot(x, y, "o", ms=1.4, color="#8a2be2")
        elif t[0] == "SYMBOL":
            simb = (t[1], int(t[2]), int(t[3]), t[4], {}, {})
        elif t[0] == "SYMATTR" and simb:
            simb[4][t[1]] = " ".join(t[2:])
        elif t[0] == "WINDOW" and simb:
            simb[5][int(t[1])] = (int(t[2]), int(t[3]))
        elif t[0] == "RECTANGLE":
            x1, y1, x2, y2 = map(int, t[2:6])
            if max(y1, y2) < YMAX + 100:
                ax.plot([x1, x2, x2, x1, x1], [y1, y1, y2, y2, y1], color="#999", lw=0.7, ls="--")
        elif t[0] == "TEXT":
            x, y = int(t[1]), int(t[2])
            s = ln.split(None, 5)[5] if len(ln.split(None, 5)) > 5 else ""
            if s.startswith(";") and y < YMAX:
                tam = int(t[4])
                ax.text(x, y, s[1:].replace("\\n", "\n"), fontsize={1: 4.5, 2: 5.2, 3: 6.5, 4: 9}.get(tam, 5),
                        color="#333", ha="left", va="center")
    fecha()
    ax.set_xlim(-120, 3920)
    ax.set_ylim(YMAX - 30, -440)
    f.tight_layout()
    f.savefig(png, dpi=170)
    plt.close(f)
    print("gerado", png)


if __name__ == "__main__":
    a = Path(sys.argv[1])
    desenha(a, sys.argv[2] if len(sys.argv) > 2 else HERE / "prints" / (a.stem + "_esquema.png"))
