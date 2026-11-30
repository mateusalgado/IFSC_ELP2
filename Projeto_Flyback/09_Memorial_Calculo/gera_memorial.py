"""Memorial de cálculo dos componentes do esquemático (rev. B1) -> MEMORIAL_CALCULO.html e MEMORIAL_CALCULO_MATEUS_SALGADO.pdf.

Fonte dos dados: 02_Calculos/resultados/memorial.json (gerado por 02_Calculos/verificacao_blocos.py, que faz as contas a partir dos
JSON de 02_Calculos, das simulações e dos datasheets), 05_BOM_Custo/BOM.csv (part numbers) e o esquemático do KiCad (recortes por bloco).
Uso (Windows, Python do KiCad):  "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" gera_memorial.py
Antes: rodar 02_Calculos/verificacao_blocos.py (WSL) para atualizar memorial.json.
"""
import csv
import html as H
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "06_Relatorio"))
from build import CSS, CHROME, PANDOC, pos_processa      # mesmo estilo do relatório   # noqa: E402
sys.path.insert(0, str(HERE))
from especificacoes import SPEC    # noqa: E402

CLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
SCH = ROOT / "04_KiCad/fonte_flyback_12V3A.kicad_sch"
ASSETS = HERE / "assets"
PAGE_W_MM = 420.0                   # folha A3 do esquemático
PX = 7000                           # largura da renderização do esquemático

# molduras do esquemático (04_KiCad/gera_sch.py, em mm): bloco do memorial -> retângulo
R1, R2 = (17.78, 91.44), (96.52, 194.31)
QUADROS = {
    1: (14.605, R1[0], 68.58, R1[1]), 2: (70.485, R1[0], 134.62, R1[1]), 3: (136.525, R1[0], 183.515, R1[1]),
    4: (14.605, R2[0], 188.595, R2[1]), 5: (14.605, R2[0], 188.595, R2[1]),
    6: (190.5, R2[0], 263.525, R2[1]), 7: (190.5, R2[0], 263.525, R2[1]),
    8: (185.42, R1[0], 263.525, R1[1]), 9: (185.42, R1[0], 263.525, R1[1]),
    10: (265.43, R1[0], 405.13, R1[1]), 11: (265.43, R1[0], 405.13, R1[1]),
    12: (265.43, R2[0], 405.13, R2[1]),
}
NOTA_QUADRO = {5: "U1 e os componentes do oscilador ficam no quadro do controle.",
               7: "R9/R10 ficam no quadro da chave; o filtro R11/C3 fica no quadro do controle, junto ao pino CS do U1.",
               9: "T1 está no quadro do grampo; o enrolamento auxiliar (pinos 4–5) alimenta o bloco 4."}


def renderiza_esquema():
    """SVG do KiCad -> PNG de alta resolução (Chrome headless) -> recortes por bloco."""
    ASSETS.mkdir(exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="memorial_"))
    subprocess.run([CLI, "sch", "export", "svg", "-o", str(tmp), str(SCH)], check=True, capture_output=True)
    svg = next(tmp.glob("*.svg"))
    hpx = round(PX * 297 / 420)
    pagina = tmp / "esq.html"
    pagina.write_text(f'<html><body style="margin:0;background:#fff"><img src="{svg.name}" style="width:{PX}px;height:{hpx}px;display:block"></body></html>',
                      encoding="utf-8")
    png = tmp / "esq.png"
    subprocess.run([str(CHROME), "--headless=new", "--disable-gpu", f"--user-data-dir={tmp / 'perfil'}", "--hide-scrollbars",
                    f"--window-size={PX},{hpx}", f"--screenshot={png}", pagina.resolve().as_uri()], check=True, capture_output=True)
    im = Image.open(png).convert("RGB")
    s = im.width / PAGE_W_MM
    im.resize((3200, round(3200 * im.height / im.width)), Image.LANCZOS).rotate(90, expand=True).save(ASSETS / "esquema_completo_rot.png")
    feitos = {}
    for n, (x0, y0, x1, y1) in QUADROS.items():
        if (x0, y0) in feitos:
            feitos[(x0, y0)].append(n)
            continue
        feitos[(x0, y0)] = [n]
        m = 1.5
        im.crop((round((x0 - m) * s), round((y0 - m) * s), round((x1 + m) * s), round((y1 + m) * s))).save(ASSETS / f"bloco_{n:02d}.png")
    for blocos in feitos.values():         # blocos que dividem o mesmo quadro usam a mesma imagem
        for n in blocos[1:]:
            (ASSETS / f"bloco_{n:02d}.png").write_bytes((ASSETS / f"bloco_{blocos[0]:02d}.png").read_bytes())


