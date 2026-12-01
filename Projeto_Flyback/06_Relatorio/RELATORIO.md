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
| Topologia | Flyback MCD | 65 kHz nominal (64,7 kHz no oscilador), modo corrente de pico |
| Rendimento em 220 V [S] | 84,6 % | meta 85 %, cálculo 81,8 % |
| V<sub>ds</sub> máx. em regime, 264 V [S] | 483 V | 74 % de 650 V |
| Regulação [S] | 12,067–12,079 V | ondulação ≤ 6,8 mV |
| Curto-circuito [S] | hiccup | UVLO em 230 ms, 127 ms desligado |
| Placa [CAD] | face simples | fenolite FR-2, 110 × 100 mm, DRC sem erros |

**Resumo.** Este relatório apresenta o projeto de uma fonte CA-CC isolada de 36 W (12 V / 3 A) com entrada universal de 90 a 264 V~ (Tema II do projeto semestral): ponte retificadora com filtro capacitivo e flyback em condução descontínua, controlado pelo UC3845B em modo corrente de pico e regulado por TL431 e optoacoplador. Cada estágio é dimensionado com as equações das Aulas 02 a 08, verificado no LTspice e levado ao esquemático, à lista de materiais com custo e a uma placa de face simples em fenolite. Na simulação a saída fica entre 12,067 e 12,079 V em toda a faixa, o rendimento é 84,6 % em 220 V~ e o V<sub>ds</sub> máximo em regime é 483 V (74 % de 650 V). Em curto, o CI entra em *hiccup*. A simulação com os modelos dos fabricantes confirma esses resultados com diferenças de poucos por cento, e a placa passou no DRC sem erros. O protótipo está em preparação e ainda não há medições.

## 1. Introdução

### 1.1 Objetivo e aplicação

O Tema II do Enunciado do Projeto Semestral pede um retificador em ponte completa a diodos com filtro capacitivo, seguido de uma fonte flyback com o CI UC3845 e saída menor que 25 V. O enunciado exige ainda proteções contra surtos da rede, filtro de EMI, grampeamento da tensão sobre o transistor (*snubber*) e malha fechada da tensão de saída.

Escolhemos uma fonte de mesa de **12 V / 3 A (36 W)** com entrada universal **90–264 V~**, como as de roteadores, câmeras de CFTV, fitas de LED e pequenos equipamentos de automação. A mesma placa atende às redes de 127 V e 220 V previstas no enunciado.

O relatório segue a ordem do projeto:

1. **Especificação** – requisitos e hipóteses (seções 1.2 e 3.3).
2. **Arquitetura e teoria** – figura 1 e seção 2.
3. **Projeto dos blocos** na ordem do caminho da energia, depois comando, realimentação e dissipadores (seções 4.1 a 4.13).
4. **Verificação** – cálculo [C] (seção 4), simulação [S] (seção 5), ERC e DRC [CAD] (seção 6) e verificação por bloco contra os datasheets (seção 4.14 e apêndice A).
5. **Resultados** – esquemático e placa (seção 6), lista de materiais e custo (seção 7), plano de ensaios (seção 8) e conclusão (seção 9).

A figura 1 mostra a arquitetura: proteções, filtro de EMI, ponte, *bulk*, MOSFET com grampo RCD e UC3845B no primário, diodo Schottky, banco de capacitores e pós-filtro LC no secundário, e o optoacoplador cruzando a isolação.

![Figura 1 – Diagrama de blocos da fonte com os valores adotados.](assets/diagrama_blocos.svg)

### 1.2 Especificações e requisitos

A tabela 1 reúne os requisitos (do enunciado e nossos) e mostra como cada um foi verificado. As etiquetas [C], [S], [CAD] e [M] indicam a origem do número (seção 3.4).

**Tabela 1 – Requisitos e verificação.**

| Requisito | Especificado | Origem do requisito | Verificação | Resultado |
|---|---|---|---|---|
| Tensão de entrada | 90–264 V~, 50/60 Hz | enunciado (220 V ou multitensão) | cálculo + simulação em 90/127/220/264 V | V<sub>o</sub> 12,067–12,079 V em toda a faixa [S] |
| Tensão e corrente de saída | 12,0 V ± 5 %, 0,15–3,0 A (36 W) | escolha nossa (< 25 V) | simulação de 5 a 100 % de carga | regulação < 0,1 % [S] |
| Ondulação de saída | ≤ 120 mV p-p (1 % de V<sub>o</sub>) | prática para fontes de mesa | simulação (comutação e ciclos de rede) | ≤ 6,8 mV na comutação · ≤ 9,9 mV com os ciclos de rede [S] |
| Frequência de comutação | 65 kHz (nominal, usada nas contas) | compromisso tamanho × perdas | R<sub>T</sub>/C<sub>T</sub> do UC3845 (f<sub>s</sub> = f<sub>osc</sub>/2, D ≤ 0,5) | 64,7 kHz no oscilador montado [C] |
| Rendimento | meta 85 % em 220 V | boa prática para 36 W | simulação em plena carga | 84,6 % em 220 V, um pouco abaixo da meta · 82,0–84,6 % na faixa [S] |
| Tensão no MOSFET | ≤ 80 % de 650 V (520 V) em regime<br>≤ 85 % (552 V) na partida<br>≤ 90 % (585 V) em falha | critério do projeto (a Aula 03, slide 6, manda pré-escolher pela tensão de bloqueio, sem fixar a margem) | simulação em 264 V, L<sub>lk</sub> 2 e 3 %, partida, curto | 483 V em regime · 517 V na partida · 570 V na aplicação do curto em 220 V [S]<br>Em 264 V o curto ideal leva a 644 V, acima do limite: ensaio condicionado (seção 5.9) |
| Tensão no diodo de saída | ≤ 80 % de V<sub>RRM</sub> | critério do projeto | simulação em 264 V | 86 V = 57 % de 150 V [S] |
| Proteções | fusível, NTC, varistor, limite ciclo a ciclo, hiccup no curto, grampo RCD | enunciado (surtos, snubber) · Aula 07 (curto) | cálculo + simulação do curto | F1 Littelfuse 383 (T 2 A, 300 V) e RT1 SL10 10003 (17 J) (seção 4.1) [C] · desligamento por UVLO em 230 ms e religamento após a remoção [S] |
| Filtro de EMI | X2 + choke de modo comum + X2 + Y1 | enunciado | cálculo (curva ideal) | f<sub>DM</sub> 43 kHz, f<sub>CM</sub> 34 kHz [C] · medição com LISN pendente |
| Isolação | transformador + opto + 6,4 mm na PCI | IEC 62368-1 (reforçada, 250 V) | construção do T1, opto de 400 mil, regras do DRC | T1 com 3 camadas de fita de poliéster e fita de margem de 3 mm · LTV-817M · 7,50 mm medidos na placa [CAD] |
| Estabilidade | margem de fase ≥ 45° | TND381 (onsemi); diagrama de blocos da Aula 05, slide 44 | modelo de pequenos sinais + degraus simulados | MF 88° em plena carga (mín. 85° com 10–100 % de carga e CTR 0,5–1,6) [C] · degraus sem oscilação [S] |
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

Esta seção traz só a teoria usada no dimensionamento (seção 4) e na simulação (seção 5), com a notação das aulas.

### 2.1 Retificador com filtro capacitivo e proteções de entrada

A ponte só conduz perto do pico da rede, então a corrente de entrada é pulsada, com fator de potência baixo e THD alta (Aula 06, slides 17 a 35). Em 36 W não se exige correção do fator de potência, porque a IEC 61000-3-2 (classe D) só vale a partir de 75 W.

Entre os picos, o capacitor alimenta a carga, e o vale V<sub>b,mín</sub> define a razão cíclica máxima do flyback. Em cada semiciclo ele descarrega de V<sub>pk</sub> até V<sub>b,mín</sub> e entrega P<sub>in</sub>/(2f<sub>rede</sub>) à carga (AN-4137, ref. 15):

$$\frac{1}{2}\,C_b\left(V_{pk}^2-V_{b,\text{mín}}^2\right)=\frac{P_{in}}{2\,f_{\text{rede}}}\quad\Rightarrow\quad C_b=\frac{P_{in}}{f_{\text{rede}}\left(V_{pk}^2-V_{b,\text{mín}}^2\right)}$$

A conta supõe descarga durante o semiciclo inteiro. Como a ponte recarrega o capacitor numa parte dele, o resultado é conservador. O valor final foi conferido pela simulação do retificador (seção 4.3).

As proteções de entrada seguem a Aula 07:

- **Fusível de ação lenta** (slides 15 a 18): corrente nominal de 2 a 3 vezes a corrente eficaz de entrada na menor tensão de rede, velocidade escolhida pela corrente de partida.
- **Termistor NTC** (slide 19): limita a corrente de energização do *bulk*. Na equação, R<sub>s</sub> é a resistência série do caminho sem o NTC.
- **Varistor** (slide 14): grampeia os surtos da rede.

$$2\,I_{in,\text{rms,máx}}\leq I_{\text{fus}}\leq 3\,I_{in,\text{rms,máx}}\qquad I_{\text{inrush}}=\frac{V_{pk,\text{máx}}}{R_{NTC}+R_s}$$

Os diodos da ponte têm folga de tensão sobre o pico máximo da rede:

$$V_{RRM,\text{ponte}}\geq 1{,}5\,V_{pk,\text{máx}}$$

### 2.2 Conversor flyback em condução descontínua

O flyback é a topologia isolada mais simples para baixa potência (Aula 07, slide 10). Com o MOSFET conduzindo, o primário recebe a tensão de *bulk* V<sub>b</sub> e armazena energia no entreferro, que vai para a saída pelo diodo no bloqueio. Em **condução descontínua (MCD)** a corrente do secundário zera antes do fim do período: o diodo não tem recuperação reversa, o MOSFET entra em condução com corrente nula e a planta fica de primeira ordem para o controle por corrente.

As relações de projeto são as da Aula 04C (slides 19 a 23), com o rendimento η, a frequência f<sub>s</sub> e a razão cíclica máxima D<sub>máx</sub> no vale do *bulk* V<sub>b,mín</sub>. I<sub>p</sub> é o **pico** da corrente do primário. Em MCD, com a carga fixa, a energia por ciclo é a mesma em qualquer rede, então I<sub>p</sub> não muda com a rede. Já o valor eficaz I<sub>p,rms</sub> cai quando a rede sobe, porque a razão cíclica diminui:

$$W=\frac{P_o}{\eta\,f_s}=\frac{1}{2}L_pI_p^2\qquad I_p=\frac{2\,P_o}{\eta\,V_{b,\text{mín}}\,D_{\text{máx}}}\qquad L_p=\frac{V_{b,\text{mín}}\,D_{\text{máx}}}{I_p\,f_s}$$

$$V_r=\frac{D_{\text{máx}}}{1-D_{\text{máx}}}\,V_{b,\text{mín}}\qquad n=\frac{N_p}{N_s}=\frac{V_r}{V_o+V_F}\qquad V_{ds,\text{máx}}=V_{b,\text{máx}}+V_c$$

$$V_{D,\text{rev}}=V_o+\frac{V_{b,\text{máx}}}{n}$$

V<sub>r</sub> é a tensão refletida ao primário durante a desmagnetização e V<sub>c</sub> a tensão do grampo (seção 2.5). O MOSFET é o interruptor adequado para esta faixa: acima de 50 kHz, abaixo de 1600 V e baixa potência (Aula 01, slide 17).

### 2.3 Controle por corrente de pico com o UC3845

O UC3845 reúne oscilador, amplificador de erro, comparador de corrente, *latch*, proteção de subtensão (UVLO) e *driver* (Aula 05, slide 41, e Aula 07, slide 23). Pelo datasheet, o UVLO liga em 8,4 V e desliga em 7,6 V, f<sub>s</sub> é metade da frequência do oscilador (D ≤ 50 %) e a tensão do pino COMP é reduzida de 1,4 V e dividida por 3 antes do comparador de corrente, com limite de 1 V:

$$f_{\text{osc}}\approx\frac{1{,}72}{R_T\,C_T}\qquad f_s=\frac{f_{\text{osc}}}{2}\ (D\leq 50\ \%)\qquad V_{CS}=\frac{V_{COMP}-1{,}4}{3}\leq 1\ \text{V}$$

$$I_{\text{lim}}=\frac{V_{CS,th}}{R_s}$$

O comparador encerra cada pulso quando a tensão no resistor de sensoriamento R<sub>s</sub> atinge o limiar V<sub>CS,th</sub> (0,9 a 1,1 V, datasheet), o que limita a corrente ciclo a ciclo.

O CI parte por um resistor ligado ao *bulk* e depois é alimentado pelo enrolamento auxiliar. Em curto, a tensão do auxiliar cai e o CI entra em *hiccup*: C<sub>VCC</sub> descarrega até 7,6 V, o CI desliga, o resistor de partida recarrega C<sub>VCC</sub> até 8,4 V e o CI tenta partir de novo. Os tempos saem do balanço de corrente em C<sub>VCC</sub> (I<sub>CC</sub>: consumo do CI ligado, I<sub>start</sub>: corrente do resistor de partida, I<sub>ST,CI</sub>: consumo do CI desligado):

$$t_{UVLO}=\frac{C_{VCC}\,(V_{CC,aux}-7{,}6)}{I_{CC}-I_{\text{start}}}\qquad t_{\text{recarga}}=\frac{C_{VCC}\,(8{,}4-7{,}6)}{I_{\text{start}}-I_{ST,\text{CI}}}$$

Em regime, o VCC depende do resistor série do auxiliar, R13. Em MCD o auxiliar só carrega C<sub>VCC</sub> na desmagnetização (fração D<sub>2</sub> do período, que encolhe em carga leve), por isso a queda em R13 é dividida por D<sub>2</sub>:

$$V_{CC}\approx V_{aux}-V_{D}-\frac{I_{CC}\,R_{13}}{D_2}$$

R13 grande filtra os picos de dispersão que, no curto, manteriam o VCC acima do UVLO. R13 pequeno mantém o VCC em carga leve.

Em curto, a tensão refletida cai a poucos volts e o núcleo não se desmagnetiza a cada ciclo. O tempo mínimo de condução (atrasos do comparador e do *driver* e filtro do pino CS) soma corrente que o bloqueio não retira, e a corrente sobe em degraus até as quedas resistivas do secundário equilibrarem o ciclo (seção 4.9).

**Driver.** O *source* do MOSFET está no terra do CI, então o comando não precisa de isolação (Aula 05, slide 9). A saída *totem-pole* do UC3845 aciona o *gate* pelo circuito não isolado da Aula 05 (slides 10 a 12): resistor de *gate*, diodo em antiparalelo para acelerar o bloqueio e resistor *gate*-*source* contra disparo indevido.

**Realimentação.** O erro entre a saída e a referência do TL431 atravessa a isolação pelo optoacoplador até o pino COMP (Aula 05, slides 44 a 46). O compensador tipo 2 é o TL431 com R<sub>z</sub>–C<sub>z</sub>, e o polo do opto com o *pull-up* (R<sub>pu</sub>, C<sub>p</sub>) entra no modelo da malha. Critério: margem de fase ≥ 45°.

$$V_o=2{,}495\left(1+\frac{R_a}{R_b}\right)\qquad f_z=\frac{1}{2\pi R_zC_z}\qquad f_{p,\text{opto}}=\frac{1}{2\pi R_{pu}C_p}$$

Com o pino VFB aterrado, o amplificador de erro interno satura e injeta I<sub>AE</sub> no COMP. Para levar o COMP à razão cíclica mínima, o fototransistor absorve I<sub>AE</sub> mais a corrente do *pull-up* (ligado a V<sub>REF</sub> = 5 V), e o LED precisa de corrente para isso mesmo com o CTR mínimo (seção 4.10):

$$I_{LED}\geq\frac{(V_{REF}-V_{COMP})/R_{pu}+I_{AE}}{CTR_{\text{mín}}}$$

### 2.4 Transformador de alta frequência

O transformador do flyback é um indutor acoplado: a energia de cada ciclo fica no entreferro. O roteiro da Aula 04C (slides 19 a 30) vai do produto de áreas ao fator de ocupação da janela, passando por entreferro, espiras, perdas no núcleo (Steinmetz), profundidade de penetração (efeito pelicular, Aula 04A, slides 12 e 15), bitolas, perdas no cobre e elevação de temperatura:

$$A_eA_w=\frac{1{,}1\,P_o\cdot 10^4}{k_w\,k_p\,J\,f_s\,B_{\text{máx}}}\qquad l_g=\frac{2\,\mu_0\,W}{B_{\text{máx}}^2\,A_e}\qquad N_p=\frac{B_{\text{máx}}\,l_g}{\mu_0\,I_p}$$

$$L_p=\frac{\mu_0\,N_p^2\,A_e}{l_g}$$

$$\Delta=\frac{7{,}5}{\sqrt{f_s}}\ \text{(cm)},\ d_{\text{fio}}\leq 2\Delta\qquad S_{\text{fio}}=\frac{I_{\text{rms}}}{J}$$

$$\Delta T=(P_{\text{núcleo}}+P_{\text{cobre}})\,R_t,\ R_t=23\,(A_eA_w)^{-0{,}37}\qquad K_{\text{ocup}}=\frac{A_{w,\text{nec}}}{A_w}\leq 0{,}7$$

Com entreferro, B é proporcional à corrente do primário, B = L<sub>p</sub>·I/(N<sub>p</sub>·A). Por isso acrescentamos ao roteiro uma verificação: no **maior pico que o circuito permite** (limite de corrente do UC3845 com a tolerância do limiar e o atraso do comparador), B deve ficar abaixo da saturação do ferrite **quente** na **seção mínima** do núcleo (B<sub>sat</sub> ≈ 0,39 T a 100 °C no IP12R). Saturado, o núcleo perderia indutância e a corrente fugiria do controle. Como a simulação usa indutores lineares, essa margem só é garantida no cálculo.

### 2.5 Grampeamento da tensão no interruptor (snubber RCD)

A indutância de dispersão L<sub>lk</sub> não transfere energia ao secundário e, no bloqueio, provoca uma sobretensão no dreno que ultrapassaria a tensão do MOSFET (Aula 07, slides 36 a 38). O grampo RCD absorve essa energia num capacitor mantido em V<sub>c</sub> e a dissipa no resistor (o TVS é a alternativa, slide 39). Enquanto o diodo do grampo conduz, o primário continua entregando energia ao capacitor, daí o fator V<sub>c</sub>/(V<sub>c</sub> − V<sub>r</sub>) na potência. Quanto menor V<sub>c</sub>, menor a tensão no dreno e maior a perda:

$$E=\frac{1}{2}L_{lk}I_p^2\qquad P=E\,f_s\,\frac{V_c}{V_c-V_r}\qquad R=\frac{V_c^2}{P}\qquad C\geq\frac{1}{(\Delta V_c/V_c)\,R\,f_s}$$

O projeto adota V<sub>c</sub> = 1,8·V<sub>r</sub> (tabela 4). Com o resistor comercial escolhido e a dispersão real, V<sub>c</sub> muda um pouco, por isso a seção 4.6 dá V<sub>ds,máx</sub> no valor de projeto e com o grampo montado.

### 2.6 Perdas e dissipação

As perdas e o cálculo térmico seguem a Aula 02. No MOSFET, a condução usa R<sub>DS(on)</sub> na temperatura de operação e I<sub>rms</sub> = I<sub>p,rms</sub> (slide 18). Em MCD a entrada em condução é com corrente nula e sobra só a descarga de C<sub>oss</sub>. No bloqueio há a perda de sobreposição durante o tempo de descida t<sub>f</sub>, com a corrente de pico I<sub>p</sub>. No diodo, a perda é a de condução, com o modelo V<sub>0</sub> + R<sub>d</sub> (slides 7 e 15):

$$P_{\text{cond}}=R_{DS(on)}(T_j)\,I_{\text{rms}}^2\qquad P_{\text{off}}=\frac{1}{2}V_{ds}\,I_p\,t_f\,f_s\qquad P_{\text{on}}=\frac{1}{2}C_{oss}V_{ds}^2f_s$$

$$P_{\text{diodo}}=V_0\,I_{\text{méd}}+R_d\,I_{\text{rms}}^2$$

$$T_j=T_a+P\,R_{\theta JA}\ \text{(sem dissipador)}\qquad R_{\theta SA}\leq\frac{T_j-T_a}{P}-R_{\theta JC}-R_{\theta CS}$$

O circuito térmico e o dissipador seguem a Aula 02 (slides 27 e 59 a 62). As regras práticas do slide 71 são: **T<sub>j</sub> ≤ 0,8·T<sub>j,máx</sub>** (120 °C para Q1 e para a ponte, 140 °C para D1) e **T<sub>a</sub> = 40 °C** em ambiente ventilado (tabela 4). Um componente dispensa dissipador quando T<sub>j</sub> sem ele fica abaixo desse limite. Como a aba metálica tem o potencial do dreno ou do catodo, o dissipador leva mica e bucha isolante quando não puder ter esse potencial (slides 35 e 36).

### 2.7 Capacitores

A RSE do capacitor causa ondulação e perdas, P<sub>RSE</sub> = RSE·I<sub>ef</sub>² (Aula 03, slide 27), e a vida do eletrolítico cai com a temperatura e a corrente eficaz (slides 39 e 40). A escolha segue o slide 49: capacitância, tensão, corrente eficaz, temperatura, RSE, custo e volume. Para o banco de saída, com ΔV<sub>C</sub> a parcela capacitiva da ondulação ΔV<sub>o</sub>, D<sub>2</sub> a fração de desmagnetização e I<sub>s,pk</sub> o pico da corrente do secundário:

$$C_{\text{mín}}=\frac{I_o\,(1-D_2)}{f_s\,\Delta V_C}\qquad RSE_{\text{máx}}=\frac{\Delta V_o-\Delta V_C}{I_{s,pk}}$$

$$I_{C,\text{rms}}\leq I_{\text{ripple}}\ \text{de catálogo (105 °C)}$$

Cada tecnologia tem seu uso (Aula 03, slide 46):

- **eletrolítico de alumínio**: muita energia em pouco volume, mas RSE alta e vida limitada pela temperatura
- **filme de polipropileno**: suporta pulsos de corrente e tensão alta, com perdas muito baixas
- **filme de poliéster**: estável e barato em baixa tensão
- **segurança X2 e Y1**: ensaiados para falhar de modo seguro ligados à rede
- **cerâmico C0G**: estável com tensão e temperatura, só em valores pequenos
- **cerâmico X7R**: alta capacitância por volume, mas perde capacitância com tensão e temperatura.

### 2.8 Filtro de EMI

A comutação gera ruído conduzido em **modo diferencial** (entre fase e neutro) e em **modo comum** (entre os condutores e o terra, principalmente pela capacitância entre os enrolamentos do transformador), e o filtro de entrada é previsto na Aula 03 (slide 52) e na Aula 08 (slide 49). O choke tem alta indutância em modo comum, e só a sua dispersão age em modo diferencial, formando com os X2 um filtro π. O Y1 devolve a corrente de modo comum ao primário. Acima da frequência de corte, cada LC atenua cerca de 40 dB por década:

$$f_{DM}=\frac{1}{2\pi\sqrt{L_{lk,\text{choke}}\,C_{X,eq}}},\ \ C_{X,eq}=\frac{C_{X1}C_{X2}}{C_{X1}+C_{X2}}\qquad f_{CM}=\frac{1}{2\pi\sqrt{L_{CM}\,C_Y}}$$

A corrente de fuga pelo capacitor Y limita o seu valor por segurança:

$$I_{\text{fuga}}=2\pi f\,C_Y\,V$$

### 2.9 Layout de placa de circuito impresso

A Aula 08 organiza o layout em planejamento (slide 4), disposição dos componentes por função (slides 16 a 20) e roteamento (slides 23 a 34, com as distâncias e larguras da IPC-2221 nos slides 60 e 61). As regras aplicadas e como cada uma foi verificada estão na seção 6.6. O plano de terra contínuo recomendado no slide 25 não existe em face simples, e a solução adotada é o retorno em estrela (seção 6.4).

## 3. Materiais e métodos

### 3.1 Fluxo de projeto

O trabalho segue o roteiro da Aula 03 (slides 4, 5, 52 e 53): projeto no pior caso de tensão, carga e temperatura, semicondutores pré-escolhidos por tensão e corrente e depois verificados em perdas e temperatura, e validação por simulação antes de montar. As etapas foram:

1. **Especificação** – requisitos e hipóteses (seção 1.2 e tabela 4).
2. **Cálculo** – scripts Python por estágio, que gravam os resultados em JSON (seção 4).
3. **Simulação** – LTspice em lote nos pontos extremos e nos transitórios, mais um esquemático com os modelos dos fabricantes (seção 5).
4. **Esquemático e PCI** – KiCad 10, com as distâncias nas regras do DRC (seção 6).
5. **Verificação por bloco** – cada componente conferido contra datasheets e notas de aplicação (seção 4.14 e apêndice A). Essa etapa corrigiu R14, R19 e C8 (seção 4.10).
6. **Lista de materiais e custo** (seção 7).
7. **Montagem e ensaio** – plano por blocos com critérios de aceite (seção 8).

Cada etapa lê os resultados da anterior, então relatório, esquemático, lista de materiais e simulação usam os mesmos valores.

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
| Simulação com modelos dos fabricantes | LTspice, modelos ST, TI e Vishay | `03_Simulacao/ltspice_real/gera_asc_real.py`, `caderno_medicoes.py`, `captura_ltspice.ps1` | esquemático, medições e capturas das curvas | [S] |
| Esquemático e placa | Aula 08, IPC-2221B, IEC 62368-1 | KiCad 10, `04_KiCad/gera_sch.py`, `placement.py`, `router_1f.py`, `exporta_fab.py` | ERC, DRC, Gerbers, 3D | [CAD] |
| Lista de materiais | distribuidores (out./nov. 2026) | `05_BOM_Custo/bom.py` | `BOM.xlsx`, `custo.xlsx` | — |

### 3.3 Hipóteses de projeto

**Tabela 4 – Hipóteses de projeto.**

| Hipótese | Valor | Justificativa |
|---|---|---|
| Frequência nas contas | f<sub>s</sub> = 65 kHz (nominal) | todas as contas usam 65 kHz. O oscilador montado (R<sub>T</sub> = 6,04 kΩ, C<sub>T</sub> = 2,2 nF) dá 64,7 kHz, 0,4 % abaixo (seção 4.9) |
| Rendimento, η | 0,82 | valor típico para 36 W com grampo RCD. Em plena carga, de 90 a 264 V~, o orçamento de perdas dá 81,0–82,3 % [C] e a simulação 82,0–84,6 % [S]. Um ponto a menos no rendimento muda I<sub>p</sub> em 0,6 % |
| Razão cíclica máxima, D<sub>máx</sub> | 0,43 | no vale V<sub>b,mín</sub>, abaixo dos 0,5 do UC3845, com folga para o atraso do comparador |
| Vale do *bulk* para o projeto, V<sub>b,mín</sub> | 94,6 V | hipótese conservadora. Com o capacitor escolhido, o vale em 90 V~ / 50 Hz e plena carga é 104,1 V [C] |
| Densidade de fluxo, B<sub>máx</sub> | 0,18 T | no limite de corrente, B na A<sub>e</sub> chega a 0,27 T com o limite típico mais o atraso (3,25 A) e a 0,31 T com o limite máximo (3,73 A). Com 3,73 A, na seção mínima chega a 0,38 T, abaixo de B<sub>sat</sub> ≈ 0,39 T a 100 °C (seção 4.4) |
| Densidade de corrente J, fatores k<sub>w</sub> e k<sub>p</sub> | 450 A/cm² · 0,4 · 0,3 | valores da Aula 04C para flyback |
| Dispersão, L<sub>lk</sub> | 2 % de L<sub>p</sub> (verificação a 3 %) | enrolamento intercalado, a medir no transformador real |
| Grampo RCD | V<sub>c</sub> = 1,8·V<sub>r</sub> | compromisso perda × V<sub>ds</sub> (seção 4.6) |
| Temperaturas | T<sub>a</sub> = 40 °C<br>T<sub>j</sub> ≤ 0,8·T<sub>j,máx</sub> | Aula 02, slide 71: 40 °C para ambiente ventilado (protótipo de bancada, sem gabinete) e T<sub>j</sub> até 80 % do máximo do datasheet |

### 3.4 Origem dos números e apresentação das contas

Cada valor traz uma etiqueta de origem: **[C]** cálculo (scripts de `02_Calculos`), **[S]** simulação LTspice (`03_Simulacao`), **[CAD]** verificação no KiCad (ERC/DRC) e **[M]** medição física. Valores de catálogo são indicados como "datasheet". Na seção 4, cada equação traz fórmula, substituição e resultado com unidade, com os números gravados pelos scripts nos JSON. Quando a grandeza varia com a rede ou a carga, a condição aparece no índice ou no texto, por exemplo I<sub>p,rms</sub>(90 V~).

### 3.5 Método de cada cálculo

Onde a aula tem um método de cálculo, ele é seguido. Onde a aula só apresenta o circuito, usa-se a fonte indicada (datasheet, nota de aplicação ou norma), e a tabela diz isso.

**Tabela 4a – Método e fonte de cada cálculo.**

| Cálculo | Método | Fonte |
|---|---|---|
| Potência, corrente da rede, FP e THD (4.1, 4.3) | P<sub>in</sub> = P<sub>o</sub>/η · simulação numérica do retificador · FP e THD pelas definições | Aula 01, slide 3 · Aula 06, slides 17 e 32 |
| Fusível (4.1) | 2 a 3 × I<sub>in,rms</sub>, ação lenta | Aula 07, slide 18 |
| NTC e varistor (4.1) | energia ½·C·V² · tensão acima da máxima da rede | Ametherm e datasheet TDK (a Aula 07, slides 14 e 19, só apresenta os componentes) |
| Filtro de EMI (4.2) | f = 1/(2π√(LC)) · fuga do Y1 | a Aula 03 (slide 52) e a Aula 08 (slide 49) pedem o filtro, sem método · CISPR 32 e IEC 62368-1 |
| Capacitor de *bulk* (4.3) | balanço de energia | AN-4137 (a Aula 06 só mostra as formas de onda) |
| Capacitores: corrente, RSE e vida (4.3, 4.8) | I<sub>ef</sub> ≤ I<sub>R</sub> com o multiplicador de frequência · ΔV = I·Δt/C · ΔV ≈ RSE·ΔI · curva de vida | Aula 03, slides 38–43, 49, 50 e 66–68 |
| Pré-escolha dos semicondutores (4.3, 4.5, 4.7) | tensão de bloqueio e correntes média, de pico e eficaz | Aula 03, slides 6, 8 e 12 · margem de 80 % da tensão: critério do projeto |
| Perdas no MOSFET e nos diodos (4.5, 4.7) | P<sub>cond</sub> = R<sub>DS(on)</sub>·I<sub>ef</sub>² · P<sub>com</sub> = (f<sub>s</sub>/2)·t<sub>f</sub>·I·V · P = V<sub>0</sub>·I<sub>méd</sub> + R<sub>d</sub>·I<sub>ef</sub>² | Aula 02, slides 7, 15, 18 e 23 |
| Dissipadores (4.11) | circuito térmico · T<sub>j</sub> ≤ 0,8·T<sub>j,máx</sub> com T<sub>a</sub> = 40 °C | Aula 02, slides 27, 59–62 e 71 |
| Transformador (4.4) | roteiro de 14 passos: A<sub>e</sub>A<sub>w</sub>, entreferro, espiras, fios, perdas, ΔT e ocupação | Aula 04C, slides 19–30 · recálculo do entreferro: Aula 04B, slide 12 · verificação de saturação no limite de corrente: datasheets |
| Grampo RCD (4.6) | potência, R e C do grampo | AN-4147 (a Aula 07, slides 36–39, mostra o circuito e a origem da sobretensão) |
| UC3845: oscilador, R<sub>sense</sub>, partida e *hiccup* (4.9) | equações do datasheet | SLUS223 (a Aula 07, slide 23, traz o projeto de referência da TI com o mesmo divisor, R<sub>g</sub> e filtros) |
| *Driver* (4.9) | R<sub>g</sub>, diodo de desligamento e resistor *gate*–*source* | Aula 05, slides 9–12 |
| Realimentação e compensador (4.10) | TL431 + opto, compensador tipo 2, MF ≥ 45° e MG ≥ 6 dB | TND381 (onsemi) · circuito: Aula 07, slides 13 e 23 · diagrama de blocos: Aula 05, slide 44 |
| Layout (6) | distâncias e larguras pela IPC-2221 · disposição, retornos e DFM | Aula 08, slides 16–26, 49 e 60–74 |

## 4. Projeto e dimensionamento

Os blocos seguem o caminho da energia, porque cada um usa números do anterior:

1. **Entrada (seções 4.1 a 4.3):** proteções, EMI, retificador e *bulk*. Dão a corrente eficaz da rede e o vale de V<sub>bulk</sub>.
2. **Estágio de potência (seções 4.4 a 4.8):** transformador primeiro, porque n e L<sub>p</sub> definem os esforços do interruptor, grampo, diodo e filtro.
3. **Comando (seção 4.9):** UC3845, partida, auxiliar, *driver* e limite de corrente.
4. **Malha de controle (seção 4.10):** depende do estágio de potência e do filtro.
5. **Dissipadores (seção 4.11):** com todas as perdas conhecidas.
6. **Verificação (seções 4.12 a 4.14):** cada componente contra o datasheet.

Cada subseção traz função, critério, memória de cálculo e decisão. Todas as contas usam f<sub>s</sub> = 65 kHz (nominal). O oscilador montado dá 64,7 kHz (seção 4.9).

### 4.1 Entrada e proteções

**Função.** Proteger fonte e rede contra sobrecorrente, corrente de energização e surtos.

**Critério** (Aula 07, slides 14–19). Fusível no pior caso de corrente (90 V~ / 60 Hz, plena carga). NTC e varistor no pior caso de tensão (264 V~).

::: calc
Memória de cálculo 1 – potência de entrada e proteções (`entrada.py`; Aula 07)

Com o rendimento adotado (tabela 4):

$$P_{in}=\frac{P_o}{\eta}=\frac{36}{0{,}82}=\mathbf{ 43,9 }\ \text{W}$$

A corrente da rede sai da simulação do retificador (`entrada.py`): potência constante, C1 = 150 µF (seção 4.3) e R<sub>s</sub> = 2 Ω (NTC quente, RSE e fiação). Em 60 Hz os pulsos são mais estreitos e a corrente eficaz é maior (0,896 A, contra 0,887 A em 50 Hz). Por isso as correntes de entrada são de **90 V~ / 60 Hz**:

- pico I<sub>pico</sub> = 2,72 A
- fator de potência FP ≈ 0,57
- THD ≈ 136 %
- condução de ≈ 40° por semiciclo.

Conferência com a potência tirada da rede nesse ponto, que inclui as perdas em R<sub>s</sub> e na ponte:

$$I_{in,\text{rms,máx}}=\frac{P_{in,\text{rede}}}{V_{ac}\,FP}=\frac{ 46,3 }{90\times 0,574 }\approx \mathbf{ 0,90 }\ \text{A}$$

Fusível de 2 a 3 vezes a corrente eficaz máxima (Aula 07, slides 15–18):

$$I_{\text{fus}}=(2\ \text{a}\ 3)\,I_{in,\text{rms,máx}}=(2\ \text{a}\ 3)\times 0,896=1,79\ \text{a}\ 2,69\ \text{A}\ \Rightarrow\ \textbf{T 2 A, TR5, ≥ 300 V~}$$

A energização é calculada em 264 V~ (pico da rede V<sub>pk,máx</sub> = 264·√2 = 373,4 V) com o NTC frio de 10 Ω (Aula 07, slide 19). Sem ele seriam V<sub>pk,máx</sub>/R<sub>s</sub> = 187 A, acima do I<sub>FSM</sub> de 150 A da ponte:

$$I_{\text{inrush}}=\frac{V_{pk,\text{máx}}}{R_{NTC}+R_s}=\frac{373,4}{10+2}=\mathbf{ 31 }\ \text{A}$$

O pulso dura τ ≈ (R<sub>NTC</sub> + R<sub>s</sub>)·C1 = 12 Ω × 150 µF = 1,8 ms:

$$I^2t=\frac{I_{\text{inrush}}^2\,\tau}{2}=\frac{31^2\times 1{,}8\cdot 10^{-3}}{2}\approx\mathbf{0{,}87}\ \text{A}^2\text{s}$$

O NTC absorve na partida a frio a energia final do *bulk*:

$$E_{NTC}=\frac{1}{2}C_b\,V_{pk,\text{máx}}^2=\frac{1}{2}\times 150\cdot 10^{-6}\times 373,4^2=\mathbf{ 10,5 }\ \text{J}$$

Com C1 +20 % são 12,5 J e em 220 V~, 7,3 J.

Varistor acima de 264 V~, para não conduzir em regime (Aula 07, slide 14): **MOV de 275 V~ (S14K275)**, grampo ≈ 710 V a 50 A (datasheet).
:::

**Decisão e margem.**

- **Fusível F1:** T 2 A (2,2 × I<sub>in,rms,máx</sub>), ação lenta para não abrir na energização, formato TR5.
- **Tensão do fusível ≥ 300 V~**, porque a entrada vai até 264 V~: Littelfuse 383 (38312000000). O soquete Littelfuse 560 é de 250 V. Até 264 V~ o fusível é soldado direto nas ilhas (passo de 5,08 mm). Com soquete, a entrada fica limitada a 250 V~ (seção 4.13).
- **I²t do fusível:** pulso repetido ≤ 22 % do I²t de fusão para 10⁵ ligações (Littelfuse), logo I²t ≥ 0,87/0,22 = 4,0 A²s. O 383 tem 17,8 A²s.
- **NTC RT1:** **Vishay/Ametherm SL10 10003** (10 Ω ± 20 %, 3 A, 17 J), folga de 36 % sobre os 12,5 J (264 V~, C1 +20 %). O SL10 10002 (10 J) só serviria até ≈ 235 V~. Quente, cai a ≈ 1 Ω (perda na seção 4.11). Passo de 7,8 mm e terminal de 0,8 mm pedem *footprint* próprio, com furo de 1,2 mm (apêndice A).

### 4.2 Filtro de EMI

**Função.** Reduzir o ruído de comutação que volta para a rede.

**Critério** (Aula 03, slide 52; Aula 08, slide 49). Cortes bem abaixo de 150 kHz (início da faixa da CISPR 32), choke para a corrente eficaz em 90 V~ / 60 Hz e fuga do Y1 abaixo de 0,25 mA.

::: calc
Memória de cálculo 2 – filtro de entrada (`emi.py`)

Choke de modo comum: L<sub>CM</sub> = 10 mH por enrolamento, nominal acima de I<sub>in,rms,máx</sub> = 0,896 A (seção 4.1) → **Schaffner RN214-1.2-02-10M (1,2 A a 40 °C)**.

A dispersão do choke (fluxo não compartilhado entre os enrolamentos) age como indutor em série em cada fio e filtra o modo diferencial com CX1 e CX2. Sem dado do fabricante, adotou-se 2 % de L<sub>CM</sub>, típico: L<sub>lk,CM</sub> ≈ 200 µH.

Modo diferencial, filtro π com CX1 = 220 nF e CX2 = 100 nF:

$$C_{X,eq}=\frac{C_{X1}\,C_{X2}}{C_{X1}+C_{X2}}=\frac{220\times 100}{220+100}=68,75\ \text{nF}$$

$$f_{DM}=\frac{1}{2\pi\sqrt{L_{lk,CM}\,C_{X,eq}}}=\frac{1}{2\pi\sqrt{ 200\cdot 10^{-6}\times 68,75\cdot 10^{-9}}}=\mathbf{ 43 }\ \text{kHz}$$

Pela figura 2: ≈ 58 dB em 195 kHz (3ª harmônica de f<sub>s</sub>, a primeira dentro da faixa).

Modo comum, L<sub>CM</sub> com o único Y1 (C<sub>Y</sub> = 2,2 nF), que devolve ao primário a corrente de modo comum do transformador:

$$f_{CM}=\frac{1}{2\pi\sqrt{L_{CM}\,C_Y}}=\frac{1}{2\pi\sqrt{10\cdot 10^{-3}\times 2{,}2\cdot 10^{-9}}}=\mathbf{ 34 }\ \text{kHz}$$

Pela figura 2: 26 dB em 150 kHz. Fuga pelo Y1 em 250 V / 60 Hz:

$$I_{\text{fuga}}=2\pi f\,C_Y\,V=2\pi\times 60\times 2{,}2\cdot 10^{-9}\times 250=\mathbf{ 0,21 }\ \text{mA}<0{,}25\ \text{mA}$$

Descarga dos X2 por R1 + R2 = 2 × 470 kΩ, de V<sub>pk,máx</sub> ≈ 373 V até 34 V, em menos de 1 s:

$$t=R_d\,(C_{X1}+C_{X2})\ln\frac{V_{pk,\text{máx}}}{34}=0{,}94\cdot 10^{6}\times 320\cdot 10^{-9}\times\ln\frac{373}{34}=\mathbf{0{,}72}\ \text{s}<1\ \text{s}$$
:::

![Figura 2 – Atenuação estimada do filtro de EMI nos modos diferencial e comum (emi.py) [C].](assets/emi_atenuacao.png)

**Componentes.**

- **CX1 e CX2:** filme **classe X2** entre fase e neutro (autorregenera e falha em aberto).
- **CY1:** cerâmico **classe Y1** (isolação reforçada), único tipo admitido na barreira de isolação. A fuga nominal é 2π·60·2,2 nF·264 V = 0,22 mA. O código comprável tem tolerância de ±20 %, que daria até 0,26 mA; por isso a peça montada é escolhida por medição, com C ≤ 2,5 nF (fuga ≤ 0,25 mA em 264 V~). Liga o *bulk* ao retorno do secundário junto ao T1, pelo menor caminho.
- **Limite do cálculo:** a figura 2 é ideal e usa a dispersão estimada. A verificação com LISN fica para o protótipo.

### 4.3 Retificador e capacitor de bulk

**Função.** Converter a tensão da rede em tensão contínua para o flyback.

**Critério** (Aula 03, slide 49; Aula 06). Vale de V<sub>bulk</sub> em 90 V~ / 50 Hz (pior caso do vale, semiciclo mais longo) acima do vale de projeto do transformador, 94,6 V, mesmo com C1 −20 %. Tensão nominal com folga sobre o pico em 264 V~. Corrente eficaz dentro do catálogo.

