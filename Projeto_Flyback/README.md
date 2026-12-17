# Projeto Semestral EPO II 2026-2 – Fonte flyback 12 V / 3 A, entrada universal, UC3845 (Tema II) — **Revisão B1**

Aluno: Mateus Salgado Barboza Costa · Prof. Joabel Moia · IFSC · Entrega/apresentação: **21/12/2026**

Revisão B (novembro/2026) em resposta ao parecer técnico `REVISAO_TECNICA_V1.pdf` sobre a revisão A (19/10/2026; pasta completa da A em `revisoes/RevA_2026-10-19/`, sem os `.raw`). **Revisão B1 (23/11/2026)**: revisão independente do dimensionamento (`02_Calculos/REVISAO_DIMENSIONAMENTO.md`) incorporada — transformador refeito para B = 0,20 T, diodo de 150 V, dissipadores parafusados, componentes alinhados com os footprints e placa de face simples. Enunciados em `../00_Disciplina/`. Cada número publicado nesta pasta tem origem marcada: **[C]** cálculo (`02_Calculos`), **[S]** simulação LTspice B1 (`03_Simulacao/runs`), **[CAD]** KiCad (`04_KiCad`), **[M]** medição física — **ainda não há medições físicas: o protótipo está em montagem.**

> **Atenção (B → B1):** o T1 passou para o núcleo disponível **E-30/15/14** (Thornton NEE-30/15/14) com **30/5/7 espiras** e entreferro total de 0,46 mm; um T1 enrolado num E-30/15/7 (42/7/9 da revisão B) **precisa ser refeito** (`08_Montagem/GUIA_MONTAGEM.md` §3). Os Gerbers de 2 camadas (FR-4, 140 × 90 mm, `04_KiCad/gerbers/fonte_flyback_12V3A_B_gerbers.zip`) estão **superados** pela placa B1 de face simples; não pedir nem corroer a placa antiga. O pedido de compra B (09/11) foi substituído pelo `08_Montagem/PEDIDO_COMPRA.md` B1.

## Entregáveis principais

| O quê | Onde | Origem |
|---|---|---|
| **Relatório** (6 seções do plano de ensino; didático: memórias de cálculo, tabelas, figuras, etiquetas de origem) | `06_Relatorio/RELATORIO_MATEUS_SALGADO_PROJETO.pdf` e `RELATORIO_VISUAL.html` (autossuficiente, abre em qualquer lugar); fonte `RELATORIO.template.md` → `preenche_relatorio.py` → `RELATORIO.md` + `tabelas/` → `build.py`; diagrama `diagrama_blocos.py` | C/S/CAD |
| **Apresentação B1** (16 slides) | `07_Apresentacao/APRESENTACAO_MATEUS_SALGADO_PROJETO.pdf` (`slides.html`; as figuras de PCI serão regeneradas com o layout B1) | C/S/CAD |
| Especificação e aplicações | `01_Especificacao/requisitos.md` (nota da revisão B1) | — |
| Cálculos teóricos (scripts + resultados + figuras) e revisão do dimensionamento | `02_Calculos/*.py`, `resultados/RESULTADOS_TEORIA.md`, `resultados/*.json`, `assets/*.png`, `REVISAO_DIMENSIONAMENTO.md` | C |
| Simulação LTspice B1 (25 casos, incluindo 5 % de carga; janelas, figuras) | `03_Simulacao/` (`gera_netlist.py`, `executa_b.py`, `runs_dir.py`, `analisa_curto.py`, `analisa_transitorios.py`, `hiccup_tempos.py`, `plota.py`, `plota_curto.py`, `runs/medidas.json`, `runs/*.log/.net`, `analise/*.png`) | S |
| Esquemático KiCad 10 (revisão B1) | `04_KiCad/fonte_flyback_12V3A.kicad_sch`, `fonte_flyback_12V3A_esquematico.pdf` | CAD |
| Layout B1 de **face simples** (fenolite FR-2 1,6 mm, cobre só embaixo, 110 × 100 mm, sem máscara, jumpers de fio, fendas de isolação) | `04_KiCad/fonte_flyback_12V3A.kicad_pcb`, `rotas.json` (trilhas e lista de jumpers), `gerbers/` (Gerbers B1 a regenerar), `imagens/`, `3d/`; utilitários em `04_KiCad/utils/` | CAD |
| BOM B1 com part numbers e custo (1 e 100 un., PCI incluída) | `05_BOM_Custo/BOM.xlsx`, `custo.xlsx`, `custo.md` (`bom.py`) | — |
| Guia de montagem e ensaio B1 (ficha de T1 E-30/15/14 30/5/7, montagem da placa de face simples, instrumentação, critérios de aceite) | `08_Montagem/GUIA_MONTAGEM.md` (`GUIA_MONTAGEM.template.md` → `preenche_guia.py`) | C/S |
| Pedido de compra, registro de medições e cronograma B1 | `08_Montagem/PEDIDO_COMPRA.md`/`.csv` (`pedido_compra.py`), `REGISTRO_MEDICOES.md`, `medicoes.template.json`, `CRONOGRAMA.md` | C/S |
| Tarefa Extra (modelo com os 13 itens; depende de fotos) | `09_Tarefa_Extra/RELATORIO_TAREFA_EXTRA.md` | — |
| Parecer da revisão A | `REVISAO_TECNICA_V1.pdf` | — |

