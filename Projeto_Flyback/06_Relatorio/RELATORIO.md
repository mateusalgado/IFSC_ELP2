<!--
ESTE É O TEMPLATE. Os trechos entre chaves duplas, como 64,7 ou 84,6, são MARCADORES preenchidos automaticamente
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
| Topologia | Flyback MCD | 64,7 kHz, modo corrente de pico |
| Rendimento em 220 V [S] | 84,6 % | meta 85 %, cálculo 82,8 % |
| V<sub>ds</sub> máx. em regime, 264 V [S] | 483 V | 74 % de 650 V |
| Regulação [S] | 12,067–12,079 V | ondulação ≤ 6,8 mV |
| Curto-circuito [S] | hiccup | UVLO em 230 ms, 127 ms desligado |
| Placa [CAD] | face simples | fenolite FR-2, 110 × 100 mm, DRC sem erros |

**Resumo.** Este relatório apresenta o projeto de uma fonte CA-CC isolada de 36 W (12 V / 3 A) com entrada universal de 90 a 264 V~, desenvolvida no Tema II do projeto semestral. O circuito é uma ponte retificadora com filtro capacitivo seguida de um conversor flyback em condução descontínua, controlado pelo UC3845B em modo corrente de pico e regulado por TL431 e optoacoplador. O projeto segue a metodologia da disciplina (Aula 03). Ele parte da especificação e dimensiona cada estágio com as equações das Aulas 02 a 08: proteções, filtro de EMI, capacitor de *bulk*, transformador, MOSFET e perdas, grampo RCD, diodo e filtro de saída, componentes do CI, compensador e dissipadores. As escolhas são verificadas por simulação no LTspice, e o trabalho termina no esquemático, na lista de materiais com custo e no layout de uma placa de face simples em fenolite. Na simulação a saída fica entre 12,067 e 12,079 V em toda a faixa de entrada e de carga, o rendimento é de 84,6 % em 220 V~ e a tensão máxima no MOSFET em regime é de 483 V (74 % da nominal). Com a saída em curto, o CI desliga por subtensão e tenta religar em ciclos (*hiccup*). Um segundo esquemático no LTspice, com os modelos SPICE dos fabricantes, confirma esses resultados com diferenças de poucos por cento. Uma verificação final de cada bloco contra os datasheets corrigiu o dimensionamento da realimentação (R14, R19 e C8) sem mudar a placa. A placa passou no verificador de regras do KiCad sem erros. O protótipo está em preparação, e ainda não há medições.

## 1. Introdução

### 1.1 Objetivo e aplicação

O objetivo do trabalho é projetar um conversor estático conforme o Tema II do Enunciado do Projeto Semestral: um retificador em ponte completa a diodos com filtro capacitivo, seguido de uma fonte chaveada flyback com o CI dedicado UC3845 e saída menor que 25 V. O enunciado exige ainda:

- proteções contra surtos da rede
- filtro de EMI
- grampeamento da tensão sobre o transistor (*snubber*)
- malha fechada da tensão de saída.

Escolhemos uma fonte de mesa de **12 V / 3 A (36 W)** com entrada universal **90–264 V~**, da classe das fontes usadas em roteadores, câmeras de CFTV, fitas de LED e pequenos equipamentos de automação. A faixa universal cobre, com a mesma placa, as redes de 127 V e 220 V previstas no enunciado.

O trabalho segue um fio único, que é também a ordem do relatório:

1. **Especificação** – requisitos e hipóteses de projeto (seções 1.2 e 3.3).
2. **Arquitetura** – diagrama de blocos (figura 1) e funcionamento de cada bloco, com as equações das aulas (seção 2).
3. **Projeto dos blocos**, na ordem do caminho da energia: entrada e proteções, filtro de EMI, retificador e *bulk*, transformador, MOSFET, grampo, diodo e filtro de saída. Depois vêm o circuito de comando, a malha de realimentação e os dissipadores (seções 4.1 a 4.13). Cada bloco usa os valores dos blocos anteriores.
4. **Verificação**, em quatro níveis:
   - cálculo [C], na memória de cálculo de cada bloco (seção 4)
   - simulação [S] no LTspice, com modelos ajustados aos datasheets e com os modelos dos fabricantes (seção 5)
   - verificação no KiCad [CAD]: ERC do esquemático e DRC da placa com as distâncias de isolação (seção 6)
   - verificação por bloco, componente a componente, contra os datasheets e as notas de aplicação (seção 4.14 e apêndice A).
5. **Resultados** – esquemático e placa (seção 6), lista de materiais e custo (seção 7), plano de montagem e ensaios (seção 8) e conclusão (seção 9).

A figura 1 mostra a arquitetura. No primário estão as proteções (fusível, NTC e varistor), o filtro de EMI, a ponte, o capacitor de *bulk*, o MOSFET com o grampo RCD e o circuito de comando. O UC3845B é alimentado primeiro por um resistor de partida e depois pelo enrolamento auxiliar. No secundário estão o diodo Schottky, o banco de capacitores e o pós-filtro LC. A realimentação cruza a barreira de isolação pelo optoacoplador.

![Figura 1 – Diagrama de blocos da fonte com os valores adotados.](assets/diagrama_blocos.svg)

### 1.2 Especificações e requisitos

A tabela 1 reúne os requisitos, tanto os do enunciado quanto os fixados por nós, e mostra como cada um foi verificado. As etiquetas indicam a origem do número: [C] cálculo, [S] simulação, [CAD] verificação no KiCad e [M] medição (seção 3.4).

**Tabela 1 – Requisitos e verificação.**

| Requisito | Especificado | Origem do requisito | Verificação | Resultado |
|---|---|---|---|---|
| Tensão de entrada | 90–264 V~, 50/60 Hz | enunciado (220 V ou multitensão) | cálculo + simulação em 90/127/220/264 V | V<sub>o</sub> 12,067–12,079 V em toda a faixa [S] |
| Tensão e corrente de saída | 12,0 V ± 5 %, 0,15–3,0 A (36 W) | escolha nossa (< 25 V) | simulação de 5 a 100 % de carga | regulação < 0,1 % [S] |
| Ondulação de saída | ≤ 120 mV p-p (1 % de V<sub>o</sub>) | prática para fontes de mesa | simulação (comutação e ciclos de rede) | ≤ 6,8 mV na comutação · ≤ 9,9 mV com os ciclos de rede [S] |
| Frequência de comutação | 65 kHz | compromisso tamanho × perdas | R<sub>T</sub>/C<sub>T</sub> do UC3845 (f<sub>s</sub> = f<sub>osc</sub>/2, D ≤ 0,5) | 64,7 kHz [C] |
| Rendimento | meta 85 % em 220 V | boa prática para 36 W | simulação em plena carga | 84,6 % em 220 V, um pouco abaixo da meta · 82,0–84,6 % na faixa [S] |
| Tensão no MOSFET | ≤ 80 % de 650 V (520 V) em regime<br>≤ 85 % (552 V) na partida<br>≤ 90 % (585 V) em falha | Aula 03 (margem de tensão) | simulação em 264 V, L<sub>lk</sub> 2 e 3 %, partida, curto | 483 V em regime · 517 V na partida · 570 V na aplicação do curto em 220 V [S]<br>Em 264 V o curto ideal leva a 644 V, acima do limite: ensaio condicionado (seção 5.9) |
| Tensão no diodo de saída | ≤ 80 % de V<sub>RRM</sub> | Aula 03 | simulação em 264 V | 86 V = 57 % de 150 V [S] |
| Proteções | fusível, NTC, varistor, limite ciclo a ciclo, hiccup no curto, grampo RCD | enunciado (surtos, snubber) · Aula 07 (curto) | cálculo + simulação do curto | F1 Littelfuse 383 (T 2 A, 300 V) e RT1 SL10 10003 (17 J) (seção 4.1) [C] · desligamento por UVLO em 230 ms e religamento após a remoção [S] |
| Filtro de EMI | X2 + choke de modo comum + X2 + Y1 | enunciado | cálculo (curva ideal) | f<sub>DM</sub> 43 kHz, f<sub>CM</sub> 24 kHz [C] · medição com LISN pendente |
| Isolação | transformador + opto + 6,4 mm na PCI | IEC 62368-1 (reforçada, 250 V) | construção do T1, opto de 400 mil, regras do DRC | T1 com 3 camadas de fita de poliéster e fita de margem de 3 mm · LTV-817M · 7,50 mm medidos na placa [CAD] |
| Estabilidade | margem de fase ≥ 45° | Aula 05 | modelo de pequenos sinais + degraus simulados | MF 88° em plena carga (mín. 85° com 10–100 % de carga e CTR 0,5–1,6) [C] · degraus sem oscilação [S] |
| Construção | PTH, face simples | Aula 08 · Possibilidade II | DRC e ERC no KiCad | fenolite FR-2, 110 × 100 mm · DRC: 0 erros · ERC: 0 violações (`erc.json`, 2026-11-29) [CAD] |

### 1.3 Itens do enunciado e onde são atendidos

A tabela 2 relaciona cada item do enunciado com a seção que o atende.

**Tabela 2 – Itens exigidos pelo enunciado (Tema II, Possibilidades I e II).**

| Item do enunciado | Seção |
|---|---|
| Levantamento das características elétricas, requisitos e aplicações | 1.1, 1.2, 3.3 |
| Análise e escolha do conversor | 1.1, 2.2 |
| Proteções contra surtos da rede | 4.1 |
| Filtro de EMI | 4.2 |
| Projeto físico do transformador | 4.4 |
| Escolha do transistor: cálculo de perdas e escolha do dissipador | 4.5, 4.11 |
| Grampeamento da tensão sobre o transistor (snubber) | 4.6 |
| Escolha dos diodos e dos capacitores | 4.3, 4.6–4.8, 4.12 |
| Componentes associados ao CI e escolha do driver | 4.9 |
| Malha fechada da tensão de saída | 4.10 |
| Demais componentes (resistores, conectores) conferidos contra os datasheets | 4.14, apêndice A |
| Simulação do conversor | 5 |
| Esquemático completo | 6.1 |
| Layout da PCI (potência e comando) e boas práticas de layout | 6.2–6.6 |
| Lista de materiais com part number e custo, incluindo a PCI | 7 |
| Resultados experimentais (Possibilidade II) | 8 (plano de ensaios, medições pendentes) |

## 2. Fundamentação teórica

Esta seção resume o funcionamento de cada bloco e as equações usadas no dimensionamento da seção 4. A notação segue a das aulas.

### 2.1 Retificador com filtro capacitivo e proteções de entrada

A ponte só conduz perto do pico da tensão da rede, quando a tensão retificada supera a do capacitor de *bulk*. Por isso a corrente de entrada é pulsada, com fator de potência baixo e distorção harmônica alta (Aula 06, slides 17, 20 e 32). O exemplo sem correção do slide 35 tem FP = 0,59 e THD = 100 %. Para 36 W não é exigida correção do fator de potência, porque a IEC 61000-3-2 (classe D) só se aplica a partir de 75 W.

Entre os picos, o capacitor fornece a energia da carga, e a tensão mínima no vale define a razão cíclica máxima do flyback. A estimativa do capacitor vem de um balanço de energia: em cada semiciclo da rede (duração 1/(2f<sub>rede</sub>)) o capacitor descarrega do pico V<sub>pk</sub> até o vale V<sub>b,mín</sub> e entrega à carga a energia P<sub>in</sub>/(2f<sub>rede</sub>). É a mesma expressão da nota de aplicação AN-4137 da Fairchild/onsemi (ref. 15) para fontes flyback:

$$\frac{1}{2}\,C_b\left(V_{pk}^2-V_{b,\text{mín}}^2\right)=\frac{P_{in}}{2\,f_{\text{rede}}}\quad\Rightarrow\quad C_b=\frac{P_{in}}{f_{\text{rede}}\left(V_{pk}^2-V_{b,\text{mín}}^2\right)}$$

A conta supõe que o capacitor sustente a carga durante o semiciclo inteiro. Na prática a ponte conduz uma parte do semiciclo (≈ 42° em 90 V~) e recarrega o capacitor, então o tempo real de descarga é menor e a conta dá um capacitor um pouco maior que o necessário (é conservadora). O valor final foi conferido pela simulação numérica do retificador (seção 4.3).

As proteções de entrada seguem a Aula 07:

- **Fusível de ação lenta.** A corrente nominal é calculada na condição de maior corrente (menor tensão de rede) e multiplicada por 2 a 3. A velocidade de atuação é escolhida pela corrente de partida (slides 15 a 18).
- **Termistor NTC**, que limita a corrente de energização do capacitor de *bulk* (slide 19).
- **Varistor**, que grampeia os surtos da rede (slide 14).

$$2\,I_{in,\text{rms,máx}}\leq I_{\text{fus}}\leq 3\,I_{in,\text{rms,máx}}\qquad I_{\text{inrush}}=\frac{V_{pk,\text{máx}}}{R_{NTC}+R_s}$$

Os diodos da ponte são escolhidos com folga de tensão sobre o pico máximo da rede:

$$V_{RRM,\text{ponte}}\geq 1{,}5\,V_{pk,\text{máx}}$$

### 2.2 Conversor flyback em condução descontínua

O flyback é a topologia isolada mais simples para baixa potência (Aula 07, slide 10). Com o MOSFET conduzindo, o primário recebe a tensão de *bulk* V<sub>b</sub> e a corrente cresce linearmente, armazenando energia no entreferro. No bloqueio, essa energia vai para a saída pelo diodo. Em **condução descontínua (MCD)** a corrente do secundário zera antes do fim do período, o que traz três vantagens:

- o diodo de saída não tem recuperação reversa
- o MOSFET entra em condução com corrente nula
- a planta fica de primeira ordem para o controle por corrente.

As relações de projeto são as da Aula 04C (slides 19 a 23). Elas usam o rendimento η e a razão cíclica máxima D<sub>máx</sub> no vale da tensão de *bulk*:

$$W=\frac{P_o}{\eta\,f_s}=\frac{1}{2}L_pI_p^2\qquad I_p=\frac{2\,P_o}{\eta\,V_{b,\text{mín}}\,D_{\text{máx}}}\qquad L_p=\frac{V_{b,\text{mín}}\,D_{\text{máx}}}{I_p\,f_s}$$

$$V_r=\frac{D_{\text{máx}}}{1-D_{\text{máx}}}\,V_{b,\text{mín}}\qquad n=\frac{N_p}{N_s}=\frac{V_r}{V_o+V_F}\qquad V_{ds,\text{máx}}=V_{b,\text{máx}}+V_c$$

$$V_{D,\text{rev}}=V_o+\frac{V_{b,\text{máx}}}{n}$$

V<sub>r</sub> é a tensão refletida ao primário durante a desmagnetização, e V<sub>c</sub> é a tensão do grampo (seção 2.5). O MOSFET é o interruptor adequado para esta faixa: acima de 50 kHz, abaixo de 1600 V e baixa potência (Aula 01, slide 17).

### 2.3 Controle por corrente de pico com o UC3845

O UC3845 reúne oscilador, amplificador de erro, comparador de corrente, *latch*, proteção de subtensão (UVLO) e *driver* (Aula 05, slide 41, e Aula 07, slide 23). As relações usadas são as do datasheet. O UVLO liga em 8,4 V e desliga em 7,6 V. A frequência de comutação é metade da do oscilador, o que limita a razão cíclica a 50 %. A tensão do pino COMP é reduzida de 1,4 V e dividida por 3 antes do comparador de corrente, com limite de 1 V:

$$f_{\text{osc}}\approx\frac{1{,}72}{R_T\,C_T}\qquad f_s=\frac{f_{\text{osc}}}{2}\ (D\leq 50\ \%)\qquad V_{CS}=\frac{V_{COMP}-1{,}4}{3}\leq 1\ \text{V}$$

$$I_{\text{lim}}=\frac{V_{CS,th}}{R_s}$$

O comparador encerra cada pulso quando a tensão no resistor de sensoriamento R<sub>s</sub> atinge o limiar V<sub>CS,th</sub>, o que dá limitação de corrente ciclo a ciclo.

O CI parte por um resistor ligado ao *bulk* e depois é alimentado pelo enrolamento auxiliar. Se a saída entra em curto, o CI entra no modo *hiccup*:

1. a tensão do auxiliar também cai, e o capacitor do VCC descarrega até o UVLO (7,6 V)
2. o CI desliga, e o resistor de partida recarrega o capacitor até 8,4 V
3. o CI liga e tenta partir de novo.

Os dois tempos saem do balanço de corrente no capacitor C<sub>VCC</sub>, com I<sub>CC</sub> o consumo do CI em operação, I<sub>start</sub> a corrente do resistor de partida e I<sub>ST,CI</sub> o consumo do CI desligado:

$$t_{UVLO}=\frac{C_{VCC}\,(V_{aux}-7{,}6)}{I_{CC}-I_{\text{start}}}\qquad t_{\text{recarga}}=\frac{C_{VCC}\,(8{,}4-7{,}6)}{I_{\text{start}}-I_{ST,\text{CI}}}$$

Em regime, a tensão no VCC depende do resistor série do auxiliar (R13). Em MCD o auxiliar só carrega o capacitor durante a desmagnetização D<sub>2</sub>, que encolhe em carga leve, e por isso a queda em R13 é dividida por D<sub>2</sub>:

$$V_{CC}\approx V_{aux}-V_{D}-\frac{I_{CC}\,R_{13}}{D_2}$$

Essa expressão mostra o compromisso de R13. Um R13 grande filtra os picos de dispersão que, no curto, manteriam o VCC acima do UVLO. Um R13 pequeno mantém o VCC em carga leve.

A limitação ciclo a ciclo só funciona enquanto o núcleo é desmagnetizado a cada ciclo. Com a saída em curto, a tensão refletida cai a poucos volts. O tempo mínimo de condução do CI (atraso do comparador e do *driver* mais o filtro do pino CS) acrescenta corrente que o bloqueio não consegue retirar. A corrente cresce então em degraus, até que as quedas resistivas do secundário equilibrem o ciclo (seção 4.9).

**Driver.** O MOSFET tem o *source* no mesmo terra do CI, então o comando não precisa de isolação (Aula 05, slide 9). Usa-se a saída *totem-pole* do próprio UC3845 com o circuito básico não isolado da Aula 05 (slides 11 e 12):

- resistor de *gate*
- diodo em antiparalelo com esse resistor, para acelerar o bloqueio
- resistor *gate*-*source* contra disparo indevido (slide 10).

**Realimentação.** A tensão de saída é comparada com a referência do TL431, e o erro atravessa a isolação pelo optoacoplador até o pino COMP (Aula 05, slides 44 a 46). O compensador tipo 2 é formado pelo TL431 com R<sub>z</sub>–C<sub>z</sub>. O polo do optoacoplador com o *pull-up* (R<sub>pu</sub> e C<sub>p</sub>) entra no modelo da malha. O critério é margem de fase ≥ 45°:

$$V_o=2{,}495\left(1+\frac{R_a}{R_b}\right)\qquad f_z=\frac{1}{2\pi R_zC_z}\qquad f_{p,\text{opto}}=\frac{1}{2\pi R_{pu}C_p}$$

Como o pino VFB fica aterrado, o amplificador de erro interno fica saturado e fornece uma corrente I<sub>AE</sub> ao pino COMP. Para levar o COMP até a razão cíclica mínima, o fototransistor precisa absorver essa corrente mais a do *pull-up*. O LED, portanto, precisa receber corrente suficiente mesmo com o CTR mínimo (seção 4.10):

$$I_{LED}\geq\frac{(V_{REF}-V_{COMP})/R_{pu}+I_{AE}}{CTR_{\text{mín}}}$$

### 2.4 Transformador de alta frequência

O transformador do flyback é, na prática, um indutor acoplado: a energia de cada ciclo fica no entreferro. O roteiro da Aula 04C (slides 19 a 30) tem 14 passos, dos dados de entrada até o fator de ocupação da janela. Os principais são o produto de áreas, o entreferro, as espiras, as perdas no núcleo, a profundidade de penetração, as bitolas, as resistências e perdas no cobre e a elevação de temperatura:

$$A_eA_w=\frac{1{,}1\,P_o\cdot 10^4}{k_w\,k_p\,J\,f_s\,B_{\text{máx}}}\qquad l_g=\frac{2\,\mu_0\,W}{B_{\text{máx}}^2\,A_e}\qquad N_p=\frac{B_{\text{máx}}\,l_g}{\mu_0\,I_p}$$

$$L_p=\frac{\mu_0\,N_p^2\,A_e}{l_g}$$

$$\Delta=\frac{7{,}5}{\sqrt{f_s}}\ \text{(cm)},\ d_{\text{fio}}\leq 2\Delta\qquad S_{\text{fio}}=\frac{I_{\text{rms}}}{J}$$

$$\Delta T=(P_{\text{núcleo}}+P_{\text{cobre}})\,R_t,\ R_t=23\,(A_eA_w)^{-0{,}37}\qquad K_{\text{ocup}}=\frac{A_{w,\text{nec}}}{A_w}\leq 0{,}7$$

A profundidade de penetração vem do efeito pelicular, e as perdas no núcleo vêm da equação de Steinmetz (Aula 04A, slides 12 e 15).

Com entreferro, a densidade de fluxo é proporcional à corrente do primário, B = L<sub>p</sub>·I/(N<sub>p</sub>·A). Por isso acrescentamos ao roteiro uma verificação. No **maior pico que o circuito permite**, que é o limite de corrente do UC3845 com a tolerância do limiar e o atraso do comparador, B deve ficar abaixo da saturação do ferrite **quente** na **seção mínima** do núcleo (B<sub>sat</sub> ≈ 0,39 T a 100 °C no IP12R). Se o núcleo saturasse, a indutância cairia e a corrente subiria mais depressa do que o comparador consegue acompanhar. O modelo de simulação usa indutores lineares e não representa a saturação, por isso essa margem precisa ser garantida no cálculo.

### 2.5 Grampeamento da tensão no interruptor (snubber RCD)

A indutância de dispersão L<sub>lk</sub> não transfere energia ao secundário. No bloqueio, ela provoca uma sobretensão no dreno que, sem proteção, ultrapassaria a tensão do MOSFET (Aula 07, slides 36 a 38). O grampo RCD absorve essa energia em um capacitor mantido na tensão V<sub>c</sub> e a dissipa no resistor. O TVS é a alternativa (slide 39). Enquanto o diodo do grampo conduz, o primário continua entregando energia ao capacitor, daí o fator V<sub>c</sub>/(V<sub>c</sub> − V<sub>r</sub>) na potência. Quanto menor V<sub>c</sub>, menor a tensão no dreno e maior a perda:

$$E=\frac{1}{2}L_{lk}I_p^2\qquad P=E\,f_s\,\frac{V_c}{V_c-V_r}\qquad R=\frac{V_c^2}{P}\qquad C\geq\frac{1}{(\Delta V_c/V_c)\,R\,f_s}$$

### 2.6 Perdas e dissipação

As perdas nos semicondutores e o cálculo térmico seguem a Aula 02. No MOSFET, a perda de condução usa R<sub>DS(on)</sub> na temperatura de operação (slide 18). Em MCD o MOSFET entra em condução com corrente nula: na entrada em condução sobra só a descarga de C<sub>oss</sub>, e no bloqueio há a perda de sobreposição durante o tempo de descida t<sub>f</sub>. No diodo, a perda é a de condução, com o modelo V<sub>0</sub> + R<sub>d</sub> (slides 7 e 15):

$$P_{\text{cond}}=R_{DS(on)}(T_j)\,I_{\text{rms}}^2\qquad P_{\text{off}}=\frac{1}{2}V_{ds}\,I_p\,t_f\,f_s\qquad P_{\text{on}}=\frac{1}{2}C_{oss}V_{ds}^2f_s$$

$$P_{\text{diodo}}=V_0\,I_{\text{méd}}+R_d\,I_{\text{rms}}^2$$

$$T_j=T_a+P\,R_{\theta JA}\ \text{(sem dissipador)}\qquad R_{\theta SA}\leq\frac{T_j-T_a}{P}-R_{\theta JC}-R_{\theta CS}$$

O circuito térmico é o da Aula 02 (slide 27), e o cálculo do dissipador segue os slides 59 a 62. Adotamos T<sub>a</sub> = 40 °C (interior do gabinete, Aula 03, slide 4) e T<sub>j</sub> ≤ 125 °C. Como critério, **um componente dispensa dissipador só se T<sub>j</sub> sem ele ficar abaixo de 100 °C**. A folga cobre a incerteza de R<sub>θJA</sub>, que depende da placa e da ventilação. Na montagem, a aba metálica tem o potencial do dreno ou do catodo. Se o dissipador não puder ter esse potencial, entram mica e bucha isolante (slides 35 e 36).

### 2.7 Capacitores

O capacitor real tem resistência (RSE) e indutância em série. A RSE provoca ondulação de tensão e perdas, P<sub>RSE</sub> = RSE·I<sub>ef</sub>² (Aula 03, slide 27). A escolha segue os critérios do slide 49: capacitância mínima, tensão máxima, corrente eficaz, temperatura, perdas (RSE na frequência de trabalho), custo e volume. A vida útil do eletrolítico cai com a temperatura e com a corrente eficaz (slides 39 e 40). Para o banco de saída do flyback, com ΔV<sub>C</sub> a parcela capacitiva da ondulação:

$$C_{\text{mín}}=\frac{I_o\,(1-D_2)}{f_s\,\Delta V_C}\qquad RSE_{\text{máx}}=\frac{\Delta V_o-\Delta V_C}{I_{s,pk}}$$

$$I_{C,\text{rms}}\leq I_{\text{ripple}}\ \text{de catálogo (105 °C)}$$

Cada tecnologia tem seu uso (Aula 03, slide 46):

- **eletrolítico de alumínio**: armazena muita energia em pouco volume, mas tem RSE alta e vida limitada pela temperatura
- **filme de polipropileno**: suporta pulsos de corrente e tensão alta, com perdas muito baixas
- **filme de poliéster**: estável e barato em baixa tensão
- **segurança X2 e Y1**: ensaiados para falhar de modo seguro quando ligados à rede
- **cerâmico C0G**: estável com a tensão e a temperatura, mas só existe em valores pequenos
- **cerâmico X7R**: alta capacitância por volume, mas perde capacitância com a tensão e a temperatura.

### 2.8 Filtro de EMI

A comutação gera ruído conduzido em dois modos:

- **modo diferencial**, entre fase e neutro
- **modo comum**, entre os condutores e o terra, principalmente pela capacitância entre os enrolamentos do transformador.

O filtro de entrada é previsto na metodologia (Aula 03, slide 52) e no layout (Aula 08, slide 49). O choke de modo comum tem alta indutância para a corrente de modo comum, e só a sua dispersão age em modo diferencial. Os capacitores X2 fecham o filtro π diferencial, e o Y1 devolve a corrente de modo comum ao primário. Acima da frequência de corte, cada filtro LC atenua cerca de 40 dB por década:

$$f_{DM}=\frac{1}{2\pi\sqrt{L_{lk,\text{choke}}\,C_{X,eq}}},\ \ C_{X,eq}=\frac{C_{X1}C_{X2}}{C_{X1}+C_{X2}}\qquad f_{CM}=\frac{1}{2\pi\sqrt{L_{CM}\cdot 2C_Y}}$$

A corrente de fuga pelo capacitor Y, que limita o seu valor por segurança, é:

$$I_{\text{fuga}}=2\pi f\,C_Y\,V$$

### 2.9 Layout de placa de circuito impresso

A Aula 08 organiza o layout em três etapas:

1. **Planejamento** (slide 4): área, tecnologia (face simples, dupla ou multicamadas), inserção e solda.
2. **Disposição dos componentes por função** (slides 16 a 20): fluxo de potência linear da entrada para a saída, com os componentes quentes e os magnéticos afastados.
3. **Roteamento**:
   - trilhas comutadas curtas e sem ângulos de 90° (slides 23 e 24)
   - larguras e distâncias pela corrente e pela tensão, conforme a IPC-2221 (slides 24, 60 e 61)
   - terra de sinal separado do terra de potência, **com uma única ligação** e sem laços (slide 26)
   - *driver* junto ao transistor (slide 26)
   - desacoplamento de 100 nF junto ao CI e sinais de medida em par com a sua referência (slide 33)
   - seção de layout do datasheet do CI (slide 34)
   - pontos de medida no protótipo (slide 49).

Um plano de terra contínuo é recomendado quando há camadas para dedicá-lo (slide 25). Em face simples isso não existe, e a solução é o retorno em estrela (seção 6.4).

## 3. Materiais e métodos

### 3.1 Fluxo de projeto

O trabalho segue o roteiro da Aula 03 (slides 4, 5, 52 e 53):

- projetar no pior caso de tensão, carga e temperatura
- pré-escolher os semicondutores por tensão e corrente e depois verificar perdas e temperatura
- dimensionar magnéticos, capacitores, proteções e filtros
- validar por simulação antes de montar.

As etapas foram:

1. **Especificação** – requisitos e hipóteses (seção 1.2 e tabela 4).
2. **Cálculo** – dimensionamento estágio por estágio, com scripts Python que gravam os resultados em arquivos JSON (seção 4).
3. **Simulação** – LTspice em lote, com os valores do cálculo, nos pontos extremos e nos transitórios, e um esquemático com os modelos dos fabricantes (seção 5).
4. **Esquemático e PCI** – KiCad 10, com as regras de distância escritas no verificador de regras (DRC) (seção 6).
5. **Verificação por bloco** – cada circuito do esquemático conferido de novo, componente por componente, contra os datasheets e as notas de aplicação (seção 4.14 e apêndice A). Foi nessa etapa que se corrigiram R14, R19 e C8 da realimentação (seção 4.10).
6. **Lista de materiais e custo** (seção 7).
7. **Montagem e ensaio** – plano por blocos, com critérios de aceite (seção 8).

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
| Simulação em lote | LTspice (34 casos) | `03_Simulacao/gera_netlist.py`, `executa_b.py`, `analisa_*.py` | medidas, transitórios | [S] |
| Simulação com modelos dos fabricantes | LTspice, modelos ST, TI e Vishay | `03_Simulacao/ltspice_real/gera_asc_real.py`, `prints_ltspice.py` | esquemático e formas de onda | [S] |
| Esquemático e placa | Aula 08, IPC-2221B, IEC 62368-1 | KiCad 10, `04_KiCad/gera_sch.py`, `placement.py`, `router_1f.py`, `exporta_fab.py` | ERC, DRC, Gerbers, 3D | [CAD] |
| Lista de materiais | distribuidores (out./nov. 2026) | `05_BOM_Custo/bom.py` | `BOM.xlsx`, `custo.xlsx` | — |

### 3.3 Hipóteses de projeto

**Tabela 4 – Hipóteses de projeto.**

| Hipótese | Valor | Justificativa |
|---|---|---|
| Rendimento, η | 0,82 | conservador para 36 W com grampo RCD. O orçamento de perdas dá 81,7–82,8 % [C] e a simulação 82,0–84,6 % [S] |
| Razão cíclica máxima, D<sub>máx</sub> | 0,43 | abaixo dos 0,5 do UC3845, com folga para o atraso do comparador |
| Vale do *bulk* para o projeto, V<sub>b,mín</sub> | 94,6 V | hipótese conservadora. Com o capacitor escolhido o vale é 104,1 V [C] |
| Densidade de fluxo, B<sub>máx</sub> | 0,18 T | no limite de corrente B chega a 0,27–0,31 T na A<sub>e</sub> e 0,38 T na seção mínima, abaixo de B<sub>sat</sub> ≈ 0,39 T a 100 °C (seção 4.4) |
| Densidade de corrente J, fatores k<sub>w</sub> e k<sub>p</sub> | 450 A/cm² · 0,4 · 0,3 | valores da Aula 04C para flyback |
| Dispersão, L<sub>lk</sub> | 2 % de L<sub>p</sub> (verificação a 3 %) | enrolamento intercalado, a medir no transformador real |
| Grampo RCD | V<sub>c</sub> = 1,8·V<sub>r</sub> | compromisso perda × V<sub>ds</sub> (seção 4.6) |
| Temperaturas | T<sub>a</sub> = 40 °C<br>T<sub>j</sub> ≤ 125 °C<br>sem dissipador só se T<sub>j</sub> ≤ 100 °C | Aulas 02 e 03, com folga para a incerteza de R<sub>θJA</sub> |
| Frequência nas contas | f<sub>s</sub> = 65 kHz | valor de projeto. O oscilador montado dá 64,7 kHz (seção 4.9), diferença de 0,4 % |

### 3.4 Origem dos números e apresentação das contas

Cada valor traz uma etiqueta de origem: **[C]** cálculo (scripts de `02_Calculos`), **[S]** simulação LTspice (`03_Simulacao`), **[CAD]** verificação no KiCad (ERC/DRC) e **[M]** medição física. Valores de catálogo são indicados como "datasheet". Na seção 4, cada conta é apresentada como nas tarefas anteriores da disciplina: uma frase diz o que se calcula e o critério (com a aula de origem), e a equação traz a fórmula, a substituição numérica e o resultado com unidade. Os números das equações são os mesmos gravados pelos scripts nos arquivos JSON.

## 4. Projeto e dimensionamento

Os blocos foram projetados na ordem abaixo. A ordem segue o caminho da energia, da rede para a saída, porque cada bloco usa números que saem do anterior:

1. **Entrada (seções 4.1 a 4.3):** proteções, filtro de EMI, retificador e capacitor de *bulk*. Daqui saem a corrente eficaz da rede, que dimensiona fusível e choke, e o vale da tensão de *bulk*, que é a menor tensão com que o flyback trabalha.
2. **Estágio de potência (seções 4.4 a 4.8):** transformador, interruptor, grampo RCD, diodo de saída e filtro de saída. O transformador vem primeiro porque a relação de espiras e a indutância L<sub>p</sub> definem as tensões e correntes de todos os semicondutores e capacitores seguintes.
3. **Comando (seção 4.9):** UC3845, partida, enrolamento auxiliar, *driver* e limite de corrente, ajustados às correntes de pico já calculadas.
4. **Malha de controle (seção 4.10):** o compensador depende do estágio de potência e do filtro de saída, por isso vem depois deles.
5. **Dissipadores (seção 4.11):** só podem ser escolhidos quando todas as perdas são conhecidas.
6. **Verificação (seções 4.12 a 4.14):** revisão dos capacitores e diodos, das simplificações possíveis e de cada componente contra o seu datasheet.

Cada subseção segue o mesmo roteiro: função do bloco, critério (aula, datasheet ou norma), memória de cálculo, decisão com o componente escolhido e a margem obtida.

### 4.1 Entrada e proteções

**Função.** Proteger a fonte e a rede contra sobrecorrente, corrente de energização e surtos.

**Critério.** Aula 07, slides 14 a 19. O fusível é dimensionado no pior caso de corrente (90 V~, plena carga) e o NTC e o varistor no pior caso de tensão (264 V~).

::: calc
Memória de cálculo 1 – potência de entrada e proteções (`entrada.py`; Aula 07)

A potência de entrada usa o rendimento adotado nas hipóteses (tabela 4):

$$P_{in}=\frac{P_o}{\eta}=\frac{36}{0{,}82}=\mathbf{ 43,9 }\ \text{W}$$

A corrente da rede foi obtida por simulação numérica do retificador (`entrada.py`). O modelo usa carga de potência constante, o capacitor de *bulk* escolhido na seção 4.3 (C1 = 150 µF) e resistência série R<sub>s</sub> = 2 Ω (NTC quente, RSE e fiação). Em 90 V~ / 50 Hz a simulação dá:

- corrente de pico I<sub>pico</sub> = 2,66 A
- fator de potência FP ≈ 0,58
- THD ≈ 132 %
- condução de ≈ 42° por semiciclo.

Em 60 Hz o vale do *bulk* é mais alto, mas os pulsos de corrente ficam mais estreitos e a corrente eficaz sobe um pouco: 0,896 A, contra 0,887 A em 50 Hz. O pior caso para o fusível e o choke é, portanto, **90 V~ / 60 Hz**. Como conferência, a corrente eficaz sai da potência ativa tirada da rede e do fator de potência simulados nesse ponto. Essa potência (46,3 W) é maior que P<sub>in</sub> porque inclui a perda em R<sub>s</sub> e na ponte:

$$I_{in,\text{rms,máx}}=\frac{P_{in,\text{rede}}}{V_{ac}\,FP}=\frac{ 46,3 }{90\times 0,574 }\approx \mathbf{ 0,90 }\ \text{A}$$

O critério da aula para o fusível é uma faixa de 2 a 3 vezes a corrente eficaz máxima (Aula 07, slides 15–18):

$$I_{\text{fus}}=(2\ \text{a}\ 3)\,I_{in,\text{rms,máx}}=(2\ \text{a}\ 3)\times 0,896=1,79\ \text{a}\ 2,69\ \text{A}\ \Rightarrow\ \textbf{T 2 A, TR5, ≥ 300 V~}$$

A corrente de energização é calculada em 264 V~ com o NTC frio de 10 Ω (Aula 07, slide 19). Sem limitador ela seria V<sub>pk</sub>/R<sub>s</sub> = 187 A, acima do I<sub>FSM</sub> de 150 A da ponte. Com o NTC:

$$I_{\text{inrush}}=\frac{V_{pk,\text{máx}}}{R_{NTC}+R_s}=\frac{373,4}{10+2}=\mathbf{ 31 }\ \text{A}$$

O pulso dura cerca de uma constante de tempo, τ = (R<sub>NTC</sub> + R<sub>s</sub>)·C1 = 12 × 150 µF = 1,8 ms. A integral de Joule que ele impõe ao fusível é:

$$I^2t=\frac{I_{\text{inrush}}^2\,\tau}{2}=\frac{31^2\times 1{,}8\cdot 10^{-3}}{2}\approx\mathbf{0{,}87}\ \text{A}^2\text{s}$$

A energia absorvida pelo NTC na partida a frio é a energia final do capacitor de *bulk*. Ela define a classe de energia do termistor:

$$E_{NTC}=\frac{1}{2}C_b\,V_{pk,\text{máx}}^2=\frac{1}{2}\times 150\cdot 10^{-6}\times 373,4^2=\mathbf{ 10,5 }\ \text{J}$$

Com C1 +20 % são 12,5 J, e em 220 V~, 7,3 J.

O varistor deve ficar acima da tensão máxima de operação, 264 V~, para não conduzir em regime (Aula 07, slide 14): **MOV de 275 V~ (S14K275)**, com tensão de grampo de ≈ 710 V a 50 A (datasheet).
:::

**Decisão e margem.**

- **Fusível F1:** T 2 A, ou 2,2 vezes a corrente eficaz máxima, dentro da faixa de 2 a 3 vezes. É de ação lenta, para não abrir na energização. Usa-se o formato subminiatura TR5, que encaixa em soquete e pode ser trocado sem dessoldar.
- **Tensão do fusível:** a entrada vai até 264 V~, e um fusível de 250 V ficaria abaixo da tensão de trabalho. Por isso a **tensão nominal é ≥ 300 V~**: Littelfuse 383 (TR5, 38312000000). O soquete Littelfuse 560 é de 250 V. Para operar até 264 V~ o fusível é soldado direto nas ilhas (mesmo passo de 5,08 mm). Com o soquete, a entrada fica limitada a 250 V~ (seção 4.13).
- **I²t do fusível:** a Littelfuse recomenda que o pulso repetido fique em até 22 % do I²t de fusão para 10⁵ ligações. O fusível precisa então de I²t ≥ 0,87/0,22 = 4,0 A²s. O Littelfuse 383 tem 17,8 A²s.
- **NTC RT1:** **Vishay/Ametherm SL10 10003** (10 Ω ± 20 %, 3 A, 17 J). Ele cobre a partida a frio em 264 V~ com C1 +20 % (12,5 J, folga de 36 %). O SL10 10002, de 10 J, só serviria até ≈ 235 V~ com C1 +20 %. O NTC reduz a corrente de energização de 187 A para 31 A. Em regime ele aquece e a resistência cai a ≈ 1 Ω. Essa perda está no orçamento da seção 4.11.
- **Montagem do NTC:** o SL10 10003 tem passo de 7,8 mm e terminal de 0,8 mm. Por isso o RT1 usa um *footprint* próprio, com furo de 1,2 mm (apêndice A).

### 4.2 Filtro de EMI

**Função.** Reduzir o ruído de comutação que volta para a rede.

**Critério** (Aula 03, slide 52; Aula 08, slide 49):

- frequências de corte bem abaixo de 150 kHz, início da faixa da CISPR 32 para emissão conduzida
- choke dimensionado para a corrente eficaz de entrada no pior caso, 90 V~ / 60 Hz
- corrente de fuga do Y1 abaixo de 0,25 mA.

::: calc
Memória de cálculo 2 – filtro de entrada (`emi.py`)

O choke de modo comum tem L<sub>CM</sub> = 10 mH por enrolamento. A corrente nominal deve cobrir a corrente eficaz no pior caso, 0,896 A (seção 4.1) → **Schaffner RN214-1.2-02-10M (1,2 A a 40 °C)**.

Além de L<sub>CM</sub>, o choke tem uma indutância de dispersão: a parte do fluxo de cada enrolamento que não é compartilhada com o outro. Esse fluxo não se cancela com a corrente de ida e volta da rede, então age como um indutor em série em cada fio e filtra o ruído de modo diferencial junto com CX1 e CX2. O fabricante não informa esse valor. Adotou-se a estimativa de 2 % de L<sub>CM</sub>, típica de chokes de modo comum: L<sub>lk</sub> ≈ 200 µH. A atenuação de modo diferencial calculada abaixo depende dessa estimativa.

Em modo diferencial a dispersão forma um filtro π com CX1 = 220 nF e CX2 = 100 nF:

$$C_{X,eq}=\frac{C_{X1}\,C_{X2}}{C_{X1}+C_{X2}}=\frac{220\times 100}{220+100}=68,75\ \text{nF}$$

$$f_{DM}=\frac{1}{2\pi\sqrt{L_{lk}\,C_{X,eq}}}=\frac{1}{2\pi\sqrt{ 200\cdot 10^{-6}\times 68,75\cdot 10^{-9}}}=\mathbf{ 43 }\ \text{kHz}$$

Pelo modelo da figura 2, isso dá ≈ 58 dB em 195 kHz, a 3ª harmônica da comutação e a primeira dentro da faixa.

Em modo comum, L<sub>CM</sub> forma o filtro com o único capacitor Y1 (C<sub>Y</sub> = 2,2 nF), que devolve ao primário a corrente de modo comum do transformador:

$$f_{CM}=\frac{1}{2\pi\sqrt{L_{CM}\,C_Y}}=\frac{1}{2\pi\sqrt{10\cdot 10^{-3}\times 2{,}2\cdot 10^{-9}}}=\mathbf{ 34 }\ \text{kHz}$$

O modelo da figura 2 dá 26 dB em 150 kHz.

A corrente de fuga pelo Y1 em 250 V / 60 Hz deve ficar abaixo de 0,25 mA:

$$I_{\text{fuga}}=2\pi f\,C_Y\,V=2\pi\times 60\times 2{,}2\cdot 10^{-9}\times 250=\mathbf{ 0,21 }\ \text{mA}<0{,}25\ \text{mA}$$

Os resistores de descarga dos X2 (R1 + R2 = 2 × 470 kΩ) devem levar a tensão abaixo de 34 V em menos de 1 s depois de desligar a fonte da tomada:

$$t=R_d\,(C_{X1}+C_{X2})\ln\frac{V_{pk}}{34}=0{,}94\cdot 10^{6}\times 320\cdot 10^{-9}\times\ln\frac{373}{34}=\mathbf{0{,}72}\ \text{s}<1\ \text{s}$$
:::

![Figura 2 – Atenuação estimada do filtro de EMI nos modos diferencial e comum (emi.py) [C].](assets/emi_atenuacao.png)

**Componentes.**

- **CX1 e CX2:** capacitores de filme **classe X2**, exigidos entre fase e neutro porque se autorregeneram e falham em aberto.
- **CY1:** cerâmico **classe Y1** (isolação reforçada), o único tipo admitido através da barreira de isolação. Com tolerância de +10 % a fuga fica ≤ 0,24 mA em 264 V~. CY1 liga o *bulk* ao retorno do secundário junto ao T1, para que a corrente de modo comum do transformador volte pelo menor caminho.
- **Limite do cálculo:** a curva da figura 2 é ideal e usa a dispersão estimada do choke. A verificação com LISN fica para o protótipo.

### 4.3 Retificador e capacitor de bulk

**Função.** Converter a tensão da rede em tensão contínua para o flyback.

**Critério** (Aula 03, slide 49; Aula 06):

- vale da tensão de *bulk* em 90 V~ / 50 Hz (o pior caso para o vale, porque o semiciclo é mais longo) acima do vale de projeto do transformador, 94,6 V (seção 4.4), mesmo com o capacitor 20 % abaixo do nominal (tolerância do eletrolítico)
- tensão nominal com folga sobre o pico de 264 V~
- corrente eficaz dentro do catálogo.