def le_bom():
    linhas = list(csv.reader((ROOT / "05_BOM_Custo/BOM.csv").read_text(encoding="utf-8-sig").splitlines(), delimiter=";"))
    cab, dados = linhas[0], linhas[1:]
    idx = {c: i for i, c in enumerate(cab)}
    bom = {}
    for l in dados:
        if len(l) < len(cab):
            continue
        for r in re.split(r"[,\s]+", l[idx["Refs"]]):
            if r:
                bom[r] = dict(refs=l[idx["Refs"]], desc=l[idx["Descricao"]], valor=l[idx["Valor / especificacao"]], fab=l[idx["Fabricante"]],
                              pn=l[idx["Part number"]])
    return bom


def refs_individuais(refs):
    refs = re.sub(r"\(.*?\)", "", refs)
    out = []
    for r in re.split(r"[,\s]+", refs):
        m = re.match(r"([A-Z]+)(\d+)[–-]([A-Z]+)?(\d+)$", r)
        if m:                                           # C10–C12
            out += [f"{m.group(1)}{k}" for k in range(int(m.group(2)), int(m.group(4)) + 1)]
        elif r:
            out.append(r)
    return out


def md(s):
    """o texto do verificacao_blocos.py usa **negrito**, `codigo` e HTML (<sub>); o resto é escapado."""
    partes = re.split(r"(<[^>]+>)", s)
    s = "".join(p if p.startswith("<") else H.escape(p, quote=False) for p in partes)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
    return s


def quebra(s):
    """frases encadeadas por ' ; ' viram itens separados"""
    return [p.strip() for p in re.split(r"\s;\s", s) if p.strip()]


def situacao_html(s):
    cls = "ok" if s.startswith("✓") else ("warn" if s.startswith("⚠") else "bad")
    cab, _, resto = s.partition(".")
    return f'<p><b>Situação.</b> <span class="{cls}">{md(cab)}</span>.{(" " + md(resto.strip())) if resto.strip() else ""}</p>'


def item_html(it, bom, k):
    h = [f'<h4 id="c{k}" class="comp">{md(it["refs"])} — {md(it["valor"])}</h4>']
    h.append(f'<p><b>Função e necessidade.</b> {md(it["funcao"])}</p>')
    if it["calculo"]:
        passos = [p for c in it["calculo"] for p in quebra(c)]
        h.append('<div class="calc"><div class="t">Cálculo <span>fórmula = substituição = resultado</span></div>')
        for i, p in enumerate(passos, 1):
            h.append(f'<div class="step"><span class="n">{i}</span><span class="eqx">{md(p)}</span></div>')
        h.append("</div>")
    crit = quebra(it["criterio"])
    if len(crit) == 1:
        h.append(f"<p><b>Critério e fonte.</b> {md(crit[0])}</p>")
    else:
        h.append("<p><b>Critério e fonte.</b></p><ul>" + "".join(f"<li>{md(c)}</li>" for c in crit) + "</ul>")
    linhas, vistos = [], set()
    for r in refs_individuais(it["refs"]):
        b = bom.get(r)
        if b and b["refs"] not in vistos:
            vistos.add(b["refs"])
            linhas.append(f"<tr><td>{H.escape(b['refs'].replace(',', ', '))}</td><td>{H.escape(b['valor'])}</td><td>{H.escape(b['fab'])}</td>"
                          f"<td>{H.escape(b['pn'])}</td></tr>")
    specs, vistos2 = [], set()
    for r in refs_individuais(it["refs"]):
        b = bom.get(r)
        chave = r if r in SPEC else None
        if chave and (b is None or b['refs'] not in vistos2):
            vistos2.add(b['refs'] if b else r)
            specs.append(f"<li><b>{H.escape((b['refs'] if b else r).replace(',', ', '))}:</b> {md(SPEC[chave][1])}<br><span class=\"small\">Substitutos: {md(SPEC[chave][2])}</span></li>")
    if specs:
        h.append('<p><b>Especificação mínima (para separar a peça ou aceitar um substituto).</b></p><ul>' + ''.join(specs) + '</ul>')
    if linhas:
        h.append('<p><b>Escolha (lista de materiais).</b></p><table><thead><tr><th>Ref.</th><th>Valor / especificação</th><th>Fabricante</th>'
                 '<th>Part number</th></tr></thead><tbody>' + "".join(linhas) + "</tbody></table>")
    h.append(situacao_html(it["situacao"]))
    return "\n".join(h)


