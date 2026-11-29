# Guia de montagem e ensaio – Fonte flyback 12 V / 3 A (UC3845) – **Revisão B1 (23/11/2026)**

Este guia serve para a decisão **montar ou não montar** (Possibilidade II do enunciado) e, se a decisão for montar, para executar o protótipo com segurança e validar os resultados de projeto. Os valores de projeto vêm de `02_Calculos/resultados/RESULTADOS_TEORIA.md` (cálculo) e de `03_Simulacao/runs/medidas.json` (simulação) **da revisão B1**; nenhum valor deste guia é medição física. As referências de componentes (R, C, D, TP…) são as do esquemático B1 (`04_KiCad/fonte_flyback_12V3A_esquematico.pdf`).

> **O que mudou da B para a B1 (leia antes de comprar ou enrolar).**
> - **Transformador:** passou para o núcleo disponível **E-30/15/14 (Thornton NEE-30/15/14, IP12R, empilhamento duplo do 30/15/7)** com **30/5/7 espiras, entreferro total 0,46 mm, B = 0,17 T, L<sub>p</sub> = 299 µH** (mesmo L<sub>p</sub> e n ≈ 6: o resto do circuito não muda). Com o dobro da seção, o B no limite de corrente do UC3845 fica em 0,31 T na A<sub>e</sub> e 0,38 T na seção mínima, abaixo da saturação do IP12R a 100 °C (≈ 0,39 T); no E-30/15/7 chegava a 0,43 T na seção mínima. **Se o T1 já foi enrolado num E-30/15/7, ele precisa ser refeito** no E-30/15/14 (núcleo e carretel novos; o carretel tem 12 terminais e a PCI muda o footprint do T1).
> - **Placa:** a PCI de 2 camadas (FR-4, 140 × 90 mm) e os seus Gerbers estão **superados**. A B1 é de **face simples** (fenolite FR-2 1,6 mm, cobre só embaixo, 110 × 100 mm, sem máscara), com jumpers de fio no lado dos componentes. Não pedir nem corroer a placa antiga.
> - **Componentes:** D1 STPS20150CT (150 V), dissipadores Fischer FK 224 parafusados em Q1 e D1, R5/R6 de 3 W em pé, R15 de 2 W, C9 de 250 V, R11 = 1 kΩ, R13 = 47 Ω, fusível TR5 de 300 V (Littelfuse 383) em soquete, opto LTV-817M de 400 mil; verificação por bloco (27/11): R14 = 1,5 kΩ, R19 = 866 Ω, C8 = 3,3 nF (antes 4,7 kΩ / 2,74 kΩ / 1 nF). Os laços de corrente JP1/JP2 foram removidos. Lista completa na seção 2.

> **Atenção – rede elétrica.** O primário fica em até 370 V CC (264 VAC) e **não é isolado da rede**. Lâmpada em série limita corrente e variac ajusta tensão: **nenhum dos dois isola**. Energize o protótipo somente pelo **transformador isolador do laboratório** (ou pela bancada isolada e supervisionada pelo responsável), mantenha o **terra de proteção do osciloscópio ligado** e meça o primário só com **sonda diferencial** especificada para a tensão diferencial (≥ 700 V), tensão de modo comum e categoria (CAT II 600 V ou superior). Nunca ligue a garra de terra de uma sonda comum a qualquer ponto do primário. O capacitor de barramento C1 (150 µF / 400 V) guarda **≈ 10 J** a 370 V: antes de tocar na placa, descarregue com **resistor de 4,7 kΩ / 10 W de fio** com cabos isolados (τ ≈ 0,7 s; potência inicial 29 W, energia absorvida 10 J, dentro da capacidade de pulso de um resistor de 10 W) e **confirme < 30 V com multímetro CAT II 600 V** antes de manusear. Na placa de face simples **sem máscara** todo o cobre do primário fica exposto por baixo: apoie a placa em espaçadores isolantes, nunca sobre a bancada metálica, e não a vire energizada. O ensaio de curto-circuito na saída só é liberado com os limites da seção 5.4.

## 1. Critérios para decidir montar ou não

| Critério | Possibilidade I (só projeto + Tarefa Extra) | Possibilidade II (protótipo) |
|---|---|---|
| Custo | zero | BOM B1 ≈ **US$ 43,00 por fonte** com a PCI rateada em 5 placas (≈ R$ 237); saída de caixa para 1 exemplar comprando o lote mínimo de 5 placas ≈ US$ 63 (43,00 − 5,00 + 25) antes de fretes, impostos e mínimos, ou menos se a placa de face simples for corroída no laboratório; com sobressalentes, ver `PEDIDO_COMPRA.md`; detalhes em `05_BOM_Custo/custo.md` |
| Prazo | relatório pronto | compra (2–4 semanas importado; 1 semana lojas BR) + PCI de face simples (1 dia se corroída no laboratório) + enrolar o trafo (2–3 h) + montagem com jumpers (4 h) + ensaios (4 h) — apresentação em **21/12/2026** |
| Bancada necessária | nenhuma | transformador isolador, variac, osciloscópio com sonda diferencial, multímetro CAT II, wattímetro de potência ativa (ou V·I com sonda de corrente), carga eletrônica ou resistores 4 Ω/40 W e 8 Ω/20 W, medidor LCR (L<sub>p</sub> e L<sub>lk</sub>), termômetro IR ou termopar |
| Risco técnico | — | enrolamento do transformador (L<sub>p</sub>, L<sub>lk</sub> e isolação), disponibilidade do STF13N65M2 e do STPS20150CT (substitutos listados), ajuste do entreferro, qualidade da corrosão (ilhas e fendas) |
| Ganho na avaliação | relatório + Tarefa Extra (13 itens) | "o funcionamento do circuito é levado em conta na avaliação" (plano de ensino) + formas de onda experimentais |