::: calc
Memória de cálculo 3 – capacitor de bulk e ponte (`entrada.py`)

A estimativa da seção 2.1 supõe que o capacitor sustenta a carga durante todo o semiciclo de 50 Hz. Para o vale de 104,1 V:

$$C_b=\frac{P_{in}}{f_{\text{rede}}\left(V_{pk}^2-V_{b,\text{mín}}^2\right)}=\frac{ 43,9 }{50\times\left(124,0^2-104,1^2\right)}=193\ \mu\text{F}$$

Como a ponte conduz durante ≈ 42° de cada semiciclo, a estimativa é conservadora. O valor final foi escolhido pela simulação numérica do retificador com carga de potência constante (P<sub>in</sub> = 43,9 W), para os valores comerciais da tabela 5. Resultado: **C1 = 150 µF / 400 V, 105 °C**, com:

- V<sub>b,mín</sub> = **104,1 V** e ondulação de 19,9 V em 90 V~ / 50 Hz
- I<sub>C,rms</sub> = 0,80 A
- pico em 264 V~ de V<sub>b,máx</sub> = 369,6 V, 92 % dos 400 V nominais.

A ponte deve bloquear o pico da rede com margem de 50 % (Aula 03):

$$V_{RRM}\geq 1{,}5\,V_{pk,\text{máx}}=1{,}5\times 373,4=560\ \text{V}\ \Rightarrow\ \textbf{GBU4J (4 A / 600 V)}$$

Por diodo, I<sub>méd</sub> = 0,192 A, I<sub>rms</sub> = 0,63 A e I<sub>pico</sub> = 2,66 A. O surto de energização pede I<sub>FSM</sub> ≥ 100 A, e o GBU4J tem 150 A.
:::

**Tabela 5 – Escolha do capacitor de bulk (90 V~, 50 Hz, plena carga) [C].**

| C | C/P<sub>o</sub> | V<sub>bulk,mín</sub> (V) | Ondulação (V) | I<sub>C,rms</sub> (A) | FP | THD (%) | Vale ≥ 94,6 V com −20 %? |
|---|---|---|---|---|---|---|---|
| 68 µF | 1,89 µF/W | 80,9 | 43,6 | 0,72 | 0,61 | 104 | não |
| 82 µF | 2,28 µF/W | 88,2 | 36,2 | 0,74 | 0,60 | 112 | não |
| 100 µF | 2,78 µF/W | 94,6 | 29,8 | 0,76 | 0,60 | 119 | só nominal |
| 120 µF | 3,33 µF/W | 99,4 | 24,9 | 0,78 | 0,59 | 126 | limite |
| **150 µF** | 4,17 µF/W | **104,1** | 19,9 | 0,80 | 0,58 | 132 | **sim** (≈ 100 V com −20 %, caso simulado) |

![Figura 3 – Estágio de entrada: tensão de bulk e corrente da rede em 90 V~ / 50 Hz e 220 V~ / 60 Hz (entrada.py) [C].](assets/entrada_formas_de_onda.png)

**Decisão e tecnologia.** O capacitor de 150 µF é o menor valor comercial que, com a tolerância de −20 %, mantém o vale acima dos 94,6 V usados no projeto do transformador. Com −20 % ele vale 120 µF: o vale fica em 99,4 V no cálculo (tabela 5) e em 99,5 V na simulação [S] (seção 5.6). O de 120 µF, com −20 %, cairia para ≈ 96 µF, entre as linhas de 82 e 100 µF da tabela 5, abaixo do vale de projeto. Só o eletrolítico de alumínio fornece essa energia de sustentação em volume razoável. Escolheu-se a série de 105 °C porque a vida útil do eletrolítico cresce quanto mais abaixo da temperatura nominal ele opera (Aula 03, slides 39–41).

### 4.4 Transformador

O transformador é dimensionado em duas partes, ambas pelo roteiro da Aula 04C:

- **projeto elétrico:** relação de espiras e indutância (seção 4.4.1)
- **projeto físico:** núcleo, espiras, fios, perdas e isolação (seção 4.4.2).

#### 4.4.1 Projeto elétrico: relação de espiras e indutância

**Critério.** Operar em MCD no pior caso (vale de 90 V~, plena carga) com D ≤ D<sub>máx</sub> = 0,43. A tensão no dreno, somando a tensão refletida e o grampo, deve ficar dentro da classe de 650 V.

::: calc
Memória de cálculo 4 – projeto elétrico (`flyback.py`; Aula 04C, slides 19–23)

O vale de projeto é 94,6 V, valor conservador (seção 3.3). A tensão refletida que leva o conversor a D<sub>máx</sub> = 0,43 nesse vale sai do balanço volt-segundo do primário:

$$V_r=\frac{D_{\text{máx}}}{1-D_{\text{máx}}}\,V_{b,\text{mín}}=\frac{0{,}43}{0{,}57}\times 94,6=71,4\ \text{V}$$

A relação de espiras leva essa tensão à saída somada à queda do diodo (V<sub>F</sub> ≈ 0,7 V):

$$n=\frac{V_r}{V_o+V_F}=\frac{ 71,4 }{12{,}0+0{,}7}=5,62\ \Rightarrow\ \text{adotado } n=\mathbf{ 6,00 }\ (30:5)$$

O valor sobe para 6 porque o número de espiras tem de ser inteiro (seção 4.4.2). A corrente de pico do primário no pior caso vem da energia por ciclo:

$$I_p=\frac{2\,P_o}{\eta\,V_{b,\text{mín}}\,D_{\text{máx}}}=\frac{2\times 36}{0{,}82\times 94,6\times 0{,}43}=2,159\ \text{A}$$

$$L_p=\frac{V_{b,\text{mín}}\,D_{\text{máx}}}{I_p\,f_s}=\frac{ 94,6\times 0{,}43}{ 2,159\times 65\,000}=289,9\ \mu\text{H}$$

$$W=\frac{P_o}{\eta\,f_s}=\frac{36}{0{,}82\times 65\,000}=675\ \mu\text{J}$$

Adotou-se L<sub>p</sub> = **299,4 µH**. Em MCD a corrente de pico não depende da tensão de entrada, só da potência:

$$I_p=\sqrt{\frac{2\,P_{in}}{L_p\,f_s}}=\sqrt{\frac{2\times 43,9}{ 299,4\cdot 10^{-6}\times 65\,000}}=\mathbf{ 2,124 }\ \text{A}$$

Com o capacitor escolhido, o vale em 90 V~ é 104,1 V. A razão cíclica nesse ponto confirma a MCD com folga para D<sub>máx</sub>:

$$D=\frac{L_p\,I_p\,f_s}{V_{b,\text{mín}}}=\frac{ 299,4\cdot 10^{-6}\times 2,12\times 65\,000}{ 104,1 }=\mathbf{ 0,397}$$

No outro extremo, 264 V~ com 10 % de carga, o tempo de condução mínimo é 555 ns, acima dos 350 ns que o UC3845 resolve.

Com n = 6,00, a tensão refletida e os esforços nos semicondutores ficam:

$$V_r=n\,(V_o+V_F)=6,00\times 12{,}7=76,2\ \text{V}$$

$$V_{ds,\text{máx}}=V_{b,\text{máx}}+1{,}8\,V_r=369,6+137=\mathbf{ 507 }\ \text{V}\ (78\ \%\ \text{de 650 V})$$

$$V_{D,\text{rev}}=V_o+\frac{V_{b,\text{máx}}}{n}=12+\frac{ 369,6 }{ 6,00 }=\mathbf{ 74 }\ \text{V}\qquad I_{s,pk}=n\,I_p=6,00\times 2,12=\mathbf{ 12,7 }\ \text{A}$$

A tensão reversa no diodo não inclui a oscilação da dispersão (seção 4.7). As correntes eficazes no pior caso são I<sub>s,rms</sub> = 5,42 A no secundário e I<sub>C,rms</sub> = 4,51 A no banco de saída (tabela 6).
:::

**Tabela 6 – Esforços calculados por ponto de operação (correntes no vale de V<sub>bulk</sub>, tensões no pico) [C].**

| V<sub>ac</sub> | carga | D | I<sub>p</sub> (A) | I<sub>p,rms</sub> (A) | I<sub>s,pk</sub> (A) | I<sub>s,rms</sub> (A) | I<sub>c,rms</sub> (A) | V<sub>ds</sub> grampo (V) | V<sub>d,rev</sub> (V) |
|---|---|---|---|---|---|---|---|---|---|
| 90 | 100 % | 0,397 | 2,12 | 0,773 | 12,7 | 5,42 | 4,51 | 261 | 33 |
| 127 | 100 % | 0,255 | 2,12 | 0,620 | 12,7 | 5,42 | 4,51 | 313 | 41 |
| 220 | 100 % | 0,138 | 2,12 | 0,456 | 12,7 | 5,42 | 4,51 | 445 | 63 |
| 264 | 10 % | 0,036 | 0,67 | 0,074 | 4,0 | 0,96 | 0,92 | 507 | 74 |
| 264 | 100 % | 0,114 | 2,12 | 0,414 | 12,7 | 5,42 | 4,51 | 507 | 74 |

![Figura 4 – Formas de onda calculadas em 90 e 264 V~, plena carga: corrente do primário, do secundário e tensão no dreno (flyback.py) [C].](assets/flyback_formas_de_onda.png)

#### 4.4.2 Projeto físico

**Componente.** Núcleo **E de ferrite** Thornton NEE-30/15/14 (E-30/15/14), material IP12R, com entreferro e carretel horizontal de 12 pinos. O ferrite tem perdas baixas em 65 kHz, e o entreferro guarda a energia de cada ciclo (Aula 04C).

**Critério.** Os passos da aula, mais a verificação de saturação no limite de corrente na seção mínima do núcleo. É essa verificação que decide N<sub>p</sub>.

::: calc
Memória de cálculo 5 – transformador E-30/15/14, 30/5/7 espiras (`transformador.py`, `uc3845.py`; Aula 04C, slides 21–30)

O produto de áreas mínimo (passo 2 da aula) usa k<sub>w</sub> = 0,4, k<sub>p</sub> = 0,3, J = 450 A/cm² e B<sub>máx</sub> = 0,18 T:

$$A_eA_w\geq\frac{1{,}1\,P_o\cdot 10^4}{k_w\,k_p\,J\,f_s\,B_{\text{máx}}}=\frac{1{,}1\times 36\times 10^4}{0{,}4\times 0{,}3\times 450\times 65\,000\times 0,18}=\mathbf{ 0,627 }\ \text{cm⁴}$$

O E-30/15/14 tem A<sub>e</sub> = 1,22 cm², A<sub>w</sub> = 0,85 cm² e A<sub>e</sub>A<sub>w</sub> = 1,04 cm⁴. Os dados são do catálogo Thornton NEE-30/15/14: A<sub>e</sub> = 122 mm², l<sub>e</sub> = 67 mm, V<sub>e</sub> = 8,17 cm³. A seção mínima não é publicada. Ela foi estimada pela perna central, 6,7 × 14,6 mm ≈ 98 mm².

O entreferro e as espiras saem do roteiro da aula (passos 4 e 5):

$$l_g=\frac{2\,\mu_0\,W}{B_{\text{máx}}^2\,A_e}=\frac{2\times 4\pi\cdot 10^{-7}\times 675\cdot 10^{-6}}{ 0,18^2\times 1,22\cdot 10^{-4}}=0,429\ \text{mm}$$

$$N_p=\frac{B_{\text{máx}}\,l_g}{\mu_0\,I_p}=\frac{ 0,18\times 0,429\cdot 10^{-3}}{4\pi\cdot 10^{-7}\times 2,159}=28,5\ \Rightarrow\ 29$$

A verificação de saturação acrescentada ao roteiro (seção 2.4) usa o maior pico permitido pelo limite de corrente, I<sub>lim,máx</sub> = 3,73 A (seção 4.9). Nesse pico, B deve ficar abaixo de 0,39 T na seção mínima:

$$N_p\geq\frac{L_p\,I_{\text{lim,máx}}}{B_{\text{sat}}\,A_{\text{mín}}}=\frac{ 299,4\cdot 10^{-6}\times 3,73}{ 0,39\times 98\cdot 10^{-6}}=29,3\ \Rightarrow\ N_p=\mathbf{ 30 }$$

O secundário sai da relação de espiras calculada. O auxiliar sai da tensão desejada para o VCC, V<sub>aux</sub> ≈ 16 V, mais a queda do diodo:

$$N_s=\frac{N_p}{n}=\frac{ 30 }{ 5,62 }=5,34\Rightarrow\mathbf{ 5}\ (n=6,00)$$

$$N_{aux}=N_s\,\frac{V_{aux}+V_D}{V_o+V_F}=5\times\frac{16+0{,}9}{12{,}7}=6,65\Rightarrow\mathbf{ 7}$$

Com N<sub>p</sub> inteiro, o entreferro é recalculado para manter L<sub>p</sub>. A densidade de fluxo nominal e no limite de corrente ficam:

$$l_g=\frac{\mu_0\,N_p^2\,A_e}{L_p}=\frac{4\pi\cdot 10^{-7}\times 30^2\times 1,22\cdot 10^{-4}}{ 299,4\cdot 10^{-6}}=\mathbf{ 0,46 }\ \text{mm}$$

$$B=\frac{L_p\,I_p}{N_p\,A_e}=\frac{ 299,4\cdot 10^{-6}\times 2,124}{ 30\times 1,22\cdot 10^{-4}}=\mathbf{ 0,17 }\ \text{T}$$

$$B_{\text{lim}}=\frac{L_p\,I_{\text{lim,máx}}}{N_p\,A_{\text{mín}}}=\frac{ 299,4\cdot 10^{-6}\times 3,73}{ 30\times 98\cdot 10^{-6}}=\mathbf{ 0,38 }\ \text{T}<B_{\text{sat}}=0,39\ \text{T}$$

Na A<sub>e</sub>, o limite de corrente dá 0,27 T no valor típico com o atraso de propagação (3,25 A) e 0,31 T no máximo (3,73 A). O entreferro é feito com espaçador de 0,23 mm entre as metades (A<sub>L</sub> = 333 nH). O ajuste final é feito pela medida de L<sub>p</sub>.

Os fios são limitados pelo efeito pelicular (passo 7):

$$\Delta=\frac{7{,}5}{\sqrt{f_s}}=\frac{7{,}5}{\sqrt{65\,000}}=0,0294\ \text{cm}\quad\Rightarrow\quad d_{\text{fio}}\leq 2\Delta=0,0588\ \text{cm}\ \ (\leq 23\ \text{AWG})$$

$$S_p=\frac{I_{p,\text{rms}}}{J}=\frac{ 0,811 }{450}=1,80\cdot 10^{-3}\ \text{cm}^2\Rightarrow\mathbf{ 1 }\times\mathbf{ 23 }\ \text{AWG}$$

$$S_s=\frac{I_{s,\text{rms}}}{J}=\frac{ 5,42 }{450}=12,04\cdot 10^{-3}\ \text{cm}^2\Rightarrow\mathbf{ 5 }\times\mathbf{ 23 }\ \text{AWG}$$

O 23 AWG tem 2,58·10⁻³ cm² de cobre, então o secundário pede 4,66 fios → 5. O auxiliar usa 1 × 28 AWG.

A 100 °C, R<sub>p</sub> = 179 mΩ e R<sub>s</sub> = 6,0 mΩ. As perdas são P<sub>núcleo</sub> = 0,53 W e P<sub>cobre</sub> = 0,29 W. A elevação de temperatura (passos 12 e 13) e a ocupação da janela (passo 14) ficam:

$$\Delta T=(P_{\text{núcleo}}+P_{\text{cobre}})\cdot 23\,(A_eA_w)^{-0{,}37}=(0,53+0,29)\times 22,7=\mathbf{ 18,6 }\ \text{°C}\leq 40\ {}^\circ\text{C}$$

$$K_{\text{ocup}}=\frac{A_{w,\text{nec}}}{A_w}=\frac{ 0,264 }{ 0,85 }=\mathbf{ 0,31}\leq 0{,}7$$

A dispersão estimada (3 % de L<sub>p</sub>) é de 9,0 µH. Ela é a entrada do grampo da seção 4.6.

A isolação dentro do T1 segue a IEC 62368-1 para isolação reforçada (Aula 04C, slides 37–38), com construção como na nota de aplicação AN-18 da Power Integrations:

- **3 camadas de fita de poliéster** entre primário e secundário
- **fita de margem de 3 mm** nas bordas do carretel (alternativa: fio triplamente isolado no secundário)
- ordem dos enrolamentos em sanduíche, que reduz L<sub>lk</sub>: metade do primário junto ao carretel, auxiliar, secundário e a outra metade do primário.
:::

**Tabela 7 – Núcleos E de ferrite Thornton (IP12R) candidatos, L<sub>p</sub> = 299,4 µH, B = 0,18 T e N<sub>p</sub> mínimo para B &lt; 0,39 T na seção mínima no limite de corrente [C].**

| Núcleo | A<sub>e</sub>A<sub>w</sub> (cm⁴) | l<sub>g</sub> (mm) | N<sub>p</sub>/N<sub>s</sub>/N<sub>aux</sub> | L<sub>p</sub> (µH) | P núcleo (W) | P cobre (W) | ΔT (°C) | K<sub>ocup</sub> | Atende |
|---|---|---|---|---|---|---|---|---|---|
| E-30/7 | 0,48 | 0,88 | 59/10/13 | 299 | 0,28 | 0,48 | 23,0 | 0,65 | sim |
| **E-30/14** | 1,04 | 0,46 | 30/5/7 | 299 | 0,53 | 0,29 | 18,6 | 0,31 | sim |
| E-42/15 | 2,84 | 0,30 | 20/3/4 | 299 | 1,13 | 0,25 | 21,6 | 0,11 | sim |

**Decisão.** Adota-se o **E-30/15/14 (30/5/7 espiras)**, núcleo disponível no laboratório.

- Ele tem A<sub>e</sub>A<sub>w</sub> 1,7 vez o mínimo, ocupação de 0,31 e ΔT = 18,6 °C. Na seção mínima, B fica em 0,38 T no limite de corrente.
- O E-30/15/7, de mesma largura e metade da área, tem A<sub>e</sub>A<sub>w</sub> = 0,48 cm⁴, abaixo do mínimo de 0,627 cm⁴. Ele só atenderia ao critério de saturação com 59 espiras e ocupação de 0,65 (tabela 7).
- O E-42/15 também atende, mas é superdimensionado para 36 W (A<sub>e</sub>A<sub>w</sub> 4,5 vezes o necessário). A relação de espiras 20:3 sobe o V<sub>ds</sub>, e o núcleo e a área de placa são maiores.
- A folga de saturação na seção mínima é pequena (2 %) e depende de uma A<sub>mín</sub> estimada. Por isso o transformador é ensaiado a quente antes da montagem (figura 6 e seção 8).

A ficha de fabricação (pinagem, ordem das camadas e ensaios de L<sub>p</sub>, L<sub>lk</sub>, relação e fase) está no guia de montagem.

![Figura 5 – Núcleos candidatos e sensibilidade das perdas à densidade de fluxo (transformador.py) [C].](assets/trafo_nucleos.png)

![Figura 6 – Densidade de fluxo no núcleo calculada a partir das correntes simuladas: em regime (seção A<sub>e</sub>) e na partida em 264 V~, nos ciclos no limite de corrente, pela A<sub>e</sub> e pela seção mínima A<sub>mín</sub> ≈ 98 mm² (verifica_b1.py).](assets/fig_B_nucleo.png)

### 4.5 Interruptor e perdas

**Função.** Chavear o primário.

**Critério.** Em duas etapas:

1. pré-escolha por tensão de bloqueio com margem (≤ 80 % da nominal) e por corrente de pico e eficaz no pior caso (Aula 03, slide 6)
2. perdas e temperatura (Aula 02, slides 18 e 59–62), com contraprova no Power Stage Designer 5.

::: calc
Memória de cálculo 6 – MOSFET STF13N65M2 (`semicondutores.py`; Aulas 02 e 03)

Pré-escolha:

- V<sub>ds,máx</sub> = 507 V pede a classe de 650 V (78 % ≤ 80 %)
- I<sub>p</sub> = 2,12 A e I<sub>p,rms</sub> = 0,773 A pedem I<sub>D</sub> ≥ 4 A
- encapsulamento TO-220FP (isolado).

A perda de condução usa R<sub>DS(on)</sub> a 125 °C (860 mΩ, 2 × o valor a 25 °C, datasheet) e a corrente eficaz em 264 V~ (Aula 02, slide 18):

$$P_{\text{cond}}=R_{DS(on),125}\,I_{p,\text{rms}}^2=0{,}86\times 0,414^2=\mathbf{ 0,15 }\ \text{W}\quad(\text{em 90 V}\!\sim:\ 0,51\ \text{W})$$

No bloqueio, o tempo de queda efetivo é limitado pela carga Q<sub>gd</sub> e pela corrente de descarga do *gate*: t<sub>f,ef</sub> = Q<sub>gd</sub>/I<sub>g,off</sub> = 24 ns. A tensão é a do grampo:

$$P_{\text{off}}=\frac{1}{2}V_{ds}\,I_p\,t_{f}\,f_s=\frac{1}{2}\times 504\times 2,124\times 24\cdot 10^{-9}\times 65\,000=\mathbf{ 0,85 }\ \text{W}$$

Em MCD a entrada em condução ocorre com corrente nula. Restam duas parcelas pequenas:

- descarga de C<sub>oss</sub>: P<sub>on</sub> = 0,12 W
- carga do *gate*: P<sub>gate</sub> = Q<sub>g</sub>·V<sub>g</sub>·f<sub>s</sub> = 0,014 W.

A perda total em 264 V~ e a temperatura sem dissipador (R<sub>θJA</sub> = 62,5 °C/W) são:

$$P_{\text{total}}=0,15+0,85+0,12+0,014=\mathbf{ 1,14 }\ \text{W}$$

$$T_j=T_a+P\,R_{\theta JA}=40+1,14\times 62{,}5=\mathbf{ 111 }\ \text{°C}$$

T<sub>j</sub> fica abaixo dos 150 °C do datasheet, mas acima do critério de 100 °C para dispensar dissipador (seção 3.3): dissipador **recomendado** (seção 4.11). Em 90 V~ a perda é 0,98 W.
:::

**Tabela 8 – MOSFETs candidatos (650 V) [C].**