::: calc
Memória de cálculo 3 – capacitor de bulk e ponte (`entrada.py`)

A estimativa da seção 2.1 supõe que o capacitor sustenta a carga o semiciclo inteiro de 50 Hz. Com o pico simulado do *bulk* em 90 V~ / 50 Hz, V<sub>b,pk</sub> = 124,0 V, e o vale obtido com o capacitor escolhido, V<sub>b,mín</sub> = 104,1 V:

$$C_b=\frac{P_{in}}{f_{\text{rede}}\left(V_{b,pk}^2-V_{b,\text{mín}}^2\right)}=\frac{ 43,9 }{50\times\left(124,0^2-104,1^2\right)}=193\ \mu\text{F}$$

A ponte só conduz parte do semiciclo (≈ 40°, seção 4.1), então a estimativa é conservadora. O valor final saiu da simulação com os valores comerciais da tabela 5: **C1 = 150 µF / 400 V, 105 °C**, com:

- V<sub>b,mín</sub> = **104,1 V** e ondulação de 19,9 V (90 V~ / 50 Hz)
- I<sub>C,rms</sub> = 0,81 A de baixa frequência (90 V~ / 60 Hz, enquanto a tabela 5 é de 50 Hz)
- corrente eficaz total, somando a parcela de 65 kHz que o flyback puxa do C1 (I<sub>HF</sub> = √(I<sub>p,rms</sub>² − I<sub>p,méd</sub>²) = 0,65 A) e convertendo-a para 120 Hz pelo multiplicador de frequência do catálogo (×1,8; Aula 03, slide 38): I<sub>eq</sub> = √(0,81² + (0,65/1,8)²) = **0,89 A** ≤ I<sub>R</sub> = 1,03 A (86 %). É essa a verificação de aquecimento do capacitor: a corrente nominal do catálogo já corresponde à perda na RSE que ele suporta a 105 °C
- vida útil (Aula 03, slides 39–42): com I/I<sub>R</sub> = 0,86 e T<sub>A</sub> = 40 °C, o ponto fica abaixo da curva de 200 000 h do slide 39 (curva de um capacitor de 3 000 h; o UCY é de 12 000 h a 105 °C)
- V<sub>b,máx</sub> = 369,6 V em 264 V~ (92 % de 400 V), abaixo de V<sub>pk,máx</sub> pelas quedas na ponte e em R<sub>s</sub>.

Ponte pela tensão de bloqueio (Aula 03, slide 6), com o mesmo critério de 80 % usado nos outros semicondutores:

$$V_{RRM}\geq\frac{V_{pk,\text{máx}}}{0{,}8}=\frac{ 373,4 }{0{,}8}=467\ \text{V}\ \Rightarrow\ \textbf{GBU4J (4 A / 600 V)}$$

Por diodo, em 90 V~ / 60 Hz: I<sub>méd</sub> = 0,190 A, I<sub>rms</sub> = 0,63 A e I<sub>pico</sub> = 2,72 A. O surto de energização pede I<sub>FSM</sub> ≥ 100 A, e o GBU4J tem 150 A.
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

**Decisão e tecnologia.** O 150 µF é o menor valor comercial que, com −20 % (120 µF), mantém o vale acima de 94,6 V: 99,4 V no cálculo (tabela 5) e 99,5 V na simulação [S] (seção 5.6). O de 120 µF cairia para ≈ 96 µF, abaixo do vale de projeto (entre as linhas de 82 e 100 µF). Eletrolítico de alumínio, o único com essa energia em volume razoável, série de 105 °C pela vida útil (Aula 03, slides 39–41).

### 4.4 Transformador

Roteiro da Aula 04C em duas partes: projeto elétrico, n e L<sub>p</sub> (seção 4.4.1), e projeto físico, núcleo, espiras, fios, perdas e isolação (seção 4.4.2).

#### 4.4.1 Projeto elétrico: relação de espiras e indutância

**Critério.** MCD no pior caso (vale de 90 V~, plena carga) com D ≤ D<sub>máx</sub> = 0,43, e tensão no dreno (refletida mais grampo) dentro da classe de 650 V.

::: calc
Memória de cálculo 4 – projeto elétrico (`flyback.py`; Aula 04C, slides 19–23)

O vale de projeto é V<sub>b,proj</sub> = 94,6 V (conservador, seção 3.3), abaixo do vale real V<sub>b,mín</sub> = 104,1 V. A tensão refletida que dá D<sub>máx</sub> nesse vale sai do balanço volt-segundo:

$$V_r=\frac{D_{\text{máx}}}{1-D_{\text{máx}}}\,V_{b,\text{proj}}=\frac{0{,}43}{0{,}57}\times 94,6=71,4\ \text{V}$$

$$n=\frac{V_r}{V_o+V_F}=\frac{ 71,4 }{12{,}0+0{,}7}=5,62\ \Rightarrow\ \text{adotado } n=\mathbf{ 6,00 }\ (30:5)$$

n sobe para 6 porque as espiras são inteiras (seção 4.4.2). Pico de projeto (V<sub>b,proj</sub>, D<sub>máx</sub>), indutância e energia por ciclo:

$$I_{p,\text{proj}}=\frac{2\,P_o}{\eta\,V_{b,\text{proj}}\,D_{\text{máx}}}=\frac{2\times 36}{0{,}82\times 94,6\times 0{,}43}=2,159\ \text{A}$$

$$L_p=\frac{V_{b,\text{proj}}\,D_{\text{máx}}}{I_{p,\text{proj}}\,f_s}=\frac{ 94,6\times 0{,}43}{ 2,159\times 65\,000}=289,9\ \mu\text{H}$$

$$W=\frac{P_o}{\eta\,f_s}=\frac{36}{0{,}82\times 65\,000}=675\ \mu\text{J}$$

Adotou-se L<sub>p</sub> = **299,4 µH**, de uma versão anterior do transformador, mantido porque limite de corrente, grampo, compensador e simulações dependem dele. Em MCD o pico só depende da potência, igual em qualquer rede. É o I<sub>p</sub> usado daqui em diante:

$$I_p=\sqrt{\frac{2\,P_{in}}{L_p\,f_s}}=\sqrt{\frac{2\times 43,9}{ 299,4\cdot 10^{-6}\times 65\,000}}=\mathbf{ 2,124 }\ \text{A}$$

No vale real (90 V~ / 50 Hz):

$$D_{90}=\frac{L_p\,I_p\,f_s}{V_{b,\text{mín}}}=\frac{ 299,4\cdot 10^{-6}\times 2,124\times 65\,000}{ 104,1 }=\mathbf{ 0,397}<D_{\text{máx}}$$

Em 264 V~ com 10 % de carga, t<sub>on,mín</sub> = 555 ns, acima dos 350 ns que o UC3845 resolve. Esforços em 264 V~ (V<sub>b,máx</sub> = 369,6 V), com o grampo no valor de projeto V<sub>c</sub> = 1,8·V<sub>r</sub> (seção 4.6):

$$V_r=n\,(V_o+V_F)=6,00\times 12{,}7=76,2\ \text{V}$$

$$V_{ds,\text{máx}}=V_{b,\text{máx}}+1{,}8\,V_r=369,6+137=\mathbf{ 507 }\ \text{V}\ (78\ \%\ \text{de 650 V})$$

$$V_{D,\text{rev}}=V_o+\frac{V_{b,\text{máx}}}{n}=12+\frac{ 369,6 }{ 6,00 }=\mathbf{ 74 }\ \text{V}\qquad I_{s,pk}=n\,I_p=6,00\times 2,12=\mathbf{ 12,7 }\ \text{A}$$

V<sub>D,rev</sub> não inclui a oscilação da dispersão (seção 4.7). Em MCD as correntes do secundário não dependem da rede: em plena carga, I<sub>s,rms</sub> = 5,42 A e I<sub>C,rms</sub> = 4,51 A (tabela 6).
:::

**Tabela 6 – Esforços calculados por ponto de operação (correntes no vale de V<sub>bulk</sub>, tensões no pico de V<sub>bulk</sub>) [C].**

| V<sub>ac</sub> | carga | D | I<sub>p</sub> (A) | I<sub>p,rms</sub> (A) | I<sub>s,pk</sub> (A) | I<sub>s,rms</sub> (A) | I<sub>c,rms</sub> (A) | V<sub>ds</sub> com V<sub>c</sub> = 1,8·V<sub>r</sub> (V) | V<sub>d,rev</sub> (V) |
|---|---|---|---|---|---|---|---|---|---|
| 90 | 100 % | 0,397 | 2,12 | 0,773 | 12,7 | 5,42 | 4,51 | 261 | 33 |
| 127 | 100 % | 0,255 | 2,12 | 0,620 | 12,7 | 5,42 | 4,51 | 313 | 41 |
| 220 | 100 % | 0,138 | 2,12 | 0,456 | 12,7 | 5,42 | 4,51 | 445 | 63 |
| 264 | 10 % | 0,036 | 0,67 | 0,074 | 4,0 | 0,96 | 0,92 | 507 | 74 |
| 264 | 100 % | 0,114 | 2,12 | 0,414 | 12,7 | 5,42 | 4,51 | 507 | 74 |

![Figura 4 – Formas de onda calculadas em 90 e 264 V~, plena carga: corrente do primário, do secundário e tensão no dreno (flyback.py) [C].](assets/flyback_formas_de_onda.png)

#### 4.4.2 Projeto físico

**Componente.** Núcleo **E de ferrite** Thornton NEE-30/15/14 (E-30/15/14), IP12R, com entreferro e carretel horizontal de 12 pinos: perdas baixas em 65 kHz, e o entreferro guarda a energia do ciclo (Aula 04C).

**Critério.** Passos da aula, mais a saturação no limite de corrente na seção mínima, que decide N<sub>p</sub>.

::: calc
Memória de cálculo 5 – transformador E-30/15/14, 30/5/7 espiras (`transformador.py`, `uc3845.py`; Aula 04C, slides 21–30)

Produto de áreas (passo 3) com k<sub>w</sub> = 0,4, k<sub>p</sub> = 0,3 e J = 450 A/cm² da aula. A densidade de fluxo é B<sub>máx</sub> = 0,18 T, e não os 0,3 T do exemplo da aula (20 kHz): com 0,3 T a conta pediria só 0,38 cm⁴ e levaria ao E-30/15/7, que satura no limite de corrente do UC3845 (≈ 0,52 T > 0,39 T).

$$A_eA_w\geq\frac{1{,}1\,P_o\cdot 10^4}{k_w\,k_p\,J\,f_s\,B_{\text{máx}}}=\frac{1{,}1\times 36\times 10^4}{0{,}4\times 0{,}3\times 450\times 65\,000\times 0,18}=\mathbf{ 0,627 }\ \text{cm⁴}$$

O E-30/15/14 tem A<sub>e</sub> = 1,22 cm², A<sub>w</sub> = 0,85 cm² e A<sub>e</sub>A<sub>w</sub> = 1,04 cm⁴ (catálogo Thornton: l<sub>e</sub> = 67 mm, V<sub>e</sub> = 8,17 cm³). A seção mínima não é publicada: pela perna central, 6,7 × 14,6 mm ≈ 98 mm².

Entreferro e espiras pela aula (passos 4 e 5), com I<sub>p,proj</sub>:

$$l_g=\frac{2\,\mu_0\,W}{B_{\text{máx}}^2\,A_e}=\frac{2\times 4\pi\cdot 10^{-7}\times 675\cdot 10^{-6}}{ 0,18^2\times 1,22\cdot 10^{-4}}=0,429\ \text{mm}$$

$$N_p=\frac{B_{\text{máx}}\,l_g}{\mu_0\,I_{p,\text{proj}}}=\frac{ 0,18\times 0,429\cdot 10^{-3}}{4\pi\cdot 10^{-7}\times 2,159}=28,5\ \Rightarrow\ 29$$

Verificação de saturação (seção 2.4): no maior pico do limite de corrente, I<sub>lim,máx</sub> = 3,73 A (seção 4.9), B < B<sub>sat</sub> = 0,39 T (100 °C) na seção mínima:

$$N_p\geq\frac{L_p\,I_{\text{lim,máx}}}{B_{\text{sat}}\,A_{\text{mín}}}=\frac{ 299,4\cdot 10^{-6}\times 3,73}{ 0,39\times 98\cdot 10^{-6}}=29,3\ \Rightarrow\ N_p=\mathbf{ 30 }$$

Secundário pela relação calculada. Auxiliar para V<sub>CC</sub> ≈ 16 V depois do diodo D4:

$$N_s=\frac{N_p}{n}=\frac{ 30 }{ 5,62 }=5,34\Rightarrow\mathbf{ 5}\ (n=6,00)$$

$$N_{aux}=N_s\,\frac{V_{CC}+V_D}{V_o+V_F}=5\times\frac{16+0{,}9}{12{,}7}=6,65\Rightarrow\mathbf{ 7}$$

Com N<sub>p</sub> inteiro, o entreferro é recalculado para manter L<sub>p</sub> (como no passo 4 da Aula 04B, slide 12). B em regime (I<sub>p</sub>, na A<sub>e</sub>) e no limite máximo (I<sub>lim,máx</sub>, na A<sub>mín</sub>):

$$l_g=\frac{\mu_0\,N_p^2\,A_e}{L_p}=\frac{4\pi\cdot 10^{-7}\times 30^2\times 1,22\cdot 10^{-4}}{ 299,4\cdot 10^{-6}}=\mathbf{ 0,46 }\ \text{mm}$$

$$B_{\text{nom}}=\frac{L_p\,I_p}{N_p\,A_e}=\frac{ 299,4\cdot 10^{-6}\times 2,124}{ 30\times 1,22\cdot 10^{-4}}=\mathbf{ 0,17 }\ \text{T}$$

$$B_{\text{lim}}=\frac{L_p\,I_{\text{lim,máx}}}{N_p\,A_{\text{mín}}}=\frac{ 299,4\cdot 10^{-6}\times 3,73}{ 30\times 98\cdot 10^{-6}}=\mathbf{ 0,38 }\ \text{T}<B_{\text{sat}}=0,39\ \text{T}$$

Na A<sub>e</sub>, o limite de corrente dá 0,27 T no típico com atraso (3,25 A) e 0,31 T no máximo (3,73 A), acima do B<sub>máx</sub> de projeto porque o limite fica acima de I<sub>p</sub> (critério: B<sub>sat</sub>). Espaçador de 0,23 mm entre as metades (A<sub>L</sub> = 333 nH), com ajuste final pela medida de L<sub>p</sub>.

Fios limitados pelo efeito pelicular (passo 7):

$$\Delta=\frac{7{,}5}{\sqrt{f_s}}=\frac{7{,}5}{\sqrt{65\,000}}=0,0294\ \text{cm}\quad\Rightarrow\quad d_{\text{fio}}\leq 2\Delta=0,0588\ \text{cm}\ \ (\leq 23\ \text{AWG})$$

As seções usam o vale de projeto (V<sub>b,proj</sub>, D = 0,437), por isso I<sub>p,rms</sub> = 0,811 A, acima dos 0,773 A de 90 V~ da tabela 6:

$$S_p=\frac{I_{p,\text{rms}}}{J}=\frac{ 0,811 }{450}=1,80\cdot 10^{-3}\ \text{cm}^2\Rightarrow\mathbf{ 1 }\times\mathbf{ 23 }\ \text{AWG}$$

$$S_s=\frac{I_{s,\text{rms}}}{J}=\frac{ 5,42 }{450}=12,04\cdot 10^{-3}\ \text{cm}^2\Rightarrow\mathbf{ 5 }\times\mathbf{ 23 }\ \text{AWG}$$

O 23 AWG tem 2,58·10⁻³ cm² de cobre: o secundário pede 4,66 fios → 5. Pela fórmula da aula (passo 9), que usa (1 − D<sub>máx</sub>) no lugar do D<sub>2</sub> real da MCD, o resultado é o mesmo:

$$I_{s,\text{rms}}=I_{p,\text{proj}}\,\frac{N_p}{N_s}\sqrt{\frac{1-D_{\text{máx}}}{3}}=2,159\times 6\times\sqrt{\frac{1-0{,}43}{3}}=5,65\ \text{A}\ \Rightarrow\ \frac{ 5,65/450}{2{,}58\cdot 10^{-3}}=4,86\ \Rightarrow\ 5\ \text{fios}$$

Auxiliar: 1 × 28 AWG.

Perdas no núcleo (passo 6), com K<sub>H</sub> = 4·10⁻⁵ e K<sub>E</sub> = 4·10⁻¹⁰ da aula e o B em regime:

$$P_{\text{núcleo}}=B^{2,4}\,(K_H\,f_s+K_E\,f_s^2)\,V_e=0,17^{2,4}\times(4\cdot 10^{-5}\times 65\,000+4\cdot 10^{-10}\times 65\,000^2)\times 8{,}17=\mathbf{ 0,53 }\ \text{W}$$

Resistência dos enrolamentos (passo 10), com ρ<sub>23 AWG</sub> = 6,68·10⁻⁴ Ω/cm a 20 °C, l<sub>t</sub> = 6,7 cm e o fator 1,336 para 100 °C (a aula usa ρ a 20 °C; a correção deixa a conta conservadora), e perdas no cobre (passo 11):

$$R_{cu,p}=\frac{N_p\,\rho\,l_t}{n_f}\times 1{,}336=\frac{ 30\times 6{,}68\cdot 10^{-4}\times 6{,}7}{ 1 }\times 1{,}336=179\ \text{mΩ}\qquad R_{cu,s}=\frac{ 5\times 6{,}68\cdot 10^{-4}\times 6{,}7}{ 5 }\times 1{,}336=6,0\ \text{mΩ}$$

$$P_{\text{cobre}}\approx R_{cu,p}\,I_{p,\text{rms}}^2+R_{cu,s}\,I_{s,\text{rms}}^2=179\cdot 10^{-3}\times 0,811^2+6,0\cdot 10^{-3}\times 5,42^2=\mathbf{ 0,29 }\ \text{W}\ \ (\text{com o auxiliar})$$

Elevação de temperatura (passos 12 e 13) e ocupação (passo 14):

$$\Delta T=(P_{\text{núcleo}}+P_{\text{cobre}})\cdot 23\,(A_eA_w)^{-0{,}37}=(0,53+0,29)\times 22,7=\mathbf{ 18,6 }\ \text{°C}\leq 40\ {}^\circ\text{C}$$

$$K_{\text{ocup}}=\frac{A_{w,\text{nec}}}{A_w}=\frac{ 0,264 }{ 0,85 }=\mathbf{ 0,31}\leq 0{,}7$$

Dispersão estimada no pior caso: 3 % de L<sub>p</sub> = 9,0 µH. O grampo é projetado com 2 % e verificado com 3 % (seção 4.6).

Isolação reforçada pela IEC 62368-1 (Aula 04C, slides 37–38), construída como na AN-18 da Power Integrations:

- **3 camadas de fita de poliéster** entre primário e secundário
- **fita de margem de 3 mm** nas bordas do carretel (ou fio triplamente isolado no secundário)
- enrolamentos em sanduíche, que reduz L<sub>lk</sub>: meio primário, auxiliar, secundário, meio primário.
:::

**Tabela 7 – Núcleos E de ferrite Thornton (IP12R) candidatos, L<sub>p</sub> = 299,4 µH, B<sub>máx</sub> = 0,18 T e N<sub>p</sub> mínimo para B &lt; 0,39 T na seção mínima no limite de corrente. "Atende" exige A<sub>e</sub>A<sub>w</sub> ≥ 0,627 cm⁴ [C].**

| Núcleo | A<sub>e</sub>A<sub>w</sub> (cm⁴) | l<sub>g</sub> (mm) | N<sub>p</sub>/N<sub>s</sub>/N<sub>aux</sub> | L<sub>p</sub> (µH) | P núcleo (W) | P cobre (W) | ΔT (°C) | K<sub>ocup</sub> | Atende |
|---|---|---|---|---|---|---|---|---|---|
| E-30/7 | 0,48 | 0,88 | 59/10/13 | 299 | 0,28 | 0,48 | 23,0 | 0,65 | não (A<sub>e</sub>A<sub>w</sub> < mín.) |
| **E-30/14** | 1,04 | 0,46 | 30/5/7 | 299 | 0,53 | 0,29 | 18,6 | 0,31 | sim |
| E-42/15 | 2,84 | 0,30 | 20/3/4 | 299 | 1,13 | 0,25 | 21,6 | 0,11 | sim |

**Decisão.** Adota-se o **E-30/15/14 (30/5/7 espiras)**, disponível no laboratório: A<sub>e</sub>A<sub>w</sub> 1,7 vez o mínimo, ocupação de 0,31, ΔT = 18,6 °C e B<sub>lim</sub> = 0,38 T na seção mínima.

- O E-30/15/7 (metade da área) não atende: A<sub>e</sub>A<sub>w</sub> = 0,48 cm⁴ < 0,627 cm⁴. Pela saturação ainda pediria 59 espiras, com ocupação de 0,65.
- O E-42/15 atende, mas é superdimensionado (A<sub>e</sub>A<sub>w</sub> 4,5 vezes o mínimo), maior na placa, e a relação 20:3 sobe V<sub>r</sub> e V<sub>ds</sub>.
- A folga de saturação na seção mínima é pequena (≈ 2 %) e depende de A<sub>mín</sub> estimada: o T1 é ensaiado a quente antes da montagem (figura 6 e seção 8).

