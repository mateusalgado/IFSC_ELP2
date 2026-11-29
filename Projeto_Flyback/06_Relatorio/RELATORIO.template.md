<!--
ESTE É O TEMPLATE. Os trechos entre chaves duplas, como {{fsw}} ou {{eta_220}}, são MARCADORES preenchidos automaticamente
por preenche_relatorio.py com os resultados dos scripts (02_Calculos/resultados/*.json, 03_Simulacao/runs/*.json,
03_Simulacao/ltspice_real/medidas_real.json, 05_BOM_Custo/custo.json, 04_KiCad/rotas.json, erc.json, drc_B1.json e medidas_layout.json).
Edite o texto à vontade, mas não apague nem altere os marcadores. O arquivo gerado (RELATORIO.md) é sobrescrito a cada geração:
  wsl: python3 06_Relatorio/gera_tabelas.py  →  python 06_Relatorio/preenche_relatorio.py  →  python 06_Relatorio/build.py  (HTML autossuficiente + PDF)
As contas aparecem como equações em LaTeX ($$ ... $$): fórmula = substituição numérica = resultado com unidade, precedidas de uma frase
com o que se calcula e o critério (aula). O build converte as equações em MathML (pandoc --math-method=mathml), sem depender de rede.
Estrutura: Plano de Ensino (Introdução, Fundamentação, Materiais e métodos, Resultados = seções 4 a 8, Conclusão, Referências)
e itens do Enunciado do Projeto Semestral (Tema II, Possibilidade II). O relatório descreve só o projeto da placa final.
-->

# Projeto de uma fonte chaveada flyback 12 V / 3 A com entrada universal e controle por UC3845

**Instituto Federal de Educação, Ciência e Tecnologia de Santa Catarina** · Campus Florianópolis · Departamento Acadêmico de Eletrônica · Engenharia Eletrônica

| | |
|---|---|
| **Disciplina** | ELP22109 – Eletrônica de Potência II (2026-2) |
| **Trabalho** | Projeto Semestral – Tema II (Possibilidade II: protótipo) |
| **Aluno** | Mateus Salgado Barboza Costa |
| **Professor** | Joabel Moia |
| **Data** | 24/11/2026 |
| **Entrega** | 21/12/2026 |

**Indicadores do projeto**

| Indicador | Valor | Observação |
|---|---|---|
| Entrada | 90–264 V~ | 50/60 Hz, universal |
| Saída | 12 V / 3 A | 36 W, isolada |
| Topologia | Flyback MCD | {{fsw}} kHz, modo corrente de pico |
| Rendimento em 220 V [S] | {{eta_220}} % | meta 85 %, cálculo {{eta_calc_220}} % |
| V<sub>ds</sub> máx. em 264 V [S] | {{vds_264}} V | {{vds_264_pct}} % de 650 V |
| Regulação [S] | {{vo_min}}–{{vo_max}} V | ondulação ≤ {{vopp}} mV |
| Curto-circuito [S] | hiccup | UVLO em {{hic_uvlo_s}} ms, {{hic_rec_s}} ms desligado |
| Placa [CAD] | face simples | fenolite FR-2, {{pcb_w}} × {{pcb_h}} mm, DRC sem erros |

**Resumo.** Este relatório apresenta o projeto de uma fonte CA-CC isolada de 36 W (12 V / 3 A) com entrada universal de 90 a 264 V~, desenvolvida no Tema II do projeto semestral: ponte retificadora com filtro capacitivo seguida de um conversor flyback em condução descontínua, controlado pelo UC3845B em modo corrente de pico e regulado por TL431 e optoacoplador. O projeto segue a metodologia da disciplina (Aula 03): parte da especificação, dimensiona cada estágio com as equações das Aulas 02 a 08 — proteções, filtro de EMI, capacitor de *bulk*, transformador, MOSFET e perdas, grampo RCD, diodo e filtro de saída, componentes do CI, compensador e dissipadores —, verifica as escolhas por simulação no LTspice e termina no esquemático, na lista de materiais com custo e no layout de uma placa de face simples em fenolite. Na simulação a saída fica entre {{vo_min}} e {{vo_max}} V em toda a faixa de entrada e de carga, o rendimento é de {{eta_220}} % em 220 V~, a tensão máxima no MOSFET é de {{vds_264}} V ({{vds_264_pct}} % da nominal) e o curto-circuito termina em desligamento por subtensão do CI (*hiccup*). Um segundo esquemático no LTspice, com os modelos SPICE dos fabricantes, confirma esses resultados com diferenças de poucos por cento. A placa passou no verificador de regras do KiCad sem erros. O protótipo está em preparação; ainda não há medições.

## 1. Introdução

### 1.1 Objetivo e aplicação

O objetivo do trabalho é projetar um conversor estático conforme o Tema II do Enunciado do Projeto Semestral: retificador em ponte completa a diodos com filtro capacitivo seguido de uma fonte chaveada flyback com o CI dedicado UC3845, proteções contra surtos da rede, filtro de EMI, grampeamento da tensão sobre o transistor (*snubber*) e malha fechada da tensão de saída, com saída menor que 25 V. Escolhemos uma fonte de mesa de **12 V / 3 A (36 W)** com entrada universal **90–264 V~**, da classe das fontes usadas em roteadores, câmeras de CFTV, fitas de LED e pequenos equipamentos de automação. A faixa universal cobre as redes de 127 V e 220 V previstas no enunciado com a mesma placa.

A figura 1 mostra a arquitetura. No primário estão as proteções (fusível, NTC e varistor), o filtro de EMI, a ponte, o capacitor de *bulk*, o MOSFET com o grampo RCD e o circuito de comando (UC3845B alimentado por resistor de partida e depois pelo enrolamento auxiliar). No secundário estão o diodo Schottky, o banco de capacitores e o pós-filtro LC. A realimentação cruza a barreira de isolação pelo optoacoplador.

![Figura 1 – Diagrama de blocos da fonte com os valores adotados.](assets/diagrama_blocos.svg)

### 1.2 Especificações e requisitos

A tabela 1 reúne os requisitos — os do enunciado e os fixados por nós — e mostra como cada um foi verificado. As etiquetas indicam a origem do número: [C] cálculo, [S] simulação, [CAD] verificação no KiCad, [M] medição (seção 3.4).

**Tabela 1 – Requisitos e verificação.**

| Requisito | Especificado | Origem do requisito | Verificação | Resultado |
|---|---|---|---|---|
| Tensão de entrada | 90–264 V~, 50/60 Hz | enunciado (220 V ou multitensão) | cálculo + simulação em 90/127/220/264 V | V<sub>o</sub> {{vo_min}}–{{vo_max}} V em toda a faixa [S] |
| Tensão e corrente de saída | 12,0 V ± 5 %, 0,15–3,0 A (36 W) | escolha nossa (< 25 V) | simulação de 5 a 100 % de carga | regulação < 0,1 % [S] |
| Ondulação de saída | ≤ 120 mV p-p | prática para fontes de mesa | simulação (comutação e ciclos de rede) | ≤ {{vopp}} mV / ≤ {{ripple_tot}} mV [S] |
| Frequência de comutação | 65 kHz | compromisso tamanho × perdas; D ≤ 0,5 no UC3845 | R<sub>T</sub>/C<sub>T</sub> | {{fsw}} kHz [C] |
| Rendimento | meta 85 % em 220 V | boa prática para 36 W | simulação em plena carga | {{eta_220}} % em 220 V; {{eta_min}}–{{eta_max}} % na faixa [S] |
| Tensão no MOSFET | ≤ 80 % de 650 V (520 V) em regime; ≤ 85 % (552 V) na partida; ≤ 90 % (585 V) em falha | Aula 03 (margem de tensão) | simulação em 264 V, L<sub>lk</sub> 2 e 3 %, partida, curto | {{vds_264}} V em regime, {{vds_part_264}} V na partida, {{vds_aplic}} V na aplicação do curto em 220 V [S] |
| Tensão no diodo de saída | ≤ 80 % de V<sub>RRM</sub> | Aula 03 | simulação em 264 V | {{vd1_sim}} V = {{vd1_pct}} % de {{dio_vrrm}} V [S] |
| Proteções | fusível, NTC, varistor, limite ciclo a ciclo, hiccup no curto, grampo RCD | enunciado (surtos, snubber); Aula 07 (curto) | cálculo + simulação do curto | desligamento por UVLO em {{hic_uvlo_s}} ms e religamento após a remoção [S] |
| Filtro de EMI | X2 + choke de modo comum + X2 + Y1 | enunciado | cálculo (curva ideal) | f<sub>DM</sub> {{f_dm}} kHz, f<sub>CM</sub> {{f_cm}} kHz [C]; medição com LISN pendente |
| Isolação | transformador + opto + 6,4 mm na PCI | IEC 62368-1 (reforçada, 250 V) | construção do T1, opto de 400 mil, regras do DRC | fita tripla + margem de 3 mm no T1; LTV-817M; {{pcb_dist_pp}} mm medidos na placa [CAD] |
| Estabilidade | margem de fase ≥ 45° | Aula 05 | modelo de pequenos sinais + degraus simulados | MF {{pm}}° (mín. {{pm_min}}°) [C]; degraus sem oscilação [S] |
| Construção | PTH, face simples | Aula 08; Possibilidade II | DRC e ERC no KiCad | fenolite FR-2, {{pcb_w}} × {{pcb_h}} mm; DRC: {{drc_err}} erros; ERC: {{erc_status}} [CAD] |

### 1.3 Itens do enunciado e onde são atendidos

**Tabela 2 – Itens exigidos pelo enunciado (Tema II, Possibilidades I e II).**

| Item do enunciado | Seção |
|---|---|
| Levantamento das características elétricas, requisitos e aplicação | 1.1, 1.2 |
| Proteções contra surtos da rede; filtro de EMI | 4.1, 4.2 |
| Projeto físico do transformador | 4.4 |
| Escolha do transistor: cálculo de perdas e escolha do dissipador | 4.5, 4.11 |
| Grampeamento da tensão sobre o transistor (snubber) | 4.6 |
| Escolha dos diodos e dos capacitores | 4.3, 4.6–4.8, 4.12 |
| Componentes associados ao CI e escolha do driver | 4.9 |
| Malha fechada da tensão de saída | 4.10 |
| Simulação do conversor | 5 |
| Esquemático completo e layout da PCI (potência e comando) | 6 |
| Lista de materiais com part number e custo, incluindo a PCI | 7 |
| Resultados experimentais (Possibilidade II) | 8 (plano de ensaios; medições pendentes) |

## 2. Fundamentação teórica

Esta seção resume o funcionamento de cada bloco e as equações usadas no dimensionamento da seção 4. A notação segue a das aulas.

### 2.1 Retificador com filtro capacitivo e proteções de entrada

A ponte só conduz perto do pico da tensão da rede, quando a tensão retificada supera a do capacitor de *bulk*. A corrente de entrada é pulsada, com fator de potência baixo e distorção harmônica alta (Aula 06, slides 17, 20 e 32; o exemplo sem correção do slide 35 tem FP = 0,59 e THD = 100 %). Para 36 W não é exigida correção do fator de potência (a IEC 61000-3-2, classe D, se aplica a partir de 75 W). Entre os picos o capacitor fornece a energia da carga, e a tensão mínima no vale define a razão cíclica máxima do flyback. Supondo que o capacitor sustente a carga durante todo o semiciclo, o balanço de energia dá:

$$\frac{1}{2}\,C_b\left(V_{pk}^2-V_{b,\text{mín}}^2\right)=\frac{P_{in}}{2\,f_{\text{rede}}}\quad\Rightarrow\quad C_b=\frac{P_{in}}{f_{\text{rede}}\left(V_{pk}^2-V_{b,\text{mín}}^2\right)}$$

A estimativa despreza o tempo de condução da ponte e é conservadora; o valor final foi obtido pela simulação numérica do retificador (seção 4.3). As proteções seguem a Aula 07: fusível de ação lenta, com corrente nominal calculada na condição de maior corrente (menor tensão de rede) e velocidade escolhida pela corrente de partida (slides 15 a 18); termistor NTC para limitar a corrente de energização do capacitor (slide 19); varistor para grampear surtos da rede (slide 14):

$$I_{\text{fus}}\approx 2{,}5\,I_{in,\text{rms,máx}}\qquad I_{\text{inrush}}=\frac{V_{pk,\text{máx}}}{R_{NTC}+R_s}$$

$$V_{RRM,\text{ponte}}\geq 1{,}5\,V_{pk,\text{máx}}$$

### 2.2 Conversor flyback em condução descontínua

O flyback é a topologia isolada mais simples para baixa potência (Aula 07, slide 10). Com o MOSFET conduzindo, o primário recebe a tensão de *bulk* V<sub>b</sub> e a corrente cresce linearmente, armazenando energia no entreferro; no bloqueio essa energia vai para a saída pelo diodo. Em **condução descontínua (MCD)** a corrente do secundário zera antes do fim do período: o diodo não tem recuperação reversa, o MOSFET liga com corrente nula e a planta fica de primeira ordem para o controle por corrente. As relações de projeto são as da Aula 04C (slides 19 a 23), com o rendimento η e a razão cíclica máxima D<sub>máx</sub> no vale da tensão de *bulk*:

$$W=\frac{P_o}{\eta\,f_s}=\frac{1}{2}L_pI_p^2\qquad I_p=\frac{2\,P_o}{\eta\,V_{b,\text{mín}}\,D_{\text{máx}}}\qquad L_p=\frac{V_{b,\text{mín}}\,D_{\text{máx}}}{I_p\,f_s}$$

$$V_r=\frac{D_{\text{máx}}}{1-D_{\text{máx}}}\,V_{b,\text{mín}}\qquad n=\frac{N_p}{N_s}=\frac{V_r}{V_o+V_F}\qquad V_{ds,\text{máx}}=V_{b,\text{máx}}+V_c$$

$$V_{D,\text{rev}}=V_o+\frac{V_{b,\text{máx}}}{n}$$

V<sub>r</sub> é a tensão refletida ao primário durante a desmagnetização e V<sub>c</sub> a tensão do grampo (seção 2.5). O MOSFET é o interruptor adequado para esta faixa — acima de 50 kHz, abaixo de 1600 V e baixa potência (Aula 01, slide 17).

### 2.3 Controle por corrente de pico com o UC3845

O UC3845 reúne oscilador, amplificador de erro, comparador de corrente, *latch*, proteção de subtensão (UVLO) e *driver* (Aula 05, slide 41; Aula 07, slide 23). As relações usadas são as do datasheet (UVLO: liga em 8,4 V e desliga em 7,6 V):

$$f_{\text{osc}}\approx\frac{1{,}72}{R_T\,C_T}\qquad f_s=\frac{f_{\text{osc}}}{2}\ (D\leq 50\ \%)\qquad V_{CS}=\frac{V_{COMP}-1{,}4}{3}\leq 1\ \text{V}$$

$$I_{\text{lim}}=\frac{V_{CS,th}}{R_s}$$

O comparador encerra cada pulso quando a tensão no resistor de sensoriamento R<sub>s</sub> atinge o limiar, o que dá limitação de corrente ciclo a ciclo. O CI parte por um resistor ligado ao *bulk* e depois é alimentado pelo enrolamento auxiliar. Se a saída entra em curto, a tensão do auxiliar também cai, o capacitor do VCC descarrega até o UVLO, o CI desliga, o resistor de partida recarrega o capacitor e o CI tenta de novo — é o modo *hiccup*:

$$t_{UVLO}=\frac{C_{VCC}\,(V_{aux}-7{,}6)}{I_{CC}-I_{\text{start}}}\qquad t_{\text{recarga}}=\frac{C_{VCC}\,(8{,}4-7{,}6)}{I_{\text{start}}-I_{ST,\text{CI}}}$$

$$V_{CC}\approx V_{aux}-V_{D}-\frac{I_{CC}\,R_{13}}{D_2}$$

A última expressão mostra o compromisso do resistor série do auxiliar (R13): em MCD o auxiliar só carrega o capacitor durante a desmagnetização D<sub>2</sub>, que encolhe em carga leve. R13 grande filtra os picos de dispersão que, no curto, manteriam o VCC acima do UVLO; R13 pequeno mantém o VCC em carga leve.

A limitação ciclo a ciclo só funciona enquanto o núcleo é desmagnetizado a cada ciclo. Com a saída em curto, a tensão refletida cai a poucos volts e o tempo mínimo de condução do CI (atraso do comparador e do *driver* mais o filtro do pino CS) acrescenta corrente que o bloqueio não consegue retirar; a corrente cresce em degraus até que as quedas resistivas do secundário equilibrem o ciclo (seção 4.9).

**Driver.** O MOSFET tem o *source* no mesmo terra do CI, então o comando não precisa de isolação (Aula 05, slide 9); usa-se a saída *totem-pole* do próprio UC3845 com o circuito básico não isolado da Aula 05 (slides 11 e 12): resistor de *gate*, diodo em antiparalelo para acelerar o bloqueio e resistor *gate*-*source* contra disparo indevido (slide 10).

**Realimentação.** A tensão de saída é comparada com a referência do TL431 e o erro atravessa a isolação pelo optoacoplador até o pino COMP (Aula 05, slides 44 a 46). O compensador tipo 2 é formado pelo TL431 com R<sub>z</sub>–C<sub>z</sub>, e o polo do optoacoplador com o *pull-up* entra no modelo da malha; o critério é margem de fase ≥ 45°:

$$V_o=2{,}495\left(1+\frac{R_a}{R_b}\right)\qquad f_z=\frac{1}{2\pi R_zC_z}\qquad f_{p,\text{opto}}=\frac{1}{2\pi R_{pu}C_p}$$

### 2.4 Transformador de alta frequência

O transformador do flyback é, na prática, um indutor acoplado: a energia de cada ciclo fica no entreferro. O roteiro da Aula 04C (slides 19 a 30) tem 14 passos — dados de entrada, produto de áreas, entreferro, espiras, perdas no núcleo, profundidade de penetração, bitolas, resistências, perdas no cobre, elevação de temperatura e fator de ocupação:

$$A_eA_w=\frac{1{,}1\,P_o\cdot 10^4}{k_w\,k_p\,J\,f_s\,B_{\text{máx}}}\qquad l_g=\frac{2\,\mu_0\,W}{B_{\text{máx}}^2\,A_e}\qquad N_p=\frac{B_{\text{máx}}\,l_g}{\mu_0\,I_p}$$

$$L_p=\frac{\mu_0\,N_p^2\,A_e}{l_g}$$

$$\Delta=\frac{7{,}5}{\sqrt{f_s}}\ \text{(cm)},\ d_{\text{fio}}\leq 2\Delta\qquad S_{\text{fio}}=\frac{I_{\text{rms}}}{J}$$

$$\Delta T=(P_{\text{núcleo}}+P_{\text{cobre}})\,R_t,\ R_t=23\,(A_eA_w)^{-0{,}37}\qquad K_{\text{ocup}}=\frac{A_{w,\text{nec}}}{A_w}\leq 0{,}7$$

A profundidade de penetração vem do efeito pelicular e as perdas no núcleo da equação de Steinmetz (Aula 04A, slides 12 e 15). Com entreferro, a densidade de fluxo é proporcional à corrente do primário, B = L<sub>p</sub>·I/(N<sub>p</sub>·A). Por isso acrescentamos ao roteiro uma verificação: no **maior pico que o circuito permite** — o limite de corrente do UC3845, com a tolerância do limiar e o atraso do comparador — B deve ficar abaixo da saturação do ferrite **quente** (B<sub>sat</sub> ≈ {{b_sat}} T a 100 °C no IP12R) na **seção mínima** do núcleo. Se o núcleo saturasse, a indutância cairia e a corrente subiria mais depressa do que o comparador consegue acompanhar. O modelo de simulação usa indutores lineares e não representa a saturação; a margem precisa ser garantida no cálculo.

### 2.5 Grampeamento da tensão no interruptor (snubber RCD)

A indutância de dispersão L<sub>lk</sub> não transfere energia ao secundário; no bloqueio ela provoca uma sobretensão no dreno que, sem proteção, ultrapassaria a tensão do MOSFET (Aula 07, slides 36 a 38). O grampo RCD absorve essa energia em um capacitor mantido na tensão V<sub>c</sub> e a dissipa no resistor; o TVS é a alternativa (slide 39). Enquanto o diodo do grampo conduz, o primário continua entregando energia ao capacitor, daí o fator V<sub>c</sub>/(V<sub>c</sub> − V<sub>r</sub>). Quanto menor V<sub>c</sub>, menor a tensão no dreno e maior a perda:

$$E=\frac{1}{2}L_{lk}I_p^2\qquad P=E\,f_s\,\frac{V_c}{V_c-V_r}\qquad R=\frac{V_c^2}{P}\qquad C\geq\frac{1}{(\Delta V_c/V_c)\,R\,f_s}$$

### 2.6 Perdas e dissipação

As perdas nos semicondutores e o cálculo térmico seguem a Aula 02. No MOSFET, a condução usa R<sub>DS(on)</sub> na temperatura de operação (slide 18); em MCD a entrada em condução ocorre com corrente nula e sobra a descarga de C<sub>oss</sub>. No diodo, a perda é a de condução, com o modelo V<sub>0</sub> + R<sub>d</sub> (slides 7 e 15):

$$P_{\text{cond}}=R_{DS(on)}(T_j)\,I_{\text{rms}}^2\qquad P_{\text{off}}=\frac{1}{2}V_{ds}\,I_p\,t_f\,f_s\qquad P_{\text{on}}=\frac{1}{2}C_{oss}V_{ds}^2f_s$$

$$P_{\text{diodo}}=V_0\,I_{\text{méd}}+R_d\,I_{\text{rms}}^2$$

$$T_j=T_a+P\,R_{\theta JA}\ \text{(sem dissipador)}\qquad R_{\theta SA}\leq\frac{T_j-T_a}{P}-R_{\theta JC}-R_{\theta CS}$$

O circuito térmico é o da Aula 02 (slide 27) e o cálculo do dissipador segue os slides 59 a 62. Adotamos T<sub>a</sub> = 40 °C (interior do gabinete, Aula 03, slide 4) e T<sub>j</sub> ≤ 125 °C. Como critério, **um componente dispensa dissipador só se T<sub>j</sub> sem ele ficar abaixo de 100 °C**: a folga cobre a incerteza de R<sub>θJA</sub>, que depende da placa e da ventilação. Na montagem, a aba metálica tem o potencial do dreno ou do catodo; se o dissipador não puder ter esse potencial, entram mica e bucha isolante (slides 35 e 36).

### 2.7 Capacitores

O capacitor real tem resistência (RSE) e indutância série; a RSE provoca ondulação de tensão e perdas, P<sub>RSE</sub> = RSE·I<sub>ef</sub>² (Aula 03, slide 27). A escolha segue os critérios do slide 49 — capacitância mínima, tensão máxima, corrente eficaz, temperatura, perdas (RSE na frequência de trabalho), custo e volume —, e a vida útil do eletrolítico cai com a temperatura e com a corrente eficaz (slides 39 e 40). Para o banco de saída do flyback, com ΔV<sub>C</sub> a parcela capacitiva da ondulação:

$$C_{\text{mín}}=\frac{I_o\,(1-D_2)}{f_s\,\Delta V_C}\qquad RSE_{\text{máx}}=\frac{\Delta V_o-\Delta V_C}{I_{s,pk}}$$

$$I_{C,\text{rms}}\leq I_{\text{ripple}}\ \text{de catálogo (105 °C)}$$

Cada tecnologia tem seu uso (Aula 03, slide 46): o eletrolítico de alumínio armazena muita energia em pouco volume, mas tem RSE alta e vida limitada pela temperatura; o filme de polipropileno suporta pulsos de corrente e tensão alta com perdas muito baixas; o filme de poliéster é estável e barato em baixa tensão; os capacitores de segurança X2 e Y1 são ensaiados para falhar de modo seguro ligados à rede; o cerâmico C0G é estável com tensão e temperatura, mas só existe em valores pequenos; o cerâmico X7R tem alta capacitância por volume, mas perde capacitância com a tensão e a temperatura.

### 2.8 Filtro de EMI

A comutação gera ruído conduzido em modo diferencial (entre fase e neutro) e em modo comum (entre os condutores e o terra, principalmente pela capacitância entre os enrolamentos do transformador). O filtro de entrada é previsto na metodologia (Aula 03, slide 52) e no layout (Aula 08, slide 49). O choke de modo comum tem alta indutância para a corrente de modo comum e só a sua dispersão age em modo diferencial; os capacitores X2 fecham o filtro π diferencial e o Y1 devolve a corrente de modo comum ao primário. Acima da frequência de corte, cada filtro LC atenua cerca de 40 dB por década:

$$f_{DM}=\frac{1}{2\pi\sqrt{L_{lk,\text{choke}}\,C_{X,eq}}},\ \ C_{X,eq}=\frac{C_{X1}C_{X2}}{C_{X1}+C_{X2}}\qquad f_{CM}=\frac{1}{2\pi\sqrt{L_{CM}\cdot 2C_Y}}$$

$$I_{\text{fuga}}=2\pi f\,C_Y\,V$$

### 2.9 Layout de placa de circuito impresso

A Aula 08 organiza o layout em etapas: planejamento (área, tecnologia — face simples, dupla ou multicamadas —, inserção e solda; slide 4), disposição dos componentes por função, com fluxo de potência linear da entrada para a saída e componentes quentes e magnéticos afastados (slides 16 a 20), e roteamento: trilhas comutadas curtas, sem ângulos de 90° (slides 23 e 24), larguras e distâncias pela corrente e pela tensão conforme a IPC-2221 (slides 24, 60 e 61), terra de sinal separado do terra de potência **com uma única ligação** e sem laços (slide 26), *driver* junto ao transistor (slide 26), desacoplamento de 100 nF junto ao CI e sinais de medida em par com a sua referência (slide 33), seção de layout do datasheet do CI (slide 34) e pontos de medida no protótipo (slide 49). Um plano de terra contínuo é recomendado quando há camadas para dedicá-lo (slide 25); em face simples isso não existe, e a solução é o retorno em estrela (seção 6.4).

## 3. Materiais e métodos

### 3.1 Fluxo de projeto

O trabalho segue o roteiro da Aula 03 (slides 4, 5, 52 e 53): projetar no pior caso de tensão, carga e temperatura; pré-escolher os semicondutores por tensão e corrente e depois verificar perdas e temperatura; dimensionar magnéticos, capacitores, proteções e filtros; e validar por simulação antes de montar. As etapas foram:

1. **Especificação** – requisitos e hipóteses (seção 1.2 e tabela 4).
2. **Cálculo** – dimensionamento estágio por estágio, com scripts Python que gravam os resultados em arquivos JSON (seção 4).
3. **Simulação** – LTspice em lote, com os valores do cálculo, nos pontos extremos e nos transitórios, e um esquemático com os modelos dos fabricantes (seção 5).
4. **Esquemático e PCI** – KiCad 10, com as regras de distância escritas no verificador de regras (DRC) (seção 6).
5. **Lista de materiais e custo** (seção 7).
6. **Montagem e ensaio** – plano por blocos, com critérios de aceite (seção 8).

As seções 4 a 8 formam os resultados do trabalho. Como cada etapa lê os resultados da anterior, o relatório, o esquemático, a lista de materiais e a simulação usam os mesmos valores.

### 3.2 Ferramentas

**Tabela 3 – Ferramentas e scripts por etapa.**

| Etapa | Referência | Ferramenta / script | Saída | Origem |
|---|---|---|---|---|
| Entrada, proteções, EMI | Aulas 03, 06, 07, 08 | `02_Calculos/entrada.py`, `emi.py` | *bulk*, proteções, filtro de EMI | [C] |
| Flyback e transformador | Aula 04C | `flyback.py`, `transformador.py` | n, L<sub>p</sub>, núcleo, espiras, fios, perdas, ΔT | [C] |
| Capacitores e grampo | Aulas 03 e 07 | `saida.py`, `snubber.py` | banco de saída, pós-filtro LC, grampo RCD | [C] |
| Semicondutores | Aulas 02 e 03 | `semicondutores.py` (contraprova no Power Stage Designer 5) | MOSFET, diodo, ponte, T<sub>j</sub> | [C] |
| CI, driver e malha | Aula 05 | `uc3845.py`, `compensador.py` | R<sub>T</sub>/C<sub>T</sub>, R<sub>s</sub>, partida, hiccup, compensador | [C] |
| Simulação em lote | LTspice ({{n_casos}} casos) | `03_Simulacao/gera_netlist.py`, `executa_b.py`, `analisa_*.py` | medidas, transitórios | [S] |
| Simulação com modelos dos fabricantes | LTspice, modelos ST, TI e Vishay | `03_Simulacao/ltspice_real/gera_asc_real.py`, `prints_ltspice.py` | esquemático e formas de onda | [S] |
| Esquemático e placa | Aula 08, IPC-2221B, IEC 62368-1 | KiCad 10, `04_KiCad/gera_sch.py`, `placement.py`, `router_1f.py`, `exporta_fab.py` | ERC, DRC, Gerbers, 3D | [CAD] |
| Lista de materiais | distribuidores (out./nov. 2026) | `05_BOM_Custo/bom.py` | `BOM.xlsx`, `custo.xlsx` | — |

### 3.3 Hipóteses de projeto

**Tabela 4 – Hipóteses de projeto.**

| Hipótese | Valor | Justificativa |
|---|---|---|
| Rendimento, η | 0,82 | conservador para 36 W com grampo RCD; o orçamento de perdas dá {{eta_calc_min}}–{{eta_calc_max}} % [C] e a simulação {{eta_min}}–{{eta_max}} % [S] |
| Razão cíclica máxima, D<sub>máx</sub> | 0,43 | abaixo dos 0,5 do UC3845, com folga para o atraso do comparador |
| Vale do *bulk* para o projeto, V<sub>b,mín</sub> | {{vb_proj}} V | hipótese conservadora; com o capacitor escolhido o vale é {{vb_min}} V [C] |
| Densidade de fluxo, B<sub>máx</sub> | {{b_max}} T | no limite de corrente B chega a {{b_lim_typ}}–{{b_lim_max}} T na A<sub>e</sub> e {{b_lim_amin}} T na seção mínima, abaixo de B<sub>sat</sub> ≈ {{b_sat}} T a 100 °C (seção 4.4) |
| J; k<sub>w</sub>; k<sub>p</sub> | 450 A/cm²; 0,4; 0,3 | valores da Aula 04C para flyback |
| Dispersão, L<sub>lk</sub> | 2 % de L<sub>p</sub> (verificação a 3 %) | enrolamento intercalado; a medir no transformador real |
| Grampo RCD | V<sub>c</sub> = 1,8·V<sub>r</sub> | compromisso perda × V<sub>ds</sub> (seção 4.6) |
| Temperaturas | T<sub>a</sub> = 40 °C; T<sub>j</sub> ≤ 125 °C; sem dissipador só se T<sub>j</sub> ≤ 100 °C | Aulas 02 e 03; folga para a incerteza de R<sub>θJA</sub> |
| Frequência nas contas | f<sub>s</sub> = 65 kHz | valor de projeto; o oscilador montado dá {{fsw}} kHz (seção 4.9), diferença de 0,4 % |

### 3.4 Origem dos números e apresentação das contas

Cada valor traz uma etiqueta de origem: **[C]** cálculo (scripts de `02_Calculos`), **[S]** simulação LTspice (`03_Simulacao`), **[CAD]** verificação no KiCad (ERC/DRC) e **[M]** medição física. Valores de catálogo são indicados como "datasheet". Na seção 4, cada conta é apresentada como nas tarefas anteriores da disciplina: uma frase diz o que se calcula e o critério (com a aula de origem), e a equação traz a fórmula, a substituição numérica e o resultado com unidade. Os números das equações são os mesmos gravados pelos scripts nos arquivos JSON.

## 4. Projeto e dimensionamento

Os estágios aparecem na ordem do caminho da energia, da rede para a saída, seguidos do comando, da malha e dos dissipadores. Para cada estágio: função, critério (aula), memória de cálculo, decisão e componente escolhido, com a margem obtida.

### 4.1 Entrada e proteções

**Função.** Proteger a fonte e a rede contra sobrecorrente, corrente de energização e surtos. **Critério.** Aula 07, slides 14 a 19, no pior caso de corrente (90 V~, plena carga) e de tensão (264 V~).

::: calc
Memória de cálculo 1 – potência de entrada e proteções (`entrada.py`; Aula 07)

A potência de entrada usa o rendimento adotado nas hipóteses (tabela 4):

$$P_{in}=\frac{P_o}{\eta}=\frac{36}{0{,}82}=\mathbf{ {{pin_w}} }\ \text{W}$$

Com o capacitor de *bulk* escolhido (seção 4.3), a simulação numérica do retificador em 90 V~ dá I<sub>pico</sub> = {{iin_pk_90}} A, FP ≈ {{fp_90}}, THD ≈ {{thd_90}} % e condução de ≈ {{cond_90}}° por semiciclo. O fusível é dimensionado pela corrente eficaz nessa condição (Aula 07, slides 15–18):

$$I_{\text{fus}}=2{,}5\,I_{in,\text{rms,máx}}=2{,}5\times {{iin_rms}}={{fus_calc}}\ \text{A}\ \Rightarrow\ \textbf{T 2 A, TR5, ≥ 300 V~}$$

A corrente de energização em 264 V~ com o NTC frio de 10 Ω (Aula 07, slide 19), contra {{inrush_sem}} A sem limitador, fica abaixo do I<sub>FSM</sub> da ponte:

$$I_{\text{inrush}}=\frac{V_{pk,\text{máx}}}{R_{NTC}+R_s}=\frac{{{vpk_264}}}{10+{{r_serie}}}=\mathbf{ {{inrush}} }\ \text{A}$$

A energia absorvida pelo NTC na partida a frio é a energia final do capacitor de *bulk*; ela define a classe de energia do termistor:

$$E_{NTC}=\frac{1}{2}C_b\,V_{pk,\text{máx}}^2=\frac{1}{2}\times 150\cdot 10^{-6}\times {{vpk_264}}^2=\mathbf{ {{e_ntc_264}} }\ \text{J}$$

Com C1 +20 % são {{e_ntc_264_c20}} J, e em 220 V~, {{e_ntc_220}} J. O varistor deve ficar acima da tensão máxima de operação, 264 V~, para não conduzir em regime (Aula 07, slide 14): **MOV de 275 V~ (S14K275)**, com tensão de grampo de ≈ 710 V a 50 A (datasheet).
:::

**Decisão e margem.** Adotou-se o fusível de 2 A, {{fus_fator}} vezes a corrente eficaz máxima de entrada, de ação lenta para não queimar na energização, no formato subminiatura TR5 em soquete (troca sem dessoldar) e com **tensão nominal ≥ 300 V~**, porque a entrada vai até 264 V~ e um fusível de 250 V ficaria abaixo da tensão de trabalho; na compra confere-se I²t ≥ 0,9 A²s, o do *inrush* em 264 V~. O NTC reduz a corrente de energização de {{inrush_sem}} A para {{inrush}} A; em regime ele aquece e a resistência cai a ≈ 1 Ω, perda incluída no orçamento da seção 4.11. Adotou-se o NTC **Vishay/Ametherm SL10 10003** (10 Ω ± 20 %, 3 A, 17 J): ele cobre a partida a frio em 264 V~ com C1 +20 % (12,5 J, folga de 36 %). O SL10 10002, de 10 J, só serviria até ≈ 230 V~. O SL10 10003 tem passo de 7,8 mm e terminal de 0,8 mm, por isso o RT1 usa um *footprint* próprio (furo de 1,2 mm) (apêndice A). O fusível de 300 V é o Littelfuse 383 (TR5, 38312000000): I²t de fusão de 17,8 A²s contra 0,87 A²s do pico de ligação, dentro do fator de pulso de 22 % da Littelfuse para 10⁵ ligações (≥ 4,0 A²s).

### 4.2 Filtro de EMI

**Função.** Reduzir o ruído de comutação que volta para a rede. **Critério.** Frequências de corte bem abaixo de 150 kHz (início da faixa da CISPR 32 para emissão conduzida); choke dimensionado para a corrente eficaz de entrada em 90 V~; corrente de fuga do Y1 abaixo de 0,25 mA (Aula 03, slide 52; Aula 08, slide 49).

::: calc
Memória de cálculo 2 – filtro de entrada (`emi.py`)

O choke de modo comum tem L<sub>CM</sub> = {{l_cm_mh}} mH por enrolamento e dispersão de ≈ {{l_lk_choke}} µH; a corrente nominal deve cobrir a corrente eficaz em 90 V~, {{iin_rms}} A → **Schaffner RN214-1.2-02-10M (1,2 A a 40 °C)**. Em modo diferencial a dispersão forma um filtro π com CX1 = 220 nF e CX2 = 100 nF:

$$C_{X,eq}=\frac{C_{X1}\,C_{X2}}{C_{X1}+C_{X2}}=\frac{220\times 100}{220+100}={{cx_eq}}\ \text{nF}$$

$$f_{DM}=\frac{1}{2\pi\sqrt{L_{lk}\,C_{X,eq}}}=\frac{1}{2\pi\sqrt{ {{l_lk_choke}}\cdot 10^{-6}\times {{cx_eq}}\cdot 10^{-9}}}=\mathbf{ {{f_dm}} }\ \text{kHz}$$

Isso dá ≥ {{att_dm_195k}} dB em 195 kHz, a 3ª harmônica da comutação e a primeira dentro da faixa. Em modo comum, L<sub>CM</sub> atua com os dois lados do Y1 (C<sub>Y</sub> = 2,2 nF):

$$f_{CM}=\frac{1}{2\pi\sqrt{L_{CM}\cdot 2C_Y}}=\frac{1}{2\pi\sqrt{10\cdot 10^{-3}\times 2\times 2{,}2\cdot 10^{-9}}}=\mathbf{ {{f_cm}} }\ \text{kHz}$$

com {{att_cm_150k}} dB em 150 kHz. A corrente de fuga pelo Y1 em 250 V / 60 Hz deve ficar abaixo de 0,25 mA:

$$I_{\text{fuga}}=2\pi f\,C_Y\,V=2\pi\times 60\times 2{,}2\cdot 10^{-9}\times 250=\mathbf{ {{i_fuga}} }\ \text{mA}<0{,}25\ \text{mA}$$

Os resistores de descarga dos X2 (R1 + R2 = 2 × 470 kΩ) devem levar a tensão abaixo de 34 V em menos de 1 s depois de desligar a fonte da tomada:

$$t=R_d\,(C_{X1}+C_{X2})\ln\frac{V_{pk}}{34}=0{,}94\cdot 10^{6}\times 320\cdot 10^{-9}\times\ln\frac{373}{34}=\mathbf{0{,}72}\ \text{s}<1\ \text{s}$$
:::

![Figura 2 – Atenuação estimada do filtro de EMI nos modos diferencial e comum (emi.py) [C].](assets/emi_atenuacao.png)

**Componentes.** CX1 e CX2 são capacitores de filme **classe X2**, exigidos entre fase e neutro porque se autorregeneram e falham em aberto. CY1 é cerâmico **classe Y1** (isolação reforçada), único tipo admitido através da barreira de isolação; com tolerância de +10 % a fuga fica ≤ 0,24 mA em 264 V~. CY1 liga o *bulk* ao retorno do secundário junto ao T1, para que a corrente de modo comum do transformador volte pelo menor caminho. A curva da figura 2 é ideal; a verificação com LISN fica para o protótipo.

### 4.3 Retificador e capacitor de bulk

**Função.** Converter a tensão da rede em tensão contínua para o flyback. **Critério.** Vale da tensão de *bulk* ≥ 90 V em 90 V~ / 50 Hz mesmo com o capacitor 20 % abaixo do nominal (tolerância do eletrolítico); tensão nominal com folga sobre o pico de 264 V~; corrente eficaz dentro do catálogo (Aula 03, slide 49; Aula 06).

::: calc
Memória de cálculo 3 – capacitor de bulk e ponte (`entrada.py`)

A estimativa da seção 2.1, que supõe o capacitor sustentando a carga durante todo o semiciclo de 50 Hz, para o vale de {{vb_min}} V:

$$C_b=\frac{P_{in}}{f_{\text{rede}}\left(V_{pk}^2-V_{b,\text{mín}}^2\right)}=\frac{ {{pin_w}} }{50\times\left({{vpk_90}}^2-{{vb_min}}^2\right)}={{cb_est}}\ \mu\text{F}$$

Como a ponte conduz durante ≈ {{cond_90}}° de cada semiciclo, a estimativa é conservadora. O valor final foi escolhido pela simulação numérica do retificador com carga de potência constante (P<sub>in</sub> = {{pin_w}} W) para os valores comerciais da tabela 5: **C1 = {{c_bulk}} µF / 400 V, 105 °C**, com V<sub>b,mín</sub> = **{{vb_min}} V**, ondulação de {{vb_rip}} V e I<sub>C,rms</sub> = {{ic_bulk}} A. Em 264 V~ o pico é V<sub>b,máx</sub> = {{vb_max}} V, {{vb_pct}} % dos 400 V nominais.

A ponte deve bloquear o pico da rede com margem de 50 % (Aula 03):

$$V_{RRM}\geq 1{,}5\,V_{pk,\text{máx}}=1{,}5\times {{vpk_264}}={{vrrm_min}}\ \text{V}\ \Rightarrow\ \textbf{GBU4J (4 A / 600 V)}$$

com I<sub>méd</sub> = {{pon_imed}} A, I<sub>rms</sub> = {{pon_irms}} A e I<sub>pico</sub> = {{pon_ipk}} A por diodo; o surto de energização pede I<sub>FSM</sub> ≥ 100 A (GBU4J: 150 A).
:::

**Tabela 5 – Escolha do capacitor de bulk (90 V~, 50 Hz, plena carga) [C].**

| C | C/P<sub>o</sub> | V<sub>bulk,mín</sub> (V) | Ondulação (V) | I<sub>C,rms</sub> (A) | FP | THD (%) | Atende 90 V com −20 %? |
|---|---|---|---|---|---|---|---|
| 68 µF | 1,89 µF/W | 80,9 | 43,6 | 0,72 | 0,61 | 104 | não |
| 82 µF | 2,28 µF/W | 88,2 | 36,2 | 0,74 | 0,60 | 112 | não |
| 100 µF | 2,78 µF/W | 94,6 | 29,8 | 0,76 | 0,60 | 119 | só nominal |
| 120 µF | 3,33 µF/W | 99,4 | 24,9 | 0,78 | 0,59 | 126 | limite |
| **150 µF** | 4,17 µF/W | **104,1** | 19,9 | 0,80 | 0,58 | 132 | **sim** (≈ 100 V com −20 %, caso simulado) |

![Figura 3 – Estágio de entrada: tensão de bulk e corrente da rede em 90 e 264 V~ (entrada.py) [C].](assets/entrada_formas_de_onda.png)

**Decisão e tecnologia.** O capacitor de 150 µF é o menor valor comercial que mantém o vale acima de 90 V com a tolerância de −20 % (a simulação com 120 µF dá {{vb_120}} V [S], seção 5.6). Só o eletrolítico de alumínio fornece essa energia de sustentação em volume razoável; escolheu-se a série de 105 °C porque a vida útil do eletrolítico cresce quanto mais abaixo da temperatura nominal ele opera (Aula 03, slides 39–41).

### 4.4 Transformador

O transformador é dimensionado em duas partes: o projeto elétrico (relação de espiras e indutância) e o projeto físico (núcleo, espiras, fios, perdas e isolação), ambos pelo roteiro da Aula 04C.

#### 4.4.1 Projeto elétrico: relação de espiras e indutância

**Critério.** Operar em MCD no pior caso (vale de 90 V~, plena carga) com D ≤ D<sub>máx</sub>; tensão no dreno dentro da classe de 650 V com a tensão refletida e o grampo.

::: calc
Memória de cálculo 4 – projeto elétrico (`flyback.py`; Aula 04C, slides 19–23)

A tensão refletida que leva o conversor a D<sub>máx</sub> = 0,43 no vale de projeto, {{vb_proj}} V, pelo balanço volt-segundo do primário:

$$V_r=\frac{D_{\text{máx}}}{1-D_{\text{máx}}}\,V_{b,\text{mín}}=\frac{0{,}43}{0{,}57}\times {{vb_proj}}={{vr_calc}}\ \text{V}$$

A relação de espiras leva essa tensão à saída somada à queda do diodo (V<sub>F</sub> ≈ 0,7 V):

$$n=\frac{V_r}{V_o+V_F}=\frac{ {{vr_calc}} }{12{,}0+0{,}7}={{n_calc}}\ \Rightarrow\ \text{adotado } n=\mathbf{ {{n_real}} }\ ({{np}}:{{ns}})$$

O valor sobe para 6 porque o número de espiras tem de ser inteiro (seção 4.4.2). A corrente de pico do primário no pior caso vem da energia por ciclo:

$$I_p=\frac{2\,P_o}{\eta\,V_{b,\text{mín}}\,D_{\text{máx}}}=\frac{2\times 36}{0{,}82\times {{vb_proj}}\times 0{,}43}={{ip_calc}}\ \text{A}$$

$$L_p=\frac{V_{b,\text{mín}}\,D_{\text{máx}}}{I_p\,f_s}=\frac{ {{vb_proj}}\times 0{,}43}{ {{ip_calc}}\times 65\,000}={{lp_calc}}\ \mu\text{H}$$

$$W=\frac{P_o}{\eta\,f_s}=\frac{36}{0{,}82\times 65\,000}={{w_uJ}}\ \mu\text{J}$$

Adotou-se L<sub>p</sub> = **{{lp_real}} µH**. Em MCD a corrente de pico não depende da tensão de entrada, só da potência:

$$I_p=\sqrt{\frac{2\,P_{in}}{L_p\,f_s}}=\sqrt{\frac{2\times {{pin_w}}}{ {{lp_real}}\cdot 10^{-6}\times 65\,000}}=\mathbf{ {{ip_dcm}} }\ \text{A}$$

A razão cíclica no vale de 90 V~ com o capacitor escolhido ({{vb_min}} V) confirma a MCD com folga para D<sub>máx</sub>:

$$D=\frac{L_p\,I_p\,f_s}{V_{b,\text{mín}}}=\frac{ {{lp_real}}\cdot 10^{-6}\times {{ip_max}}\times 65\,000}{ {{vb_min}} }=\mathbf{ {{d_90}}}$$

Em 264 V~ / 10 % de carga o tempo de condução mínimo é {{ton_min}} ns, acima dos 350 ns que o UC3845 resolve. Com n = {{n_real}}, a tensão refletida e os esforços nos semicondutores ficam:

$$V_r=n\,(V_o+V_F)={{n_real}}\times 12{,}7={{vr_real}}\ \text{V}$$

$$V_{ds,\text{máx}}=V_{b,\text{máx}}+1{,}8\,V_r={{vb_max}}+{{vc}}=\mathbf{ {{vds_clamp}} }\ \text{V}\ ({{vds_pct}}\ \%\ \text{de 650 V})$$

$$V_{D,\text{rev}}=V_o+\frac{V_{b,\text{máx}}}{n}=12+\frac{ {{vb_max}} }{ {{n_real}} }=\mathbf{ {{vd_rev}} }\ \text{V}\qquad I_{s,pk}=n\,I_p={{n_real}}\times {{ip_max}}=\mathbf{ {{is_pk}} }\ \text{A}$$

A tensão reversa no diodo não inclui a oscilação da dispersão (seção 4.7). As correntes eficazes no pior caso são I<sub>s,rms</sub> = {{is_rms}} A no secundário e I<sub>C,rms</sub> = {{ic_rms}} A no banco de saída (tabela 6).
:::

**Tabela 6 – Esforços calculados por ponto de operação (correntes no vale de V<sub>bulk</sub>, tensões no pico) [C].**

| V<sub>ac</sub> | carga | D | I<sub>p</sub> (A) | I<sub>p,rms</sub> (A) | I<sub>s,pk</sub> (A) | I<sub>s,rms</sub> (A) | I<sub>c,rms</sub> (A) | V<sub>ds</sub> grampo (V) | V<sub>d,rev</sub> (V) |
|---|---|---|---|---|---|---|---|---|---|
{{esforcos_tab}}

![Figura 4 – Formas de onda calculadas em 90 e 264 V~, plena carga: corrente do primário, do secundário e tensão no dreno (flyback.py) [C].](assets/flyback_formas_de_onda.png)

#### 4.4.2 Projeto físico

**Componente.** Núcleo **E de ferrite** Thornton NEE-30/15/14 (E-30/15/14), material IP12R, com entreferro e carretel horizontal de 12 pinos: o ferrite tem perdas baixas em 65 kHz e o entreferro guarda a energia de cada ciclo (Aula 04C). **Critério.** Os passos da aula mais a verificação de saturação no limite de corrente na seção mínima do núcleo, que é o critério que decide N<sub>p</sub>.

::: calc
Memória de cálculo 5 – transformador E-30/15/14, {{np}}/{{ns}}/{{naux}} espiras (`transformador.py`, `uc3845.py`; Aula 04C, slides 21–30)

O produto de áreas mínimo (passo 2 da aula), com k<sub>w</sub> = 0,4, k<sub>p</sub> = 0,3, J = 450 A/cm² e B<sub>máx</sub> = {{b_max}} T:

$$A_eA_w\geq\frac{1{,}1\,P_o\cdot 10^4}{k_w\,k_p\,J\,f_s\,B_{\text{máx}}}=\frac{1{,}1\times 36\times 10^4}{0{,}4\times 0{,}3\times 450\times 65\,000\times {{b_max}}}=\mathbf{ {{aeaw_min}} }\ \text{cm⁴}$$

O E-30/15/14 tem A<sub>e</sub> = {{ae}} cm², A<sub>w</sub> = {{aw}} cm² e A<sub>e</sub>A<sub>w</sub> = {{aeaw}} cm⁴ (catálogo Thornton NEE-30/15/14: A<sub>e</sub> = 122 mm², l<sub>e</sub> = 67 mm, V<sub>e</sub> = 8,17 cm³). A seção mínima não é publicada; foi estimada pela perna central, 6,7 × 14,6 mm ≈ {{amin_mm2}} mm². O entreferro e as espiras pelo roteiro da aula (passos 4 e 5):

$$l_g=\frac{2\,\mu_0\,W}{B_{\text{máx}}^2\,A_e}=\frac{2\times 4\pi\cdot 10^{-7}\times {{w_uJ}}\cdot 10^{-6}}{ {{b_max}}^2\times {{ae}}\cdot 10^{-4}}={{lg_aula}}\ \text{mm}$$

$$N_p=\frac{B_{\text{máx}}\,l_g}{\mu_0\,I_p}=\frac{ {{b_max}}\times {{lg_aula}}\cdot 10^{-3}}{4\pi\cdot 10^{-7}\times {{ip_calc}}}={{np_aula_calc}}$$

A verificação de saturação acrescentada ao roteiro (seção 2.4) exige que, no maior pico permitido pelo limite de corrente, I<sub>lim,máx</sub> = {{i_lim_max}} A (seção 4.9), B fique abaixo de {{b_sat}} T na seção mínima:

$$N_p\geq\frac{L_p\,I_{\text{lim,máx}}}{B_{\text{sat}}\,A_{\text{mín}}}=\frac{ {{lp_real}}\cdot 10^{-6}\times {{i_lim_max}}}{ {{b_sat}}\times {{amin_mm2}}\cdot 10^{-6}}={{np_sat_calc}}\ \Rightarrow\ N_p=\mathbf{ {{np}} }$$

O secundário sai da relação de espiras calculada e o auxiliar da tensão desejada para o VCC, V<sub>aux</sub> ≈ 16 V mais a queda do diodo:

$$N_s=\frac{N_p}{n}=\frac{ {{np}} }{ {{n_calc}} }={{ns_calc}}\Rightarrow\mathbf{ {{ns}}}\ (n={{n_real}})$$

$$N_{aux}=N_s\,\frac{V_{aux}+V_D}{V_o+V_F}=5\times\frac{16+0{,}9}{12{,}7}={{naux_calc}}\Rightarrow\mathbf{ {{naux}}}$$

Com N<sub>p</sub> inteiro, o entreferro é recalculado para manter L<sub>p</sub>, e a densidade de fluxo nominal e no limite de corrente ficam:

$$l_g=\frac{\mu_0\,N_p^2\,A_e}{L_p}=\frac{4\pi\cdot 10^{-7}\times {{np}}^2\times {{ae}}\cdot 10^{-4}}{ {{lp_real}}\cdot 10^{-6}}=\mathbf{ {{lg}} }\ \text{mm}$$

$$B=\frac{L_p\,I_p}{N_p\,A_e}=\frac{ {{lp_real}}\cdot 10^{-6}\times {{ip_real}}}{ {{np}}\times {{ae}}\cdot 10^{-4}}=\mathbf{ {{b_real}} }\ \text{T}$$

$$B_{\text{lim}}=\frac{L_p\,I_{\text{lim,máx}}}{N_p\,A_{\text{mín}}}=\frac{ {{lp_real}}\cdot 10^{-6}\times {{i_lim_max}}}{ {{np}}\times {{amin_mm2}}\cdot 10^{-6}}=\mathbf{ {{b_lim_amin}} }\ \text{T}<B_{\text{sat}}={{b_sat}}\ \text{T}$$

Na A<sub>e</sub> o limite dá {{b_lim_typ}}–{{b_lim_max}} T (de {{i_lim_min}} a {{i_lim_max}} A). O entreferro é feito com espaçador de {{lg_esp}} mm entre as metades (A<sub>L</sub> = {{al_nh}} nH; ajuste final pela medida de L<sub>p</sub>). Os fios são limitados pelo efeito pelicular (passo 7):

$$\Delta=\frac{7{,}5}{\sqrt{f_s}}=\frac{7{,}5}{\sqrt{65\,000}}={{delta_cm}}\ \text{cm}\quad\Rightarrow\quad d_{\text{fio}}\leq 2\Delta={{dmax_cm}}\ \text{cm}\ \ (\leq 23\ \text{AWG})$$

$$S_p=\frac{I_{p,\text{rms}}}{J}=\frac{ {{ip_rms_tr}} }{450}={{s_p}}\cdot 10^{-3}\ \text{cm}^2\Rightarrow\mathbf{ {{nf_p}} }\times\mathbf{ {{awg_p}} }\ \text{AWG}$$

$$S_s=\frac{I_{s,\text{rms}}}{J}=\frac{ {{is_rms}} }{450}={{s_s}}\cdot 10^{-3}\ \text{cm}^2\Rightarrow\mathbf{ {{nf_s}} }\times\mathbf{ {{awg_s}} }\ \text{AWG}$$

O 23 AWG tem 2,58·10⁻³ cm² de cobre, então o secundário pede {{nfs_calc}} fios → {{nf_s}}; o auxiliar usa 1 × {{awg_a}} AWG. Com R<sub>p</sub> = {{rp}} mΩ e R<sub>s</sub> = {{rs_tr}} mΩ a 100 °C, as perdas são P<sub>núcleo</sub> = {{p_nuc}} W e P<sub>cobre</sub> = {{p_cu}} W, e a elevação de temperatura (passos 12 e 13) e a ocupação da janela (passo 14) ficam:

$$\Delta T=(P_{\text{núcleo}}+P_{\text{cobre}})\cdot 23\,(A_eA_w)^{-0{,}37}=({{p_nuc}}+{{p_cu}})\times {{rt_tr}}=\mathbf{ {{dt}} }\ \text{°C}\leq 40\ {}^\circ\text{C}$$

$$K_{\text{ocup}}=\frac{A_{w,\text{nec}}}{A_w}=\frac{ {{aw_nec}} }{ {{aw}} }=\mathbf{ {{kocup}}}\leq 0{,}7$$

A dispersão estimada (3 %) é de {{llk_est}} µH, entrada do grampo da seção 4.6. A isolação dentro do T1 usa **3 camadas de fita de poliéster** entre primário e secundário e **fita de margem de 3 mm** nas bordas do carretel (alternativa: fio triplamente isolado no secundário), na ordem metade do primário junto ao carretel, auxiliar, secundário e outra metade do primário (sanduíche, que reduz L<sub>lk</sub>) — IEC 62368-1, isolação reforçada; Aula 04C, slides 37–38; construção como na Power Integrations AN-18.
:::

**Tabela 7 – Núcleos E de ferrite Thornton (IP12R) candidatos, L<sub>p</sub> = {{lp_real}} µH, B = {{b_max}} T e N<sub>p</sub> mínimo para B &lt; {{b_sat}} T na seção mínima no limite de corrente [C].**

| Núcleo | A<sub>e</sub>A<sub>w</sub> (cm⁴) | l<sub>g</sub> (mm) | N<sub>p</sub>/N<sub>s</sub>/N<sub>aux</sub> | L<sub>p</sub> (µH) | P núcleo (W) | P cobre (W) | ΔT (°C) | K<sub>ocup</sub> | Atende |
|---|---|---|---|---|---|---|---|---|---|
{{nucleos}}

**Decisão.** Adota-se o E-30/15/14 (30/5/7 espiras), núcleo disponível no laboratório. Ele tem A<sub>e</sub>A<sub>w</sub> 1,7 vez o mínimo, ocupação de {{kocup}} e ΔT = {{dt}} °C, e a seção mínima fica em {{b_lim_amin}} T no limite de corrente. O E-30/15/7, de mesma largura e metade da área, só atenderia ao critério de saturação com 59 espiras e ocupação de 0,65 (tabela 7). O E-42/15 também atende, mas é superdimensionado para 36 W (A<sub>e</sub>A<sub>w</sub> 4,5 vezes o necessário), com relação de espiras 20:3 que sobe o V<sub>ds</sub> e com núcleo e área de placa maiores. A folga de saturação na seção mínima é pequena (2 %) e depende de uma A<sub>mín</sub> estimada; por isso o transformador é ensaiado a quente antes da montagem (figura 6 e seção 8). A ficha de fabricação (pinagem, ordem das camadas e ensaios de L<sub>p</sub>, L<sub>lk</sub>, relação e fase) está no guia de montagem.

![Figura 5 – Núcleos candidatos e sensibilidade das perdas à densidade de fluxo (transformador.py) [C].](assets/trafo_nucleos.png)

![Figura 6 – Densidade de fluxo no núcleo calculada a partir das correntes simuladas: em regime (seção A<sub>e</sub>) e na partida em 264 V~, nos ciclos no limite de corrente, pela A<sub>e</sub> e pela seção mínima A<sub>mín</sub> ≈ {{amin_mm2}} mm² (verifica_b1.py).](assets/fig_B_nucleo.png)

### 4.5 Interruptor e perdas

**Função.** Chavear o primário. **Critério.** Pré-escolha por tensão de bloqueio com margem (≤ 80 % da nominal), corrente de pico e eficaz no pior caso (Aula 03, slide 6); depois perdas e temperatura (Aula 02, slides 18 e 59–62), com contraprova no Power Stage Designer 5.

::: calc
Memória de cálculo 6 – MOSFET {{mos_nome}} (`semicondutores.py`; Aulas 02 e 03)

Pré-escolha: V<sub>ds,máx</sub> = {{vds_clamp}} V pede a classe de 650 V ({{vds_pct}} % ≤ 80 %); I<sub>p</sub> = {{ip_max}} A e I<sub>p,rms</sub> = {{ip_rms}} A pedem I<sub>D</sub> ≥ 4 A; encapsulamento TO-220FP (isolado). A perda de condução usa R<sub>DS(on)</sub> a 125 °C ({{rds125}} mΩ, datasheet, 2 × o valor a 25 °C) e a corrente eficaz em 264 V~ (Aula 02, slide 18):

$$P_{\text{cond}}=R_{DS(on),125}\,I_{p,\text{rms}}^2=0{,}86\times {{ip_rms_264}}^2=\mathbf{ {{p_cond_hi}} }\ \text{W}\quad(\text{em 90 V}\!\sim:\ {{p_cond_lo}}\ \text{W})$$

No bloqueio, o tempo de queda efetivo é limitado pela carga Q<sub>gd</sub> com a corrente de descarga do *gate*, t<sub>f,ef</sub> = Q<sub>gd</sub>/I<sub>g,off</sub> = {{tf_eff}} ns; a tensão é a do grampo:

$$P_{\text{off}}=\frac{1}{2}V_{ds}\,I_p\,t_{f}\,f_s=\frac{1}{2}\times {{v_off}}\times {{ip_264}}\times {{tf_eff}}\cdot 10^{-9}\times 65\,000=\mathbf{ {{p_off_hi}} }\ \text{W}$$

Em MCD a entrada em condução ocorre com corrente nula; restam a descarga de C<sub>oss</sub>, P<sub>on</sub> = {{p_on_hi}} W, e o *gate*, P<sub>gate</sub> = Q<sub>g</sub>·V<sub>g</sub>·f<sub>s</sub> = {{p_gate}} W. A perda total em 264 V~ e a temperatura sem dissipador (R<sub>θJA</sub> = 62,5 °C/W) são:

$$P_{\text{total}}={{p_cond_hi}}+{{p_off_hi}}+{{p_on_hi}}+{{p_gate}}=\mathbf{ {{p_mos_hi}} }\ \text{W}$$

$$T_j=T_a+P\,R_{\theta JA}=40+{{p_mos_hi}}\times 62{,}5=\mathbf{ {{tj_mos_sem}} }\ \text{°C}$$

T<sub>j</sub> fica abaixo dos 150 °C do datasheet, mas acima do critério de 100 °C: dissipador **recomendado** (seção 4.11). Em 90 V~ a perda é {{p_mos_lo}} W.
:::

**Tabela 8 – MOSFETs candidatos (650 V) [C].**

| MOSFET | R<sub>DS(on)</sub> 25 °C (mΩ) | P<sub>tot</sub> 90 V (W) | P<sub>tot</sub> 264 V (W) | R<sub>θJC</sub> (°C/W) | isolado | T<sub>j</sub> com FK 224 (°C) |
|---|---|---|---|---|---|---|
{{mosfets_tab}}

**Decisão.** O **{{mos_nome}}** (650 V, MDmesh M2) tem a menor perda no ponto de maior perda (264 V~) entre os candidatos isolados da tabela 8 e vem em TO-220FP, cujo corpo isolado dispensa mica entre a aba e o dissipador. A perda é dominada pela comutação em 264 V~ e pela condução em 90 V~.

### 4.6 Grampo RCD

**Função.** Absorver a energia da dispersão no bloqueio e limitar a tensão no dreno. **Critério.** V<sub>ds</sub> ≤ 520 V (80 % de 650 V) em 264 V~; resistores dimensionados para a potência no **limite de corrente**, porque a energia de dispersão cresce com o quadrado da corrente de pico (Aula 07, slides 36–39).

::: calc
Memória de cálculo 7 – snubber RCD (`snubber.py`; Aula 07)

A tensão de grampo é fixada em 1,8 vez a tensão refletida (compromisso da figura 7), e a dispersão de projeto é 2 % de L<sub>p</sub>, L<sub>lk</sub> = {{llk2}} µH:

$$V_c=1{,}8\,V_r=1{,}8\times {{vr_real}}={{vc_proj}}\ \text{V}\qquad E=\frac{1}{2}L_{lk}\,I_p^2=\frac{1}{2}\times {{llk2}}\cdot 10^{-6}\times {{ip_max}}^2={{e2}}\ \mu\text{J}$$

$$P=E\,f_s\,\frac{V_c}{V_c-V_r}={{e2}}\cdot 10^{-6}\times 65\,000\times\frac{ {{vc_proj}} }{ {{vc_proj}}-{{vr_real}} }=\mathbf{ {{p_snub_proj}} }\ \text{W}$$

$$R=\frac{V_c^2}{P}=\frac{ {{vc_proj}}^2}{ {{p_snub_proj}} }=\mathbf{ {{r_calc2}} }\ \text{kΩ}$$

Adota-se **R5 ∥ R6 = 2 × 18 kΩ = {{r_sn}} kΩ**. O capacitor mantém a ondulação de V<sub>c</sub> em 10 %:

$$C\geq\frac{1}{0{,}1\,R\,f_s}=\frac{1}{0{,}1\times {{r_calc2}}\cdot 10^{3}\times 65\,000}={{c_calc2}}\ \text{nF}\ \Rightarrow\ C_2=\mathbf{22}\ \text{nF / 630 V}$$

Com R = {{r_sn}} kΩ, a tensão de grampo real sai do equilíbrio V<sub>c</sub>(V<sub>c</sub> − V<sub>r</sub>) = E·f<sub>s</sub>·R: V<sub>c</sub> = {{vc_real}} V com L<sub>lk</sub> = 2 % e {{vc3}} V com 3 %. A potência em regime e a tensão no dreno ficam:

$$P=\frac{V_c^2}{R}=\frac{ {{vc_real}}^2}{9000}=\mathbf{ {{p2}} }\ \text{W}\ (\text{3 \%: } {{p3}}\ \text{W})$$

$$V_{ds}=V_{b,\text{máx}}+V_c={{vb_max}}+{{vc3}}=\mathbf{ {{vds3}} }\ \text{V}\ (L_{lk}=3\ \%)$$

No limite de corrente (I<sub>p</sub> até {{i_lim_max}} A, L<sub>lk</sub> = 3 %) a potência sobe com I<sub>p</sub>² para **P<sub>lim</sub> = {{p_lim}} W**, {{p_lim_r}} W em cada resistor; essa condição dura até o *hiccup* atuar. Por isso os resistores são de **3 W (PR03)**, com {{p2_r}} W cada em regime. O diodo é o **UF4007** (1 A, 1000 V, t<sub>rr</sub> 75 ns, datasheet), que conduz ≈ {{t_clamp2}} ns por ciclo.
:::

**Tabela 9 – Compromisso do grampo com a dispersão [C].**

| L<sub>lk</sub> | E/ciclo (µJ) | P (W) | R (kΩ) | C mín (nF) | t grampo (ns) | V<sub>ds</sub> máx (V) |
|---|---|---|---|---|---|---|
{{snub_tab}}

<div class="fig2">

![Figura 7 – Compromisso entre potência dissipada e tensão de grampo (snubber.py) [C].](assets/snubber_compromisso.png)

![Figura 8 – Dreno sem o grampo RCD em 264 V~ (gráfico nosso a partir da simulação): a dispersão levaria V<sub>ds</sub> a {{vds_sem}} V, acima da classe do MOSFET.](assets/sem_snubber_264V_comut.png)

</div>

**Decisão e tecnologia.** V<sub>c</sub> = 1,8·V<sub>r</sub> mantém o dreno abaixo de 520 V com perda de cerca de 2 W, a segunda maior parcela do orçamento. Com 3 % de dispersão o cálculo dá {{vds3}} V, 0,6 % acima do critério; a simulação, que inclui a recuperação de D2 e a capacitância do dreno, dá {{vds_llk3}} V (seção 5.6), e a dispersão real é medida no T1 antes da montagem. Sem o grampo a dispersão levaria o dreno a {{vds_sem}} V (figura 8), o que confirma a necessidade do *snubber* pedido no enunciado. O TVS P6KE180A levaria o dreno a ≈ 616 V e não foi adotado. O capacitor C2 é de **filme de polipropileno**: recebe a corrente de pico do primário a cada bloqueio e o PP suporta esse dV/dt com perdas muito baixas.

### 4.7 Secundário e diodo de saída

**Função.** Retificar a corrente do secundário. **Critério.** Tensão reversa simulada ≤ 80 % de V<sub>RRM</sub> (Aula 03), corrente de pico e média, perdas e temperatura (Aula 02, slides 7 e 15).

::: calc
Memória de cálculo 8 – diodo de saída e amortecimento (`semicondutores.py`, `snubber.py`)

A tensão reversa calculada é {{vd_rev}} V, mas a simulação mostra {{vd1_sim_min}}–{{vd1_sim}} V de pico em 264 V~ [S] ({{vd1_llk3}} V com L<sub>lk</sub> = 3 %), por causa da oscilação da dispersão com a capacitância do diodo. Com 100 V o diodo trabalharia a {{vd1_pct100}} % da nominal; escolhe-se a **classe de 150 V** ({{vd1_pct}} %). Com I<sub>s,pk</sub> = {{is_pk}} A, I<sub>méd</sub> = 3 A e I<sub>rms</sub> = {{is_rms}} A, a perda de condução do **{{dio_nome}}** (2 × 10 A, anodos em paralelo; V<sub>0</sub> = {{dio_v0}} V e R<sub>d</sub> = {{dio_rd}} mΩ do datasheet) é:

$$P_D=V_0\,I_{\text{méd}}+R_d\,I_{\text{rms}}^2={{dio_v0}}\times 3+{{dio_rd}}\cdot 10^{-3}\times {{is_rms}}^2=\mathbf{ {{dio_p}} }\ \text{W}$$

$$T_j=T_a+P_D\,R_{\theta JA}=40+{{dio_p}}\times 62\approx\mathbf{ {{tj_dio_sem}} }\ \text{°C}\quad(T_{j,\text{máx}}={{dio_tjmax}}\ {}^\circ\text{C})\ \Rightarrow\ \text{dissipador obrigatório}$$

O RC de amortecimento é dimensionado para a ressonância da dispersão refletida ao secundário com a capacitância do diodo (C<sub>j</sub> ≈ 2 × 400 pF):

$$L_{lk,s}=\frac{0{,}02\,L_p}{n^2}={{llk_sec}}\ \text{nH}\qquad f_{\text{osc}}=\frac{1}{2\pi\sqrt{L_{lk,s}\,C_j}}={{f_ring}}\ \text{MHz}$$

$$R=\sqrt{\frac{L_{lk,s}}{C_j}}={{r_damp}}\ \Omega\ \Rightarrow\ R_{15}=\mathbf{ {{rc_r}} }\ \Omega$$

Com C ≈ 3·C<sub>j</sub> → **C9 = {{rc_c}} nF / 250 V, filme PP**, a potência no resistor (energia do capacitor carregada e descarregada a cada ciclo) é:

$$P_{RC}\approx C\,V_{D,\text{rev}}^2\,f_s={{rc_c}}\cdot 10^{-9}\times {{vd_rev}}^2\times 65\,000\approx\mathbf{ {{rc_p264}} }\ \text{W}$$

Um resistor de ½ W ficaria acima da potência nominal; adota-se **R15 de 2 W**.
:::

**Decisão e tecnologia.** O Schottky tem queda direta baixa e não tem recuperação reversa; o diodo é, mesmo assim, a maior perda da fonte, porque conduz a corrente de saída inteira. A classe de 150 V foi escolhida pela tensão simulada, e não pela calculada, porque a oscilação da dispersão acrescenta cerca de {{vd1_osc}} V ao valor ideal. O capacitor do RC (C9) é de filme PP pelos pulsos de alta frequência; 250 V dá folga sobre os {{vd1_sim}} V simulados.

### 4.8 Filtro de saída

**Função.** Entregar 12 V com ondulação ≤ 120 mV. **Critério.** Os critérios da Aula 03 (slide 49): capacitância mínima, RSE, corrente eficaz, tensão, temperatura e custo.

::: calc
Memória de cálculo 9 – banco de saída e pós-filtro (`saida.py`; Aula 03)

No pior caso (90 V~, plena carga) o diodo conduz D<sub>2</sub> = {{d2_90}} do período; no resto do período o banco sozinho fornece I<sub>o</sub>. Com ΔV<sub>C</sub> = 50 mV de parcela capacitiva:

$$C_{\text{mín}}=\frac{I_o\,(1-D_2)}{f_s\,\Delta V_C}=\frac{3\times(1-{{d2_90}})}{65\,000\times 0{,}05}=\mathbf{ {{c_min}} }\ \text{µF}$$

O restante da meta de 120 mV fica para a RSE, percorrida pelo pico da corrente do secundário:

$$RSE_{\text{máx}}=\frac{\Delta V_o-\Delta V_C}{I_{s,pk}}=\frac{0{,}12-0{,}05}{ {{is_pk}} }=\mathbf{ {{esr_max}} }\ \text{mΩ}$$

Esse valor é impraticável com um só eletrolítico: usa-se banco em paralelo e pós-filtro LC. A corrente eficaz no banco é I<sub>C,rms</sub> = {{ic_rms}} A (catálogo a 105 °C / 100 kHz), a tensão nominal 25 V (≥ 1,5–2·V<sub>o</sub>) e a vida ≥ 5 000 h a 105 °C. Com **{{n_par}} × {{escolha_saida}}** (tabela 10), RSE<sub>eq</sub> = {{esr_eq}} mΩ e I<sub>ripple</sub> = {{irip}} A ≥ {{ic_rms}} A, a ondulação no banco é:

$$\Delta V_1=I_{s,pk}\,RSE_{eq}+\frac{I_o\,(1-D_2)}{f_s\,C}={{is_pk}}\times {{esr_eq}}\cdot 10^{-3}+\frac{3\times(1-{{d2_90}})}{65\,000\times 3000\cdot 10^{-6}}$$

$$\Delta V_1={{esr_dv}}\ \text{mV}+{{dv_c1}}\ \text{mV}=\mathbf{ {{dv1}} }\ \text{mV}$$

O pós-filtro L2 = {{l_pos}} µH com C13 = {{c_pos}} µF (RSE 40 mΩ) tem frequência de corte:

$$f_c=\frac{1}{2\pi\sqrt{L_2\,C_{13}}}=\frac{1}{2\pi\sqrt{ {{l_pos}}\cdot 10^{-6}\times {{c_pos}}\cdot 10^{-6}}}=\mathbf{ {{fc_lc}} }\ \text{kHz}$$

Em 65 kHz o LC atenuaria 48 dB, mas a RSE de C13 limita a atenuação a ≈ {{att_lc}} dB:

$$\Delta V_o=\Delta V_1\cdot 10^{-A/20}={{dv1}}\times 10^{-{{att_lc}}/20}=\mathbf{ {{dv_out}} }\ \text{mV}\ \ (\text{meta } 120\ \text{mV})$$

A ressonância do LC entra no modelo da malha (seção 4.10).
:::

**Tabela 10 – Candidatos para o banco de saída [C].**

| Capacitor × n | RSE eq. (mΩ) | I<sub>ripple</sub> (A) | ΔV<sub>1</sub> (mV) | P<sub>RSE</sub> (W) | I<sub>ripple</sub> ≥ {{ic_rms}} A |
|---|---|---|---|---|---|
{{cand_saida}}

![Figura 9 – Ondulação de saída no banco e após o pós-filtro (saida.py) [C].](assets/saida_ripple.png)

**Decisão e tecnologia.** O que limita o banco é a corrente eficaz de {{ic_rms}} A, e não a capacitância: três eletrolíticos de baixa RSE em paralelo dividem essa corrente e a RSE. O pós-filtro LC reduz a ondulação de comutação para poucos milivolts com um capacitor pequeno (C13, eletrolítico de baixa RSE). A estimativa de {{dv1}} mV sem o pós-filtro não inclui os picos de comutação; por isso o LC fica na placa, como montagem opcional decidida na bancada (seção 4.13).

### 4.9 Circuito de comando: UC3845, partida, auxiliar, driver e proteção de curto

**Função.** Gerar o PWM, limitar a corrente, comandar o MOSFET e proteger contra curto. **Critério.** Datasheet do UC3845 (SLUS223) e Aula 05 (slides 9–12 e 41).

::: calc
Memória de cálculo 10 – oscilador, sensor de corrente, partida e driver (`uc3845.py`; Aula 05)

No UC3845 a saída comuta na metade da frequência do oscilador, o que garante D ≤ 50 %. Para f<sub>s</sub> = 65 kHz, f<sub>osc</sub> = 130 kHz; com C<sub>T</sub> = 2,2 nF (C0G):

$$R_T=\frac{1{,}72}{f_{\text{osc}}\,C_T}=\frac{1{,}72}{130\,000\times 2{,}2\cdot 10^{-9}}={{rt_calc}}\ \text{k}\Omega\ \Rightarrow\ \mathbf{ {{rt}} }\ \text{kΩ (E96)}$$

$$f_s=\frac{1}{2}\cdot\frac{1{,}72}{ {{rt}}\cdot 10^{3}\times 2{,}2\cdot 10^{-9}}=\mathbf{ {{fsw}} }\ \text{kHz}$$

O tempo morto do oscilador é {{t_dead}} ns. O resistor de sensoriamento fixa o limite de corrente ≈ 1,25·I<sub>p</sub>: **R<sub>s</sub> = 2 × 0,68 Ω / 1 W = {{rs}} Ω**. O limite vai do limiar mínimo de 0,9 V até o máximo de 1,1 V somado ao sobrepasso do atraso do comparador (até 300 ns) e do filtro (100 ns) em 264 V~:

$$I_{\text{lim,mín}}=\frac{0{,}9}{R_s}=\frac{0{,}9}{ {{rs}} }=\mathbf{ {{i_lim_min}} }\ \text{A}$$

$$I_{\text{lim,máx}}=\frac{1{,}1}{R_s}+\frac{V_{b,\text{máx}}\,(t_d+\tau)}{L_p}={{i_lim_max_cmp}}+\frac{ {{vb_max}}\times 400\cdot 10^{-9}}{ {{lp_real}}\cdot 10^{-6}}=\mathbf{ {{i_lim_max}} }\ \text{A}$$

$$P_{R_s}=I_{p,\text{rms}}^2\,R_s={{ip_rms}}^2\times {{rs}}={{p_rs}}\ \text{W}$$

$$\tau=R_{11}\,C_3=1000\times 100\cdot 10^{-12}=\mathbf{ {{tau}} }\ \text{ns}\ll\frac{t_{on,\text{mín}}}{2}=\frac{ {{ton_min}} }{2}\ \text{ns}$$

O filtro do pino CS (R11 = {{r_filt}} Ω, C3 = {{c_filt}} pF, C0G) remove o pico da carga das capacitâncias na entrada em condução, que poderia encerrar o pulso antes da hora, e fica junto ao CI. O resistor de partida (2 × 82 kΩ / 1 W = {{r_start}} kΩ, do *bulk* ao VCC) deve fornecer pelo menos a corrente de partida máxima do UC3845**B**, 0,5 mA, no vale de 90 V~:

$$I_{\text{start}}=\frac{V_{b,\text{mín}}-V_{CC,on}}{R_{\text{start}}}=\frac{ {{vb_min}}-8{,}4}{164\,000}=\mathbf{ {{i_start_min}} }\ \text{mA}\geq 0{,}5\ \text{mA}$$

Um UC3845 sem o sufixo B (1 mA) não partiria em 90 V~. Depois de ligar, C<sub>VCC</sub> = {{c_vcc}} µF sustenta o CI, com o consumo máximo de {{icc_hold}} mA (17 mA do datasheet mais a carga do *gate*), até o auxiliar assumir:

$$t_{\text{hold}}=\frac{C_{VCC}\,(8{,}4-7{,}6)}{I_{CC}}=\frac{220\cdot 10^{-6}\times 0{,}8}{ {{icc_hold}}\cdot 10^{-3}}=\mathbf{ {{t_hold}} }\ \text{ms}$$

O auxiliar assume em menos de 6 ms [S]. A tensão do auxiliar, descontada a queda do UF4004, fica abaixo dos 30 V do zener interno:

$$V_{aux}=\frac{N_{aux}}{N_s}\,(V_o+V_F)-V_{D4}=\frac{ {{naux}} }{ {{ns}} }\times 12{,}7-0{,}9=\mathbf{ {{v_aux}} }\ \text{V}$$

O resistor série do auxiliar é **R13 = {{r_aux}} Ω** (compromisso hiccup × carga leve, tabela 11). O *driver* é a saída *totem-pole* de ±1 A do próprio CI (Q<sub>g</sub> = 17 nC, datasheet), com **R<sub>g</sub> = {{r_g}} Ω**, 1N4148 em antiparalelo (bloqueio mais rápido) e {{r_gs}} kΩ entre *gate* e *source* (Aula 05, slides 10–12). Compensação de rampa não é necessária em MCD com D &lt; 0,5 (m<sub>2</sub> = {{m2}} mV/µs); a placa reserva a posição de um resistor de ≈ {{r_slope}} kΩ.
:::

**VCC em carga leve.** Com R13 grande o hiccup é garantido, mas em 5 % de carga o VCC se aproximaria do UVLO (7,6 V) e a fonte poderia desligar sozinha. O critério adotado é VCC ≥ UVLO + 1 V com I<sub>CC</sub> máximo. Com R13 = {{r_aux}} Ω ele é atendido até 5 % de carga (tabela 11); a simulação dá folga maior porque o pico de dispersão também carrega C<sub>VCC</sub>.

**Tabela 11 – VCC em função da carga: cálculo (I<sub>CC</sub> típico e máximo) [C] × simulação (VCC mínimo, 90–264 V~) [S].**

| Carga | I<sub>p</sub> (A) | D<sub>2</sub> | VCC [C] I<sub>CC</sub> típ. (V) | VCC [C] I<sub>CC</sub> máx. (V) | VCC mínimo [S] (V) |
|---|---|---|---|---|---|
{{vcc_tab}}

**Tempo de partida.** A tabela 12 usa a corrente de partida típica de 0,3 mA (datasheet); com o máximo de 0,5 mA a simulação dá {{t_uv_90}} s em 90 V~ e {{t_uv_264}} s em 264 V~ [S]. A partida lenta em rede baixa é aceitável para uma fonte de mesa; um produto usaria 2 × 68 kΩ (mais perda em 264 V~) ou partida ativa.

**Tabela 12 – Tempo de partida pelo resistor (I<sub>CC,start</sub> típico 0,3 mA) [C].**

| V<sub>ac</sub> | V<sub>bulk</sub> pico (V) | I em R<sub>start</sub> (mA) | I líquida para C<sub>VCC</sub> (mA) | t até o UVLO (s) | P em R<sub>start</sub> (W) |
|---|---|---|---|---|---|
{{start_tab}}

::: calc
Memória de cálculo 11 – proteção de curto-circuito por hiccup (`uc3845.py`; simulação na seção 5.5)

Com a saída em curto o auxiliar cai a ≈ 1 V e não alimenta o CI. Em 220 V~ o resistor de partida fornece

$$I_{\text{start}}=\frac{V_{b}-8}{R_{\text{start}}}=\frac{ {{vb220_pk}}-8}{164\,000}={{ist220}}\ \text{mA}$$

e C<sub>VCC</sub> descarrega de {{v_aux}} V até 7,6 V com I<sub>CC</sub> = {{icc_typ1}} mA (12 mA típico do datasheet mais a carga do *gate*) menos essa corrente:

$$t_{UVLO}=\frac{C_{VCC}\,(V_{aux}-7{,}6)}{I_{CC}-I_{\text{start}}}=\frac{220\cdot 10^{-6}\times({{v_aux}}-7{,}6)}{({{icc_typ1}}-{{ist220}})\cdot 10^{-3}}=\mathbf{ {{hic220_uvlo}} }\ \text{ms}$$

Com o CI desligado, R<sub>start</sub> recarrega C<sub>VCC</sub> de 7,6 a 8,4 V, descontada a corrente de partida do CI (0,5 mA); religado, o CI opera até o VCC cair de novo:

$$t_{\text{recarga}}=\frac{C_{VCC}\cdot 0{,}8}{I_{\text{start}}-0{,}5\ \text{mA}}=\frac{220\cdot 10^{-6}\times 0{,}8}{ {{ist220_net}}\cdot 10^{-3}}=\mathbf{ {{hic220_rec}} }\ \text{ms}$$

$$t_{\text{ligado}}=\frac{C_{VCC}\cdot 0{,}8}{I_{CC}-I_{\text{start}}}=\mathbf{ {{hic220_on}} }\ \text{ms}$$

$$\delta_{\text{falha}}=\frac{t_{\text{ligado}}}{t_{\text{ligado}}+t_{\text{recarga}}}=\frac{ {{hic220_on}} }{ {{hic220_on}}+{{hic220_rec}} }=\mathbf{ {{hic220_duty}} }\ \%$$

A corrente eficaz média de D1 no curto prolongado cai na proporção da raiz desse ciclo de trabalho (tabela 13).
:::

**Tabela 13 – Hiccup calculado (C<sub>VCC</sub> = {{c_vcc}} µF, I<sub>CC</sub> ≈ {{icc_typ1}} mA) [C].**

| V<sub>ac</sub> | t até UVLO (ms) | t recarga (ms) | t ligado por tentativa (ms) | ciclo de trabalho da falha (%) |
|---|---|---|---|---|
{{hiccup}}

![Figura 10 – Curto-circuito em 220 V~ (gráfico nosso a partir da simulação): aplicação, curto sustentado até o desligamento por UVLO, recarga e religamento após a remoção; compara com os tempos da tabela 13.](assets/curto_220V_janelas.png)

<div class="note"><b>Ponto de atenção: corrente em degraus na aplicação do curto.</b> Com a saída em curto o secundário fica em ≈ 0 V e a tensão refletida ao primário no bloqueio cai para n·(V<sub>F</sub> + quedas resistivas), poucos volts. Mesmo que o comparador encerre o pulso de imediato, o MOSFET conduz por um <b>tempo mínimo</b> — atraso do comparador e do <i>driver</i> (até ≈ 300 ns) mais o filtro do pino CS (τ = {{tau}} ns), ≈ {{ton_min_cs_ns}} ns — e nesse tempo a corrente sobe V<sub>bulk</sub>·t<sub>on,mín</sub>/L<sub>p</sub> ≈ {{di_on_min}} A em 220 V~. Como o bloqueio não retira esse incremento, a corrente cresce um degrau por ciclo (efeito <i>staircase</i>) até que as quedas no diodo e nos enrolamentos equilibrem o ciclo. O limite ciclo a ciclo não impede o efeito, porque atua sobre o pico de cada pulso e não sobre o tempo mínimo. Na simulação o transitório dura alguns milissegundos e chega a {{jan_id_aplic}} A com {{jan_vds_aplic}} V no dreno em 220 V~; como o modelo é linear, <b>no transformador real a corrente acima de ≈ {{i_sat}} A encontrará o núcleo saturado</b> e poderá subir mais depressa do que o simulado. Verificações previstas na bancada: (1) medir a corrente de dreno com sonda de corrente (ou a tensão em R<sub>sense</sub>, TP3) na aplicação do curto, a primeira vez em tensão reduzida e com duração curta; (2) comparar o pico medido com a corrente pulsada máxima (I<sub>DM</sub>) e a área de operação segura do {{mos_nome}} (Aula 03, slide 18); (3) se a margem for pequena, fazer o VCC cair mais rápido no curto (C<sub>VCC</sub> menor ou R13 maior, respeitando o VCC em carga leve da tabela 11).</div>

![Figura 11 – Aplicação do curto em 264 V~ (gráfico nosso a partir da simulação): dreno, corrente do primário e tensão do banco de saída, sem e com um resistor de 1 Ω em paralelo com L2 (alternativa avaliada e não adotada, seção 5.9).](assets/fig_curto_264V_amort.png)

**Componentes.** C<sub>T</sub> e o filtro do CS são cerâmicos **C0G**, porque definem frequência e tempo e não podem variar com tensão e temperatura; os desacoplamentos de VCC e VREF são **X7R**, em que só importa a baixa impedância em alta frequência; C<sub>VCC</sub> é eletrolítico, pela energia necessária na partida e no hiccup. O UC3845BN é usado em DIP-8 com soquete.

### 4.10 Realimentação e compensação

**Função.** Manter V<sub>o</sub> = 12 V com isolação entre primário e secundário. **Critério.** Margem de fase ≥ 45° em toda a faixa de carga e de CTR do optoacoplador (Aula 05).

::: calc
Memória de cálculo 12 – divisor, planta e compensador (`compensador.py`; Aula 05)

O divisor do TL431 (resistores de 1 %) fixa a tensão de saída:

$$V_o=2{,}495\left(1+\frac{R_a}{R_b}\right)=2{,}495\times\left(1+\frac{ {{ra}} }{ {{rb}} }\right)=\mathbf{ {{vo_real}} }\ \text{V}$$

O pino VFB do UC3845 está aterrado: o amplificador de erro interno fica saturado em nível alto e **fornece** corrente ao COMP (−0,5 mA mín., −1,0 mA típ., sem máximo no datasheet). O fototransistor do opto precisa absorver essa corrente mais a do *pull-up* R<sub>pu</sub> = R14 para levar o COMP até ≈ 1,4 V (razão cíclica mínima, carga leve). Com o CTR mínimo efetivo de {{ctr_min_ef}} (rank A mínimo 0,8 × 0,83 da curva CTR × I<sub>F</sub> a 2 mA × 0,8 de envelhecimento):

$$I_{LED,\text{nec}}=\frac{(V_{REF}-V_{COMP})/R_{pu}+I_{AE}}{CTR_{\text{mín}}}=\frac{(5-1{,}4)/{{rpu}}\cdot 10^{3}+1{,}0\cdot 10^{-3}}{ {{ctr_min_ef}} }={{i_led_nec}}\ \text{mA}$$

A corrente que R19 = R<sub>LED</sub> entrega ao LED, descontada a que desvia por R<sub>bias</sub> = R20 em paralelo com ele:

$$I_{LED,\text{disp}}=\frac{V_o-V_{KA,\text{mín}}-V_F}{R_{LED}}-\frac{V_F}{R_{bias}}=\frac{ {{vo_real}}-2{,}495-1{,}2}{ {{rled_ohm}} }-\frac{1{,}2}{ {{rbias}}\cdot 10^{3}}=\mathbf{ {{i_led_disp}} }\ \text{mA}$$

A folga é {{folga_opto}}. Com os valores anteriores (R14 = 4,7 kΩ, R19 = 2,74 kΩ, C8 = 1 nF) ela era {{folga_opto_ant}} ({{i_led_disp_ant}} mA disponíveis contra {{i_led_nec_ant}} mA necessários): com um opto de CTR mínimo a saída sairia de regulação em carga leve, o que a simulação com os modelos dos fabricantes confirmou (12,61 V em 264 V~ com 5 % de carga; 12,05 V com os valores novos). Os três valores foram escalados juntos, de modo que o ganho do opto CTR·R<sub>pu</sub>/R<sub>LED</sub> e o polo R<sub>pu</sub>·C<sub>p</sub> ficaram iguais e a malha não mudou. R<sub>bias</sub> = {{rbias}} kΩ garante I<sub>KA</sub> ≥ 1 mA no TL431 (mínimo de regulação 0,6 mA, datasheet). No lado do CI, R<sub>pu</sub> = {{rpu}} kΩ ao VREF com C<sub>p</sub> = C8 = {{cp_nf}} nF forma um polo; com CTR = 1,0 nominal (faixa 0,5–1,6 verificada) e optoacoplador **LTV-817M rank A** (CTR 0,8–1,6, datasheet; terminais de 400 mil, seção 6.3):

$$f_{p,\text{opto}}=\frac{1}{2\pi R_{pu}C_p}=\frac{1}{2\pi\times {{rpu}}\cdot 10^{3}\times {{cp_nf}}\cdot 10^{-9}}={{fp_cp}}\ \text{kHz}$$

A planta (controle → saída, modo corrente em MCD) tem o polo dominante da carga com o banco de saída, o zero da RSE, a ressonância do pós-filtro L2–C13 em {{fc_lc}} kHz e o polo do optoacoplador em ≈ 10 kHz. O compensador tipo 2 põe o zero sobre o polo da planta, com f<sub>c</sub> alvo de {{fc_alvo}} kHz; R<sub>z</sub> calculado = {{rz_calc}} kΩ → **R18 = R<sub>z</sub> = {{rz}} kΩ (E96)** e **C<sub>z</sub> = {{cz}} nF** (filme de poliéster):

$$f_z=\frac{1}{2\pi R_zC_z}=\frac{1}{2\pi\times {{rz}}\cdot 10^{3}\times {{cz}}\cdot 10^{-9}}=\mathbf{ {{fz_cz}} }\ \text{Hz}$$

Resultado em plena carga: f<sub>c</sub> = {{fc_khz}} kHz, **margem de fase {{pm}}°** e margem de ganho {{gm}} dB; mínimo de {{pm_min}}° entre 10 % de carga e CTR de 0,5 a 1,6 (tabela 14). Com o rank B (CTR até 2,6) a margem de ganho em plena carga cairia para {{gm_rankb}} dB, abaixo de 6 dB.
:::

**Tabela 14 – Margens de estabilidade do modelo [C].**

| Condição | f<sub>c</sub> (kHz) | Margem de fase (°) | Margem de ganho (dB) |
|---|---|---|---|
{{margens_tab}}

<div class="fig2">

![Figura 12 – Bode da planta com pós-filtro, do compensador e da malha aberta (compensador.py) [C].](assets/compensador_bode.png)

![Figura 13 – Degraus de carga 50 → 100 → 50 % em 90 V~ (gráfico nosso a partir da simulação): desvio ≤ {{deg_mv}} mV e retorno a ±0,5 % em ≤ {{deg_t}} ms, sem oscilação.](assets/degrau_90V_rede.png)

</div>

**Decisão e tecnologia.** A frequência de cruzamento baixa ({{fc_min}} a {{fc_max}} kHz) deixa a ressonância do pós-filtro e o polo do optoacoplador fora da região de cruzamento, com margem de fase folgada mesmo com o pior CTR. As margens vêm do modelo; os degraus simulados (figura 13) confirmam a ausência de oscilação, mas não medem a margem. C<sub>z</sub> é de **filme de poliéster**: um X7R perderia capacitância com a tensão e a temperatura e deslocaria o zero e a margem de fase. O capacitor do pino COMP (C8) é C0G.

### 4.11 Dissipadores e orçamento de perdas

**Critério.** T<sub>j</sub> sem dissipador abaixo de 100 °C dispensa dissipador; caso contrário, R<sub>θSA</sub> ≤ (125 − 40)/P − R<sub>θJC</sub> − R<sub>θCS</sub> (Aula 02, slides 59–62).

::: calc
Memória de cálculo 13 – dissipadores (`semicondutores.py`; Aula 02)

Para Q1 (TO-220FP isolado, R<sub>θJC</sub> = {{rthjc}} °C/W; parafuso M3 e pasta térmica, sem mica, R<sub>θCS</sub> = {{rthcs_mos}} °C/W), a resistência máxima do dissipador e a temperatura com o **{{hs_nome}}** ({{rthsa}} °C/W, datasheet) são:

$$R_{\theta SA}\leq\frac{125-40}{ {{p_mos_hi}} }-{{rthjc}}-{{rthcs_mos}}=\mathbf{ {{rthsa_max}} }\ \text{°C/W}$$

$$T_j=40+{{p_mos_hi}}\times({{rthjc}}+{{rthcs_mos}}+{{rthsa}})=\mathbf{ {{tj_mos}} }\ \text{°C}$$

Para D1 a aba do TO-220 é o catodo (+12 V): mica e bucha isolante entre o diodo e o dissipador (Aula 02, slides 35–36), R<sub>θCS</sub> = {{rthcs_dio}} °C/W com pasta. Com o mesmo FK 224:

$$R_{\theta SA}\leq\frac{125-40}{ {{dio_p}} }-{{dio_rthjc}}-{{rthcs_dio}}=\mathbf{ {{dio_rthsa_max}} }\ \text{°C/W}$$

$$T_j=40+{{dio_p}}\times({{dio_rthjc}}+{{rthcs_dio}}+{{rthsa}})=\mathbf{ {{dio_tj}} }\ \text{°C}$$

Para a ponte GBU4J (quatro diodos, dois conduzindo por vez; V<sub>0</sub> = {{pon_v0}} V, R<sub>d</sub> = {{pon_rd}} Ω) com R<sub>θJA</sub> ≈ {{pon_rthja}} °C/W:

$$P=4\left(V_0\,I_{\text{méd}}+R_d\,I_{\text{rms}}^2\right)=4\times\left({{pon_v0}}\times {{pon_imed}}+{{pon_rd}}\times {{pon_irms}}^2\right)={{pon_p}}\ \text{W}$$

$$T_j=40+{{pon_p}}\times {{pon_rthja}}=\mathbf{ {{pon_tj}} }\ \text{°C}$$

A ponte dispensa dissipador.
:::

**Tabela 15 – Necessidade de dissipador (T<sub>a</sub> = 40 °C, pior ponto de operação) [C].**

| Componente | Encapsulamento | P (W) | T<sub>j</sub> sem dissipador | T<sub>j,máx</sub> (datasheet) | T<sub>j</sub> com FK 224 (18 °C/W) | Decisão |
|---|---|---|---|---|---|---|
| Q1 {{mos_nome}} | TO-220FP (isolado) | {{p_mos_hi}} | {{tj_mos_sem}} °C | 150 °C | {{tj_mos}} °C | **recomendado**: abaixo do máximo, mas acima de 100 °C |
| D1 {{dio_nome}} | TO-220 (aba = catodo) | {{dio_p}} | ≈ {{tj_dio_sem}} °C | {{dio_tjmax}} °C | {{dio_tj}} °C | **obrigatório**: quase no limite sem dissipador |
| BR1 GBU4J | GBU (SIP) | {{pon_p}} | {{pon_tj}} °C | 150 °C | — | **dispensa**: abaixo de 100 °C |

**Escolha do dissipador.** Para Q1 e D1 adotamos o **Fischer FK 224 SA 220**: dissipador de chapa de alumínio dobrada em U, 25 × 25,4 × 8,3 mm, 18 K/W (catálogo Fischer, pág. C 11, que não informa a condição de ensaio), soldado à placa pelas patas próprias — o dissipador fica preso à placa, e não pendurado nos terminais do semicondutor. **Atenção (verificação por bloco, apêndice A):** o catálogo classifica o FK 224 como dissipador de encaixe ("clip-on"), com o encapsulamento preso por lingueta de mola, sem furo M3 desenhado, e com duas variantes (“220 1” e “220 2”) que a compra precisa especificar. Antes de fabricar a placa confere-se na peça se a lingueta prende o TO-220FP do Q1 (mais grosso que o TO-220 metálico) e onde ficam as patas de solda; se não prender, fixa-se o encapsulamento com parafuso M3, porca e pasta térmica pelo furo do próprio encapsulamento, furando a chapa do dissipador. A placa deve ficar na horizontal, com os dissipadores em pé: o R<sub>θSA</sub> de catálogo vale para o dissipador na vertical (Aula 02, slide 37). Os demais componentes quentes — resistores do grampo (até {{p_lim_r}} W cada em sobrecarga), R15 e o NTC — dissipam no próprio corpo e ficam afastados dos eletrolíticos (Aula 08, slide 16).

**Tabela 16 – Orçamento de perdas em plena carga (W) e rendimento estimado [C].**

| V<sub>ac</sub> | MOSFET | diodo | ponte | trafo | snubber | R<sub>sense</sub> | partida | cap. saída | NTC | L<sub>LC</sub> | UC3845 | total | η (%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
{{orcamento}}

![Figura 14 – Distribuição de perdas em plena carga: o diodo de saída e o grampo dominam (semicondutores.py) [C].](assets/perdas_semicondutores.png)

### 4.12 Resumo da escolha de capacitores e diodos

As tabelas 17 e 18 reúnem, para o item "escolha dos capacitores e dos diodos" do enunciado, a tecnologia de cada componente e a razão da escolha. Todos os cerâmicos têm passo de 5 mm (montagem PTH manual).

**Tabela 17 – Tecnologia dos capacitores [C].**

| Ref. | Valor | Tecnologia | Função | Por que esta tecnologia |
|---|---|---|---|---|
| C1 | {{c_bulk}} µF / 400 V, 105 °C | eletrolítico de alumínio | *bulk* | só o eletrolítico guarda essa energia no volume disponível; 105 °C pela vida útil |
| CX1, CX2 | 220 nF e 100 nF | filme, classe **X2** | filtro de modo diferencial | autorregenerante e falha em aberto; exigido entre fase e neutro |
| CY1 | 2,2 nF, tolerância K | cerâmico classe **Y1** | filtro de modo comum, através da isolação | único tipo admitido para isolação reforçada; fuga ≤ 0,24 mA em 264 V~ |
| C2 | 22 nF / 630 V | filme PP | capacitor do grampo RCD | suporta o pulso de corrente a cada bloqueio com perdas muito baixas |
| C9 | 2,2 nF / 250 V | filme PP | RC de amortecimento de D1 | pulsos de ≈ {{f_ring}} MHz; 250 V para os {{vd1_sim}} V simulados |
| C10–C12 | 3 × 1000 µF / 25 V | eletrolítico de baixa RSE | banco de saída | capacitância e corrente eficaz de {{ic_rms}} A divididas entre três |
| C13 | 470 µF / 25 V | eletrolítico de baixa RSE | pós-filtro LC (opcional, seção 4.13) | capacitância do segundo estágio |
| C5 | 220 µF / 35 V | eletrolítico | VCC do UC3845 | energia para a partida e para o tempo do hiccup |
| C14 | 270 nF / 63 V | filme de poliéster (MKS2) | C<sub>z</sub> do compensador | valor estável: não desloca o zero nem a margem de fase |
| C3, C4, C8 | 100 pF, 2,2 nF, 1 nF | cerâmico **C0G** | filtro do CS, C<sub>T</sub>, polo do COMP | definem tempo e frequência: o C0G quase não varia com tensão e temperatura |
| C6, C7 | 100 nF, 1 µF | cerâmico **X7R** | desacoplamento do VCC e do VREF | só importa a baixa impedância em alta frequência |

**Tabela 18 – Diodos do circuito.**

| Ref. | Componente | Função | Exigência (origem) | Nominal (datasheet) | Por que este tipo |
|---|---|---|---|---|---|
| BR1 | GBU4J | ponte retificadora | V<sub>RRM</sub> ≥ {{vrrm_min}} V; I<sub>pico</sub> {{pon_ipk}} A [C] | 600 V, 4 A, I<sub>FSM</sub> 150 A | retificação em 50/60 Hz: recuperação lenta não importa |
| D1 | {{dio_nome}} | retificador de saída | {{vd1_sim}} V de pico reverso [S]; I<sub>s,pk</sub> {{is_pk}} A [C] | {{dio_vrrm}} V, 2 × 10 A | Schottky: queda baixa e sem recuperação reversa |
| D2 | UF4007 | diodo do grampo RCD | bloqueia ≈ {{vds_clamp}} V [C] | 1000 V, 1 A, t<sub>rr</sub> 75 ns | ultrarrápido, para não devolver a energia do grampo |
| D4 | UF4004 | retificador do auxiliar | bloqueia ≈ {{vd4_rev}} V [C] | 400 V, 1 A | ultrarrápido, opera em 65 kHz |
| D3 | 1N4148 | descarga do *gate* | sinal (≤ 15 V) | 100 V, 200 mA | sinal rápido, acelera o bloqueio de Q1 |

### 4.13 Avaliação de simplificações

Antes de fechar a placa, cada bloco foi revisto com a pergunta "este componente pode sair ou ser trocado por um mais simples?". A tabela 19 resume a avaliação; o critério foi não retirar nada que a conta ou a simulação mostrem necessário e deixar para a bancada só o que depende de medição.

**Tabela 19 – Avaliação de simplificações.**

| Item | Avaliação | Decisão |
|---|---|---|
| Pós-filtro L2 + C13 | Sem ele a ondulação estimada no banco é {{dv1}} mV, abaixo dos 120 mV, mas a estimativa só considera a RSE e a capacitância: os picos de comutação (dispersão e recuperação) somam-se a ela e a margem é pequena. | **Mantido na placa como montagem opcional.** Na bancada mede-se a ondulação com e sem o pós-filtro (sem ele, L2 é substituído por um *jumper* de fio e C13 não é montado). Na configuração escolhida repetem-se os degraus de carga (a ressonância do LC entra na malha) e o ensaio de curto. |
| Banco C10–C12 (3 × 1000 µF) | A corrente eficaz no banco é {{ic_rms}} A; três capacitores suportam 3 × 2,25 = 6,75 A (catálogo, 105 °C). Com dois, 4,5 A, a folga sobre {{ic_rms}} A seria nula. | **Mantidos os três.** |
| C5 = 220 µF (VCC) | A partida pelo resistor leva {{t_uv_90}} s em 90 V~ no pior caso (I<sub>start</sub> máximo do CI). Com 100 µF a partida ficaria ≈ 2,2 vezes mais rápida, mas t<sub>hold</sub> cairia de {{t_hold}} ms para ≈ 4 ms, menos que os ≈ 6 ms que o auxiliar leva para assumir, e os tempos do hiccup mudariam na mesma proporção. | **Mantido 220 µF.** 100 µF fica como candidato a avaliar por simulação e na bancada (VCC mínimo na partida a 90 V~ e tempos do hiccup). |
| Pares R9/R10, R5/R6, R1/R2, R3/R4 | R9/R10 (2 × 0,68 Ω / 1 W): R<sub>s</sub> = {{rs}} Ω com valores comerciais e a potência dividida. R5/R6 (2 × 18 kΩ / 3 W): até {{p_lim}} W no limite de corrente, {{p_lim_r}} W em cada. R1/R2 (2 × 470 kΩ) e R3/R4 (2 × 82 kΩ): o pico de 373 V passa da tensão máxima de trabalho de um resistor de ¼ W (≈ 250 V), e a partida dissipa até 0,83 W em 264 V~. | **Mantidos os pares** (divisão de calor e de tensão, valores comerciais). |
| Fusível | A entrada vai até 264 V~; um fusível de 250 V ficaria abaixo da tensão de trabalho. | **TR5 T 2 A de 300 V~ (Littelfuse série 383, 38312000000)**. O soquete 560 é de 250 V: para operar até 264 V~ o fusível é soldado direto nas ilhas (mesmo passo); com o soquete, a entrada fica limitada a 250 V~. |
| Demais blocos | Controle (filtro do CS, compensador, desacoplamentos), proteções (NTC, varistor, hiccup), filtro de EMI, D1 de 150 V e dissipadores são exigidos pelo enunciado ou pelas margens das seções 4.1 a 4.11. | **Mantidos**, com a justificativa de cada seção. |

### 4.14 Verificação dos componentes por bloco

Depois do projeto, cada circuito do esquemático foi conferido de novo, componente por componente, contra fontes primárias: os datasheets dos fabricantes (UC3845B da onsemi e da ST, UCx84x da TI, TL431, LTV-817, STF13N65M2, STPS20150C, GBU4J, UF400x, 1N4148, varistor, NTC, fusível, capacitores, resistores, choke, indutor e dissipador), as notas de aplicação (TI SLUS223 – aplicação típica, onsemi AN-4147 e AN-4137, TND381, Todd/Unitrode) e as normas (IEC 62368-1, IPC-2221B). Para cada componente o apêndice A registra a função, se ele é necessário (o que acontece sem ele), o cálculo no formato fórmula = substituição = resultado, a fonte do critério e a situação. O script `02_Calculos/verificacao_blocos.py` refaz as contas a partir dos mesmos resultados do projeto.

**Tabela 19a – Resultado da verificação por bloco [C].**

| Bloco | Situação | Ação |
|---|---|---|
| 1. Entrada e proteções | J1, RT1 e RV1 atendem; F1 com ressalva | F1 = Littelfuse 383 (300 V); soquete 560 só até 250 V~. RT1 **trocado** pelo SL10 10003 (17 J, passo 7,8 mm, *footprint* novo): o SL10 10002 (10 J) só atendia até ≈ 230 V~ |
| 2. Filtro de EMI | todos atendem | fuga do CY1 de {{y_fuga}} mA (limite ES1 de 0,5 mA da IEC 62368-1); descarga das X a 60 V em {{t_desc_x}} s (norma: 2 s) |
| 3. Retificador e barramento | atendem | C1 com {{c1_uso}} % da corrente eficaz nominal (componentes de 120 Hz e de 65 kHz somados) |
| 4. Partida e VCC | atendem | exige o UC3845**B** (I<sub>start</sub> ≤ 0,5 mA) |
| 5. Oscilador e referência | atendem | — |
| 6. Chave e acionamento | Q1, R7, D3, R8 atendem; HS1 com ressalva | conferir a variante e a fixação do FK 224 no TO-220FP |
| 7. Sensor de corrente | atendem | — |
| 8. Grampo RCD | atendem | — |
| 9. Transformador | atende | medir o carretel e L<sub>p</sub>; B<sub>sat</sub> a 100 °C é extrapolado da curva de 80 °C |
| 10. Retificador de saída | atendem | — |
| 11. Filtro de saída | atendem | — |
| 12. Realimentação | **corrigido** | R14 4,7 kΩ → 1,5 kΩ, R19 2,74 kΩ → 866 Ω, C8 1 nF → 3,3 nF (seção 4.10) |

Houve duas mudanças. Na realimentação mudaram só os valores (mesmo posicionamento e mesmas trilhas). No RT1 mudou o *footprint*, para o passo de 7,8 mm do SL10 10003: o NTC ficou no mesmo lugar, o furo do terminal 2 subiu 2,8 mm sobre a trilha que já existia e o DRC continua 0/0. As demais ressalvas dependem da peça comprada (FK 224, carretel do T1) ou da faixa de tensão do ensaio (soquete do fusível).

## 5. Simulação

### 5.1 Modelos e configuração

A simulação foi feita no LTspice em dois conjuntos, com os valores do cálculo:

- **Lote principal ({{n_casos}} casos)**, gerado por `03_Simulacao/gera_netlist.py` e executado em lote, com as grandezas extraídas automaticamente (comandos `.meas` e releitura dos arquivos `.raw`). Os modelos foram ajustados aos datasheets: UC3845 comportamental (oscilador 1,72/(R<sub>T</sub>C<sub>T</sub>), *latch* com D ≤ 50 %, comparador de 1 V com ganho (V<sub>COMP</sub> − 1,4)/3 e atraso de 150 ns, UVLO 8,4/7,6 V, I<sub>start</sub> 0,5 mA máximo, I<sub>CC</sub> de 11 mA (17 mA nos casos de verificação) e zener de 34 V); MOSFET VDMOS do STP13N65M2 (mesmo *die* do STF13N65M2) com C<sub>iss</sub>, R<sub>g</sub> e V<sub>th</sub> do datasheet e R<sub>DS(on)</sub> corrigido para T<sub>j</sub> ≈ 72 °C; diodos com V<sub>F</sub>, C<sub>j</sub> e t<sub>rr</sub> de catálogo; TL431 e optoacoplador comportamentais; transformador linear com L<sub>p</sub> = {{lp_real}} µH, N<sub>p</sub>:N<sub>s</sub>:N<sub>aux</sub> = {{np}}:{{ns}}:{{naux}} e L<sub>lk</sub> = 2 %, sem saturação (seção 2.4). As tabelas das seções 5.3 a 5.6 vêm deste lote.
- **Esquemático com os modelos dos fabricantes** (figura 15), desenhado no LTspice a partir da *netlist* do KiCad, com os mesmos componentes, redes e pontos de teste da placa: D1 (ST), D2, D4 e BR1 (Vishay), TL431 (TI), 1N4148 e optoacoplador (biblioteca do LTspice). Q1 e U1 usam os nossos modelos ajustados, porque os modelos oficiais (ST STF13N65M2 e TI UCC28C45, equivalente do UC3845) funcionam sozinhos mas não convergem no circuito completo (seção 5.7). As formas de onda desta seção (figuras 16 a 25) vêm deste esquemático, em cinco casos: 90, 220 e 264 V~ em plena carga, 264 V~ com 5 % de carga e partida em 90 V~.

<div class="rot">

![Figura 15 – Esquemático LTspice da fonte com os mesmos componentes e redes da placa (KiCad), organizado nos blocos da placa e com os pontos de teste TP1 a TP11 [S] (girado 90° para caber na página).](assets/lt_00_esquema_220V_rot.png)

</div>

### 5.2 Casos simulados

Cada caso tem um objetivo e uma janela de medição definidos antes da simulação (tabela 20). Na partida a frio, um modelo de pré-carga leva o VCC até o UVLO com o I<sub>start</sub> máximo e passa a tensão de *bulk* e a fase da rede desse instante ao modelo de comutação.

**Tabela 20 – Casos simulados e o que cada um verifica.**

| Grupo | Casos | O que verifica | Janela de medição |
|---|---|---|---|
| Regime permanente | 90/127/220/264 V~ × 10/50/100 % (12) | regulação, ondulação, esforços, perdas e rendimento | 2 últimos de 6 ciclos de rede |
| Carga leve | 5 % em 90 e 264 V~ (2) | VCC acima do UVLO com R13 = {{r_aux}} Ω | 2 últimos de 6 ciclos de rede |
| Partida a frio | 90 e 264 V~ (2) | tempo de partida, VCC mínimo, sobretensão, I<sub>p</sub> e V<sub>ds</sub> | pré-carga até o UVLO + 100 ms |
| Degraus de carga | 50 ↔ 100 % em 90 e 264 V~; CTR = 0,5 (3) | desvio, tempo de retorno, ausência de oscilação | 70–120 ms (degraus em 80 e 100 ms) |
| Curto-circuito | 220 V~, de {{t_curto_on}} a {{t_curto_off}} ms (1) | aplicação, curto sustentado (hiccup) e recuperação | janelas separadas |
| Tolerâncias | C1 = 120 µF; sem grampo; L<sub>lk</sub> = 3 % (3) | vale do *bulk*; V<sub>ds</sub> sem grampo; sensibilidade à dispersão | regime, 264 V~ |
| Pré-carga | 90 e 264 V~ (2) | tempo até o UVLO com I<sub>start</sub> máximo | até VCC = 8,4 V |
| Verificação de componentes | curto em 264 V~ (curto de 10 e 50 mΩ, com R21 = 1 Ω ∥ L2, com Schottky reverso no banco); 264 V~ / 100 % e degraus com R21; 5 % de carga em 90 e 264 V~ e partida em 264 V~ com I<sub>CC</sub> = 17 mA | tensão no dreno na aplicação do curto; alternativas de amortecimento; VCC com o consumo máximo do CI | como nos grupos correspondentes |
| Modelos dos fabricantes | 90/220/264 V~ × 100 %, 264 V~ × 5 %, partida em 90 V~ (5) | confirmação independente dos diodos, do TL431 e do opto; formas de onda nos pontos de teste | 1 ciclo de rede após 5 ms de acomodação |

### 5.3 Regime permanente

A tabela 21 compara, ponto a ponto, o cálculo da seção 4.4 com a simulação; a ondulação aparece como ondulação de comutação (20 períodos) e como excursão total em ciclos inteiros da rede. Em todos os {{n_regime}} casos de regime, inclusive os de 5 % de carga, V<sub>o</sub> fica entre {{vo_min}} e {{vo_max}} V.

**Tabela 21 – Cálculo [C] × simulação [S] em regime permanente.**

{{regime}}

**Tabela 22 – Perdas e rendimento em plena carga [C] × [S].**

{{perdas}}

**Primário.** As figuras 16 e 17 mostram dois períodos de comutação em 220 e 264 V~: a corrente do primário sobe em rampa até ≈ {{real_ip_220}} A, o dreno fica no patamar V<sub>bulk</sub> + V<sub>r</sub> enquanto o secundário conduz, o grampo corta o pico da dispersão e, depois da desmagnetização, aparece a oscilação típica da MCD entre L<sub>p</sub> e a capacitância do dreno. Em 264 V~ o dreno chega a {{real_vds_264}} V ({{real_vds_264_pct}} % de 650 V) com os modelos dos fabricantes e a {{vds_264}} V no lote principal.

![Figura 16 – 220 V~, plena carga: tensão de dreno (TP2), grampo e bulk (TP1); corrente do primário e de dreno [S].](assets/lt_01_vds_ip_220V.png)

![Figura 17 – 264 V~, plena carga: os mesmos sinais; dreno máximo de {{real_vds_264}} V [S].](assets/lt_02_vds_ip_264V.png)

**Comando e diodo de saída.** Na figura 18 o pico de borda na entrada em condução (descarga das capacitâncias) aparece em SW (TP3, sobre R<sub>sense</sub>) e fica atenuado em CS (TP8, depois do filtro R11/C3), sem encerrar o pulso antes da hora. Na figura 19 a corrente de D1 zera antes do novo ciclo (MCD) e a tensão reversa chega a {{real_vd1_220}} V em 220 V~ ({{real_vd1_264}} V em 264 V~), com a oscilação amortecida pelo RC R15/C9.

![Figura 18 – Gate (TP4) e saída do U1; tensão no R<sub>sense</sub> antes (SW, TP3) e depois (CS, TP8) do filtro, 220 V~ [S].](assets/lt_03_gate_cs_220V.png)

![Figura 19 – Corrente e tensão no diodo de saída D1 (modelo ST), 220 V~: MCD e tensão reversa de {{real_vd1_220}} V em 150 V [S].](assets/lt_04_diodo_d1_220V.png)

**Saída e entrada.** A figura 20 mostra a saída medida entre TP10 e TP11, a tensão sobre C10–C12 (antes do pós-filtro) e a corrente na carga ao longo de um ciclo da rede: V<sub>o</sub> = {{real_vo_220}} V com {{real_vopp_220}} mV de ondulação de comutação. A figura 21 mostra C1 em 90 V~ / 50 Hz: vale de {{real_vb90_min}} V e ondulação de {{real_vb90_rip}} V, como no cálculo da seção 4.3.

![Figura 20 – Saída (TP10–TP11), tensão sobre C10–C12 e corrente na carga, 220 V~ [S].](assets/lt_05_vo_ripple_220V.png)

![Figura 21 – Tensão em C1 (TP1) e corrente da rede em 90 V~ / 50 Hz, plena carga [S].](assets/lt_07_bulk_90V.png)

**Análise.** {{analise_regime}} Nos casos de carga leve as diferenças de V<sub>ds</sub> (grampo mais baixo com menos energia de dispersão) e de I<sub>s,pk</sub> passam de 10 %, sempre a favor da segurança; a explicação está nas hipóteses do cálculo (triângulo ideal no vale de V<sub>bulk</sub> e grampo fixo em 1,8·V<sub>r</sub>), e os casos estão listados na tabela 27. O rendimento simulado em 220 V~ / 3 A é {{eta_220}} % (meta 85 %; cálculo {{eta_calc_220}} %), e as maiores perdas são as do diodo ({{pdiode_220}} W) e do grampo ({{psnub_220}} W), como previa o orçamento da seção 4.11.

**Carga leve e VCC.** Com 5 % de carga o VCC mínimo simulado é {{vcc5_90}} V em 90 V~ e {{vcc5_264}} V em 264 V~; com 10 %, {{vcc10}} V; em plena carga, {{vcc100}} V. Todos ficam pelo menos 3 V acima do UVLO de desligamento (7,6 V), o que confirma a tabela 11. A figura 22 mostra a operação com 5 % de carga em 264 V~: pulsos curtos, COMP em ≈ {{real_vcomp5}} V e VCC de {{real_vcc5}} V mantido pelo auxiliar.

![Figura 22 – 5 % de carga em 264 V~: pulsos curtos, COMP e VCC mantido pelo auxiliar [S].](assets/lt_08_carga_leve_264V.png)

### 5.4 Transitórios: partida e degraus de carga

Na partida a frio em 264 V~ o dreno chega a {{vds_part_264}} V, abaixo dos 552 V adotados para transitórios, e a saída não tem sobretensão. A figura 23 mostra a partida em 90 V~ a partir do instante em que o UVLO liga: a saída chega a 11,4 V em {{real_t_vo11}} ms ({{aj_t_vo11}} ms no lote principal) e depois se aproxima de 12 V devagar, no ritmo do integrador do compensador (R18·C14 = 5,8 ms), chegando a {{real_vo_part_fim}} V no fim da janela de 25 ms, sem sobretensão; o VCC desce só até {{real_vcc_part}} V antes de o auxiliar assumir, o COMP satura e a corrente de pico fica no limite do CI ({{real_ip_part}} A). Nos degraus de carga aplicados nos dois sentidos o desvio é de {{deg_mv}} mV com o optoacoplador nominal e de {{deg_ctr05}} mV com CTR = 0,5, sem oscilação (tabela 23 e figura 13). A figura 24 mostra a malha em regime: o REF do TL431 em 2,5 V e o COMP em ≈ {{real_vcomp_220}} V.

**Tabela 23 – Transitórios [S].**

{{transitorios}}

![Figura 23 – Partida em 90 V~, plena carga, a partir do UVLO: saída, VCC, COMP e corrente do primário [S].](assets/lt_06_partida_90V.png)

![Figura 24 – Malha de realimentação em 220 V~: COMP (TP7), REF do TL431 e catodo do TL431 / anodo do LED, contra SGND [S].](assets/lt_09_malha_220V.png)

### 5.5 Curto-circuito na saída

O curto é aplicado em {{t_curto_on}} ms e mantido até {{t_curto_off}} ms, em 220 V~ (tabela 24 e figura 10, na seção 4.9). O resultado é dividido em quatro janelas:

- **Antes do curto**, em regime, a corrente de dreno chega a {{jan_id_antes}} A.
- **Aplicação** (primeiros 2 ms, {{jan_pulsos_aplic}} pulsos de comando): a corrente do primário sobe em degraus, ciclo após ciclo, até {{jan_id_aplic}} A — quase quatro vezes o regime —, I(D1) chega a {{id1_aplic}} A e V<sub>ds</sub> a {{jan_vds_aplic}} V (abaixo do limite de 585 V adotado para falha, 90 % de 650 V). No modelo linear esse pico equivale a {{jan_b_aplic}} T; o efeito é explicado no ponto de atenção da seção 4.9.
- **Curto sustentado**: a limitação ciclo a ciclo segura a corrente de dreno em {{jan_id_sust}} A ({{b_sust}} T, abaixo de B<sub>sat</sub>), o comando passa a pular ciclos (frequência média de {{jan_fdrv_sust}} kHz) e D1 conduz {{id1rms_sust}} A eficazes com {{pd1_sust}} W. O VCC, que estava em {{vcc_no_curto}} V, cai até {{jan_vcc_sust}} V e o CI **desliga por UVLO** {{hic_uvlo_s}} ms após o início do curto; fica desligado {{hic_rec_s}} ms enquanto R<sub>start</sub> recarrega C<sub>VCC</sub>. O cálculo previa {{hic220_uvlo}} ms e {{hic220_rec}} ms; a diferença vem da corrente do CI (11 mA no modelo; ≈ {{icc_typ1}} mA no cálculo).
- **Recuperação**: o curto foi removido em {{t_curto_off}} ms com o CI ainda desligado; o CI religou em {{t_on_relig}} ms e a saída voltou a 11,4 V {{jan_t_volta}} ms após a remoção, pela partida normal e sem sobretensão.

Em 264 V~ o mesmo transitório leva o dreno a {{vds_c264}} V com o curto ideal de 10 mΩ, e a {{vds_c50}} V com um curto de 50 mΩ; a análise e a decisão sobre esse caso estão na seção 5.9.

**Tabela 24 – Curto-circuito em 220 V~ por janelas [S].**

{{curto}}

### 5.6 Tolerâncias e casos sem proteção

Três casos testam a sensibilidade do projeto (tabela 23): com C1 = 120 µF (−20 %) o vale do *bulk* fica em {{vb_120}} V em 90 V~ e a saída continua regulada; com L<sub>lk</sub> = 3 % o dreno chega a {{vds_llk3}} V, ainda abaixo de 520 V; **sem o grampo RCD** o dreno chegaria a {{vds_sem}} V (figura 8, seção 4.6), acima da classe do MOSFET, o que confirma a necessidade do *snubber* exigido no enunciado.

### 5.7 Teoria × simulação × modelos dos fabricantes

A tabela 25 compara, em 220 V~ e plena carga, o cálculo, o lote principal (modelos ajustados) e o esquemático com os modelos dos fabricantes; a tabela 26 resume os demais casos. A diferença indicada é entre os modelos dos fabricantes e o lote principal.

**Tabela 25 – 220 V~, plena carga: teoria [C] × simulação com modelos ajustados [S] × simulação com modelos dos fabricantes [S].**

| Grandeza | Teoria | Modelos ajustados | Modelos dos fabricantes | Diferença | Comentário |
|---|---|---|---|---|---|
{{comp_modelos}}

**Tabela 26 – Demais casos: modelos ajustados / modelos dos fabricantes [S] (V<sub>ds</sub> com o cálculo à frente).**

| Caso | V<sub>o</sub> (V) | V<sub>ds</sub> máx. (V): [C] / ajust. / fabr. | I<sub>s</sub> eficaz (A) | V reversa D1 (V) | VCC mín. (V) | η (%) |
|---|---|---|---|---|---|---|
{{casos_real}}

![Figura 25 – Comparação entre os modelos dos fabricantes (linha contínua) e os modelos ajustados (tracejado): tensão de dreno, corrente do primário e corrente do secundário refletida, em 220 e 264 V~ [S].](assets/lt_10_comparacao_modelos.png)

**Análise.** Os modelos dos fabricantes confirmam o lote principal: tensões, correntes eficazes, perdas e rendimento ficam a poucos por cento, a saída regula em ≈ 12,05 V nos três extremos de rede e com 5 % de carga, e a comutação fica em {{real_fsw}} kHz, em MCD em todos os casos. As diferenças vêm dos modelos dos diodos: o Schottky da ST tem C<sub>j</sub> maior, o que cria um pico curto e oscilante no início da condução de D1 (I<sub>s</sub> de pico maior), sem mudar a corrente eficaz nem a perda; o UF4007 da Vishay tem recuperação reversa, que baixa alguns volts o pico do dreno e a perda no grampo; o TL431 da TI regula mais perto da teoria. Nenhuma decisão de projeto muda. **Limitação:** o MOSFET e o UC3845 continuam com os modelos ajustados aos datasheets, porque os oficiais não convergem no circuito completo (o da ST diverge na oscilação do dreno em MCD e o da TI trava o passo de tempo no início); essa parte não é uma verificação independente. O modelo da TI foi conferido sozinho: UVLO, frequência e razão cíclica máxima iguais aos do modelo ajustado.

### 5.8 Verificação dos critérios de projeto

A tabela 27 confronta cada critério da seção 1.2 com o resultado e indica a situação. Os itens com ressalva estão explicados no texto: os desvios entre cálculo e simulação na seção 5.3 e o rendimento, comparado com a meta e com o orçamento de perdas, nas seções 4.11 e 5.3.

**Tabela 27 – Verificação dos critérios de projeto.**

{{criterios}}

### 5.9 Verificação de componentes pela simulação

A verificação confronta cada componente de potência e de controle com o seu datasheet usando as grandezas da simulação: tensão de pico, corrente de pico, média e eficaz, potência e temperatura de junção. Os casos do lote principal foram relidos a partir dos arquivos `.raw` (`03_Simulacao/verificacao/verifica_b1.py` e `resumo_b1.py`), com A<sub>e</sub> e A<sub>mín</sub> do transformador final, e os pontos que ficaram em aberto foram simulados de novo (grupo "Verificação de componentes" da tabela 20). Os critérios de margem são os da Aula 03: tensão ≤ 80 % da nominal em regime, ≤ 85 % em transitórios como a partida e ≤ 90 % (585 V no MOSFET) em falha; T<sub>j</sub> ≤ 125 °C com T<sub>a</sub> = 40 °C (Aula 02).

**Tabela 28 – Verificação de componentes: cálculo [C] × simulação [S] × datasheet.**

| Grandeza | Calculado [C] | Simulado [S] | Limite do datasheet | Margem (uso) | Situação |
|---|---|---|---|---|---|
{{verif_tab}}

**Conclusões.** Em regime permanente, em toda a faixa de 90–264 V~ e de 5 a 100 % de carga, todos os componentes ficam dentro dos limites do datasheet com folga: o dreno usa no máximo {{vds_llk3_pct}} % de 650 V, D1 usa {{vd1_pct_llk3}} % de 150 V, o núcleo trabalha com 0,17–0,21 T (A<sub>e</sub>/A<sub>mín</sub>) e as junções ficam em {{tj_mos}} °C (Q1) e {{dio_tj}} °C (D1), com R<sub>θJC</sub> = 5 °C/W no STF13N65M2 em TO-220FP (datasheet) e R<sub>θCS</sub> ≈ 1,5 °C/W na mica de D1. Com o consumo máximo do UC3845 (17 mA) o VCC fica em {{vcc5_90_17}} V em 90 V~ e {{vcc5_264_17}} V em 264 V~ com 5 % de carga, e o afundamento na partida em 264 V~ vai a {{vcc_part264_17}} V (contra {{vcc_part264}} V com 11 mA), acima do UVLO.

**Ressalvas.**

1. **Curto-circuito em 264 V~.** Com o curto ideal de 10 mΩ a corrente em degraus chega a {{iq_c264}} A e o dreno a <b>{{vds_c264}} V ({{vds_c264_pct}} % de 650 V)</b>, acima do critério de falha. A causa é o banco C10–C12 descarregando pelo L2 no curto: a tensão do banco fica negativa ({{vbanco_c264}} V) e o núcleo não se desmagnetiza. Um resistor de 1 Ω em paralelo com L2 foi avaliado para amortecer esse laço e **não resolve** ({{vds_c264a}} V; banco em {{vbanco_c264a}} V; figura 11), porque a impedância característica do laço, √(L2/C) ≈ 33 mΩ, é muito menor que 1 Ω; por isso não foi adotado. Com um curto de 50 mΩ, mais próximo da chave e dos fios da bancada, não há escada: {{vds_c50}} V e {{iq_c50}} A. Um Schottky reverso sobre o banco (anodo em SGND) limita o dreno a {{vds_cdr}} V e fica como alternativa. Na bancada o curto é feito primeiro em 127 V~ e em 220 V~; o ensaio em 264 V~ só é liberado se o dreno medido na aplicação do curto em 220 V~ ficar ≤ 520 V.
2. **Saturação no limite de corrente.** Com o E-30/15/14 (A<sub>mín</sub> ≈ {{amin_mm2}} mm², estimada) B fica em {{b_lim_amin}} T no limite máximo de corrente, abaixo dos 0,39 T adotados a 100 °C, mas com pouca folga (figura 6). O transformador é ensaiado a quente com a rampa de corrente até ≥ 3,8 A; se ela curvar antes de 3,7 A, R9/R10 passam de 0,68 Ω para 0,75 Ω.
3. **NTC de partida.** A partida a frio em 264 V~ exige {{e_ntc_264}} J ({{e_ntc_264_c20}} J com C1 +20 %), acima dos 10 J do SL10 10002 previsto antes. Por isso o RT1 passou a ser o SL10 10003 (17 J), com *footprint* de passo 7,8 mm (apêndice A). Ele trabalha quente (≈ 1,1 W estimado em 90 V~ a plena carga) e esfria com constante térmica de 30 s (≈ 1,5 min para voltar ao frio); religar logo após desligar dá uma corrente de energização maior, limitada pela resistência da rede e do fusível.
4. **Optoacoplador.** A malha foi projetada para CTR de 0,5 a 1,6. O LTV-817M é comprado no rank A (80–160 %): com o rank B (até 260 %) a margem de ganho cairia para {{gm_rankb}} dB. A corrente do LED foi revista na verificação por bloco (seção 4.10): R14, R19 e C8 mudaram para que o opto controle o COMP também com o CTR mínimo do rank A.
5. **Carga leve.** Em 264 V~ com 5 % de carga o pico de borda no CS, depois do filtro, fica próximo do nível de corte; na bancada, se houver pulsos truncados, C3 passa de 100 pF para 220 pF. Com I<sub>CC</sub> = 17 mA, o sobressinal inicial pode deixar o CI sem pulsos por ≈ 40 ms e levar o VCC ao UVLO (a fonte reinicia sozinha); o ensaio de degrau 100 → 5 % em 90 V~ verifica esse caso. Se o VCC medido ficar abaixo de 9 V, R13 passa de 47 Ω para 33 Ω e o ensaio de curto é repetido.
6. **Rendimento.** O rendimento simulado em 220 V~ é {{eta_220}} %; somando as perdas que o modelo não tem (núcleo e resistência real do L2, ≈ 0,5 W) fica em ≈ 83,5 %, coerente com o cálculo ({{eta_calc_220}} %). A meta interna de 85 % não é atingida; o enunciado não fixa rendimento.

## 6. Esquemático e placa de circuito impresso

### 6.1 Esquemático

O esquemático (figura 26; `04_KiCad/fonte_flyback_12V3A.kicad_sch`) tem 54 componentes elétricos, 2 dissipadores FK 224, 11 pontos de teste e 4 furos de fixação; ERC com {{erc_status}}. O *netlist*, a lista de materiais, a ficha do transformador e o esquemático LTspice da figura 15 saem do mesmo arquivo, e por isso descrevem a mesma ligação.

<div class="rot">

![Figura 26 – Esquemático completo da fonte (KiCad 10), girado 90° para caber na página.](assets/esquematico_B1_rot.png)

</div>

### 6.2 Tecnologia da placa

Na etapa de planejamento (Aula 08, slide 4) escolhemos placa de **face simples em fenolite FR-2 de 1,6 mm**, com cobre de 35 µm só na face inferior, **{{pcb_w}} × {{pcb_h}} mm**, todos os componentes PTH e sem máscara de solda (estanhada ou envernizada depois da corrosão). É a tecnologia de menor custo e a que pode ser produzida no laboratório. Ela tem três consequências, tratadas a seguir: as distâncias entre condutores são as de placa **sem revestimento**; não há camada para um plano de terra; e não há vias — um cruzamento só pode ser feito por *jumper* de fio na face de componentes. A placa não cabe em 100 × 100 mm sem violar as distâncias de alta tensão: a coluna de entrada precisa de duas fileiras (≈ 25 mm) e ainda há a barreira de 6,4 mm, os dois dissipadores FK 224 (25 mm cada) e C1 de Ø 18 mm.

### 6.3 Distâncias e larguras de trilha

As distâncias seguem a **IPC-2221B, tabela 6-1, coluna B2** (condutores externos sem revestimento, até 3050 m de altitude), apresentada na Aula 08 (slide 60). A isolação entre primário e secundário segue a **IEC 62368-1** (isolação reforçada para 250 V eficazes, grau de poluição 2, material do grupo IIIb, caso do fenolite) e a **IEC 60664-1**, que admite uma fenda de pelo menos 1 mm na placa para interromper a linha de fuga. A tabela 29 traduz essas normas em classes de rede do KiCad; a distância exigida entre duas redes é a maior das duas classes, e todas as regras estão no arquivo `fonte_flyback_12V3A.kicad_dru`, de modo que o DRC verifica a placa inteira. O roteador usa 0,1 mm de folga sobre esses valores.

**Tabela 29 – Distâncias adotadas por classe de rede [CAD].**

| Classe | Redes | Tensão de trabalho | IPC-2221B B2 | Adotado | Observação |
|---|---|---|---|---|---|
| Sinais (Default) | UC3845, *gate*, CS, VCC, VREF, realimentação | 0–30 V | 0,05–0,1 mm | **0,4 mm** | 0,4 mm pelo processo de corrosão do fenolite |
| MV | auxiliar, secundário de potência | 31–100 V | 0,6 mm | **0,6 mm** | auxiliar ≈ {{v_aux}} V; secundário até {{vd1_sim}} V de pico reverso |
| HV | rede, *bulk*, grampo | 301–500 V (pico de 264 V~ = 373 V) | 2,5 mm | **2,5 mm** | também ≥ 2,0 mm até a borda da placa |
| DRAIN | dreno do MOSFET | até 560 V (curto simulado: {{vds_aplic}} V) | 2,5 mm + 0,005 mm/V acima de 500 V | **2,8 mm** | exceção só na área dos terminais do próprio TO-220 (passo fixo de 2,54 mm) |
| Primário–secundário | toda rede do primário × toda rede do secundário | 250 V~, isolação reforçada | IEC 62368-1 (PD2, grupo IIIb) | **6,4 mm** | fendas de 1,2 mm sob Y1 + T1 e sob o optoacoplador (IEC 60664-1) |

A tabela 30 traz as menores distâncias medidas na placa roteada (`04_KiCad/mede_layout.py`). Na área dos terminais do TO-220 o próprio encapsulamento tem 0,54 mm entre pinos; as trilhas saem a ≥ 0,8 mm e passam a 2,8 mm fora dessa área.

**Tabela 30 – Menores distâncias medidas por par de classes [CAD].**

| Par de classes | Medido (mm) | Mínimo (mm) | Situação |
|---|---|---|---|
| Primário × secundário | {{pcb_dist_pp}} | 6,40 | atende |
| Dreno × alta tensão | {{pcb_dist_dhv}} | 2,80 | atende |
| Dreno × sinal | {{pcb_dist_dlv}} | 2,80 | atende |
| Alta tensão × alta tensão | {{pcb_dist_hvhv}} | 2,50 | atende |
| Alta tensão × MV | {{pcb_dist_hvmv}} | 2,50 | atende |
| Alta tensão × sinal (*bulk* × malha de terra do controle, junto a R3) | 2,50 | 2,50 | atende, no limite (geometria exata do KiCad; o DRC confere) |
| MV × sinal | {{pcb_dist_mvlv}} | 0,60 | atende |
| Sinal × sinal | {{pcb_dist_lvlv}} | 0,40 | atende |

Larguras mínimas (IPC-2221B, camada externa, 35 µm, elevação ≤ 20 °C; Aula 08, slide 61): 1,2 mm no dreno e no SW, 1,5 mm no *bulk* e no retorno de potência do primário, 2,0–3,0 mm no secundário de potência (1,4 mm só nos pescoços de poucos milímetros junto aos pinos de D1), 0,8 mm no *gate* e no VCC e 0,5 mm nos sinais. Como o cobre adere menos ao fenolite que ao FR-4, as **ilhas têm no mínimo 2,0 mm** (anel ≥ 0,3 mm), exceto nos encapsulamentos de passo fixo (DIP, TO-220, bornes). O optoacoplador LTV-817M, de terminais de 400 mil, tem 8,6 mm entre as ilhas do LED e as do transistor, o que dá os 6,4 mm entre primário e secundário sem exceção na regra.

### 6.4 Retornos e aterramento

Em face simples, um plano de terra preenchendo os espaços livres não seria um plano de referência: ficaria recortado pelas trilhas, a corrente comutada do primário passaria por baixo do controle e o cobre reduziria as distâncias de isolação. Seguimos a regra da Aula 08 (slide 26) — terra de sinal separado do terra de potência, **unidos em um único ponto**, sem laços — e a seção de layout do datasheet do UC3845 (Aula 08, slide 34):

- **Potência só com trilhas largas em estrela, sem preenchimento de cobre.** A entrada, o barramento, a chave e a saída não têm malha de terra.
- **Estrela do primário no lado frio do R<sub>sense</sub>** (terminal 2 de R10): ali chegam, por trilhas separadas, o negativo de C1 e da ponte, o retorno do auxiliar e a trilha única do terra de sinal. A corrente pulsada do MOSFET não percorre o terra do UC3845 e o pino CS mede só a tensão de R<sub>sense</sub>.
- **Estrela do secundário no negativo de C13**, o capacitor de saída: o divisor do TL431 mede a tensão onde a carga a recebe (ligação Kelvin), sem a queda das trilhas de potência.
- **Preenchimento de cobre só sob o controle e sob a realimentação**: uma área de terra de sinal sob o UC3845 e seus passivos (C<sub>T</sub>, filtros do CS e do COMP, desacoplamentos junto aos pinos 7, VCC, e 8, VREF; Aula 08, slide 33) e outra sob o TL431 e o divisor. O roteador proíbe o terra de potência dentro dessas áreas, e cada uma se liga à estrela por uma só trilha.

### 6.5 Posicionamento, laços de comutação e jumpers

O laço C1 → T1 → Q1 → R<sub>sense</sub> → C1 conduz a corrente pulsada do primário e é o que mais irradia: C1 fica ao lado de T1, Q1 entre os dois com o dreno ligado ao pino 3 do transformador em linha reta ({{pcb_qd_t1}} mm; a rede de dreno inteira, com o ramo do grampo, tem {{pcb_l_drain}} mm) e R<sub>sense</sub> junto ao *source* de Q1, sob o dissipador. O grampo RCD fica junto a T1, e o laço do secundário (T1 → D1 → C10–C12) também é curto. O UC3845 fica abaixo de Q1, com *gate* ({{pcb_l_gate}} mm) e CS ({{pcb_l_cs}} mm, com o filtro de 1 kΩ / 100 pF junto ao CI) curtos e longe do transformador (*driver* junto ao transistor, Aula 08, slide 26). O fluxo é linear — rede à esquerda, transformador sobre a barreira de isolação no centro, saída à direita (slide 16) —, e as trilhas usam dobras de 45° (slide 23).

Sem vias, um cruzamento inevitável é feito com *jumper* de fio nu (0,6 mm, rente à placa) na face de componentes. O roteador (`router_1f.py`) só usa *jumper* como último recurso — em sinal de baixa tensão e baixa corrente, quando o desvio economizado passa de 30 mm ou não há caminho — e nunca em alta tensão, dreno, *gate*, CS ou potência do secundário, onde o fio acrescentaria indutância e área de laço. A placa usa **{{n_jumpers}} jumpers** (tabela 31). É a topologia clássica do UC384x em face simples: o terra de sinal precisa alcançar o CI pelos dois lados, enquanto VCC, *gate*, CS e COMP entram por cima.

**Tabela 31 – Jumpers de fio (face de componentes).**

| Jumper | Rede | Comprimento | Por quê |
|---|---|---|---|
| W1 | VCC | 7,5 mm | o VCC cruza o retorno do auxiliar entre T1 e o UC3845 |
| W2 | COMP | 12,5 mm | o sinal do opto atravessa o terra de sinal até o pino 1 |
| W3 | COMP | 10,0 mm | idem, lado do *pull-up* R14 |
| W4 | VREF | 7,5 mm | VREF até R12, R14 e C7, passando sobre o *driver* |
| W5 | terra de sinal do primário | 7,5 mm | fecha a área de terra do controle |
| W6 | terra de sinal do primário | 10,0 mm | idem, lado do retorno do auxiliar |
| W7 | terra de sinal do secundário | 7,5 mm | terra da realimentação até o divisor |

### 6.6 Regras de layout e verificação

O DRC do KiCad com as regras da tabela 29 terminou com **{{drc_err}} erros e {{drc_unc}} ligações não conectadas**; os {{drc_warn}} avisos são de serigrafia e de biblioteca, sem efeito elétrico. Na comparação com o esquemático só os sete *jumpers* W1–W7 aparecem como itens a mais, porque são fio e não componente elétrico. Para garantir que as regras realmente funcionam, um ensaio de cobertura (`04_KiCad/utils/testa_regras.py`) cria violações deliberadas em uma cópia da placa: **as 8 regras ensaiadas disparam** (HV, DRAIN, MV, primário × secundário, face simples, largura de alta tensão, largura do secundário de potência e distância à borda).

**Tabela 32 – Regras de layout e como foram atendidas.**

| Regra (Aula 08 / IPC-2221B / IEC 62368-1) | Como foi atendida | Verificação |
|---|---|---|
| Fluxo linear entrada → saída (slide 16) | J1 à esquerda → F1, RT1, RV1, CX1, L1, CX2 → BR1 → C1 → Q1/T1 → D1 → banco → L2 → J2 à direita | `placement.py` |
| Laços de alta di/dt curtos (slide 24) | C1 → T1 → Q1 → R<sub>sense</sub> fechado; dreno de Q1 a {{pcb_qd_t1}} mm de T1.3; grampo junto a T1 | `mede_layout.py` |
| Terra de sinal × terra de potência (slide 26) | estrela no lado frio do R<sub>sense</sub> (primário) e em C13− (secundário); cobre só sob o controle e a realimentação | `router_1f.py` |
| Distâncias por tensão (slides 24 e 60) | IPC-2221B B2 em classes de rede (tabelas 29 e 30) | DRC |
| Isolação primário–secundário | {{pcb_dist_pp}} mm (mínimo 6,4 mm) + fendas de 1,2 mm; opto de 400 mil; isolação reforçada dentro do T1 | regra `isolacao_prim_sec` |
| Face simples | nenhuma trilha, zona ou via na face superior; cruzamentos por {{n_jumpers}} *jumpers* | regra `face_simples` |
| Fenolite | ilhas ≥ 2,0 mm; anel ≥ 0,3 mm (limitado pelo passo do TO-220 e do TL431) | regra `anel_fenolite` |
| Térmico (slide 16) | Q1 e D1 com FK 224 parafusado; R5/R6 em pé, afastados de C1 | lista de materiais, `placement.py` |
| Pontos de medida no protótipo (slide 49) | 11 TPs com nome: BULK, DRAIN, SW, GATE, VCC, VREF, COMP, CS, PGND, VO, SGND | esquemático |
| Resultado | DRC: {{drc_status}}; ensaio de cobertura: 8 de 8 regras | `kicad-cli`, `testa_regras.py` |

<div class="wide">

![Figura 27 – Placa completa ({{pcb_w}} × {{pcb_h}} mm) vista da face de componentes: cobre da face inferior (azul), serigrafia e jumpers W1–W7 (amarelo).](assets/pcb_final_completa.png)

</div>

<div class="fig2">

![Figura 28 – Face de cobre (inferior), espelhada como na transferência para a placa: retornos em estrela e cobre só sob o controle e a realimentação.](assets/pcb_final_cobre.png)

![Figura 29 – Serigrafia da face de componentes, com as referências e os jumpers.](assets/pcb_final_serigrafia.png)

</div>

<div class="fig2">

![Figura 30 – Vista 3D da placa montada (vista superior).](assets/pcb_final_3d_topo.png)

![Figura 31 – Vista 3D isométrica da placa montada.](assets/pcb_final_3d_iso.png)

</div>

**Pendências antes de fabricar.** (1) **Carretel do T1:** o *footprint* usa um carretel horizontal de 12 pinos (6 + 6), fileiras a 23 mm e passo de 5 mm, conforme dados de distribuidor, sem desenho do fabricante; o carretel comprado será medido (número de pinos, passo, distância entre fileiras e diâmetro do pino) e o *footprint* ajustado se for diferente. (2) **FK 224:** conferir a altura do furo M3 e se o TO-220 encosta na base; Q1 e D1 foram posicionados para encostar. (3) **D1:** a aba é o catodo (+12 V); montar com mica e bucha no dissipador.

## 7. Lista de materiais e custo

A lista de materiais (`05_BOM_Custo/BOM.xlsx`) tem {{custo_itens}} itens, cada um com *part number*, fabricante e código de distribuidor. É um orçamento de engenharia, com preços de distribuidores de outubro e novembro de 2026 e provisões para os itens ainda sem cotação; não é uma cotação de compra. O custo é de **US$ {{custo_1}} por fonte em 1 unidade** (≈ R$ {{custo_brl}}) e **US$ {{custo_100}} em 100 unidades**. A placa de face simples em fenolite entra com US$ {{pcb_usd1}} por unidade (lote de 5 placas a ≈ US$ 25 com frete); para montar um único exemplar comprando esse lote, a saída de caixa é de ≈ US$ {{custo_caixa}} antes de impostos (menos se a placa for corroída no laboratório). Os blocos mais caros são o secundário (diodo com dissipador e capacitores), o filtro de EMI (principalmente o choke), o transformador e a placa (tabela 33).

**Tabela 33 – Custo por bloco funcional.**

| Bloco | Itens | US$ (1 un.) | US$ (100 un.) | % do total |
|---|---|---|---|---|
{{custo_blocos}}

## 8. Plano de montagem e ensaios

Para a Possibilidade II o protótipo será montado e ensaiado conforme o guia `08_Montagem/GUIA_MONTAGEM.md`, que traz a ficha de fabricação do T1 com pinagem única, os ensaios do transformador antes da montagem (L<sub>p</sub>, L<sub>lk</sub>, relação, fase e saturação a quente), o pedido de compra, o cronograma e o registro de medições. A montagem é feita por blocos, cada um testado antes do seguinte:

1. **Entrada e retificador** (sem Q1, U1 e T1), por transformador isolador e variac em 127 V~: tensão de *bulk* e temperatura do NTC e do varistor.
2. **Controle sem potência**: UC3845 alimentado por fonte de bancada de 15 V; VREF, oscilador, frequência e razão cíclica na saída.
3. **Potência em tensão reduzida** (40–60 V~, carga de 0,3 A): regulação, forma de onda no dreno e no R<sub>sense</sub>.
4. **Tensão plena** (127 e 220 V~), de 10 a 100 % de carga, com a tabela de aceite do guia e 30 min em plena carga para as temperaturas de Q1, D1, T1, R5/R6, R15, NTC, C1 e C10–C12; nesta etapa mede-se também a ondulação com e sem o pós-filtro L2–C13 (seção 4.13).
5. **Transitórios**: degraus 50 ↔ 100 %, partida a frio em 90 e 264 V~ e, por último, o **curto-circuito**, liberado só depois dos ensaios anteriores, com duração curta e os critérios de parada do guia (seções 4.9 e 5.9).

A instrumentação segue a Aula 05 (slides 59 a 72): transformador isolador com o terra de proteção do osciloscópio mantido, sonda diferencial para a tensão no dreno, sonda de corrente para a corrente de dreno e descarga de C1 com resistor de potência antes de qualquer manuseio. As formas de onda das figuras 16 a 24 servem de referência para a bancada, porque foram tiradas nos mesmos pontos de teste da placa. Os resultados medidos entrarão com a etiqueta [M]; **até a data deste relatório não há resultado experimental**. O guia traz também os critérios de bancada que saíram da verificação da seção 5.9: dreno ≤ 520 V a plena carga e ≤ 552 V na partida a frio em 264 V~, ensaio de saturação do T1 a quente, curto primeiro em 127 V~ e depois em 220 V~, VCC > 9 V e pico de borda no CS em carga leve, temperaturas e rendimento.

## 9. Conclusão

O objetivo do trabalho — projetar uma fonte flyback de 12 V / 3 A com entrada universal, UC3845, proteções, filtro de EMI, grampo e malha fechada — foi atingido nas etapas de cálculo, simulação, esquemático, lista de materiais e layout; falta a etapa experimental.

O transformador E-30/15/14 ({{np}}/{{ns}}/{{naux}} espiras, L<sub>p</sub> = {{lp_real}} µH, entreferro de {{lg}} mm) foi dimensionado com B = {{b_max}} T e N<sub>p</sub> escolhido para ficar abaixo da saturação do ferrite quente mesmo no maior pico permitido pelo limite de corrente ({{b_lim_typ}}–{{b_lim_max}} T na A<sub>e</sub>, {{b_lim_amin}} T na seção mínima, &lt; {{b_sat}} T), com ΔT = {{dt}} °C e ocupação de {{kocup}}. As margens de tensão, potência e temperatura foram verificadas componente a componente: diodo de saída de {{dio_vrrm}} V ({{vd1_pct}} % da nominal na simulação), resistores do grampo dimensionados para o limite de corrente, dissipadores FK 224 — necessário em D1, recomendado em Q1, dispensado na ponte — e capacitores escolhidos por tecnologia conforme a função. Na simulação, V<sub>o</sub> = {{vo_min}}–{{vo_max}} V em toda a faixa, ondulação ≤ {{vopp}} mV, V<sub>ds</sub> = {{vds_264}} V em 264 V~ ({{vds_264_pct}} % de 650 V), partida e degraus estáveis e rendimento de {{eta_220}} % em 220 V~, coerente com o orçamento de perdas ({{eta_calc_min}}–{{eta_calc_max}} %); as diferenças entre cálculo e simulação são explicadas pelas hipóteses conservadoras do cálculo. O esquemático com os modelos dos fabricantes, desenhado a partir da placa, confirmou esses números com diferenças de poucos por cento, exceto pelo MOSFET e pelo UC3845, cujos modelos oficiais não convergiram e foram mantidos os ajustados. No curto-circuito a proteção atua como previsto: o CI desliga por UVLO em {{hic_uvlo_s}} ms e religa sozinho após a remoção, enquanto R13 = {{r_aux}} Ω mantém o VCC acima de {{vcc5_90}} V com 5 % de carga. A verificação contra os datasheets (seção 5.9) deixou ressalvas tratadas por procedimento de bancada ou escolha de compra, sem mudança na placa: a tensão no dreno na aplicação do curto em 264 V~ com curto ideal, a folga pequena de saturação na seção mínima (estimada) do núcleo, a energia do NTC na partida a frio em 264 V~ e o rank do optoacoplador. A verificação por bloco (seção 4.14 e apêndice A), feita depois contra os datasheets e as notas de aplicação, encontrou um erro de dimensionamento: com VFB aterrado o opto também precisa absorver a corrente de fonte do amplificador de erro do UC3845, e com o CTR mínimo do rank A a saída sairia de regulação em carga leve (12,61 V simulados). R14, R19 e C8 foram corrigidos sem mudar a malha nem a placa. A avaliação de simplificações manteve todos os blocos, com o pós-filtro LC como montagem opcional a decidir na bancada.

A placa final é de face simples em fenolite, {{pcb_w}} × {{pcb_h}} mm, com as distâncias da IPC-2221B e a isolação reforçada da IEC 62368-1 escritas como regras do DRC ({{drc_err}} erros, {{drc_unc}} ligações não conectadas, 8 de 8 regras com cobertura ensaiada), {{pcb_dist_pp}} mm entre primário e secundário, retornos em estrela, cobre só sob o controle e a realimentação e {{n_jumpers}} *jumpers* de fio em sinais de baixa tensão.

Ficam como trabalho seguinte: medir o carretel do T1 e conferir a montagem dos FK 224; montar o protótipo; medir L<sub>lk</sub> e a saturação do transformador real, as temperaturas de Q1, D1 e C1, o VCC em carga leve, a ondulação com e sem o pós-filtro e as emissões conduzidas; e verificar na bancada, com sonda de corrente, a corrente em degraus na aplicação do curto ({{jan_id_aplic}} A no modelo linear) antes de qualquer ensaio de curto prolongado; o curto em 264 V~ só será ensaiado se o dreno na aplicação do curto em 220 V~ ficar ≤ 520 V.

## Referências

1. MOIA, J. *Eletrônica de Potência II – apresentações das aulas*: 01 Revisão de eletrônica de potência; 02 Perdas e dissipadores; 03 Metodologia de projeto; 04A Revisão de eletromagnetismo; 04B Projeto de indutores de alta frequência; 04C Projeto de transformadores de alta frequência; 05 Circuito de comando; 06 Qualidade de energia e fator de potência; 07 Fontes chaveadas; 08 Layout de PCI e DFM. Florianópolis: IFSC, 2026.
2. IFSC. *Plano de Ensino – Eletrônica de Potência II (ELP22109), 2026-2*; *Projeto Semestral 2026-2* (enunciado). Florianópolis: IFSC, 2026.
3. BARBI, I. *Projeto de fontes chaveadas*. Florianópolis: Edição do Autor, 2003.
4. BARBI, I. *Eletrônica de potência*. 5. ed. Florianópolis: Edição do Autor, 2005.
5. ERICKSON, R. W.; MAKSIMOVIĆ, D. *Fundamentals of power electronics*. 2. ed. Kluwer, 2001.
6. MOHAN, N.; UNDELAND, T.; ROBBINS, W. *Power electronics: converters, applications and design*. 2. ed. Wiley, 1995.
7. TEXAS INSTRUMENTS. *UCx84x Current-Mode PWM Controllers* (SLUS223), seção de layout; *UCC28C4x* (modelo SPICE do UCC28C45); *TL431 / TL432* (SLVS543) e modelo SPICE SLVM071B; literatura SLUP254 (*Power Supply Design Seminar*).
8. STMICROELECTRONICS. *STF13N65M2* (DocID026893, rev. 2) e *STP13N65M2* (DS10587), com modelo SPICE; *STPS20150CT* (rev. 8), com modelo SPICE; *UC3845B*. ONSEMI. *UC3844B, UC3845B – High Performance Current Mode Controllers* (I<sub>CC</sub> 12 mA típ. / 17 mA máx.).
9. POWER INTEGRATIONS. *AN-18: TOPSwitch flyback transformer construction guide*.
10. IPC. *IPC-2221B – Generic Standard on Printed Board Design*, 2012, tabela 6-1.
11. IEC. *IEC 62368-1 – Audio/video, information and communication technology equipment – Safety requirements*; *IEC 60664-1 – Insulation coordination for equipment within low-voltage systems*; *IEC 61000-3-2 – Limits for harmonic current emissions*.
12. SCHAFFNER. *RN series common-mode chokes* (RN214); LITTELFUSE. *TR5 subminiature fuses* e *560 series holders*; NICHICON. *UCY series*; RUBYCON. *ZLH series*; WIMA. *MKS2* e *FKP2*; VISHAY. *PR02/PR03*, *GBU4J*, *UF4004/UF4007* (com modelos SPICE); LITE-ON. *LTV-8X7 series* (DS-70-96-0016, ranks de CTR); VISHAY/AMETHERM. *SL10 – NTC thermistors, inrush current limiters* (doc. 24503); FISCHER ELEKTRONIK. *FK 224 SA 220*.
13. THORNTON ELETRÔNICA. *Núcleo de ferrite NEE-30/15/14* (A<sub>e</sub> = 122 mm², l<sub>e</sub> = 67 mm, V<sub>e</sub> = 8174 mm³; carretel CE-30/15/14, janela 85 mm²), https://www.thornton.com.br/pdf/nee_30_15_14.pdf, e *material IP12R*.
14. ANALOG DEVICES. *LTspice – Help*; KICAD. *KiCad 10 documentation – kicad-cli, custom design rules*.
15. ONSEMI (Fairchild). *AN-4147 – Design guidelines for RCD snubber of flyback converters*; *AN-4137 – Design guidelines for off-line flyback converters using FPS*; BASSO, C. *TND381 – The TL431 in the control of switching power supplies*.
16. TODD, P. C. *Snubber circuits: theory, design and application*. Unitrode/Texas Instruments (SLUP100).
17. LITTELFUSE. *383 Series TR5 time-lag fuses* (38312000000) e *Fuseology – fuse selection guide*; TDK. *SIOV metal oxide varistors S14K275*; VISHAY. *PR01/PR02/PR03* (doc. 28729) e *VY1 Y1 capacitors*; PHOENIX CONTACT. *MKDS 1,5/2-5,08* (1715721).

## Apêndice A – Verificação dos componentes por bloco

{{verificacao}}
