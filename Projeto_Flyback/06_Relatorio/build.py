"""Monta o relatorio: RELATORIO.md (+ tabelas/*.md nos marcadores {{nome}}) -> RELATORIO_VISUAL.html (pandoc, imagens embutidas)
-> RELATORIO_MATEUS_SALGADO_PROJETO.pdf (Chrome headless).
Uso (Windows): "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" build.py [arquivo.md] [saida_base]

Pos-processamento do HTML: marcas de origem [C] [S] [CAD] [M] viram etiquetas coloridas; "atende"/"NAO atende" nas tabelas
viram estados verde/vermelho/ambar; o HTML e autossuficiente (imagens em base64), por isso abre em qualquer lugar.
"""
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PANDOC = Path.home() / "AppData/Local/Pandoc/pandoc.exe"
CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
CSS = """
<style>
  :root { --ink:#15191e; --muted:#555b63; --line:#d6d9dd; --soft:#f4f6f8; --accent:#1b4f72; --accent2:#e8eef3;
          --ok:#1a7f37; --bad:#b42318; --warn:#9a6700; --c:#3a3f45; --s:#1a7f37; --cad:#6f42c1; --m:#c2410c; }
  @page { size: A4; margin: 1.6cm 1.7cm 1.9cm 1.7cm;
          @bottom-left { content: "Fonte flyback 12 V / 3 A com UC3845 · Eletrônica de Potência II, 2026-2"; font: 7.5pt 'Segoe UI', sans-serif; color: #7a8088; }
          @bottom-right { content: counter(page) " / " counter(pages); font: 7.5pt 'Segoe UI', sans-serif; color: #7a8088; } }
  @page :first { @bottom-left { content: none; } @bottom-right { content: none; } }
  * { box-sizing: border-box; }
  html, body { background: #fff; }
  body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.45; color: var(--ink); font-size: 10.2pt; margin: 0; max-width: none !important; padding: 0 !important; }
  .container { max-width: 980px; margin: 0 auto; padding: 0 8px; }
  h1 { font-size: 1.7em; font-weight: 650; margin: 0 0 6px 0; line-height: 1.22; color: var(--ink); }
  h2 { font-size: 1.28em; font-weight: 650; margin: 24px 0 10px 0; padding-bottom: 4px; border-bottom: 2px solid var(--accent); color: var(--ink); break-after: avoid; }
  h2.pb, .pb { break-before: page; page-break-before: always; }
  /* as referências seguem na página da conclusão */
  h2#referências.pb { break-before: auto; page-break-before: auto; margin-top: 30px; }
  h3 { font-size: 1.08em; font-weight: 650; margin: 18px 0 6px 0; color: var(--ink); break-after: avoid; }
  h4 { font-size: 0.98em; font-weight: 650; margin: 12px 0 4px 0; break-after: avoid; }
  p { margin: 0 0 7px 0; text-align: justify; hyphens: auto; orphans: 3; widows: 3; }
  ul, ol { margin: 0 0 8px 20px; padding: 0; }
  li { margin-bottom: 2px; text-align: justify; }
  a { color: var(--ink); }
  /* --- cabecalho --- */
  .titlecard { border: 1px solid var(--line); border-top: 6px solid var(--accent); border-radius: 6px; padding: 18px 20px 14px 20px; margin: 0 0 14px 0; background: var(--soft); }
  .titlecard .meta { display: grid; grid-template-columns: repeat(2, 1fr); gap: 2px 18px; font-size: 0.92em; color: var(--muted); margin-top: 8px; padding-top: 6px; border-top: 1px solid var(--line); }
  .titlecard .meta b { color: var(--ink); font-weight: 600; }
  .titlecard p { margin: 2px 0; color: var(--muted); font-size: 0.9em; text-align: left; }
  .kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin: 10px 0 14px 0; }
  .kpi { border: 1px solid var(--line); border-left: 3px solid var(--accent); border-radius: 5px; padding: 7px 10px; background: #fff; break-inside: avoid; }
  .kpi .l { font-size: 0.72em; text-transform: uppercase; letter-spacing: 0.04em; color: var(--muted); }
  .kpi .v { font-size: 1.12em; font-weight: 650; color: var(--ink); margin-top: 1px; }
  .kpi .d { font-size: 0.78em; color: var(--muted); }
  /* --- etiquetas de origem e estados --- */
  .badge { display: inline-block; font-size: 0.68em; font-weight: 700; letter-spacing: 0.03em; padding: 0 5px; border-radius: 3px; color: #fff; vertical-align: 0.12em; line-height: 1.5; }
  .b-C { background: var(--c); } .b-S { background: var(--s); } .b-CAD { background: var(--cad); } .b-M { background: var(--m); }
  .ok { color: var(--ok); font-weight: 650; } .bad { color: var(--bad); font-weight: 650; } .warn { color: var(--warn); font-weight: 650; }
  .pend { color: var(--muted); font-style: italic; }
  /* --- sumario --- */
  nav#TOC { border-top: 2px solid var(--accent); padding: 10px 2px 0 2px; margin: 0; font-size: 0.84em; break-before: page; }
  nav#TOC h2 { font-size: 1.3em; margin: 0 0 10px 0; padding: 0; border: 0; break-before: auto; }
  nav#TOC > ul { columns: 2; column-gap: 28px; list-style: none; margin: 0; padding: 0; }
  nav#TOC > ul > li { break-inside: avoid; margin-bottom: 9px; font-weight: 650; text-align: left; color: var(--ink); }
  nav#TOC ul ul { list-style: none; margin: 2px 0 0 12px; padding: 0; font-weight: 400; color: var(--ink); }
  nav#TOC li { text-align: left; margin-bottom: 1px; } nav#TOC a { text-decoration: none; color: inherit; }
  .legend { font-size: 0.86em; color: var(--muted); border: 1px dashed var(--line); border-radius: 6px; padding: 6px 10px; margin: 6px 0 10px 0; }
  /* --- memoria de calculo: frase com o criterio + equacao (formula = substituicao = resultado), MathML do pandoc --- */
  .calc { border-left: 3px solid var(--accent); background: #fafbfc; border-radius: 0 4px 4px 0; padding: 6px 10px 4px 12px; margin: 8px 0 12px 0; }
  .calc > p:first-child { font-weight: 650; margin-bottom: 4px; color: var(--ink); text-align: left; }
  math { font-family: 'Cambria Math', 'STIX Two Math', serif; font-size: 1.08em; }
  math[display="block"] { margin: 5px 0 9px 0; overflow: visible; }
  p:has(> math[display="block"]) { text-align: center; break-inside: avoid; }
  .calc .t { font-weight: 650; color: var(--ink); font-size: 0.95em; margin-bottom: 4px; }
  .calc .t span { font-weight: 400; color: var(--muted); font-size: 0.9em; margin-left: 6px; }
  .eq { font-family: 'Cambria Math', Cambria, 'Times New Roman', serif; font-size: 1.02em; margin: 3px 0 3px 10px; line-height: 1.5; }
  .eq .res { font-weight: 700; color: var(--ink); }
  .eq .why { font-family: 'Segoe UI', Tahoma, sans-serif; font-size: 0.82em; color: var(--muted); margin-left: 8px; }
  .step { display: grid; grid-template-columns: 1.6em 1fr; gap: 0 6px; margin: 2px 0; }
  .step .n { color: var(--muted); font-size: 0.85em; text-align: right; padding-top: 2px; }
  /* --- caixas --- */
  .note { border-left: 4px solid var(--accent); background: var(--accent2); padding: 6px 12px; margin: 8px 0 10px 0; font-size: 0.95em; break-inside: avoid; }
  .alert { border-left: 4px solid var(--bad); background: #fff5f4; padding: 6px 12px; margin: 8px 0 10px 0; font-size: 0.95em; break-inside: avoid; }
  blockquote { border-left: 4px solid var(--accent); margin: 8px 0; padding: 4px 12px; background: var(--accent2); }
  /* --- tabelas --- */
  table { width: 100%; border-collapse: collapse; margin: 6px 0 12px 0; font-size: 0.8em; }
  thead { display: table-header-group; }
  p:has(+ table), p:has(+ .kpis) { break-after: avoid; page-break-after: avoid; }   /* título da tabela não fica sozinho no pé da página */
  tr { break-inside: avoid; }
  tr { break-inside: avoid; }
  th { border-bottom: 1.5px solid var(--accent); padding: 4px 5px; text-align: left; font-weight: 650; background: var(--accent2); vertical-align: bottom; }
  td { padding: 3px 5px; border-bottom: 1px solid var(--line); vertical-align: top; text-align: left; hyphens: manual; }
  tbody tr:nth-child(even) td { background: #fafbfc; }
  table.spec td:first-child { font-weight: 600; white-space: nowrap; }
  td.num, th.num { text-align: right; white-space: nowrap; }
  caption, .tcap { caption-side: top; text-align: left; font-size: 0.86em; font-weight: 650; color: var(--ink); margin: 6px 0 2px 0; }
  /* --- figuras --- */
  figure { text-align: center; margin: 8px 0 12px 0; break-inside: avoid; }
  figure img { max-width: 94%; max-height: 360px; border: 1px solid var(--line); border-radius: 4px; }
  figcaption { font-size: 0.85em; color: var(--muted); margin-top: 4px; text-align: center; }
  .fig2 { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; align-items: start; }
  .fig2 figure { margin: 4px 0 8px 0; }
  .fig2 figure img { max-width: 100%; max-height: 300px; }
  .wide figure img { max-width: 100%; max-height: 520px; }
  /* as imagens são embutidas (data:), por isso a seleção é pela legenda */
  .wide figure img[aria-label*="Captura do LTspice"], .wide figure img[alt*="Captura do LTspice"] { max-height: 405px; }   /* duas capturas por página */
  figure img[aria-label*="[M]"], figure img[alt*="[M]"] { border: 0; border-radius: 6px; }
  .wide figure img[aria-label*="Protótipo montado"], .wide figure img[aria-label*="Face de cobre"],
  .wide figure img[alt*="Protótipo montado"], .wide figure img[alt*="Face de cobre"] { max-height: 400px; }               /* as duas fotos na mesma página */
  .rot { break-before: page; break-after: page; }
  .rot figure { margin: 0; }
  .rot figure img { max-width: 100%; max-height: 915px; border: 0; }
  code { font-family: 'Consolas', 'Courier New', monospace; font-size: 0.9em; background: #f1f3f5; padding: 0 3px; border-radius: 3px; }
  pre { font-family: 'Consolas', 'Courier New', monospace; font-size: 0.85em; border: 1px solid var(--line); background: #fcfcfc; padding: 8px 12px; }
  sub, sup { font-size: 0.74em; line-height: 0; }
  .small { font-size: 0.88em; color: var(--muted); }
  @media print { a { color: inherit; text-decoration: none; } .kpi, .calc, .note, .alert { -webkit-print-color-adjust: exact; print-color-adjust: exact; } th, .badge, tbody tr:nth-child(even) td, .titlecard { -webkit-print-color-adjust: exact; print-color-adjust: exact; } }
</style>
"""