A ficha de fabricação (pinagem, camadas, ensaios de L<sub>p</sub>, L<sub>lk</sub>, relação e fase) está no guia de montagem.

![Figura 5 – Núcleos candidatos e sensibilidade das perdas à densidade de fluxo (transformador.py) [C].](assets/trafo_nucleos.png)

![Figura 6 – Densidade de fluxo no núcleo calculada a partir das correntes simuladas: em regime (seção A<sub>e</sub>) e na partida em 264 V~, nos ciclos no limite de corrente, pela A<sub>e</sub> e pela seção mínima A<sub>mín</sub> ≈ 98 mm² (verifica_b1.py).](assets/fig_B_nucleo.png)

### 4.5 Interruptor e perdas

**Função.** Chavear o primário.

**Critério.** Pré-escolha pela tensão máxima de bloqueio e pelas correntes média, de pico e eficaz (Aula 03, slides 6 e 12), com tensão ≤ 80 % da nominal (critério do projeto). Depois, perdas e temperatura (Aula 02, slides 18 e 59–62), com contraprova no Power Stage Designer 5.

::: calc
Memória de cálculo 6 – MOSFET STF13N65M2 (`semicondutores.py`; Aulas 02 e 03)

Pré-escolha:

- **tensão:** V<sub>ds,máx</sub> = V<sub>b,máx</sub> + 1,8·V<sub>r</sub> = 507 V (264 V~, grampo de projeto, seção 4.4.1) → classe de 650 V (78 % ≤ 80 %)
- **corrente:** I<sub>p</sub> = 2,12 A (pico) e I<sub>p,rms</sub> = 0,773 A (eficaz, 90 V~). corrente média I<sub>D,méd</sub> = P<sub>in</sub>/V<sub>b,mín</sub> = 0,42 A (90 V~). I<sub>D</sub> ≥ 4 A porque no limite de corrente o pico chega a 3,73 A
- **encapsulamento:** TO-220FP (isolado).

Em MCD o pico não depende da rede (I<sub>p</sub> = √(2·P<sub>in</sub>/(L<sub>p</sub>·f<sub>s</sub>))), mas o eficaz cai com D (I<sub>p,rms</sub> = I<sub>p</sub>·√(D/3)): 0,773 A em 90 V~ e 0,414 A em 264 V~. Condução com R<sub>DS(on)</sub> a 125 °C (860 mΩ, 2 × o de 25 °C, datasheet; Aula 02, slide 18):

$$P_{\text{cond}}(90\ \text{V}\!\sim)=R_{DS(on),125}\,I_{p,\text{rms}}^2=0{,}86\times 0,773^2=\mathbf{ 0,51 }\ \text{W}\qquad P_{\text{cond}}(264\ \text{V}\!\sim)=0{,}86\times 0,414^2=\mathbf{ 0,15 }\ \text{W}$$

A perda no bloqueio cresce com a tensão e é a maior parcela, por isso o total é calculado em 264 V~. O tempo de queda é limitado pela descarga do *gate*: t<sub>f,ef</sub> = Q<sub>gd</sub>/I<sub>g,off</sub> = 7 nC / 0,29 A = 24,5 ns, com I<sub>g,off</sub> = V<sub>pl</sub>/(R<sub>g,off</sub> + R<sub>g,int</sub> + R<sub>drv</sub>) = 5/(1 + 6,5 + 10) A (datasheet e *driver* da seção 4.9).

A tensão bloqueada é a do grampo montado (R = 9 kΩ, L<sub>lk</sub> = 2 %, seção 4.6): V<sub>b,máx</sub> + V<sub>c</sub> = 369,6 + 134,8 ≈ 504 V. Difere dos 507 V da pré-escolha, que usam 1,8·V<sub>r</sub>. Com dispersão de 3 % seriam 523 V.

$$P_{\text{off}}=\frac{1}{2}V_{ds}\,I_p\,t_{f,\text{ef}}\,f_s=\frac{1}{2}\times 504\times 2,124\times 24,5\cdot 10^{-9}\times 65\,000=\mathbf{ 0,85 }\ \text{W}$$

A Aula 02 (slides 18 e 23) calcula a mesma perda com o t<sub>f</sub> do datasheet (12 ns, medido com *driver* forte), o que dá metade: $P_{\text{off}}=\frac{f_s}{2}\,t_f\,I_p\,V_{ds}=\frac{65\,000}{2}\times 12\cdot 10^{-9}\times 2,124\times 504=0,42\ \text{W}$. Usamos o t<sub>f,ef</sub> = Q<sub>gd</sub>/I<sub>g,off</sub> porque a saída do UC3845 descarrega o *gate* com menos corrente que o circuito de ensaio do datasheet: a perda fica do lado seguro.

Em MCD a entrada em condução é com corrente nula. Restam:

- descarga de C<sub>oss</sub>: P<sub>on</sub> = ½·C<sub>o(er)</sub>·V<sub>b,máx</sub>²·f<sub>s</sub> = ½ × 27,5 pF × 369,6² × 65 000 = 0,12 W (datasheet)
- carga do *gate*: P<sub>gate</sub> = Q<sub>g</sub>·V<sub>CC</sub>·f<sub>s</sub> = 17 nC × 16,4 V × 65 000 = 0,018 W (V<sub>CC</sub> em regime, simulado em 264 V~).

Total em 264 V~ e T<sub>j</sub> sem dissipador (R<sub>θJA</sub> = 62,5 °C/W):

$$P_{\text{total}}=0,15+0,85+0,12+0,018\approx\mathbf{ 1,14 }\ \text{W}$$

$$T_j=T_a+P_{\text{total}}\,R_{\theta JA}=40+1,14\times 62{,}5=\mathbf{ 111 }\ \text{°C}$$

Pela regra da Aula 02 (slide 71) o limite é 0,8 × 150 = 120 °C: sem dissipador o Q1 ficaria 9 °C abaixo dele. O dissipador é **mantido** porque a folga é pequena e depende do t<sub>f,ef</sub>, que é uma estimativa (abaixo), e porque com T<sub>a</sub> = 50 °C (dentro de um gabinete) T<sub>j</sub> chegaria a 121 °C (seção 4.11). Em 90 V~ o total é 0,98 W, dominado pela condução.
:::

**Tabela 8 – MOSFETs candidatos (650 V) [C].**

| MOSFET | R<sub>DS(on)</sub> 25 °C (mΩ) | P<sub>tot</sub> 90 V (W) | P<sub>tot</sub> 264 V (W) | R<sub>θJC</sub> (°C/W) | isolado | T<sub>j</sub> com FK 224 (°C) |
|---|---|---|---|---|---|---|
| IPA65R400CE (Infineon CoolMOS CE, TO-220FP) | 400 | 1,08 | 1,37 | 4,00 | sim | 72 |
| STP13N65M2 (ST MDmesh M2, TO-220) | 430 | 0,98 | 1,14 | 1,14 | não | 62 |
| **STF13N65M2** (ST MDmesh M2, TO-220FP isolado) | 430 | 0,98 | 1,14 | 5,00 | sim | 67 |
| FCPF190N65S3 (onsemi SuperFET III, TO-220F) | 190 | 0,81 | 1,39 | 3,50 | sim | 71 |

**Decisão.** **STF13N65M2** (650 V, MDmesh M2): menor perda em 264 V~ entre os isolados da tabela 8. O STP13N65M2 tem a mesma perda, mas aba metálica (TO-220). O TO-220FP dispensa mica no dissipador.

### 4.6 Grampo RCD

**Função.** Absorver a energia da dispersão no bloqueio e limitar a tensão no dreno.

**Critério.** A Aula 07 (slides 36–39) mostra a origem da sobretensão e o circuito RCD, sem fórmulas: o dimensionamento segue a nota de aplicação AN-4147 (onsemi). V<sub>ds</sub> ≤ 520 V (80 % de 650 V, critério do projeto) em 264 V~. A AN-4147 sugere V<sub>c</sub> entre 2 e 2,5·V<sub>r</sub>; aqui se usa 1,8·V<sub>r</sub> porque com 2·V<sub>r</sub> o V<sub>ds</sub> passaria de 520 V. Resistores para a potência no **limite de corrente**, porque a energia de dispersão cresce com I<sub>p</sub>².

::: calc
Memória de cálculo 7 – snubber RCD (`snubber.py`; AN-4147; Aula 07, slides 36–39)

**Projeto:** V<sub>c</sub> = 1,8·V<sub>r</sub> (compromisso da figura 7), dispersão de 2 % de L<sub>p</sub> (L<sub>lk</sub> = 6,0 µH) e I<sub>p</sub> = 2,12 A:

$$V_c=1{,}8\,V_r=1{,}8\times 76,2=137,2\ \text{V}\qquad E=\frac{1}{2}L_{lk}\,I_p^2=\frac{1}{2}\times 6,0\cdot 10^{-6}\times 2,12^2=13,5\ \mu\text{J}$$

$$P=E\,f_s\,\frac{V_c}{V_c-V_r}=13,5\cdot 10^{-6}\times 65\,000\times\frac{ 137,2 }{ 137,2-76,2 }=\mathbf{ 1,98 }\ \text{W}$$

$$R=\frac{V_c^2}{P}=\frac{ 137,2^2}{ 1,98 }=\mathbf{ 9,5 }\ \text{kΩ}$$

Adota-se **R5 ∥ R6 = 2 × 18 kΩ = 9 kΩ**. C para ondulação de V<sub>c</sub> de 10 %:

$$C\geq\frac{1}{0{,}1\,R\,f_s}=\frac{1}{0{,}1\times 9,5\cdot 10^{3}\times 65\,000}=16,2\ \text{nF}\ \Rightarrow\ C_2=\mathbf{22}\ \text{nF / 630 V}$$

**Grampo montado:** com R = 9 kΩ, V<sub>c</sub> sai de V<sub>c</sub>(V<sub>c</sub> − V<sub>r</sub>) = E·f<sub>s</sub>·R: 134,8 V com L<sub>lk</sub> = 2 % e 153,4 V com 3 % (projeto: 137,2 V). Em 264 V~:

$$P=\frac{V_c^2}{R}=\frac{ 134,8^2}{9000}=\mathbf{ 2,02 }\ \text{W}\ (\text{3 \%: } 2,62\ \text{W})$$

$$V_{ds}=V_{b,\text{máx}}+V_c=369,6+134,8=\mathbf{ 504 }\ \text{V}\ (L_{lk}=2\ \%)\qquad V_{ds}=369,6+153,4=\mathbf{ 523 }\ \text{V}\ (L_{lk}=3\ \%)$$

**Limite de corrente:** com I<sub>lim,máx</sub> = 3,73 A e L<sub>lk</sub> = 3 %, **P<sub>lim</sub> = 6,0 W**, 3,0 W por resistor: a nominal do PR03, sem folga, aceita porque só dura até o *hiccup* (seção 4.9). Resistores de **3 W (PR03)**, 1,0 W cada em regime (2 %).

Diodo **UF4007** (1 A, 1000 V, t<sub>rr</sub> 75 ns, datasheet), conduzindo ≈ 209 ns por ciclo (projeto, 2 %).
:::

**Tabela 9 – Compromisso do grampo com a dispersão (V<sub>c</sub> = 1,8·V<sub>r</sub>, R calculado para cada L<sub>lk</sub>) [C].**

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

- **Tensão de grampo:** 1,8·V<sub>r</sub> deixa o dreno em 504 V (montado, 2 %) com ≈ 2 W, a segunda maior perda do orçamento.
- **Sensibilidade:** com 3 % o cálculo dá 523 V, 0,6 % acima do critério. A simulação, com a recuperação de D2 e a capacitância do dreno, dá 498 V (seção 5.6). A dispersão real é medida no T1 antes da montagem.
- **Necessidade:** sem grampo o dreno iria a 856 V (figura 8).
- **Alternativa descartada:** TVS P6KE180A, que levaria o dreno a ≈ 616 V.
- **C2:** **filme de polipropileno**, que suporta o pulso de I<sub>p</sub> a cada bloqueio com perdas muito baixas.

### 4.7 Secundário e diodo de saída

**Função.** Retificar a corrente do secundário.

**Critério** (Aula 03, slide 8; Aula 02, slides 7 e 15). Tensão reversa simulada ≤ 80 % de V<sub>RRM</sub> (critério do projeto), correntes, perdas e temperatura.

::: calc
Memória de cálculo 8 – diodo de saída e amortecimento (`semicondutores.py`, `snubber.py`)

Em 264 V~, V<sub>D,rev</sub> = 74 V calculado (seção 4.4.1) e 85–86 V simulado [S] (89 V com L<sub>lk</sub> = 3 %): a dispersão oscila com a capacitância do diodo. Com 100 V seriam 86 % da nominal. Escolhe-se a **classe de 150 V** (57 %).

**STPS20150CT** (2 × 10 A, anodos em paralelo), modelo do datasheet V<sub>0</sub> = 0,64 V e R<sub>d</sub> = 5,5 mΩ. Em MCD as correntes do secundário em plena carga são iguais em qualquer rede: pico I<sub>s,pk</sub> = 12,7 A, média I<sub>s,méd</sub> = I<sub>o</sub> = 3 A e eficaz I<sub>s,rms</sub> = 5,42 A.

$$P_D=V_0\,I_{s,\text{méd}}+R_d\,I_{s,\text{rms}}^2=0,64\times 3+5,5\cdot 10^{-3}\times 5,42^2=\mathbf{ 2,08 }\ \text{W}$$

$$T_j=T_a+P_D\,R_{\theta JA}=40+2,08\times 62\approx\mathbf{ 165 }\ \text{°C}\quad(\text{sem dissipador},\ T_{j,\text{máx}}=175\ {}^\circ\text{C})\ \Rightarrow\ \text{dissipador obrigatório}$$

RC para a ressonância da dispersão de projeto (2 % de L<sub>p</sub>) refletida ao secundário com C<sub>j</sub> ≈ 2 × 400 pF:

$$L_{lk,s}=\frac{0{,}02\,L_p}{n^2}=\frac{0{,}02\times 299,4\cdot 10^{-6}}{ 6,00^2}=166\ \text{nH}\qquad f_{\text{osc}}=\frac{1}{2\pi\sqrt{L_{lk,s}\,C_j}}=\frac{1}{2\pi\sqrt{ 166\cdot 10^{-9}\times 800\cdot 10^{-12}}}=13,8\ \text{MHz}$$

$$R=\sqrt{\frac{L_{lk,s}}{C_j}}=\sqrt{\frac{ 166\cdot 10^{-9}}{800\cdot 10^{-12}}}=14,4\ \Omega\ \Rightarrow\ R_{15}=\mathbf{ 15 }\ \Omega$$

C ≈ 3·C<sub>j</sub> → **C9 = 2,2 nF / 250 V, filme PP**. O resistor dissipa a energia de C9 a cada ciclo. Em 264 V~:

$$P_{RC}\approx C\,V_{D,\text{rev}}^2\,f_s=2,2\cdot 10^{-9}\times 73,6^2\times 65\,000\approx\mathbf{ 0,77 }\ \text{W}\ \Rightarrow\ R_{15}\ \text{de 2 W}$$

A mesma conta dá 0,15 W em 90 V~ e 0,57 W em 220 V~. A simulação com os modelos dos fabricantes mede 0,11 / 0,42 / 0,59 W em 90 / 220 / 264 V~ [S]: a conta é um limite superior, porque parte das transições de tensão no diodo é lenta em relação a R15·C9 (33 ns). Essa perda entra no orçamento da tabela 16.
:::

**Decisão e tecnologia.**

- **Schottky:** queda baixa e sem recuperação reversa. Mesmo assim é a maior perda da fonte, pois conduz toda a corrente de saída.
- **Classe de tensão:** pela tensão simulada, porque a oscilação soma ≈ 12 V ao valor ideal.
- **C9:** filme PP, pelos pulsos de alta frequência, com folga de 250 V sobre 86 V.

### 4.8 Filtro de saída

**Função.** Entregar 12 V com ondulação ≤ 120 mV.

**Critério** (Aula 03, slide 49). Capacitância mínima, RSE, corrente eficaz, tensão, temperatura e custo.

::: calc
Memória de cálculo 9 – banco de saída e pós-filtro (`saida.py`; Aula 03)

Em plena carga o diodo conduz D<sub>2</sub> = 0,542 do período em qualquer rede (em MCD só depende da carga). No resto, o banco fornece I<sub>o</sub> sozinho (ΔV = I·Δt/C, Aula 03, slides 66–68). Reservando ΔV<sub>C</sub> = 50 mV para a parcela capacitiva:

$$C_{\text{mín}}=\frac{I_o\,(1-D_2)}{f_s\,\Delta V_C}=\frac{3\times(1-0,542)}{65\,000\times 0{,}05}=\mathbf{ 422 }\ \text{µF}$$

Os 70 mV restantes ficam para a RSE (ΔV ≈ RSE·ΔI, Aula 03, slide 50), percorrida pelo degrau I<sub>s,pk</sub> na entrada em condução do diodo:

$$RSE_{\text{máx}}=\frac{\Delta V_o-\Delta V_C}{I_{s,pk}}=\frac{0{,}12-0{,}05}{ 12,7 }=\mathbf{ 5,5 }\ \text{mΩ}$$

Impraticável com um só eletrolítico: usa-se banco em paralelo e pós-filtro LC. O banco precisa de:

- corrente eficaz I<sub>C,rms</sub> = 4,51 A (catálogo a 105 °C / 100 kHz)
- tensão nominal de 25 V (≥ 1,5–2·V<sub>o</sub>)
- vida: a série ZLH é de 10 000 h a 105 °C. Com I/I<sub>R</sub> = 4,51/6,8 = 0,67 e T<sub>A</sub> = 40 °C, o ponto fica abaixo da curva de 200 000 h do slide 39 da Aula 03.

Com **3 × Rubycon ZLH 1000µF/25V (10x23)** (tabela 10): RSE<sub>eq</sub> = 19 mΩ / 3 = 6,3 mΩ (catálogo) e I<sub>ripple</sub> = 6,8 A ≥ 4,51 A. Ondulação no banco, antes do pós-filtro (RSE + capacitiva):

$$\Delta V_1=I_{s,pk}\,RSE_{eq}+\frac{I_o\,(1-D_2)}{f_s\,C}=12,74\times\frac{19}{3}\cdot 10^{-3}+\frac{3\times(1-0,542)}{65\,000\times 3000\cdot 10^{-6}}$$

$$\Delta V_1=80,7\ \text{mV}+7,0\ \text{mV}=\mathbf{ 88 }\ \text{mV}$$

Pós-filtro L2 = 3,3 µH e C13 = 470 µF (RSE 40 mΩ):

$$f_c=\frac{1}{2\pi\sqrt{L_2\,C_{13}}}=\frac{1}{2\pi\sqrt{ 3,3\cdot 10^{-6}\times 470\cdot 10^{-6}}}=\mathbf{ 4,0 }\ \text{kHz}$$

Em 65 kHz o LC ideal atenuaria 40·log(65/4,0) ≈ 48 dB. A RSE de C13 limita a A ≈ 30,5 dB. Ondulação na saída, depois do pós-filtro:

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

- **Banco C10–C12:** limitado pela corrente eficaz (4,51 A), não pela capacitância (422 µF bastariam). Três eletrolíticos de baixa RSE dividem corrente e RSE.
- **Pós-filtro L2–C13:** leva a ondulação de 88 mV (banco) a 2,6 mV (saída) com um capacitor pequeno.
- **Montagem opcional:** os 88 mV sem o LC já atendem à meta, mas não incluem os picos de comutação. O LC fica na placa e a montagem é decidida na bancada (seção 4.13).
### 4.9 Circuito de comando: UC3845, partida, auxiliar, driver e proteção de curto

**Função.** Gerar o PWM, limitar a corrente, comandar o MOSFET e proteger a fonte contra curto. **Critério.** Datasheet do UC3845 (SLUS223) e Aula 05 (slides 9–12 e 41).

::: calc
Memória de cálculo 10 – oscilador, sensor de corrente, partida e driver (`uc3845.py`; datasheet SLUS223; Aula 05, slides 9–12; Aula 07, slide 23)

**Oscilador.** A saída do UC3845 comuta na metade da frequência do oscilador (D ≤ 50 %). Para f<sub>s</sub> = 65 kHz, o alvo é f<sub>osc</sub> = 2·f<sub>s</sub> = 130 kHz. Com C<sub>T</sub> = 2,2 nF (C0G):

$$R_T=\frac{1{,}72}{f_{\text{osc}}\,C_T}=\frac{1{,}72}{130\,000\times 2{,}2\cdot 10^{-9}}=6,01\ \text{k}\Omega\ \Rightarrow\ \mathbf{ 6,04 }\ \text{kΩ (E96)}$$

Com o valor E96 montado:

$$f_{\text{osc}}=\frac{1{,}72}{R_T\,C_T}=\frac{1{,}72}{ 6,04\cdot 10^{3}\times 2{,}2\cdot 10^{-9}}=129,4\ \text{kHz}\qquad f_s=\frac{f_{\text{osc}}}{2}=\mathbf{ 64,7 }\ \text{kHz}$$

A diferença para os 65 kHz nominais é de 0,4 %: **as demais contas usam f<sub>s</sub> = 65 kHz**, e 64,7 kHz só volta na comparação com a simulação. Tempo morto: t<sub>dead</sub> = C<sub>T</sub>·ΔV/I<sub>dis</sub> = 2,2 nF × 1,6 V/8,3 mA = 424 ns (valores típicos do datasheet).