Recomendação: montar se houver acesso à bancada isolada com sonda diferencial e supervisão; caso contrário, entregar a Possibilidade I com a Tarefa Extra (modelo em `09_Tarefa_Extra/`).

## 2. Lista de compra (revisão B1)

Lista completa com part numbers e preços de referência em `05_BOM_Custo/BOM.xlsx`; quantidades para um protótipo com sobressalentes em `08_Montagem/PEDIDO_COMPRA.md` (gerado da mesma BOM). Mudanças da revisão B1 (23/11/2026) em relação à B:

| Ref. | Revisão B | Revisão B1 | Por quê |
|---|---|---|---|
| T1 | E-30/15/7, 42 / 7 / 9 espiras, 0,45 mm, 294 µH | **E-30/15/14, 30 / 5 / 7 espiras, entreferro total 0,46 mm, 299 µH, carretel 12 pinos** | B = 0,17 T no nominal e 0,31 T (A<sub>e</sub>) / 0,38 T (A<sub>mín</sub>) no limite de corrente, abaixo da saturação (0,39 T a 100 °C) |
| T1i | fita de poliéster fora da BOM | **3 camadas de fita de poliéster entre primário e secundário + fita de margem 3 mm** (ou TIW no secundário) | isolação reforçada dentro do trafo |
| D1 | STPS20H100CT (100 V) | **STPS20150CT (150 V)** | a simulação dá 86–89 V de pico reverso (89 % de 100 V) |
| HS1, HS2 | clip de mola Aavid 574502B (24 °C/W) | **Fischer FK 224 SA 220 1 (18 °C/W), parafusado M3 + pasta térmica** | o clip de mola não prende o TO-220FP. **Conferir na peça:** o catálogo Fischer (pág. C 11) também classifica o FK 224 como de encaixe por lingueta, sem furo M3 desenhado, nas variantes “220 1” e “220 2”; se a lingueta não prender o TO-220FP, fixar com parafuso M3 + porca pelo furo do encapsulamento (furar a chapa) |
| ISO2 | — | **mica + bucha para D1** | a aba do D1 é o catodo (+12 V) |
| R5, R6 | 18 kΩ / 2 W | **18 kΩ / 3 W, em pé, corpo 2 mm acima da placa** | no limite de corrente o grampo dissipa 3 W por resistor |
| R15 | 15 Ω / 1/2 W | **15 Ω / 2 W** | P = C·V²·f<sub>s</sub> ≤ 0,9 W (264 V~) |
| C9 | 2,2 nF / 100 V | **2,2 nF / 250 V** (filme PP) | mesma razão do D1 |
| R11, C3 | 330 Ω / 100 pF (τ = 33 ns) | **1 kΩ / 100 pF (τ = 100 ns)** | filtra melhor o pico de borda no ISENSE |
| R13 | 100 Ω | **47 Ω** | VCC ≥ 10,7 V com 5 % de carga (simulado); o hiccup no curto continua garantido |
| U1 | UC3845 | **UC3845BN (versão B obrigatória)** | com R3 + R4 = 164 kΩ, a versão sem "B" (I<sub>start</sub> até 1 mA) não parte em 90 V~ |
| U3 | PC817X2NSZ9F (300 mil) | **LTV-817M rank A (400 mil, CTR 80–160 %)** | 6,4 mm entre ilhas do primário e do secundário; o rank A fica na faixa de CTR usada no projeto da malha (0,5–1,6). Com o rank B (CTR até 2,6) a margem de ganho cai para ≈ 5 dB: **não comprar rank B, C ou D** |
| F1 | 5 × 20 T2A em clipes Keystone 3517 | **TR5 T2A / 250 V em soquete Littelfuse 560** | footprint da placa; troca sem dessoldar |
| CX2 | B32922 (passo 15 mm) | **B32921 (passo 10 mm)** | footprint |
| C14 | X7R 270 nF | **filme MKS2 270 nF** | capacitância estável (f<sub>z</sub> não se desloca) |
| CY1 | Y1 2,2 nF (M), ao PGND | **Y1 2,2 nF tolerância K, de BULK ao retorno do secundário, junto ao T1** | fuga ≤ 0,24 mA |
| C3, C4, C6–C8 | MLCC de passo 2,5 mm | **MLCC de passo 5 mm** | ilha ≥ 2 mm na face simples |
| JP1, JP2 | laços para sonda de corrente | **removidos** | placa de face simples |
| PCI | 2 camadas FR-4 140 × 90 mm, máscara, malhas PGND/SGND | **face simples, fenolite FR-2 1,6 mm, 110 × 100 mm, sem máscara, jumpers de fio** | pode ser feita no laboratório |

**RT1 (NTC de partida):** o SL10 10002 da BOM admite 10 J; a partida a frio em 264 V~ exige ½·C·V² = 10,4 J (12,5 J com C1 +20 %). Com o SL10 10002, **partir a frio só até 240 V~** (220 V~: 7,3 J). Para ensaiar a partida a frio em 264 V~, trocar por NTC de 10 Ω com E ≥ 15 J que caiba no footprint (Ø ≤ 10,5 mm, passo 5 mm), por exemplo Vishay/Ametherm SL10 10003 (17 J). Atenção: o SL10 10003 tem passo de 7,8 mm (datasheet Vishay 24503) e não entra no footprint de 5 mm sem dobrar os terminais; a folha da Ametherm também limita o SL10 10002 a 135 µF em 240 V~ (C1 = 150 µF).

