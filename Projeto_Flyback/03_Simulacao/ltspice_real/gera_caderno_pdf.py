"""Gera o PDF do caderno de medições: CADERNO_MEDICOES.md -> .html (autossuficiente) -> .pdf (Chrome headless).
Reusa o CSS e o pós-processamento do relatório (06_Relatorio/build.py), sem alterar aquele script.
Uso (Windows): "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" 03_Simulacao/ltspice_real/gera_caderno_pdf.py
Antes: caderno_medicoes.py (medidas e vistas) e captura_ltspice.ps1 (capturas).
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "06_Relatorio"))
import build  # noqa: E402  (CSS, PANDOC, CHROME, pos_processa)

SRC = HERE / "CADERNO_MEDICOES.md"
HTML = HERE / "CADERNO_MEDICOES.html"
PDF = HERE / "CADERNO_MEDICOES_MATEUS_SALGADO.pdf"


def main():
    hdr = HERE / "_css_caderno.html"
    hdr.write_text(build.CSS + "<style>figure img { max-width: 100%; max-height: 560px; } figcaption { display: none; } "
                               "h2 { break-before: page; font-size: 1.05em; }</style>", encoding="utf-8")
    subprocess.run([str(build.PANDOC), str(SRC), "-f", "markdown+pipe_tables+implicit_figures+raw_html+table_captions", "-t", "html5",
                    "--standalone", "--embed-resources", "--resource-path", str(HERE),
                    "--metadata", "title=Caderno de medições da simulação – Fonte flyback 12 V / 3 A (UC3845)",
                    "--metadata", "lang=pt-BR", "-H", str(hdr), "-o", str(HTML)], check=True, cwd=str(HERE))
    hdr.unlink()
    h = HTML.read_text(encoding="utf-8")
    h = h.replace("<body>", "<body><div class=\"container\">").replace("</body>", "</div></body>")
    h = re.sub(r"<header id=\"title-block-header\">.*?</header>", "", h, flags=re.S)
    h = build.pos_processa(h)
    h = h.replace(' class="pb"', "")
    HTML.write_text(h, encoding="utf-8")
    perfil = tempfile.mkdtemp(prefix="chrome_pdf_")
    subprocess.run([str(build.CHROME), "--headless=new", "--disable-gpu", f"--user-data-dir={perfil}", "--no-pdf-header-footer",
                    "--print-to-pdf=" + str(PDF), "--run-all-compositor-stages-before-draw", "--virtual-time-budget=20000",
                    HTML.resolve().as_uri()], check=True, capture_output=True)
    print("ok:", HTML.name, f"{HTML.stat().st_size / 1e6:.1f} MB", PDF.name, f"{PDF.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