**Sensor de corrente.** O limite mínimo (limiar de 0,9 V do pino CS) fica 25 % acima do pico do primário em plena carga, I<sub>p</sub> = 2,12 A (em MCD, igual em qualquer rede):

$$R_s\approx\frac{0{,}9}{1{,}25\,I_p}=\frac{0{,}9}{1{,}25\times 2,12}=0,339\ \Omega\ \Rightarrow\ \mathbf{R_s=2\times 0{,}68\ \Omega\ /\ 1\ W=0,34\ \Omega}$$

$$I_{\text{lim,mín}}=\frac{0{,}9}{R_s}=\frac{0{,}9}{ 0,34 }=\mathbf{ 2,65 }\ \text{A}\quad(I_{\text{lim,mín}}/I_p=1,25)$$

O limite máximo soma ao limiar de 1,1 V o sobrepasso do atraso (t<sub>d</sub> ≤ 300 ns, datasheet) e do filtro (τ = 100 ns) com V<sub>b,máx</sub> (264 V~):

$$I_{\text{lim,máx}}=\frac{1{,}1}{R_s}+\frac{V_{b,\text{máx}}\,(t_d+\tau)}{L_p}=3,24+\frac{ 369,6\times 400\cdot 10^{-9}}{ 299,4\cdot 10^{-6}}=\mathbf{ 3,73 }\ \text{A}$$

A potência usa a corrente eficaz de 90 V~ (pior caso), metade em cada resistor de 1 W:

$$P_{R_s}=I_{p,\text{rms}}^2(90\ \text{V}\!\sim)\,R_s=0,773^2\times 0,34=0,20\ \text{W}$$

O filtro do CS (R11 = 1000 Ω, C3 = 100 pF, junto ao CI) impede que o pico da entrada em condução encerre o pulso antes da hora. τ fica abaixo de metade do menor t<sub>on</sub> (264 V~, 10 % de carga):

$$\tau=R_{11}\,C_3=1000\times 100\cdot 10^{-12}=\mathbf{ 100 }\ \text{ns}<\frac{t_{on,\text{mín}}}{2}=\frac{ 555 }{2}\ \text{ns}$$

**Partida.** R<sub>start</sub> = 2 × 82 kΩ / 1 W = 164 kΩ (*bulk* → VCC) deve fornecer os 0,5 mA máximos de partida do UC3845**B** no vale do *bulk* em 90 V~:

$$I_{\text{start}}=\frac{V_{b,\text{mín}}-V_{CC,on}}{R_{\text{start}}}=\frac{ 104,1-8{,}4}{164\,000}=\mathbf{ 0,58 }\ \text{mA}\geq 0{,}5\ \text{mA}$$

No vale de projeto do T1 (94,6 V) a corrente cai para 0,526 mA, e com R<sub>start</sub> 5 % acima do nominal para 0,501 mA: a partida em 90 V~ fica no limite nesse pior caso. Sem o sufixo B (até 1 mA) o CI não partiria em 90 V~. Depois, C<sub>VCC</sub> = 220 µF sustenta o CI até o auxiliar assumir, com 17 mA máximos (datasheet) mais o *gate* (34 nC por ciclo, o dobro do Q<sub>g</sub>):

$$I_{CC,\text{máx}}=17\ \text{mA}+Q_{g,\text{ef}}\,f_s=17\ \text{mA}+34\ \text{nC}\times 65\ \text{kHz}=\mathbf{ 19,2 }\ \text{mA}$$

$$t_{\text{hold}}=\frac{C_{VCC}\,(8{,}4-7{,}6)}{I_{CC,\text{máx}}}=\frac{220\cdot 10^{-6}\times 0{,}8}{ 19,2\cdot 10^{-3}}=\mathbf{ 9,2 }\ \text{ms}$$

O auxiliar assume em menos de 6 ms [S].

**Auxiliar.** Com V<sub>F</sub> = 0,7 V no diodo de saída e 0,9 V no UF4004 (D4), a tensão fica abaixo dos 30 V do zener interno do CI:

$$V_{aux}=\frac{N_{aux}}{N_s}\,(V_o+V_F)=\frac{ 7 }{ 5 }\times 12{,}7=17,8\ \text{V}\qquad V_{CC,aux}=V_{aux}-V_{D4}=17,8-0{,}9=\mathbf{ 16,9 }\ \text{V}$$

**R13 = 47 Ω** em série com o auxiliar equilibra o hiccup e o VCC em carga leve (tabela 11).

**Driver.** Saída *totem-pole* de ±1 A do próprio CI, com **R<sub>g</sub> = 10 Ω**, um 1N4148 em antiparalelo (bloqueio mais rápido) e 10 kΩ entre *gate* e *source* (Aula 05, slides 10–12).

**Rampa.** Desnecessária em MCD com D &lt; 0,5 (m<sub>2</sub> = R<sub>s</sub>·V<sub>r</sub>/L<sub>p</sub> = 0,34 × 76,2/299,4 µH = 86,5 mV/µs). A placa reserva um resistor de ≈ 5,1 kΩ.
:::

**VCC em carga leve.** A corrente do CI passa por R13 só durante D<sub>2</sub>: VCC ≈ V<sub>aux</sub> − V<sub>D4</sub> − I<sub>CC</sub>·R13/D<sub>2</sub>. R13 grande garante o hiccup, mas com D<sub>2</sub> pequeno aproxima o VCC do UVLO. Critério: VCC ≥ 7,6 + 1 = 8,6 V com I<sub>CC,máx</sub>. Em 5 % de carga, 16,9 − 19,2 mA × 47 Ω/0,121 = 9,4 V: atende. Na simulação há mais folga (o pico de dispersão também carrega C<sub>VCC</sub>).

**Tabela 11 – VCC em função da carga: cálculo (I<sub>CC</sub> típico e máximo) [C] × simulação (VCC mínimo, 90–264 V~) [S].**

| Carga | I<sub>p</sub> (A) | D<sub>2</sub> | VCC [C] I<sub>CC</sub> típ. (V) | VCC [C] I<sub>CC</sub> máx. (V) | VCC mínimo [S] (V) |
|---|---|---|---|---|---|
| 100 % | 2,12 | 0,542 | 15,6 | 15,2 | 16,2–16,3 |
| 50 % | 1,50 | 0,384 | 15,1 | 14,5 | 15,7–15,9 |
| 20 % | 0,95 | 0,243 | 14,1 | 13,2 | — |
| 10 % | 0,67 | 0,172 | 13,0 | 11,6 | 13,8–14,0 |
| 5 % | 0,47 | 0,121 | 11,4 | 9,4 | 12,2–12,5 |

**Tempo de partida.** A tabela 12 usa t = C<sub>VCC</sub>·8,4 V/(I<sub>R</sub> − 0,3 mA), com I<sub>R</sub> = (V<sub>bulk</sub> − 4,2 V)/R<sub>start</sub> (VCC médio na carga) e 0,3 mA de partida típica. Com a máxima (0,5 mA) a simulação dá 7,3 s em 90 V~ e 1,1 s em 264 V~ [S], aceitável numa fonte de mesa. Um produto usaria 2 × 68 kΩ ou partida ativa.

**Tabela 12 – Tempo de partida pelo resistor (I<sub>CC,start</sub> típico 0,3 mA) [C].**

| V<sub>ac</sub> | V<sub>bulk</sub> pico (V) | I em R<sub>start</sub> (mA) | I líquida para C<sub>VCC</sub> (mA) | t até o UVLO (s) | P em R<sub>start</sub> (W) |
|---|---|---|---|---|---|
| 90 | 124 | 0,73 | 0,43 | 4,3 | 0,09 |
| 127 | 176 | 1,05 | 0,75 | 2,5 | 0,19 |
| 220 | 307 | 1,85 | 1,55 | 1,2 | 0,58 |
| 264 | 370 | 2,23 | 1,93 | 1,0 | 0,83 |

::: calc
Memória de cálculo 11 – proteção de curto-circuito por hiccup (`uc3845.py`; simulação na seção 5.5)

Em curto o auxiliar cai a ≈ 1 V e não alimenta o CI. Com o pico do *bulk* em 220 V~ e VCC ≈ 8 V (meio da janela de 7,6 a 8,4 V), R<sub>start</sub> fornece:

$$I_{\text{start}}=\frac{V_{b}(220\ \text{V}\!\sim)-8}{R_{\text{start}}}=\frac{ 307,5-8}{164\,000}=1,83\ \text{mA}$$

Com I<sub>CC</sub> típico = 12 mA (datasheet) + 34 nC × 65 kHz = 14,2 mA, C<sub>VCC</sub> descarrega de V<sub>CC,aux</sub> até 7,6 V:

$$t_{UVLO}=\frac{C_{VCC}\,(V_{CC,aux}-7{,}6)}{I_{CC}-I_{\text{start}}}=\frac{220\cdot 10^{-6}\times(16,9-7{,}6)}{(14,2-1,83)\cdot 10^{-3}}=\mathbf{ 165 }\ \text{ms}$$

Desligado o CI, R<sub>start</sub> recarrega C<sub>VCC</sub> de 7,6 a 8,4 V, menos os 0,5 mA de partida:

$$t_{\text{recarga}}=\frac{C_{VCC}\cdot 0{,}8}{I_{\text{start}}-0{,}5\ \text{mA}}=\frac{220\cdot 10^{-6}\times 0{,}8}{ 1,33\cdot 10^{-3}}=\mathbf{ 133 }\ \text{ms}$$

Religado, o CI opera até o VCC cair de 8,4 a 7,6 V:

$$t_{\text{ligado}}=\frac{C_{VCC}\cdot 0{,}8}{I_{CC}-I_{\text{start}}}=\frac{220\cdot 10^{-6}\times 0{,}8}{(14,2-1,83)\cdot 10^{-3}}=\mathbf{ 14,2 }\ \text{ms}$$

$$\delta_{\text{falha}}=\frac{t_{\text{ligado}}}{t_{\text{ligado}}+t_{\text{recarga}}}=\frac{ 14,2 }{ 14,2+133 }=\mathbf{ 9,7 }\ \%$$

No curto prolongado a corrente eficaz de D1 cai com a raiz desse ciclo de trabalho (tabela 13).
:::

**Tabela 13 – Hiccup calculado (C<sub>VCC</sub> = 220 µF, I<sub>CC</sub> ≈ 14,2 mA) [C].**

| V<sub>ac</sub> | t até UVLO (ms) | t recarga (ms) | t ligado por tentativa (ms) | ciclo de trabalho da falha (%) |
|---|---|---|---|---|
| 90 | 151 | 854 | 13,0 | 1,5 |
| 127 | 155 | 335 | 13,3 | 3,8 |
| 220 | 165 | 133 | 14,2 | 9,7 |
| 264 | 170 | 103 | 14,7 | 12,4 |

![Figura 10 – Curto-circuito em 220 V~ (gráfico nosso a partir da simulação): aplicação, curto sustentado até o desligamento por UVLO, recarga e religamento após a remoção; compara com os tempos da tabela 13.](assets/curto_220V_janelas.png)

<div class="note"><b>Ponto de atenção: corrente em degraus na aplicação do curto.</b> Em curto a tensão refletida no bloqueio cai a poucos volts. O MOSFET conduz pelo menos ≈ 400 ns (atraso de até 300 ns mais τ = 100 ns), e nesse tempo a corrente sobe V<sub>bulk</sub>·t<sub>on,mín</sub>/L<sub>p</sub> ≈ 0,40 A em 220 V~, que o bloqueio não retira. A corrente cresce um degrau por ciclo (<i>staircase</i>) até as quedas no diodo e nos enrolamentos equilibrarem o ciclo; o limite ciclo a ciclo não atua sobre esse tempo mínimo. Na simulação (220 V~) o transitório dura alguns milissegundos e chega a 8,21 A com 570 V no dreno. O modelo do transformador é linear: <b>no real, acima de ≈ 4,8 A o núcleo satura</b> e a corrente pode subir mais depressa. Na bancada:
<ol>
<li>Medir a corrente de dreno (sonda ou tensão em R<sub>sense</sub>, TP3) na aplicação do curto, primeiro com tensão reduzida e duração curta.</li>
<li>Comparar o pico com a I<sub>DM</sub> e a área de operação segura do STF13N65M2 (Aula 03, slide 18).</li>
<li>Se a margem for pequena, reduzir C<sub>VCC</sub> ou aumentar R13, respeitando a tabela 11.</li>
</ol></div>

![Figura 11 – Aplicação do curto em 264 V~ (gráfico nosso a partir da simulação): dreno, corrente do primário e tensão do banco de saída, sem e com um resistor de 1 Ω em paralelo com L2 (alternativa avaliada e não adotada, seção 5.9).](assets/fig_curto_264V_amort.png)

**Componentes.** UC3845BN em DIP-8 com soquete. A tecnologia dos capacitores do comando (C0G, X7R, eletrolítico) está na tabela 17.

### 4.10 Realimentação e compensação

**Função.** Manter V<sub>o</sub> = 12 V com isolação entre primário e secundário. **Critério.** Margem de fase ≥ 45° e margem de ganho ≥ 6 dB em toda a faixa de carga e de CTR do optoacoplador (TND381 da onsemi; a Aula 05, slide 44, dá o diagrama de blocos e a Aula 07, slides 13 e 23, o circuito TL431 + opto com os mesmos valores de divisor).

::: calc
Memória de cálculo 12 – divisor, planta e compensador (`compensador.py`; TND381; Aula 07, slides 13 e 23)

**Divisor.** Com resistores de 1 % no divisor do TL431:

$$V_o=2{,}495\left(1+\frac{R_a}{R_b}\right)=2{,}495\times\left(1+\frac{ 9,53 }{ 2,49 }\right)=\mathbf{ 12,04 }\ \text{V}$$

**Corrente do LED do opto.** Com VFB aterrado, o amplificador de erro do UC3845 satura em nível alto e **fornece** ao COMP I<sub>AE</sub> = 1,0 mA (típico; o datasheet dá 0,5 mA mín. e nenhum máximo). Para levar o COMP a ≈ 1,4 V (razão cíclica zero), o fototransistor absorve I<sub>AE</sub> mais a corrente de R<sub>pu</sub> = R14. O pior caso é o CTR mínimo efetivo do **LTV-817M rank A** (CTR 0,8–1,6), com 0,83 de CTR relativo a I<sub>F</sub> = 2 mA (curva do datasheet) e 0,8 para envelhecimento e temperatura:

$$CTR_{\text{mín}}=CTR_{\text{mín,rank A}}\times CTR_{\text{rel}}(2\ \text{mA})\times k_{\text{env}}=0{,}8\times 0{,}83\times 0{,}8=0,531$$

$$I_{LED,\text{nec}}=\frac{(V_{REF}-V_{COMP})/R_{pu}+I_{AE}}{CTR_{\text{mín}}}=\frac{(5-1{,}4)/(1,5\cdot 10^{3})+1{,}0\cdot 10^{-3}}{ 0,531 }=6,40\ \text{mA}$$

R19 = R<sub>LED</sub> fornece, descontado o desvio por R<sub>bias</sub> = R20 (em paralelo com o LED), com V<sub>KA,mín</sub> = 2,495 V e V<sub>F</sub> = 1,2 V:

$$I_{LED,\text{disp}}=\frac{V_o-V_{KA,\text{mín}}-V_F}{R_{LED}}-\frac{V_F}{R_{bias}}=\frac{ 12,04-2{,}495-1{,}2}{ 866 }-\frac{1{,}2}{ 1\cdot 10^{3}}=\mathbf{ 8,44 }\ \text{mA}$$

$$\text{folga}=\frac{I_{LED,\text{disp}}}{I_{LED,\text{nec}}}=\frac{ 8,44 }{ 6,40 }=\mathbf{ 1,32 }$$

Com os valores anteriores (R14 = 4,7 kΩ, R19 = 2,74 kΩ, C8 = 1 nF) a folga era 0,56 (1,85 contra 3,32 mA): com CTR mínimo a saída perderia a regulação em carga leve. Com os modelos dos fabricantes (264 V~, 5 % de carga) a saída ia a 12,61 V, contra 12,05 V com os valores novos [S]. Os três foram escalados juntos, e a malha quase não mudou:

- ganho do opto CTR·R<sub>pu</sub>/R<sub>LED</sub>: de 4,7/2,74 = 1,715 para 1,5/0,866 = 1,732
- polo R<sub>pu</sub>·C<sub>p</sub>: de 33,9 kHz para 32,2 kHz (conta abaixo).

**Polarização do TL431.** I<sub>KA</sub> ≥ V<sub>F,mín</sub>/R<sub>bias</sub> = 1,0 V/1 kΩ = 1,0 mA, acima do mínimo de 0,6 mA (datasheet).

**Polo no COMP.** R<sub>pu</sub> = 1,5 kΩ ao VREF e C<sub>p</sub> = C8 = 3,3 nF:

$$f_{p,\text{opto}}=\frac{1}{2\pi R_{pu}C_p}=\frac{1}{2\pi\times 1,5\cdot 10^{3}\times 3,3\cdot 10^{-9}}=32,2\ \text{kHz}$$

**Planta e compensador.** O modelo usa CTR = 1,0 e verifica de 0,5 a 1,6. A planta (controle → saída, modo corrente em MCD) tem:

- o polo dominante da carga com o banco de saída
- o zero da RSE do banco
- a ressonância do pós-filtro L2–C13 em 4,0 kHz
- o polo do fototransistor (≈ 10 kHz, estimado, a medir) e o polo R<sub>pu</sub>·C<sub>p</sub>.

O tipo 2 põe o zero sobre o polo da planta (f<sub>c</sub> alvo de 0,8 kHz) e dá R<sub>z</sub> = 20,94 kΩ. Adotou-se **R18 = 21,5 kΩ (E96)**, já no esquemático, em vez de 21,0 kΩ: menos de 0,2 dB de diferença, e as margens abaixo já usam 21,5 kΩ. Com **C<sub>z</sub> = 270 nF**:

$$f_z=\frac{1}{2\pi R_zC_z}=\frac{1}{2\pi\times 21,5\cdot 10^{3}\times 270\cdot 10^{-9}}=\mathbf{ 27 }\ \text{Hz}$$

**Resultado.** Em plena carga com CTR = 1,0: f<sub>c</sub> = 0,81 kHz, **margem de fase 88°** e de ganho 13 dB. A mínima de fase é 85° (10–100 % de carga, CTR 0,5–1,6, tabela 14). Com o rank B (CTR até 2,6) a margem de ganho cairia a 4,9 dB, abaixo de 6 dB: por isso o rank A.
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

**Decisão.** O cruzamento baixo (0,25 a 1,39 kHz) deixa a ressonância do pós-filtro e os polos do opto longe, com margem de fase folgada mesmo no pior CTR. As margens vêm do modelo: os degraus simulados (figura 13) mostram que não há oscilação, mas não medem a margem. C<sub>z</sub> (poliéster) e C8 (C0G) não deslocam o zero e o polo (tabela 17).

### 4.11 Dissipadores e orçamento de perdas

**Critério** (Aula 02, slides 59–62 e 71). T<sub>j</sub> ≤ 0,8·T<sub>j,máx</sub> com T<sub>a</sub> = 40 °C. Se T<sub>j</sub> sem dissipador fica abaixo do limite, o dissipador é dispensável. Senão, R<sub>θSA</sub> ≤ (0,8·T<sub>j,máx</sub> − T<sub>a</sub>)/P − R<sub>θJC</sub> − R<sub>θCS</sub>.

::: calc
Memória de cálculo 13 – dissipadores (`semicondutores.py`; Aula 02)

Cada semicondutor usa a perda em plena carga no seu pior ponto de rede, indicado no título.

**Q1 – 264 V~** (1,14 W, a comutação domina; em 90 V~ são 0,98 W, seção 4.5). TO-220FP isolado, R<sub>θJC</sub> = 5,00 °C/W, parafuso M3 e pasta, sem mica: R<sub>θCS</sub> = 1,0 °C/W (a confirmar, ver abaixo). Com o **Fischer FK 224 SA 220 1** (18 °C/W, catálogo):

$$R_{\theta SA}\leq\frac{0{,}8\times 150-40}{ 1,14 }-5,00-1,0=\mathbf{ 64 }\ \text{°C/W}$$

$$T_j=40+1,14\times(5,00+1,0+18)=\mathbf{ 67 }\ \text{°C}$$

**D1 – qualquer rede** (2,08 W: em MCD I<sub>s,rms</sub> não depende da rede, seção 4.7). A aba é o catodo (+12 V): mica e bucha isolante (Aula 02, slides 35–36), R<sub>θCS</sub> = 1,5 °C/W com pasta. Com o mesmo FK 224:

$$R_{\theta SA}\leq\frac{0{,}8\times 175-40}{ 2,08 }-1,3-1,5=\mathbf{ 45,2 }\ \text{°C/W}$$

$$T_j=40+2,08\times(1,3+1,5+18)=\mathbf{ 83 }\ \text{°C}$$

**Ponte – 90 V~ / 60 Hz** (pior corrente de entrada, seção 4.3). GBU4J, quatro diodos (dois conduzindo por vez), V<sub>0</sub> = 0,75 V, R<sub>d</sub> = 0,06 Ω e R<sub>θJA</sub> ≈ 22 °C/W. I<sub>méd</sub> e I<sub>rms</sub> são as de cada diodo:

