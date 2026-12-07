"""Página web da solicitação de orçamento (para publicar como link), gerada de LISTA_ORCAMENTO.csv.
Antes: lista_orcamento.py. Saída: LISTA_ORCAMENTO.html (autossuficiente, sem arquivos externos além da fonte).
Uso: python pagina_orcamento.py
"""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = list(csv.reader(open(HERE / "LISTA_ORCAMENTO.csv", encoding="utf-8-sig"), delimiter=";"))
cab, dados = rows[0], rows[1:]
itens = [dict(item=r[0], lote=r[1], qtd=r[2], desc=r[3], valor=r[4], fab=r[5], pn=r[6], dist=r[7], eq=r[8], refs=r[9]) for r in dados]
cont = {l: sum(1 for i in itens if i["lote"] == l) for l in "ABC"}
pecas = {l: sum(int(i["qtd"]) for i in itens if i["lote"] == l) for l in "ABC"}

HTML = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Orçamento fonte flyback</title>
<meta name="claude:search" content="Solicitação de orçamento dos componentes de um protótipo de fonte chaveada flyback 12 V / 3 A, em três lotes: componentes eletrônicos, transformador e mecânica, placa de circuito impresso. Tabelas com quantidade, código do fabricante e equivalente aceito, e botão para copiar a lista para uma planilha. Parece um pedido de cotação ou lista de materiais (BOM).">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>
/* VOICE work: pedido de cotação enviado a fornecedores
   IDEA folha de requisição de compras de um almoxarifado, régua e carimbo de lote
   PICTURE faixa com os três lotes em blocos proporcionais ao número de itens
   COLOUR pedra, preto, tijolo como acento, painéis brancos; noite #171513
   TYPE Schibsted Grotesk 800 títulos + Schibsted Grotesk texto
   LAYOUT título e pedido no topo, faixa dos lotes, tabelas por lote, observações; no celular as linhas viram fichas */
