"""Gera o relatório inteiro num comando e confere a consistência antes de montar o PDF.

Etapas:
  1. gera_tabelas.py        tabelas teoria x simulação (tabelas/*.md, tabelas.json)
  2. gera_bancada.py        tabelas e figuras da seção 8 a partir de 08_Montagem/medicoes.json e medicoes/osc/
  3. preenche_relatorio.py  RELATORIO.template.md -> RELATORIO.md (marcadores {{...}} com os valores dos JSON)
  4. conferência            marcadores sem valor, imagens que faltam, numeração de figuras e tabelas, referências
                            cruzadas para números que não existem, referências bibliográficas não citadas
  5. build.py               RELATORIO_VISUAL.html (autossuficiente) e RELATORIO_MATEUS_SALGADO_PROJETO.pdf

Uso:  "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" 06_Relatorio\\gera_relatorio.py [--so-conferir] [--sem-tabelas]
Sai com código 1 se a conferência achar erro (o PDF não é montado); avisos não impedem a geração.
"""
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def roda(script):
    print(f"--- {script}")
    subprocess.run([sys.executable, str(HERE / script)], check=True, cwd=str(HERE.parent))


def texto_final():
    """RELATORIO.md com os marcadores de tabela já trocados pelos arquivos de tabelas/, como o build.py faz."""
    md = (HERE / "RELATORIO.md").read_text(encoding="utf-8")

    def sub(m):
        p = HERE / "tabelas" / (m.group(1) + ".md")
        return p.read_text(encoding="utf-8") if p.exists() else m.group(0)
    return re.sub(r"\{\{(\w+)\}\}", sub, md)


def sequencia(nums, nome):
    """nums: lista de (número inteiro, sufixo). Devolve mensagens de erro para faltas e repetições."""
    erros = []
    vistos = {}
    for n, suf in nums:
        vistos.setdefault(n, []).append(suf)
    if not vistos:
        return [f"nenhuma {nome} encontrada"]
    for n in range(1, max(vistos) + 1):
        if n not in vistos:
            erros.append(f"{nome} {n} não existe (numeração com falha)")
        elif len(vistos[n]) > 1 and len(set(vistos[n])) != len(vistos[n]):
            erros.append(f"{nome} {n} aparece {len(vistos[n])} vezes")
    return erros


def confere():
    md = texto_final()
    corpo = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    erros, avisos = [], []

    resto = sorted(set(re.findall(r"\{\{(\w+)\}\}", corpo)))
    if resto:
        erros.append("marcadores sem valor: " + ", ".join(resto))

    for img in sorted(set(re.findall(r"\]\((assets/[^)]+)\)", corpo))):
        if not (HERE / img).exists():
            erros.append(f"imagem não encontrada: {img}")

    figs = [(int(a), b) for a, b in re.findall(r"!\[Figura (\d+)([a-z]?) –", corpo)]
    tabs = [(int(a), b) for a, b in re.findall(r"^\*\*Tabela (\d+)([a-z]?) –", corpo, flags=re.M)]
    erros += sequencia(figs, "Figura")
    erros += sequencia(tabs, "Tabela")
    nfig, ntab = max((n for n, _ in figs), default=0), max((n for n, _ in tabs), default=0)

    sem_legenda = re.sub(r"!\[.*?\]\(assets/[^)]+\)", "", corpo, flags=re.S)
    for n in sorted({int(x) for x in re.findall(r"[Ff]iguras? (\d+)", sem_legenda)}):
        if n > nfig:
            avisos.append(f"o texto cita a figura {n}, que não existe (última: {nfig})")
    for n in sorted({int(x) for x in re.findall(r"[Tt]abelas? (\d+)", sem_legenda)}):
        if n > ntab:
            avisos.append(f"o texto cita a tabela {n}, que não existe (última: {ntab})")

    secoes = set(re.findall(r"^#{2,3} (\d+(?:\.\d+)?)\.? ", corpo, flags=re.M))
    for s in sorted(set(re.findall(r"se(?:ção|ções) (\d+\.\d+)(?![\d.]*\d)", corpo))):
        if s not in secoes:
            avisos.append(f"o texto cita a seção {s}, que não existe")

    ref = re.search(r"^## Referências\s*(.*?)(?=^## |\Z)", corpo, flags=re.S | re.M)
    if ref:
        antes = corpo[:ref.start()]          # o apêndice A tem lista de referências própria, com outra numeração
        itens = [int(x) for x in re.findall(r"^(\d+)\. ", ref.group(1), flags=re.M)]
        citados = set()
        for grupo in re.findall(r"\[(\d+(?:\s*[,–-]\s*\d+)*)\]", antes):
            for parte in re.split(r"\s*,\s*", grupo):
                lim = [int(x) for x in re.split(r"\s*[–-]\s*", parte)]
                citados.update(range(lim[0], lim[-1] + 1))
        nao = [n for n in itens if n not in citados]
        if nao:
            avisos.append("referências da lista não citadas no texto: " + ", ".join(f"[{n}]" for n in nao))
        fora = sorted(n for n in citados if n not in itens and n < 100)
        if fora:
            avisos.append("citações sem item na lista de referências: " + ", ".join(f"[{n}]" for n in fora))
    else:
        erros.append("seção de referências não encontrada")

    palavras = len(re.findall(r"\w+", re.sub(r"\$\$.*?\$\$", "", corpo, flags=re.S)))
    print(f"conferência: {nfig} figuras, {ntab} tabelas, {palavras} palavras, {len(erros)} erro(s), {len(avisos)} aviso(s)")
    for a in avisos:
        print("  aviso:", a)
    for e in erros:
        print("  ERRO:", e)
    return not erros


def main():
    args = set(sys.argv[1:])
    if "--so-conferir" not in args:
        if "--sem-tabelas" not in args:
            roda("gera_tabelas.py")
        roda("gera_bancada.py")
        roda("preenche_relatorio.py")
    if not confere():
        sys.exit(1)
    if "--so-conferir" not in args:
        roda("build.py")


if __name__ == "__main__":
    main()