$$P=4\left(V_0\,I_{\text{méd}}+R_d\,I_{\text{rms}}^2\right)=4\times\left(0,75\times 0,190+0,06\times 0,63^2\right)=0,67\ \text{W}$$

$$T_j=40+0,67\times 22=\mathbf{ 55 }\ \text{°C}<0{,}8\times 150=120\ \text{°C}\ \Rightarrow\ \text{dispensa dissipador}$$
:::

**Tabela 15 – Necessidade de dissipador (T<sub>a</sub> = 40 °C, plena carga; Q1 em 264 V~, D1 em qualquer rede, BR1 em 90 V~ / 60 Hz) [C].**

| Componente | Encapsulamento | P (W) | T<sub>j</sub> sem dissipador | limite 0,8·T<sub>j,máx</sub> | T<sub>j</sub> com FK 224 (18 °C/W) | Decisão |
|---|---|---|---|---|---|---|
| Q1 STF13N65M2 | TO-220FP (isolado) | 1,14 | 111 °C | 120 °C | 67 °C | **mantido**: dispensável pela regra, mas com folga de só 9 °C (seção 4.5) |
| D1 STPS20150CT | TO-220 (aba = catodo) | 2,08 | ≈ 165 °C | 140 °C | 83 °C | **obrigatório**: acima do limite sem dissipador |
| BR1 GBU4J | GBU (SIP) | 0,67 | 55 °C | 120 °C | — | **dispensa**: abaixo do limite |

**Escolha do dissipador.** Q1 e D1 usam o **Fischer FK 224 SA 220**: chapa de alumínio em U, 25 × 25,4 × 8,3 mm, 18 K/W (catálogo Fischer, pág. C 11, sem condição de ensaio), soldado à placa pelas próprias patas.

**Atenção (apêndice A).** O FK 224 é *clip-on* (lingueta de mola, sem furo M3 desenhado) e tem duas variantes (“220 1” e “220 2”) a especificar na compra. Antes de fabricar, confere-se na peça se a lingueta prende o TO-220FP (mais grosso que o TO-220) e onde ficam as patas; senão, parafuso M3, porca e pasta pelo furo do encapsulamento, furando a chapa.

Os dissipadores ficam em pé, posição em que vale o R<sub>θSA</sub> de catálogo (Aula 02, slide 37). Os resistores do grampo (até 3,0 W cada em sobrecarga), R15 e o NTC dissipam no próprio corpo e ficam longe dos eletrolíticos (Aula 08, slide 16).

Na tabela 16, a perda do MOSFET é calculada em cada tensão de rede (as de 90 e 264 V~ são as da seção 4.5). A coluna R15 é a perda do amortecedor de D1 (seção 4.7, C·V<sub>D,rev</sub>²·f<sub>s</sub> em cada tensão de rede).

**Tabela 16 – Orçamento de perdas em plena carga (W) e rendimento estimado [C].**