def monta_capa(h):
    """h1 + instituicao + tabela de identificacao -> .titlecard; tabela 'Indicador | Valor | Observacao' -> painel .kpis"""
    m = re.search(r"(<h1[^>]*>.*?</h1>)(\s*<p>(?:(?!<table|<h2|<p>).)*?</p>)?(\s*<table>.*?</table>)", h, flags=re.S)
    if m:
        # tabela de identificacao -> grade compacta de duas colunas (rotulo: valor)
        itens = []
        for row in re.findall(r"<tr[^>]*>(.*?)</tr>", m.group(3), flags=re.S):
            cels = re.findall(r"<td[^>]*>(.*?)</td>", row, flags=re.S)
            if len(cels) >= 2 and cels[1].strip():
                rot = re.sub(r"</?strong>", "", cels[0]).strip()
                itens.append(f"<div><b>{rot}:</b> {cels[1].strip()}</div>")
        grade = '<div class="meta">' + "".join(itens) + "</div>"
        h = h[:m.start()] + '<div class="titlecard">' + m.group(1) + (m.group(2) or "") + grade + "</div>" + h[m.end():]
    k = re.search(r"<table[^>]*>\s*(?:<colgroup>.*?</colgroup>\s*)?<thead>\s*<tr[^>]*>\s*<th[^>]*>Indicador</th>.*?</table>", h, flags=re.S)
    if k:
        corpo = re.search(r"<tbody>(.*?)</tbody>", k.group(0), flags=re.S)
        tiles = []
        for row in re.findall(r"<tr[^>]*>(.*?)</tr>", corpo.group(1) if corpo else "", flags=re.S):
            cels = re.findall(r"<td[^>]*>(.*?)</td>", row, flags=re.S)
            if len(cels) >= 3:
                tiles.append(f'<div class="kpi"><div class="l">{cels[0].strip()}</div><div class="v">{cels[1].strip()}</div><div class="d">{cels[2].strip()}</div></div>')
        col = 4 if len(tiles) % 4 == 0 else (3 if len(tiles) % 3 == 0 else 4)   # sem ladrilho sozinho na última linha
        h = h[:k.start()] + f'<div class="kpis" style="grid-template-columns: repeat({col}, 1fr)">' + "".join(tiles) + "</div>" + h[k.end():]
        h = re.sub(r"<p><strong>Indicadores do projeto</strong></p>\s*", "", h, count=1)
    return h