## Resultados em uma linha

12 V / 3 A, 90–264 VAC, 65 kHz, MCD; **STF13N65M2 (TO-220FP isolado)** + **STPS20150CT**, ambos em dissipador Fischer FK 224 (T<sub>j</sub> 67 / 83 °C [C]); trafo E-30/15/14 IP12R **30:5:7**, L<sub>p</sub> 299 µH, entreferro 0,46 mm, B = 0,17 T (0,27–0,31 T na A<sub>e</sub> e 0,38 T na seção mínima no limite de corrente de 2,65–3,73 A) [C]; C1 150 µF; V<sub>o</sub> [S] 12,07 V em toda a faixa, ondulação ≤ 6,8 mV (excursão total ≤ 9,9 mV), V<sub>ds</sub> máx 483 V em 264 V (74 % de 650 V; 517 V na partida), η 82,0–84,6 % [S] (81,0–82,3 % [C]), VCC ≥ 12,2 V com 5 % de carga (11,4 V com I<sub>CC</sub> = 17 mA), MF 88° [C]; partida a frio e degraus (−108 / +108 mV) estáveis; **curto-circuito com desligamento por UVLO e hiccup** (≈ 230 ms até o UVLO, 127 ms desligado em 220 V) [S]; placa de face simples 110 × 100 mm, isolação 6,4 mm + fendas [CAD]; custo US$ 43,25 (1 un.) / 25,01 (100 un.), 59 itens.

## O que mudou da B para a B1 (23/11/2026, revisão do dimensionamento)

| Item | B | B1 |
|---|---|---|
| Transformador | 42/7/9 espiras, 0,45 mm, L<sub>p</sub> 294 µH, B = 0,25 T (0,34–0,43 T no limite de corrente: satura) | **E-30/15/14, 30/5/7**, entreferro total 0,46 mm (espaçador de 0,23 mm), L<sub>p</sub> 299 µH, B = 0,17 T (0,31 T na A<sub>e</sub> / 0,38 T na seção mínima no limite); 3 camadas de fita + margem de 3 mm (ou TIW) |
| Diodo de saída | STPS20H100CT (100 V; 86–89 V simulados) | **STPS20150CT** (150 V) |
| Dissipadores | clip de mola Aavid 574502B (24 °C/W), que não prende o TO-220FP | **Fischer FK 224 SA 220 1** (18 °C/W), parafusado M3 + pasta; D1 com mica + bucha (aba = catodo) |
| Grampo e RC do diodo | R5/R6 2 W; R15 1/2 W; C9 100 V | R5/R6 **3 W** em pé (2 mm acima da placa); R15 **2 W**; C9 **250 V** |
| UC3845 | R11 330 Ω (τ = 33 ns); R13 100 Ω; UC3845 genérico | R11 **1 kΩ** (τ = 100 ns); R13 **47 Ω** (VCC ≥ 11,3 V a 5 %, N<sub>aux</sub>/N<sub>s</sub> = 7/5); **UC3845BN obrigatório** |
| Opto, fusível, capacitores | PC817X2NSZ9F; 5 × 20 em clipes Keystone; CX2 passo 15 mm; C14 X7R | **LTV-817M** (400 mil); **TR5 T2A em soquete Littelfuse 560**; CX2 B32921 (10 mm); C14 filme MKS2; CY1 Y1 2,2 nF (K) de BULK ao retorno do secundário; MLCC de passo 5 mm |
| Placa | 2 camadas FR-4 140 × 90 mm, máscara, malhas PGND/SGND, vias, laços JP1/JP2 | **face simples**, fenolite FR-2 1,6 mm, 110 × 100 mm, sem máscara (estanhar ou envernizar), ilhas ≥ 2 mm, sem malha de terra na potência, jumpers de fio W, fendas de 1,2 mm sob Y1 + T1 e sob o opto |
| Custo | US$ 42,73 / 22,37 | US$ 43,25 / 25,01 |