| MOSFET | R<sub>DS(on)</sub> 25 °C (mΩ) | P<sub>tot</sub> 90 V (W) | P<sub>tot</sub> 264 V (W) | R<sub>θJC</sub> (°C/W) | isolado | T<sub>j</sub> com FK 224 (°C) |
|---|---|---|---|---|---|---|
| IPA65R400CE (Infineon CoolMOS CE, TO-220FP) | 400 | 1,08 | 1,37 | 4,00 | sim | 71 |
| STP13N65M2 (ST MDmesh M2, TO-220) | 430 | 0,98 | 1,14 | 1,14 | não | 62 |
| **STF13N65M2** (ST MDmesh M2, TO-220FP isolado) | 430 | 0,98 | 1,14 | 5,00 | sim | 67 |
| FCPF190N65S3 (onsemi SuperFET III, TO-220F) | 190 | 0,80 | 1,38 | 3,50 | sim | 71 |

**Decisão.** Adota-se o **STF13N65M2** (650 V, MDmesh M2). Entre os candidatos isolados da tabela 8, ele tem a menor perda no ponto de maior perda (264 V~). O STP13N65M2 tem a mesma perda, mas vem em TO-220 com aba metálica. O TO-220FP tem corpo isolado e dispensa mica entre a aba e o dissipador. A perda é dominada pela comutação em 264 V~ e pela condução em 90 V~.

### 4.6 Grampo RCD

**Função.** Absorver a energia da dispersão no bloqueio e limitar a tensão no dreno.

**Critério** (Aula 07, slides 36–39):

- V<sub>ds</sub> ≤ 520 V (80 % de 650 V) em 264 V~
- resistores dimensionados para a potência no **limite de corrente**, porque a energia de dispersão cresce com o quadrado da corrente de pico.

::: calc
Memória de cálculo 7 – snubber RCD (`snubber.py`; Aula 07)

A tensão de grampo é fixada em 1,8 vez a tensão refletida (compromisso da figura 7). A dispersão de projeto é 2 % de L<sub>p</sub>, L<sub>lk</sub> = 6,0 µH:

$$V_c=1{,}8\,V_r=1{,}8\times 76,2=137,2\ \text{V}\qquad E=\frac{1}{2}L_{lk}\,I_p^2=\frac{1}{2}\times 6,0\cdot 10^{-6}\times 2,12^2=13,5\ \mu\text{J}$$

$$P=E\,f_s\,\frac{V_c}{V_c-V_r}=13,5\cdot 10^{-6}\times 65\,000\times\frac{ 137,2 }{ 137,2-76,2 }=\mathbf{ 1,98 }\ \text{W}$$

$$R=\frac{V_c^2}{P}=\frac{ 137,2^2}{ 1,98 }=\mathbf{ 9,5 }\ \text{kΩ}$$

Adota-se **R5 ∥ R6 = 2 × 18 kΩ = 9 kΩ**. O capacitor mantém a ondulação de V<sub>c</sub> em 10 %:

$$C\geq\frac{1}{0{,}1\,R\,f_s}=\frac{1}{0{,}1\times 9,5\cdot 10^{3}\times 65\,000}=16,2\ \text{nF}\ \Rightarrow\ C_2=\mathbf{22}\ \text{nF / 630 V}$$

Com R = 9 kΩ, a tensão de grampo real sai do equilíbrio V<sub>c</sub>(V<sub>c</sub> − V<sub>r</sub>) = E·f<sub>s</sub>·R. Ela fica em V<sub>c</sub> = 135 V com L<sub>lk</sub> = 2 % e 153 V com 3 %. A potência em regime e a tensão no dreno ficam:

$$P=\frac{V_c^2}{R}=\frac{ 135^2}{9000}=\mathbf{ 2,02 }\ \text{W}\ (\text{3 \%: } 2,62\ \text{W})$$

$$V_{ds}=V_{b,\text{máx}}+V_c=369,6+153=\mathbf{ 523 }\ \text{V}\ (L_{lk}=3\ \%)$$

No limite de corrente (I<sub>p</sub> até 3,73 A, L<sub>lk</sub> = 3 %) a potência sobe com I<sub>p</sub>² para **P<sub>lim</sub> = 6,0 W**, ou 3,0 W em cada resistor. Isso é a potência nominal do PR03 (3 W), sem folga. A condição foi aceita porque só dura até o *hiccup* atuar (seção 4.9). Por isso os resistores são de **3 W (PR03)**. Em regime cada um dissipa 1,0 W.

O diodo é o **UF4007** (1 A, 1000 V, t<sub>rr</sub> 75 ns, datasheet). Ele conduz ≈ 209 ns por ciclo.
:::

**Tabela 9 – Compromisso do grampo com a dispersão [C].**

| L<sub>lk</sub> | E/ciclo (µJ) | P (W) | R (kΩ) | C mín (nF) | t grampo (ns) | V<sub>ds</sub> máx (V) |
|---|---|---|---|---|---|---|
| 1% (3,0 µH) | 6,8 | 0,99 | 19,0 | 8,1 | 104 | 507 |
| 2% (6,0 µH) | 13,5 | 1,98 | 9,5 | 16,2 | 209 | 507 |
| 3% (9,0 µH) | 20,3 | 2,96 | 6,3 | 24,2 | 313 | 507 |

<div class="fig2">

![Figura 7 – Compromisso entre potência dissipada e tensão de grampo (snubber.py) [C].](assets/snubber_compromisso.png)

![Figura 8 – Dreno sem o grampo RCD em 264 V~ (gráfico nosso a partir da simulação): a dispersão levaria V<sub>ds</sub> a 856 V, acima da classe do MOSFET.](assets/sem_snubber_264V_comut.png)

</div>

**Decisão e tecnologia.**

- **Tensão de grampo:** V<sub>c</sub> = 1,8·V<sub>r</sub> mantém o dreno abaixo de 520 V com perda de cerca de 2 W, a segunda maior parcela do orçamento.
- **Sensibilidade à dispersão:** com 3 % de dispersão o cálculo dá 523 V, 0,6 % acima do critério. A simulação, que inclui a recuperação de D2 e a capacitância do dreno, dá 498 V (seção 5.6). A dispersão real é medida no T1 antes da montagem.
- **Necessidade do grampo:** sem ele a dispersão levaria o dreno a 856 V (figura 8). Isso confirma a necessidade do *snubber* pedido no enunciado.
- **Alternativa descartada:** o TVS P6KE180A levaria o dreno a ≈ 616 V e não foi adotado.
- **Capacitor C2:** **filme de polipropileno**. Ele recebe a corrente de pico do primário a cada bloqueio, e o PP suporta esse dV/dt com perdas muito baixas.

### 4.7 Secundário e diodo de saída

**Função.** Retificar a corrente do secundário.

**Critério** (Aula 03; Aula 02, slides 7 e 15):

- tensão reversa simulada ≤ 80 % de V<sub>RRM</sub>
- corrente de pico e média
- perdas e temperatura.

::: calc
Memória de cálculo 8 – diodo de saída e amortecimento (`semicondutores.py`, `snubber.py`)

A tensão reversa calculada é 74 V. A simulação, porém, mostra 85–86 V de pico em 264 V~ [S] (89 V com L<sub>lk</sub> = 3 %). A diferença vem da oscilação da dispersão com a capacitância do diodo. Com 100 V o diodo trabalharia a 86 % da nominal, acima dos 80 %. Escolhe-se a **classe de 150 V** (57 %).

O diodo é o **STPS20150CT** (2 × 10 A, anodos em paralelo), com V<sub>0</sub> = 0,62 V e R<sub>d</sub> = 6,0 mΩ do datasheet. Com I<sub>s,pk</sub> = 12,7 A, I<sub>méd</sub> = 3 A e I<sub>rms</sub> = 5,42 A, a perda de condução é:

$$P_D=V_0\,I_{\text{méd}}+R_d\,I_{\text{rms}}^2=0,62\times 3+6,0\cdot 10^{-3}\times 5,42^2=\mathbf{ 2,04 }\ \text{W}$$

$$T_j=T_a+P_D\,R_{\theta JA}=40+2,04\times 62\approx\mathbf{ 166 }\ \text{°C}\quad(T_{j,\text{máx}}=175\ {}^\circ\text{C})\ \Rightarrow\ \text{dissipador obrigatório}$$

O RC de amortecimento é dimensionado para a ressonância da dispersão refletida ao secundário com a capacitância do diodo (C<sub>j</sub> ≈ 2 × 400 pF):

$$L_{lk,s}=\frac{0{,}02\,L_p}{n^2}=166\ \text{nH}\qquad f_{\text{osc}}=\frac{1}{2\pi\sqrt{L_{lk,s}\,C_j}}=13,8\ \text{MHz}$$

$$R=\sqrt{\frac{L_{lk,s}}{C_j}}=14,4\ \Omega\ \Rightarrow\ R_{15}=\mathbf{ 15 }\ \Omega$$

O capacitor fica em C ≈ 3·C<sub>j</sub> → **C9 = 2,2 nF / 250 V, filme PP**. A potência no resistor vem da energia do capacitor, carregado e descarregado a cada ciclo:

$$P_{RC}\approx C\,V_{D,\text{rev}}^2\,f_s=2,2\cdot 10^{-9}\times 74^2\times 65\,000\approx\mathbf{ 0,77 }\ \text{W}$$

Um resistor de ½ W ficaria acima da potência nominal. Adota-se **R15 de 2 W**.
:::

**Decisão e tecnologia.**

- **Tipo de diodo:** o Schottky tem queda direta baixa e não tem recuperação reversa. Mesmo assim, o diodo é a maior perda da fonte, porque conduz a corrente de saída inteira.
- **Classe de tensão:** a classe de 150 V foi escolhida pela tensão simulada, e não pela calculada, porque a oscilação da dispersão acrescenta cerca de 12 V ao valor ideal.
- **Capacitor C9:** filme PP, pelos pulsos de alta frequência. Os 250 V dão folga sobre os 86 V simulados.

### 4.8 Filtro de saída

**Função.** Entregar 12 V com ondulação ≤ 120 mV.

**Critério.** Os critérios da Aula 03 (slide 49): capacitância mínima, RSE, corrente eficaz, tensão, temperatura e custo.

::: calc
Memória de cálculo 9 – banco de saída e pós-filtro (`saida.py`; Aula 03)

Em plena carga o diodo conduz D<sub>2</sub> = 0,542 do período. Em MCD esse valor só depende da carga, e não da tensão de entrada. No resto do período o banco sozinho fornece I<sub>o</sub>. Com ΔV<sub>C</sub> = 50 mV de parcela capacitiva:

$$C_{\text{mín}}=\frac{I_o\,(1-D_2)}{f_s\,\Delta V_C}=\frac{3\times(1-0,542)}{65\,000\times 0{,}05}=\mathbf{ 422 }\ \text{µF}$$

O restante da meta de 120 mV fica para a RSE, percorrida pelo pico da corrente do secundário:

$$RSE_{\text{máx}}=\frac{\Delta V_o-\Delta V_C}{I_{s,pk}}=\frac{0{,}12-0{,}05}{ 12,7 }=\mathbf{ 5,5 }\ \text{mΩ}$$

Esse valor é impraticável com um só eletrolítico. Usa-se banco em paralelo e pós-filtro LC. Os requisitos do banco são:

- corrente eficaz I<sub>C,rms</sub> = 4,51 A (catálogo a 105 °C / 100 kHz)
- tensão nominal de 25 V (≥ 1,5–2·V<sub>o</sub>)
- vida ≥ 5 000 h a 105 °C.

Com **3 × Rubycon ZLH 1000µF/25V (10x23)** (tabela 10), RSE<sub>eq</sub> = 6,3 mΩ e I<sub>ripple</sub> = 6,8 A ≥ 4,51 A. A ondulação no banco é:

$$\Delta V_1=I_{s,pk}\,RSE_{eq}+\frac{I_o\,(1-D_2)}{f_s\,C}=12,7\times 6,3\cdot 10^{-3}+\frac{3\times(1-0,542)}{65\,000\times 3000\cdot 10^{-6}}$$

$$\Delta V_1=80,7\ \text{mV}+7,0\ \text{mV}=\mathbf{ 88 }\ \text{mV}$$

O pós-filtro L2 = 3,3 µH com C13 = 470 µF (RSE 40 mΩ) tem frequência de corte:

$$f_c=\frac{1}{2\pi\sqrt{L_2\,C_{13}}}=\frac{1}{2\pi\sqrt{ 3,3\cdot 10^{-6}\times 470\cdot 10^{-6}}}=\mathbf{ 4,0 }\ \text{kHz}$$

Em 65 kHz o LC ideal atenuaria 48 dB. A RSE de C13 limita a atenuação a ≈ 30,5 dB:

$$\Delta V_o=\Delta V_1\cdot 10^{-A/20}=88\times 10^{-30,5/20}=\mathbf{ 2,6 }\ \text{mV}\ \ (\text{meta } 120\ \text{mV})$$

A ressonância do LC entra no modelo da malha (seção 4.10).
:::

**Tabela 10 – Candidatos para o banco de saída [C].**

| Capacitor × n | RSE eq. (mΩ) | I<sub>ripple</sub> (A) | ΔV<sub>1</sub> (mV) | P<sub>RSE</sub> (W) | I<sub>ripple</sub> ≥ 4,51 A |
|---|---|---|---|---|---|
| Rubycon ZLH 1000µF/25V (10x23) x2 | 9,5 | 4,5 | 132 | 0,19 | não |
| Rubycon ZLH 1000µF/25V (10x23) x3 | 6,3 | 6,8 | 88 | 0,13 | sim |
| Nichicon UPW 1000µF/25V (10x20) x2 | 15,0 | 3,3 | 202 | 0,31 | não |
| Nichicon UPW 1000µF/25V (10x20) x3 | 10,0 | 5,0 | 134 | 0,20 | sim |
| Rubycon ZLH 1500µF/25V (12.5x20) x2 | 7,5 | 5,1 | 103 | 0,15 | sim |
| Rubycon ZLH 1500µF/25V (12.5x20) x3 | 5,0 | 7,6 | 68 | 0,10 | sim |

![Figura 9 – Ondulação de saída no banco e após o pós-filtro (saida.py) [C].](assets/saida_ripple.png)

**Decisão e tecnologia.**

- **Banco C10–C12:** o que limita o banco é a corrente eficaz de 4,51 A, e não a capacitância (422 µF bastariam). Três eletrolíticos de baixa RSE em paralelo dividem essa corrente e a RSE.
- **Pós-filtro L2–C13:** reduz a ondulação de comutação para poucos milivolts com um capacitor pequeno (C13, eletrolítico de baixa RSE).
- **Montagem opcional:** a estimativa de 88 mV sem o pós-filtro não inclui os picos de comutação. Por isso o LC fica na placa, como montagem opcional decidida na bancada (seção 4.13).
### 4.9 Circuito de comando: UC3845, partida, auxiliar, driver e proteção de curto

**Função.** Gerar o PWM, limitar a corrente, comandar o MOSFET e proteger a fonte contra curto. **Critério.** Datasheet do UC3845 (SLUS223) e Aula 05 (slides 9–12 e 41).

::: calc
Memória de cálculo 10 – oscilador, sensor de corrente, partida e driver (`uc3845.py`; Aula 05)

**Oscilador.** No UC3845 a saída comuta na metade da frequência do oscilador, o que garante D ≤ 50 %. Para f<sub>s</sub> = 65 kHz, f<sub>osc</sub> = 130 kHz. Com C<sub>T</sub> = 2,2 nF (C0G):

$$R_T=\frac{1{,}72}{f_{\text{osc}}\,C_T}=\frac{1{,}72}{130\,000\times 2{,}2\cdot 10^{-9}}=6,01\ \text{k}\Omega\ \Rightarrow\ \mathbf{ 6,04 }\ \text{kΩ (E96)}$$

$$f_s=\frac{1}{2}\cdot\frac{1{,}72}{ 6,04\cdot 10^{3}\times 2{,}2\cdot 10^{-9}}=\mathbf{ 64,7 }\ \text{kHz}$$

O tempo morto do oscilador é 424 ns.

**Sensor de corrente.** O resistor de sensoriamento é escolhido para que o limite mínimo de corrente (limiar de 0,9 V do pino CS) fique 25 % acima do pico nominal do primário:

$$R_s\leq\frac{0{,}9}{1{,}25\,I_{p,\text{máx}}}=\frac{0{,}9}{1{,}25\times 2,12}=0,339\ \Omega\ \Rightarrow\ \mathbf{R_s=2\times 0{,}68\ \Omega\ /\ 1\ W=0,34\ \Omega}$$

O limite real vai do limiar mínimo de 0,9 V até o máximo de 1,1 V. No máximo soma-se o sobrepasso causado pelo atraso do comparador (até 300 ns) e pelo filtro (100 ns), no pior caso de 264 V~:

$$I_{\text{lim,mín}}=\frac{0{,}9}{R_s}=\frac{0{,}9}{ 0,34 }=\mathbf{ 2,65 }\ \text{A}$$

$$I_{\text{lim,máx}}=\frac{1{,}1}{R_s}+\frac{V_{b,\text{máx}}\,(t_d+\tau)}{L_p}=3,24+\frac{ 369,6\times 400\cdot 10^{-9}}{ 299,4\cdot 10^{-6}}=\mathbf{ 3,73 }\ \text{A}$$

A potência no sensor fica bem abaixo do valor nominal, metade em cada resistor de 1 W:

$$P_{R_s}=I_{p,\text{rms}}^2\,R_s=0,773^2\times 0,34=0,20\ \text{W}$$

O filtro do pino CS (R11 = 1000 Ω, C3 = 100 pF, C0G) remove o pico da carga das capacitâncias na entrada em condução. Sem ele esse pico poderia encerrar o pulso antes da hora. O filtro fica junto ao CI e sua constante de tempo é menor que metade do menor t<sub>on</sub>:

$$\tau=R_{11}\,C_3=1000\times 100\cdot 10^{-12}=\mathbf{ 100 }\ \text{ns}<\frac{t_{on,\text{mín}}}{2}=\frac{ 555 }{2}\ \text{ns}$$

**Partida.** O resistor de partida (2 × 82 kΩ / 1 W = 164 kΩ, do *bulk* ao VCC) deve fornecer pelo menos a corrente de partida máxima do UC3845**B**, 0,5 mA, no vale de 90 V~:

$$I_{\text{start}}=\frac{V_{b,\text{mín}}-V_{CC,on}}{R_{\text{start}}}=\frac{ 104,1-8{,}4}{164\,000}=\mathbf{ 0,58 }\ \text{mA}\geq 0{,}5\ \text{mA}$$

Um UC3845 sem o sufixo B (corrente de partida de até 1 mA) não partiria em 90 V~. Depois de ligar, C<sub>VCC</sub> = 220 µF sustenta o CI até o auxiliar assumir. O consumo máximo considerado é o de 17 mA do datasheet mais a carga do *gate* (34 nC por ciclo no script, o dobro do Q<sub>g</sub> de 17 nC):

$$I_{CC,\text{máx}}=17\ \text{mA}+Q_{g,\text{ef}}\,f_s=17\ \text{mA}+34\ \text{nC}\times 64,7\ \text{kHz}=\mathbf{ 19,2 }\ \text{mA}$$

$$t_{\text{hold}}=\frac{C_{VCC}\,(8{,}4-7{,}6)}{I_{CC}}=\frac{220\cdot 10^{-6}\times 0{,}8}{ 19,2\cdot 10^{-3}}=\mathbf{ 9,2 }\ \text{ms}$$

O auxiliar assume em menos de 6 ms [S], dentro desse tempo.

**Auxiliar.** A tensão do auxiliar, descontada a queda do UF4004, fica abaixo dos 30 V do zener interno do CI:

$$V_{aux}=\frac{N_{aux}}{N_s}\,(V_o+V_F)-V_{D4}=\frac{ 7 }{ 5 }\times 12{,}7-0{,}9=\mathbf{ 16,9 }\ \text{V}$$

O resistor série do auxiliar é **R13 = 47 Ω**, um compromisso entre o hiccup e o VCC em carga leve (tabela 11).

**Driver.** O *driver* é a saída *totem-pole* de ±1 A do próprio CI (Q<sub>g</sub> = 17 nC, datasheet). O *gate* recebe **R<sub>g</sub> = 10 Ω**, um 1N4148 em antiparalelo (bloqueio mais rápido) e 10 kΩ entre *gate* e *source* (Aula 05, slides 10–12).

**Rampa.** A compensação de rampa não é necessária em MCD com D &lt; 0,5 (m<sub>2</sub> = 86,5 mV/µs). A placa reserva a posição de um resistor de ≈ 5,1 kΩ.
:::

**VCC em carga leve.** Com R13 grande o hiccup é garantido. Em compensação, com 5 % de carga o VCC se aproximaria do UVLO (7,6 V) e a fonte poderia desligar sozinha. O critério adotado é VCC ≥ UVLO + 1 V com I<sub>CC</sub> máximo. Com R13 = 47 Ω ele é atendido até 5 % de carga (tabela 11). A simulação dá folga maior porque o pico de dispersão também carrega C<sub>VCC</sub>.

**Tabela 11 – VCC em função da carga: cálculo (I<sub>CC</sub> típico e máximo) [C] × simulação (VCC mínimo, 90–264 V~) [S].**

| Carga | I<sub>p</sub> (A) | D<sub>2</sub> | VCC [C] I<sub>CC</sub> típ. (V) | VCC [C] I<sub>CC</sub> máx. (V) | VCC mínimo [S] (V) |
|---|---|---|---|---|---|
| 100 % | 2,12 | 0,542 | 15,6 | 15,2 | 16,2–16,3 |
| 50 % | 1,50 | 0,384 | 15,1 | 14,5 | 15,7–15,9 |
| 20 % | 0,95 | 0,243 | 14,1 | 13,2 | — |
| 10 % | 0,67 | 0,172 | 13,0 | 11,6 | 13,8–14,0 |
| 5 % | 0,47 | 0,121 | 11,4 | 9,4 | 12,2–12,5 |

**Tempo de partida.** A tabela 12 usa a corrente de partida típica de 0,3 mA (datasheet). Com o máximo de 0,5 mA a simulação dá 7,3 s em 90 V~ e 1,1 s em 264 V~ [S]. A partida lenta em rede baixa é aceitável para uma fonte de mesa. Um produto usaria 2 × 68 kΩ (mais perda em 264 V~) ou partida ativa.

**Tabela 12 – Tempo de partida pelo resistor (I<sub>CC,start</sub> típico 0,3 mA) [C].**

| V<sub>ac</sub> | V<sub>bulk</sub> pico (V) | I em R<sub>start</sub> (mA) | I líquida para C<sub>VCC</sub> (mA) | t até o UVLO (s) | P em R<sub>start</sub> (W) |
|---|---|---|---|---|---|
| 90 | 124 | 0,73 | 0,43 | 4,3 | 0,09 |
| 127 | 176 | 1,05 | 0,75 | 2,5 | 0,19 |
| 220 | 307 | 1,85 | 1,55 | 1,2 | 0,58 |
| 264 | 370 | 2,23 | 1,93 | 1,0 | 0,83 |