def secao4_html():
    """seção 4 do relatório (Projeto e dimensionamento: memórias de cálculo com as equações) -> HTML com MathML e imagens embutidas"""
    import base64
    rel = ROOT / "06_Relatorio"
    txt = (rel / "RELATORIO.md").read_text(encoding="utf-8")
    ini, fim = txt.index("\n## 4. "), txt.index("\n## 5. ")
    md4 = txt[ini:fim]
    md4 = re.sub(r"\{\{(\w+)\}\}", lambda m: (rel / "tabelas" / (m.group(1) + ".md")).read_text(encoding="utf-8")
                 if (rel / "tabelas" / (m.group(1) + ".md")).exists() else m.group(0), md4)
    md4 = md4.replace("## 4. Projeto e dimensionamento", "## Parte A – Memória de cálculo do projeto", 1)
    tmp = Path(tempfile.mkdtemp(prefix="memorial4_"))
    (tmp / "s4.md").write_text(md4, encoding="utf-8")
    subprocess.run([str(PANDOC), str(tmp / "s4.md"), "-f", "markdown+pipe_tables+implicit_figures+raw_html+table_captions", "-t", "html5",
                    "--math-method=mathml", "-o", str(tmp / "s4.html")], check=True, cwd=str(rel))
    h = pos_processa((tmp / "s4.html").read_text(encoding="utf-8"))
    def embute(m):
        arq = rel / m.group(1)
        mime = "image/svg+xml" if arq.suffix == ".svg" else "image/png"
        return f'src="data:{mime};base64,' + base64.b64encode(arq.read_bytes()).decode() + '"'
    return re.sub(r'src="(assets/[^"]+\.(?:png|svg))"', embute, h)