def pos_processa(h):
    h = monta_capa(h)
    # etiquetas de origem: [C] [S] [CAD] [M] - so no texto, nunca dentro de tags (alt="..." das figuras)
    partes = re.split(r"(<[^>]+>)", h)
    for i in range(0, len(partes), 2):
        partes[i] = re.sub(r"\[(C|S|CAD|M)\](?!\()", lambda m: f'<span class="badge b-{m.group(1)}">{m.group(1)}</span>', partes[i])
    h = "".join(partes)
    # MathML: virgula decimal 0{,}43 -> um so <mn> (sem o espaco de pontuacao do <mo>,</mo>)
    for _ in range(3):
        h = re.sub(r"<mn>(\d+)</mn><mo>,</mo><mn>(\d+)</mn>", lambda m: "<mn>" + m.group(1) + "," + m.group(2) + "</mn>", h)  #
    # estados nas tabelas de criterios/aceite
    h = re.sub(r"<td>(NÃO atende[^<]*)</td>", r'<td><span class="bad">\1</span></td>', h)
    h = re.sub(r"<td>(atende com ressalva[^<]*|atende o cálculo[^<]*)</td>", r'<td><span class="warn">\1</span></td>', h)
    h = re.sub(r"<td>(atende(?: a meta)?)</td>", r'<td><span class="ok">\1</span></td>', h)
    h = re.sub(r"<td>(a medir|a capturar)</td>", r'<td><span class="pend">\1</span></td>', h)
    # sumário: o pandoc o põe antes do título; vai para depois do resumo (antes da primeira seção)
    toc = re.search(r'<nav id="TOC".*?</nav>', h, flags=re.S)
    if toc:
        h = h.replace(toc.group(0), "")
        nav = toc.group(0)
        # o título do documento é o primeiro nível do sumário: tira esse nível e deixa seções e subseções
        nav = re.sub(r'(<nav id="TOC"[^>]*>\s*(?:<h2[^>]*>.*?</h2>\s*)?)<ul>\s*<li><a[^>]*>.*?</a>\s*(<ul>.*</ul>)\s*</li>\s*</ul>', r"\1\2", nav, flags=re.S)
        toc = re.match(r".*", nav, flags=re.S)
        alvo = re.search(r'<h2 id="1-', h) or re.search(r"<h2 ", h)
        if alvo:
            h = h[:alvo.start()] + toc.group(0) + "\n" + h[alvo.start():]
    # quebra de pagina antes das secoes principais (menos a primeira)
    h = re.sub(r'<h2 id="([^"]+)">', lambda m: f'<h2 id="{m.group(1)}" class="pb">', h)
    return h