**R21 (1 Ω em paralelo com L2): não comprar.** A simulação de verificação mostrou que ele não amortece o transitório do curto (seção 5.4).

Mantidos da B: C1 150 µF/400 V, choke Schaffner RN214 2 × 10 mH / 1,2 A, R9/R10 = 0,68 Ω ∥ 0,68 Ω, compensador R<sub>z</sub> 21,5 kΩ / C<sub>z</sub> 270 nF, **Q1 = STF13N65M2 (TO-220FP isolado)**, TL431 com pinagem física K-A-REF (1-2-3), capacitor Y1 com passo 10 mm.

| Item | Importado (Mouser/Digi-Key/Farnell) | Alternativa nacional |
|---|---|---|
| MOSFET 650 V isolado | STF13N65M2 (TO-220FP); IPA65R400CE | FQPF13N65 (TO-220F) |
| Diodo de saída (≥ 150 V) | STPS20150CT | MBR20150CT (2 × 10 A, 150 V, TO-220) |
| Dissipador (Q1 e D1) | Fischer FK 224 SA 220 1 (18 °C/W) | dissipador de alumínio em U para TO-220 com R<sub>θSA</sub> ≤ 18 °C/W, **parafusado** (conferir se a lingueta do FK 224 prende o TO-220FP) |
| Ponte | GBU4J | KBP206, GBU406 |
| UC3845 | UC3845BN (ST) / UC3845BNG (onsemi) | só a versão **B** (I<sub>start</sub> ≤ 0,5 mA), DIP-8 |
| Optoacoplador 400 mil | Lite-On LTV-817M rank A | Everlight EL817 opção M (terminais largos), rank A, CTR 80–160 % |
| Fusível e soquete | Littelfuse TR5 **série 383** T 2 A / 300 V (38312000000) + soquete série 560 (250 V) | TR5 T 2 A ≥ 300 V de outro fabricante, passo 5,08 mm; as séries 372/382 são de 250 V. Para ensaiar acima de 250 V~, soldar o fusível direto nas ilhas (o soquete é de 250 V) |
| Núcleo + carretel | par E 30/15/14 de ferrite de potência (N87, 3C90 ou similar, A<sub>e</sub> ≈ 120 mm²) [conferir disponibilidade] | **Thornton NEE-30/15/14 IP12R** (núcleo do projeto, já disponível) + carretel horizontal 12 pinos (6 + 6, passo 5 mm, fileiras a 23 mm; Eletrodex, não verificado). O carretel da Thornton (CE-30/15/14-1/0-POM) **não tem pinos**. **Conferir o carretel comprado** contra o footprint do T1 (número de pinos, passo, distância entre fileiras) |
| Choke MC 2 × 10 mH / 1,2 A | Schaffner RN214-1.2-02-10M | choke 10 mH / ≥ 1 A de fonte ATX (medir L e R<sub>dc</sub>) |
| Capacitores X2/Y1 | EPCOS B32922 (CX1), B32921 (CX2) / Vishay VY1 2,2 nF K | qualquer X2 305 VAC e Y1 250 VAC certificados, mesmo passo |
| Eletrolíticos 25 V baixo ESR | Rubycon ZLH | Panasonic FR / Nichicon PW (1000 µF/25 V, 105 °C, low-ESR) |
| Fio esmaltado | 23 AWG (0,573 mm) ≈ 8 m e 28 AWG ≈ 1 m por trafo (5,5 m calculados de 23 AWG: 6,7 cm/espira) | idem; opcional: fio triplo-isolado (TIW) para o secundário |
| Fita | poliéster (Mylar) 3M 1350F-1 na largura do carretel + fita de margem 3 mm | fita de poliéster de loja de bobinagem |
| Fio para jumpers | fio nu estanhado 0,6 mm (≈ 1 m) | fio de cobre rígido descascado |

## 3. Transformador T1 – ficha de fabricação (núcleo E de ferrite E-30/15/14 IP12R = Thornton NEE-30/15/14, carretel 12 pinos)

Dados de projeto (Aula 04C, `transformador.py`): núcleo A<sub>e</sub> = 122 mm², A<sub>mín</sub> ≈ 98 mm² (estimada, a Thornton não publica), l<sub>e</sub> = 67 mm, V<sub>e</sub> = 8,17 cm³, janela 85 mm², 6,7 cm por espira. N<sub>p</sub> = **30** espiras (1 × 23 AWG), N<sub>s</sub> = **5** espiras (5 × 23 AWG em paralelo), N<sub>aux</sub> = **7** espiras (1 × 28 AWG), n = 6,0, L<sub>p</sub> alvo = **299 µH** (A<sub>L</sub> = 333 nH/esp²), entreferro total **l<sub>g</sub> = 0,46 mm** (método da aula: espaçador de **0,23 mm** entre as metades, nas três pernas) ou, só na perna central, **≈ 0,56 mm** (0,46 mm × fator de espraiamento 1,21); B<sub>pico</sub> = **0,17 T** (0,31 T na A<sub>e</sub> e 0,38 T na A<sub>mín</sub> no limite de corrente de 2,65–3,73 A, abaixo dos 0,39 T de saturação do IP12R a 100 °C), K<sub>ocup</sub> = 0,31, ΔT = 19 °C, perdas 0,53 W (núcleo) + 0,29 W (cobre). Tensões: V<sub>r</sub> = 76 V, V<sub>ds</sub> com o grampo a 1,8·V<sub>r</sub> = 507 V, D1 reverso 74 V; D + D<sub>2</sub> = 0,98 em 90 V (MCD).

