"""Gera o manual de montagem mecanica: MANUAL_MONTAGEM_MECANICA.md -> .html (autossuficiente) -> .pdf (Chrome headless).
Reusa o CSS e o pos-processamento do relatorio (06_Relatorio/build.py), sem alterar aquele script.
Uso (Windows): "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" 08_Montagem/gera_manual_mecanico.py
Antes, se os desenhos mudarem (WSL): python3 08_Montagem/desenho_mecanico.py
"""
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "06_Relatorio"))
import build  # noqa: E402  (CSS, PANDOC, CHROME, pos_processa)

SRC = HERE / "MANUAL_MONTAGEM_MECANICA.md"
HTML = HERE / "MANUAL_MONTAGEM_MECANICA.html"
PDF = HERE / "MANUAL_MONTAGEM_MECANICA_MATEUS_SALGADO.pdf"


def main():
    hdr = HERE / "_css_manual.html"
    hdr.write_text(build.CSS, encoding="utf-8")
    subprocess.run([str(build.PANDOC), str(SRC), "-f", "markdown+pipe_tables+implicit_figures+raw_html+table_captions", "-t", "html5",
                    "--standalone", "--embed-resources", "--resource-path", str(HERE),
                    "--metadata", "title=Manual de montagem mecânica – Fonte flyback 12 V / 3 A (UC3845)",
                    "--metadata", "lang=pt-BR", "-H", str(hdr), "-o", str(HTML)], check=True, cwd=str(HERE))
    hdr.unlink()
    h = HTML.read_text(encoding="utf-8")
    h = h.replace("<body>", "<body><div class=\"container\">").replace("</body>", "</div></body>")
    h = re.sub(r"<header id=\"title-block-header\">.*?</header>", "", h, flags=re.S)
    h = build.pos_processa(h)
    # no manual as secoes sao curtas: quebra de pagina so antes das secoes 3 (desenhos), 5 (dissipadores) e 10 (inspecao)
    h = h.replace(' class="pb"', "")
    for ancora in ("desenhos", "dissipadores-e-semicondutores-de-potência", "inspeção-final-mecânica-antes-da-primeira-energização"):
        h = re.sub(rf'<h2 id="([^"]*{re.escape(ancora)})">', r'<h2 id="\1" class="pb">', h, count=1)
    for tentativa in range(10):
        try:
            HTML.write_text(h, encoding="utf-8")
            break
        except OSError:
            if tentativa == 9:
                raise
            time.sleep(1.5)
    perfil = tempfile.mkdtemp(prefix="chrome_pdf_")
    subprocess.run([str(build.CHROME), "--headless=new", "--disable-gpu", f"--user-data-dir={perfil}", "--no-pdf-header-footer",
                    "--print-to-pdf=" + str(PDF), "--run-all-compositor-stages-before-draw", "--virtual-time-budget=20000",
                    HTML.resolve().as_uri()], check=True, capture_output=True)
    print("ok:", HTML.name, f"{HTML.stat().st_size / 1e6:.1f} MB", PDF.name, f"{PDF.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