## O que mudou da A para a B (parecer técnico; histórico)

| Item | B |
|---|---|
| Curto-circuito (9 A / 596 V, sem desligamento) | R13 no auxiliar → VCC cai, UVLO desliga, hiccup; janelas aplicação / sustentado / recuperação; transitório de aplicação documentado (8,0 A, 560 V no modelo linear) |
| Grampo RCD em série na placa | R5 ∥ R6 = 9 kΩ no esquemático, na placa e no modelo |
| Filtro do ISENSE | RC no pino 3 (B: 330 Ω / 100 pF; B1: 1 kΩ / 100 pF) |
| Choke 0,7 A | Schaffner RN214 2 × 10 mH / 1,2 A, pinagem 1-2 / 3-4 |
| Barramento | C1 = 150 µF (vale 104 V; 99,5 V com −20 %) |
| Classes de rede / DRC | HV, SEC, SEC_PWR atribuídas; `utils/testa_regras.py` prova que cada regra dispara |
| T1 / TL431 / guia | pinagem única (1-BULK, 3-DRAIN, 4-PGND, 5-AUX, 6/7-SGND, 9/10-ânodos de D1), TL431 K-A-REF, instrumentação com isolador + sonda diferencial e terra de proteção mantido, curto físico bloqueado até os limites |
| Estabilidade | planta com pós-filtro L2–C13 e polo do opto; R<sub>z</sub> 21,5 kΩ / C<sub>z</sub> 270 nF |
| Placa para teste e produto | MOSFET isolado, conectores em bordas opostas, D1 longe dos eletrolíticos, dissipadores necessários em Q1 e D1 (a placa B de 2 camadas foi substituída pela de face simples na B1) |

## Checklist do enunciado

| Item | Estado | Onde |
|---|---|---|
| Requisitos do projeto | ✔ | relatório (tabela de requisitos e verificação), `01_Especificacao` |
| Aplicações | ✔ | relatório §1 |
| Levantamento das características elétricas | ✔ | memórias de cálculo, `02_Calculos` |
| Simulação do conversor | ✔ (B1, 25 casos) | relatório, `03_Simulacao` |
| Esquemático | ✔ (B1) | relatório, `04_KiCad` |
| Projeto físico do transformador | ✔ (B1: E-30/15/14, 30/5/7, B = 0,17 T) | `transformador.py`, guia §3 |
| Escolha dos capacitores | ✔ | `saida.py`, `entrada.py` |
| Escolha dos diodos | ✔ (B1: STPS20150CT) | `semicondutores.py` |
| Componentes associados ao CI | ✔ (B1: R11 1 kΩ, R13 47 Ω, UC3845BN) | `uc3845.py`, `compensador.py` |
| Escolha do driver | ✔ | saída totem-pole do UC3845 |
| Transistor: perdas e dissipador | ✔ (B1: Fischer FK 224) | `semicondutores.py` |
| Lista de materiais com part number e custo (com PCI) | ✔ (B1: 59 itens, US$ 43,25 / 25,01) | `05_BOM_Custo` |
| Layout da PCI (potência + comando) | **rev. B5 (14/12/2026), face simples**: DRC com 0 erros, 1 jumper de fio; folhas de impressão 1:1 em `04_KiCad/imagens/pcb_B1_impressao_A4.pdf` | `04_KiCad` |
| Relatório nas 6 seções | ✔ (atualização para B1 em andamento) | `06_Relatorio` |
| Apresentação | ✔ (B1) | `07_Apresentacao` |
| Tarefa Extra | ☐ opcional (Possibilidade II escolhida); modelo pronto em `09_Tarefa_Extra` |
| **Protótipo (Possibilidade II)** | **montado em 17/12/2026** (layout rev. B5, placa de face simples por transferência térmica; peças montadas em `08_Montagem/BOM_MONTAGEM_B2.md`). Ensaios: roteiro `08_Montagem/GUIA_ENSAIO_BANCADA.md`, medições em `08_Montagem/medicoes.json`, telas do osciloscópio em `08_Montagem/medicoes/osc/`; a seção 7 do relatório compara teoria × simulação × bancada a cada geração |

