"""Gera os PDFs de bancada a partir dos .md desta pasta: pedido de compra, guia de montagem e registro de medições.
Reusa o CSS e o pós-processamento do relatório (06_Relatorio/build.py), sem alterar aquele script.
Uso (Windows): "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" 08_Montagem/gera_pdfs_montagem.py [parte do nome do .md]
Antes: pedido_compra.py e lista_orcamento.py (se a BOM mudou) e preenche_guia.py (se a simulação ou o cálculo mudaram).
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "06_Relatorio"))
import build  # noqa: E402  (CSS, PANDOC, CHROME, pos_processa)

# (arquivo .md, título, PDF de saída, página deitada?)
DOCS = [("PEDIDO_COMPRA.md", "Pedido de compra – Fonte flyback 12 V / 3 A (UC3845)", "PEDIDO_COMPRA_MATEUS_SALGADO.pdf", True),
        ("GUIA_MONTAGEM.md", "Guia de montagem e ensaios – Fonte flyback 12 V / 3 A (UC3845)", "GUIA_MONTAGEM_MATEUS_SALGADO.pdf", False),
        ("LISTA_ORCAMENTO.md", "Solicitação de orçamento – Fonte flyback 12 V / 3 A", "LISTA_ORCAMENTO_FONTE_FLYBACK.pdf", True),
        ("REGISTRO_MEDICOES.md", "Registro de medições – Fonte flyback 12 V / 3 A (UC3845)", "REGISTRO_MEDICOES_MATEUS_SALGADO.pdf", True),
        ("GUIA_ENSAIO_BANCADA.md", "Guia de ensaio de bancada – Fonte flyback 12 V / 3 A (UC3845)", "GUIA_ENSAIO_BANCADA_MATEUS_SALGADO.pdf", False)]


def gera(md, titulo, pdf, deitada):
    hdr = HERE / "_css_tmp.html"
    extra = "<style>@page { size: A4 landscape; margin: 10mm; } table { font-size: 0.72em; }</style>" if deitada else ""
    hdr.write_text(build.CSS + extra, encoding="utf-8")
    html = HERE / ("_" + Path(md).stem + ".html")
    subprocess.run([str(build.PANDOC), str(HERE / md), "-f", "markdown-tex_math_dollars+pipe_tables+implicit_figures+raw_html+table_captions", "-t", "html5",
                    "--standalone", "--embed-resources", "--resource-path", str(HERE), "--metadata", "title=" + titulo,
                    "--metadata", "lang=pt-BR", "-H", str(hdr), "-o", str(html)], check=True, cwd=str(HERE))
    hdr.unlink()
    h = html.read_text(encoding="utf-8")
    h = h.replace("<body>", "<body><div class=\"container\">").replace("</body>", "</div></body>")
    h = re.sub(r"<header id=\"title-block-header\">.*?</header>", "", h, flags=re.S)
    h = build.pos_processa(h).replace(' class="pb"', "")
    html.write_text(h, encoding="utf-8")
    perfil = tempfile.mkdtemp(prefix="chrome_pdf_")
    subprocess.run([str(build.CHROME), "--headless=new", "--disable-gpu", f"--user-data-dir={perfil}", "--no-pdf-header-footer",
                    "--print-to-pdf=" + str(HERE / pdf), "--run-all-compositor-stages-before-draw", "--virtual-time-budget=20000",
                    html.resolve().as_uri()], check=True, capture_output=True)
    html.unlink()
    print("ok:", pdf, f"{(HERE / pdf).stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    so = sys.argv[1:]          # opcional: nomes (ou parte do nome) dos .md a gerar; sem argumento gera todos
    for d in DOCS:
        if not so or any(x.lower() in d[0].lower() for x in so):
            gera(*d)