O mesmo conjunto R<sub>start</sub>, C<sub>VCC</sub> e auxiliar faz a proteção de curto-circuito, descrita a seguir.

::: calc
Memória de cálculo 11 – proteção de curto-circuito por hiccup (`uc3845.py`; simulação na seção 5.5)

Com a saída em curto o auxiliar cai a ≈ 1 V e não alimenta mais o CI. Em 220 V~ o resistor de partida fornece, com VCC ≈ 8 V (meio da janela de 7,6 a 8,4 V do hiccup):

$$I_{\text{start}}=\frac{V_{b}-8}{R_{\text{start}}}=\frac{ 307,5-8}{164\,000}=1,83\ \text{mA}$$

O consumo do CI é I<sub>CC</sub> = 14,2 mA (12 mA típico do datasheet mais a carga do *gate*). C<sub>VCC</sub> descarrega de 16,9 V até 7,6 V com esse consumo menos a corrente do resistor:

$$t_{UVLO}=\frac{C_{VCC}\,(V_{aux}-7{,}6)}{I_{CC}-I_{\text{start}}}=\frac{220\cdot 10^{-6}\times(16,9-7{,}6)}{(14,2-1,83)\cdot 10^{-3}}=\mathbf{ 165 }\ \text{ms}$$

Com o CI desligado, R<sub>start</sub> recarrega C<sub>VCC</sub> de 7,6 a 8,4 V, descontada a corrente de partida do CI (0,5 mA):

$$t_{\text{recarga}}=\frac{C_{VCC}\cdot 0{,}8}{I_{\text{start}}-0{,}5\ \text{mA}}=\frac{220\cdot 10^{-6}\times 0{,}8}{ 1,33\cdot 10^{-3}}=\mathbf{ 133 }\ \text{ms}$$

Religado, o CI opera até o VCC cair de novo de 8,4 a 7,6 V:

$$t_{\text{ligado}}=\frac{C_{VCC}\cdot 0{,}8}{I_{CC}-I_{\text{start}}}=\frac{220\cdot 10^{-6}\times 0{,}8}{(14,2-1,83)\cdot 10^{-3}}=\mathbf{ 14,2 }\ \text{ms}$$

$$\delta_{\text{falha}}=\frac{t_{\text{ligado}}}{t_{\text{ligado}}+t_{\text{recarga}}}=\frac{ 14,2 }{ 14,2+133 }=\mathbf{ 9,7 }\ \%$$

No curto prolongado a corrente eficaz média de D1 cai na proporção da raiz desse ciclo de trabalho (tabela 13).
:::

**Tabela 13 – Hiccup calculado (C<sub>VCC</sub> = 220 µF, I<sub>CC</sub> ≈ 14,2 mA) [C].**

| V<sub>ac</sub> | t até UVLO (ms) | t recarga (ms) | t ligado por tentativa (ms) | ciclo de trabalho da falha (%) |
|---|---|---|---|---|
| 90 | 151 | 854 | 13,0 | 1,5 |
| 127 | 155 | 335 | 13,4 | 3,8 |
| 220 | 165 | 133 | 14,2 | 9,7 |
| 264 | 170 | 103 | 14,7 | 12,4 |

![Figura 10 – Curto-circuito em 220 V~ (gráfico nosso a partir da simulação): aplicação, curto sustentado até o desligamento por UVLO, recarga e religamento após a remoção; compara com os tempos da tabela 13.](assets/curto_220V_janelas.png)

<div class="note"><b>Ponto de atenção: corrente em degraus na aplicação do curto.</b> Com a saída em curto o secundário fica em ≈ 0 V. A tensão refletida ao primário no bloqueio cai para n·(V<sub>F</sub> + quedas resistivas), poucos volts. Mesmo que o comparador encerre o pulso de imediato, o MOSFET conduz por um <b>tempo mínimo</b>: o atraso do comparador e do <i>driver</i> (até ≈ 300 ns) mais o filtro do pino CS (τ = 100 ns), ≈ 400 ns. Nesse tempo a corrente sobe V<sub>bulk</sub>·t<sub>on,mín</sub>/L<sub>p</sub> ≈ 0,40 A em 220 V~. Como o bloqueio não retira esse incremento, a corrente cresce um degrau por ciclo (efeito <i>staircase</i>) até que as quedas no diodo e nos enrolamentos equilibrem o ciclo. O limite ciclo a ciclo não impede o efeito, porque atua sobre o pico de cada pulso e não sobre o tempo mínimo. Na simulação o transitório dura alguns milissegundos e chega a 8,21 A com 570 V no dreno em 220 V~. O modelo do transformador é linear: <b>no transformador real a corrente acima de ≈ 4,8 A encontrará o núcleo saturado</b> e poderá subir mais depressa do que o simulado. Verificações previstas na bancada:
<ol>
<li>Medir a corrente de dreno com sonda de corrente (ou a tensão em R<sub>sense</sub>, TP3) na aplicação do curto, a primeira vez em tensão reduzida e com duração curta.</li>
<li>Comparar o pico medido com a corrente pulsada máxima (I<sub>DM</sub>) e com a área de operação segura do STF13N65M2 (Aula 03, slide 18).</li>
<li>Se a margem for pequena, fazer o VCC cair mais rápido no curto (C<sub>VCC</sub> menor ou R13 maior), respeitando o VCC em carga leve da tabela 11.</li>
</ol></div>

![Figura 11 – Aplicação do curto em 264 V~ (gráfico nosso a partir da simulação): dreno, corrente do primário e tensão do banco de saída, sem e com um resistor de 1 Ω em paralelo com L2 (alternativa avaliada e não adotada, seção 5.9).](assets/fig_curto_264V_amort.png)

**Componentes.** A tecnologia de cada capacitor do circuito de comando segue a função:

- C<sub>T</sub> e o filtro do CS são cerâmicos **C0G**, porque definem frequência e tempo e não podem variar com tensão e temperatura.
- Os desacoplamentos de VCC e VREF são **X7R**, em que só importa a baixa impedância em alta frequência.
- C<sub>VCC</sub> é eletrolítico, pela energia necessária na partida e no hiccup.

O UC3845BN é usado em DIP-8 com soquete.

### 4.10 Realimentação e compensação

**Função.** Manter V<sub>o</sub> = 12 V com isolação entre primário e secundário. **Critério.** Margem de fase ≥ 45° e margem de ganho ≥ 6 dB em toda a faixa de carga e de CTR do optoacoplador (Aula 05).

::: calc
Memória de cálculo 12 – divisor, planta e compensador (`compensador.py`; Aula 05)

**Divisor.** O divisor do TL431 (resistores de 1 %) fixa a tensão de saída:

$$V_o=2{,}495\left(1+\frac{R_a}{R_b}\right)=2{,}495\times\left(1+\frac{ 9,53 }{ 2,49 }\right)=\mathbf{ 12,04 }\ \text{V}$$

**Corrente do LED do opto.** O pino VFB do UC3845 está aterrado. Assim, o amplificador de erro interno fica saturado em nível alto e **fornece** corrente ao COMP (−0,5 mA mín., −1,0 mA típ., sem máximo no datasheet). Para levar o COMP até ≈ 1,4 V (razão cíclica mínima, carga leve), o fototransistor do opto precisa absorver essa corrente mais a do *pull-up* R<sub>pu</sub> = R14. O pior caso é o CTR mínimo efetivo:

$$CTR_{\text{mín}}=CTR_{\text{mín,rank A}}\times CTR_{\text{rel}}(I_F=2\ \text{mA})\times k_{\text{env}}=0{,}8\times 0{,}83\times 0{,}8=0,531$$

em que 0,83 é o CTR relativo da curva CTR × I<sub>F</sub> a 2 mA e 0,8 é a margem de envelhecimento e temperatura. A corrente necessária no LED é:

$$I_{LED,\text{nec}}=\frac{(V_{REF}-V_{COMP})/R_{pu}+I_{AE}}{CTR_{\text{mín}}}=\frac{(5-1{,}4)/1,5\cdot 10^{3}+1{,}0\cdot 10^{-3}}{ 0,531 }=6,40\ \text{mA}$$

R19 = R<sub>LED</sub> entrega ao LED a corrente abaixo, descontada a parte que desvia por R<sub>bias</sub> = R20, em paralelo com o LED:

$$I_{LED,\text{disp}}=\frac{V_o-V_{KA,\text{mín}}-V_F}{R_{LED}}-\frac{V_F}{R_{bias}}=\frac{ 12,04-2{,}495-1{,}2}{ 866 }-\frac{1{,}2}{ 1\cdot 10^{3}}=\mathbf{ 8,44 }\ \text{mA}$$

$$\text{folga}=\frac{I_{LED,\text{disp}}}{I_{LED,\text{nec}}}=\frac{ 8,44 }{ 6,40 }=\mathbf{ 1,32 }$$

Com os valores anteriores (R14 = 4,7 kΩ, R19 = 2,74 kΩ, C8 = 1 nF) a folga era 0,56: 1,85 mA disponíveis contra 3,32 mA necessários. Com um opto de CTR mínimo a saída sairia de regulação em carga leve. A simulação com os modelos dos fabricantes confirmou: 12,61 V em 264 V~ com 5 % de carga, contra 12,05 V com os valores novos. Os três valores foram escalados juntos, e por isso a malha praticamente não mudou:

- O ganho do opto CTR·R<sub>pu</sub>/R<sub>LED</sub> passou de 4,7/2,74 = 1,715 para 1,5/0,866 = 1,732.
- O polo R<sub>pu</sub>·C<sub>p</sub> passou de 33,9 kHz para 32,2 kHz.

**Polarização do TL431.** R<sub>bias</sub> = 1 kΩ garante I<sub>KA</sub> ≥ V<sub>F,mín</sub>/R<sub>bias</sub> = 1,0 V/1 kΩ = 1,0 mA no TL431, acima do mínimo de regulação de 0,6 mA (datasheet).

**Polo no COMP.** No lado do CI, R<sub>pu</sub> = 1,5 kΩ ao VREF e C<sub>p</sub> = C8 = 3,3 nF formam um polo. O optoacoplador é o **LTV-817M rank A** (CTR 0,8–1,6, datasheet, terminais de 400 mil, seção 6.3). O modelo usa CTR = 1,0 nominal e verifica a faixa de 0,5 a 1,6:

$$f_{p,\text{opto}}=\frac{1}{2\pi R_{pu}C_p}=\frac{1}{2\pi\times 1,5\cdot 10^{3}\times 3,3\cdot 10^{-9}}=32,2\ \text{kHz}$$

**Planta e compensador.** A planta (controle → saída, modo corrente em MCD) tem:

- O polo dominante da carga com o banco de saída.
- O zero da RSE do banco.
- A ressonância do pós-filtro L2–C13 em 4,0 kHz.
- O polo próprio do fototransistor, estimado em ≈ 10 kHz (a medir), além do polo R<sub>pu</sub>·C<sub>p</sub> acima.

O compensador tipo 2 põe o zero sobre o polo da planta, com f<sub>c</sub> alvo de 0,8 kHz. O cálculo dá R<sub>z</sub> = 20,94 kΩ. O E96 mais próximo seria 21,0 kΩ, mas adotou-se **R18 = R<sub>z</sub> = 21,5 kΩ (E96)**, o valor já usado no esquemático. A diferença no ganho em média frequência é menor que 0,2 dB, e as margens abaixo já usam 21,5 kΩ. O capacitor é **C<sub>z</sub> = 270 nF** (filme de poliéster):

$$f_z=\frac{1}{2\pi R_zC_z}=\frac{1}{2\pi\times 21,5\cdot 10^{3}\times 270\cdot 10^{-9}}=\mathbf{ 27 }\ \text{Hz}$$

**Resultado.** Em plena carga, f<sub>c</sub> = 0,81 kHz, **margem de fase 88°** e margem de ganho 13 dB. A margem de fase mínima é 85° entre 10 % de carga e CTR de 0,5 a 1,6 (tabela 14). Com o rank B (CTR até 2,6) a margem de ganho em plena carga cairia para 4,9 dB, abaixo de 6 dB. Por isso o rank A.
:::

**Tabela 14 – Margens de estabilidade do modelo [C].**

| Condição | f<sub>c</sub> (kHz) | Margem de fase (°) | Margem de ganho (dB) |
|---|---|---|---|
| carga 100 %, CTR 1,0 | 0,81 | 88 | 13 |
| carga 10 %, CTR 1,0 | 0,25 | 86 | 23 |
| carga 100 %, CTR 1,6 | 1,39 | 85 | 9 |
| carga 100 %, CTR 0,5 | 0,39 | 90 | 19 |

<div class="fig2">

![Figura 12 – Bode da planta com pós-filtro, do compensador e da malha aberta (compensador.py) [C].](assets/compensador_bode.png)

![Figura 13 – Degraus de carga 50 → 100 → 50 % em 90 V~ (gráfico nosso a partir da simulação): desvio ≤ 108 mV e retorno a ±0,5 % em ≤ 3,9 ms, sem oscilação.](assets/degrau_90V_rede.png)

</div>

**Decisão e tecnologia.** A frequência de cruzamento baixa (0,25 a 1,39 kHz) deixa a ressonância do pós-filtro e os polos do optoacoplador fora da região de cruzamento. A margem de fase fica folgada mesmo com o pior CTR. As margens vêm do modelo. Os degraus simulados (figura 13) confirmam a ausência de oscilação, mas não medem a margem. C<sub>z</sub> é de **filme de poliéster**: um X7R perderia capacitância com a tensão e a temperatura e deslocaria o zero e a margem de fase. O capacitor do pino COMP (C8) é C0G.

### 4.11 Dissipadores e orçamento de perdas

**Critério.** Se T<sub>j</sub> sem dissipador fica abaixo de 100 °C, o dissipador é dispensado. Caso contrário, o dissipador deve ter R<sub>θSA</sub> ≤ (125 − 40)/P − R<sub>θJC</sub> − R<sub>θCS</sub>, com T<sub>j</sub> de projeto de 125 °C e T<sub>a</sub> = 40 °C (Aula 02, slides 59–62).

::: calc
Memória de cálculo 13 – dissipadores (`semicondutores.py`; Aula 02)

**Q1.** O MOSFET é TO-220FP isolado, com R<sub>θJC</sub> = 5,00 °C/W. A fixação é por parafuso M3 e pasta térmica, sem mica, com R<sub>θCS</sub> = 1,0 °C/W (fixação a confirmar na peça, ver "Escolha do dissipador"). A resistência máxima do dissipador e a temperatura com o **Fischer FK 224 SA 220 1** (18 °C/W, catálogo) são:

$$R_{\theta SA}\leq\frac{125-40}{ 1,14 }-5,00-1,0=\mathbf{ 69 }\ \text{°C/W}$$

$$T_j=40+1,14\times(5,00+1,0+18)=\mathbf{ 67 }\ \text{°C}$$

**D1.** A aba do TO-220 é o catodo (+12 V). Por isso há mica e bucha isolante entre o diodo e o dissipador (Aula 02, slides 35–36), com R<sub>θCS</sub> = 1,5 °C/W com pasta. Com o mesmo FK 224:

$$R_{\theta SA}\leq\frac{125-40}{ 2,04 }-1,3-1,5=\mathbf{ 38,9 }\ \text{°C/W}$$

$$T_j=40+2,04\times(1,3+1,5+18)=\mathbf{ 82 }\ \text{°C}$$

**Ponte.** A GBU4J tem quatro diodos, dois conduzindo por vez, com V<sub>0</sub> = 0,75 V e R<sub>d</sub> = 0,06 Ω. I<sub>méd</sub> e I<sub>rms</sub> são as correntes de cada diodo. Com R<sub>θJA</sub> ≈ 26 °C/W:

$$P=4\left(V_0\,I_{\text{méd}}+R_d\,I_{\text{rms}}^2\right)=4\times\left(0,75\times 0,192+0,06\times 0,63^2\right)=0,67\ \text{W}$$

$$T_j=40+0,67\times 26=\mathbf{ 57 }\ \text{°C}$$

A ponte dispensa dissipador.
:::

**Tabela 15 – Necessidade de dissipador (T<sub>a</sub> = 40 °C, pior ponto de operação) [C].**

| Componente | Encapsulamento | P (W) | T<sub>j</sub> sem dissipador | T<sub>j,máx</sub> (datasheet) | T<sub>j</sub> com FK 224 (18 °C/W) | Decisão |
|---|---|---|---|---|---|---|
| Q1 STF13N65M2 | TO-220FP (isolado) | 1,14 | 111 °C | 150 °C | 67 °C | **recomendado**: abaixo do máximo, mas acima de 100 °C |
| D1 STPS20150CT | TO-220 (aba = catodo) | 2,04 | ≈ 166 °C | 175 °C | 82 °C | **obrigatório**: quase no limite sem dissipador |
| BR1 GBU4J | GBU (SIP) | 0,67 | 57 °C | 150 °C | — | **dispensa**: abaixo de 100 °C |

**Escolha do dissipador.** Para Q1 e D1 adotamos o **Fischer FK 224 SA 220**. É um dissipador de chapa de alumínio dobrada em U, 25 × 25,4 × 8,3 mm, com 18 K/W (catálogo Fischer, pág. C 11, que não informa a condição de ensaio). Ele é soldado à placa pelas patas próprias, de modo que fica preso à placa, e não pendurado nos terminais do semicondutor.

**Atenção (verificação por bloco, apêndice A).** O catálogo classifica o FK 224 como dissipador de encaixe ("clip-on"):

- O encapsulamento é preso por lingueta de mola, e não há furo M3 desenhado.
- Há duas variantes (“220 1” e “220 2”), e a compra precisa especificar qual.

Antes de fabricar a placa, confere-se na peça se a lingueta prende o TO-220FP do Q1 (mais grosso que o TO-220 metálico) e onde ficam as patas de solda. Se não prender, o encapsulamento é fixado com parafuso M3, porca e pasta térmica pelo furo do próprio encapsulamento, furando a chapa do dissipador.

A placa deve ficar na horizontal, com os dissipadores em pé, porque o R<sub>θSA</sub> de catálogo vale para o dissipador na vertical (Aula 02, slide 37). Os demais componentes quentes dissipam no próprio corpo e ficam afastados dos eletrolíticos (Aula 08, slide 16): os resistores do grampo (até 3,0 W cada em sobrecarga), R15 e o NTC.

**Tabela 16 – Orçamento de perdas em plena carga (W) e rendimento estimado [C].**