Regra usada para os fios (a mesma da revisão B, Aula 04C): diâmetro de cada fio ≤ 2Δ = 0,59 mm pelo efeito pelicular em 65 kHz (Δ = 7,5/√f<sub>s</sub> = 0,029 cm) → 23 AWG; número de fios em paralelo = I<sub>ef</sub>/(J·S<sub>fio</sub>) arredondado para cima, com J = 450 A/cm². Primário: 0,81 A → 1 fio. Secundário: **5,4 A** → 1,19 mm² → **5 fios de 23 AWG** (5 × 0,258 = 1,29 mm²; um único fio de 0,6 mm, 0,28 mm², **não** substitui os cinco). Auxiliar: corrente de mA → 28 AWG por resistência mecânica.

> **Se o T1 já foi enrolado num E-30/15/7 (42/7/9 da revisão B): refazer no E-30/15/14.** Não tente "aproveitar espiras": o núcleo, o carretel, o número de espiras e o entreferro mudam.

**Pinagem fixada pela netlist** (footprint do T1 em atualização para o carretel de **12 terminais (6 + 6), passo 5 mm, fileiras a 23 mm**; mesma numeração da B nos pinos 1–10, com os pinos extras 11 e 12 sem ligação). **Conferir o carretel comprado** antes de enrolar: número de pinos, passo, distância entre as fileiras e qual fileira fica do lado do primário (medir com paquímetro e comparar com o footprint da PCI):

| Pino | Enrolamento | Liga em | Observação |
|---|---|---|---|
| 1 | primário – início (ponto) | /BULK (+ do C1) | também recebe CY1 (Y1 de BULK ao retorno do secundário) |
| 2 | — | sem ligação | pino de apoio (centro do primário, não usar) |
| 3 | primário – fim | /DRAIN (dreno de Q1, D2, TP2) | |
| 4 | auxiliar – início (ponto) | PGND (retorno do auxiliar) | |
| 5 | auxiliar – fim | /AUX (ânodo de D4 → R13 → VCC) | |
| 6 e 7 | secundário – início (ponto), **os 5 fios divididos entre os dois pinos** | SGND (retorno do secundário) | |
| 8 | — | sem ligação (blindagem opcional) | se usar folha de cobre entre primário e secundário, **não** ligar aqui: ligar ao pino 1 (bulk) pelo lado do primário |
| 9 e 10 | secundário – fim, **os 5 fios divididos entre os dois pinos** | ânodos de D1 (pinos 1 e 3 do STPS20150CT) | |
| 11 e 12 | — | sem ligação | pinos extras do carretel de 12 terminais (apoio mecânico; cortar rente se atrapalharem a isolação) |

Ordem de camadas (sanduíche, reduz a dispersão) – todos os enrolamentos no **mesmo sentido de rotação**, olhando o carretel pelos pinos do primário. Antes de começar, colar a **fita de margem de 3 mm** nas duas bordas do carretel (dispensável se o secundário for de fio triplo-isolado, TIW):

1. **Primário, 1ª metade – 15 espiras** de 23 AWG, começando no **pino 1** (ponto), terminando em fio solto (não soldar no pino 2). Cabem numa camada entre as margens (≈ 0,62 mm por espira; ≈ 11 mm úteis num carretel de 17 mm com margens de 3 mm). Uma camada de fita de poliéster.
2. **Auxiliar – 7 espiras** de 28 AWG espalhadas na largura, **início no pino 4**, fim no **pino 5**. **3 camadas de fita de poliéster** (isolação reforçada primário–secundário).
3. **Secundário – 5 espiras** com **5 fios 23 AWG em paralelo** lado a lado (ou fio TIW de seção equivalente a 1,3 mm²): **início nos pinos 6/7** (ponto), fim nos **pinos 9/10**. São 25 fios lado a lado (≈ 15,5 mm): com fita de margem ficam **duas camadas** (3 espiras + 2 espiras, mesma direção, uma volta de fita entre elas); com TIW e sem margem cabe numa camada. As saídas dos fios do secundário passam por cima da fita de margem, com espaguete isolante até o pino. **3 camadas de fita de poliéster.**
4. **Primário, 2ª metade – 15 espiras** de 23 AWG em série com a 1ª (continuar o fio solto), terminando no **pino 3**. Fita externa, 2 camadas.
5. Pontos (início de cada enrolamento): pino 1 (primário), pino 4 (auxiliar), pinos 6/7 (secundário). Com essa polaridade a tensão do secundário e do auxiliar aparece **durante o bloqueio** de Q1 (flyback); os ânodos de D1 e de D4 ficam nos fins dos enrolamentos (pinos 9/10 e 5).
6. Montar o núcleo com **espaçador de 0,23 mm** entre as duas metades (papel/poliéster calibrado, nas três pernas; entreferro total 0,46 mm) **ou** entreferro **só na perna central** (≈ 0,5 mm lixado: 0,46 mm pela fórmula da aula, ≈ 0,56 mm com o espraiamento do fluxo) **ou** núcleo com gap de fábrica A<sub>L</sub> ≈ 333 nH/esp² (Thornton NEE-30/15/14-325-IP12R, 325 nH ± 15 % → L<sub>p</sub> ≈ 292 µH). Em todos os casos o entreferro final se ajusta pela medida de L<sub>p</sub> (tabela abaixo). Presilhas ou fita.

Verificações antes de montar na placa:

| Ensaio | Como | Aceite |
|---|---|---|
| L<sub>p</sub> | LCR em 10–100 kHz nos pinos 1–3 | 269–329 µH (299 ± 10 %); alto → mais gap; baixo → menos gap (ajustar só o entreferro, não as espiras) |
| L<sub>lk</sub> | pinos 1–3 com 6/7 curto-circuitados a 9/10 | < 9 µH (3 % de L<sub>p</sub>); se maior, refazer o sanduíche |
| Relação e fase | senoide de 5 V / 10 kHz do gerador nos pinos 1–3; medir 6/7–9/10 e 4–5 com osciloscópio, pontos alinhados | 30:5 → 0,83 V (±5 %) e 30:7 → 1,17 V (±5 %), mesma polaridade dos pontos |
| Isolação primário–secundário | megôhmetro 500 V entre (1,3,4,5) e (6,7,9,10), se disponível | ≥ 100 MΩ (procedimento definido com o laboratório; sem hi-pot sem equipamento adequado) |
| Saturação a frio | pulso de tensão de bancada nos pinos 1–3 com resistor shunt e osciloscópio; ver onde i(t) deixa de ser rampa reta | rampa reta até ≥ 3,8 A (acima de 3,73 A, o limite máximo do UC3845) |
| **Saturação a quente (obrigatório antes do curto e da partida em 264 V)** | repetir o pulso com o núcleo a 80–100 °C (termopar no núcleo; aquecer com soprador, ou logo após 30 min a plena carga no bloco 4), levando a rampa **direto até ≥ 3,8 A** | rampa reta até ≥ 3,8 A. Motivo: pela seção mínima do núcleo (A<sub>mín</sub> ≈ 98 mm², estimada) a corrente de saturação a 100 °C é ≈ 3,8 A (4,8 A pela A<sub>e</sub>), praticamente igual ao limite máximo de 3,73 A: a folga existe só no cálculo. **Se a rampa curvar abaixo de 3,7 A: trocar R9/R10 de 0,68 Ω para 0,75 Ω** (R<sub>s</sub> = 0,375 Ω, limite 2,40–3,38 A; em 90 V/100 % ainda V<sub>cs</sub> = 0,77 V < 0,9 V) |
| Encaixe | os 5 fios do secundário entram nos pinos, a altura total das camadas cabe no carretel e **os pinos do carretel coincidem com o footprint do T1 na PCI** (12 pinos, passo 5 mm, fileiras a 23 mm) | sim |

## 4. Ordem de montagem da placa de face simples (por blocos, testando cada um)

A placa B1 tem **cobre só na face de baixo** (solda) e os componentes em cima. Use a serigrafia/desenho de montagem `04_KiCad/imagens/pcb_silk.png` e a camada de cobre `04_KiCad/imagens/pcb_B.Cu.png` (revisão B1).

**Preparar a placa:**

1. Conferir a corrosão contra o desenho do cobre: nenhuma trilha interrompida ou em curto, ilhas ≥ 2 mm inteiras, furos de 0,8–1,3 mm conforme o componente.
2. **Fendas de isolação** (1,2 mm, fresadas ou serradas): sob Y1 + T1 e sob o optoacoplador, exatamente sobre a linha da barreira primário–secundário. Sem rebarba de cobre na borda.
3. Sem máscara de solda: **estanhar ou envernizar** o cobre logo após a corrosão (verniz deixando as ilhas livres), para não oxidar.
4. Não há malha de terra: os retornos do primário (PGND) e do secundário (SGND) são trilhas largas, separados pela barreira de isolação (≥ 6,4 mm + fendas). Os dois lados só se comunicam pelo T1, pelo opto e pelo CY1 (Y1, de BULK ao retorno do secundário).

**Soldar, nesta ordem** (do mais baixo para o mais alto; ferro ≤ 350 °C e ≤ 3 s por ilha, porque a ilha da fenolite descola com calor excessivo):

1. **Primeiro os jumpers de fio (W)**, rentes à placa, **fio nu 0,6 mm**: W1…Wn conforme a lista de jumpers da PCI (`04_KiCad/rotas.json`). Conferir cada jumper com a lista (rede e posição) antes de soldar; nenhum jumper atravessa a barreira primário–secundário.
2. Resistores de 1/4 W e 1 W → diodos → soquete DIP-8 → cerâmicos MLCC de passo 5 mm e filmes pequenos (C3, C4, C6–C9, C14) → TL431 (TO-92, lado plano conforme serigrafia: pinos K-A-REF = 1-2-3) → opto LTV-817M (pino 1 marcado) → eletrolíticos pequenos.
3. **R5 e R6 (18 kΩ / 3 W) e R15 (15 Ω / 2 W) em pé, com o corpo 2 mm acima da placa** (calço de papelão de 2 mm durante a solda): dissipam ≈ 1 W em regime e até 3 W no limite de corrente.
4. **Q1 e D1 nos dissipadores Fischer FK 224** (montar o conjunto fora da placa e depois soldar): Q1 (TO-220FP, **sem mica**, já é isolado) com pasta térmica fina, preso pela lingueta do FK 224 ou, se ela não prender o encapsulamento isolado, por parafuso M3 + porca; D1 (TO-220, **aba = catodo, +12 V**) com **mica + bucha isolante** e pasta. Medir com o multímetro: **sem continuidade entre a aba de D1 e o dissipador** (escala de MΩ). Soldar primeiro os pinos de fixação do dissipador, depois os terminais do semicondutor.
5. Bornes J1 e J2, **soquete do fusível F1** (o fusível TR5 só entra antes do bloco 1), NTC, varistor, X2 (CX1, CX2), **CY1 (Y1) de BULK ao retorno do secundário, junto ao T1, sobre a fenda** → choke L1 (pinos 1-2 e 3-4 são os enrolamentos; pontos em 1 e 3), indutor L2 → C1 (150 µF/400 V) → **T1 por último**, conferindo a pinagem da seção 3.
6. Limpar o fluxo (isopropílico) e inspecionar por baixo com lupa: pontes de solda entre ilhas próximas, ilhas levantadas, fendas livres.