## Limitações conhecidas (B1)

- Partida a frio em 90 VAC leva 7,3 s até o UVLO com I<sub>start</sub> máximo (1,05 s em 264 V) [S]; para produto, partida ativa.
- O modelo do transformador é linear: o transitório de aplicação do curto (8,2 A) é um limite superior do modelo; no núcleo real, acima de ≈ 3,8 A (0,39 T a 100 °C na seção mínima) a indutância cai e a corrente sobe mais rápido até o corte. Medir L<sub>lk</sub> e a saturação do trafo real antes do ensaio de curto.
- Rendimento simulado 81,9–84,5 % (calculado 81,9–83,0 %): na hipótese de cálculo de 82 %, abaixo da meta de 85 % do requisito.
- Fusível TR5 de 250 V e baixa capacidade de ruptura: serve ao protótipo; para produto, fusível cerâmico de alta capacidade de ruptura.
- Em carga leve a simulação fica ≈ 10–25 % abaixo da teoria em V<sub>ds</sub> e I<sub>s,pk</sub> (hipóteses conservadoras do cálculo).
- A BOM é orçamento de engenharia (preços de referência + provisões), não cotação de compra.
- Nenhum ensaio de emissões conduzidas; filtro de EMI dimensionado por curva ideal.
- Layout de face simples na rev. B5 (14/12/2026): L2 enrolado em toroide T80-26 de 21 × 7 mm (9 espiras de 20 AWG, em pé) e R16 em pé; da rev. B4 (09/12): U1 logo abaixo de R7/D3 (PWM de 22,4 mm), 1 jumper de fio (`04_KiCad/rotas.json`) e ilhas de passo alternativo para L1, CX1, CX2 e C2. Carretel do T1 conferido em 10/12 (12 pinos, fileiras a 23 mm, passo 5 mm): bate com o footprint (`04_KiCad/ANALISE_LAYOUT_B1.md`, seções Rev. B3, B4 e B5).

## Decisão tomada: montar o protótipo (Possibilidade II, 04/11/2026; replanejado em 23/11/2026 com a B1)

1. **Semana 3 (23–29/11):** comprar os itens B1 conforme `08_Montagem/PEDIDO_COMPRA.md` (≈ US$ 88 com sobressalentes e lote de 5 placas, sem frete; STPS20150CT, LTV-817M, FK 224, TR5 + soquete 560, resistores de 3 W/2 W); enrolar T1 no E-30/15/14 com 30/5/7 (conferir o carretel de 12 pinos contra o footprint).
2. **Semana 4:** corroer a placa B1 de face simples no laboratório (ou pedir a fornecedor nacional) a partir dos Gerbers B1; montar por blocos seguindo `08_Montagem/GUIA_MONTAGEM.md`.
3. Seguir `08_Montagem/CRONOGRAMA.md` até 21/12 e anotar tudo em `08_Montagem/REGISTRO_MEDICOES.md` → `medicoes.json` (modelo `medicoes.template.json`, com os valores esperados B1).
4. A **revisão C** (semana 7) acrescenta a coluna [M] ao relatório e as fotos/formas de onda aos slides; até lá nenhum número publicado é medição.
5. Tarefa Extra passa a ser opcional.