def main():
    if "--sem-imagens" not in sys.argv:
        renderiza_esquema()
    d = json.loads((ROOT / "02_Calculos/resultados/memorial.json").read_text(encoding="utf-8"))
    p = json.loads((ROOT / "02_Calculos/resultados/entrada.json").read_text(encoding="utf-8"))
    bom = le_bom()
    n_comp = len({r for b in d["blocos"] for it in b["itens"] for r in refs_individuais(it["refs"])})
    n_aj = sum(1 for b in d["blocos"] for it in b["itens"] if not it["situacao"].startswith("✓"))
    o = []
    o.append('<div class="titlecard"><h1>Memorial de cálculo dos componentes do esquemático</h1>'
             '<p>Fonte chaveada flyback 12 V / 3 A, entrada universal 90–264 V~, controle por corrente de pico com o UC3845 – revisão B1</p>'
             '<div class="meta"><div><b>Aluno:</b> Mateus Salgado Barboza Costa</div><div><b>Disciplina:</b> Eletrônica de Potência II – IFSC</div>'
             '<div><b>Professor:</b> Joabel Moia</div><div><b>Data:</b> 30/11/2026</div></div></div>')
    o.append('<div class="kpis">'
             '<div class="kpi"><div class="l">Saída</div><div class="v">12 V / 3 A</div><div class="d">36 W</div></div>'
             '<div class="kpi"><div class="l">Entrada</div><div class="v">90–264 V~</div><div class="d">50/60 Hz</div></div>'
             '<div class="kpi"><div class="l">Comutação</div><div class="v">65 kHz</div><div class="d">MCD, D &lt; 50 %</div></div>'
             f'<div class="kpi"><div class="l">Componentes</div><div class="v">{n_comp}</div><div class="d">em {len(d["blocos"])} blocos</div></div></div>')
    o.append("<h2>Como ler este memorial</h2>")
    o.append("<p>O esquemático foi dividido em 12 blocos, na ordem do caminho da energia: da tomada até a saída de 12 V, e depois o "
             "controle e a realimentação. Para cada componente aparecem, nesta ordem:</p><ol>"
             "<li><b>Função e necessidade:</b> o que o componente faz e o que aconteceria sem ele.</li>"
             "<li><b>Cálculo:</b> cada passo no formato fórmula = substituição = resultado, com o valor adotado.</li>"
             "<li><b>Critério e fonte:</b> a regra usada (aula, datasheet, nota de aplicação ou norma). Os números entre colchetes "
             "apontam para a lista de referências no fim.</li>"
             "<li><b>Escolha:</b> fabricante e part number da lista de materiais.</li>"
             "<li><b>Situação:</b> se o componente atende o critério com folga, ou o que ainda falta conferir.</li></ol>"
             "<p>O memorial tem duas partes:</p><ul>"
             "<li><b>Parte A – Memória de cálculo do projeto:</b> o dimensionamento de cada estágio com as equações (fórmula = substituição = "
             "resultado), as tabelas e os gráficos, igual à seção 4 do relatório (a numeração 4.1, 4.2... é a do relatório).</li>"
             "<li><b>Parte B – Verificação componente por componente:</b> cada peça do esquemático, bloco a bloco, com o recorte do "
             "esquemático, a especificação mínima e os substitutos.</li></ul>")
    o.append("<p><b>Premissas de pior caso usadas nas contas:</b></p><ul>"
             "<li>Corrente: 90 V~ com plena carga (3 A). É onde a corrente de entrada e a do primário são maiores.</li>"
             "<li>Tensão: 264 V~. É onde a tensão no barramento, no MOSFET e nos diodos é maior.</li>"
             "<li>Temperatura ambiente de 40 °C e rendimento de 82 % (P<sub>in</sub> = 36/0,82 = 43,9 W).</li>"
             f"<li>Barramento: C1 = 150 µF, V<sub>bulk</sub> de {p['vbulk_min']:.0f} V (vale em 90 V~) a {p['vbulk_max']:.0f} V (264 V~).</li>"
             "<li>Origem dos números: cálculo (scripts de <code>02_Calculos</code>), simulação LTspice (<code>03_Simulacao</code>) "
             "e datasheets dos fabricantes.</li></ul>")
    o.append('<h2 class="pb">Especificações mínimas para separar os componentes</h2>')
    o.append('<p>Esta tabela serve para conferir com o estoque do laboratório. A coluna <b>Especificação mínima</b> é o que o circuito exige no pior caso '
             '(saída das contas deste memorial, com tensão ≤ 80 % da nominal, critério do projeto, e T<sub>j</sub> ≤ 0,8·T<sub>j,máx</sub> da Aula 02). A coluna <b>Substitutos e cuidados</b> diz o que pode ser '
             'trocado sem refazer o projeto. A peça da lista de materiais (BOM) é a escolhida no projeto, a partir de catálogos de distribuidores.</p>')
    nomes = {b['n']: b['titulo'].split(' (')[0] for b in d['blocos']}
    porb = {}
    for ref, (nb, req, alt) in SPEC.items():
        porb.setdefault(nb, []).append((ref, req, alt))
    o.append('<table><thead><tr><th>Ref.</th><th>No projeto (BOM)</th><th>Especificação mínima</th><th>Substitutos e cuidados</th></tr></thead><tbody>')
    for nb in sorted(porb):
        o.append(f'<tr><td colspan="4" style="background:var(--accent2);font-weight:650">{nb}. {md(nomes[nb])}</td></tr>')
        feitos = set()
        for ref, req, alt in porb[nb]:
            b = bom.get(ref)
            chave = b['refs'] if b else ref
            if chave in feitos:
                continue
            feitos.add(chave)
            proj = f"{H.escape(b['valor'])}<br><span class=\"small\">{H.escape(b['pn'])}</span>" if b else '—'
            o.append(f"<tr><td><b>{H.escape(chave.replace(',', ', '))}</b></td><td>{proj}</td><td>{md(req)}</td><td>{md(alt)}</td></tr>")
    o.append('</tbody></table>')
    # resumo
    o.append("<h2>Resumo por componente</h2>")
    o.append(f"<p>{len([1 for b in d['blocos'] for _ in b['itens']])} itens conferidos ({n_comp} componentes). "
             f"{'Todos atendem.' if not n_aj else f'{n_aj} com observação de montagem ou compra, todos os demais atendem.'}</p>")
    o.append("<table><thead><tr><th>Bloco</th><th>Componentes</th><th>Escolha</th><th>Situação</th></tr></thead><tbody>")
    for b in d["blocos"]:
        for it in b["itens"]:
            sit = it["situacao"].split(".")[0]
            cls = "ok" if sit.startswith("✓") else "warn"
            pns = []
            for r in refs_individuais(it["refs"]):
                x = bom.get(r)
                if x and x["pn"] not in pns:
                    pns.append(x["pn"])
            o.append(f"<tr><td>{b['n']}. {md(b['titulo'].split(' (')[0])}</td><td>{md(it['refs'])}</td><td>{H.escape(' · '.join(pns)) or '—'}</td>"
                     f'<td class="{cls}">{md(sit)}</td></tr>')
    o.append("</tbody></table>")
    o.append('<div class="rot"><figure><img src="assets/esquema_completo_rot.png" alt="Esquemático completo">'
             "<figcaption>Esquemático completo (KiCad), com os blocos usados neste memorial.</figcaption></figure></div>")
    o.append(secao4_html())
    o.append('<h2 class="pb">Parte B – Verificação componente por componente</h2>')
    o.append('<p>Nesta parte cada componente do esquemático é conferido de novo, bloco a bloco, com o recorte do esquemático, '
             'a função e a necessidade, as contas, o critério com a fonte, a especificação mínima, os substitutos aceitáveis e o part number.</p>')
    k = 0
    for b in d["blocos"]:
        o.append(f'<h3 class="pb" style="font-size:1.2em;border-top:0">B.{b["n"]} {md(b["titulo"])}</h3>')
        o.append(f'<figure><img src="assets/bloco_{b["n"]:02d}.png" alt="bloco {b["n"]}"><figcaption>Bloco {b["n"]} no esquemático. '
                 f'{NOTA_QUADRO.get(b["n"], "")}</figcaption></figure>')
        o.append(f"<p>{md(b['texto'])}</p>")
        for it in b["itens"]:
            k += 1
            o.append(item_html(it, bom, k))
    o.append('<h2 class="pb">Referências</h2><ol>' + "".join(f"<li>{md(r['texto'])}</li>" for r in d["referencias"]) + "</ol>")
    o.append('<p class="small">Gerado por <code>09_Memorial_Calculo/gera_memorial.py</code> a partir de '
             "<code>02_Calculos/verificacao_blocos.py</code>; a mesma verificação está no apêndice A do relatório.</p>")
    css = CSS.replace("figure img { max-width: 94%; max-height: 360px;", "figure img { max-width: 100%; max-height: 330px;")
    css = css.replace("h3 { font-size: 1.08em; font-weight: 650; margin: 18px 0 6px 0;",
                      "h3 { font-size: 1.08em; font-weight: 650; margin: 18px 0 6px 0; padding-top: 6px; border-top: 1px solid var(--line);")
    doc = (f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Memorial de cálculo – fonte flyback 12 V / 3 A</title>{css}'
           '<style>.calc .step span:last-child{line-height:1.5} h3,h4{break-after:avoid} .calc{break-inside:auto} .eqx{font-family:"Cambria Math",Cambria,"Times New Roman",serif;font-size:1.04em} h4.comp{font-size:1.02em;margin-top:16px;padding-top:6px;border-top:1px solid var(--line)}</style></head>'
           f'<body><div class="container">{"".join(o)}</div></body></html>')
    import base64
    doc = re.sub(r'src="(assets/[^"]+\.png)"', lambda m: 'src="data:image/png;base64,' + base64.b64encode((HERE / m.group(1)).read_bytes()).decode() + '"', doc)
    out = HERE / "MEMORIAL_CALCULO.html"
    out.write_text(doc, encoding="utf-8")
    pdf = HERE / "MEMORIAL_CALCULO_MATEUS_SALGADO.pdf"
    perfil = tempfile.mkdtemp(prefix="chrome_pdf_")
    subprocess.run([str(CHROME), "--headless=new", "--disable-gpu", f"--user-data-dir={perfil}", "--no-pdf-header-footer", "--print-to-pdf=" + str(pdf),
                    "--run-all-compositor-stages-before-draw", "--virtual-time-budget=20000", out.resolve().as_uri()], check=True, capture_output=True)
    print("ok:", out.name, pdf.name, f"{pdf.stat().st_size / 1e6:.1f} MB;", k, "itens,", n_comp, "componentes")


if __name__ == "__main__":
    main()