| V<sub>ac</sub> | MOSFET | diodo | ponte | trafo | snubber | R<sub>sense</sub> | partida | cap. saída | NTC | L<sub>LC</sub> | UC3845 | total | η (%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 90 | 0,98 | 2,04 | 0,67 | 0,81 | 2,02 | 0,20 | 0,09 | 0,13 | 0,79 | 0,09 | 0,22 | 8,04 | 81,7 |
| 127 | 0,98 | 2,04 | 0,45 | 0,77 | 2,02 | 0,13 | 0,19 | 0,13 | 0,48 | 0,09 | 0,22 | 7,49 | 82,8 |
| 220 | 1,14 | 2,04 | 0,24 | 0,74 | 2,02 | 0,07 | 0,58 | 0,13 | 0,23 | 0,09 | 0,22 | 7,50 | 82,8 |
| 264 | 1,14 | 2,04 | 0,20 | 0,73 | 2,02 | 0,06 | 0,83 | 0,13 | 0,18 | 0,09 | 0,22 | 7,64 | 82,5 |

![Figura 14 – Distribuição de perdas em plena carga: o diodo de saída e o grampo dominam (semicondutores.py) [C].](assets/perdas_semicondutores.png)

### 4.12 Resumo da escolha de capacitores e diodos

As tabelas 17 e 18 atendem ao item "escolha dos capacitores e dos diodos" do enunciado. Elas reúnem a tecnologia de cada componente e a razão da escolha. Todos os cerâmicos têm passo de 5 mm (montagem PTH manual).

**Tabela 17 – Tecnologia dos capacitores [C].**

| Ref. | Valor | Tecnologia | Função | Por que esta tecnologia |
|---|---|---|---|---|
| C1 | 150 µF / 400 V, 105 °C | eletrolítico de alumínio | *bulk* | só o eletrolítico guarda essa energia no volume disponível · 105 °C pela vida útil |
| CX1, CX2 | 220 nF e 100 nF | filme, classe **X2** | filtro de modo diferencial | autorregenerante e falha em aberto · exigido entre fase e neutro |
| CY1 | 2,2 nF, tolerância K | cerâmico classe **Y1** | filtro de modo comum, através da isolação | único tipo admitido para isolação reforçada · fuga ≤ 0,24 mA em 264 V~ |
| C2 | 22 nF / 630 V | filme PP | capacitor do grampo RCD | suporta o pulso de corrente a cada bloqueio com perdas muito baixas |
| C9 | 2,2 nF / 250 V | filme PP | RC de amortecimento de D1 | oscilação de ≈ 13,8 MHz no bloqueio de D1 · 250 V para os 86 V simulados |
| C10–C12 | 3 × 1000 µF / 25 V | eletrolítico de baixa RSE | banco de saída | capacitância e corrente eficaz de 4,51 A divididas entre três |
| C13 | 470 µF / 25 V | eletrolítico de baixa RSE | pós-filtro LC (opcional, seção 4.13) | capacitância do segundo estágio |
| C5 | 220 µF / 35 V | eletrolítico | VCC do UC3845 | energia para a partida e para o tempo do hiccup |
| C14 | 270 nF / 63 V | filme de poliéster (MKS2) | C<sub>z</sub> do compensador | valor estável: não desloca o zero nem a margem de fase |
| C3, C4, C8 | 100 pF, 2,2 nF, 3,3 nF | cerâmico **C0G** | filtro do CS, C<sub>T</sub>, polo do COMP | definem tempo e frequência: o C0G quase não varia com tensão e temperatura |
| C6, C7 | 100 nF, 1 µF | cerâmico **X7R** | desacoplamento do VCC e do VREF | só importa a baixa impedância em alta frequência |

**Tabela 18 – Diodos do circuito.**

| Ref. | Componente | Função | Exigência (origem) | Nominal (datasheet) | Por que este tipo |
|---|---|---|---|---|---|
| BR1 | GBU4J | ponte retificadora | V<sub>RRM</sub> ≥ 560 V<br>I<sub>pico</sub> 2,66 A [C] | 600 V, 4 A, I<sub>FSM</sub> 150 A | retificação em 50/60 Hz: recuperação lenta não importa |
| D1 | STPS20150CT | retificador de saída | 86 V de pico reverso [S]<br>I<sub>s,pk</sub> 12,7 A [C] | 150 V, 2 × 10 A | Schottky: queda baixa e sem recuperação reversa |
| D2 | UF4007 | diodo do grampo RCD | bloqueia ≈ 507 V [C] | 1000 V, 1 A, t<sub>rr</sub> 75 ns | ultrarrápido, para não devolver a energia do grampo |
| D4 | UF4004 | retificador do auxiliar | bloqueia ≈ 103 V [C] | 400 V, 1 A | ultrarrápido, opera em 65 kHz |
| D3 | 1N4148 | descarga do *gate* | sinal (≤ 15 V) | 100 V, 200 mA | sinal rápido, acelera o bloqueio de Q1 |

### 4.13 Avaliação de simplificações

Antes de fechar a placa, cada bloco foi revisto com a pergunta "este componente pode sair ou ser trocado por um mais simples?". A tabela 19 resume a avaliação. O critério foi não retirar nada que a conta ou a simulação mostrem necessário e deixar para a bancada só o que depende de medição.

**Tabela 19 – Avaliação de simplificações.**

| Item | Avaliação | Decisão |
|---|---|---|
| Pós-filtro L2 + C13 | Sem ele a ondulação estimada no banco é 88 mV, abaixo dos 120 mV. Mas a estimativa só considera a RSE e a capacitância: os picos de comutação (dispersão e recuperação) somam-se a ela, e a margem é pequena. | **Mantido na placa como montagem opcional.** Na bancada mede-se a ondulação com e sem o pós-filtro (sem ele, L2 é substituído por um *jumper* de fio e C13 não é montado). Na configuração escolhida repetem-se os degraus de carga (a ressonância do LC entra na malha) e o ensaio de curto. |
| Banco C10–C12 (3 × 1000 µF) | A corrente eficaz no banco é 4,51 A. Três capacitores suportam 3 × 2,25 = 6,75 A (catálogo, 105 °C). Com dois, 4,5 A, a folga sobre 4,51 A seria nula. | **Mantidos os três.** |
| C5 = 220 µF (VCC) | A partida pelo resistor leva 7,3 s em 90 V~ no pior caso (I<sub>start</sub> máximo do CI). Com 100 µF a partida ficaria ≈ 2,2 vezes mais rápida. Porém t<sub>hold</sub> cairia de 9,2 ms para ≈ 4 ms, menos que os ≈ 6 ms que o auxiliar leva para assumir, e os tempos do hiccup mudariam na mesma proporção. | **Mantido 220 µF.** 100 µF fica como candidato a avaliar por simulação e na bancada (VCC mínimo na partida a 90 V~ e tempos do hiccup). |
| Pares R9/R10, R5/R6, R1/R2, R3/R4 | R9/R10 (2 × 0,68 Ω / 1 W): R<sub>s</sub> = 0,34 Ω com valores comerciais e a potência dividida.<br>R5/R6 (2 × 18 kΩ / 3 W): até 6,0 W no limite de corrente, 3,0 W em cada.<br>R1/R2 (2 × 470 kΩ) e R3/R4 (2 × 82 kΩ): o pico de 264·√2 = 373 V passa da tensão máxima de trabalho de um resistor de ¼ W (≈ 250 V), e a partida dissipa até 0,83 W em 264 V~. | **Mantidos os pares** (divisão de calor e de tensão, valores comerciais). |
| Fusível | A entrada vai até 264 V~. Um fusível de 250 V ficaria abaixo da tensão de trabalho. | **TR5 T 2 A de 300 V~ (Littelfuse série 383, 38312000000).** O soquete 560 é de 250 V. Para operar até 264 V~ o fusível é soldado direto nas ilhas (mesmo passo). Com o soquete, a entrada fica limitada a 250 V~. |
| Demais blocos | Controle (filtro do CS, compensador, desacoplamentos), proteções (NTC, varistor, hiccup), filtro de EMI, D1 de 150 V e dissipadores são exigidos pelo enunciado ou pelas margens das seções 4.1 a 4.11. | **Mantidos**, com a justificativa de cada seção. |

### 4.14 Verificação dos componentes por bloco

Depois do projeto, cada circuito do esquemático foi conferido de novo, componente por componente, contra fontes primárias:

- Os datasheets dos fabricantes: UC3845B da onsemi e da ST, UCx84x da TI, TL431, LTV-817, STF13N65M2, STPS20150C, GBU4J, UF400x, 1N4148, varistor, NTC, fusível, capacitores, resistores, choke, indutor e dissipador.
- As notas de aplicação: TI SLUS223 (aplicação típica), onsemi AN-4147 e AN-4137, TND381, Todd/Unitrode.
- As normas: IEC 62368-1 e IPC-2221B.

Para cada componente o apêndice A registra a função, se ele é necessário (o que acontece sem ele), o cálculo no formato fórmula = substituição = resultado, a fonte do critério e a situação. O script `02_Calculos/verificacao_blocos.py` refaz as contas a partir dos mesmos resultados do projeto.

**Tabela 19a – Resultado da verificação por bloco [C].**

| Bloco | Situação | Ação |
|---|---|---|
| 1. Entrada e proteções | J1, RT1 e RV1 atendem<br>F1 com ressalva | F1 = Littelfuse 383 (300 V) · soquete 560 só até 250 V~<br>RT1 **trocado** pelo SL10 10003 (17 J, passo 7,8 mm, *footprint* novo): o SL10 10002 (10 J) só atendia até ≈ 230 V~ |
| 2. Filtro de EMI | todos atendem | fuga do CY1 de 0,24 mA (limite ES1 de 0,5 mA da IEC 62368-1)<br>descarga das X a 60 V em 0,55 s (norma: 2 s) |
| 3. Retificador e barramento | atendem | C1 com 85 % da corrente eficaz nominal (componentes de baixa frequência e de 65 kHz somados em quadratura) |
| 4. Partida e VCC | atendem | exige o UC3845**B** (I<sub>start</sub> ≤ 0,5 mA) |
| 5. Oscilador e referência | atendem | — |
| 6. Chave e acionamento | Q1, R7, D3, R8 atendem<br>HS1 com ressalva | conferir a variante e a fixação do FK 224 no TO-220FP |
| 7. Sensor de corrente | atendem | — |
| 8. Grampo RCD | atendem | — |
| 9. Transformador | atende | medir o carretel e L<sub>p</sub> · B<sub>sat</sub> a 100 °C é extrapolado da curva de 80 °C |
| 10. Retificador de saída | atendem | — |
| 11. Filtro de saída | atendem | — |
| 12. Realimentação | **corrigido** | R14 4,7 kΩ → 1,5 kΩ, R19 2,74 kΩ → 866 Ω, C8 1 nF → 3,3 nF (seção 4.10) |

Houve duas mudanças na placa:

- Na realimentação mudaram só os valores, com o mesmo posicionamento e as mesmas trilhas.
- No RT1 mudou o *footprint*, para o passo de 7,8 mm do SL10 10003. O NTC ficou no mesmo lugar, o furo do terminal 2 subiu 2,8 mm sobre a trilha que já existia e o DRC continua 0/0.

As demais ressalvas dependem da peça comprada (FK 224, carretel do T1) ou da faixa de tensão do ensaio (soquete do fusível).

## 5. Simulação

### 5.1 Modelos e configuração

A simulação foi feita no LTspice, com os valores do cálculo, em dois conjuntos.

- **Lote principal (34 casos, listados na tabela 20).** As *netlists* são geradas por `03_Simulacao/gera_netlist.py` e rodadas em lote. As grandezas são extraídas automaticamente, por comandos `.meas` e pela releitura dos arquivos `.raw`. Os modelos foram ajustados aos datasheets:
  - UC3845 comportamental: oscilador 1,72/(R<sub>T</sub>C<sub>T</sub>), *latch* com D ≤ 50 %, comparador de 1 V com ganho (V<sub>COMP</sub> − 1,4)/3 e atraso de 150 ns, UVLO 8,4/7,6 V, I<sub>start</sub> de 0,5 mA (máximo), I<sub>CC</sub> de 11 mA (17 mA nos casos de verificação) e zener de 34 V.
  - MOSFET: modelo VDMOS do STP13N65M2 (mesmo *die* do STF13N65M2), com C<sub>iss</sub>, R<sub>g</sub> e V<sub>th</sub> do datasheet e R<sub>DS(on)</sub> corrigido para T<sub>j</sub> ≈ 72 °C (estimativa anterior, um pouco acima dos 67 °C atuais, o que deixa o modelo conservador).
  - Diodos com V<sub>F</sub>, C<sub>j</sub> e t<sub>rr</sub> de catálogo. TL431 e optoacoplador comportamentais.
  - Transformador linear, sem saturação (seção 2.4): L<sub>p</sub> = 299,4 µH, N<sub>p</sub>:N<sub>s</sub>:N<sub>aux</sub> = 30:5:7 e L<sub>lk</sub> = 2 %.

  As tabelas das seções 5.3 a 5.6 vêm deste lote.
- **Esquemático com os modelos dos fabricantes** (figura 15). Foi desenhado no LTspice a partir da *netlist* do KiCad, com os mesmos componentes, redes e pontos de teste da placa. Usa os modelos de D1 (ST), de D2, D4 e BR1 (Vishay), do TL431 (TI) e, da biblioteca do LTspice, do 1N4148 e do optoacoplador. Q1 e U1 continuam com os nossos modelos ajustados: os modelos oficiais (ST STF13N65M2 e TI UCC28C45, equivalente do UC3845) funcionam sozinhos, mas não convergem no circuito completo (seção 5.7). Foram rodados cinco casos: 90, 220 e 264 V~ em plena carga, 264 V~ com 5 % de carga e partida em 90 V~. As formas de onda desta seção (figuras 16 a 25) vêm deste esquemático.

<div class="rot">

![Figura 15 – Esquemático LTspice da fonte com os mesmos componentes e redes da placa (KiCad), organizado nos blocos da placa e com os pontos de teste TP1 a TP11 [S] (girado 90° para caber na página).](assets/lt_00_esquema_220V_rot.png)

</div>

### 5.2 Casos simulados

Cada caso tem um objetivo e uma janela de medição, definidos antes da simulação (tabela 20). A partida a frio é simulada em duas etapas. Primeiro, um modelo de pré-carga leva o VCC até o UVLO com o I<sub>start</sub> máximo. Depois, a tensão de *bulk* e a fase da rede desse instante passam para o modelo de comutação.

**Tabela 20 – Casos simulados e o que cada um verifica.**

| Grupo | Casos | O que verifica | Janela de medição |
|---|---|---|---|
| Regime permanente | 90/127/220/264 V~ × 10/50/100 % (12) | regulação, ondulação, esforços, perdas e rendimento | 2 últimos de 6 ciclos de rede |
| Carga leve | 5 % em 90 e 264 V~ (2) | VCC acima do UVLO com R13 = 47 Ω | 2 últimos de 6 ciclos de rede |
| Partida a frio | 90 e 264 V~ (2) | tempo de partida, VCC mínimo, sobretensão, I<sub>p</sub> e V<sub>ds</sub> | pré-carga até o UVLO + 100 ms |
| Degraus de carga | 50 ↔ 100 % em 90 e 264 V~ · CTR = 0,5 em 90 V~ (3) | desvio, tempo de retorno, ausência de oscilação | 70–120 ms (degraus em 80 e 100 ms) |
| Curto-circuito | 220 V~, de 60 a 380 ms (1) | aplicação, curto sustentado (hiccup) e recuperação | janelas separadas |
| Tolerâncias | C1 = 120 µF em 90 V~ · sem grampo em 264 V~ · L<sub>lk</sub> = 3 % em 264 V~ (3) | vale do *bulk* · V<sub>ds</sub> sem grampo · sensibilidade à dispersão | regime |
| Pré-carga | 90 e 264 V~ (2) | tempo até o UVLO com I<sub>start</sub> máximo | até VCC = 8,4 V |
| Verificação de componentes | curto em 264 V~: curto de 10 mΩ, de 50 mΩ, com R21 = 1 Ω ∥ L2 e com Schottky reverso no banco (4) · 264 V~ / 100 % e degraus com R21 (2) · 5 % de carga em 90 e 264 V~ e partida em 264 V~ com I<sub>CC</sub> = 17 mA (3) | tensão no dreno na aplicação do curto · alternativas de amortecimento · VCC com o consumo máximo do CI | como nos grupos correspondentes |
| Modelos dos fabricantes | 90/220/264 V~ × 100 %, 264 V~ × 5 %, partida em 90 V~ (5) | confirmação independente dos diodos, do TL431 e do opto · formas de onda nos pontos de teste | 1 ciclo de rede após 5 ms de acomodação (partida: 25 ms a partir do UVLO) |

### 5.3 Regime permanente

A tabela 21 compara, ponto a ponto, o cálculo da seção 4.4 com a simulação. A ondulação aparece de duas formas: a ondulação de comutação (20 períodos) e a excursão total em ciclos inteiros da rede. Em todos os 14 casos de regime, inclusive os de 5 % de carga, V<sub>o</sub> fica entre 12,067 e 12,079 V.

**Tabela 21 – Cálculo [C] × simulação [S] em regime permanente.**

{{regime}}

**Tabela 22 – Perdas e rendimento em plena carga [C] × [S].**

{{perdas}}

**Primário.** As figuras 16 e 17 mostram dois períodos de comutação em 220 e 264 V~:

- a corrente do primário sobe em rampa até ≈ 2,05 A (220 V~);
- enquanto o secundário conduz, o dreno fica no patamar V<sub>bulk</sub> + V<sub>r</sub>, e o grampo corta o pico da dispersão;
- depois da desmagnetização aparece a oscilação típica da MCD entre L<sub>p</sub> e a capacitância do dreno.

Em 264 V~ o dreno chega a 478 V (74 % de 650 V) com os modelos dos fabricantes e a 483 V no lote principal.

![Figura 16 – 220 V~, plena carga: tensão de dreno (TP2), grampo e bulk (TP1); corrente do primário e de dreno [S].](assets/lt_01_vds_ip_220V.png)

![Figura 17 – 264 V~, plena carga: os mesmos sinais; dreno máximo de 478 V [S].](assets/lt_02_vds_ip_264V.png)

**Comando e diodo de saída.** Na figura 18, o pico de borda na entrada em condução (descarga das capacitâncias) aparece em SW (TP3, sobre R<sub>sense</sub>). Em CS (TP8, depois do filtro R11/C3) ele fica atenuado e não encerra o pulso antes da hora. Na figura 19, a corrente de D1 zera antes do novo ciclo (MCD). A tensão reversa em D1 chega a 75 V em 220 V~ (87 V em 264 V~), com a oscilação amortecida pelo RC R15/C9.

![Figura 18 – Gate (TP4) e saída do U1; tensão no R<sub>sense</sub> antes (SW, TP3) e depois (CS, TP8) do filtro, 220 V~ [S].](assets/lt_03_gate_cs_220V.png)

![Figura 19 – Corrente e tensão no diodo de saída D1 (modelo ST), 220 V~: MCD e tensão reversa de 75 V (V<sub>RRM</sub> = 150 V) [S].](assets/lt_04_diodo_d1_220V.png)

**Saída e entrada.** A figura 20 mostra, ao longo de um ciclo da rede, a saída medida entre TP10 e TP11, a tensão sobre C10–C12 (antes do pós-filtro) e a corrente na carga. Em 220 V~, V<sub>o</sub> = 12,049 V, com 3,2 mV de ondulação de comutação. A figura 21 mostra C1 em 90 V~ / 50 Hz: vale de 103,4 V e ondulação de 20,5 V, próximos do cálculo da seção 4.3 (vale calculado na tabela 22).

![Figura 20 – Saída (TP10–TP11), tensão sobre C10–C12 e corrente na carga, 220 V~ [S].](assets/lt_05_vo_ripple_220V.png)

![Figura 21 – Tensão em C1 (TP1) e corrente da rede em 90 V~ / 50 Hz, plena carga [S].](assets/lt_07_bulk_90V.png)

**Análise.** A tensão de saída fica entre 12,067 e 12,079 V em toda a faixa (regulação de linha e carga < 0,1 %). Em plena carga a corrente de pico do primário difere -3,4 % da teoria (limiar efetivo do comparador e atraso do filtro), I<sub>s,pk</sub> +9,4 %, I<sub>s,rms</sub> -10,0 % (a teoria integra o triângulo ideal no vale de V<sub>bulk</sub>) e V<sub>ds</sub> -4,7 % em 264 V (grampo real abaixo de 1,8·V<sub>r</sub>).

Fora de ±10 % ficam a corrente eficaz do secundário em quase todos os pontos e, com 10 e 50 % de carga, V<sub>ds</sub> e I<sub>s,pk</sub> (a tabela 27 lista os pontos). Em todos esses casos a simulação dá **menos** que o cálculo, ou seja, o desvio é a favor da segurança. A explicação está nas hipóteses do cálculo:

- I<sub>s,rms</sub>: o cálculo integra o triângulo ideal no vale de V<sub>bulk</sub>, o pior caso;
- V<sub>ds</sub>: o cálculo fixa o grampo em 1,8·V<sub>r</sub>, mas com pouca carga há menos energia de dispersão e o grampo fica mais baixo;
- I<sub>s,pk</sub> com 10 % de carga: mesma origem (triângulo ideal).

O rendimento simulado em 220 V~ / 3 A é 84,6 % (meta 85 %, cálculo 82,8 %). As maiores perdas são as do diodo (1,97 W) e do grampo (1,35 W), como previa o orçamento da seção 4.11.

**Carga leve e VCC.** O VCC mínimo simulado depende da carga:

- 5 % de carga: 12,2 V em 90 V~ e 12,5 V em 264 V~;
- 10 % de carga: 13,8–14,0 V;
- plena carga: 16,2–16,3 V.

Todos ficam pelo menos 3 V acima do UVLO de desligamento (7,6 V), o que confirma a tabela 11. A figura 22 mostra a operação com 5 % de carga em 264 V~: pulsos curtos, COMP em ≈ 1,65 V e VCC médio de 12,5 V, mantido pelo auxiliar.

![Figura 22 – 5 % de carga em 264 V~: pulsos curtos, COMP e VCC mantido pelo auxiliar [S].](assets/lt_08_carga_leve_264V.png)

### 5.4 Transitórios: partida e degraus de carga

**Partida.** Na partida a frio em 264 V~ o dreno chega a 517 V, abaixo dos 552 V adotados para transitórios (85 % de 650 V), e a saída não tem sobretensão. A figura 23 mostra a partida em 90 V~ a partir do instante em que o UVLO liga:

- a saída chega a 11,4 V em 8,1 ms (8,7 ms no lote principal);
- depois ela se aproxima de 12 V devagar, no ritmo do integrador do compensador (R18·C14 = 21,5 kΩ × 270 nF ≈ 5,8 ms), e chega a 11,96 V no fim da janela de 25 ms, sem sobretensão;
- o VCC desce só até 8,35 V antes de o auxiliar assumir;
- o COMP satura e a corrente de pico fica no limite do CI (3,07 A).

**Degraus de carga.** Nos degraus aplicados nos dois sentidos, o desvio da saída é de até 108 mV com o optoacoplador nominal e de até 196 mV com CTR = 0,5, sem oscilação (tabela 23 e figura 13). Os tempos de retorno estão na tabela 23.

**Malha em regime.** A figura 24 mostra o REF do TL431 em 2,5 V e o COMP em ≈ 3,22 V, em 220 V~.

**Tabela 23 – Transitórios [S].**

{{transitorios}}

![Figura 23 – Partida em 90 V~, plena carga, a partir do UVLO: saída, VCC e VREF, COMP e corrente do primário [S].](assets/lt_06_partida_90V.png)

![Figura 24 – Malha de realimentação em 220 V~: COMP (TP7), REF do TL431 e catodo do TL431 / anodo do LED, contra SGND [S].](assets/lt_09_malha_220V.png)

### 5.5 Curto-circuito na saída

Em 220 V~, o curto é aplicado em 60 ms e mantido até 380 ms (tabela 24 e figura 10, na seção 4.9). O resultado é dividido em quatro janelas.

- **Antes do curto**, em regime, a corrente de dreno chega a 2,10 A.
- **Aplicação** (primeiros 2 ms, 130 pulsos de comando). A corrente do primário sobe em degraus, ciclo após ciclo, até 8,21 A, quase quatro vezes o regime. I(D1) chega a 58 A e V<sub>ds</sub> a 570 V, abaixo do limite de 585 V adotado para falha (90 % de 650 V). No modelo linear esse pico de corrente equivale a 0,67 T, acima de B<sub>sat</sub> = 0,39 T: o núcleo real saturaria. O efeito é explicado no ponto de atenção da seção 4.9.
- **Curto sustentado.** A limitação ciclo a ciclo segura a corrente de dreno em 3,49 A (0,29 T, abaixo de B<sub>sat</sub>). O comando passa a pular ciclos (frequência média de 46 kHz). D1 conduz 15,7 A eficazes e dissipa 9,8 W. O VCC, que estava em 16,3 V, cai até 7,60 V, e o CI **desliga por UVLO** 230 ms após o início do curto. Ele fica desligado 127 ms, enquanto R<sub>start</sub> recarrega C<sub>VCC</sub>. O cálculo previa 165 ms e 133 ms. A recarga quase coincide, porque depende só de R<sub>start</sub>. O tempo até o UVLO é maior na simulação porque o consumo do CI no modelo é menor: 11 mA mais a carga do *gate*, que diminui quando o comando pula ciclos, contra ≈ 14,2 mA no cálculo.
- **Recuperação.** O curto foi removido em 380 ms, com o CI ainda desligado. O CI religou em 417 ms, e a saída voltou a 11,4 V 45,8 ms após a remoção, pela partida normal e sem sobretensão.

Em 264 V~, o mesmo transitório leva o dreno a 644 V com o curto ideal de 10 mΩ e a 508 V com um curto de 50 mΩ. A análise e a decisão sobre esse caso estão na seção 5.9 (ressalva 1).

**Tabela 24 – Curto-circuito em 220 V~ por janelas [S].**

{{curto}}

### 5.6 Tolerâncias e casos sem proteção

Três casos testam a sensibilidade do projeto (tabela 23):

- **C1 = 120 µF (−20 %)**, 90 V~: o vale do *bulk* fica em 99,5 V e a saída continua regulada.
- **L<sub>lk</sub> = 3 %**, 264 V~: o dreno chega a 498 V, ainda abaixo de 520 V (80 % de 650 V).
- **Sem o grampo RCD**, 264 V~: o dreno chegaria a 856 V (figura 8, seção 4.6), acima da classe do MOSFET. Isso confirma a necessidade do *snubber* exigido no enunciado.

### 5.7 Teoria × simulação × modelos dos fabricantes

A tabela 25 compara, em 220 V~ e plena carga, o cálculo, o lote principal (modelos ajustados) e o esquemático com os modelos dos fabricantes. A tabela 26 resume os demais casos. A diferença indicada é entre os modelos dos fabricantes e o lote principal.

**Tabela 25 – 220 V~, plena carga: teoria [C] × simulação com modelos ajustados [S] × simulação com modelos dos fabricantes [S].**

| Grandeza | Teoria | Modelos ajustados | Modelos dos fabricantes | Diferença | Comentário |
|---|---|---|---|---|---|
| V<sub>o</sub> média (V) | 12,044 | 12,068 | 12,049 | −0,2 % |  |
| V<sub>o</sub> pico a pico, comutação (mV) | 2,6 | 5,2 | 3,2 | −38,8 % | pós-filtro L2–C13 |
| V<sub>ds</sub> máxima (V) | 445 (grampo, L<sub>lk</sub> 2 %) | 423 | 418 | −1,2 % | UF4007 da Vishay com recuperação reversa: parte da energia volta ao dreno |
| I<sub>p</sub> de pico (A) | 2,12 | 2,07 | 2,05 | −0,8 % |  |
| I<sub>p</sub> eficaz (A) | 0,456 | 0,448 | 0,454 | +1,4 % |  |
| I<sub>s</sub> de pico (A) | 12,7 | 13,7 | 16,0 | +17,0 % | pico curto no início da condução de D1 (C<sub>j</sub> do modelo ST com a dispersão) |
| I<sub>s</sub> eficaz (A) | 5,42 | 4,87 | 4,89 | +0,4 % |  |
| Tensão reversa de D1 (V) | 63,2 (sem oscilação) | 73,6 | 74,8 | +1,7 % |  |
| P<sub>in</sub> (W) | 43,50 | 43,04 | 43,22 | +0,4 % |  |
| P<sub>o</sub> (W) | 36,00 | 36,41 | 36,30 | −0,3 % |  |
| Rendimento (%) | 82,8 | 84,6 | 84,0 | −0,6 p.p. |  |
| Perda no MOSFET (W) | 1,14 | 0,75 | 0,74 | −2,2 % |  |
| Perda em D1 (W) | 2,04 | 1,97 | 2,06 | +4,3 % | V<sub>F</sub> do modelo ST, igual ao do cálculo |
| Perda no grampo RCD (W) | 2,02 | 1,35 | 1,20 | −11,2 % | o cálculo fixa V<sub>c</sub> = 1,8·V<sub>r</sub> e L<sub>lk</sub> = 2 % |
| V<sub>bulk</sub> mínima (V) | 300,3 | 298,7 | 298,3 | −0,1 % |  |

**Tabela 26 – Demais casos: modelos ajustados / modelos dos fabricantes [S] (V<sub>ds</sub> com o cálculo à frente).**

| Caso | V<sub>o</sub> (V) | V<sub>ds</sub> máx. (V): [C] / ajust. / fabr. | I<sub>s</sub> eficaz (A) | V reversa D1 (V) | VCC mín. (V) | η (%) |
|---|---|---|---|---|---|---|
| 90 V~, 100 % | 12,067 / 12,049 | 261 / 248 / 242 | 4,88 / 4,91 | 38 / 39 | 16,2 / 16,0 | 82,0 / 81,6 |
| 220 V~, 100 % | 12,068 / 12,049 | 445 / 423 / 418 | 4,87 / 4,89 | 74 / 75 | 16,3 / 16,0 | 84,6 / 84,0 |
| 264 V~, 100 % | 12,069 / 12,050 | 507 / 483 / 478 | 4,87 / 4,89 | 86 / 87 | 16,3 / 16,0 | 84,0 / 83,3 |
| 264 V~, 5 % | 12,079 / 12,051 | 449 / 449 | 0,47 / 0,47 | 85 / 86 | 12,5 / 12,4 | 41,9 / 39,2 |

![Figura 25 – Comparação entre os modelos dos fabricantes (linha contínua) e os modelos ajustados (tracejado): tensão de dreno, corrente do primário e corrente do secundário refletida, em 220 e 264 V~ [S].](assets/lt_10_comparacao_modelos.png)

**Análise.** Os modelos dos fabricantes confirmam o lote principal:

- tensões, correntes eficazes, perdas e rendimento ficam a poucos por cento;
- a saída regula em ≈ 12,05 V nas três tensões de rede e com 5 % de carga;
- a comutação fica em 64,7 kHz, em MCD em todos os casos.

As diferenças vêm dos modelos dos diodos:

- **D1 (Schottky da ST)** tem C<sub>j</sub> maior. Isso cria um pico curto e oscilante no início da condução de D1 (I<sub>s</sub> de pico maior), quase sem mudar a corrente eficaz e a perda.
- **D2 (UF4007 da Vishay)** tem recuperação reversa, que baixa alguns volts o pico do dreno e a perda no grampo.
- **U2 (TL431 da TI)** regula mais perto da teoria.

Os picos de corrente são as grandezas que mais diferem. Em 90 V~, I<sub>p</sub> de pico fica em 2,34 A, contra 2,05 A no lote principal, ainda abaixo do limite mínimo de corrente do CI (2,65 A). Nenhuma decisão de projeto muda.

**Limitação.** O MOSFET e o UC3845 continuam com os modelos ajustados aos datasheets, porque os oficiais não convergem no circuito completo: o da ST diverge na oscilação do dreno em MCD, e o da TI trava o passo de tempo no início. Essa parte, portanto, não é uma verificação independente. O modelo da TI foi conferido sozinho: UVLO, frequência e razão cíclica máxima são iguais aos do modelo ajustado.

### 5.8 Verificação dos critérios de projeto

A tabela 27 confronta cada critério da seção 1.2 com o resultado e indica a situação. Os itens que não atendem plenamente estão explicados no texto:

- desvios entre cálculo e simulação: seção 5.3;
- rendimento, comparado com a meta e com o orçamento de perdas: seções 4.11 e 5.3;
- V<sub>ds</sub> na aplicação do curto em 264 V~: seção 5.9, ressalva 1.

**Tabela 27 – Verificação dos critérios de projeto.**

{{criterios}}

### 5.9 Verificação de componentes pela simulação

Esta verificação confronta cada componente de potência e de controle com o seu datasheet, usando as grandezas da simulação: tensão de pico, corrente de pico, média e eficaz, potência e temperatura de junção. Os casos do lote principal foram relidos a partir dos arquivos `.raw` (`03_Simulacao/verificacao/verifica_b1.py` e `resumo_b1.py`), com A<sub>e</sub> e A<sub>mín</sub> do transformador final. Os pontos que ficaram em aberto foram simulados de novo (grupo "Verificação de componentes" da tabela 20).

Os critérios de margem são:

- tensão ≤ 80 % da nominal em regime (Aula 03);
- tensão ≤ 85 % em transitórios, como a partida (Aula 03);
- tensão ≤ 90 % em falha, 585 V no MOSFET (Aula 03);
- T<sub>j</sub> ≤ 125 °C com T<sub>a</sub> = 40 °C (Aula 02).

**Tabela 28 – Verificação de componentes: cálculo [C] × simulação [S] × datasheet.**

| Grandeza | Calculado [C] | Simulado [S] | Limite do datasheet | Margem (uso) | Situação |
|---|---|---|---|---|---|
| Q1 – V<sub>DS</sub> em regime, 264 V~ (L<sub>lk</sub> 2 % / 3 %) | 507 / 523 V | 483 / 498 V | 650 V; critério 80 % = 520 V | 77 % | **OK** |
| Q1 – V<sub>DS</sub> na partida a frio, 264 V~ | 523 V (grampo a 3 %) | 519 V | transitório: 85 % = 552 V | 80 % | **OK** |
| Q1 – V<sub>DS</sub> na aplicação do curto, 220 V~ | — | 570 V | falha: 90 % = 585 V | 88 % | **OK** |
| Q1 – V<sub>DS</sub> na aplicação do curto, 264 V~ | — | 644 V (curto de 10 mΩ); 633 V com R21 = 1 Ω ∥ L2; 508 V (curto de 50 mΩ); 578 V (Schottky reverso no banco) | falha: 90 % = 585 V | 99 % / 97 % / 78 % / 89 % | **FALHA** com curto ideal (R21 não resolve); ensaio em 264 V~ condicionado à medição em 220 V~ |
| Q1 – I<sub>D</sub> de pico (regime / curto 220 V~ / curto 264 V~ sem e com R21) | 2,12 A | 2,07 / 8,20 / 8,64 e 8,31 A | I<sub>DM</sub> 40 A | 22 % | **OK** |
| Q1 – I<sub>D</sub> eficaz (90 V~, C1 −20 %) | 0,77 A | 0,71 A | 6,3 A a T<sub>C</sub> = 100 °C | 11 % | **OK** |
| Q1 – V<sub>GS</sub> (máx. / mín.) | ≈ 14 V | +15,0 / -8,3 V | ±25 V | 60 % | **OK** |
| Q1 – perdas e T<sub>j</sub> (T<sub>a</sub> = 40 °C; R<sub>θJC</sub> 5 + R<sub>θCS</sub> 1 + R<sub>θSA</sub> 18 °C/W) | 1,14 W → 67 °C | 0,94–1,00 W | T<sub>j</sub> 150 °C; meta 125 °C | 58 °C abaixo da meta | **OK** |
| D1 – tensão reversa de pico (264 V~; L<sub>lk</sub> 3 %) | 74 V | 89 V | V<sub>RRM</sub> 150 V; 80 % = 120 V | 59 % | **OK** |
| D1 – I<sub>F</sub> de pico (regime / aplicação do curto, < 1 ms) | 12,7 A | 13,9 / 57,8 A | I<sub>FSM</sub> 180 A (10 ms) | 32 % | **OK** |
| D1 – I<sub>F</sub> médio / eficaz (regime; curto sustentado) | 3,00 / 5,42 A | 3,02 / 4,88 A; 13,1 / 15,7 A | 20 A / 30 A | 66 % / 52 % | **OK** |
| D1 – perdas e T<sub>j</sub> (R<sub>θJC</sub> 1,3 + mica 1,5 + R<sub>θSA</sub> 18 °C/W) | 2,04 W → 82 °C | 1,97 W | T<sub>j</sub> 175 °C; meta 125 °C | 43 °C abaixo da meta | **OK** |
| T1 – B em regime (A<sub>e</sub> = 122 mm² / A<sub>mín</sub> ≈ 98 mm²) | 0,17 T | 0,17 / 0,21 T | B<sub>sat</sub> ≈ 0,39 T a 100 °C (IP12R) | 54 % | **OK** |
| T1 – B no limite de corrente (A<sub>e</sub> / A<sub>mín</sub>) | 0,31 / 0,38 T | 0,31 / 0,38 T | 0,39 T a 100 °C | 98 % | **OK** (folga pequena na A<sub>mín</sub> estimada): ensaio de saturação a quente |
| T1 – MCD no pior caso (D + D<sub>2</sub>, 90 V~, C1 −20 %) | 0,94 | 0,920; tempo morto 1,24 µs | < 1 | 8,0 % do período | **OK** |
| R5/R6 – potência por resistor (regime / limite de corrente) | 1,01–1,31 / 3,02 W | 0,84 W; 1,16 W no curto | 3 W a 70 °C (PR03) | 28 % / 101 % | **OK** em regime; **ATENÇÃO** em sobrecarga prolongada |
| C2 / D2 – tensão (grampo; reversa em D2) | 153 V / ≤ 590 V | 267 V (curto) / 642 V | 630 V / 1000 V | 42 % / 64 % | **OK** |
| R15 – potência do RC de D1 (264 V~) | 0,85 W | ≈ 0,77 W (estimada) | 2 W (PR02) | 42 % | **OK** |
| C1 – corrente eficaz (100 Hz + 65 kHz, 90 V~) | 0,80 A (só 100 Hz) | 0,97 A → 0,85 A equiv. em 120 Hz | 1,03 A (120 Hz, 105 °C) | 82 % | **OK** |
| C1 – vale de V<sub>bulk</sub> (90 V~, 50 Hz; C1 nominal / −20 %) | 104,1 V | 103,8 / 99,6 V | ≥ 94,6 V (premissa do T1) | — | **OK** |
| RT1 – energia na partida a frio (264 V~; C1 +20 %) | 10,5 / 12,5 J | — | 17 J (SL10 10003) | 61 %–74 % | atende (o SL10 10002, de 10 J, não atendia) |
| C10–C12 – corrente eficaz por capacitor | 1,50 A | 1,28 A (1,44 A na partida) | 2,25 A (ZLH 10 × 23) | 67 % | **OK** |
| L2 – corrente média (regime) | 3,0 A | 3,02 A | I<sub>DC</sub> 3,6 A (ΔT 20 °C) | 84 % | **OK** |
| U1 – VCC mínimo com 5 % de carga (I<sub>CC</sub> 11 mA / 17 mA) | 9,4 V (I<sub>CC</sub> máx.) | 11,3 / 11,4 V | UVLO desliga em 7,0–8,2 V | 3,2 V acima de 8,2 V | **OK** |
| U1 – pico de borda no CS após o filtro × nível de corte (264 V~, 10 % / 5 %) | τ = 100 ns | 0,097 V × 0,130 / 0,087 V | pico < nível de corte | 75 % (10 %) | **OK** em 10 %; **ATENÇÃO** em 5 % (bancada) |
| U3 – CTR do optoacoplador (margens da malha) | CTR 0,5–1,6: MG ≥ 9 dB | degraus sem oscilação | rank A: 0,8–1,6 (rank B: até 2,6) | MG com rank B: 4,9 dB | **OK** com rank A |

**Conclusões.** Em regime permanente, em toda a faixa de 90–264 V~ e de 5 a 100 % de carga, todos os componentes ficam dentro dos limites do datasheet com folga:

- o dreno usa no máximo 77 % de 650 V (com L<sub>lk</sub> = 3 %);
- D1 usa 59 % de 150 V;
- o núcleo trabalha com 0,17–0,21 T (A<sub>e</sub>/A<sub>mín</sub>);
- as junções ficam em 67 °C (Q1) e 82 °C (D1), estimadas com as perdas do cálculo, maiores que as simuladas. Foram usados R<sub>θJC</sub> = 5 °C/W no STF13N65M2 em TO-220FP (datasheet) e R<sub>θCS</sub> ≈ 1,5 °C/W na mica de D1.

Com o consumo máximo do UC3845 (17 mA) e 5 % de carga, o VCC fica em 11,4 V em 90 V~ e 11,9 V em 264 V~. Na partida em 264 V~ o VCC afunda até 8,28 V (contra 8,32 V com 11 mA), acima do UVLO.

**Ressalvas.** Cada item traz o problema, o número que o mostra e o que foi feito. Os itens 3 e 4 já foram resolvidos no projeto. Os demais dependem de ensaio na bancada.

1. **Curto-circuito em 264 V~ (em aberto: ensaio condicionado).**
   - *Problema:* com o curto ideal de 10 mΩ, a corrente em degraus chega a 8,64 A e o dreno a <b>644 V (99 % de 650 V)</b>, acima do critério de falha (585 V).
   - *Causa:* o banco C10–C12 descarrega pelo L2 no curto. A tensão do banco fica negativa (-2,47 V) e o núcleo não se desmagnetiza.
   - *Alternativas avaliadas:* um resistor de 1 Ω em paralelo com L2, para amortecer esse laço, **não resolve** (633 V, com o banco em -2,33 V, figura 11). A impedância característica do laço, √(L2/C) = √(3,3 µH / 3000 µF) ≈ 33 mΩ, é muito menor que 1 Ω, por isso o resistor não foi adotado. Um Schottky reverso sobre o banco (anodo em SGND) limita o dreno a 578 V e fica como alternativa.
   - *Caso realista:* com um curto de 50 mΩ, mais próximo da chave e dos fios da bancada, não há escada: 508 V e 3,31 A.
   - *Decisão:* na bancada o curto é feito primeiro em 127 V~ e em 220 V~. O ensaio em 264 V~ só é liberado se o dreno medido na aplicação do curto em 220 V~ ficar ≤ 520 V.
2. **Saturação no limite de corrente (em aberto: ensaio do transformador).**
   - *Problema:* com o E-30/15/14 (A<sub>mín</sub> ≈ 98 mm², estimada), B chega a 0,38 T no limite máximo de corrente (3,73 A). Fica abaixo dos 0,39 T adotados a 100 °C, mas com pouca folga (figura 6).
   - *Decisão:* o transformador é ensaiado a quente com a rampa de corrente até ≥ 3,8 A. Se a rampa curvar antes de 3,7 A, R9/R10 passam de 0,68 Ω para 0,75 Ω, o que baixa o limite de corrente.
3. **NTC de partida (resolvida).**
   - *Problema:* a partida a frio em 264 V~ exige 10,5 J (12,5 J com C1 +20 %), acima dos 10 J do SL10 10002 previsto antes.
   - *Decisão:* o RT1 passou a ser o **SL10 10003 (17 J)**, com *footprint* de passo 7,8 mm (apêndice A).
   - *Cuidado que fica:* ele trabalha quente (≈ 1,1 W estimado em 90 V~ a plena carga) e esfria com constante térmica de 30 s (≈ 1,5 min para voltar ao frio). Religar logo após desligar dá uma corrente de energização maior, limitada pela resistência da rede e do fusível.
4. **Optoacoplador (resolvida).**
   - *Problema:* com os valores anteriores (R14 = 4,7 kΩ, R19 = 2,74 kΩ, C8 = 1 nF), a folga do LED (corrente disponível ÷ corrente necessária com o CTR mínimo do rank A) era 0,56. Com um opto desses a saída sairia de regulação em carga leve (seção 4.10).
   - *Decisão:* na verificação por bloco, **R14 passou a 1,5 kΩ, R19 a 866 Ω e C8 a 3,3 nF**, escalados juntos para não mudar a malha. A folga passou a 1,32, e a saída em 264 V~ com 5 % de carga ficou em ≈ 12,05 V (tabela 26).
   - *Cuidado que fica:* a malha foi projetada para CTR de 0,5 a 1,6. O LTV-817M é comprado no rank A (80–160 %). Com o rank B (até 260 %) a margem de ganho cairia para 4,9 dB, abaixo de 6 dB.
5. **Carga leve (em aberto: ensaio na bancada).**
   - *Pico de borda no CS:* em 264 V~, o pico de borda no CS depois do filtro (0,097 V) fica abaixo do nível de corte com 10 % de carga (0,130 V), mas passa do nível de corte com 5 % de carga (0,087 V). Se a bancada mostrar pulsos truncados, C3 passa de 100 pF para 220 pF.
   - *VCC com I<sub>CC</sub> = 17 mA:* numa primeira rodada, com 17 mA desde t = 0, o sobressinal inicial deixou o CI sem pulsos por ≈ 40 ms e levou o VCC ao UVLO (a fonte reinicia sozinha). Isso é um artefato da condição inicial, mas o ensaio de degrau 100 → 5 % em 90 V~ verifica esse caso. Se o VCC medido ficar abaixo de 9 V, R13 passa de 47 Ω para 33 Ω e o ensaio de curto é repetido.
6. **Rendimento (aceito).**
   - *Problema:* o rendimento simulado em 220 V~ é 84,6 %. O modelo não tem as perdas no núcleo nem a resistência real do L2, estimadas em ≈ 0,5 W.
   - *Número:* somando essas perdas, η ≈ P<sub>o</sub>/(P<sub>in</sub> + 0,5 W) = 36,41/(43,04 + 0,5) = 83,6 %, coerente com o cálculo (82,8 %).
   - *Situação:* a meta interna de 85 % não é atingida. O enunciado não fixa rendimento.
## 6. Esquemático e placa de circuito impresso

Com os componentes definidos e verificados nas seções 4 e 5, o projeto passa para o KiCad: primeiro o esquemático, depois a placa.

### 6.1 Esquemático

O esquemático está na figura 26 (`04_KiCad/fonte_flyback_12V3A.kicad_sch`). Ele tem 54 componentes elétricos, 2 dissipadores FK 224, 11 pontos de teste e 4 furos de fixação. O ERC terminou com 0 violações (`erc.json`, 2026-11-29). O *netlist*, a lista de materiais, a ficha do transformador e o esquemático LTspice da figura 15 saem do mesmo arquivo. Por isso os quatro descrevem a mesma ligação.

<div class="rot">

![Figura 26 – Esquemático completo da fonte (KiCad 10), girado 90° para caber na página.](assets/esquematico_B1_rot.png)

</div>

### 6.2 Tecnologia da placa

Na etapa de planejamento (Aula 08, slide 4) escolhemos placa de **face simples em fenolite FR-2 de 1,6 mm**, **110 × 100 mm**. O cobre de 35 µm fica só na face inferior, todos os componentes são PTH e não há máscara de solda (a placa é estanhada ou envernizada depois da corrosão). É a tecnologia de menor custo e a que pode ser produzida no laboratório. Ela tem três consequências, tratadas a seguir:

- as distâncias entre condutores são as de placa **sem revestimento**
- não há camada para um plano de terra
- não há vias: um cruzamento só pode ser feito por *jumper* de fio na face de componentes.

A placa não cabe em 100 × 100 mm sem violar as distâncias de alta tensão. A coluna de entrada precisa de duas fileiras (≈ 25 mm), e ainda é preciso acomodar a barreira de 6,4 mm, os dois dissipadores FK 224 (25 mm cada) e C1 de Ø 18 mm.

### 6.3 Distâncias e larguras de trilha

As distâncias seguem a **IPC-2221B, tabela 6-1, coluna B2** (condutores externos sem revestimento, até 3050 m de altitude), apresentada na Aula 08 (slide 60). A isolação entre primário e secundário segue duas normas:

- **IEC 62368-1**: isolação reforçada para 250 V eficazes, grau de poluição 2, material do grupo IIIb (caso do fenolite)
- **IEC 60664-1**: uma fenda de pelo menos 1 mm na placa interrompe a linha de fuga.

A tabela 29 traduz essas normas em classes de rede do KiCad. A distância exigida entre duas redes é a maior das duas classes. Todas as regras estão no arquivo `fonte_flyback_12V3A.kicad_dru`, de modo que o DRC verifica a placa inteira. O roteador usa 0,1 mm de folga sobre esses valores.

**Tabela 29 – Distâncias adotadas por classe de rede [CAD].**

| Classe | Redes | Tensão de trabalho | IPC-2221B B2 | Adotado | Observação |
|---|---|---|---|---|---|
| Sinais (Default) | UC3845, *gate*, CS, VCC, VREF, realimentação | 0–30 V | 0,05–0,1 mm | **0,4 mm** | 0,4 mm pelo processo de corrosão do fenolite |
| MV | auxiliar, secundário de potência | 31–100 V | 0,6 mm | **0,6 mm** | auxiliar: +16,9 V no patamar e ≈ −87 V com Q1 conduzindo (373 V × 7/30) · secundário: até 86 V de pico reverso |
| HV | rede, *bulk*, grampo | 301–500 V (pico de 264 V~ = 373 V) | 2,5 mm | **2,5 mm** | o catodo de D2 (grampo) acompanha o pico do dreno: 483 V em regime · também ≥ 2,0 mm até a borda da placa |
| DRAIN | dreno do MOSFET | 483 V em regime · 570 V no curto simulado em 220 V~ | 2,5 mm + 0,005 mm/V acima de 500 V | **2,8 mm** (equivale a 560 V) | exceção só na área dos terminais do próprio TO-220 (passo fixo de 2,54 mm) |
| Primário–secundário | toda rede do primário × toda rede do secundário | 250 V~, isolação reforçada | IEC 62368-1 (PD2, grupo IIIb) | **6,4 mm** | fendas de 1,2 mm sob Y1 + T1 e sob o optoacoplador (IEC 60664-1) |

A regra do dreno merece uma conta. Os 2,8 mm adotados valem para 560 V: 2,5 + 0,005 × (560 − 500) = 2,8 mm. O curto simulado em 220 V~ chega a 570 V, e o limite adotado para falha é 585 V (90 % de 650 V), que pediria 2,5 + 0,005 × (585 − 500) = 2,93 mm. As menores distâncias medidas do dreno, 2,96 e 3,02 mm (tabela 30), atendem também esse valor, mas o DRC só garante os 2,8 mm. O curto ideal em 264 V~ (seção 5.9) fica fora dessa conta e só é ensaiado nas condições da seção 8.

A tabela 30 traz as menores distâncias medidas na placa roteada (`04_KiCad/mede_layout.py`). Na área dos terminais do TO-220 o próprio encapsulamento tem 0,54 mm entre ilhas. Ali as trilhas saem a ≥ 0,8 mm e passam a 2,8 mm fora dessa área.

**Tabela 30 – Menores distâncias medidas por par de classes [CAD].**

| Par de classes | Medido (mm) | Mínimo (mm) | Situação |
|---|---|---|---|
| Primário × secundário | 7,50 | 6,40 | atende |
| Dreno × alta tensão | 2,96 | 2,80 | atende |
| Dreno × sinal | 3,02 | 2,80 | atende |
| Dreno × *gate* na saída dos pinos do TO-220 (área `pinos_Q1`) | 0,80 | 0,80 | atende (exceção do encapsulamento) |
| Alta tensão × alta tensão | 2,59 | 2,50 | atende |
| Alta tensão × MV | 3,48 | 2,50 | atende |
| Alta tensão × sinal (*bulk* × malha de terra do controle, junto a R3) | 2,50 | 2,50 | atende, no limite. Valor da geometria exata do KiCad, conferido pelo DRC. O `mede_layout.py` aproxima as ilhas por retângulos e dá 2,47 mm |
| MV × sinal | 0,78 | 0,60 | atende |
| Sinal × sinal | 0,50 | 0,40 | atende |

As larguras mínimas seguem a IPC-2221B (camada externa, 35 µm, elevação ≤ 20 °C, Aula 08, slide 61):

- 1,2 mm no dreno, no SW e na entrada da rede
- 1,5 mm no *bulk* e no retorno de potência do primário
- 2,0–3,0 mm no secundário de potência, com 1,4 mm só nos pescoços de poucos milímetros junto aos pinos de D1
- 0,8 mm no *gate* e no VCC
- 0,5 mm nos sinais.

O cobre adere menos ao fenolite que ao FR-4. Por isso as **ilhas têm no mínimo 2,0 mm**, com anel ≥ 0,3 mm. As exceções são os encapsulamentos de passo fixo: DIP-8 do UC3845 e DIP-4 do optoacoplador (1,6 mm), TO-220 de D1 (1,8 mm) e TO-92 do TL431 (1,5 mm). O optoacoplador LTV-817M, de terminais de 400 mil, tem 8,6 mm entre as ilhas do LED e as do transistor. Isso dá os 6,4 mm entre primário e secundário sem exceção na regra.

### 6.4 Retornos e aterramento

Em face simples, um plano de terra que preenchesse os espaços livres não seria um plano de referência. Ele ficaria recortado pelas trilhas, a corrente comutada do primário passaria por baixo do controle e o cobre reduziria as distâncias de isolação. Seguimos a regra da Aula 08 (slide 26): terra de sinal separado do terra de potência, **unidos em um único ponto**, sem laços. Seguimos também a seção de layout do datasheet do UC3845 (Aula 08, slide 34):

- **Potência só com trilhas largas em estrela, sem preenchimento de cobre.** A entrada, o barramento, a chave e a saída não têm malha de terra.
- **Estrela do primário no lado frio do R<sub>sense</sub>** (terminal 2 de R10). Ali chegam, por trilhas separadas, o negativo de C1 e da ponte, o retorno do auxiliar e a trilha única do terra de sinal. Assim a corrente pulsada do MOSFET não percorre o terra do UC3845, e o pino CS mede só a tensão de R<sub>sense</sub>.
- **Estrela do secundário no negativo de C13**, o capacitor de saída. O divisor do TL431 mede a tensão onde a carga a recebe (ligação Kelvin), sem a queda das trilhas de potência.
- **Preenchimento de cobre só sob o controle e sob a realimentação.** Uma área de terra de sinal fica sob o UC3845 e seus passivos: C<sub>T</sub>, filtros do CS e do COMP e desacoplamentos junto aos pinos 7 (VCC) e 8 (VREF) (Aula 08, slide 33). Outra fica sob o TL431 e o divisor. O roteador proíbe o terra de potência dentro dessas áreas, e cada uma se liga à estrela por uma só trilha.

### 6.5 Posicionamento, laços de comutação e jumpers

O laço C1 → T1 → Q1 → R<sub>sense</sub> → C1 conduz a corrente pulsada do primário e é o que mais irradia. Por isso:

- C1 fica ao lado de T1, e Q1 entre os dois
- o dreno de Q1 vai ao pino 3 do transformador em linha reta, com 13,9 mm (a rede de dreno inteira, com o ramo do grampo, tem 29,8 mm)
- R<sub>sense</sub> fica junto ao *source* de Q1, sob o dissipador
- o grampo RCD fica junto a T1, e o laço do secundário (T1 → D1 → C10–C12) também é curto.

O UC3845 fica abaixo de Q1, longe do transformador, com *gate* (20,7 mm) e CS (14,6 mm, com o filtro de 1 kΩ / 100 pF junto ao CI) curtos. O *driver* fica junto ao transistor (Aula 08, slide 26). O fluxo é linear: rede à esquerda, transformador sobre a barreira de isolação no centro, saída à direita (slide 16). As trilhas usam dobras de 45° (slide 23).

Sem vias, um cruzamento inevitável é feito com *jumper* de fio nu (0,6 mm, rente à placa) na face de componentes. O roteador (`router_1f.py`) só usa *jumper* como último recurso: em sinal de baixa tensão e baixa corrente, quando o desvio economizado passa de 30 mm ou não há caminho. Ele nunca usa *jumper* em alta tensão, dreno, *gate*, CS ou potência do secundário, onde o fio acrescentaria indutância e área de laço. A placa usa **7 jumpers** (tabela 31). É a topologia clássica do UC384x em face simples: o terra de sinal precisa alcançar o CI pelos dois lados, enquanto VCC, *gate*, CS e COMP entram por cima.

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

O DRC do KiCad com as regras da tabela 29 terminou com **0 erros e 0 ligações não conectadas**. Os 178 avisos são de serigrafia e de biblioteca, sem efeito elétrico. Na comparação com o esquemático só os sete *jumpers* W1–W7 aparecem como itens a mais, porque são fio e não componente elétrico. O DRC, as medidas e as figuras foram refeitos em 29/11, já com o novo *footprint* do RT1 (SL10 10003, passo de 7,8 mm, seção 4.14).

Para garantir que as regras realmente funcionam, um ensaio de cobertura (`04_KiCad/utils/testa_regras.py`) cria violações deliberadas em uma cópia da placa. **As 8 regras ensaiadas disparam**: HV, DRAIN, MV, primário × secundário, face simples, largura de alta tensão, largura do secundário de potência e distância à borda.

**Tabela 32 – Regras de layout e como foram atendidas.**

| Regra (Aula 08 / IPC-2221B / IEC 62368-1) | Como foi atendida | Verificação |
|---|---|---|
| Fluxo linear entrada → saída (slide 16) | J1 à esquerda → F1, RT1, RV1, CX1, L1, CX2 → BR1 → C1 → Q1/T1 → D1 → banco → L2 → J2 à direita | `placement.py` |
| Laços de alta di/dt curtos (slide 24) | C1 → T1 → Q1 → R<sub>sense</sub> fechado · dreno de Q1 a 13,9 mm de T1.3 · grampo junto a T1 | `mede_layout.py` |
| Terra de sinal × terra de potência (slide 26) | estrela no lado frio do R<sub>sense</sub> (primário) e em C13− (secundário) · cobre só sob o controle e a realimentação | `router_1f.py` |
| Distâncias por tensão (slides 24 e 60) | IPC-2221B B2 em classes de rede (tabelas 29 e 30) | DRC |
| Isolação primário–secundário | 7,50 mm (mínimo 6,4 mm) + fendas de 1,2 mm · opto de 400 mil · isolação reforçada dentro do T1 | regra `isolacao_prim_sec` |
| Face simples | nenhuma trilha, zona ou via na face superior · cruzamentos por 7 *jumpers* | regra `face_simples` |
| Fenolite | ilhas ≥ 2,0 mm · anel ≥ 0,3 mm (limitado pelo passo do TO-220 e do TL431) | regra `anel_fenolite` |
| Térmico (slide 16) | Q1 e D1 com FK 224 parafusado · R5/R6 em pé, afastados de C1 | lista de materiais, `placement.py` |
| Pontos de medida no protótipo (slide 49) | 11 TPs com nome: BULK, DRAIN, SW, GATE, VCC, VREF, COMP, CS, PGND, VO, SGND | esquemático |
| Resultado | DRC: 0 erros e 0 ligações não conectadas (178 avisos de serigrafia e de biblioteca, sem efeito elétrico)<br>ensaio de cobertura: 8 de 8 regras | `kicad-cli`, `testa_regras.py` |

<div class="wide">

![Figura 27 – Placa completa (110 × 100 mm) vista da face de componentes: cobre da face inferior (azul), serigrafia e jumpers W1–W7 (amarelo).](assets/pcb_final_completa.png)

</div>

<div class="fig2">

![Figura 28 – Face de cobre (inferior), espelhada como na transferência para a placa: retornos em estrela e cobre só sob o controle e a realimentação.](assets/pcb_final_cobre.png)

![Figura 29 – Serigrafia da face de componentes, com as referências e os jumpers.](assets/pcb_final_serigrafia.png)

</div>

<div class="fig2">

![Figura 30 – Vista 3D da placa montada (vista superior).](assets/pcb_final_3d_topo.png)

![Figura 31 – Vista 3D isométrica da placa montada.](assets/pcb_final_3d_iso.png)

</div>

**Pendências antes de fabricar e montar.**

1. **Carretel do T1.** O *footprint* usa um carretel horizontal de 12 pinos (6 + 6), com fileiras a 23 mm e passo de 5 mm. Esses dados são de distribuidor, sem desenho do fabricante. O carretel comprado será medido (número de pinos, passo, distância entre fileiras e diâmetro do pino), e o *footprint* será ajustado se for diferente.
2. **FK 224.** Conferir a altura do furo M3 e se o TO-220 encosta na base. Q1 e D1 foram posicionados para encostar.
3. **D1.** A aba é o catodo (+12 V). Montar com mica e bucha no dissipador.
4. **Soquete do fusível.** O soquete Littelfuse 560 é de 250 V. Para operar até 264 V~, o fusível é soldado direto nas ilhas, que têm o mesmo passo (seção 4.13).

## 7. Lista de materiais e custo

A lista de materiais (`05_BOM_Custo/BOM.xlsx`) tem 59 linhas, com 77 peças por fonte (tabela 33). Cada linha tem *part number*, fabricante e código de distribuidor. É um orçamento de engenharia, com preços de distribuidores de outubro e novembro de 2026 e provisões para os itens ainda sem cotação. Não é uma cotação de compra. Os valores em reais usam US$ 1 = R$ 5,50.

- **Custo por fonte em 1 unidade:** **US$ 43,25** (≈ R$ 238).
- **Custo por fonte em 100 unidades:** **US$ 25,01**.
- **Placa:** a placa de face simples em fenolite entra com US$ 5,00 por unidade, mas o lote mínimo é de 5 placas, a ≈ US$ 25 com frete.
- **Um único exemplar:** comprando o lote de placas, a saída de caixa é US$ 43,25 − 5,00 + 25 ≈ US$ 63, antes de impostos. É menos se a placa for corroída no laboratório.
- **Pedido de compra do protótipo** (`08_Montagem/PEDIDO_COMPRA.md`): US$ 88,74 (≈ R$ 488), sem frete nem impostos. Ele inclui o lote de placas, peças sobressalentes dos componentes sensíveis a erro de montagem e dois núcleos e carretéis para o T1.

Os blocos mais caros são o secundário (diodo com dissipador e capacitores), o transformador, o filtro de EMI (principalmente o choke) e a placa (tabela 33).

**Tabela 33 – Custo por bloco funcional.**

| Bloco | Itens | US$ (1 un.) | US$ (100 un.) | % do total |
|---|---|---|---|---|
| Secundario | 11 | 6,68 | 4,21 | 15,4 |
| Transformador | 3 | 6,30 | 4,05 | 14,6 |
| Filtro EMI | 6 | 5,96 | 3,85 | 13,8 |
| PCI (face simples, 110x100 mm, fenolite FR-2 1,6 mm) | 1 | 5,00 | 1,20 | 11,6 |
| Potencia primaria | 4 | 4,10 | 2,78 | 9,5 |
| Retificador e bulk | 2 | 3,90 | 2,55 | 9,0 |
| Entrada e protecoes | 5 | 3,45 | 2,23 | 8,0 |
| Mecanica | 15 | 2,80 | 1,42 | 6,5 |
| Comando UC3845 | 16 | 2,55 | 1,38 | 5,9 |
| Realimentacao | 10 | 1,26 | 0,64 | 2,9 |
| Snubber RCD | 4 | 1,25 | 0,70 | 2,9 |
| **Total por fonte** | **77** | **43,25** | **25,01** | 100 |

## 8. Plano de montagem e ensaios

Para a Possibilidade II o protótipo será montado e ensaiado conforme o guia `08_Montagem/GUIA_MONTAGEM.md`. O guia traz:

- a ficha de fabricação do T1, com pinagem única
- os ensaios do transformador antes da montagem: L<sub>p</sub> (299,4 µH ± 10 %, ajustada pelo entreferro), L<sub>lk</sub>, relação de espiras, fase e saturação a quente
- o pedido de compra, o cronograma e o registro de medições.

A montagem é feita por blocos, e cada bloco é testado antes do seguinte:

1. **Entrada e retificador** (sem Q1, U1 e T1), por transformador isolador e variac em 127 V~: tensão de *bulk* e temperatura do NTC e do varistor.
2. **Controle sem potência**: UC3845 alimentado por fonte de bancada de 15 V. Mede-se VREF, oscilador, frequência e razão cíclica na saída.
3. **Potência em tensão reduzida** (40–60 V~, carga de 0,3 A): regulação e formas de onda no dreno e no R<sub>sense</sub>.
4. **Tensão plena** (127 e 220 V~), de 10 a 100 % de carga, com a tabela de aceite do guia. Depois, 30 min em plena carga para medir as temperaturas de Q1, D1, T1, R5/R6, R15, NTC, C1 e C10–C12. Nesta etapa mede-se também a ondulação com e sem o pós-filtro L2–C13 (seção 4.13).
5. **Transitórios**: degraus 50 ↔ 100 %, partida a frio em 90 e 264 V~ e, por último, o **curto-circuito**. O curto só é liberado depois dos ensaios anteriores, com duração curta e os critérios de parada do guia (seções 4.9 e 5.9).

A instrumentação segue a Aula 05 (slides 59 a 72):

- transformador isolador, mantendo o terra de proteção do osciloscópio
- sonda diferencial para a tensão no dreno
- sonda de corrente para a corrente de dreno
- descarga de C1 com resistor de potência antes de qualquer manuseio.

As formas de onda das figuras 16 a 24 servem de referência para a bancada, porque foram tiradas nos mesmos pontos de teste da placa. Os resultados medidos entrarão com a etiqueta [M]. **Até a data deste relatório não há resultado experimental.**

O guia traz também os critérios de bancada que saíram da verificação da seção 5.9:

- dreno ≤ 520 V (80 % de 650 V) a plena carga e ≤ 552 V (85 %) na partida a frio em 264 V~
- ensaio de saturação do T1 a quente, com a rampa de corrente reta até ≥ 3,8 A
- curto primeiro em 127 V~ e depois em 220 V~. Em 264 V~, só se o dreno na aplicação do curto em 220 V~ ficar ≤ 520 V
- VCC > 9 V e pico de borda no CS em carga leve
- temperaturas e rendimento.

## 9. Conclusão

**Requisito.** O trabalho pedia uma fonte flyback de 12 V / 3 A com entrada universal (90–264 V~), controlada pelo UC3845, com proteções, filtro de EMI, grampo e malha fechada. Esse objetivo foi atingido nas etapas de cálculo, simulação, esquemático, lista de materiais e layout. Falta a etapa experimental.

**O que foi projetado.**

- **Transformador** E-30/15/14 com 30/5/7 espiras, L<sub>p</sub> = 299,4 µH e entreferro de 0,46 mm. Ele foi dimensionado para B<sub>máx</sub> = 0,18 T (B = 0,17 T no ponto de projeto), com ΔT = 18,6 °C e ocupação de 0,31. N<sub>p</sub> foi escolhido para ficar abaixo da saturação do ferrite quente mesmo no maior pico permitido pelo limite de corrente: 0,27–0,31 T na A<sub>e</sub> e 0,38 T na seção mínima, contra 0,39 T.
- **Margens de tensão, potência e temperatura** verificadas componente a componente. O diodo de saída é de 150 V e usa 57 % da nominal na simulação. Os resistores do grampo foram dimensionados para o limite de corrente. O dissipador FK 224 é necessário em D1, recomendado em Q1 e dispensado na ponte. Os capacitores foram escolhidos por tecnologia, conforme a função.
- **Placa** de face simples em fenolite, 110 × 100 mm. As distâncias da IPC-2221B e a isolação reforçada da IEC 62368-1 estão escritas como regras do DRC. A placa tem 7,50 mm entre primário e secundário, retornos em estrela, cobre só sob o controle e a realimentação e 7 *jumpers* de fio, todos em sinais de baixa tensão.
- **Custo** de US$ 43,25 por fonte em 1 unidade e US$ 25,01 em 100 unidades.

**Como foi verificado e resultado.**

- **Simulação (lote principal):** V<sub>o</sub> = 12,067–12,079 V em toda a faixa, ondulação ≤ 6,8 mV e V<sub>ds</sub> = 483 V em 264 V~ (74 % de 650 V). A partida e os degraus são estáveis. As diferenças entre cálculo e simulação vêm das hipóteses conservadoras do cálculo.
- **Rendimento:** 84,6 % simulado em 220 V~. Somando as perdas que o modelo não tem, fica em ≈ 83,5 %, coerente com o orçamento de perdas (82,8 % em 220 V~ e 81,7–82,8 % na faixa). A meta interna de 85 % não foi atingida, e o enunciado não fixa rendimento.
- **Curto-circuito:** a proteção atua como previsto. O CI desliga por UVLO em 230 ms e religa sozinho após a remoção do curto. Em carga leve, R13 = 47 Ω mantém o VCC ≥ 12,2 V com 5 % de carga (11,4 V com o consumo máximo do CI).
- **Esquemático com os modelos dos fabricantes:** desenhado a partir da placa, confirmou esses números com diferenças de poucos por cento. O MOSFET e o UC3845 ficaram com os modelos ajustados, porque os oficiais não convergiram no circuito completo. Essa parte não é uma verificação independente.
- **Verificação contra os datasheets (seção 5.9) e por bloco (seção 4.14 e apêndice A):** encontrou dois problemas, já corrigidos. (1) Com VFB aterrado, o opto também precisa absorver a corrente de fonte do amplificador de erro do UC3845. Com o CTR mínimo do rank A a saída sairia de regulação em carga leve (12,61 V simulados). R14, R19 e C8 foram corrigidos sem mudar a malha nem a placa, e o opto é comprado no rank A. (2) A partida a frio em 264 V~ exige 12,5 J do NTC com C1 +20 %, acima dos 10 J do SL10 10002. O RT1 passou para o SL10 10003 (17 J), com *footprint* novo.
- **Placa:** DRC com 0 erros e 0 ligações não conectadas, e 8 de 8 regras com cobertura ensaiada.
- **Ressalvas que ficam para a bancada**, sem mudança na placa: o dreno na aplicação do curto ideal em 264 V~, a folga pequena de saturação na seção mínima (estimada) do núcleo e o VCC e o pico de borda no CS em carga leve. A avaliação de simplificações manteve todos os blocos, com o pós-filtro LC como montagem opcional a decidir na bancada.

**Pendências.**

1. Medir o carretel do T1 comprado e ajustar o *footprint* se for diferente.
2. Enrolar o T1 e medir L<sub>p</sub> (ajustando o entreferro), L<sub>lk</sub> e a saturação a quente.
3. Conferir a montagem dos FK 224 (furo M3 e encosto do TO-220).
4. Soldar o fusível direto nas ilhas para operar acima de 250 V~, porque o soquete 560 só vai até 250 V.
5. Montar o protótipo e medir as temperaturas de Q1, D1 e C1, o VCC em carga leve, a ondulação com e sem o pós-filtro e as emissões conduzidas.
6. Verificar na bancada, com sonda de corrente, a corrente em degraus na aplicação do curto (8,21 A no modelo linear) antes de qualquer ensaio de curto prolongado. O curto em 264 V~ só será ensaiado se o dreno na aplicação do curto em 220 V~ ficar ≤ 520 V.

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