**Bloco 1 – Entrada e retificador** (sem Q1, sem U1, sem T1): pelo isolador + variac a 127 V; medir V<sub>bulk</sub> ≈ 175 V entre TP1 e TP9; sem aquecimento; varistor e NTC frios. Desligar e descarregar C1 (ver aviso).

**Bloco 2 – Controle (UC3845BN) sem potência**: desligado da rede e com C1 descarregado; alimentar TP5 (VCC) com fonte de bancada 15 V / 50 mA contra TP9 (PGND). Medir: TP6 (VREF) = 5,0 V; dente de serra no pino 4 (1,2–2,8 V, ≈ 130 kHz); pino 6 (saída): pulsos de ≈ 13 V em **≈ 65 kHz** com razão cíclica ≤ 48 %. Consumo 15–20 mA. Inserir Q1 e verificar TP4 (gate): bordas limpas, sem oscilação.

**Bloco 3 – Potência em tensão reduzida**: com T1 montado, isolador + variac a 40–60 VAC, carga 40 Ω (0,3 A). A partida pelo R3/R4 pode levar vários segundos nessa tensão. Verificar V<sub>o</sub> subindo e regulando em 12 V; TP2 (dreno, sonda diferencial): rampa e patamar do grampo sem ringing excessivo; TP3 (SW): triângulo de corrente até ≈ 0,3 V (× 1/0,34 Ω). Se V<sub>o</sub> passar de 13 V sem regular: TL431/opto (R16/R17, LED).

**Bloco 4 – Tensão plena**: 127 V e depois 220 V pelo isolador; carga 10 % → 50 % → 100 % (4 Ω/40 W). Medir a tabela da seção 5. 30 min a plena carga e temperaturas (IR/termopar): Q1 e D1 (dissipadores), T1, R5/R6, R15, NTC, C1, C10–C12.

**Bloco 5 – Transitórios**: degraus 50 ↔ 100 % nos dois sentidos (carga eletrônica); partida a frio em 90 V e 264 V (variac); o **curto-circuito só com os limites da seção 5.4**.

## 5. Grandezas esperadas e critério de aceite

Origem de cada valor: **C** = cálculo (`RESULTADOS_TEORIA.md`), **S** = simulação LTspice B1 (`medidas.json`), **M** = medição física (a preencher no ensaio).

### 5.1 Regime permanente

| Grandeza | Onde medir | C | S (B1) | Aceite |
|---|---|---|---|---|
| V<sub>o</sub> (0,3–3 A, 90–264 V) | J2 / TP10–TP11 | 12,04 V | 12,07–12,08 V | 11,4–12,6 V |
| Ondulação de chaveamento (p-p, 20 MHz) | TP10 | 2,6 mV (após LC) | ≤ 6,8 mV | ≤ 120 mV |
| Excursão total de V<sub>o</sub> em ciclos inteiros da rede | TP10 | — | ≤ 9,9 mV | ≤ 120 mV |
| f<sub>sw</sub> | TP4 ou pino 6 | 64,7 kHz | 64,7 kHz | 60–70 kHz |
| V<sub>bulk</sub> mín. (90 V, 3 A, 50 Hz) | TP1 | 104 V (150 µF) | 103,7 V | ≥ 95 V |
| I<sub>p</sub> (90 V, 3 A) | TP3 ÷ 0,34 Ω | 2,12 A | 2,05 A | ≤ 2,5 A |
| V<sub>ds</sub> máx (264 V, 3 A) | dreno (diferencial) | 504 V (522 V com L<sub>lk</sub> 3 %) | 483 V (498 V com L<sub>lk</sub> 3 %) | **≤ 520 V** (80 % de 650 V); se passar: L<sub>lk</sub> alta → refazer o sanduíche |
| V<sub>rev</sub> máx em D1 | D1 (K–A) | 75 V | 86 V | ≤ 120 V (80 % de 150 V) |
| Rendimento em plena carga (potência ativa) | wattímetro ou v(t)·i(t) | 81,7–82,8 % (82,8 % em 220 V) | 82,0–84,6 % (84,6 % em 220 V; ≈ 83,5 % somando as perdas do núcleo e da DCR real do L2) | esperado 83–84 % em 220 V; ≥ 82 % (hipótese de cálculo). Registrar a meta interna de 85 % como **não atingida** |
| VCC a 100 % | TP5 | 14,4–14,9 V | 16,2–16,4 V | 12–18 V |
| VCC a 10 % / 5 % de carga (90 e 264 V) | TP5 | 11,6–13,0 V / 9,4–11,4 V (I<sub>CC</sub> máx. / típ.) | 13,8–14,0 V / ≥ 12,2 V (I<sub>CC</sub> 11 mA); ≥ 11,4 V com I<sub>CC</sub> = 17 mA | **> 9 V**, sem hiccup (o UVLO desliga em até 8,2 V). Se ficar abaixo: **R13 de 47 Ω para 33 Ω** e repetir o ensaio de curto (o hiccup precisa continuar) |
| Pico de borda no CS em carga leve (264 V, 10 % e 5 %) | TP8 (pino 3, após o filtro) | τ = 100 ns | pico ≤ 0,097 V após o filtro; nível de corte 0,130 V (10 %) e 0,087 V (5 %) | pico abaixo do nível de corte, sem pulsos truncados nem funcionamento errático. Se houver: **C3 de 100 pF para 220 pF** (τ = 220 ns < t<sub>on,mín</sub>/2 ≈ 260 ns) |
| Temperaturas após 30 min a plena carga (90 V e 264 V) | IR/termopar no dissipador, no núcleo e no corpo | T<sub>j</sub> 67 / 82 °C com T<sub>a</sub> = 40 °C (Q1 / D1 com mica); ΔT do trafo 19 °C | — | dissipadores de Q1 e D1 ≤ 70–80 °C; T1: ΔT ≤ 40 °C; L2: ΔT ≤ 25 °C; R5/R6 e R15 sem escurecer; C1 frio (> 10 mm de R5/R6) |
| V<sub>rev</sub> em D1 com a L<sub>lk</sub> real (264 V) | D1 (K–A), diferencial | — | 89 V (L<sub>lk</sub> 3 %) | ≤ 120 V (80 % de 150 V) |