## Como regenerar tudo

```bash
# teoria (WSL)
wsl -d Ubuntu -- bash -c 'cd /mnt/c/.../Projeto_Flyback/02_Calculos && python3 run_all.py'
# simulação: gera netlists e roda o LTspice em lote (Windows, python do KiCad; .raw fora do OneDrive, ver runs_dir.py)
"C:\Program Files\KiCad\10.0\bin\python.exe" 03_Simulacao\executa_b.py
# releitura dos .raw e figuras (WSL; não rodar junto com o LTspice)
wsl -d Ubuntu -- bash -c 'cd /mnt/c/.../Projeto_Flyback/03_Simulacao && python3 analisa_curto.py <raw> 60 380 && python3 hiccup_tempos.py <raw> 60 380 && python3 plota_curto.py <raw> 60 380 && python3 analisa_transitorios.py && python3 plota.py regime_90V_100pct regime_264V_100pct partida_90V degrau_90V sem_snubber_264V'
# KiCad: esquemático → ERC/netlist → placement → roteador → placa → DRC → cobertura das regras → exportações
wsl -d Ubuntu -- bash -c 'cd /mnt/c/.../Projeto_Flyback/04_KiCad && python3 gera_sch.py && python3 utils/fp_info.py && python3 placement.py && python3 router.py && python3 completa_rotas.py'
"C:\Program Files\KiCad\10.0\bin\python.exe" 04_KiCad\gera_pcb.py
"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe" pcb drc --severity-all --schematic-parity --refill-zones --format json -o 04_KiCad\drc_B.json 04_KiCad\fonte_flyback_12V3A.kicad_pcb
"C:\Program Files\KiCad\10.0\bin\python.exe" 04_KiCad\utils\testa_regras.py
"C:\Program Files\KiCad\10.0\bin\python.exe" 04_KiCad\utils\comprimento_redes.py > 04_KiCad\comprimento_redes.txt
# BOM, tabelas, relatório
wsl -d Ubuntu -- bash -c 'cd /mnt/c/.../Projeto_Flyback/05_BOM_Custo && python3 bom.py'
"C:\Program Files\KiCad\10.0\bin\python.exe" 06_Relatorio\diagrama_blocos.py
# relatório num comando: tabelas -> seção 7 (medicoes.json + telas do osciloscópio) -> preenche o template -> conferência -> HTML e PDF
"C:\Program Files\KiCad\10.0\bin\python.exe" 06_Relatorio\gera_relatorio.py
# montagem: guia (template → valores da simulação/cálculo) e pedido de compra (da BOM)
"C:\Program Files\KiCad\10.0\bin\python.exe" 08_Montagem\preenche_guia.py
"C:\Program Files\KiCad\10.0\bin\python.exe" 08_Montagem\pedido_compra.py
# slides (Chrome headless, página 297 × 167 mm definida no @page do slides.html)
"C:\Program Files\Google\Chrome\Application\chrome.exe" --headless=new --disable-gpu --no-pdf-header-footer --run-all-compositor-stages-before-draw --virtual-time-budget=20000 --print-to-pdf=07_Apresentacao\APRESENTACAO_MATEUS_SALGADO_PROJETO.pdf 07_Apresentacao\slides.html
```

Ferramentas: Python 3 (numpy, matplotlib) no WSL Ubuntu e python do KiCad (numpy) no Windows; LTspice 26; KiCad 10 (kicad-cli, pcbnew); pandoc; Chrome headless (PDF); LibreOffice (xlsx). Os `.raw` de 0,1–1,8 GB ficam **só** em `C:\Users\mateu\ELP2_sim_runs\REV_B`, fora do OneDrive e do git; `03_Simulacao/runs/` guarda `.log`, `.net`, `medidas.json` e as janelas; `runs_dir.copia_raws()` copia um caso para `runs/` quando for preciso reler.