def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "RELATORIO.md"
    base = sys.argv[2] if len(sys.argv) > 2 else "RELATORIO_VISUAL"
    md = src.read_text(encoding="utf-8")
    tabdir = src.parent / "tabelas"

    def sub(m):
        p = tabdir / (m.group(1) + ".md")
        return p.read_text(encoding="utf-8") if p.exists() else m.group(0)
    md = re.sub(r"\{\{(\w+)\}\}", sub, md)
    tmp = src.parent / "_relatorio_tmp.md"
    tmp.write_text(md, encoding="utf-8")
    hdr = src.parent / "_css.html"
    hdr.write_text(CSS, encoding="utf-8")
    html = src.parent / (base + ".html")
    subprocess.run([str(PANDOC), str(tmp), "-f", "markdown+pipe_tables+implicit_figures+raw_html+table_captions", "-t", "html5", "--standalone", "--embed-resources", "--math-method=mathml", "--toc", "--toc-depth=3", "--metadata", "toc-title=Sumário",
                    "--resource-path", str(src.parent), "--metadata", "title=Projeto Semestral EPO II 2026-2 – Fonte flyback 12 V / 3 A (UC3845)",
                    "--metadata", "lang=pt-BR", "-H", str(hdr), "-o", str(html)], check=True, cwd=str(src.parent))
    h = html.read_text(encoding="utf-8")
    h = h.replace("<body>", "<body><div class=\"container\">").replace("</body>", "</div></body>")
    h = re.sub(r"<header id=\"title-block-header\">.*?</header>", "", h, flags=re.S)
    h = pos_processa(h)
    for tentativa in range(10):   # o Windows as vezes segura o arquivo recem-gravado pelo pandoc (antivirus/indexador): tenta de novo
        try:
            html.write_text(h, encoding="utf-8"); break
        except OSError:
            if tentativa == 9:
                raise
            import time; time.sleep(1.5)
    pdf = src.parent / "RELATORIO_MATEUS_SALGADO_PROJETO.pdf"   # convencao das tarefas (o HTML intermediario continua RELATORIO_VISUAL.html)
    import tempfile
    perfil = tempfile.mkdtemp(prefix="chrome_pdf_")      # perfil proprio: funciona com o Chrome do usuario aberto
    subprocess.run([str(CHROME), "--headless=new", "--disable-gpu", f"--user-data-dir={perfil}", "--no-pdf-header-footer", "--print-to-pdf=" + str(pdf), "--run-all-compositor-stages-before-draw",
                    "--virtual-time-budget=20000", html.resolve().as_uri()], check=True, capture_output=True)
    tmp.unlink(); hdr.unlink()
    print("ok:", html.name, f"{html.stat().st_size / 1e6:.1f} MB (imagens embutidas)", pdf.name, f"{pdf.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