### 5.2 Partida a frio (C1 e C5 descarregados)

| Grandeza | C | S (B1) | Aceite |
|---|---|---|---|
| Tempo até UVLO (8,4 V) em 90 / 264 V | 4,3 s / 1,0 s (I<sub>start</sub> típ.) | 7,34 s / 1,05 s (I<sub>start</sub> máx.) | < 10 s |
| V<sub>o</sub> ≥ 11,4 V após o início do chaveamento | — | 8,7 ms / 8,6 ms | < 50 ms, sem sobretensão > 12,6 V |
| V<sub>ds</sub> máx na partida a frio em 264 V | 522 V (no limite de corrente) | 517 V | **≤ 552 V** (85 % de 650 V, critério de transitório); se passar: L<sub>lk</sub> alta → refazer o sanduíche |
| VCC mínimo logo após o UVLO (afundamento) | — | 8,31 V (I<sub>CC</sub> 11 mA); 8,28 V com I<sub>CC</sub> = 17 mA | > 7,6 V típ. (desliga em 7,0–8,2 V): a partida não pode reiniciar |
| Pico de I<sub>p</sub> na partida (primeiros ciclos, saída em zero → sem reset do núcleo) | 2,65–3,73 A (limite ciclo a ciclo; B ≤ 0,31 T) | 3,69 A por < 1 ms | ≤ 3,8 A por < 1 ms; parar se > 4 A ou se durar > 2 ms |

### 5.3 Degraus de carga 50 ↔ 100 %

| Grandeza | S (B1) | Aceite |
|---|---|---|
| Afundamento / sobressinal de V<sub>o</sub> (90 V e 264 V) | 90 V: -108 mV na subida / +108 mV na descida; 264 V: -107 / +108 mV | dentro de 11,4–12,6 V |
| Retorno à faixa ± 1 % / ± 0,5 % | não sai de ± 1 % (desvio máx. 108 mV); ± 0,5 % em 3,9 ms | < 5 ms, sem oscilação sustentada |

### 5.4 Curto-circuito na saída – limites para liberar o ensaio

Comportamento previsto (simulação B1, 220 V): ao aplicar o curto o primário sobe por alguns ciclos acima do limite (não há reset do núcleo com a saída em zero) até 8,2 A e V<sub>ds</sub> = 570 V; em seguida a limitação ciclo a ciclo segura I<sub>p</sub> em 3,5 A, D1 conduz 15,7 A eficazes e, com R13 = 47 Ω, o VCC cai e o CI **desliga por UVLO**: cálculo 165 ms até o UVLO, 133 ms de recarga, 14,2 ms ligado por tentativa, ciclo de trabalho da falha 9,7 %; simulação B1 **230 ms até o UVLO e 127 ms desligado**. Ao remover o curto a fonte religa na tentativa seguinte do hiccup (simulação: I<sub>p</sub> 3,5 A, VCC mín. 8,2 V, V<sub>o</sub> volta a 12,06 V sem sobretensão).

O pico de aplicação de 8,2 A vem do **modelo linear** do transformador. No núcleo real, acima de ≈ 3,8 A (0,39 T a 100 °C na seção mínima; ≈ 4,8 A pela A<sub>e</sub>; B = 0,17 T em 2,12 A) a indutância cai e a corrente sobe **mais depressa** até o comparador cortar (atraso de 150–300 ns): a saturação não encurta o transitório, ela o agrava. Os picos simulados ficam dentro dos limites pulsados dos datasheets (Q1: I<sub>DM</sub> = 40 A, ST DocID026893 rev. 2; D1: I<sub>FSM</sub> = 180 A, STPS20150CT rev. 8), mas é por isso que o primeiro ensaio é em 127 V, curto e com critério de parada.