| V<sub>ac</sub> | MOSFET | diodo | ponte | trafo | grampo | R15 | R<sub>sense</sub> | partida | cap. saída | NTC | L<sub>LC</sub> | UC3845 | total | η (%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 90 | 0,98 | 2,08 | 0,67 | 0,81 | 2,02 | 0,15 | 0,20 | 0,09 | 0,13 | 0,80 | 0,09 | 0,22 | 8,25 | 81,4 |
| 127 | 0,90 | 2,08 | 0,45 | 0,77 | 2,02 | 0,24 | 0,13 | 0,19 | 0,13 | 0,49 | 0,09 | 0,22 | 7,72 | 82,3 |
| 220 | 1,03 | 2,08 | 0,24 | 0,74 | 2,02 | 0,57 | 0,07 | 0,58 | 0,13 | 0,23 | 0,09 | 0,22 | 8,01 | 81,8 |
| 264 | 1,14 | 2,08 | 0,20 | 0,73 | 2,02 | 0,77 | 0,06 | 0,83 | 0,13 | 0,18 | 0,09 | 0,22 | 8,47 | 81,0 |

![Figura 14 – Distribuição de perdas em plena carga: o diodo de saída e o grampo dominam (semicondutores.py) [C].](assets/perdas_semicondutores.png)

### 4.12 Resumo da escolha de capacitores e diodos

As tabelas 17 e 18 atendem ao item "escolha dos capacitores e dos diodos" do enunciado. Todos os cerâmicos têm passo de 5 mm (PTH manual).

**Tabela 17 – Tecnologia dos capacitores [C].**

| Ref. | Valor | Tecnologia | Função | Por que esta tecnologia |
|---|---|---|---|---|
| C1 | 150 µF / 400 V, 105 °C | eletrolítico de alumínio | *bulk* | só o eletrolítico guarda essa energia no volume disponível · 105 °C pela vida útil |
| CX1, CX2 | 220 nF e 100 nF | filme, classe **X2** | filtro de modo diferencial | autorregenerante e falha em aberto · exigido entre fase e neutro |
| CY1 | 2,2 nF ±20 %, escolhido por medição (≤ 2,5 nF) | cerâmico classe **Y1** | filtro de modo comum, através da isolação | único tipo admitido para isolação reforçada · fuga ≤ 0,25 mA em 264 V~ |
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
| BR1 | GBU4J | ponte retificadora | V<sub>RRM</sub> ≥ 1,5·V<sub>pk,máx</sub> = 467 V<br>I<sub>pico</sub> 2,72 A em 90 V~ [C] | 600 V, 4 A, I<sub>FSM</sub> 150 A | retificação em 50/60 Hz: recuperação lenta não importa |
| D1 | STPS20150CT | retificador de saída | 86 V de pico reverso [S]<br>I<sub>s,pk</sub> 12,7 A [C] | 150 V, 2 × 10 A | Schottky: queda baixa e sem recuperação reversa |
| D2 | UF4007 | diodo do grampo RCD | bloqueia ≈ 507 V em 264 V~ (V<sub>ds,máx</sub> com o grampo de projeto, seção 4.6) [C] | 1000 V, 1 A, t<sub>rr</sub> 75 ns | ultrarrápido, para não devolver a energia do grampo |
| D4 | UF4004 | retificador do auxiliar | bloqueia ≈ 103 V em 264 V~ (V<sub>b,máx</sub>·N<sub>aux</sub>/N<sub>p</sub> + V<sub>CC,aux</sub>) [C] | 400 V, 1 A | ultrarrápido, opera em 65 kHz |
| D3 | 1N4148 | descarga do *gate* | sinal (≤ 15 V) | 100 V, 200 mA | sinal rápido, acelera o bloqueio de Q1 |

### 4.13 Avaliação de simplificações

Cada componente foi revisto com a pergunta "pode sair ou ser mais simples?" (tabela 19). Nada que a conta ou a simulação mostrem necessário foi retirado; o que depende de medição fica para a bancada.

**Tabela 19 – Avaliação de simplificações.**

| Item | Avaliação | Decisão |
|---|---|---|
| Pós-filtro L2 + C13 | Sem ele a ondulação estimada no banco é 88 mV, abaixo dos 120 mV. A estimativa só considera RSE e capacitância; os picos de comutação (dispersão e recuperação) somam-se a ela, e a margem é pequena. | **Mantido na placa como montagem opcional.** Na bancada mede-se a ondulação com e sem ele (sem ele, L2 vira *jumper* de fio e C13 não é montado). Na configuração escolhida repetem-se os degraus de carga (a ressonância do LC entra na malha) e o ensaio de curto. |
| Banco C10–C12 (3 × 1000 µF) | Corrente eficaz no banco: 4,51 A. Três capacitores suportam 3 × 2,25 = 6,75 A (catálogo, 105 °C). Com dois, 4,5 A, a folga seria nula. | **Mantidos os três.** |
| C5 = 220 µF (VCC) | A partida leva 7,3 s em 90 V~ no pior caso (I<sub>start</sub> máximo do CI). Com 100 µF ficaria 220/100 = 2,2 vezes mais rápida, mas t<sub>hold</sub> cairia de 9,2 ms para ≈ 4 ms, menos que os ≈ 6 ms que o auxiliar leva para assumir, e os tempos do hiccup mudariam na mesma proporção. | **Mantido 220 µF.** 100 µF fica como candidato para simulação e bancada (VCC mínimo na partida a 90 V~ e hiccup). |
| Pares R9/R10, R5/R6, R1/R2, R3/R4 | R9/R10 (2 × 0,68 Ω / 1 W): R<sub>s</sub> = 0,34 Ω com valores comerciais e potência dividida.<br>R5/R6 (2 × 18 kΩ / 3 W): até 6,0 W no limite de corrente, 3,0 W em cada.<br>R1/R2 (2 × 470 kΩ) e R3/R4 (2 × 82 kΩ): o pico de 264·√2 = 373 V passa da tensão de trabalho de um resistor de ¼ W (≈ 250 V), e a partida dissipa até 0,83 W em 264 V~. | **Mantidos os pares** (divisão de calor e de tensão, valores comerciais). |
| Fusível | Um fusível de 250 V ficaria abaixo dos 264 V~ (seção 4.1). | **Littelfuse 383 (TR5, T 2 A, 300 V~)** soldado nas ilhas. Com o soquete 560 (250 V), a entrada fica limitada a 250 V~. |
| Demais blocos | Controle (filtro do CS, compensador, desacoplamentos), proteções (NTC, varistor, hiccup), filtro de EMI, D1 de 150 V e dissipadores são exigidos pelo enunciado ou pelas margens das seções 4.1 a 4.11. | **Mantidos**, com a justificativa de cada seção. |

### 4.14 Verificação dos componentes por bloco

Cada componente foi conferido de novo contra datasheets, notas de aplicação (TI SLUS223, onsemi AN-4147 e AN-4137, TND381, Todd/Unitrode) e normas (IEC 62368-1, IPC-2221B). O detalhe está no apêndice A, e `02_Calculos/verificacao_blocos.py` refaz as contas.

**Tabela 19a – Resultado da verificação por bloco [C].**

| Bloco | Situação | Ação |
|---|---|---|
| 1. Entrada e proteções | J1, RT1 e RV1 atendem<br>F1 com ressalva | F1 = Littelfuse 383 (300 V) · soquete 560 só até 250 V~<br>RT1 **trocado** pelo SL10 10003 (17 J, passo 7,8 mm, *footprint* novo): o SL10 10002 (10 J) só atendia até ≈ 230 V~ |
| 2. Filtro de EMI | todos atendem | fuga do CY1 de 0,25 mA (limite ES1 de 0,5 mA da IEC 62368-1)<br>descarga das X a 60 V em 0,55 s (norma: 2 s) |
| 3. Retificador e barramento | atendem | C1 com 86 % da corrente eficaz nominal (componentes de baixa frequência e de 65 kHz somados em quadratura) |
| 4. Partida e VCC | atendem | exige o UC3845**B** (I<sub>start</sub> ≤ 0,5 mA) |
| 5. Oscilador e referência | atendem | — |
| 6. Chave e acionamento | Q1, R7, D3, R8 atendem<br>HS1 com ressalva | conferir a variante e a fixação do FK 224 no TO-220FP |
| 7. Sensor de corrente | atendem | — |
| 8. Grampo RCD | atendem | — |
| 9. Transformador | atende | medir o carretel e L<sub>p</sub> · B<sub>sat</sub> a 100 °C é extrapolado da curva de 80 °C |
| 10. Retificador de saída | atendem | — |
| 11. Filtro de saída | atendem | — |
| 12. Realimentação | **corrigido** | R14 4,7 kΩ → 1,5 kΩ, R19 2,74 kΩ → 866 Ω, C8 1 nF → 3,3 nF (seção 4.10) |

Na placa mudaram só os valores da realimentação e o *footprint* do RT1 (passo de 7,8 mm, furo do terminal 2 deslocado 2,8 mm sobre a trilha existente, DRC 0/0). As demais ressalvas dependem da peça comprada (FK 224, carretel do T1) ou da tensão do ensaio (soquete do fusível).

## 5. Simulação

### 5.1 Modelos e configuração

A simulação foi feita no LTspice, com os valores do cálculo, em dois conjuntos.

- **Lote principal (34 casos, tabela 20).** As *netlists* são geradas por `03_Simulacao/gera_netlist.py` e as grandezas são extraídas por comandos `.meas` e pela releitura dos arquivos `.raw`. Modelos ajustados aos datasheets:
  - UC3845 comportamental: oscilador 1,72/(R<sub>T</sub>C<sub>T</sub>), *latch* com D ≤ 50 %, comparador de 1 V com ganho (V<sub>COMP</sub> − 1,4)/3 e atraso de 150 ns, UVLO 8,4/7,6 V, I<sub>start</sub> de 0,5 mA (máximo), I<sub>CC</sub> de 11 mA (17 mA nos casos de verificação) e zener de 34 V.
  - MOSFET: VDMOS do STP13N65M2 (mesmo *die* do STF13N65M2), com C<sub>iss</sub>, R<sub>g</sub> e V<sub>th</sub> do datasheet e R<sub>DS(on)</sub> a T<sub>j</sub> ≈ 72 °C, acima dos 67 °C da tabela 15 (conservador).
  - Diodos com V<sub>F</sub>, C<sub>j</sub> e t<sub>rr</sub> de catálogo. TL431 e optoacoplador comportamentais.
  - Transformador linear, sem saturação (seção 2.4): L<sub>p</sub> = 299,4 µH, N<sub>p</sub>:N<sub>s</sub>:N<sub>aux</sub> = 30:5:7 e L<sub>lk</sub> = 2 %.

  Dele vêm as tabelas das seções 5.3 a 5.6.
- **Esquemático com os modelos dos fabricantes** (figura 15), desenhado a partir da *netlist* do KiCad, com os componentes, redes e pontos de teste da placa. Usa os modelos de D1 (ST), de D2, D4 e BR1 (Vishay), do TL431 (TI) e, da biblioteca do LTspice, do 1N4148 e do optoacoplador. Q1 e U1 ficam com os modelos ajustados (seção 5.7). Foram rodados cinco casos: 90, 220 e 264 V~ com plena carga, 264 V~ com 5 % de carga e partida em 90 V~. Dele vêm as figuras 16 a 25.

<div class="rot">

![Figura 15 – Esquemático LTspice da fonte com os mesmos componentes e redes da placa (KiCad), organizado nos blocos da placa e com os pontos de teste TP1 a TP11 [S] (girado 90° para caber na página).](assets/lt_00_esquema_220V_rot.png)

</div>

### 5.2 Casos simulados

A tabela 20 dá o objetivo e a janela de medição de cada caso. A partida a frio tem duas etapas: a pré-carga leva o VCC até o UVLO com o I<sub>start</sub> máximo, e a tensão de *bulk* e a fase da rede desse instante passam para o modelo de comutação.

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

As tabelas 21 e 22 comparam o cálculo (tabelas 6 e 16) com o lote principal: esforços ponto a ponto e perdas em plena carga. A ondulação aparece como de comutação (20 períodos) e como excursão total em ciclos da rede.

**Tabela 21 – Cálculo [C] × simulação [S] em regime permanente.**

{{regime}}

**Tabela 22 – Perdas e rendimento em plena carga [C] × [S].**

{{perdas}}

As figuras 16 a 24 são capturas da janela de curvas do LTspice, abertas sobre os resultados da simulação com os modelos dos fabricantes. A faixa embaixo de cada captura traz os valores medidos na simulação e os de cálculo; as demais capturas, por componente, estão na seção 5.10.

**Primário** (figuras 16 e 17, plena carga, modelos dos fabricantes). A corrente do primário sobe em rampa até ≈ 2,05 A em 220 V~ (cálculo: I<sub>p</sub> = 2,12 A, igual em qualquer rede na MCD). O dreno fica em V<sub>bulk</sub> + V<sub>r</sub> enquanto o secundário conduz, com o pico da dispersão cortado pelo grampo, e oscila após a desmagnetização (MCD). Em 264 V~ o dreno chega a 478 V (74 % de 650 V), contra 483 V no lote principal e 507 V no cálculo (grampo em 1,8·V<sub>r</sub>).

<div class="wide">

![Figura 16 – Captura do LTspice, 220 V~ e 3 A: tensão de dreno (TP2), tensão do grampo e corrente do primário, com os valores medidos e os de cálculo [S].](assets/cap_C05_Q1_dreno_220V.png)

</div>

<div class="wide">

![Figura 17 – Captura do LTspice, 264 V~ e 3 A: os mesmos sinais; dreno máximo de 478 V [S].](assets/cap_C04_Q1_dreno_264V.png)

</div>

**Comando e diodo de saída** (plena carga, modelos dos fabricantes). O pico de borda da entrada em condução, visível em SW (TP3, sobre R<sub>sense</sub>), chega atenuado em CS (TP8, após o filtro R11/C3) e não encerra o pulso antes da hora (figura 18). A corrente de D1 zera antes do novo ciclo (MCD, figura 19). A tensão reversa em D1 chega a 75 V em 220 V~ e a 87 V em 264 V~, com a oscilação amortecida pelo RC R15/C9.

<div class="wide">

![Figura 18 – Captura do LTspice, entrada em condução em 220 V~: saída do U1 e gate (TP4); tensão no R<sub>sense</sub> antes (SW, TP3) e depois (CS, TP8) do filtro; dreno [S].](assets/cap_C08_gate_entrada_conducao_220V.png)

</div>

<div class="wide">

![Figura 19 – Captura do LTspice, 220 V~: corrente e tensão no diodo de saída D1 (modelo ST): MCD e tensão reversa de 75 V (V<sub>RRM</sub> = 150 V) [S].](assets/cap_C10b_D1_secundario_220V.png)

</div>

**Saída e entrada** (plena carga, modelos dos fabricantes). Em 220 V~, V<sub>o</sub> = 12,049 V com 3,2 mV de ondulação de comutação (figura 20). Em 90 V~ / 50 Hz, C1 tem vale de 103,4 V e ondulação de 20,5 V, contra 104,1 V e 19,9 V no cálculo da seção 4.3 (figura 21).

<div class="wide">

![Figura 20 – Captura do LTspice, 220 V~: ondulação sobre C10–C12, na saída (TP10–TP11) e corrente nos capacitores [S].](assets/cap_C11_saida_ondulacao_220V.png)

</div>

<div class="wide">

![Figura 21 – Captura do LTspice: tensão em C1 (TP1) e corrente da rede em 90 V~ / 50 Hz, plena carga [S].](assets/cap_C01_entrada_90V.png)

</div>

**Análise.** A tensão de saída fica entre 12,067 e 12,079 V em toda a faixa (regulação de linha e carga < 0,1 %). Em 90 V~ com plena carga, a corrente de pico do primário difere -3,4 % da teoria (limiar efetivo do comparador e atraso do filtro), I<sub>s,pk</sub> +9,4 %, I<sub>s,rms</sub> -10,0 % (a teoria integra o triângulo ideal no vale de V<sub>bulk</sub>) e V<sub>ds</sub> -4,7 % em 264 V~ com plena carga (grampo real abaixo de 1,8·V<sub>r</sub>).

Fora de ±10 % ficam I<sub>s,rms</sub> em quase todos os pontos, I<sub>s,pk</sub> com 10 % de carga e V<sub>ds</sub> com 10 e 50 % de carga (tabela 27). Todos são para menos (a favor da segurança), pelas mesmas hipóteses do cálculo. Com pouca carga há menos energia de dispersão e o grampo fica ainda mais baixo.

Em 220 V~ com plena carga, o rendimento simulado é 84,6 % (cálculo 81,8 %, meta 85 %, ressalva 6 da seção 5.9). As maiores perdas são as de D1 (1,97 W) e do grampo (1,35 W), como no orçamento da seção 4.11.

**Carga leve e VCC.** O VCC mínimo simulado por carga está na tabela 11. O pior caso é 5 % de carga, com 12,2 V em 90 V~ e 12,5 V em 264 V~, ainda com folga ≥ 1 V sobre o UVLO de 7,6 V (tabela 27). Na figura 22 (264 V~, 5 % de carga) os pulsos são curtos, o COMP fica em ≈ 1,65 V e o auxiliar mantém o VCC médio em 12,5 V.

<div class="wide">

![Figura 22 – Captura do LTspice, 5 % de carga em 264 V~: pulsos curtos, COMP e VCC mantido pelo auxiliar [S].](assets/cap_C15_carga_leve_264V.png)

</div>

### 5.4 Transitórios: partida e degraus de carga

**Partida.** Em 264 V~ com plena carga (lote principal), o dreno chega a 517 V, abaixo do critério de transitório (552 V, 85 % de 650 V) e do cálculo com o grampo a 3 % (523 V), sem sobretensão na saída (tabela 23). A figura 23 mostra a partida em 90 V~ com plena carga (modelos dos fabricantes), a partir do UVLO:

- V<sub>o</sub> chega a 11,4 V em 8,1 ms (8,7 ms no lote principal) e depois sobe no ritmo do integrador (R18·C14 = 21,5 kΩ × 270 nF ≈ 5,8 ms), até 11,96 V no fim da janela de 25 ms, sem sobretensão;
- o VCC desce só até 8,35 V antes de o auxiliar assumir;
- o COMP satura e o pico de corrente fica no limite do CI: 3,07 A, na faixa de 2,65 a 3,73 A.

**Degraus de carga** (50 ↔ 100 %, lote principal). O desvio da saída é de até 108 mV em 90 e 264 V~ e de até 196 mV em 90 V~ com CTR = 0,5, sem oscilação. Os tempos de retorno estão na tabela 23 e na figura 13.

**Malha em regime.** Em 220 V~ com plena carga, o REF do TL431 fica em 2,5 V e o COMP em ≈ 3,22 V (figura 24).

**Tabela 23 – Transitórios [S].**

{{transitorios}}

<div class="wide">

![Figura 23 – Captura do LTspice: partida em 90 V~, plena carga, a partir do UVLO: saída, VCC, COMP e corrente do primário [S].](assets/cap_C16_partida_90V.png)

</div>

<div class="wide">

![Figura 24 – Captura do LTspice: malha de realimentação em 220 V~: COMP (TP7), REF do TL431 e catodo do TL431 / anodo do LED, contra SGND [S].](assets/cap_C13_malha_tensao_220V.png)

</div>

### 5.5 Curto-circuito na saída

Em 220 V~ com plena carga (lote principal), o curto vai de 60 a 380 ms. A tabela 24 traz os valores por janela e a figura 10 (seção 4.9) mostra o transitório. O resultado atende o critério de falha e a proteção por hiccup funciona:

- **Aplicação** (2 ms): a corrente do primário sobe em degraus de 2,10 A (regime) até 8,21 A (ponto de atenção da seção 4.9), com V<sub>ds</sub> máximo de 570 V, abaixo do critério de falha (585 V). No modelo linear esse pico equivale a 0,67 T, acima de B<sub>sat</sub> = 0,39 T: o núcleo real saturaria.
- **Curto sustentado:** o limite ciclo a ciclo segura a corrente em 3,49 A (0,29 T), D1 conduz 15,7 A eficazes e o CI **desliga por UVLO** 230 ms após o início do curto, ficando desligado 127 ms. O cálculo em 220 V~ (tabela 13) previa 165 ms e 133 ms. A recarga coincide porque depende só de R<sub>start</sub>. O UVLO demora mais porque o CI do modelo consome menos (11 mA mais o *gate*, que cai quando o comando pula ciclos) que o do cálculo (≈ 14,2 mA).
- **Recuperação:** com o curto removido em 380 ms, o CI religa em 417 ms e a saída volta a 11,4 V 45,8 ms após a remoção, sem sobretensão.

Em 264 V~ o curto ideal passa do critério de falha (seção 5.9, ressalva 1).

**Tabela 24 – Curto-circuito em 220 V~ por janelas [S].**

{{curto}}

### 5.6 Tolerâncias e casos sem proteção

Três casos com plena carga testam a sensibilidade do projeto (tabela 23):

- **C1 = 120 µF (−20 %)**, 90 V~: o vale do *bulk* fica em 99,5 V e a saída continua regulada.
- **L<sub>lk</sub> = 3 %**, 264 V~: o dreno chega a 498 V (cálculo 523 V), abaixo do critério de regime (520 V, 80 % de 650 V).
- **Sem o grampo RCD**, 264 V~: o dreno chegaria a 856 V (figura 8), acima da classe do MOSFET, o que confirma a necessidade do *snubber* exigido no enunciado.

### 5.7 Teoria × simulação × modelos dos fabricantes

A tabela 25 compara cálculo, lote principal (modelos ajustados) e modelos dos fabricantes em 220 V~ com plena carga. A tabela 26 resume os demais casos. A coluna "Diferença" é a dos modelos dos fabricantes em relação aos ajustados.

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
| P<sub>in</sub> (W) | 44,01 | 43,04 | 43,22 | +0,4 % |  |
| P<sub>o</sub> (W) | 36,00 | 36,41 | 36,30 | −0,3 % |  |
| Rendimento (%) | 81,8 | 84,6 | 84,0 | −0,6 p.p. |  |
| Perda no MOSFET (W) | 1,03 | 0,75 | 0,74 | −2,2 % |  |
| Perda em D1 (W) | 2,08 | 1,97 | 2,06 | +4,3 % | V<sub>F</sub> do modelo ST, igual ao do cálculo |
| Perda no grampo RCD (W) | 2,02 | 1,35 | 1,20 | −11,2 % | o cálculo fixa V<sub>c</sub> = 1,8·V<sub>r</sub> e L<sub>lk</sub> = 2 % |
| V<sub>bulk</sub> mínima (V) | 300,3 | 298,7 | 298,3 | −0,1 % |  |

**Tabela 26 – Demais casos: modelos ajustados / modelos dos fabricantes [S] (V<sub>ds</sub> com o cálculo à frente).**

| Caso | V<sub>o</sub> (V) | V<sub>ds</sub> máx. (V): [C] / ajust. / fabr. | I<sub>s</sub> eficaz (A) | V reversa D1 (V) | VCC mín. (V) | η (%) |
|---|---|---|---|---|---|---|
| 90 V~, 100 % | 12,067 / 12,049 | 261 / 248 / 242 | 4,88 / 4,91 | 38 / 39 | 16,2 / 16,0 | 82,0 / 81,6 |
| 220 V~, 100 % | 12,068 / 12,049 | 445 / 423 / 418 | 4,87 / 4,89 | 74 / 75 | 16,3 / 16,0 | 84,6 / 84,0 |
| 264 V~, 100 % | 12,069 / 12,050 | 507 / 483 / 478 | 4,87 / 4,89 | 86 / 87 | 16,3 / 16,0 | 84,0 / 83,3 |
| 264 V~, 5 % | 12,079 / 12,051 | — / 449 / 449 | 0,47 / 0,47 | 85 / 86 | 12,5 / 12,4 | 41,9 / 39,2 |

![Figura 25 – Comparação entre os modelos dos fabricantes (linha contínua) e os modelos ajustados (tracejado): tensão de dreno, corrente do primário e corrente do secundário refletida, em 220 e 264 V~ [S].](assets/lt_10_comparacao_modelos.png)

**Análise.** Os modelos dos fabricantes confirmam o lote principal: tensões, correntes eficazes, perdas e rendimento ficam a poucos por cento, a saída regula em ≈ 12,05 V em todos os casos e a comutação fica em 64,7 kHz, sempre em MCD. As diferenças vêm dos diodos e do TL431:

- **D1 (ST):** C<sub>j</sub> maior, que cria um pico curto no início da condução (I<sub>s</sub> de pico maior) sem mudar a corrente eficaz e a perda.
- **D2 (UF4007, Vishay):** a recuperação reversa baixa alguns volts o pico do dreno e a perda no grampo.
- **U2 (TL431, TI):** regula mais perto da teoria.

Os picos de corrente são os que mais diferem. Em 90 V~ com plena carga, I<sub>p</sub> de pico é 2,34 A com os modelos dos fabricantes e 2,05 A no lote principal, abaixo do limite mínimo do CI (2,65 A). Nenhuma decisão de projeto muda.

**Limitação.** Os modelos oficiais de Q1 (ST STF13N65M2) e U1 (TI UCC28C45, equivalente do UC3845) não convergem no circuito completo: o da ST diverge na oscilação do dreno em MCD e o da TI trava o passo de tempo no início. Q1 e U1, portanto, não têm verificação independente. Sozinho, o modelo da TI dá UVLO, frequência e D<sub>máx</sub> iguais aos do modelo ajustado.

### 5.8 Verificação dos critérios de projeto

A tabela 27 confronta cada critério da seção 1.2 com o resultado. Os itens que não atendem plenamente são discutidos na seção 5.3 (desvios entre cálculo e simulação, rendimento) e na seção 5.9 (curto em 264 V~, ressalva 1, e rendimento, ressalva 6).

**Tabela 27 – Verificação dos critérios de projeto.**

{{criterios}}

### 5.9 Verificação de componentes pela simulação

Cada componente de potência e de controle é confrontado com o datasheet pelas grandezas simuladas (tensão de pico, correntes de pico, média e eficaz, potência e T<sub>j</sub>), relidas dos `.raw` do lote principal por `03_Simulacao/verificacao/verifica_b1.py` e `resumo_b1.py`, com A<sub>e</sub> e A<sub>mín</sub> do transformador final. Os pontos em aberto foram simulados de novo (tabela 20, "Verificação de componentes"). Critérios de margem:

- tensão ≤ 80 % da nominal em regime: 520 V no MOSFET (critério do projeto);
- tensão ≤ 85 % em transitórios, como a partida: 552 V no MOSFET (critério do projeto);
- tensão ≤ 90 % em falha: 585 V no MOSFET (critério do projeto);
- T<sub>j</sub> ≤ 0,8·T<sub>j,máx</sub> com T<sub>a</sub> = 40 °C (Aula 02, slide 71).

**Tabela 28 – Verificação de componentes: cálculo [C] × simulação [S] × datasheet.**

| Grandeza | Calculado [C] | Simulado [S] | Limite do datasheet | Margem (uso) | Situação |
|---|---|---|---|---|---|
| Q1 – V<sub>DS</sub> em regime, 264 V~ (L<sub>lk</sub> 2 % / 3 %) | 507 / 523 V | 483 / 498 V | 650 V; critério 80 % = 520 V | 77 % | **OK** |
| Q1 – V<sub>DS</sub> na partida a frio, 264 V~ | 523 V (grampo a 3 %) | 517 V | transitório: 85 % = 552 V | 79 % | **OK** |
| Q1 – V<sub>DS</sub> na aplicação do curto, 220 V~ | — | 570 V | falha: 90 % = 585 V | 88 % | **OK** |
| Q1 – V<sub>DS</sub> na aplicação do curto, 264 V~ | — | 644 V (curto de 10 mΩ); 633 V com R21 = 1 Ω ∥ L2; 508 V (curto de 50 mΩ); 578 V (Schottky reverso no banco) | falha: 90 % = 585 V | 99 % / 97 % / 78 % / 89 % | **FALHA** com curto ideal (R21 não resolve); ensaio em 264 V~ condicionado à medição em 220 V~ |
| Q1 – I<sub>D</sub> de pico (regime / curto 220 V~ / curto 264 V~ sem e com R21) | 2,12 A | 2,07 / 8,21 / 8,64 e 8,31 A | I<sub>DM</sub> 40 A | 22 % | **OK** |
| Q1 – I<sub>D</sub> eficaz (90 V~, C1 −20 %) | 0,77 A | 0,71 A | 6,3 A a T<sub>C</sub> = 100 °C | 11 % | **OK** |
| Q1 – V<sub>GS</sub> (máx. / mín.) | ≈ 14 V | +14,8 / -8,2 V | ±25 V | 59 % | **OK** |
| Q1 – perdas e T<sub>j</sub> (T<sub>a</sub> = 40 °C; R<sub>θJC</sub> 5 + R<sub>θCS</sub> 1 + R<sub>θSA</sub> 18 °C/W) | 1,14 W → 67 °C | 0,94–1,00 W | T<sub>j</sub> 150 °C; meta 125 °C | 58 °C abaixo da meta | **OK** |
| D1 – tensão reversa de pico (264 V~; L<sub>lk</sub> 3 %) | 74 V | 89 V | V<sub>RRM</sub> 150 V; 80 % = 120 V | 59 % | **OK** |
| D1 – I<sub>F</sub> de pico (regime / aplicação do curto, < 1 ms) | 12,7 A | 13,9 / 57,9 A | I<sub>FSM</sub> 180 A (10 ms) | 32 % | **OK** |
| D1 – I<sub>F</sub> médio / eficaz (regime; curto sustentado) | 3,00 / 5,42 A | 3,02 / 4,88 A; 13,1 / 15,7 A | 20 A / 30 A | 65 % / 52 % | **OK** |
| D1 – perdas e T<sub>j</sub> (R<sub>θJC</sub> 1,3 + mica 1,5 + R<sub>θSA</sub> 18 °C/W) | 2,08 W → 83 °C | 1,97 W | T<sub>j</sub> 175 °C; meta 125 °C | 42 °C abaixo da meta | **OK** |
| T1 – B em regime (A<sub>e</sub> = 122 mm² / A<sub>mín</sub> ≈ 98 mm²) | 0,17 T | 0,17 / 0,21 T | B<sub>sat</sub> ≈ 0,39 T a 100 °C (IP12R) | 54 % | **OK** |
| T1 – B no limite de corrente (A<sub>e</sub> / A<sub>mín</sub>) | 0,31 / 0,38 T | 0,31 / 0,38 T | 0,39 T a 100 °C | 98 % | **OK** (folga pequena na A<sub>mín</sub> estimada): ensaio de saturação a quente |
| T1 – MCD no pior caso (D + D<sub>2</sub>, 90 V~, C1 −20 %) | 0,94 | 0,920; tempo morto 1,23 µs | < 1 | 8,0 % do período | **OK** |
| R5/R6 – potência por resistor (regime / limite de corrente) | 1,01–1,31 / 3,02 W | 0,83 W; 1,17 W no curto | 3 W a 70 °C (PR03) | 28 % / 101 % | **OK** em regime; **ATENÇÃO** em sobrecarga prolongada |
| C2 / D2 – tensão (grampo; reversa em D2) | 153 V / ≤ 590 V | 268 V (curto) / 643 V | 630 V / 1000 V | 42 % / 64 % | **OK** |
| R15 – potência do RC de D1 (264 V~) | 0,77 W | ≈ 0,77 W (estimada) | 2 W (PR02) | 39 % | **OK** |
| C1 – corrente eficaz (100 Hz + 65 kHz, 90 V~) | 0,81 A (só 100 Hz) | 0,97 A → 0,85 A equiv. em 120 Hz | 1,03 A (120 Hz, 105 °C) | 82 % | **OK** |
| C1 – vale de V<sub>bulk</sub> (90 V~, 50 Hz; C1 nominal / −20 %) | 104,1 V | 103,7 / 99,5 V | ≥ 94,6 V (premissa do T1) | — | **OK** |
| RT1 – energia na partida a frio (264 V~; C1 +20 %) | 10,5 / 12,5 J | — | 17 J (SL10 10003) | 61 %–74 % | atende (o SL10 10002, de 10 J, não atendia) |
| C10–C12 – corrente eficaz por capacitor | 1,50 A | 1,28 A (1,43 A na partida) | 2,25 A (ZLH 10 × 23) | 67 % | **OK** |
| L2 – corrente média (regime) | 3,0 A | 3,02 A | I<sub>DC</sub> 3,6 A (ΔT 20 °C) | 84 % | **OK** |
| U1 – VCC mínimo com 5 % de carga (I<sub>CC</sub> 11 mA / 17 mA) | 9,4 V (I<sub>CC</sub> máx.) | 11,4 / 11,4 V | UVLO desliga em 7,0–8,2 V | 3,2 V acima de 8,2 V | **OK** |
| U1 – pico de borda no CS após o filtro × nível de corte (264 V~, 10 % / 5 %) | τ = 100 ns | 0,097 V × 0,129 / 0,083 V | pico < nível de corte | 75 % (10 %) | **OK** em 10 %; **ATENÇÃO** em 5 % (bancada) |
| U3 – CTR do optoacoplador (margens da malha) | CTR 0,5–1,6: MG ≥ 9 dB | degraus sem oscilação | rank A: 0,8–1,6 (rank B: até 2,6) | MG com rank B: 4,9 dB | **OK** com rank A |

**Conclusões.** Em regime, de 90 a 264 V~ e de 5 a 100 % de carga, todos os componentes ficam dentro do datasheet com folga (tabela 28). O pior caso de tensão é 264 V~ com plena carga e L<sub>lk</sub> = 3 %: o dreno usa 77 % de 650 V e D1, 59 % de 150 V. As junções ficam em 67 °C (Q1) e 83 °C (D1), estimadas com as perdas do cálculo, maiores que as simuladas (resistências térmicas na tabela 28). Com I<sub>CC</sub> = 17 mA (máximo do UC3845) e 5 % de carga, o VCC mínimo é 11,4 V em 90 V~ e 11,9 V em 264 V~. Na partida em 264 V~ com plena carga ele desce até 8,28 V (8,32 V com 11 mA), acima do UVLO.

**Ressalvas.** Os itens 3 e 4 já foram resolvidos, o 6 foi aceito e os demais dependem de ensaio na bancada.

1. **Curto-circuito em 264 V~ (em aberto: ensaio condicionado).**
   - *Problema:* com o curto ideal de 10 mΩ, a corrente sobe em degraus até 8,64 A e o dreno chega a <b>644 V (99 % de 650 V)</b>, acima do critério de falha (585 V). O banco C10–C12 descarrega pelo L2, fica negativo (-2,47 V) e o núcleo não se desmagnetiza.
   - *Alternativas:* 1 Ω em paralelo com L2 **não resolve** (633 V, banco em -2,33 V, figura 11), pois a impedância característica do laço, √(L2/C) = √(3,3 µH / 3000 µF) ≈ 33 mΩ, é muito menor que 1 Ω. Um Schottky reverso sobre o banco (anodo em SGND) limita o dreno a 578 V e fica como alternativa. Com um curto de 50 mΩ, mais próximo da chave e dos fios da bancada, não há escada: 508 V e 3,31 A.
   - *Decisão:* o curto é ensaiado primeiro em 127 e 220 V~. O ensaio em 264 V~ só é liberado se o dreno medido na aplicação do curto em 220 V~ ficar ≤ 520 V.
2. **Saturação no limite de corrente (em aberto: ensaio do transformador).**
   - *Problema:* na A<sub>mín</sub> estimada do E-30/15/14 (98 mm²), B chega a 0,38 T no limite máximo de corrente (3,73 A), pouco abaixo dos 0,39 T adotados a 100 °C (figura 6).
   - *Decisão:* ensaio a quente com rampa de corrente até ≥ 3,8 A. Se a rampa curvar antes de 3,7 A, R9/R10 passam de 0,68 Ω para 0,75 Ω, baixando o limite de corrente.
3. **NTC de partida (resolvida, seção 4.1).** A partida a frio em 264 V~ exige 10,5 J (12,5 J com C1 +20 %), acima dos 10 J do SL10 10002, e o RT1 passou ao **SL10 10003 (17 J)**. Fica um cuidado: ele trabalha quente (≈ 1,1 W estimado em 90 V~ com plena carga) e esfria com constante térmica de 30 s (≈ 1,5 min). Religado logo após desligar, deixa passar corrente de energização maior, limitada só pela resistência da rede e do fusível.
4. **Optoacoplador (resolvida, seção 4.10).** **R14, R19 e C8 passaram a 1,5 kΩ, 866 Ω e 3,3 nF** (antes 4,7 kΩ, 2,74 kΩ e 1 nF), e a folga do LED com o CTR mínimo do rank A subiu de 0,56 para 1,32. A saída em 264 V~ com 5 % de carga fica em ≈ 12,05 V (tabela 26). Fica a exigência do rank A (80–160 %): no rank B (até 260 %) a margem de ganho cairia para 4,9 dB, abaixo de 6 dB.
5. **Carga leve (em aberto: ensaio na bancada).**
   - *Pico de borda no CS (264 V~):* depois do filtro, o pico (0,097 V) fica abaixo do nível de corte com 10 % de carga (0,129 V), mas acima com 5 % (0,083 V). Se a bancada mostrar pulsos truncados, C3 passa de 100 pF para 220 pF.
   - *VCC com I<sub>CC</sub> = 17 mA:* numa rodada com 17 mA desde t = 0, o sobressinal inicial deixou o CI ≈ 40 ms sem pulsos e o VCC chegou ao UVLO (a fonte reinicia sozinha). É artefato da condição inicial, conferido na bancada pelo degrau 100 → 5 % em 90 V~: se o VCC medido ficar abaixo de 9 V, R13 passa de 47 Ω para 33 Ω e o curto é ensaiado de novo.
6. **Rendimento (aceito).**
   - *Problema:* o rendimento simulado em 220 V~ com plena carga (seção 5.3) não inclui as perdas no núcleo nem a resistência real do L2, estimadas em ≈ 0,5 W.
   - *Número:* η ≈ P<sub>o</sub>/(P<sub>in</sub> + 0,5 W) = 36,41/(43,04 + 0,5) = 83,6 %, acima do cálculo em 220 V~ (81,8 %), que usa o grampo de projeto (1,8·V<sub>r</sub>) e o limite superior da perda no R15.
   - *Situação:* a meta interna de 85 % não é atingida. O enunciado não fixa rendimento.
### 5.10 Capturas do LTspice e medições por componente

Esta seção reúne as capturas que faltam para cobrir cada bloco calculado na seção 4, sempre com os modelos dos fabricantes. Com as figuras 16 a 24, cada componente dimensionado tem uma curva e os valores que justificam a escolha. As mesmas grandezas serão medidas na bancada, nos mesmos pontos de teste.

- **Arquivos:** as capturas e as tabelas completas (teoria, simulação, coluna da bancada em branco e ponto de medição) estão em `03_Simulacao/ltspice_real/CADERNO_MEDICOES.md`.
- **Como foram feitas:** `caderno_medicoes.py` mede as grandezas nos `.raw` do LTspice e `captura_ltspice.ps1` abre cada resultado no LTspice e salva a janela.
- **Limite dos modelos:** o modelo do U1 não reproduz o dente de serra do pino 4, então a frequência é medida no gate. Na bancada, o dente de serra é conferido pelo datasheet (≈ 1,2 a 2,8 V, 2·f<sub>s</sub>).

{{caderno_capturas}}

**Leitura das capturas.**

- **Entrada (figuras 21 e 25a):** o vale de C1 em 90 V~ e o máximo em 264 V~ ficam a menos de 1 % do cálculo. A corrente de rede simulada tem pico e valor eficaz menores que os do cálculo (fator de potência 0,61 contra 0,58 em 90 V~), o que deixa o fusível, a ponte e o choke com mais folga.
- **T1 (figura 25b):** a inclinação da rampa devolve a indutância do primário, e o tempo de condução no vale de 90 V~ confirma a razão cíclica máxima.
- **Q1 e grampo (figuras 16, 17 e 25c):** o platô de dreno é V<sub>bulk</sub> + V<sub>r</sub>, e o pico fica abaixo do cálculo porque a tensão do grampo simulada é menor que a de projeto.
- **Sensor de corrente e gate (figuras 18, 25d e 25e):** a tensão de pico em R9//R10 é I<sub>p</sub>·0,34 Ω, e o pico de borda chega ao pino CS abaixo do nível de corte.
- **D1 e saída (figuras 19, 20 e 25f):** a tensão reversa com a oscilação fica abaixo de 60 % de 150 V, e a ondulação depois de L2/C13 fica em poucos milivolts.
- **VCC e malha (figuras 24 e 25g):** o auxiliar mantém o VCC acima do UVLO com folga, e a corrente no transistor do opto bate com (5 − COMP)/R14 + 1 mA.

**Tabela 28a – Valores esperados nos pontos de regime da bancada [S] (entre parênteses, modelos dos fabricantes).**

{{pontos_bancada}}

## 6. Esquemático e placa de circuito impresso

### 6.1 Esquemático

O esquemático (figura 26, `04_KiCad/fonte_flyback_12V3A.kicad_sch`) tem 54 componentes elétricos, 2 dissipadores FK 224, 11 pontos de teste e 4 furos de fixação. O ERC terminou com 0 violações (`erc.json`, 2026-11-29). O *netlist*, a lista de materiais, a ficha do transformador e o esquemático LTspice da figura 15 saem desse arquivo, então os quatro descrevem a mesma ligação.

<div class="rot">

![Figura 26 – Esquemático completo da fonte (KiCad 10), girado 90° para caber na página.](assets/esquematico_B1_rot.png)

</div>

### 6.2 Tecnologia da placa

Placa de **face simples em fenolite FR-2 de 1,6 mm**, **110 × 100 mm** (Aula 08, slide 4): a de menor custo e que pode ser feita no laboratório. Cobre de 35 µm só embaixo, componentes PTH, sem máscara de solda. Por isso as distâncias são as de placa **sem revestimento** (6.3), não há plano de terra (6.4) e os cruzamentos são feitos por *jumper* de fio (6.5). Não cabe em 100 × 100 mm: a entrada ocupa duas fileiras (≈ 25 mm), e ainda há a barreira de 6,4 mm, os dois FK 224 (25 mm cada) e C1 (Ø 18 mm).

### 6.3 Distâncias e larguras de trilha

As distâncias seguem a **IPC-2221B, tabela 6-1, coluna B2** (condutor externo sem revestimento, Aula 08, slide 60) e, entre primário e secundário, a **IEC 62368-1** (isolação reforçada, 250 V eficazes, grau de poluição 2, grupo IIIb), com fendas ≥ 1 mm pela **IEC 60664-1**. A tabela 29 vira classes de rede no `fonte_flyback_12V3A.kicad_dru`: entre duas redes vale a maior classe, o DRC verifica a placa inteira e o roteador usa 0,1 mm de folga.

**Tabela 29 – Distâncias adotadas por classe de rede [CAD].**

| Classe | Redes | Tensão de trabalho | IPC-2221B B2 | Adotado | Observação |
|---|---|---|---|---|---|
| Sinais (Default) | UC3845, *gate*, CS, VCC, VREF, realimentação | 0–30 V | 0,05–0,1 mm | **0,4 mm** | 0,4 mm pelo processo de corrosão do fenolite |
| MV | auxiliar, secundário de potência | 31–100 V | 0,6 mm | **0,6 mm** | auxiliar: +17,8 V no patamar e ≈ −87 V com Q1 conduzindo (pico de 264 V~: 373 V × 7/30) · secundário: pico reverso de D1 de até 86 V (simulado, regime) |
| HV | rede, *bulk*, grampo | 301–500 V (pico de 264 V~ = 373 V) | 2,5 mm | **2,5 mm** | o catodo de D2 (grampo) acompanha o pico do dreno: 483 V em 264 V~ (simulado, regime) · também ≥ 2,0 mm até a borda da placa |
| DRAIN | dreno do MOSFET | 483 V em 264 V~ (regime) · 570 V na aplicação do curto simulado em 220 V~ | 2,5 mm + 0,005 mm/V acima de 500 V | **2,8 mm** (equivale a 560 V) | exceção só na área dos terminais do próprio TO-220 (passo fixo de 2,54 mm) |
| Primário–secundário | toda rede do primário × toda rede do secundário | 250 V~, isolação reforçada | IEC 62368-1 (PD2, grupo IIIb) | **6,4 mm** | fendas de 1,2 mm sob Y1 + T1 e sob o optoacoplador (IEC 60664-1) |

**Regra do dreno.** 2,5 + 0,005 × (560 − 500) = 2,8 mm cobre 560 V: basta para o regime (483 V), não para o curto em 220 V~ (570 V) nem para o limite de falha de 585 V (90 % de 650 V), que pede 2,5 + 0,005 × (585 − 500) = 2,93 mm. As menores distâncias medidas do dreno (2,96 e 3,02 mm, tabela 30) atendem os 2,93 mm, mas o DRC só garante 2,8 mm. O curto ideal em 264 V~ (seção 5.9) fica fora dessa conta (ensaio só nas condições da seção 8).

Menores distâncias medidas (`04_KiCad/mede_layout.py`) na tabela 30. Nos terminais do TO-220 (0,54 mm entre ilhas do próprio encapsulamento) as trilhas saem a ≥ 0,8 mm e passam a 2,8 mm fora dessa área.

**Tabela 30 – Menores distâncias medidas por par de classes [CAD].**

| Par de classes | Medido (mm) | Mínimo (mm) | Situação |
|---|---|---|---|
| Primário × secundário | 7,50 | 6,40 | atende |
| Dreno × alta tensão | 2,96 | 2,80 | atende |
| Dreno × sinal | 3,02 | 2,80 | atende |
| Dreno × *gate* na saída dos pinos do TO-220 (área `pinos_Q1`) | 0,80 | 0,80 | atende (exceção do encapsulamento) |
| Alta tensão × alta tensão | 2,59 | 2,50 | atende |
| Alta tensão × MV | 3,48 | 2,50 | atende |
| Alta tensão × sinal (*bulk* × malha de terra do controle, junto a R3) | 2,50 | 2,50 | atende, no limite (geometria exata do KiCad, conferida pelo DRC) · o `mede_layout.py` aproxima as ilhas por retângulos e dá 2,47 mm |
| MV × sinal | 0,78 | 0,60 | atende |
| Sinal × sinal | 0,50 | 0,40 | atende |

Larguras mínimas pela IPC-2221B (camada externa, 35 µm, elevação ≤ 20 °C, Aula 08, slide 61):

- 1,2 mm no dreno, no SW e na entrada da rede
- 1,5 mm no *bulk* e no retorno de potência do primário
- 2,0–3,0 mm no secundário de potência. Pelo gráfico do slide 61, I<sub>s,rms</sub> = 5,42 A em 35 µm pede ≈ 2,0 mm para elevação de 20 °C (≈ 1,6 mm para 30 °C). Os pescoços de 1,4 mm junto aos pinos de D1 têm poucos milímetros e ficam encostados na ilha e no dissipador, que espalham o calor
- 0,8 mm no *gate* e no VCC
- 0,5 mm nos sinais.

O cobre adere menos ao fenolite que ao FR-4, então as **ilhas têm no mínimo 2,0 mm** (anel ≥ 0,3 mm), exceto nos encapsulamentos de passo fixo: DIP-8 e DIP-4 (1,6 mm), TO-220 de D1 (1,8 mm) e TO-92 do TL431 (1,5 mm). O LTV-817M (400 mil) tem 8,6 mm entre as ilhas do LED e do transistor e cumpre os 6,4 mm sem exceção.

### 6.4 Retornos e aterramento

Em face simples, um preenchimento de terra ficaria recortado, levaria corrente comutada para baixo do controle e reduziria as distâncias de isolação. Por isso o terra de sinal e o de potência são **unidos em um único ponto** (Aula 08, slides 26 e 34):

- **Potência só com trilhas largas em estrela**, sem preenchimento de cobre.
- **Estrela do primário no lado frio do R<sub>sense</sub>** (terminal 2 de R10), onde chegam separados o negativo de C1 e da ponte, o retorno do auxiliar e a trilha única do terra de sinal. A corrente pulsada do MOSFET não passa pelo terra do UC3845, e o CS mede só R<sub>sense</sub>.
- **Estrela do secundário no negativo de C13**: o divisor do TL431 mede a tensão onde a carga a recebe (Kelvin).
- **Cobre só sob o controle** (UC3845, C<sub>T</sub>, filtros do CS e do COMP, desacoplamentos nos pinos 7 e 8, slide 33) **e sob a realimentação** (TL431 e divisor), cada área ligada à estrela por uma só trilha e proibida ao terra de potência.

### 6.5 Posicionamento, laços de comutação e jumpers

O laço C1 → T1 → Q1 → R<sub>sense</sub> → C1 conduz a corrente pulsada do primário e é o que mais irradia. Por isso:

- Q1 fica entre C1 e T1, e R<sub>sense</sub> junto ao *source*, sob o dissipador
- o dreno vai ao pino 3 de T1 em linha reta, com 13,9 mm (rede de dreno inteira, com o ramo do grampo: 29,8 mm)
- o grampo RCD fica junto a T1, e o laço do secundário (T1 → D1 → C10–C12) também é curto.

O UC3845 fica abaixo de Q1, longe de T1, com *gate* (20,7 mm) e CS (14,6 mm, filtro de 1 kΩ / 100 pF junto ao CI) curtos. Fluxo linear da rede (esquerda) à saída (direita), com T1 sobre a barreira (slide 16) e dobras de 45° (slide 23).

Sem vias, os cruzamentos usam *jumper* de fio nu (0,6 mm, rente à placa). O roteador (`router_1f.py`) só os usa em sinal de baixa tensão e baixa corrente, quando economizam mais de 30 mm ou não há caminho, e nunca em alta tensão, dreno, *gate*, CS ou potência do secundário (indutância e área de laço). Resultado: **7 jumpers** (tabela 31), porque o terra de sinal precisa alcançar o UC3845 pelos dois lados enquanto VCC, *gate*, CS e COMP entram por cima.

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

O DRC com as regras da tabela 29 terminou com **0 erros e 0 ligações não conectadas**. Os 178 avisos são de serigrafia e biblioteca, sem efeito elétrico, e contra o esquemático só W1–W7 aparecem a mais (são fio). DRC, medidas e figuras são de 29/11, já com o *footprint* novo do RT1 (SL10 10003, passo de 7,8 mm, seção 4.14). Um ensaio de cobertura (`04_KiCad/utils/testa_regras.py`) cria violações numa cópia da placa: **as 8 regras ensaiadas disparam** (HV, DRAIN, MV, primário × secundário, face simples, largura de alta tensão, largura do secundário de potência e distância à borda).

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
| Magnéticos e sensíveis afastados (slides 18 e 20) | potência na metade de cima da placa (C1, Q1, T1, D1, a até 38 mm da borda superior) · controle e realimentação na metade de baixo (U1, U2, U3, a partir de 62 mm) · T1 a ≈ 39 mm do U1 | `placement.py` |
| *Driver* perto do MOSFET (slide 26) | trilha de *gate* de 20,7 mm entre o pino 6 do U1 e Q1 | `mede_layout.py` |
| DFM (slides 62–74) | só PTH, montagem e solda manual de protótipo (sem solda por onda) · ilhas grandes para fenolite · componentes com o mesmo sentido por bloco · serigrafia com referências e polaridade | inspeção da placa |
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

1. **Carretel do T1.** O *footprint* (12 pinos, 6 + 6, fileiras a 23 mm, passo de 5 mm) vem de dados de distribuidor, sem desenho do fabricante. Medir o carretel comprado (pinos, passo, fileiras, diâmetro do pino) e ajustar se diferir.
2. **FK 224.** Conferir a variante comprada (altura do furo M3) e se o TO-220 de Q1 e D1 encosta na base, como foi posicionado.
3. **D1.** A aba é o catodo (+12 V): mica e bucha no dissipador.
4. **Fusível.** O soquete Littelfuse 560 é de 250 V. Para 264 V~ o fusível é soldado direto nas ilhas, de mesmo passo (seção 4.13).

## 7. Lista de materiais e custo

A lista de materiais (`05_BOM_Custo/BOM.xlsx`) tem 59 linhas e 77 peças por fonte, com *part number*, fabricante e código de distribuidor. É orçamento de engenharia (preços de outubro e novembro de 2026, provisões para itens sem cotação), com US$ 1 = R$ 5,50.

- **Por fonte:** **US$ 43,25** (≈ R$ 238) em 1 unidade e **US$ 25,01** em 100 unidades.
- **Um único exemplar:** a placa entra com US$ 5,00, mas o lote mínimo é de 5 placas (≈ US$ 25 com frete): US$ 43,25 − 5,00 + 25 ≈ US$ 63 antes de impostos, menos se a placa for corroída no laboratório.
- **Pedido de compra do protótipo** (`08_Montagem/PEDIDO_COMPRA.md`): US$ 88,74 (≈ R$ 488) sem frete nem impostos, com o lote de placas, sobressalentes das peças sensíveis a erro de montagem e dois núcleos e carretéis do T1.

Os blocos mais caros são o secundário (diodo com dissipador e capacitores), o transformador, o filtro de EMI (choke) e a placa (tabela 33).

**Tabela 33 – Custo por bloco funcional.**

| Bloco | Itens | US$ (1 un.) | US$ (100 un.) | % do total |
|---|---|---|---|---|
| Secundário | 11 | 6,68 | 4,21 | 15,4 |
| Transformador | 3 | 6,30 | 4,05 | 14,6 |
| Filtro EMI | 6 | 5,96 | 3,85 | 13,8 |
| PCI (face simples, 110x100 mm, fenolite FR-2 1,6 mm) | 1 | 5,00 | 1,20 | 11,6 |
| Potência primária | 4 | 4,10 | 2,78 | 9,5 |
| Retificador e bulk | 2 | 3,90 | 2,55 | 9,0 |
| Entrada e proteções | 5 | 3,45 | 2,23 | 8,0 |
| Mecânica | 15 | 2,80 | 1,42 | 6,5 |
| Comando UC3845 | 16 | 2,55 | 1,38 | 5,9 |
| Realimentação | 10 | 1,26 | 0,64 | 2,9 |
| Snubber RCD | 4 | 1,25 | 0,70 | 2,9 |
| **Total por fonte** | **77** | **43,25** | **25,01** | 100 |

## 8. Plano de montagem e ensaios

O protótipo (Possibilidade II) segue o guia `08_Montagem/GUIA_MONTAGEM.md`: ficha de fabricação do T1 (pinagem única), ensaios do transformador antes da montagem (L<sub>p</sub> = 299,4 µH ± 10 % ajustada pelo entreferro, L<sub>lk</sub>, relação de espiras, fase e saturação a quente), pedido de compra, cronograma e registro de medições. Cada bloco é testado antes do seguinte:

1. **Entrada e retificador** (sem Q1, U1 e T1), em 127 V~ por transformador isolador e variac: tensão de *bulk* e temperatura do NTC e do varistor.
2. **Controle sem potência** (UC3845 em fonte de bancada de 15 V): VREF, oscilador, frequência e razão cíclica.
3. **Potência em tensão reduzida** (40–60 V~, 0,3 A): regulação e formas de onda no dreno e no R<sub>sense</sub>.
4. **Tensão plena** (127 e 220 V~, 10 a 100 % de carga) com a tabela de aceite do guia, depois 30 min em plena carga: temperaturas de Q1, D1, T1, R5/R6, R15, NTC, C1 e C10–C12 e ondulação com e sem o pós-filtro L2–C13 (seção 4.13).
5. **Transitórios**: degraus 50 ↔ 100 %, partida a frio em 90 e 264 V~ e, por último, o **curto-circuito**, curto e com os critérios de parada do guia (seções 4.9 e 5.9).

Instrumentação (Aula 05, slides 59 a 72): transformador isolador com o terra de proteção do osciloscópio mantido, sonda diferencial no dreno, sonda de corrente no dreno e descarga de C1 com resistor de potência antes de qualquer manuseio. As figuras 16 a 24 foram tiradas nos mesmos pontos de teste da placa e servem de referência. Os resultados medidos entrarão com a etiqueta [M]. **Até a data deste relatório não há resultado experimental.**

Critérios de bancada vindos da seção 5.9:

- dreno ≤ 520 V (80 % de 650 V) a plena carga e ≤ 552 V (85 %) na partida a frio em 264 V~
- saturação do T1 a quente, com a rampa de corrente reta até ≥ 3,8 A
- curto em 127 V~, depois em 220 V~, e em 264 V~ só se o dreno na aplicação do curto em 220 V~ ficar ≤ 520 V
- VCC > 9 V e pico de borda no CS em carga leve
- temperaturas e rendimento.

## 9. Conclusão

**Requisito.** Fonte flyback de 12 V / 3 A, entrada de 90–264 V~, com UC3845, proteções, filtro de EMI, grampo e malha fechada. Cálculo, simulação, esquemático, lista de materiais e layout estão concluídos, e falta a etapa experimental.

**Projeto.**

- **Transformador** E-30/15/14 (Thornton NEE-30/15/14, IP12R), 30/5/7 espiras, L<sub>p</sub> = 299,4 µH, entreferro total de 0,46 mm, B = 0,17 T no ponto de projeto (B<sub>máx</sub> = 0,18 T), ΔT = 18,6 °C, ocupação de 0,31. No limite de corrente, B = 0,27–0,31 T na A<sub>e</sub> e 0,38 T na seção mínima, abaixo dos 0,39 T do ferrite quente.
- **Componentes** com margens verificadas um a um: D1 de 150 V usa 57 % no pico reverso simulado, grampo dimensionado para o limite de corrente, FK 224 necessário em D1 e recomendado em Q1.
- **Placa** de face simples em fenolite, 110 × 100 mm, regras IPC-2221B e IEC 62368-1 no DRC, 7,50 mm entre primário e secundário, retornos em estrela e 7 *jumpers* só em sinal de baixa tensão.
- **Custo** de US$ 43,25 por fonte (1 unidade) e US$ 25,01 (100 unidades).

**Verificação.**

- **Simulação:** V<sub>o</sub> = 12,067–12,079 V em todos os casos de regime, ondulação ≤ 6,8 mV, V<sub>ds</sub> = 483 V em 264 V~ (74 % de 650 V), partida e degraus estáveis.
- **Rendimento em 220 V~, plena carga:** 84,6 % simulado, 83,6 % somando os ≈ 0,5 W que o modelo não tem (seção 5.9), contra 81,8 % no orçamento de perdas (81,0–82,3 % na faixa). A meta interna de 85 % não foi atingida (o enunciado não fixa rendimento).
- **Curto-circuito:** desligamento por UVLO em 230 ms e religamento sozinho após o curto. Em 90 V~ com 5 % de carga, R13 = 47 Ω mantém VCC ≥ 12,2 V (11,4 V com o consumo máximo do CI).
- **Modelos dos fabricantes:** confirmaram esses números com diferenças de poucos por cento, mas MOSFET e UC3845 ficaram com os modelos ajustados (os oficiais não convergiram), então não é verificação independente.
- **Datasheets e blocos (seções 4.14 e 5.9, apêndice A):** dois problemas corrigidos. (1) O opto também absorve a corrente de fonte do amplificador de erro (VFB aterrado), e com o CTR mínimo do rank A a saída iria a 12,61 V em carga leve: R14, R19 e C8 mudaram, sem mexer na malha nem na placa. (2) A partida a frio em 264 V~ com C1 +20 % exige 12,5 J do NTC, acima dos 10 J do SL10 10002: o RT1 passou para o SL10 10003 (17 J).
- **Placa:** DRC com 0 erros e 0 ligações não conectadas, 8 de 8 regras com cobertura ensaiada.

**Pendências.**

1. **Carretel do T1:** medir o comprado e ajustar o *footprint* se diferir (seção 6.6).
2. **L<sub>p</sub> do T1:** com o NEE-30/15/14-325-IP12R, que já tem entreferro (A<sub>L</sub> = 325 nH), L<sub>p</sub> = 30² × 325 nH ≈ 293 µH (−2 % do alvo, dentro dos ± 10 %), sem espaçador. Sem ele, espaçador de 0,23 mm nas três pernas (0,46 mm no total). Nos dois casos, medir L<sub>p</sub>, L<sub>lk</sub> e a saturação a quente (folga pequena na seção mínima estimada).
3. **FK 224:** conferir a variante comprada e a fixação (furo M3, encosto do TO-220, mica e bucha em D1).
4. **Fusível:** o soquete Littelfuse 560 só vai até 250 V~, então o fusível é soldado direto nas ilhas.
5. **Bancada:** temperaturas de Q1, D1 e C1, VCC e pico de borda no CS em carga leve, ondulação com e sem o pós-filtro LC (opcional) e emissões conduzidas.
6. **Curto em 264 V~:** medir a corrente na aplicação do curto com sonda de corrente (8,21 A no modelo linear) e só ensaiar 264 V~ se o dreno na aplicação do curto em 220 V~ ficar ≤ 520 V.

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