:root{color-scheme:light dark;--bg:light-dark(#e7e4df,#171513);--panel:light-dark(#ffffff,#211e1b);--ink:light-dark(#121110,#ece8e2);--mute:light-dark(#57524c,#a8a199);--rule:light-dark(#cfcac2,#3a3531);--brick:light-dark(#c8371e,#ef6a4f);--soft:light-dark(#f4f1ec,#1c1916)}
:root[data-theme=light]{color-scheme:light}
:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
html,body{margin:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 "Schibsted Grotesk",system-ui,sans-serif;overflow-x:clip}
.band{padding-block:clamp(24px,4vw,52px);padding-inline:max(5vw,16px)}
.wrap{max-width:1240px;margin:0 auto}
h1{font-weight:800;font-size:clamp(32px,4.6vw,50px);line-height:1.05;letter-spacing:-.02em;margin:0 0 14px;text-wrap:balance;max-width:20ch}
.ask{font-size:17px;max-width:68ch;margin:0}
.ask b{color:var(--brick)}
.top{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:32px;align-items:end}
.act{display:flex;flex-direction:column;gap:10px;align-items:flex-start}
.act p{margin:0;color:var(--mute);font-size:14px}
button{font:600 16px/1 "Schibsted Grotesk",system-ui,sans-serif;min-height:44px;padding:0 18px;border:2px solid var(--ink);background:var(--ink);color:var(--bg);cursor:pointer}
button:hover{background:var(--brick);border-color:var(--brick);color:#fff}
button:focus-visible{outline:3px solid var(--brick);outline-offset:2px}
.lotes{display:flex;gap:6px;margin-top:28px;height:128px}
.lt{display:flex;flex-direction:column;justify-content:space-between;padding:12px 14px;background:var(--panel);border-top:6px solid var(--ink);text-decoration:none;color:inherit;min-width:150px}
.lt:hover{border-top-color:var(--brick)}
.lt.a{flex:50}.lt.b{flex:12}.lt.c{flex:7}
.lt .n{font-weight:800;font-size:clamp(30px,4vw,44px);line-height:1;white-space:nowrap}
.lt .t{font-size:14px;color:var(--mute);line-height:1.3}
h2{font-weight:700;font-size:24px;line-height:1.15;margin:0 0 4px}
.sub{margin:0 0 14px;color:var(--mute)}
.scroll{overflow-x:auto;background:var(--panel)}
table{border-collapse:collapse;width:100%;font-size:14px}
th{text-align:left;font-weight:600;font-size:13px;color:var(--mute);border-bottom:2px solid var(--ink);padding:10px 10px 8px;vertical-align:bottom}
td{border-bottom:1px solid var(--rule);padding:9px 10px;vertical-align:top}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
td.q{font-weight:800;font-size:16px}
td.pn{font-weight:600;overflow-wrap:anywhere}
td.eq{min-width:16em}
td.eq.so{color:var(--brick);font-weight:600}
td .f{display:block;color:var(--mute);font-weight:400}
.lote{margin-top:34px}
.notas{background:var(--ink);color:var(--bg)}
.notas h2{color:var(--bg)}
.notas ul{margin:10px 0 0;padding-left:1.2em;columns:2 26em;column-gap:40px}
.notas li{margin-bottom:8px;break-inside:avoid}
.foot{font-size:14px;color:var(--mute);padding-top:0}
.ok{color:var(--brick);font-weight:600;font-size:14px;min-height:1.4em}
@media(max-width:760px){.top{grid-template-columns:minmax(0,1fr)}.lotes{height:auto;flex-wrap:wrap}.lt{flex:1 1 140px!important;min-height:96px}}
@media(max-width:600px){table{font-size:13px}.stack thead{display:none}.stack tr{display:grid;padding-block:10px;border-bottom:1px solid var(--rule)}.stack td{display:flex;justify-content:space-between;gap:12px;border:0;padding:3px 10px;text-align:right}.stack td::before{content:attr(data-l);color:var(--mute);text-align:left;flex:none;max-width:45%}.stack td.num{white-space:normal}td.eq{min-width:0}}
</style>
</head>
<body>
<header class="band">
<div class="wrap">
<div class="top">
<div>
<h1>Solicitação de orçamento: fonte flyback 12 V / 3 A</h1>
<p class="ask">Peço orçamento dos itens abaixo, com <b>preço unitário, disponibilidade ou prazo de entrega e frete</b>. Se o código exato faltar, a coluna <i>Equivalente aceito</i> diz o que pode ser ofertado; nos itens marcados com “somente” não aceito substituto sem consulta. As quantidades são para 1 protótipo e já incluem reserva.</p>
</div>
<div class="act">
<button type="button" id="copiar">Copiar lista para planilha</button>
<p>Copia as __N__ linhas com colunas em branco para preço, prazo e código ofertado; cole no Excel ou no Google Planilhas.</p>
<div class="ok" id="ok" aria-live="polite"></div>
</div>
</div>
<nav class="lotes" aria-label="Lotes">
<a class="lt a" href="#lote-a"><span class="n">__CA__ itens</span><span class="t">Lote A · componentes eletrônicos · __PA__ peças</span></a>
<a class="lt b" href="#lote-b"><span class="n">__CB__ itens</span><span class="t">Lote B · transformador e mecânica</span></a>
<a class="lt c" href="#lote-c"><span class="n">__CC__ item</span><span class="t">Lote C · placa, 5 un.</span></a>
</nav>
</div>
</header>
<main class="band" style="padding-top:0">
<div class="wrap" id="tabelas"></div>
</main>
<section class="band notas">
<div class="wrap">
<h2>Observações para o fornecedor</h2>
<ul>
<li>Fusível (F1): a tensão nominal tem de ser ≥ 300 VCA; fusível de 250 V não serve.</li>
<li>Optoacoplador (U3): só o rank A (CTR 80 a 160 %), com terminais de 400 mil (opção M).</li>
<li>Controlador (U1): só a versão B do UC3845 (corrente de partida ≤ 0,5 mA).</li>
<li>Dissipadores: Fischer FK 224 SA 220 1, a versão com pinos de solda; a placa foi furada para ele.</li>
<li>Transformador (lote B): enviar o desenho do carretel (número de pinos, passo e distância entre fileiras) junto com o orçamento.</li>
<li>Placa (lote C): face simples, 110 × 100 mm, 5 unidades (lote mínimo); os Gerbers seguem em anexo (gerbers_B1_face_simples.zip).</li>
</ul>
</div>
</section>
<footer class="band foot"><div class="wrap">Os lotes podem ser orçados por fornecedores diferentes. Os códigos de referência de distribuidor são só para facilitar a busca.</div></footer>
<script>
{
const D = __DADOS__;
const CAB = __CAB__;
const NOME = {A:["Lote A: componentes eletrônicos","Distribuidor: Mouser, Digi-Key, Farnell, TME ou nacional."],
              B:["Lote B: transformador e mecânica","Loja nacional: Thornton, Eletrodex, Soldafria etc."],
              C:["Lote C: placa de circuito impresso","Fabricante de placas, com os Gerbers anexos."]};
const esc = s => String(s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const linha = i => `<tr><td class="num">${esc(i.item)}</td><td class="num q">${esc(i.qtd)}</td>`
  + `<td>${esc(i.desc)}<span class="f">${esc(i.valor)}</span></td>`
  + `<td class="pn">${esc(i.pn && i.pn !== "-" ? i.pn : "—")}<span class="f">${esc(i.fab)}</span></td>`
  + `<td>${esc(i.dist)}</td><td class="eq${/^somente/.test(i.eq) ? " so" : ""}">${esc(i.eq)}</td><td>${esc(i.refs)}</td></tr>`;
const tab = l => `<section class="lote" id="lote-${l.toLowerCase()}"><h2>${NOME[l][0]}</h2><p class="sub">${NOME[l][1]}</p>`
  + `<div class="scroll"><table class="stack"><thead><tr><th class="num">Item</th><th class="num">Qtd</th><th>Descrição e especificação</th>`
  + `<th>Código do fabricante</th><th>Ref. distribuidor</th><th>Equivalente aceito</th><th>Posição na placa</th></tr></thead>`
  + `<tbody>${D.filter(i => i.lote === l).map(linha).join("")}</tbody></table></div></section>`;
document.getElementById("tabelas").innerHTML = ["A","B","C"].map(tab).join("");
const limpa = s => String(s).replace(/[\\t\\n]+/g, " ");
const tsv = [CAB.join("\\t")].concat(D.map(i => [i.item,i.lote,i.qtd,i.desc,i.valor,i.fab,i.pn,i.dist,i.eq,i.refs,"","",""].map(limpa).join("\\t"))).join("\\n");
const ok = document.getElementById("ok");
document.getElementById("copiar").addEventListener("click", async () => {
  try { await navigator.clipboard.writeText(tsv); ok.textContent = "Lista copiada. Cole na planilha."; }
  catch (e) { ok.textContent = "O navegador bloqueou a cópia; use a planilha LISTA_ORCAMENTO.xlsx."; }
});
}
</script>
</body>
</html>
"""
h = (HTML.replace("__DADOS__", json.dumps(itens, ensure_ascii=False)).replace("__CAB__", json.dumps(cab, ensure_ascii=False))
     .replace("__N__", str(len(itens))).replace("__CA__", str(cont["A"])).replace("__CB__", str(cont["B"])).replace("__CC__", str(cont["C"]))
     .replace("__PA__", str(pecas["A"])))
(HERE / "LISTA_ORCAMENTO.html").write_text(h, encoding="utf-8")
print("ok:", len(itens), "itens", cont, pecas)