**Curto em 264 V (simulação de verificação, curto de 10 mΩ, modelo linear do T1 e do L2):** sem amortecimento, V<sub>ds</sub> = 644 V (99 % de 650 V) e I<sub>p</sub> = 8,64 A na aplicação; com R21 = 1 Ω em paralelo com L2, V<sub>ds</sub> = 633 V (97 %) e I<sub>p</sub> = 8,31 A. Critério de liberação: V<sub>ds</sub> ≤ 585 V (90 % de 650 V) na aplicação. **O R21 de 1 Ω não resolve** (o banco C10–C12 ainda vai a -2,33 V: a impedância característica do laço banco–L2–curto, √(L2/C) ≈ 33 mΩ, é muito menor que 1 Ω, e o resistor quase não amortece) e **não foi adotado**. Com um curto de 50 mΩ, mais próximo da chave e do fio da bancada, não há escada: V<sub>ds</sub> = 508 V e I<sub>p</sub> = 3,31 A. Um Schottky reverso no banco (1N5822, anodo em SGND e catodo em VOUT, soldado nas ilhas de C12) limita o banco a -1,43 V e o dreno a 578 V; fica como alternativa, não montada. Portanto o curto em 264 V continua condicionado à medição em 220 V (abaixo).

**Ordem do ensaio de curto:** 127 V → 220 V, 2 s cada, medindo I<sub>p</sub> (TP3) e V<sub>ds</sub> (sonda diferencial, disparo na aplicação). **264 V só se** (1) V<sub>ds</sub> na aplicação do curto em 220 V ficou ≤ 520 V, ou (2) o Schottky reverso no banco (alternativa acima) estiver montado e o ensaio de saturação a quente tiver passado. Com o SL10 10002 no RT1, energizar em 264 V só com o NTC já morno (ver seção 2). Em qualquer tensão confirmar o hiccup (VCC abaixo de 7,6 V em ≈ 150–250 ms) e o religamento ao remover o curto.

Liberação do ensaio físico de curto **somente** se: (a) a simulação B1 mostrar o desligamento por UVLO e a recuperação (documentado em `06_Relatorio`, seção de simulação); (b) o ensaio de saturação do T1 (seção 3) mostrar rampa reta até ≥ 3,8 A; (c) o ensaio for feito com isolador, carga por chave de curto com resistência ≤ 50 mΩ e fio curto, a 127 V primeiro; (d) duração máxima de **2 s** no primeiro ensaio, com osciloscópio em TP3 (corrente) e VCC (TP5); (e) critério de parada: I<sub>p</sub> sustentada > 3,8 A (acima do limite máximo do CI, 3,73 A), VCC não cair abaixo de 8 V em 300 ms (simulação: 230 ms), ou aquecimento de D1 > 100 °C. Só depois de confirmado o hiccup, estender para 30 s.

## 6. Diagnóstico rápido

| Sintoma | Causa provável | Ação |
|---|---|---|
| Não parte, VCC oscila entre 7,6 e 8,4 V | auxiliar invertido (pinos 4/5) ou N<sub>aux</sub> errado (7 espiras na B1, E-30/15/14); UC3845 sem "B" (I<sub>start</sub> alto) | conferir fase (seção 3) e o part number de U1; medir V(pino 5) no bloqueio |
| V<sub>o</sub> sobe acima de 13 V e não regula | TL431 montado invertido (K-A-REF), opto invertido, R16/R17 | medir V<sub>KA</sub> (2–6 V) e corrente do LED |
| Fusível queima na primeira ligação | polaridade do primário invertida (forward), gap zero (saturação), curto entre ilhas na face de cobre, jumper W no lugar errado | medir L<sub>p</sub> e conferir pontos; inspecionar a face de baixo; conferir a lista de jumpers |
| Funciona mas falha de forma intermitente | ilha levantada ou trinca de solda na fenolite (componentes pesados: T1, C1, L1, dissipadores) | refazer a solda com mais estanho; não apoiar a placa pelos componentes |
| V<sub>ds</sub> > 550 V ou ringing forte | L<sub>lk</sub> alta, R5/R6 ou C2 errados, D2 lento | medir L<sub>lk</sub>; usar UF4007 |
| Ruído audível / instabilidade em carga leve | modo burst em 5–10 % (normal em modo corrente de pico MCD) | aceitar ou aumentar C<sub>z</sub> |
| R5/R6 > 100 °C no corpo em regime | L<sub>lk</sub> > 3 % | refazer o enrolamento em sanduíche |
| Hiccup em carga leve (VCC < 9 V a 5–10 %) | N<sub>aux</sub> menor que 12, D4 lento, consumo do CI acima do previsto (até 17 mA) | conferir N<sub>aux</sub> e a fase; reduzir R13 de 47 Ω para 33 Ω e **repetir o ensaio de curto** (o hiccup precisa continuar) |
| Pulsos truncados ou funcionamento errático em 264 V com 5–10 % | pico de borda no CS (TP8) passa do nível de corte | C3 de 100 pF para 220 pF |
| Rampa de I<sub>p</sub> (TP3) curva no fim com o T1 quente | saturação do núcleo na seção mínima | R9/R10 de 0,68 Ω para 0,75 Ω |
| D1 quente e dissipador "vivo" (+12 V) | mica ou bucha ausente/furada | desmontar, trocar a mica, medir a isolação aba–dissipador |

## 7. Pontos de medição (revisão B1)

TP1 BULK (+), TP2 DRAIN (dreno de Q1, **só sonda diferencial**), TP3 SW (tensão no R<sub>sense</sub> = corrente do primário × 0,34 Ω), TP4 GATE, TP5 VCC, TP6 VREF, TP7 COMP, TP8 CS (pino 3, depois do filtro de 1 kΩ / 100 pF), TP9 PGND, TP10 VO, TP11 SGND. A B1 **não tem laços de corrente** (JP1/JP2 removidos com a placa de face simples): a corrente do primário sai de TP3; a corrente de entrada se mede com sonda de corrente no cabo de fase entre o isolador e J1; a potência de entrada, com wattímetro de potência ativa (V<sub>ef</sub>·I<sub>ef</sub> dá potência aparente).
