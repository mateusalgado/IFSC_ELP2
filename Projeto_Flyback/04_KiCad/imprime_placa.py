"""Folhas A4 em escala 1:1 para fazer a placa de face simples a mao -> imagens/pcb_B1_impressao_A4.pdf
  pag. 1: cobre para TRANSFERENCIA TERMICA ou fotolito com o toner encostado no cobre (2 copias). E a vista de cima,
          "atraves da placa": ao virar o papel sobre o cobre a imagem inverte e sai certa. NAO espelhar na impressora.
  pag. 2: cobre visto pelo lado do cobre (espelhado): conferencia da placa pronta e metodos que nao invertem a imagem.
  pag. 3: lado dos componentes (serigrafia e contornos), para montar e conferir os furos.
Tambem gera imagens/pcb_B1_prensa_A4.pdf: uma folha sem texto nenhum, so com as duas faces para prensar (transferencia termica):
  em cima o cobre (vista de cima, como na pag. 1) e embaixo o lado dos componentes ja espelhado (serigrafia em preto). Depois de
  prensadas, as duas faces ficam certas. Nao espelhar na impressora. O contorno de cada imagem e a borda da placa (110 x 100 mm).
Usa os SVG que exporta_fab.py gera (pcb_B1_transferencia.svg, pcb_B1_serigrafia.svg, pcb_B1_topo_pb.svg) e o Chrome sem janela.
Uso: python imprime_placa.py
"""
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMG = HERE / "imagens"
CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe"
REV = re.search(r"REV (B\d+ [\d/]+)", (HERE / "gera_pcb.py").read_text(encoding="utf-8")).group(1)


def tamanho(svg):
    m = re.search(r'width="([\d.]+)mm" height="([\d.]+)mm"', (IMG / svg).read_text(encoding="utf-8")[:2000])
    return float(m.group(1)), float(m.group(2))


w, h = tamanho("pcb_B1_transferencia.svg")
regua = ('<div class="regua"><div class="barra"></div><span>100 mm: medir com a régua depois de imprimir. '
         'Imprimir em tamanho real (100 %), sem "ajustar à página".</span></div>')


def placa(svg, espelha=False):
    return '<img src="%s" style="width:%.4fmm;height:%.4fmm;%s">' % (svg, w, h, "transform:scaleX(-1);" if espelha else "")


paginas = [
    ("Cobre para transferência térmica (toner sobre o cobre) – não espelhar",
     "Vista de cima, através da placa. O papel vai com o toner virado para o cobre: a imagem inverte e fica certa. "
     "Duas cópias (uma de reserva). Conferência no papel impresso: a entrada (J1) fica embaixo à esquerda e a saída (J2) embaixo à direita, "
     "igual à vista de cima da placa.",
     placa("pcb_B1_transferencia.svg") + placa("pcb_B1_transferencia.svg")),
    ("Cobre visto pelo lado do cobre (espelhado)",
     "É como a placa pronta aparece olhando o cobre. Serve para conferir a corrosão e para métodos que não invertem a imagem "
     "(desenho direto, fotolito com o toner para cima).",
     placa("pcb_B1_transferencia.svg", True)),
    ("Lado dos componentes (serigrafia e contornos)",
     "Vista de cima, na mesma orientação da página 1. Serve de mapa de montagem e para conferir a posição dos furos.",
     placa("pcb_B1_serigrafia.svg")),
]
css = """
@page { size: A4 portrait; margin: 0 }
body { margin: 0; font-family: Arial, Helvetica, sans-serif; color: #000 }
.pg { width: 210mm; height: 296mm; box-sizing: border-box; padding: 10mm 15mm 0 15mm; page-break-after: always; overflow: hidden }
h1 { font-size: 12pt; margin: 0 0 1.5mm 0 }
p { font-size: 9pt; margin: 0 0 2mm 0; line-height: 1.3 }
img { display: block; margin: 4mm auto 0 auto; outline: 0.1mm dashed #888 }
.regua { margin: 4mm auto 0 auto; width: 180mm; font-size: 8.5pt }
.barra { width: 100mm; height: 3mm; box-sizing: border-box; border: 0.25mm solid #000; border-top: none; margin-bottom: 1mm }
.rod { font-size: 8pt; color: #333; margin-top: 2mm }
"""
html = ['<html lang="pt-BR"><head><meta charset="utf-8"><style>%s</style></head><body>' % css]
for k, (tit, txt, corpo) in enumerate(paginas, start=1):
    html.append('<div class="pg"><h1>%d. %s</h1><p>%s</p>%s%s<div class="rod">Fonte flyback 12 V / 3 A – UC3845 – placa %.0f × %.0f mm, face simples – rev. %s</div></div>'
                % (k, tit, txt, corpo, regua, w, h, REV))
html.append("</body></html>")
def imprime(nome_html, nome_pdf, conteudo):
    arq = IMG / nome_html
    arq.write_text(conteudo, encoding="utf-8")
    pdf = IMG / nome_pdf
    r = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf=%s" % pdf, arq.resolve().as_uri()],
                       capture_output=True, text=True)
    arq.unlink()
    print("impressao:", pdf.name, "ok" if pdf.exists() and r.returncode == 0 else "ERRO " + r.stderr[-500:])


imprime("_impressao.html", "pcb_B1_impressao_A4.pdf", "".join(html))
# folha para prensar as duas faces: sem texto; cobre sem espelhar e lado de cima espelhado
css2 = """
@page { size: A4 portrait; margin: 0 }
body { margin: 0 }
.pg { width: 210mm; height: 296mm; box-sizing: border-box; padding: 20mm 0 0 0; overflow: hidden }
img { display: block; margin: 0 auto 20mm auto; outline: 0.15mm solid #000 }
"""
imprime("_prensa.html", "pcb_B1_prensa_A4.pdf",
        '<html><head><meta charset="utf-8"><style>%s</style></head><body><div class="pg">%s%s</div></body></html>'
        % (css2, placa("pcb_B1_transferencia.svg"), placa("pcb_B1_topo_pb.svg", True)))
