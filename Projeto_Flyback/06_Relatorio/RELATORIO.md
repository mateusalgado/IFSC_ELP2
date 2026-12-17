<!--
TEMPLATE. Os trechos entre chaves duplas, como 64,7 ou 84,6, são MARCADORES preenchidos por preenche_relatorio.py com os
resultados dos scripts (JSON de 02_Calculos, 03_Simulacao, 04_KiCad e 05_BOM_Custo). Edite o texto, mas não apague nem altere os marcadores.
RELATORIO.md é sobrescrito a cada geração, por um só comando: 06_Relatorio/gera_relatorio.py (tabelas -> seção 7 -> preenche -> conferência -> HTML/PDF).
Contas em LaTeX ($$ ... $$): fórmula = substituição numérica = resultado com unidade, precedidas do critério e da fonte.
Estrutura: Plano de Ensino (Introdução, Fundamentação, Materiais e métodos, Resultados = seções 4 a 7, Conclusão, Referências)
e itens do Enunciado do Projeto Semestral (Tema II, Possibilidade II).
-->

# Projeto de uma fonte chaveada flyback 12 V / 3 A com entrada universal e controle por UC3845

**Instituto Federal de Educação, Ciência e Tecnologia de Santa Catarina** · Campus Florianópolis · Departamento Acadêmico de Eletrônica · Engenharia Eletrônica

| | |
|---|---|
| **Disciplina** | ELP22109 – Eletrônica de Potência II (2026-2) |
| **Trabalho** | Projeto Semestral – Tema II (Possibilidade II: protótipo) |
| **Aluno** | Mateus Salgado Barboza Costa |
| **Professor** | Joabel Moia |
| **Data** | 17/12/2026 |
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
| Protótipo | montado em 17/12/2026 | layout rev. B5, ensaios de bancada em andamento |

**Resumo.** Projeta-se uma fonte CA-CC isolada de 36 W (12 V / 3 A) com entrada universal de 90 a 264 V~ (Tema II do projeto semestral): ponte retificadora com filtro capacitivo e flyback em condução descontínua, com UC3845B em modo corrente de pico e realimentação por TL431 e optoacoplador. Cada estágio é dimensionado com as equações das Aulas 02 a 08 e verificado no LTspice e, na placa, por ERC e DRC. Na simulação, a saída fica entre 12,067 e 12,079 V em toda a faixa, o rendimento é 84,6 % em 220 V~ e o V<sub>ds</sub> máximo em regime é 483 V (74 % de 650 V). Em curto, o CI entra em *hiccup*. O protótipo, em placa de fenolite de face simples, foi montado em 17/12/2026, e as medições de bancada estão na seção 7.

## 1. Introdução

### 1.1 Objetivo e aplicação

**Objetivo.** Projetar, simular e montar a fonte do Tema II do Projeto Semestral [2]: retificador em ponte completa a diodos com filtro capacitivo, seguido de um conversor flyback com o CI UC3845 e saída menor que 25 V. O enunciado exige ainda proteção contra surtos da rede, filtro de EMI, grampeamento da tensão sobre o transistor (*snubber*) e malha fechada da tensão de saída.

**Função do circuito.** Converter a tensão alternada da rede em tensão contínua de **12 V / 3 A (36 W)**, regulada e isolada.

**Aplicação.** Fonte de mesa com entrada universal de **90–264 V~**, como as de roteadores, câmeras de CFTV, fitas de LED e pequenos equipamentos de automação. A mesma placa atende às redes de 127 V e 220 V (opção multitensão do enunciado).

O relatório segue a estrutura do Plano de Ensino [2]:

1. **Introdução** (seção 1).
2. **Fundamentação teórica** (seção 2): funcionamento do circuito e equações de projeto.
3. **Materiais e métodos** (seção 3): etapas, ferramentas e hipóteses.
4. **Resultados**: projeto e dimensionamento (seção 4), simulação (seção 5), esquemático e placa (seção 6) e protótipo e resultados experimentais (seção 7).
5. **Conclusão** (seção 8) e **Referências**.

Arquitetura (figura 1): proteções, filtro de EMI, ponte, *bulk*, MOSFET com grampo RCD e UC3845B no primário, diodo Schottky, banco de capacitores e pós-filtro LC no secundário, e o optoacoplador cruzando a isolação.

![Figura 1 – Diagrama de blocos da fonte com os valores adotados.](assets/diagrama_blocos.svg)

### 1.2 Especificações e requisitos

A tabela 1 traz cada requisito, a sua origem e a verificação. As etiquetas [C], [S], [CAD] e [M] indicam a origem do número (seção 3.4).

**Tabela 1 – Requisitos e verificação.**

| Requisito | Especificado | Origem do requisito | Verificação | Resultado |
|---|---|---|---|---|
| Tensão de entrada | 90–264 V~, 50/60 Hz | enunciado [2] (220 V ou multitensão) | cálculo + simulação em 90/127/220/264 V~ | V<sub>o</sub> 12,067–12,079 V em toda a faixa [S] |
| Tensão e corrente de saída | 12,0 V ± 5 %, 0,15–3,0 A (36 W) | escolha do projeto (enunciado: < 25 V) | simulação de 5 a 100 % de carga | regulação < 0,1 % [S] |
| Ondulação de saída | ≤ 120 mV p-p (1 % de V<sub>o</sub>) | prática para fontes de mesa | simulação (comutação e ciclos de rede) | ≤ 6,8 mV na comutação · ≤ 9,9 mV com os ciclos de rede [S] |
| Frequência de comutação | 65 kHz (nominal, usada nas contas) | compromisso tamanho × perdas | R<sub>T</sub>/C<sub>T</sub> do UC3845 (f<sub>s</sub> = f<sub>osc</sub>/2, D ≤ 0,5) | 64,7 kHz com R<sub>T</sub>/C<sub>T</sub> comerciais [C] |
| Rendimento | meta 85 % em 220 V~ | boa prática para 36 W | simulação em plena carga | 84,6 % em 220 V~, abaixo da meta · 82,0–84,6 % na faixa [S] |
| Tensão no MOSFET | ≤ 80 % de 650 V (520 V) em regime<br>≤ 85 % (552 V) na partida<br>≤ 90 % (585 V) em falha | critério do projeto (a Aula 03 [1], slide 6, pede a pré-escolha pela tensão de bloqueio, sem fixar a margem) | simulação em 264 V~, L<sub>lk</sub> 2 e 3 %, partida, curto | 483 V em regime · 517 V na partida · 570 V na aplicação do curto em 220 V~ [S]<br>Em 264 V~ o curto ideal leva a 644 V, acima do limite: ensaio condicionado (seção 5.9) |
| Tensão no diodo de saída | ≤ 80 % de V<sub>RRM</sub> | critério do projeto | simulação em 264 V~ | 86 V = 57 % de 150 V [S] |
| Proteções | fusível, NTC, varistor, limite ciclo a ciclo, *hiccup* no curto, grampo RCD | enunciado (surtos, *snubber*) · Aula 07 (curto) | cálculo + simulação do curto | F1 Littelfuse 383 (T 2 A, 300 V) e RT1 SL10 10003 (17 J) (seção 4.1) [C] · desligamento por UVLO em 230 ms e religamento após a remoção [S] |
| Filtro de EMI | X2 + choke de modo comum + X2 + Y1 | enunciado | cálculo (curva ideal) | f<sub>DM</sub> 43 kHz, f<sub>CM</sub> 34 kHz [C] · não medido (sem LISN; seção 7.2) |
| Isolação | transformador + opto + 6,4 mm na PCI | IEC 62368-1 [11] (reforçada, 250 V) | construção do T1, opto de 400 mil, regras do DRC | T1 com 3 camadas de fita de poliéster e fita de margem de 3 mm · LTV-817M · 6,70 mm medidos na placa [CAD] |
| Estabilidade | margem de fase ≥ 45° | TND381 [15] · diagrama de blocos da Aula 05, slide 44 | modelo de pequenos sinais + degraus simulados | MF 88° em plena carga (mín. 85° com 10–100 % de carga e CTR 0,5–1,6) [C] · degraus sem oscilação [S] |
| Construção | PTH, face simples | Aula 08 · Possibilidade II | DRC e ERC no KiCad | fenolite FR-2, 110 × 100 mm · DRC: 0 erros · ERC: 0 violações (`erc.json`, 2026-12-14) [CAD] |

### 1.3 Itens do enunciado e onde são atendidos

A tabela 2 indica a seção que atende cada item do enunciado.

**Tabela 2 – Itens exigidos pelo enunciado (Tema II, Possibilidades I e II).**

| Item do enunciado | Seção |
|---|---|
| Levantamento das características elétricas, requisitos e aplicações | 1.1, 1.2, 3.3 |
| Análise e escolha do conversor | 1.1, 2.2 |
| Proteções contra surtos da rede | 4.1 |
| Filtro de EMI | 4.2 |
| Projeto físico do transformador | 4.4 |
| Escolha do transistor: cálculo de perdas e escolha do dissipador | 4.5, 4.11 |
| Grampeamento da tensão sobre o transistor (*snubber*) | 4.6 |
| Escolha dos diodos e dos capacitores | 4.3, 4.6–4.8, 4.12 |
| Componentes associados ao CI e escolha do *driver* | 4.9 |
| Malha fechada da tensão de saída | 4.10 |
| Demais componentes (resistores, conectores) conferidos contra os datasheets | 4.14, apêndice A |
| Simulação do conversor | 5 |
| Esquemático completo | 6.1 |
| *Layout* da PCI (potência e comando) e boas práticas de *layout* | 6.2–6.6 |
| Lista de materiais e planilha de custo, incluindo a PCI | apêndice B |
| Resultados experimentais (Possibilidade II) | 8 |

## 2. Fundamentação teórica

Teoria usada no dimensionamento (seção 4) e na simulação (seção 5), com a notação das aulas [1]. Os livros-texto trazem a mesma base: retificador com filtro capacitivo e flyback em condução descontínua em Barbi [3], [4]; controle por corrente de pico e modelo de pequenos sinais em Erickson e Maksimović [5]; semicondutores, perdas e circuitos de grampeamento em Mohan, Undeland e Robbins [6].

### 2.1 Retificador com filtro capacitivo e proteções de entrada

A ponte só conduz perto do pico da rede: a corrente de entrada é pulsada, com fator de potência baixo e THD alta (Aula 06, slides 17 a 35). Em 36 W não se exige correção, porque a classe D da IEC 61000-3-2 [11] só vale a partir de 75 W.

Entre os picos, o capacitor de *bulk* alimenta a carga, e o vale V<sub>b,mín</sub> define a razão cíclica máxima do flyback. A capacitância sai do balanço de energia em um semiciclo (AN-4137 [15]):

$$\frac{1}{2}\,C_b\left(V_{pk}^2-V_{b,\text{mín}}^2\right)=\frac{P_{in}}{2\,f_{\text{rede}}}\quad\Rightarrow\quad C_b=\frac{P_{in}}{f_{\text{rede}}\left(V_{pk}^2-V_{b,\text{mín}}^2\right)}$$

A conta supõe descarga no semiciclo inteiro, logo é conservadora. A simulação do retificador confere o valor (seção 4.3).

Proteções de entrada (Aula 07) e ponte:

- **Fusível** (slides 15 a 18): 2 a 3 vezes a corrente eficaz de entrada na menor tensão de rede, de ação lenta por causa da corrente de partida.
- **Termistor NTC** (slide 19): limita a corrente de energização do *bulk* (R<sub>s</sub>: resistência série do caminho sem o NTC).
- **Varistor** (slide 14): grampeia os surtos da rede.
- **Ponte**: pré-escolha pela tensão de bloqueio (Aula 03, slides 6 e 8), com folga sobre o pico da rede (critério do projeto).

$$2\,I_{in,\text{rms,máx}}\leq I_{\text{fus}}\leq 3\,I_{in,\text{rms,máx}}\qquad I_{\text{inrush}}=\frac{V_{pk,\text{máx}}}{R_{NTC}+R_s}$$

$$V_{RRM,\text{ponte}}\geq 1{,}5\,V_{pk,\text{máx}}$$

### 2.2 Conversor flyback em condução descontínua

O flyback é a topologia isolada mais simples para baixa potência (Aula 07, slide 10). Com o MOSFET conduzindo, o primário recebe a tensão de *bulk* V<sub>b</sub> e armazena energia no entreferro. No bloqueio, o diodo a entrega à saída. O MOSFET é o interruptor indicado acima de 50 kHz, abaixo de 1600 V e em baixa potência (Aula 01, slide 17).

Adota-se a **condução descontínua (MCD)**, em que a corrente do secundário zera antes do fim do período: o diodo não tem recuperação reversa, o MOSFET entra em condução com corrente nula e a planta é de primeira ordem para o controle por corrente.

As relações de projeto são as da Aula 04C (slides 19 a 23), com D<sub>máx</sub> no vale V<sub>b,mín</sub>. V<sub>r</sub> é a tensão refletida ao primário na desmagnetização e V<sub>c</sub> a tensão do grampo (seção 2.5). O pico I<sub>p</sub> não muda com a rede, porque em MCD a energia por ciclo só depende da carga. O valor eficaz I<sub>p,rms</sub> cai quando a rede sobe, porque a razão cíclica diminui:

$$W=\frac{P_o}{\eta\,f_s}=\frac{1}{2}L_pI_p^2\qquad I_p=\frac{2\,P_o}{\eta\,V_{b,\text{mín}}\,D_{\text{máx}}}\qquad L_p=\frac{V_{b,\text{mín}}\,D_{\text{máx}}}{I_p\,f_s}$$

$$V_r=\frac{D_{\text{máx}}}{1-D_{\text{máx}}}\,V_{b,\text{mín}}\qquad n=\frac{N_p}{N_s}=\frac{V_r}{V_o+V_F}\qquad V_{ds,\text{máx}}=V_{b,\text{máx}}+V_c$$

$$V_{D,\text{rev}}=V_o+\frac{V_{b,\text{máx}}}{n}$$

### 2.3 Controle por corrente de pico com o UC3845

O UC3845 reúne oscilador, amplificador de erro, comparador de corrente, *latch*, proteção de subtensão (UVLO) e *driver* (Aula 05, slide 41; Aula 07, slide 23). Pelo datasheet SLUS223 [7], o UVLO liga em 8,4 V e desliga em 7,6 V, f<sub>s</sub> é metade da frequência do oscilador (D ≤ 50 %) e a tensão do pino COMP é reduzida de 1,4 V e dividida por 3 antes do comparador de corrente, com limite de 1 V. O pulso termina quando a tensão no resistor de sensoriamento R<sub>s</sub> atinge o limiar V<sub>CS,th</sub> (0,9 a 1,1 V, datasheet): é o limite de corrente ciclo a ciclo.

$$f_{\text{osc}}\approx\frac{1{,}72}{R_T\,C_T}\qquad f_s=\frac{f_{\text{osc}}}{2}\ (D\leq 50\ \%)\qquad V_{CS}=\frac{V_{COMP}-1{,}4}{3}\leq 1\ \text{V}$$

$$I_{\text{lim}}=\frac{V_{CS,th}}{R_s}$$

**Partida, *hiccup* e VCC em regime.** As deduções, o compromisso de R13 (resistor série do auxiliar, que filtra os picos de dispersão) e a corrente em degraus no curto estão na seção 4.9. I<sub>CC</sub> é o consumo do CI ligado, I<sub>start</sub> a corrente do resistor de partida, I<sub>ST,CI</sub> o consumo do CI desligado e D<sub>2</sub> a fração de desmagnetização:

$$t_{UVLO}=\frac{C_{VCC}\,(V_{CC,aux}-7{,}6)}{I_{CC}-I_{\text{start}}}\qquad t_{\text{recarga}}=\frac{C_{VCC}\,(8{,}4-7{,}6)}{I_{\text{start}}-I_{ST,\text{CI}}}$$

$$V_{CC}\approx V_{aux}-V_{D}-\frac{I_{CC}\,R_{13}}{D_2}$$

**Driver.** O *source* do MOSFET está no terra do CI: usa-se o circuito não isolado da Aula 05 (slides 9 a 12), com resistor de *gate*, diodo em antiparalelo e resistor *gate*-*source* (seção 4.9).

**Realimentação.** O erro entre a saída e a referência do TL431 chega ao pino COMP pelo optoacoplador, que cruza a isolação (Aula 05, slides 44 a 46). O compensador tipo 2 é o TL431 com R<sub>z</sub>–C<sub>z</sub>, e o polo do opto com o *pull-up* (R<sub>pu</sub>, C<sub>p</sub>) entra no modelo da malha. Critério: margem de fase ≥ 45° (TND381 [15]).

$$V_o=2{,}495\left(1+\frac{R_a}{R_b}\right)\qquad f_z=\frac{1}{2\pi R_zC_z}\qquad f_{p,\text{opto}}=\frac{1}{2\pi R_{pu}C_p}$$

Com o VFB aterrado, o amplificador de erro satura e injeta I<sub>AE</sub> no COMP. Na razão cíclica mínima, o fototransistor absorve I<sub>AE</sub> mais a corrente do *pull-up* (ligado a V<sub>REF</sub> = 5 V), e o LED deve sustentar isso com o CTR mínimo (seção 4.10):

$$I_{LED}\geq\frac{(V_{REF}-V_{COMP})/R_{pu}+I_{AE}}{CTR_{\text{mín}}}$$

### 2.4 Transformador de alta frequência

O transformador do flyback é um indutor acoplado: a energia de cada ciclo fica no entreferro. O roteiro da Aula 04C (slides 19 a 30) cobre produto de áreas, entreferro, espiras, perdas no núcleo (Steinmetz, Aula 04A, slide 15), profundidade de penetração (Aula 04A, slide 12), bitolas, perdas no cobre, elevação de temperatura e ocupação da janela:

$$A_eA_w=\frac{1{,}1\,P_o\cdot 10^4}{k_w\,k_p\,J\,f_s\,B_{\text{máx}}}\qquad l_g=\frac{2\,\mu_0\,W}{B_{\text{máx}}^2\,A_e}\qquad N_p=\frac{B_{\text{máx}}\,l_g}{\mu_0\,I_p}$$

$$L_p=\frac{\mu_0\,N_p^2\,A_e}{l_g}$$

$$\Delta=\frac{7{,}5}{\sqrt{f_s}}\ \text{(cm)},\ d_{\text{fio}}\leq 2\Delta\qquad S_{\text{fio}}=\frac{I_{\text{rms}}}{J}$$

$$\Delta T=(P_{\text{núcleo}}+P_{\text{cobre}})\,R_t,\ R_t=23\,(A_eA_w)^{-0{,}37}\qquad K_{\text{ocup}}=\frac{A_{w,\text{nec}}}{A_w}\leq 0{,}7$$

Com entreferro, B = L<sub>p</sub>·I/(N<sub>p</sub>·A) é proporcional à corrente do primário. Acrescenta-se por isso uma verificação ao roteiro: no **maior pico que o circuito permite** (limite de corrente do UC3845 com a tolerância do limiar e o atraso do comparador), B fica abaixo da saturação do ferrite **quente** na **seção mínima** do núcleo (B<sub>sat</sub> ≈ 0,39 T a 100 °C no IP12R, Thornton [13]). Saturado, o núcleo perde indutância e a corrente foge do controle. A simulação usa indutores lineares: só o cálculo garante essa margem.

### 2.5 Grampeamento da tensão no interruptor (snubber RCD)

A indutância de dispersão L<sub>lk</sub> não transfere energia ao secundário e, no bloqueio, causa no dreno uma sobretensão que ultrapassaria a tensão do MOSFET (Aula 07, slides 36 a 38). O grampo RCD absorve essa energia num capacitor mantido em V<sub>c</sub> e a dissipa no resistor (alternativa: TVS, slide 39). Enquanto o diodo do grampo conduz, o primário também entrega energia ao capacitor, daí o fator V<sub>c</sub>/(V<sub>c</sub> − V<sub>r</sub>) na potência (AN-4147 [15]). V<sub>c</sub> menor reduz a tensão no dreno e aumenta a perda:

$$E=\frac{1}{2}L_{lk}I_p^2\qquad P=E\,f_s\,\frac{V_c}{V_c-V_r}\qquad R=\frac{V_c^2}{P}\qquad C\geq\frac{1}{(\Delta V_c/V_c)\,R\,f_s}$$

Adota-se V<sub>c</sub> = 1,8·V<sub>r</sub> (tabela 4). A seção 4.6 dá V<sub>ds,máx</sub> no valor de projeto e com o grampo montado (resistor comercial e dispersão real).

### 2.6 Perdas e dissipação

Perdas e cálculo térmico seguem a Aula 02:

- **MOSFET, condução** (slide 18): R<sub>DS(on)</sub> na temperatura de operação e I<sub>rms</sub> = I<sub>p,rms</sub>.
- **MOSFET, comutação:** em MCD a entrada em condução ocorre com corrente nula e resta a descarga de C<sub>oss</sub>. No bloqueio há sobreposição durante o tempo de descida t<sub>f</sub>, com a corrente de pico I<sub>p</sub>.
- **Diodo** (slides 7 e 15): só condução, com o modelo V<sub>0</sub> + R<sub>d</sub>.

$$P_{\text{cond}}=R_{DS(on)}(T_j)\,I_{\text{rms}}^2\qquad P_{\text{off}}=\frac{1}{2}V_{ds}\,I_p\,t_f\,f_s\qquad P_{\text{on}}=\frac{1}{2}C_{oss}V_{ds}^2f_s$$

$$P_{\text{diodo}}=V_0\,I_{\text{méd}}+R_d\,I_{\text{rms}}^2$$

$$T_j=T_a+P\,R_{\theta JA}\ \text{(sem dissipador)}\qquad R_{\theta SA}\leq\frac{T_j-T_a}{P}-R_{\theta JC}-R_{\theta CS}$$

O circuito térmico e o dissipador seguem os slides 27 e 59 a 62. Regras práticas do slide 71: **T<sub>j</sub> ≤ 0,8·T<sub>j,máx</sub>** (120 °C para Q1 e para a ponte, 140 °C para D1) e **T<sub>a</sub> = 40 °C** em ambiente ventilado (tabela 4). Abaixo desse limite sem dissipador, ele é dispensado. A aba metálica tem o potencial do dreno ou do catodo: usa-se mica e bucha isolante quando o dissipador não pode ter esse potencial (slides 35 e 36).

### 2.7 Capacitores

A RSE causa ondulação e perdas, P<sub>RSE</sub> = RSE·I<sub>ef</sub>² (Aula 03, slide 27), e a vida do eletrolítico cai com a temperatura e a corrente eficaz (slides 39 e 40). Critérios de escolha (slide 49): capacitância, tensão, corrente eficaz, temperatura, RSE, custo e volume. No banco de saída, ΔV<sub>C</sub> é a parcela capacitiva da ondulação ΔV<sub>o</sub>, D<sub>2</sub> a fração de desmagnetização e I<sub>s,pk</sub> o pico da corrente do secundário:

$$C_{\text{mín}}=\frac{I_o\,(1-D_2)}{f_s\,\Delta V_C}\qquad RSE_{\text{máx}}=\frac{\Delta V_o-\Delta V_C}{I_{s,pk}}$$

$$I_{C,\text{rms}}\leq I_{\text{ripple}}\ \text{de catálogo (105 °C)}$$

A tecnologia de cada capacitor e o motivo da escolha estão na tabela 17 (comparativo filme × eletrolítico: Aula 03, slide 46).

### 2.8 Filtro de EMI

A comutação gera ruído conduzido em **modo diferencial** (entre fase e neutro) e em **modo comum** (entre os condutores e o terra, sobretudo pela capacitância entre os enrolamentos do transformador). As Aulas 03 (slide 52) e 08 (slide 49) preveem o filtro de entrada. O choke tem alta indutância em modo comum, e a sua dispersão forma com os X2 o filtro π de modo diferencial. O Y1 devolve a corrente de modo comum ao primário. Acima do corte, cada LC atenua cerca de 40 dB por década:

$$f_{DM}=\frac{1}{2\pi\sqrt{L_{lk,\text{choke}}\,C_{X,eq}}},\ \ C_{X,eq}=\frac{C_{X1}C_{X2}}{C_{X1}+C_{X2}}\qquad f_{CM}=\frac{1}{2\pi\sqrt{L_{CM}\,C_Y}}$$

A corrente de fuga limita o valor do capacitor Y, por segurança (IEC 62368-1 [11]):

$$I_{\text{fuga}}=2\pi f\,C_Y\,V$$

### 2.9 Layout de placa de circuito impresso

O *layout* segue a Aula 08 (planejamento, slide 4; disposição por função, slides 16 a 20; roteamento, slides 23 a 34) e as distâncias e larguras da IPC-2221B [10] (slides 60 e 61). As regras aplicadas estão na seção 6.6. Em face simples, o retorno em estrela substitui o plano de terra do slide 25 (seção 6.4).

## 3. Materiais e métodos

### 3.1 Fluxo de projeto

O trabalho segue o roteiro da Aula 03 [1] (slides 4, 5, 52 e 53): projeto no pior caso de tensão, carga e temperatura, semicondutores pré-escolhidos por tensão e corrente e depois verificados em perdas e temperatura, e validação por simulação antes da montagem.

A tabela 3 traz as etapas na ordem de execução, com a ferramenta e a saída de cada uma. Os cálculos são scripts Python por estágio, que gravam os resultados em JSON. Cada etapa lê os resultados da anterior: relatório, esquemático, lista de materiais e simulação usam os mesmos valores.

### 3.2 Ferramentas

**Tabela 3 – Ferramentas e scripts por etapa.**

| Etapa | Referência | Ferramenta / script | Saída | Origem |
|---|---|---|---|---|
| Especificação (seção 1.2) | enunciado [2] | — | requisitos (tabela 1) e hipóteses (tabela 4) | — |
| Cálculo (seção 4): entrada, proteções, EMI | Aulas 03, 06, 07, 08 | `02_Calculos/entrada.py`, `emi.py` | *bulk*, proteções, filtro de EMI | [C] |
| Flyback e transformador | Aula 04C | `flyback.py`, `transformador.py` | n, L<sub>p</sub>, núcleo, espiras, fios, perdas, ΔT | [C] |
| Capacitores e grampo | Aulas 03 e 07 | `saida.py`, `snubber.py` | banco de saída, pós-filtro LC, grampo RCD | [C] |
| Semicondutores | Aulas 02 e 03 | `semicondutores.py` (contraprova no Power Stage Designer 5) | MOSFET, diodo, ponte, T<sub>j</sub> | [C] |
| CI, *driver* e malha | Aula 05 | `uc3845.py`, `compensador.py` | R<sub>T</sub>/C<sub>T</sub>, R<sub>s</sub>, partida, *hiccup*, compensador | [C] |
| Simulação em lote (seção 5) | LTspice [14] (34 casos) | `03_Simulacao/gera_netlist.py`, `executa_b.py`, `analisa_*.py` | medidas nos pontos extremos, transitórios | [S] |
| Simulação com modelos dos fabricantes | LTspice, modelos ST [8], TI [7] e Vishay [12] | `03_Simulacao/ltspice_real/gera_asc_real.py`, `caderno_medicoes.py`, `captura_ltspice.ps1` | esquemático, medições e capturas das curvas | [S] |
| Esquemático e placa (seção 6) | Aula 08, IPC-2221B [10], IEC 62368-1 [11] | KiCad 10 [14] com as distâncias de isolação nas regras do DRC, `04_KiCad/gera_sch.py`, `placement.py`, `router_1f.py`, `exporta_fab.py` | ERC, DRC, Gerbers, 3D | [CAD] |
| Verificação por bloco | datasheets e notas de aplicação | conferência de cada componente | seção 4.14 e apêndice A | — |
| Lista de materiais e custo (apêndice B) | distribuidores (out./nov. 2026) | `05_BOM_Custo/bom.py` | `BOM.xlsx`, `custo.xlsx` | — |
| Montagem do protótipo | enunciado [2] (Possibilidade II) · Aula 08, slide 4 (face simples) | placa de fenolite de face simples por transferência térmica, guia `08_Montagem/GUIA_MONTAGEM.md` | protótipo com o *layout* rev. B5, conferido com multímetro antes de energizar (seção 7.1) | [M] |
| Ensaios de bancada | instrumentação: Aula 05, slides 59–72 | transformador isolador, variac, osciloscópio, multímetro e carga resistiva, roteiro `08_Montagem/GUIA_ENSAIO_BANCADA.md` | tabelas teoria × simulação × bancada e formas de onda medidas (seção 7) | [M] |
| Relatório | Plano de Ensino [2] | `06_Relatorio/gera_relatorio.py` (tabelas → seção 7 → preenche → conferência → HTML/PDF) | relatório em HTML e PDF | — |

### 3.3 Hipóteses de projeto

**Tabela 4 – Hipóteses de projeto.**

| Hipótese | Valor | Justificativa |
|---|---|---|
| Frequência nas contas | f<sub>s</sub> = 65 kHz (nominal) | todas as contas usam 65 kHz. Com os valores comerciais (R<sub>T</sub> = 6,04 kΩ, C<sub>T</sub> = 2,2 nF) o oscilador dá 64,7 kHz, 0,4 % abaixo (seção 4.9) |
| Rendimento, η | 0,82 | valor típico para 36 W com grampo RCD. Em plena carga, de 90 a 264 V~, o orçamento de perdas dá 81,0–82,3 % [C] e a simulação 82,0–84,6 % [S]. Um ponto a menos no rendimento muda I<sub>p</sub> em 0,6 % |
| Razão cíclica máxima, D<sub>máx</sub> | 0,43 | no vale V<sub>b,mín</sub>, abaixo dos 0,5 do UC3845 (SLUS223 [7]), com folga para o atraso do comparador |
| Vale do *bulk* para o projeto, V<sub>b,mín</sub> | 94,6 V | hipótese conservadora. Com o capacitor escolhido, o vale em 90 V~ / 50 Hz e plena carga é 104,1 V [C] |
| Densidade de fluxo, B<sub>máx</sub> | 0,18 T | no limite de corrente, B na A<sub>e</sub> chega a 0,27 T com o limite típico mais o atraso (3,25 A) e a 0,31 T com o limite máximo (3,73 A). Com 3,73 A, na seção mínima chega a 0,38 T, abaixo de B<sub>sat</sub> ≈ 0,39 T a 100 °C (seção 4.4) |
| Densidade de corrente J, fatores k<sub>w</sub> e k<sub>p</sub> | 450 A/cm² · 0,4 · 0,3 | valores da Aula 04C para flyback (slides 19 e 20) |
| Dispersão, L<sub>lk</sub> | 2 % de L<sub>p</sub> (verificação a 3 %) | enrolamento intercalado, a confirmar por medição no transformador (seção 7) |
| Grampo RCD | V<sub>c</sub> = 1,8·V<sub>r</sub> | compromisso perda × V<sub>ds</sub> (seção 4.6) |
| Temperaturas | T<sub>a</sub> = 40 °C<br>T<sub>j</sub> ≤ 0,8·T<sub>j,máx</sub> | Aula 02, slide 71: 40 °C para ambiente ventilado (protótipo de bancada, sem gabinete) e T<sub>j</sub> até 80 % do máximo do datasheet |

### 3.4 Origem dos números e apresentação das contas

Cada valor traz uma etiqueta de origem: **[C]** cálculo (scripts de `02_Calculos`), **[S]** simulação no LTspice (`03_Simulacao`), **[CAD]** verificação no KiCad (ERC/DRC) e **[M]** medição física. Valores de catálogo são indicados como "datasheet". Na seção 4, cada equação traz fórmula, substituição numérica e resultado com unidade. Quando a grandeza varia com a rede ou a carga, a condição aparece no índice ou no texto, por exemplo I<sub>p,rms</sub>(90 V~).

### 3.5 Método de cada cálculo

Onde a aula traz um método de cálculo, ele é seguido. Onde só apresenta o circuito, usa-se a fonte indicada na tabela 4a (datasheet, nota de aplicação ou norma).

**Tabela 4a – Método e fonte de cada cálculo.**

| Cálculo | Método | Fonte |
|---|---|---|
| Potência, corrente da rede, FP e THD (4.1, 4.3) | P<sub>in</sub> = P<sub>o</sub>/η · simulação numérica do retificador · FP e THD pelas definições | Aula 01, slide 3 · Aula 06, slides 17 e 32 |
| Fusível (4.1) | 2 a 3 × I<sub>in,rms</sub>, ação lenta | Aula 07, slide 18 |
| NTC e varistor (4.1) | energia ½·C·V² · tensão acima da máxima da rede | Ametherm [12] e datasheet TDK [17] (a Aula 07, slides 14 e 19, só apresenta os componentes) |
| Filtro de EMI (4.2) | f = 1/(2π√(LC)) · fuga do Y1 | a Aula 03 (slide 52) e a Aula 08 (slide 49) pedem o filtro, sem método · CISPR 32 [18] e IEC 62368-1 [11] |
| Capacitor de *bulk* (4.3) | balanço de energia | AN-4137 [15] (a Aula 06 só mostra as formas de onda) |
| Capacitores: corrente, RSE e vida (4.3, 4.8) | I<sub>ef</sub> ≤ I<sub>R</sub> com o multiplicador de frequência · ΔV = I·Δt/C · ΔV ≈ RSE·ΔI · curva de vida | Aula 03, slides 38–43, 49, 50 e 66–68 |
| Pré-escolha dos semicondutores (4.3, 4.5, 4.7) | tensão de bloqueio e correntes média, de pico e eficaz | Aula 03, slides 6, 8 e 12 · margem de 80 % da tensão: critério do projeto |
| Perdas no MOSFET e nos diodos (4.5, 4.7) | P<sub>cond</sub> = R<sub>DS(on)</sub>·I<sub>ef</sub>² · P<sub>com</sub> = (f<sub>s</sub>/2)·t<sub>f</sub>·I·V · P = V<sub>0</sub>·I<sub>méd</sub> + R<sub>d</sub>·I<sub>ef</sub>² | Aula 02, slides 7, 15, 18 e 23 |
| Dissipadores (4.11) | circuito térmico · T<sub>j</sub> ≤ 0,8·T<sub>j,máx</sub> com T<sub>a</sub> = 40 °C | Aula 02, slides 27, 59–62 e 71 |
| Transformador (4.4) | roteiro de 14 passos: A<sub>e</sub>A<sub>w</sub>, entreferro, espiras, fios, perdas, ΔT e ocupação | Aula 04C, slides 19–30 · recálculo do entreferro: Aula 04B, slide 12 · verificação de saturação no limite de corrente: datasheets [7] e [13] |
| Grampo RCD (4.6) | potência, R e C do grampo | AN-4147 [15] (a Aula 07, slides 36–39, mostra o circuito e a origem da sobretensão) |
| UC3845: oscilador, R<sub>sense</sub>, partida e *hiccup* (4.9) | equações do datasheet | SLUS223 [7] (a Aula 07, slide 23, traz o projeto de referência da TI com o mesmo divisor, R<sub>g</sub> e filtros) |
| *Driver* (4.9) | R<sub>g</sub>, diodo de desligamento e resistor *gate*–*source* | Aula 05, slides 9–12 |
| Realimentação e compensador (4.10) | TL431 + opto, compensador tipo 2, MF ≥ 45° e MG ≥ 6 dB | TND381 [15] · circuito: Aula 07, slides 13 e 23 · diagrama de blocos: Aula 05, slide 44 |
| *Layout* (6) | distâncias e larguras pela IPC-2221B [10] · disposição, retornos e DFM | Aula 08, slides 16–26, 49 e 60–74 |

## 4. Projeto e dimensionamento

Os blocos seguem o caminho da energia, porque cada um usa números do anterior: entrada (seções 4.1 a 4.3), estágio de potência (4.4 a 4.8), comando (4.9), malha de controle (4.10), dissipadores (4.11) e verificação de cada componente contra o datasheet (4.12 a 4.14). O transformador abre o estágio de potência porque n e L<sub>p</sub> definem os esforços do interruptor, do grampo, do diodo e do filtro.

As contas usam f<sub>s</sub> = 65 kHz (nominal). O oscilador montado dá 64,7 kHz (seção 4.9).

### 4.1 Entrada e proteções

**Função.** Proteger a fonte e a rede contra sobrecorrente, corrente de energização e surtos.

**Critério** (Aula 07 [1], slides 14–19). Fusível pelo pior caso de corrente (90 V~ / 60 Hz, plena carga); NTC e varistor pelo de tensão (264 V~).

::: calc
Memória de cálculo 1 – potência de entrada e proteções (Aula 07)

Com o rendimento da tabela 4:

$$P_{in}=\frac{P_o}{\eta}=\frac{36}{0{,}82}=\mathbf{ 43,9 }\ \text{W}$$

Corrente da rede pela simulação do retificador com potência constante, C1 = 150 µF (seção 4.3) e R<sub>s</sub> = 2 Ω (NTC quente, RSE e fiação). O pior caso é **90 V~ / 60 Hz**: pulsos mais estreitos, 0,896 A eficazes contra 0,887 A em 50 Hz. Nesse ponto:

- I<sub>pico</sub> = 2,72 A
- FP ≈ 0,57
- THD ≈ 136 %
- condução de ≈ 40° por semiciclo.

Conferência pela potência absorvida da rede (inclui as perdas em R<sub>s</sub> e na ponte):

$$I_{in,\text{rms,máx}}=\frac{P_{in,\text{rede}}}{V_{ac}\,FP}=\frac{ 46,3 }{90\times 0,574 }\approx \mathbf{ 0,90 }\ \text{A}$$

Fusível de 2 a 3 vezes a corrente eficaz máxima (Aula 07, slide 18):

$$I_{\text{fus}}=(2\ \text{a}\ 3)\,I_{in,\text{rms,máx}}=(2\ \text{a}\ 3)\times 0,896=1,79\ \text{a}\ 2,69\ \text{A}\ \Rightarrow\ \textbf{T 2 A, TR5, ≥ 300 V~}$$

Energização em 264 V~ (V<sub>pk,máx</sub> = 264·√2 = 373,4 V) com o NTC frio de 10 Ω (Aula 07, slide 19). Sem ele, V<sub>pk,máx</sub>/R<sub>s</sub> = 187 A, acima do I<sub>FSM</sub> de 150 A da ponte:

$$I_{\text{inrush}}=\frac{V_{pk,\text{máx}}}{R_{NTC}+R_s}=\frac{373,4}{10+2}=\mathbf{ 31 }\ \text{A}$$

Duração do pulso: τ ≈ (R<sub>NTC</sub> + R<sub>s</sub>)·C1 = 12 Ω × 150 µF = 1,8 ms:

$$I^2t=\frac{I_{\text{inrush}}^2\,\tau}{2}=\frac{31^2\times 1{,}8\cdot 10^{-3}}{2}\approx\mathbf{0{,}87}\ \text{A}^2\text{s}$$

Energia no NTC na partida a frio, igual à energia final do *bulk* (critério da Ametherm [12]):

$$E_{NTC}=\frac{1}{2}C_b\,V_{pk,\text{máx}}^2=\frac{1}{2}\times 150\cdot 10^{-6}\times 373,4^2=\mathbf{ 10,5 }\ \text{J}$$

Com C1 +20 %, 12,5 J. Em 220 V~, 7,3 J.

Varistor acima de 264 V~, para não conduzir em regime (Aula 07, slide 14): **MOV de 275 V~ (S14K275)**, grampo ≈ 710 V a 50 A (TDK [17]).
:::

**Decisão e margem.**

- **F1:** T 2 A (2,2 × I<sub>in,rms,máx</sub>), TR5, ação lenta para suportar a energização.
- **Tensão de F1:** ≥ 300 V~ para a entrada de até 264 V~: Littelfuse 383 (38312000000) [17]. O soquete Littelfuse 560 [12] é de 250 V: o fusível é soldado nas ilhas (passo de 5,08 mm) ou a entrada fica limitada a 250 V~ (seção 4.13).
- **I²t de F1:** pulso repetido ≤ 22 % do I²t de fusão para 10⁵ ligações (Littelfuse, *Fuseology* [17]): I²t ≥ 0,87/0,22 = 4,0 A²s. O 383 tem 17,8 A²s.
- **RT1:** **Vishay/Ametherm SL10 10003** [12] (10 Ω ± 20 %, 3 A, 17 J), folga de 36 % sobre 12,5 J (264 V~, C1 +20 %). O SL10 10002 (10 J) só serve até ≈ 235 V~. Quente, cai a ≈ 1 Ω (perda na seção 4.11). *Footprint* próprio: passo de 7,8 mm, terminal de 0,8 mm e furo de 1,2 mm (apêndice A).

### 4.2 Filtro de EMI

**Função.** Atenuar o ruído de comutação conduzido à rede.

**Critério.** A Aula 03 (slide 52) e a Aula 08 (slide 49) pedem o filtro, sem método. Adotam-se cortes bem abaixo de 150 kHz (início da faixa da CISPR 32 [18]), choke para a corrente eficaz em 90 V~ / 60 Hz e fuga do Y1 abaixo de 0,25 mA (IEC 60950-1 [19]; a IEC 62368-1 [11] admite 0,5 mA em ES1).

::: calc
Memória de cálculo 2 – filtro de entrada

Choke de modo comum: L<sub>CM</sub> = 10 mH por enrolamento, nominal acima de I<sub>in,rms,máx</sub> = 0,896 A (seção 4.1) → **Schaffner RN214-1.2-02-10M (1,2 A a 40 °C)** [12].

A dispersão do choke filtra o modo diferencial com CX1 e CX2 (seção 2.8). Sem dado do fabricante, adota-se 2 % de L<sub>CM</sub>, típico: L<sub>lk,CM</sub> ≈ 200 µH.

Modo diferencial, filtro π com CX1 = 220 nF e CX2 = 100 nF:

$$C_{X,eq}=\frac{C_{X1}\,C_{X2}}{C_{X1}+C_{X2}}=\frac{220\times 100}{220+100}=68,75\ \text{nF}$$

$$f_{DM}=\frac{1}{2\pi\sqrt{L_{lk,CM}\,C_{X,eq}}}=\frac{1}{2\pi\sqrt{ 200\cdot 10^{-6}\times 68,75\cdot 10^{-9}}}=\mathbf{ 43 }\ \text{kHz}$$

Pela figura 2: ≈ 58 dB em 195 kHz (3ª harmônica de f<sub>s</sub>, a primeira dentro da faixa).

Modo comum, L<sub>CM</sub> com o único Y1 (C<sub>Y</sub> = 2,2 nF):

$$f_{CM}=\frac{1}{2\pi\sqrt{L_{CM}\,C_Y}}=\frac{1}{2\pi\sqrt{10\cdot 10^{-3}\times 2{,}2\cdot 10^{-9}}}=\mathbf{ 34 }\ \text{kHz}$$

Pela figura 2: 26 dB em 150 kHz. Fuga pelo Y1 em 250 V / 60 Hz:

$$I_{\text{fuga}}=2\pi f\,C_Y\,V=2\pi\times 60\times 2{,}2\cdot 10^{-9}\times 250=\mathbf{ 0,21 }\ \text{mA}<0{,}25\ \text{mA}$$

Descarga dos X2 por R1 + R2 = 2 × 470 kΩ, de V<sub>pk,máx</sub> ≈ 373 V até 34 V em menos de 1 s (a IEC 62368-1 [11] pede 60 V em 2 s):

$$t=R_d\,(C_{X1}+C_{X2})\ln\frac{V_{pk,\text{máx}}}{34}=0{,}94\cdot 10^{6}\times 320\cdot 10^{-9}\times\ln\frac{373}{34}=\mathbf{0{,}72}\ \text{s}<1\ \text{s}$$
:::

![Figura 2 – Atenuação estimada do filtro de EMI nos modos diferencial e comum [C].](assets/emi_atenuacao.png)

**Decisão e margem.**

- **CX1 e CX2:** filme **classe X2** entre fase e neutro: autorregenera e falha em aberto (seção 2.7).
- **CY1:** cerâmico **classe Y1** (isolação reforçada, Vishay VY1 [17]), único tipo admitido na barreira de isolação. Fuga nominal: 2π·60·2,2 nF·264 V = 0,22 mA. A tolerância de ±20 % do código comprável daria até 0,26 mA: a peça montada é escolhida por medição, com C ≤ 2,5 nF (fuga ≤ 0,25 mA em 264 V~). Liga o *bulk* ao retorno do secundário junto ao T1.
- **Limite do cálculo:** a figura 2 é ideal e usa a dispersão estimada. A verificação exige LISN.

### 4.3 Retificador e capacitor de bulk

**Função.** Converter a tensão da rede em tensão contínua para o flyback.

**Critério** (Aula 03, slide 49; Aula 06; AN-4137 [15]). Vale de V<sub>bulk</sub> em 90 V~ / 50 Hz (semiciclo mais longo) acima do vale de projeto do transformador, 94,6 V, mesmo com C1 −20 %. Tensão nominal com folga sobre o pico em 264 V~. Corrente eficaz dentro do catálogo.

::: calc
Memória de cálculo 3 – capacitor de bulk e ponte (AN-4137; Aula 03)

A estimativa da seção 2.1 supõe descarga no semiciclo inteiro. Com o pico simulado em 90 V~ / 50 Hz, V<sub>b,pk</sub> = 124,0 V, e o vale com o capacitor escolhido, V<sub>b,mín</sub> = 104,1 V:

$$C_b=\frac{P_{in}}{f_{\text{rede}}\left(V_{b,pk}^2-V_{b,\text{mín}}^2\right)}=\frac{ 43,9 }{50\times\left(124,0^2-104,1^2\right)}=193\ \mu\text{F}$$

A estimativa é conservadora, pois a ponte só conduz ≈ 40° por semiciclo (seção 4.1). O valor final vem da simulação com os valores comerciais da tabela 5: **C1 = 150 µF / 400 V, 105 °C** (Nichicon UCY [12]):

- V<sub>b,mín</sub> = **104,1 V**, ondulação de 19,9 V (90 V~ / 50 Hz)
- I<sub>C,rms</sub> = 0,81 A de baixa frequência (90 V~ / 60 Hz; a tabela 5 é de 50 Hz)
- corrente total: a parcela de 65 kHz do flyback, I<sub>HF</sub> = √(I<sub>p,rms</sub>² − I<sub>p,méd</sub>²) = 0,65 A, é referida a 120 Hz pelo multiplicador de frequência do catálogo (×1,8; Aula 03, slide 38): I<sub>eq</sub> = √(0,81² + (0,65/1,8)²) = **0,89 A** ≤ I<sub>R</sub> = 1,03 A (86 %). I<sub>R</sub> já corresponde à perda na RSE admitida a 105 °C
- vida útil (Aula 03, slides 39–42): com I/I<sub>R</sub> = 0,86 e T<sub>A</sub> = 40 °C, abaixo da curva de 200 000 h do slide 39 (capacitor de 3 000 h; o UCY é de 12 000 h a 105 °C)
- V<sub>b,máx</sub> = 369,6 V em 264 V~ (92 % de 400 V), abaixo de V<sub>pk,máx</sub> pelas quedas na ponte e em R<sub>s</sub>.

Ponte pela tensão de bloqueio (Aula 03, slide 6), limitada a 80 % da nominal (critério do projeto):

$$V_{RRM}\geq\frac{V_{pk,\text{máx}}}{0{,}8}=\frac{ 373,4 }{0{,}8}=467\ \text{V}\ \Rightarrow\ \textbf{GBU4J (4 A / 600 V)}$$

Por diodo, em 90 V~ / 60 Hz: I<sub>méd</sub> = 0,190 A, I<sub>rms</sub> = 0,63 A e I<sub>pico</sub> = 2,72 A. O surto de energização pede I<sub>FSM</sub> ≥ 100 A; o GBU4J tem 150 A (datasheet [12]).
:::

**Tabela 5 – Escolha do capacitor de bulk (90 V~, 50 Hz, plena carga) [C].**

| C | C/P<sub>o</sub> | V<sub>bulk,mín</sub> (V) | Ondulação (V) | I<sub>C,rms</sub> (A) | FP | THD (%) | Vale ≥ 94,6 V com −20 %? |
|---|---|---|---|---|---|---|---|
| 68 µF | 1,89 µF/W | 80,9 | 43,6 | 0,72 | 0,61 | 104 | não |
| 82 µF | 2,28 µF/W | 88,2 | 36,2 | 0,74 | 0,60 | 112 | não |
| 100 µF | 2,78 µF/W | 94,6 | 29,8 | 0,76 | 0,60 | 119 | só nominal |
| 120 µF | 3,33 µF/W | 99,4 | 24,9 | 0,78 | 0,59 | 126 | limite |
| **150 µF** | 4,17 µF/W | **104,1** | 19,9 | 0,80 | 0,58 | 132 | **sim** (≈ 100 V com −20 %, caso simulado) |

![Figura 3 – Tensão de bulk e corrente da rede em 90 V~ / 50 Hz e 220 V~ / 60 Hz [C].](assets/entrada_formas_de_onda.png)

**Decisão e margem.**

- **C1 = 150 µF:** menor valor comercial que, com −20 % (120 µF), mantém o vale acima de 94,6 V: 99,4 V no cálculo (tabela 5) e 99,5 V na simulação [S] (seção 5.6). O de 120 µF cairia a ≈ 96 µF, abaixo do vale de projeto (entre as linhas de 82 e 100 µF).
- **Tecnologia:** eletrolítico de alumínio, único com essa energia em volume razoável (seção 2.7), série de 105 °C pela vida útil (Aula 03, slides 39–41).

### 4.4 Transformador

**Função.** Armazenar a energia de cada ciclo e isolar a saída (seção 2.4).

Segue o roteiro da Aula 04C: projeto elétrico (seção 4.4.1) e projeto físico (seção 4.4.2).

#### 4.4.1 Projeto elétrico: relação de espiras e indutância

**Critério.** MCD no pior caso (vale de 90 V~, plena carga) com D ≤ D<sub>máx</sub> = 0,43 (tabela 4), e tensão no dreno (refletida mais grampo) dentro da classe de 650 V. Equações da seção 2.2.

::: calc
Memória de cálculo 4 – projeto elétrico (Aula 04C, slides 19–23)

Vale de projeto V<sub>b,proj</sub> = 94,6 V (conservador, tabela 4), abaixo do vale real V<sub>b,mín</sub> = 104,1 V. Tensão refletida que dá D<sub>máx</sub> nesse vale e relação de espiras:

$$V_r=\frac{D_{\text{máx}}}{1-D_{\text{máx}}}\,V_{b,\text{proj}}=\frac{0{,}43}{0{,}57}\times 94,6=71,4\ \text{V}$$

$$n=\frac{V_r}{V_o+V_F}=\frac{ 71,4 }{12{,}0+0{,}7}=5,62\ \Rightarrow\ \text{adotado } n=\mathbf{ 6,00 }\ (30:5)$$

n sobe para 6 porque as espiras são inteiras (seção 4.4.2). Pico de projeto (V<sub>b,proj</sub>, D<sub>máx</sub>), indutância e energia por ciclo:

$$I_{p,\text{proj}}=\frac{2\,P_o}{\eta\,V_{b,\text{proj}}\,D_{\text{máx}}}=\frac{2\times 36}{0{,}82\times 94,6\times 0{,}43}=2,159\ \text{A}$$

$$L_p=\frac{V_{b,\text{proj}}\,D_{\text{máx}}}{I_{p,\text{proj}}\,f_s}=\frac{ 94,6\times 0{,}43}{ 2,159\times 65\,000}=289,9\ \mu\text{H}$$

$$W=\frac{P_o}{\eta\,f_s}=\frac{36}{0{,}82\times 65\,000}=675\ \mu\text{J}$$

Adota-se L<sub>p</sub> = **299,4 µH**, valor do qual dependem limite de corrente, grampo, compensador e simulações. Em MCD o pico só depende da potência (seção 2.2) e é o I<sub>p</sub> usado daqui em diante:

$$I_p=\sqrt{\frac{2\,P_{in}}{L_p\,f_s}}=\sqrt{\frac{2\times 43,9}{ 299,4\cdot 10^{-6}\times 65\,000}}=\mathbf{ 2,124 }\ \text{A}$$

No vale real (90 V~ / 50 Hz):

$$D_{90}=\frac{L_p\,I_p\,f_s}{V_{b,\text{mín}}}=\frac{ 299,4\cdot 10^{-6}\times 2,124\times 65\,000}{ 104,1 }=\mathbf{ 0,397}<D_{\text{máx}}$$

Em 264 V~ com 10 % de carga, t<sub>on,mín</sub> = 555 ns, acima dos 350 ns que o UC3845 resolve. Esforços em 264 V~ (V<sub>b,máx</sub> = 369,6 V), com o grampo de projeto V<sub>c</sub> = 1,8·V<sub>r</sub> (seção 4.6):

$$V_r=n\,(V_o+V_F)=6,00\times 12{,}7=76,2\ \text{V}$$

$$V_{ds,\text{máx}}=V_{b,\text{máx}}+1{,}8\,V_r=369,6+137=\mathbf{ 507 }\ \text{V}\ (78\ \%\ \text{de 650 V})$$

$$V_{D,\text{rev}}=V_o+\frac{V_{b,\text{máx}}}{n}=12+\frac{ 369,6 }{ 6,00 }=\mathbf{ 74 }\ \text{V}\qquad I_{s,pk}=n\,I_p=6,00\times 2,12=\mathbf{ 12,7 }\ \text{A}$$

V<sub>D,rev</sub> não inclui a oscilação da dispersão (seção 4.7). As correntes do secundário não dependem da rede (MCD): em plena carga, I<sub>s,rms</sub> = 5,42 A e I<sub>C,rms</sub> = 4,51 A (tabela 6).
:::

**Tabela 6 – Esforços calculados por ponto de operação (correntes no vale de V<sub>bulk</sub>, tensões no pico de V<sub>bulk</sub>) [C].**

| V<sub>ac</sub> | carga | D | I<sub>p</sub> (A) | I<sub>p,rms</sub> (A) | I<sub>s,pk</sub> (A) | I<sub>s,rms</sub> (A) | I<sub>c,rms</sub> (A) | V<sub>ds</sub> com V<sub>c</sub> = 1,8·V<sub>r</sub> (V) | V<sub>d,rev</sub> (V) |
|---|---|---|---|---|---|---|---|---|---|
| 90 | 100 % | 0,397 | 2,12 | 0,773 | 12,7 | 5,42 | 4,51 | 261 | 33 |
| 127 | 100 % | 0,255 | 2,12 | 0,620 | 12,7 | 5,42 | 4,51 | 313 | 41 |
| 220 | 100 % | 0,138 | 2,12 | 0,456 | 12,7 | 5,42 | 4,51 | 445 | 63 |
| 264 | 10 % | 0,036 | 0,67 | 0,074 | 4,0 | 0,96 | 0,92 | 507 | 74 |
| 264 | 100 % | 0,114 | 2,12 | 0,414 | 12,7 | 5,42 | 4,51 | 507 | 74 |

![Figura 4 – Formas de onda calculadas em 90 e 264 V~, plena carga: corrente do primário, do secundário e tensão no dreno [C].](assets/flyback_formas_de_onda.png)

#### 4.4.2 Projeto físico

**Componente.** Núcleo **E de ferrite** Thornton NEE-30/15/14 (E-30/15/14) [13], IP12R, com entreferro e carretel horizontal de 12 pinos: perdas baixas em 65 kHz e energia do ciclo armazenada no entreferro (seção 2.4).

**Critério.** Passos da Aula 04C, mais a saturação no limite de corrente na seção mínima (seção 2.4), que decide N<sub>p</sub>.

::: calc
Memória de cálculo 5 – transformador E-30/15/14, 30/5/7 espiras (Aula 04C, slides 21–30)

Produto de áreas (passo 3) com k<sub>w</sub> = 0,4, k<sub>p</sub> = 0,3 e J = 450 A/cm² da aula e B<sub>máx</sub> = 0,18 T (tabela 4). Os 0,3 T do exemplo da aula (20 kHz) pediriam só 0,38 cm⁴ e levariam ao E-30/15/7, que satura no limite de corrente do UC3845 (≈ 0,52 T > 0,39 T).

$$A_eA_w\geq\frac{1{,}1\,P_o\cdot 10^4}{k_w\,k_p\,J\,f_s\,B_{\text{máx}}}=\frac{1{,}1\times 36\times 10^4}{0{,}4\times 0{,}3\times 450\times 65\,000\times 0,18}=\mathbf{ 0,627 }\ \text{cm⁴}$$

E-30/15/14: A<sub>e</sub> = 1,22 cm², A<sub>w</sub> = 0,85 cm² e A<sub>e</sub>A<sub>w</sub> = 1,04 cm⁴ (catálogo Thornton [13]: l<sub>e</sub> = 67 mm, V<sub>e</sub> = 8,17 cm³). A seção mínima não é publicada; pela perna central, 6,7 × 14,6 mm ≈ 98 mm².

Entreferro e espiras pela aula (passos 4 e 5), com I<sub>p,proj</sub>:

$$l_g=\frac{2\,\mu_0\,W}{B_{\text{máx}}^2\,A_e}=\frac{2\times 4\pi\cdot 10^{-7}\times 675\cdot 10^{-6}}{ 0,18^2\times 1,22\cdot 10^{-4}}=0,429\ \text{mm}$$

$$N_p=\frac{B_{\text{máx}}\,l_g}{\mu_0\,I_{p,\text{proj}}}=\frac{ 0,18\times 0,429\cdot 10^{-3}}{4\pi\cdot 10^{-7}\times 2,159}=28,5\ \Rightarrow\ 29$$

Saturação (seção 2.4): no maior pico do limite de corrente, I<sub>lim,máx</sub> = 3,73 A (seção 4.9), B < B<sub>sat</sub> = 0,39 T (IP12R a 100 °C [13]) na seção mínima:

$$N_p\geq\frac{L_p\,I_{\text{lim,máx}}}{B_{\text{sat}}\,A_{\text{mín}}}=\frac{ 299,4\cdot 10^{-6}\times 3,73}{ 0,39\times 98\cdot 10^{-6}}=29,3\ \Rightarrow\ N_p=\mathbf{ 30 }$$

Secundário pela relação calculada. Auxiliar para V<sub>CC</sub> ≈ 16 V depois do diodo D4:

$$N_s=\frac{N_p}{n}=\frac{ 30 }{ 5,62 }=5,34\Rightarrow\mathbf{ 5}\ (n=6,00)$$

$$N_{aux}=N_s\,\frac{V_{CC}+V_D}{V_o+V_F}=5\times\frac{16+0{,}9}{12{,}7}=6,65\Rightarrow\mathbf{ 7}$$

Com N<sub>p</sub> inteiro, o entreferro é recalculado para manter L<sub>p</sub> (Aula 04B, slide 12). B em regime (I<sub>p</sub>, A<sub>e</sub>) e no limite máximo (I<sub>lim,máx</sub>, A<sub>mín</sub>):

$$l_g=\frac{\mu_0\,N_p^2\,A_e}{L_p}=\frac{4\pi\cdot 10^{-7}\times 30^2\times 1,22\cdot 10^{-4}}{ 299,4\cdot 10^{-6}}=\mathbf{ 0,46 }\ \text{mm}$$

$$B_{\text{nom}}=\frac{L_p\,I_p}{N_p\,A_e}=\frac{ 299,4\cdot 10^{-6}\times 2,124}{ 30\times 1,22\cdot 10^{-4}}=\mathbf{ 0,17 }\ \text{T}$$

$$B_{\text{lim}}=\frac{L_p\,I_{\text{lim,máx}}}{N_p\,A_{\text{mín}}}=\frac{ 299,4\cdot 10^{-6}\times 3,73}{ 30\times 98\cdot 10^{-6}}=\mathbf{ 0,38 }\ \text{T}<B_{\text{sat}}=0,39\ \text{T}$$

Na A<sub>e</sub>, o limite de corrente dá 0,27 T no típico com atraso (3,25 A) e 0,31 T no máximo (3,73 A). Passa de B<sub>máx</sub> porque o limite fica acima de I<sub>p</sub>: ali o critério é B<sub>sat</sub>. Espaçador de 0,23 mm entre as metades (A<sub>L</sub> = 333 nH), com ajuste final pela medida de L<sub>p</sub>.

Fios limitados pelo efeito pelicular (passo 7):

$$\Delta=\frac{7{,}5}{\sqrt{f_s}}=\frac{7{,}5}{\sqrt{65\,000}}=0,0294\ \text{cm}\quad\Rightarrow\quad d_{\text{fio}}\leq 2\Delta=0,0588\ \text{cm}\ \ (\leq 23\ \text{AWG})$$

As seções usam o vale de projeto (V<sub>b,proj</sub>, D = 0,437): I<sub>p,rms</sub> = 0,811 A, acima dos 0,773 A de 90 V~ da tabela 6:

$$S_p=\frac{I_{p,\text{rms}}}{J}=\frac{ 0,811 }{450}=1,80\cdot 10^{-3}\ \text{cm}^2\Rightarrow\mathbf{ 1 }\times\mathbf{ 23 }\ \text{AWG}$$

$$S_s=\frac{I_{s,\text{rms}}}{J}=\frac{ 5,42 }{450}=12,04\cdot 10^{-3}\ \text{cm}^2\Rightarrow\mathbf{ 5 }\times\mathbf{ 23 }\ \text{AWG}$$

O 23 AWG tem 2,58·10⁻³ cm² de cobre: o secundário pede 4,66 fios → 5. A fórmula da aula (passo 9), com (1 − D<sub>máx</sub>) no lugar do D<sub>2</sub> real da MCD, dá o mesmo:

$$I_{s,\text{rms}}=I_{p,\text{proj}}\,\frac{N_p}{N_s}\sqrt{\frac{1-D_{\text{máx}}}{3}}=2,159\times 6\times\sqrt{\frac{1-0{,}43}{3}}=5,65\ \text{A}\ \Rightarrow\ \frac{ 5,65/450}{2{,}58\cdot 10^{-3}}=4,86\ \Rightarrow\ 5\ \text{fios}$$

Auxiliar: 1 × 28 AWG.

Perdas no núcleo (passo 6), com K<sub>H</sub> = 4·10⁻⁵ e K<sub>E</sub> = 4·10⁻¹⁰ da aula e o B em regime:

$$P_{\text{núcleo}}=B^{2,4}\,(K_H\,f_s+K_E\,f_s^2)\,V_e=0,17^{2,4}\times(4\cdot 10^{-5}\times 65\,000+4\cdot 10^{-10}\times 65\,000^2)\times 8{,}17=\mathbf{ 0,53 }\ \text{W}$$

Resistência dos enrolamentos (passo 10), com ρ<sub>23 AWG</sub> = 6,68·10⁻⁴ Ω/cm a 20 °C, l<sub>t</sub> = 6,7 cm e fator 1,336 para 100 °C (conservador: a aula usa 20 °C), e perdas no cobre (passo 11):

$$R_{cu,p}=\frac{N_p\,\rho\,l_t}{n_f}\times 1{,}336=\frac{ 30\times 6{,}68\cdot 10^{-4}\times 6{,}7}{ 1 }\times 1{,}336=179\ \text{mΩ}\qquad R_{cu,s}=\frac{ 5\times 6{,}68\cdot 10^{-4}\times 6{,}7}{ 5 }\times 1{,}336=6,0\ \text{mΩ}$$

$$P_{\text{cobre}}\approx R_{cu,p}\,I_{p,\text{rms}}^2+R_{cu,s}\,I_{s,\text{rms}}^2=179\cdot 10^{-3}\times 0,811^2+6,0\cdot 10^{-3}\times 5,42^2=\mathbf{ 0,29 }\ \text{W}\ \ (\text{com o auxiliar})$$

Elevação de temperatura (passos 12 e 13) e ocupação (passo 14):

$$\Delta T=(P_{\text{núcleo}}+P_{\text{cobre}})\cdot 23\,(A_eA_w)^{-0{,}37}=(0,53+0,29)\times 22,7=\mathbf{ 18,6 }\ \text{°C}\leq 40\ {}^\circ\text{C}$$

$$K_{\text{ocup}}=\frac{A_{w,\text{nec}}}{A_w}=\frac{ 0,264 }{ 0,85 }=\mathbf{ 0,31}\leq 0{,}7$$

Dispersão de pior caso estimada em 3 % de L<sub>p</sub> = 9,0 µH. O grampo é projetado com 2 % e verificado com 3 % (seção 4.6).

Isolação reforçada pela IEC 62368-1 [11] (Aula 04C, slides 37–38), construída como na AN-18 [9]:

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

**Decisão e margem.**

- **E-30/15/14 (30/5/7 espiras):** adotado, disponível no laboratório. A<sub>e</sub>A<sub>w</sub> 1,7 vez o mínimo, ocupação de 0,31, ΔT = 18,6 °C e B<sub>lim</sub> = 0,38 T na seção mínima.
- **E-30/15/7 (metade da área):** não atende (A<sub>e</sub>A<sub>w</sub> = 0,48 cm⁴ < 0,627 cm⁴). Pela saturação ainda pediria 59 espiras, com ocupação de 0,65.
- **E-42/15:** atende, mas com A<sub>e</sub>A<sub>w</sub> 4,5 vezes o mínimo, ocupa mais placa, e a relação 20:3 eleva V<sub>r</sub> e V<sub>ds</sub>.
- **Saturação:** a folga na seção mínima é pequena (≈ 2 %) e depende de A<sub>mín</sub> estimada, por isso o T1 é ensaiado a quente antes da montagem (figura 6 e seção 7).

A ficha de fabricação (pinagem, camadas, ensaios de L<sub>p</sub>, L<sub>lk</sub>, relação e fase) está no guia de montagem.

![Figura 5 – Núcleos candidatos e sensibilidade das perdas à densidade de fluxo [C].](assets/trafo_nucleos.png)

![Figura 6 – Densidade de fluxo no núcleo a partir das correntes simuladas: em regime (A<sub>e</sub>) e na partida em 264 V~, nos ciclos no limite de corrente (A<sub>e</sub> e seção mínima A<sub>mín</sub> ≈ 98 mm²).](assets/fig_B_nucleo.png)

### 4.5 Interruptor e perdas

**Função.** Chavear o primário.

**Critério.** Pré-escolha pela tensão máxima de bloqueio e pelas correntes média, de pico e eficaz (Aula 03, slides 6 e 12), com tensão ≤ 80 % da nominal (critério do projeto). Depois, perdas e temperatura (Aula 02, slides 18 e 59–62), com contraprova no Power Stage Designer 5.

::: calc
Memória de cálculo 6 – MOSFET STF13N65M2 (Aulas 02 e 03)

Pré-escolha:

- **tensão:** V<sub>ds,máx</sub> = V<sub>b,máx</sub> + 1,8·V<sub>r</sub> = 507 V (264 V~, seção 4.4.1) → classe de 650 V (78 % ≤ 80 %)
- **corrente:** I<sub>p</sub> = 2,12 A (pico), I<sub>p,rms</sub> = 0,773 A (eficaz, 90 V~) e I<sub>D,méd</sub> = P<sub>in</sub>/V<sub>b,mín</sub> = 0,42 A (média, 90 V~). I<sub>D</sub> ≥ 4 A, pois no limite de corrente o pico chega a 3,73 A
- **encapsulamento:** TO-220FP (isolado).

O pico não depende da rede (seção 4.4.1), mas o eficaz cai com D (I<sub>p,rms</sub> = I<sub>p</sub>·√(D/3)): 0,773 A em 90 V~ e 0,414 A em 264 V~. Condução com R<sub>DS(on)</sub> a 125 °C (860 mΩ, 2 × o de 25 °C, datasheet [8]; Aula 02, slide 18):

$$P_{\text{cond}}(90\ \text{V}\!\sim)=R_{DS(on),125}\,I_{p,\text{rms}}^2=0{,}86\times 0,773^2=\mathbf{ 0,51 }\ \text{W}\qquad P_{\text{cond}}(264\ \text{V}\!\sim)=0{,}86\times 0,414^2=\mathbf{ 0,15 }\ \text{W}$$

A perda no bloqueio cresce com a tensão e é a maior parcela: o total é calculado em 264 V~. O tempo de queda é limitado pela descarga do *gate*: t<sub>f,ef</sub> = Q<sub>gd</sub>/I<sub>g,off</sub> = 7 nC / 0,29 A = 24,5 ns, com I<sub>g,off</sub> = V<sub>pl</sub>/(R<sub>g,off</sub> + R<sub>g,int</sub> + R<sub>drv</sub>) = 5/(1 + 6,5 + 10) A (datasheet [8] e *driver* da seção 4.9).

A tensão bloqueada é a do grampo montado (R = 9 kΩ, L<sub>lk</sub> = 2 %, seção 4.6): V<sub>b,máx</sub> + V<sub>c</sub> = 369,6 + 134,8 ≈ 504 V, e não os 507 V da pré-escolha (1,8·V<sub>r</sub>). Com 3 % seriam 523 V.

$$P_{\text{off}}=\frac{1}{2}V_{ds}\,I_p\,t_{f,\text{ef}}\,f_s=\frac{1}{2}\times 504\times 2,124\times 24,5\cdot 10^{-9}\times 65\,000=\mathbf{ 0,85 }\ \text{W}$$

A Aula 02 (slides 18 e 23) usa o t<sub>f</sub> do datasheet (12 ns, medido com *driver* forte), o que dá metade: $P_{\text{off}}=\frac{f_s}{2}\,t_f\,I_p\,V_{ds}=\frac{65\,000}{2}\times 12\cdot 10^{-9}\times 2,124\times 504=0,42\ \text{W}$. Usa-se t<sub>f,ef</sub> porque a saída do UC3845 descarrega o *gate* com menos corrente que o circuito de ensaio do datasheet: a perda fica do lado seguro.

Na entrada em condução, com corrente nula (seção 2.6), restam:

- descarga de C<sub>oss</sub>: P<sub>on</sub> = ½·C<sub>o(er)</sub>·V<sub>b,máx</sub>²·f<sub>s</sub> = ½ × 27,5 pF × 369,6² × 65 000 = 0,12 W (datasheet [8])
- carga do *gate*: P<sub>gate</sub> = Q<sub>g</sub>·V<sub>CC</sub>·f<sub>s</sub> = 17 nC × 16,4 V × 65 000 = 0,018 W (V<sub>CC</sub> em regime, simulado em 264 V~).

Total em 264 V~ e T<sub>j</sub> sem dissipador (R<sub>θJA</sub> = 62,5 °C/W):

$$P_{\text{total}}=0,15+0,85+0,12+0,018\approx\mathbf{ 1,14 }\ \text{W}$$

$$T_j=T_a+P_{\text{total}}\,R_{\theta JA}=40+1,14\times 62{,}5=\mathbf{ 111 }\ \text{°C}$$

O limite é 0,8 × 150 = 120 °C (Aula 02, slide 71): sem dissipador o Q1 ficaria 9 °C abaixo. O dissipador é **mantido** porque a folga é pequena e depende de t<sub>f,ef</sub>, estimado, e porque com T<sub>a</sub> = 50 °C (gabinete) T<sub>j</sub> chegaria a 121 °C (seção 4.11). Em 90 V~ o total é 0,98 W, dominado pela condução.
:::

**Tabela 8 – MOSFETs candidatos (650 V) [C].**

| MOSFET | R<sub>DS(on)</sub> 25 °C (mΩ) | P<sub>tot</sub> 90 V (W) | P<sub>tot</sub> 264 V (W) | R<sub>θJC</sub> (°C/W) | isolado | T<sub>j</sub> com FK 224 (°C) |
|---|---|---|---|---|---|---|
| IPA65R400CE (Infineon CoolMOS CE, TO-220FP) | 400 | 1,08 | 1,37 | 4,00 | sim | 72 |
| STP13N65M2 (ST MDmesh M2, TO-220) | 430 | 0,98 | 1,14 | 1,14 | não | 62 |
| **STF13N65M2** (ST MDmesh M2, TO-220FP isolado) | 430 | 0,98 | 1,14 | 5,00 | sim | 67 |
| FCPF190N65S3 (onsemi SuperFET III, TO-220F) | 190 | 0,81 | 1,39 | 3,50 | sim | 71 |

**Decisão e margem.**

- **Q1 = STF13N65M2** (650 V, MDmesh M2 [8]): menor perda em 264 V~ entre os isolados da tabela 8.
- **Encapsulamento:** o STP13N65M2 tem a mesma perda, mas aba metálica (TO-220). O TO-220FP dispensa mica no dissipador.

### 4.6 Grampo RCD

**Função.** Absorver a energia da dispersão no bloqueio e limitar a tensão no dreno.

**Critério.** A Aula 07 (slides 36–39) mostra a origem da sobretensão e o circuito RCD, sem fórmulas: o dimensionamento segue a AN-4147 [15]. V<sub>ds</sub> ≤ 520 V em 264 V~ (80 % de 650 V, critério do projeto). A AN-4147 sugere V<sub>c</sub> entre 2 e 2,5·V<sub>r</sub>; adota-se 1,8·V<sub>r</sub> porque com 2·V<sub>r</sub> o V<sub>ds</sub> passaria de 520 V. Resistores para a potência no **limite de corrente**, pois a energia de dispersão cresce com I<sub>p</sub>².

::: calc
Memória de cálculo 7 – snubber RCD (AN-4147; Aula 07, slides 36–39)

**Projeto:** V<sub>c</sub> = 1,8·V<sub>r</sub> (compromisso da figura 7), dispersão de 2 % de L<sub>p</sub> (L<sub>lk</sub> = 6,0 µH) e I<sub>p</sub> = 2,12 A:

$$V_c=1{,}8\,V_r=1{,}8\times 76,2=137,2\ \text{V}\qquad E=\frac{1}{2}L_{lk}\,I_p^2=\frac{1}{2}\times 6,0\cdot 10^{-6}\times 2,12^2=13,5\ \mu\text{J}$$

$$P=E\,f_s\,\frac{V_c}{V_c-V_r}=13,5\cdot 10^{-6}\times 65\,000\times\frac{ 137,2 }{ 137,2-76,2 }=\mathbf{ 1,98 }\ \text{W}$$

$$R=\frac{V_c^2}{P}=\frac{ 137,2^2}{ 1,98 }=\mathbf{ 9,5 }\ \text{kΩ}$$

Adota-se **R5 ∥ R6 = 2 × 18 kΩ = 9 kΩ**. C para ondulação de V<sub>c</sub> de 10 %:

$$C\geq\frac{1}{0{,}1\,R\,f_s}=\frac{1}{0{,}1\times 9,5\cdot 10^{3}\times 65\,000}=16,2\ \text{nF}\ \Rightarrow\ C_2=\mathbf{22}\ \text{nF / 630 V}$$

**Grampo montado:** com R = 9 kΩ, V<sub>c</sub> sai de V<sub>c</sub>(V<sub>c</sub> − V<sub>r</sub>) = E·f<sub>s</sub>·R: 134,8 V com L<sub>lk</sub> = 2 % e 153,4 V com 3 % (projeto: 137,2 V). Em 264 V~:

$$P=\frac{V_c^2}{R}=\frac{ 134,8^2}{9000}=\mathbf{ 2,02 }\ \text{W}\ (\text{3 \%: } 2,62\ \text{W})$$

$$V_{ds}=V_{b,\text{máx}}+V_c=369,6+134,8=\mathbf{ 504 }\ \text{V}\ (L_{lk}=2\ \%)\qquad V_{ds}=369,6+153,4=\mathbf{ 523 }\ \text{V}\ (L_{lk}=3\ \%)$$

**Limite de corrente:** com I<sub>lim,máx</sub> = 3,73 A e L<sub>lk</sub> = 3 %, **P<sub>lim</sub> = 6,0 W**, 3,0 W por resistor: a nominal do PR03 [17], sem folga, aceita porque só dura até o *hiccup* (seção 4.9). Resistores de **3 W (PR03)**, 1,0 W cada em regime (2 %).

Diodo **UF4007** (1 A, 1000 V, t<sub>rr</sub> 75 ns, datasheet [12]), conduzindo ≈ 209 ns por ciclo (projeto, 2 %).
:::

**Tabela 9 – Compromisso do grampo com a dispersão (V<sub>c</sub> = 1,8·V<sub>r</sub>, R calculado para cada L<sub>lk</sub>) [C].**

| L<sub>lk</sub> | E/ciclo (µJ) | P (W) | R (kΩ) | C mín (nF) | t grampo (ns) | V<sub>ds</sub> máx (V) |
|---|---|---|---|---|---|---|
| 1% (3,0 µH) | 6,8 | 0,99 | 19,0 | 8,1 | 104 | 507 |
| 2% (6,0 µH) | 13,5 | 1,98 | 9,5 | 16,2 | 209 | 507 |
| 3% (9,0 µH) | 20,3 | 2,96 | 6,3 | 24,2 | 313 | 507 |

<div class="fig2">

![Figura 7 – Compromisso entre potência dissipada e tensão de grampo [C].](assets/snubber_compromisso.png)

![Figura 8 – Dreno sem o grampo RCD em 264 V~ (traçado a partir da simulação): V<sub>ds</sub> iria a 856 V, acima da classe do MOSFET, o que torna o grampo necessário.](assets/sem_snubber_264V_comut.png)

</div>

**Decisão e margem.**

- **V<sub>c</sub> = 1,8·V<sub>r</sub>:** dreno em 504 V (montado, 2 %) com ≈ 2 W, a segunda maior perda do orçamento.
- **Sensibilidade:** com 3 % o cálculo dá 523 V, 0,6 % acima do critério. Com a recuperação de D2 e a capacitância do dreno, a simulação dá 498 V (seção 5.6). A dispersão real é medida no T1 antes da montagem.
- **Alternativa descartada:** TVS P6KE180A (Aula 07, slide 39), que levaria o dreno a ≈ 616 V.
- **C2:** **filme de polipropileno**, que suporta o pulso de I<sub>p</sub> a cada bloqueio com perdas muito baixas (seção 2.7).

### 4.7 Secundário e diodo de saída

**Função.** Retificar a corrente do secundário.

**Critério** (Aula 03, slide 8; Aula 02, slides 7 e 15). Tensão reversa simulada ≤ 80 % de V<sub>RRM</sub> (critério do projeto), correntes, perdas e temperatura.

::: calc
Memória de cálculo 8 – diodo de saída e amortecimento (Aula 02; SLUP100)

Em 264 V~, V<sub>D,rev</sub> = 74 V calculado (seção 4.4.1) e 85–86 V simulado [S] (89 V com L<sub>lk</sub> = 3 %): a dispersão oscila com a capacitância do diodo. Com 100 V seriam 86 % da nominal. Escolhe-se a **classe de 150 V** (57 %).

**STPS20150CT** (2 × 10 A, anodos em paralelo), modelo do datasheet [8]: V<sub>0</sub> = 0,64 V e R<sub>d</sub> = 5,5 mΩ. Correntes em plena carga, iguais em qualquer rede (MCD): I<sub>s,pk</sub> = 12,7 A, I<sub>s,méd</sub> = I<sub>o</sub> = 3 A e I<sub>s,rms</sub> = 5,42 A.

$$P_D=V_0\,I_{s,\text{méd}}+R_d\,I_{s,\text{rms}}^2=0,64\times 3+5,5\cdot 10^{-3}\times 5,42^2=\mathbf{ 2,08 }\ \text{W}$$

$$T_j=T_a+P_D\,R_{\theta JA}=40+2,08\times 62\approx\mathbf{ 165 }\ \text{°C}\quad(\text{sem dissipador},\ T_{j,\text{máx}}=175\ {}^\circ\text{C})\ \Rightarrow\ \text{dissipador obrigatório}$$

Amortecedor RC (Todd, SLUP100 [16]) para a ressonância da dispersão de projeto (2 % de L<sub>p</sub>) refletida ao secundário com C<sub>j</sub> ≈ 2 × 400 pF:

$$L_{lk,s}=\frac{0{,}02\,L_p}{n^2}=\frac{0{,}02\times 299,4\cdot 10^{-6}}{ 6,00^2}=166\ \text{nH}\qquad f_{\text{osc}}=\frac{1}{2\pi\sqrt{L_{lk,s}\,C_j}}=\frac{1}{2\pi\sqrt{ 166\cdot 10^{-9}\times 800\cdot 10^{-12}}}=13,8\ \text{MHz}$$

$$R=\sqrt{\frac{L_{lk,s}}{C_j}}=\sqrt{\frac{ 166\cdot 10^{-9}}{800\cdot 10^{-12}}}=14,4\ \Omega\ \Rightarrow\ R_{15}=\mathbf{ 15 }\ \Omega$$

C ≈ 3·C<sub>j</sub> → **C9 = 2,2 nF / 250 V, filme PP**. O resistor dissipa a energia de C9 a cada ciclo. Em 264 V~:

$$P_{RC}\approx C\,V_{D,\text{rev}}^2\,f_s=2,2\cdot 10^{-9}\times 73,6^2\times 65\,000\approx\mathbf{ 0,77 }\ \text{W}\ \Rightarrow\ R_{15}\ \text{de 2 W}$$

A mesma conta dá 0,15 W em 90 V~ e 0,57 W em 220 V~. A simulação com os modelos dos fabricantes dá 0,11 / 0,42 / 0,59 W em 90 / 220 / 264 V~ [S]: a conta é um limite superior, porque parte das transições de tensão no diodo é lenta em relação a R15·C9 (33 ns). Essa perda entra no orçamento da tabela 16.
:::

**Decisão e margem.**

- **Schottky:** queda baixa e sem recuperação reversa (Aula 02, slide 15). Mesmo assim é a maior perda da fonte, pois conduz toda a corrente de saída.
- **Classe de tensão:** pela tensão simulada, porque a oscilação soma ≈ 12 V ao valor ideal.
- **C9:** filme PP, pelos pulsos de alta frequência (seção 2.7), com folga de 250 V sobre 86 V.

### 4.8 Filtro de saída

**Função.** Entregar 12 V com ondulação ≤ 120 mV.

**Critério.** Capacitância mínima, RSE, corrente eficaz, tensão, temperatura e custo (Aula 03, slide 49; seção 2.7).

::: calc
Memória de cálculo 9 – banco de saída e pós-filtro (Aula 03, slides 49, 50 e 66–68)

Em plena carga o diodo conduz D<sub>2</sub> = 0,542 do período (em MCD, igual em qualquer rede). No resto, o banco fornece I<sub>o</sub> sozinho (ΔV = I·Δt/C, slides 66–68). Com ΔV<sub>C</sub> = 50 mV para a parcela capacitiva:

$$C_{\text{mín}}=\frac{I_o\,(1-D_2)}{f_s\,\Delta V_C}=\frac{3\times(1-0,542)}{65\,000\times 0{,}05}=\mathbf{ 422 }\ \text{µF}$$

Os 70 mV restantes ficam para a RSE (ΔV ≈ RSE·ΔI, slide 50), percorrida pelo degrau I<sub>s,pk</sub>:

$$RSE_{\text{máx}}=\frac{\Delta V_o-\Delta V_C}{I_{s,pk}}=\frac{0{,}12-0{,}05}{ 12,7 }=\mathbf{ 5,5 }\ \text{mΩ}$$

Impraticável com um só eletrolítico: usa-se banco em paralelo e pós-filtro LC. Requisitos do banco:

- corrente eficaz I<sub>C,rms</sub> = 4,51 A (catálogo a 105 °C / 100 kHz)
- tensão nominal de 25 V (≥ 1,5–2·V<sub>o</sub>)
- vida: série ZLH [12], 10 000 h a 105 °C. Com I/I<sub>R</sub> = 4,51/6,8 = 0,67 e T<sub>A</sub> = 40 °C, o ponto fica abaixo da curva de 200 000 h (Aula 03, slide 39).

Com **3 × Rubycon ZLH 1000µF/25V (10x23)** (tabela 10): RSE<sub>eq</sub> = 19 mΩ / 3 = 6,3 mΩ (catálogo) e I<sub>ripple</sub> = 6,8 A ≥ 4,51 A. Ondulação no banco (RSE + capacitiva):

$$\Delta V_1=I_{s,pk}\,RSE_{eq}+\frac{I_o\,(1-D_2)}{f_s\,C}=12,74\times\frac{19}{3}\cdot 10^{-3}+\frac{3\times(1-0,542)}{65\,000\times 3000\cdot 10^{-6}}$$

$$\Delta V_1=80,7\ \text{mV}+7,0\ \text{mV}=\mathbf{ 88 }\ \text{mV}$$

Pós-filtro L2 = 3,3 µH e C13 = 470 µF (RSE 40 mΩ):

$$f_c=\frac{1}{2\pi\sqrt{L_2\,C_{13}}}=\frac{1}{2\pi\sqrt{ 3,3\cdot 10^{-6}\times 470\cdot 10^{-6}}}=\mathbf{ 4,0 }\ \text{kHz}$$

Em 65 kHz o LC ideal atenuaria 40·log(65/4,0) ≈ 48 dB. A RSE de C13 limita a A ≈ 30,5 dB. Ondulação na saída:

$$\Delta V_o=\Delta V_1\cdot 10^{-A/20}=88\times 10^{-30,5/20}=\mathbf{ 2,6 }\ \text{mV}\ \ (\text{meta } 120\ \text{mV})$$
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

![Figura 9 – Ondulação de saída no banco e após o pós-filtro [C].](assets/saida_ripple.png)

**Decisão e margem.**

- **Banco C10–C12:** definido pela corrente eficaz (4,51 A), não pela capacitância (422 µF bastariam).
- **Pós-filtro L2–C13 (montagem opcional):** reduz a ondulação de 88 mV para 2,6 mV com um capacitor pequeno. Os 88 mV do banco já atendem à meta, mas não incluem os picos de comutação: a montagem é decidida pela ondulação medida (seções 4.13 e 8).

### 4.9 Circuito de comando: UC3845, partida, auxiliar, driver e proteção de curto

**Função.** Gerar o PWM, limitar a corrente, comandar o MOSFET e proteger a fonte contra curto.

**Critério.** Datasheet do UC3845 (SLUS223 [7]; UC3845B da onsemi [8]), Aula 05 (slides 9–12 e 41) e Aula 07 (slide 23). Teoria na seção 2.3.

::: calc
Memória de cálculo 10 – oscilador, sensor de corrente, partida e driver (SLUS223 [7]; Aula 05, slides 9–12; Aula 07, slide 23)

**Oscilador.** Para f<sub>s</sub> = 65 kHz, f<sub>osc</sub> = 2·f<sub>s</sub> = 130 kHz. Com C<sub>T</sub> = 2,2 nF (C0G):

$$R_T=\frac{1{,}72}{f_{\text{osc}}\,C_T}=\frac{1{,}72}{130\,000\times 2{,}2\cdot 10^{-9}}=6,01\ \text{k}\Omega\ \Rightarrow\ \mathbf{ 6,04 }\ \text{kΩ (E96)}$$

$$f_{\text{osc}}=\frac{1{,}72}{R_T\,C_T}=\frac{1{,}72}{ 6,04\cdot 10^{3}\times 2{,}2\cdot 10^{-9}}=129,4\ \text{kHz}\qquad f_s=\frac{f_{\text{osc}}}{2}=\mathbf{ 64,7 }\ \text{kHz}$$

Desvio de 0,4 %: **as demais contas usam f<sub>s</sub> = 65 kHz** e 64,7 kHz só volta na comparação com a simulação. Tempo morto: t<sub>dead</sub> = C<sub>T</sub>·ΔV/I<sub>dis</sub> = 2,2 nF × 1,6 V/8,3 mA = 424 ns (valores típicos [8]).

**Sensor de corrente.** Limite mínimo (limiar de 0,9 V do pino CS) 25 % acima do pico de plena carga, I<sub>p</sub> = 2,12 A (em MCD, igual em qualquer rede):

$$R_s\approx\frac{0{,}9}{1{,}25\,I_p}=\frac{0{,}9}{1{,}25\times 2,12}=0,339\ \Omega\ \Rightarrow\ \mathbf{R_s=2\times 0{,}68\ \Omega\ /\ 1\ W=0,34\ \Omega}$$

$$I_{\text{lim,mín}}=\frac{0{,}9}{R_s}=\frac{0{,}9}{ 0,34 }=\mathbf{ 2,65 }\ \text{A}\quad(I_{\text{lim,mín}}/I_p=1,25)$$

Limite máximo: limiar de 1,1 V mais o sobrepasso do atraso (t<sub>d</sub> ≤ 300 ns, SLUS223) e do filtro (τ = 100 ns) com V<sub>b,máx</sub> (264 V~):

$$I_{\text{lim,máx}}=\frac{1{,}1}{R_s}+\frac{V_{b,\text{máx}}\,(t_d+\tau)}{L_p}=3,24+\frac{ 369,6\times 400\cdot 10^{-9}}{ 299,4\cdot 10^{-6}}=\mathbf{ 3,73 }\ \text{A}$$

Potência com a corrente eficaz de 90 V~ (pior caso), metade em cada resistor de 1 W:

$$P_{R_s}=I_{p,\text{rms}}^2(90\ \text{V}\!\sim)\,R_s=0,773^2\times 0,34=0,20\ \text{W}$$

O filtro do CS (R11 = 1000 Ω, C3 = 100 pF, junto ao CI) suprime o pico da entrada em condução. O SLUS223 (item 8.3) pede τ bem abaixo do menor t<sub>on</sub>. Adota-se o teto de metade do menor t<sub>on</sub> (264 V~, 10 % de carga):

$$\tau=R_{11}\,C_3=1000\times 100\cdot 10^{-12}=\mathbf{ 100 }\ \text{ns}<\frac{t_{on,\text{mín}}}{2}=\frac{ 555 }{2}\ \text{ns}$$

**Partida.** R<sub>start</sub> = 2 × 82 kΩ / 1 W = 164 kΩ (*bulk* → VCC) deve fornecer os 0,5 mA máximos de partida do UC3845**B** [8] no vale do *bulk* em 90 V~ (SLUS223, item 8.2.2.9):

$$I_{\text{start}}=\frac{V_{b,\text{mín}}-V_{CC,on}}{R_{\text{start}}}=\frac{ 104,1-8{,}4}{164\,000}=\mathbf{ 0,58 }\ \text{mA}\geq 0{,}5\ \text{mA}$$

No vale de projeto do T1 (94,6 V) são 0,526 mA e, com R<sub>start</sub> 5 % acima do nominal, 0,501 mA: a partida em 90 V~ fica no limite. Sem o sufixo B (até 1 mA) o CI não partiria. C<sub>VCC</sub> = 220 µF sustenta o CI até o auxiliar assumir, com 17 mA máximos [8] mais o *gate* (34 nC por ciclo, o dobro do Q<sub>g</sub>):

$$I_{CC,\text{máx}}=17\ \text{mA}+Q_{g,\text{ef}}\,f_s=17\ \text{mA}+34\ \text{nC}\times 65\ \text{kHz}=\mathbf{ 19,2 }\ \text{mA}$$

$$t_{\text{hold}}=\frac{C_{VCC}\,(8{,}4-7{,}6)}{I_{CC,\text{máx}}}=\frac{220\cdot 10^{-6}\times 0{,}8}{ 19,2\cdot 10^{-3}}=\mathbf{ 9,2 }\ \text{ms}$$

O auxiliar assume em menos de 6 ms [S].

**Auxiliar.** Com V<sub>F</sub> = 0,7 V no diodo de saída e 0,9 V no UF4004 (D4), a tensão fica abaixo dos 30 V do zener interno do CI:

$$V_{aux}=\frac{N_{aux}}{N_s}\,(V_o+V_F)=\frac{ 7 }{ 5 }\times 12{,}7=17,8\ \text{V}\qquad V_{CC,aux}=V_{aux}-V_{D4}=17,8-0{,}9=\mathbf{ 16,9 }\ \text{V}$$

**R13 = 47 Ω** em série com o auxiliar equilibra o *hiccup* e o VCC em carga leve (seção 2.3, tabela 11).

**Driver.** Saída *totem-pole* de ±1 A do CI, **R<sub>g</sub> = 10 Ω**, 1N4148 em antiparalelo e 10 kΩ entre *gate* e *source* (Aula 05, slides 10–12).

**Rampa.** Desnecessária em MCD com D &lt; 0,5 (SLUS223, item 7.3.9; m<sub>2</sub> = R<sub>s</sub>·V<sub>r</sub>/L<sub>p</sub> = 0,34 × 76,2/299,4 µH = 86,5 mV/µs). A placa reserva um resistor de ≈ 5,1 kΩ.
:::

**VCC em carga leve.** VCC ≈ V<sub>aux</sub> − V<sub>D4</sub> − I<sub>CC</sub>·R13/D<sub>2</sub> (seção 2.3). Critério: VCC ≥ 7,6 + 1 = 8,6 V com I<sub>CC,máx</sub>. Em 5 % de carga, 16,9 − 19,2 mA × 47 Ω/0,121 = 9,4 V: atende. A simulação dá mais folga, pois o pico de dispersão também carrega C<sub>VCC</sub>.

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
Memória de cálculo 11 – proteção de curto-circuito por hiccup (SLUS223 [7]; simulação na seção 5.5)

Em curto o auxiliar cai a ≈ 1 V e não alimenta o CI (seção 2.3). No pico do *bulk* em 220 V~, com VCC ≈ 8 V (meio da janela de 7,6 a 8,4 V), R<sub>start</sub> fornece:

$$I_{\text{start}}=\frac{V_{b}(220\ \text{V}\!\sim)-8}{R_{\text{start}}}=\frac{ 307,5-8}{164\,000}=1,83\ \text{mA}$$

Com I<sub>CC</sub> típico = 12 mA [8] + 34 nC × 65 kHz = 14,2 mA, C<sub>VCC</sub> descarrega de V<sub>CC,aux</sub> até 7,6 V:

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

![Figura 10 – Curto-circuito em 220 V~ [S]: aplicação, desligamento por UVLO, recarga e religamento após a remoção (tempos calculados na tabela 13).](assets/curto_220V_janelas.png)

<div class="note"><b>Ponto de atenção: corrente em degraus na aplicação do curto.</b> O MOSFET conduz pelo menos ≈ 400 ns (atraso de até 300 ns mais τ = 100 ns), e a corrente sobe V<sub>bulk</sub>·t<sub>on,mín</sub>/L<sub>p</sub> ≈ 0,40 A em 220 V~, que o bloqueio não retira: ela cresce em degraus (<i>staircase</i>, seção 2.3) sem que o limite ciclo a ciclo atue. Na simulação (220 V~) o transitório dura alguns milissegundos e chega a 8,21 A com 570 V no dreno (seção 5.5). O modelo do transformador é linear: <b>no real, acima de ≈ 4,8 A o núcleo satura</b> e a corrente pode subir mais depressa. Na bancada (seção 7):
<ol>
<li>Medir a corrente de dreno (sonda ou R<sub>sense</sub>, TP3) na aplicação do curto, primeiro com tensão reduzida e duração curta.</li>
<li>Comparar o pico com a I<sub>DM</sub> e a área de operação segura do STF13N65M2 (Aula 03, slide 18).</li>
<li>Se a margem for pequena, reduzir C<sub>VCC</sub> ou aumentar R13, respeitando a tabela 11.</li>
</ol></div>

![Figura 11 – Aplicação do curto em 264 V~ [S]: dreno, corrente do primário e tensão do banco de saída, sem e com 1 Ω em paralelo com L2 (alternativa não adotada, seção 5.9).](assets/fig_curto_264V_amort.png)

**Decisão e margem.**

- **U1:** UC3845BN em DIP-8 com soquete. O sufixo B é exigido pela partida em 90 V~ (0,58 mA ≥ 0,5 mA).
- **R<sub>s</sub> = 0,34 Ω:** limite de corrente entre 2,65 e 3,73 A, com I<sub>lim,mín</sub>/I<sub>p</sub> = 1,25.
- **C<sub>VCC</sub> = 220 µF e R13 = 47 Ω:** compromisso entre partida, VCC em carga leve (tabela 11) e *hiccup* (tabela 13).
- **Capacitores do comando:** tecnologia na tabela 17.

### 4.10 Realimentação e compensação

**Função.** Manter V<sub>o</sub> = 12 V com isolação entre primário e secundário.

**Critério.** Margem de fase ≥ 45° e de ganho ≥ 6 dB em toda a faixa de carga e de CTR do optoacoplador (TND381 [15]). Circuito TL431 + opto e divisor da Aula 07 (slides 13 e 23), diagrama de blocos da Aula 05 (slide 44). Teoria na seção 2.3.

::: calc
Memória de cálculo 12 – divisor, planta e compensador (TND381 [15]; Aula 07, slides 13 e 23)

**Divisor.** Com resistores de 1 %:

$$V_o=2{,}495\left(1+\frac{R_a}{R_b}\right)=2{,}495\times\left(1+\frac{ 9,53 }{ 2,49 }\right)=\mathbf{ 12,04 }\ \text{V}$$

**Corrente do LED do opto.** Para levar o COMP a ≈ 1,4 V (razão cíclica zero), o fototransistor absorve a corrente de R<sub>pu</sub> = R14 mais I<sub>AE</sub> = 1,0 mA do amplificador de erro (típico; o datasheet [8] dá 0,5 mA mín. e nenhum máximo). Pior caso: CTR mínimo efetivo do **LTV-817M rank A** (CTR 0,8–1,6 [12]), com 0,83 de CTR relativo a I<sub>F</sub> = 2 mA (curva do datasheet) e 0,8 para envelhecimento e temperatura:

$$CTR_{\text{mín}}=CTR_{\text{mín,rank A}}\times CTR_{\text{rel}}(2\ \text{mA})\times k_{\text{env}}=0{,}8\times 0{,}83\times 0{,}8=0,531$$

$$I_{LED,\text{nec}}=\frac{(V_{REF}-V_{COMP})/R_{pu}+I_{AE}}{CTR_{\text{mín}}}=\frac{(5-1{,}4)/(1,5\cdot 10^{3})+1{,}0\cdot 10^{-3}}{ 0,531 }=6,40\ \text{mA}$$

R19 = R<sub>LED</sub> fornece, descontado o desvio por R<sub>bias</sub> = R20 (em paralelo com o LED), com V<sub>KA,mín</sub> = 2,495 V e V<sub>F</sub> = 1,2 V:

$$I_{LED,\text{disp}}=\frac{V_o-V_{KA,\text{mín}}-V_F}{R_{LED}}-\frac{V_F}{R_{bias}}=\frac{ 12,04-2{,}495-1{,}2}{ 866 }-\frac{1{,}2}{ 1\cdot 10^{3}}=\mathbf{ 8,44 }\ \text{mA}$$

$$\text{folga}=\frac{I_{LED,\text{disp}}}{I_{LED,\text{nec}}}=\frac{ 8,44 }{ 6,40 }=\mathbf{ 1,32 }$$

Com R14 = 4,7 kΩ, R19 = 2,74 kΩ e C8 = 1 nF a folga seria 0,56 (1,85 contra 3,32 mA): com CTR mínimo a saída perderia a regulação em carga leve (12,61 V em 264 V~ com 5 % de carga, contra 12,05 V com os valores adotados [S]). A malha é quase a mesma:

- ganho do opto CTR·R<sub>pu</sub>/R<sub>LED</sub>: 1,5/0,866 = 1,732, contra 4,7/2,74 = 1,715
- polo R<sub>pu</sub>·C<sub>p</sub>: 32,2 kHz, contra 33,9 kHz.

**Polarização do TL431.** I<sub>KA</sub> ≥ V<sub>F,mín</sub>/R<sub>bias</sub> = 1,0 V/1 kΩ = 1,0 mA, acima do mínimo de 0,6 mA (datasheet SLVS543 [7]).

**Polo no COMP.** R<sub>pu</sub> = 1,5 kΩ ao VREF e C<sub>p</sub> = C8 = 3,3 nF:

$$f_{p,\text{opto}}=\frac{1}{2\pi R_{pu}C_p}=\frac{1}{2\pi\times 1,5\cdot 10^{3}\times 3,3\cdot 10^{-9}}=32,2\ \text{kHz}$$

**Planta e compensador.** O modelo usa CTR = 1,0 e verifica de 0,5 a 1,6. A planta (controle → saída, modo corrente em MCD) tem:

- polo dominante da carga com o banco de saída
- zero da RSE do banco
- ressonância do pós-filtro L2–C13 em 4,0 kHz
- polo do fototransistor (≈ 10 kHz, estimado, a medir) e polo R<sub>pu</sub>·C<sub>p</sub>.

O tipo 2 põe o zero sobre o polo da planta (f<sub>c</sub> alvo de 0,8 kHz) e dá R<sub>z</sub> = 20,94 kΩ. Adota-se **R18 = 21,5 kΩ (E96)** em vez de 21,0 kΩ: menos de 0,2 dB de diferença, e as margens usam 21,5 kΩ. Com **C<sub>z</sub> = 270 nF**:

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

![Figura 12 – Bode da planta com pós-filtro, do compensador e da malha aberta [C].](assets/compensador_bode.png)

![Figura 13 – Degraus de carga 50 → 100 → 50 % em 90 V~ [S]: desvio ≤ 108 mV e retorno a ±0,5 % em ≤ 3,9 ms, sem oscilação.](assets/degrau_90V_rede.png)

</div>

**Decisão e margem.**

- **Compensador tipo 2 (R18, C<sub>z</sub>):** o cruzamento baixo (0,25 a 1,39 kHz) fica longe da ressonância do pós-filtro e dos polos do opto e mantém a margem de fase no pior CTR (85°, tabela 14).
- **Limite do modelo:** os degraus simulados (figura 13) mostram que não há oscilação, mas não medem a margem.
- **C<sub>z</sub> (poliéster) e C8 (C0G):** valores estáveis (tabela 17).

### 4.11 Dissipadores e orçamento de perdas

**Função.** Manter as junções abaixo do limite térmico e totalizar as perdas.

**Critério** (Aula 02, slides 59–62 e 71; seção 2.6). T<sub>j</sub> ≤ 0,8·T<sub>j,máx</sub> com T<sub>a</sub> = 40 °C. Se T<sub>j</sub> sem dissipador fica abaixo do limite, ele é dispensável. Senão, R<sub>θSA</sub> ≤ (0,8·T<sub>j,máx</sub> − T<sub>a</sub>)/P − R<sub>θJC</sub> − R<sub>θCS</sub>.

::: calc
Memória de cálculo 13 – dissipadores (Aula 02, slides 59–62 e 71)

Perda de plena carga no pior ponto de rede de cada semicondutor, indicado no título.

**Q1 – 264 V~** (1,14 W, a comutação domina; em 90 V~ são 0,98 W, seção 4.5). TO-220FP isolado, R<sub>θJC</sub> = 5,00 °C/W, parafuso M3 e pasta, sem mica: R<sub>θCS</sub> = 1,0 °C/W (a confirmar na fixação, abaixo). Com o **Fischer FK 224 SA 220 1** (18 °C/W, catálogo [12]):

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

**Decisão e margem** (margens na tabela 15).

- **Q1 e D1:** **Fischer FK 224 SA 220**, chapa de alumínio em U, 25 × 25,4 × 8,3 mm, 18 K/W (catálogo Fischer, pág. C 11, sem condição de ensaio), soldado à placa pelas patas e montado em pé, posição em que vale o R<sub>θSA</sub> de catálogo (Aula 02, slide 37).
- **Fixação (apêndice A):** o FK 224 é *clip-on* (lingueta de mola, sem furo M3), em duas variantes (“220 1” e “220 2”). Confere-se na peça se a lingueta prende o TO-220FP (mais grosso que o TO-220) e onde ficam as patas. Senão, parafuso M3, porca e pasta pelo furo do encapsulamento, furando a chapa.
- **Sem dissipador:** os resistores do grampo (até 3,0 W cada em sobrecarga), R15 e o NTC dissipam no próprio corpo, longe dos eletrolíticos (Aula 08, slide 16).

Na tabela 16, a perda do MOSFET é calculada em cada tensão de rede (seção 4.5) e a coluna R15 é a perda do amortecedor de D1 (C·V<sub>D,rev</sub>²·f<sub>s</sub>, seção 4.7).

**Tabela 16 – Orçamento de perdas em plena carga (W) e rendimento estimado [C].**

| V<sub>ac</sub> | MOSFET | diodo | ponte | trafo | grampo | R15 | R<sub>sense</sub> | partida | cap. saída | NTC | L<sub>LC</sub> | UC3845 | total | η (%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 90 | 0,98 | 2,08 | 0,67 | 0,81 | 2,02 | 0,15 | 0,20 | 0,09 | 0,13 | 0,80 | 0,09 | 0,22 | 8,25 | 81,4 |
| 127 | 0,90 | 2,08 | 0,45 | 0,77 | 2,02 | 0,24 | 0,13 | 0,19 | 0,13 | 0,49 | 0,09 | 0,22 | 7,72 | 82,3 |
| 220 | 1,03 | 2,08 | 0,24 | 0,74 | 2,02 | 0,57 | 0,07 | 0,58 | 0,13 | 0,23 | 0,09 | 0,22 | 8,01 | 81,8 |
| 264 | 1,14 | 2,08 | 0,20 | 0,73 | 2,02 | 0,77 | 0,06 | 0,83 | 0,13 | 0,18 | 0,09 | 0,22 | 8,47 | 81,0 |

![Figura 14 – Distribuição de perdas em plena carga: o diodo de saída e o grampo dominam [C].](assets/perdas_semicondutores.png)

### 4.12 Resumo da escolha de capacitores e diodos

As tabelas 17 e 18 atendem ao item "escolha dos capacitores e dos diodos" do enunciado, pelos critérios da seção 2.7 (Aula 03, slides 46 e 49). Os cerâmicos têm passo de 5 mm (PTH manual).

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
| C5 | 220 µF / 35 V | eletrolítico | VCC do UC3845 | energia para a partida e para o tempo do *hiccup* |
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

A tabela 19 avalia o que pode sair ou ser simplificado. Nada que o cálculo ou a simulação mostrem necessário é retirado. O que depende de medição é decidido com os resultados experimentais (seção 7).

**Tabela 19 – Avaliação de simplificações.**

| Item | Avaliação | Decisão |
|---|---|---|
| Pós-filtro L2 + C13 | Sem ele a ondulação estimada no banco é 88 mV, abaixo dos 120 mV, mas sem os picos de comutação (dispersão e recuperação): a margem é pequena (seção 4.8). | **Mantido na placa como montagem opcional.** Mede-se a ondulação com e sem ele (sem ele, L2 vira *jumper* de fio e C13 não é montado). Na configuração escolhida repetem-se os degraus de carga (a ressonância do LC entra na malha) e o ensaio de curto. |
| Banco C10–C12 (3 × 1000 µF) | Corrente eficaz de 4,51 A (seção 4.8). Três capacitores suportam 3 × 2,25 = 6,75 A (catálogo, 105 °C). Com dois, 4,5 A, a folga seria nula. | **Mantidos os três.** |
| C5 = 220 µF (VCC) | A partida leva 7,3 s em 90 V~ no pior caso (I<sub>start</sub> máximo do CI). Com 100 µF ficaria 220/100 = 2,2 vezes mais rápida, mas t<sub>hold</sub> cairia de 9,2 ms para ≈ 4 ms, menos que os ≈ 6 ms que o auxiliar leva para assumir, e os tempos do *hiccup* mudariam na mesma proporção. | **Mantido 220 µF.** 100 µF fica como candidato para simulação e bancada (VCC mínimo na partida a 90 V~ e *hiccup*). |
| Pares R9/R10, R5/R6, R1/R2, R3/R4 | R9/R10 (2 × 0,68 Ω / 1 W): R<sub>s</sub> = 0,34 Ω com valores comerciais e potência dividida.<br>R5/R6 (2 × 18 kΩ / 3 W): até 6,0 W no limite de corrente, 3,0 W em cada.<br>R1/R2 (2 × 470 kΩ) e R3/R4 (2 × 82 kΩ): o pico de 264·√2 = 373 V passa da tensão de trabalho de um resistor de ¼ W (≈ 250 V), e a partida dissipa até 0,83 W em 264 V~. | **Mantidos os pares.** |
| Fusível | Um fusível de 250 V ficaria abaixo dos 264 V~ (seção 4.1). | **Littelfuse 383 (TR5, T 2 A, 300 V~)** soldado nas ilhas. Com o soquete 560 (250 V), a entrada fica limitada a 250 V~. |
| Demais blocos | Controle, proteções (NTC, varistor, *hiccup*), filtro de EMI, D1 de 150 V e dissipadores são exigidos pelo enunciado ou pelas margens das seções 4.1 a 4.11. | **Mantidos.** |

### 4.14 Verificação dos componentes por bloco

Cada componente é conferido contra datasheets, notas de aplicação (SLUS223 [7], AN-4147, AN-4137 e TND381 [15], Todd/Unitrode [16]) e normas (IEC 62368-1 [11], IPC-2221B [10]). O detalhe está no apêndice A.

**Tabela 19a – Resultado da verificação por bloco [C].**

| Bloco | Situação | Ação |
|---|---|---|
| 1. Entrada e proteções | J1, RT1 e RV1 atendem<br>F1 com ressalva | F1 = Littelfuse 383 (300 V) · soquete 560 só até 250 V~<br>RT1 = SL10 10003 (17 J, passo 7,8 mm): o SL10 10002 (10 J) só atende até ≈ 235 V~ |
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
| 12. Realimentação | atendem com os valores adotados | R14 = 1,5 kΩ, R19 = 866 Ω e C8 = 3,3 nF: com 4,7 kΩ, 2,74 kΩ e 1 nF a folga do LED é insuficiente (seção 4.10) |

As ressalvas dependem da peça comprada (FK 224, carretel do T1) ou da tensão do ensaio (soquete do fusível).

## 5. Simulação

A simulação confere o cálculo da seção 4 com modelos mais completos (Aula 03 [1], slide 7). As figuras 15 a 25 são comparadas, na seção 7, com o osciloscópio nos mesmos pontos de teste (TP1 a TP11).

### 5.1 Modelos e configuração

O LTspice [14] simula o circuito com os valores do cálculo, em dois conjuntos:

- **Lote principal** (34 casos, tabela 20): modelos ajustados aos datasheets. Dele vêm as tabelas das seções 5.3 a 5.6.
- **Modelos dos fabricantes** (5 casos): esquemático da figura 15, com os componentes, as redes e os pontos de teste da placa. Dele vêm as figuras 16 a 25.

| Componente | Lote principal | Modelos dos fabricantes | Limite do modelo |
|---|---|---|---|
| U1 (UC3845) | comportamental (SLUS223 [7]): oscilador 1,72/(R<sub>T</sub>C<sub>T</sub>), *latch* com D ≤ 50 %, comparador de 1 V com ganho (V<sub>COMP</sub> − 1,4)/3 e atraso de 150 ns, UVLO 8,4/7,6 V, I<sub>start</sub> de 0,5 mA (máximo), I<sub>CC</sub> de 11 mA (17 mA [8] nos casos de verificação), zener de 34 V | o mesmo | o modelo da TI (UCC28C45 [7], equivalente do UC3845) trava o passo de tempo no circuito completo; sozinho, dá UVLO, frequência e D<sub>máx</sub> iguais. Sem dente de serra no pino 4: frequência medida no *gate* |
| Q1 (STF13N65M2) | VDMOS do STP13N65M2 [8] (mesmo *die*): C<sub>iss</sub>, R<sub>g</sub> e V<sub>th</sub> do datasheet, R<sub>DS(on)</sub> a T<sub>j</sub> ≈ 72 °C, acima dos 67 °C da tabela 15 (conservador) | o mesmo | o modelo da ST [8] diverge na oscilação do dreno em MCD |
| D1 · D2, D4 e BR1 | V<sub>F</sub>, C<sub>j</sub> e t<sub>rr</sub> de catálogo | ST [8] · Vishay [12] | — |
| U2 (TL431) · U3 (opto) · D3 (1N4148) | comportamental · comportamental · catálogo | TI [7] · LTspice [14] · LTspice [14] | — |
| T1 | linear (seção 2.4): L<sub>p</sub> = 299,4 µH, N<sub>p</sub>:N<sub>s</sub>:N<sub>aux</sub> = 30:5:7, L<sub>lk</sub> = 2 % | o mesmo | não satura · sem perdas no núcleo |

Q1 e U1 não têm verificação independente.

<div class="rot">

![Figura 15 – Esquemático LTspice da fonte com os mesmos componentes e redes da placa (KiCad), organizado nos blocos da placa e com os pontos de teste TP1 a TP11 [S] (girado 90° para caber na página).](assets/lt_00_esquema_220V_rot.png)

</div>

### 5.2 Casos simulados

A tabela 20 dá o objetivo e a janela de medição de cada caso. Na partida a frio, a pré-carga leva o VCC até o UVLO com o I<sub>start</sub> máximo, e a tensão de *bulk* e a fase da rede desse instante passam para o modelo de comutação.

**Tabela 20 – Casos simulados e o que cada um verifica.**

| Grupo | Casos | O que verifica | Janela de medição |
|---|---|---|---|
| Regime permanente | 90/127/220/264 V~ × 10/50/100 % (12) | regulação, ondulação, esforços, perdas e rendimento | 2 últimos de 6 ciclos de rede |
| Carga leve | 5 % em 90 e 264 V~ (2) | VCC acima do UVLO com R13 = 47 Ω | 2 últimos de 6 ciclos de rede |
| Partida a frio | 90 e 264 V~ (2) | tempo de partida, VCC mínimo, sobretensão, I<sub>p</sub> e V<sub>ds</sub> | pré-carga até o UVLO + 100 ms |
| Degraus de carga | 50 ↔ 100 % em 90 e 264 V~ · CTR = 0,5 em 90 V~ (3) | desvio, tempo de retorno, ausência de oscilação | 70–120 ms (degraus em 80 e 100 ms) |
| Curto-circuito | 220 V~, de 60 a 380 ms (1) | aplicação, curto sustentado (*hiccup*) e recuperação | janelas separadas |
| Tolerâncias | C1 = 120 µF em 90 V~ · sem grampo em 264 V~ · L<sub>lk</sub> = 3 % em 264 V~ (3) | vale do *bulk* · V<sub>ds</sub> sem grampo · sensibilidade à dispersão | regime |
| Pré-carga | 90 e 264 V~ (2) | tempo até o UVLO com I<sub>start</sub> máximo | até VCC = 8,4 V |
| Verificação de componentes | curto em 264 V~: curto de 10 mΩ, de 50 mΩ, com R21 = 1 Ω ∥ L2 e com Schottky reverso no banco (4) · 264 V~ / 100 % e degraus com R21 (2) · 5 % de carga em 90 e 264 V~ e partida em 264 V~ com I<sub>CC</sub> = 17 mA (3) | tensão no dreno na aplicação do curto · alternativas de amortecimento · VCC com o consumo máximo do CI | como nos grupos correspondentes |
| Modelos dos fabricantes | 90/220/264 V~ × 100 %, 264 V~ × 5 %, partida em 90 V~ (5) | confirmação independente dos diodos, do TL431 e do opto · formas de onda nos pontos de teste | 1 ciclo de rede após 5 ms de acomodação (partida: 25 ms a partir do UVLO) |

### 5.3 Regime permanente

As tabelas 21 e 22 comparam o cálculo (tabelas 6 e 16) com o lote principal. A ondulação aparece como de comutação (20 períodos) e como excursão total em ciclos da rede.

**Tabela 21 – Cálculo [C] × simulação [S] em regime permanente.**

{{regime}}

**Tabela 22 – Perdas e rendimento em plena carga [C] × [S].**

{{perdas}}

As figuras 16 a 24 são capturas com os modelos dos fabricantes, com os valores simulados e os de cálculo na faixa inferior (demais capturas na seção 5.10).

**Primário** (figuras 16 e 17, plena carga). A corrente sobe em rampa até ≈ 2,05 A em 220 V~ (cálculo: I<sub>p</sub> = 2,12 A, igual em qualquer rede na MCD). O dreno fica em V<sub>bulk</sub> + V<sub>r</sub>, com o pico da dispersão cortado pelo grampo, e oscila após a desmagnetização (MCD). Em 264 V~ chega a 478 V (74 % de 650 V), contra 483 V no lote principal e 507 V no cálculo (grampo em 1,8·V<sub>r</sub>).

<div class="wide">

![Figura 16 – Captura do LTspice, 220 V~ e 3 A: tensão de dreno (TP2), tensão do grampo e corrente do primário, com os valores medidos e os de cálculo [S].](assets/cap_C05_Q1_dreno_220V.png)

</div>

<div class="wide">

![Figura 17 – Captura do LTspice, 264 V~ e 3 A: os mesmos sinais; dreno máximo de 478 V [S].](assets/cap_C04_Q1_dreno_264V.png)

</div>

**Comando e diodo de saída** (figuras 18 e 19, plena carga). O pico de borda em SW (TP3) chega atenuado em CS (TP8) pelo filtro R11/C3 e não encerra o pulso antes da hora. A corrente de D1 zera antes do novo ciclo (MCD). A tensão reversa em D1 chega a 75 V em 220 V~ e a 87 V em 264 V~, com a oscilação amortecida por R15/C9.

<div class="wide">

![Figura 18 – Captura do LTspice, entrada em condução em 220 V~: saída do U1 e gate (TP4); tensão no R<sub>sense</sub> antes (SW, TP3) e depois (CS, TP8) do filtro; dreno [S].](assets/cap_C08_gate_entrada_conducao_220V.png)

</div>

<div class="wide">

![Figura 19 – Captura do LTspice, 220 V~: corrente e tensão no diodo de saída D1 (modelo ST): MCD e tensão reversa de 75 V (V<sub>RRM</sub> = 150 V) [S].](assets/cap_C10b_D1_secundario_220V.png)

</div>

**Saída e entrada** (figuras 20 e 21, plena carga). Em 220 V~, V<sub>o</sub> = 12,049 V com 3,2 mV de ondulação de comutação. Em 90 V~ / 50 Hz, C1 tem vale de 103,4 V e ondulação de 20,5 V (seção 4.3: 104,1 V e 19,9 V).

<div class="wide">

![Figura 20 – Captura do LTspice, 220 V~: ondulação sobre C10–C12, na saída (TP10–TP11) e corrente nos capacitores [S].](assets/cap_C11_saida_ondulacao_220V.png)

</div>

<div class="wide">

![Figura 21 – Captura do LTspice: tensão em C1 (TP1) e corrente da rede em 90 V~ / 50 Hz, plena carga [S].](assets/cap_C01_entrada_90V.png)

</div>

**Análise.** A tensão de saída fica entre 12,067 e 12,079 V em toda a faixa (regulação de linha e carga < 0,1 %). Em 90 V~ com plena carga, a corrente de pico do primário difere -3,4 % da teoria (limiar efetivo do comparador e atraso do filtro), I<sub>s,pk</sub> +9,4 %, I<sub>s,rms</sub> -10,0 % (a teoria integra o triângulo ideal no vale de V<sub>bulk</sub>) e V<sub>ds</sub> -4,7 % em 264 V~ com plena carga (grampo real abaixo de 1,8·V<sub>r</sub>).

Fora de ±10 % ficam I<sub>s,rms</sub> em quase todos os pontos, I<sub>s,pk</sub> com 10 % de carga e V<sub>ds</sub> com 10 e 50 % de carga (tabela 27), todos para menos (a favor da segurança), pelas hipóteses do cálculo. Com pouca carga há menos energia de dispersão e o grampo fica ainda mais baixo.

O rendimento simulado em 220 V~ com plena carga é 84,6 % (cálculo 81,8 %, meta 85 %, ressalva 6 da seção 5.9). As maiores perdas são as de D1 (1,97 W) e do grampo (1,35 W), como na seção 4.11.

**Carga leve e VCC** (tabela 11 e figura 22). Com 5 % de carga, pior caso, o VCC mínimo é 12,2 V em 90 V~ e 12,5 V em 264 V~: folga ≥ 1 V sobre o UVLO de 7,6 V (tabela 27). Em 264 V~ os pulsos são curtos, o COMP fica em ≈ 1,65 V e o VCC médio em 12,5 V.

<div class="wide">

![Figura 22 – Captura do LTspice, 5 % de carga em 264 V~: pulsos curtos, COMP e VCC mantido pelo auxiliar [S].](assets/cap_C15_carga_leve_264V.png)

</div>

### 5.4 Transitórios: partida e degraus de carga

A tabela 23 reúne a partida a frio com plena carga e os degraus de carga do lote principal. As figuras 23 e 24 usam os modelos dos fabricantes.

**Tabela 23 – Transitórios [S].**

{{transitorios}}

<div class="wide">

![Figura 23 – Captura do LTspice: partida em 90 V~, plena carga, a partir do UVLO: saída, VCC, COMP e corrente do primário [S].](assets/cap_C16_partida_90V.png)

</div>

<div class="wide">

![Figura 24 – Captura do LTspice: malha de realimentação em 220 V~: COMP (TP7), REF do TL431 e catodo do TL431 / anodo do LED, contra SGND [S].](assets/cap_C13_malha_tensao_220V.png)

</div>

- **Partida em 264 V~:** o dreno chega a 517 V, abaixo do critério de transitório (552 V, 85 % de 650 V) e do cálculo com o grampo a 3 % (523 V), sem sobretensão na saída.
- **Partida em 90 V~** (figura 23, a partir do UVLO): V<sub>o</sub> chega a 11,4 V em 8,1 ms (8,7 ms no lote principal) e sobe no ritmo do integrador (R18·C14 = 21,5 kΩ × 270 nF ≈ 5,8 ms) até 11,96 V no fim da janela de 25 ms, sem sobretensão. O VCC desce só até 8,35 V antes de o auxiliar assumir. O COMP satura e o pico de corrente fica no limite do CI: 3,07 A, na faixa de 2,65 a 3,73 A.
- **Degraus de 50 ↔ 100 %:** desvio de até 108 mV em 90 e 264 V~ e de até 196 mV em 90 V~ com CTR = 0,5, sem oscilação (tempos de retorno na figura 13).
- **Malha em regime** (figura 24, 220 V~, plena carga): REF do TL431 em 2,5 V e COMP em ≈ 3,22 V.

### 5.5 Curto-circuito na saída

O curto vai de 60 a 380 ms, em 220 V~ com plena carga (lote principal). A tabela 24 traz os valores por janela e a figura 10 (seção 4.9), o transitório.

**Tabela 24 – Curto-circuito em 220 V~ por janelas [S].**

{{curto}}

O critério de falha (585 V) é atendido e o *hiccup* atua:

- **Aplicação** (2 ms): a corrente do primário sobe em degraus de 2,10 A (regime) até 8,21 A (seção 4.9), com V<sub>ds</sub> máximo de 570 V. No modelo linear esse pico equivale a 0,67 T, acima de B<sub>sat</sub> = 0,39 T: o núcleo real saturaria.
- **Curto sustentado:** o limite ciclo a ciclo segura a corrente em 3,49 A (0,29 T), D1 conduz 15,7 A eficazes e o CI **desliga por UVLO** 230 ms após o início do curto e fica desligado 127 ms (cálculo, tabela 13: 165 ms e 133 ms). A recarga coincide porque depende só de R<sub>start</sub>. O UVLO demora mais porque o CI do modelo consome menos (11 mA mais o *gate*, que cai quando o comando pula ciclos) que o do cálculo (≈ 14,2 mA).
- **Recuperação:** removido o curto em 380 ms, o CI religa em 417 ms e a saída volta a 11,4 V 45,8 ms após a remoção, sem sobretensão.

Em 264 V~ o curto ideal passa do critério de falha (seção 5.9, ressalva 1).

### 5.6 Tolerâncias e casos sem proteção

Três casos com plena carga (tabela 23):

- **C1 = 120 µF (−20 %)**, 90 V~: vale do *bulk* em 99,5 V, saída regulada.
- **L<sub>lk</sub> = 3 %**, 264 V~: dreno em 498 V (cálculo 523 V), abaixo do critério de regime (520 V, 80 % de 650 V).
- **Sem o grampo RCD**, 264 V~: dreno em 856 V (figura 8), acima da classe do MOSFET. O *snubber* exigido no enunciado [2] é necessário.

### 5.7 Teoria × simulação × modelos dos fabricantes

A tabela 25 compara cálculo, lote principal e modelos dos fabricantes em 220 V~ com plena carga. A tabela 26 resume os demais casos. A coluna "Diferença" é a dos modelos dos fabricantes em relação aos ajustados.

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

**Análise.** Os modelos dos fabricantes confirmam o lote principal: tensões, correntes eficazes, perdas e rendimento ficam a poucos por cento, a saída regula em ≈ 12,05 V e a comutação fica em 64,7 kHz, sempre em MCD. As diferenças vêm dos diodos e do TL431:

- **D1 (ST):** C<sub>j</sub> maior cria um pico curto no início da condução (I<sub>s</sub> de pico maior), sem mudar a corrente eficaz e a perda.
- **D2 (UF4007, Vishay):** a recuperação reversa baixa alguns volts o pico do dreno e a perda no grampo.
- **U2 (TL431, TI):** regula mais perto da teoria.

Os picos de corrente são os que mais diferem. Em 90 V~ com plena carga, I<sub>p</sub> de pico é 2,34 A com os modelos dos fabricantes e 2,05 A no lote principal, abaixo do limite mínimo do CI (2,65 A). Nenhuma decisão de projeto muda.

### 5.8 Verificação dos critérios de projeto

A tabela 27 confronta cada critério da seção 1.2 com o resultado. Não atendem plenamente os desvios entre cálculo e simulação (seção 5.3), o curto em 264 V~ e o rendimento (seção 5.9, ressalvas 1 e 6).

**Tabela 27 – Verificação dos critérios de projeto.**

{{criterios}}

### 5.9 Verificação de componentes pela simulação

As grandezas simuladas no lote principal (tensão de pico, correntes de pico, média e eficaz, potência e T<sub>j</sub>) são confrontadas com o datasheet de cada componente, com A<sub>e</sub> e A<sub>mín</sub> do transformador final. Critérios de margem:

- tensão ≤ 80 % da nominal em regime (520 V no MOSFET), ≤ 85 % em transitórios, como a partida (552 V), e ≤ 90 % em falha (585 V): critério do projeto, pois a Aula 03, slide 6, pede a pré-escolha pela tensão de bloqueio sem fixar a margem;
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

**Conclusões.** Em regime, de 90 a 264 V~ e de 5 a 100 % de carga, todos os componentes ficam dentro do datasheet com folga (tabela 28). Na partida em 264 V~ com plena carga e I<sub>CC</sub> = 17 mA (máximo do UC3845), o VCC desce até 8,28 V (8,32 V com 11 mA), acima do UVLO.

**Ressalvas.** Os itens 1, 2 e 5 dependem de ensaio. O protótipo usa Q1 de 600 V e não é ensaiado em 264 V~ nem em curto (seção 7.2). Os itens 3 e 4 estão resolvidos e o 6 é aceito.

1. **Curto-circuito em 264 V~.** Com o curto ideal de 10 mΩ, a corrente sobe em degraus até 8,64 A e o dreno chega a <b>644 V (99 % de 650 V)</b>, acima do critério de falha (585 V): o banco C10–C12 descarrega pelo L2, fica negativo (-2,47 V) e o núcleo não se desmagnetiza.
   - *Alternativas:* 1 Ω em paralelo com L2 **não resolve** (633 V, banco em -2,33 V, figura 11), pois a impedância característica do laço, √(L2/C) = √(3,3 µH / 3000 µF) ≈ 33 mΩ, é muito menor que 1 Ω. Um Schottky reverso sobre o banco (anodo em SGND) limita o dreno a 578 V e fica como alternativa. Com um curto de 50 mΩ, mais próximo da chave e dos fios da bancada, não há escada: 508 V e 3,31 A.
   - *Medição:* nenhuma nesta montagem. A ressalva fica verificada só por simulação (seção 7.2).
   - *Critério de aceite* (com o Q1 de 650 V): curto ensaiado primeiro em 127 e 220 V~. O ensaio em 264 V~ só é liberado se o dreno medido na aplicação do curto em 220 V~ ficar ≤ 520 V.
2. **Saturação do T1 no limite de corrente.** Na A<sub>mín</sub> estimada do E-30/15/14 (98 mm²), B chega a 0,38 T no limite máximo de corrente (3,73 A), pouco abaixo dos 0,39 T adotados a 100 °C (figura 6).
   - *Medição:* a rampa de corrente em TP3 é medida só até a plena carga (tabela 35, seção 7.3). O ensaio a quente com rampa até ≥ 3,8 A não faz parte desta montagem.
   - *Critério de aceite:* rampa sem curvar antes de 3,7 A; senão, R9/R10 passam de 0,68 Ω para 0,75 Ω e o limite de corrente baixa.
3. **NTC de partida.** Resolvida na seção 4.1 com o SL10 10003 (17 J) [12]. Religado ainda quente, ele limita menos a corrente de energização.
4. **Optoacoplador.** Resolvida na seção 4.10: saída em ≈ 12,05 V em 264 V~ com 5 % de carga (tabela 26), com o rank A (80–160 %) exigido.
5. **Carga leve.**
   - *Pico de borda no CS (264 V~):* após o filtro, o pico (0,097 V) fica abaixo do nível de corte com 10 % de carga (0,129 V), mas acima com 5 % (0,083 V). *Medição:* tela de carga leve em 220 V~ (tabela 37, seção 7.4). Em 264 V~ fica verificada só por simulação nesta montagem. *Critério de aceite:* pulsos íntegros; senão, C3 passa de 100 pF para 220 pF.
   - *VCC com I<sub>CC</sub> = 17 mA:* com 17 mA desde t = 0, o sobressinal inicial deixa o CI ≈ 40 ms sem pulsos e o VCC chega ao UVLO (a fonte reinicia sozinha), artefato da condição inicial. *Medição:* VCC com 5 % de carga em 220 V~ (tabela 36, seção 7.3). *Critério de aceite:* VCC ≥ 9 V; senão, R13 passa de 47 Ω para 33 Ω e o curto é verificado de novo.
6. **Rendimento (aceito).** A simulação em 220 V~ com plena carga (seção 5.3) não inclui as perdas no núcleo nem a resistência real do L2, estimadas em ≈ 0,5 W. Com elas, η ≈ P<sub>o</sub>/(P<sub>in</sub> + 0,5 W) = 36,41/(43,04 + 0,5) = 83,6 %, acima do cálculo (81,8 %), que usa o grampo de projeto (1,8·V<sub>r</sub>) e o limite superior da perda no R15. A meta interna de 85 % não é atingida. O enunciado não fixa rendimento.

### 5.10 Capturas do LTspice e medições por componente

As figuras 25a a 25h completam as figuras 16 a 24, com os modelos dos fabricantes, e cobrem cada bloco calculado na seção 4. A legenda de cada uma indica os componentes verificados. As mesmas grandezas são comparadas com a medição na seção 7, nos mesmos pontos de teste. O dente de serra do pino 4 do U1, ausente no modelo (seção 5.1), é conferido nessa medição pelo datasheet do UC3845B [8] (≈ 1,2 a 2,8 V, 2·f<sub>s</sub>).

{{caderno_capturas}}

A tabela 28a dá os valores simulados nos pontos de regime, para a comparação com as tabelas 35 e 36 (seção 7.3).

**Tabela 28a – Valores esperados nos pontos de regime da bancada [S] (entre parênteses, modelos dos fabricantes).**

{{pontos_bancada}}

## 6. Esquemático e placa de circuito impresso

### 6.1 Esquemático

O esquemático (figura 26) tem 54 componentes elétricos, 2 dissipadores FK 224, 11 pontos de teste e 4 furos de fixação. O ERC termina com 0 violações (`erc.json`, 2026-12-14). *Netlist*, lista de materiais, ficha do transformador e esquemático LTspice (figura 15) partem da mesma ligação. A figura mostra a revisão B5, com os valores das peças montadas no protótipo (substituições na seção 7.1); o CY1, não montado, aparece riscado (NM).

<div class="rot">

![Figura 26 – Esquemático completo da fonte (KiCad 10, rev. B5), girado 90° para caber na página.](assets/esquematico_B1_rot.png)

</div>

### 6.2 Tecnologia da placa

Placa de **face simples em fenolite FR-2 de 1,6 mm**, **110 × 100 mm** (Aula 08 [1], slide 4): a de menor custo e que pode ser feita no laboratório. Cobre de 35 µm só embaixo, componentes PTH, sem máscara de solda. Por isso as distâncias são as de placa **sem revestimento** (6.3), não há plano de terra (6.4) e os cruzamentos usam *jumper* de fio (6.5). Não cabe em 100 × 100 mm: a entrada ocupa duas fileiras (≈ 25 mm), e ainda há a barreira de 6,4 mm, os dois FK 224 (25 mm cada) e C1 (Ø 22 mm). A seção descreve a **revisão B5 do layout (14/12/2026)**, que é a placa fabricada (figuras 32 e 33).

### 6.3 Distâncias e larguras de trilha

As distâncias seguem a **IPC-2221B [10], tabela 6-1, coluna B2** (condutor externo sem revestimento, Aula 08, slide 60) e, entre primário e secundário, a **IEC 62368-1 [11]** (isolação reforçada, 250 V eficazes, grau de poluição 2, grupo IIIb), com fendas ≥ 1 mm pela **IEC 60664-1 [11]**. A tabela 29 vira classes de rede no DRC: entre duas redes vale a maior classe, e o roteador usa 0,1 mm de folga.

**Tabela 29 – Distâncias adotadas por classe de rede [CAD].**

| Classe | Redes | Tensão de trabalho | IPC-2221B B2 | Adotado | Observação |
|---|---|---|---|---|---|
| Sinais (Default) | UC3845, *gate*, CS, VCC, VREF, realimentação | 0–30 V | 0,05–0,1 mm | **0,4 mm** | 0,4 mm pelo processo de corrosão do fenolite |
| MV | auxiliar, secundário de potência | 31–100 V | 0,6 mm | **0,6 mm** | auxiliar: +17,8 V no patamar e ≈ −87 V com Q1 conduzindo (pico de 264 V~: 373 V × 7/30) · secundário: pico reverso de D1 de até 86 V (simulado, regime) |
| HV | rede, *bulk*, grampo | 301–500 V (pico de 264 V~ = 373 V) | 2,5 mm | **2,5 mm** | o catodo de D2 (grampo) acompanha o pico do dreno: 483 V em 264 V~ (simulado, regime) · também ≥ 2,0 mm até a borda da placa |
| DRAIN | dreno do MOSFET | 483 V em 264 V~ (regime) · 570 V na aplicação do curto simulado em 220 V~ | 2,5 mm + 0,005 mm/V acima de 500 V | **2,8 mm** (equivale a 560 V) | exceção só na área dos terminais do próprio TO-220 (passo fixo de 2,54 mm) |
| Primário–secundário | toda rede do primário × toda rede do secundário | 250 V~, isolação reforçada | IEC 62368-1 (PD2, grupo IIIb) | **6,4 mm** | fendas de 1,2 mm sob Y1 + T1 e sob o optoacoplador (IEC 60664-1) |

**Regra do dreno.** 2,5 + 0,005 × (560 − 500) = 2,8 mm cobre 560 V: basta para o regime (483 V), não para o curto em 220 V~ (570 V) nem para o limite de falha de 585 V (90 % de 650 V), que pede 2,5 + 0,005 × (585 − 500) = 2,93 mm. As menores distâncias medidas do dreno (2,96 e 3,02 mm, tabela 30) atendem os 2,93 mm, mas o DRC só garante 2,8 mm. O curto ideal em 264 V~ fica fora dessa conta (seção 5.9).

Nos terminais do TO-220 (0,54 mm entre ilhas do próprio encapsulamento) as trilhas saem a ≥ 0,8 mm e passam a 2,8 mm fora dessa área.

**Tabela 30 – Menores distâncias medidas por par de classes [CAD].**

| Par de classes | Medido (mm) | Mínimo (mm) | Situação |
|---|---|---|---|
| Primário × secundário | 6,70 | 6,40 | atende |
| Dreno × alta tensão | 2,96 | 2,80 | atende |
| Dreno × sinal | 3,02 | 2,80 | atende |
| Dreno × *gate* na saída dos pinos do TO-220 (área `pinos_Q1`) | 0,80 | 0,80 | atende (exceção do encapsulamento) |
| Alta tensão × alta tensão | 2,59 | 2,50 | atende |
| Alta tensão × MV | 5,98 | 2,50 | atende |
| Alta tensão × sinal (nó R3–R4 da partida, sob T1, × terra de sinal do controle) | 2,58 | 2,50 | atende |
| MV × sinal | 1,00 | 0,60 | atende |
| Sinal × sinal | 0,49 | 0,40 | atende |

Larguras mínimas pela IPC-2221B (camada externa, 35 µm, elevação ≤ 20 °C, Aula 08, slide 61):

- 1,2 mm no dreno, no caminho de potência do SW e na entrada da rede
- 1,5 mm no *bulk* e no retorno de potência do primário
- 2,0–3,0 mm no secundário de potência. Pelo gráfico do slide 61, I<sub>s,rms</sub> = 5,42 A em 35 µm pede ≈ 2,0 mm para elevação de 20 °C (≈ 1,6 mm para 30 °C). Exceção junto a D1 (passo de 2,54 mm): 1,4 mm por ≈ 9 mm em cada anodo e ≈ 13 mm no catodo, que segue com 1,8 mm por ≈ 12 mm até C10, abaixo do critério. Ilhas, dissipador e trilhas de 3,0 mm espalham o calor
- 0,8 mm no *gate*, no *driver* e no VCC (0,5 mm do pino 7 a R13, entre as fileiras do DIP-8)
- 0,5 mm nos sinais.

O cobre adere menos ao fenolite que ao FR-4, então as **ilhas têm no mínimo 2,0 mm** (anel ≥ 0,3 mm), exceto nos encapsulamentos de passo fixo: DIP-8 e DIP-4 (1,6 mm), TO-220 de D1 (1,8 mm) e TO-92 do TL431 (1,5 mm). O LTV-817M (400 mil) tem 8,6 mm entre as ilhas do LED e do transistor e cumpre os 6,4 mm sem exceção.

### 6.4 Retornos e aterramento

Em face simples, um preenchimento de terra ficaria recortado, levaria corrente comutada para baixo do controle e reduziria as distâncias de isolação. Por isso o terra de sinal e o de potência são **unidos em um único ponto** (Aula 08, slides 26 e 34):

- **Potência:** só trilhas largas em estrela, sem preenchimento de cobre.
- **Estrela do primário:** lado frio do R<sub>sense</sub> (terminal 2 de R10), onde chegam o negativo de C1 e da ponte e a trilha única do terra de sinal. A corrente pulsada do MOSFET não passa pelo terra do UC3845, e o CS mede só R<sub>sense</sub>. O retorno do auxiliar fecha em C5, na área do controle.
- **Estrela do secundário:** negativo de C13. O divisor do TL431 mede a tensão onde a carga a recebe (Kelvin).
- **Cobre** só sob o controle (UC3845, R7/D3, C<sub>T</sub>, filtros do CS e do COMP, desacoplamentos dos pinos 7 e 8, slide 33) e sob a realimentação (TL431 e divisor). Cada área liga-se à estrela por uma só trilha e é proibida ao terra de potência.

### 6.5 Posicionamento, laços de comutação e jumpers

O laço C1 → T1 → Q1 → R<sub>sense</sub> → C1 conduz a corrente pulsada do primário e é o que mais irradia. Por isso:

- Q1 fica entre C1 e T1, com R<sub>sense</sub> junto ao *source*, ao lado do dissipador
- o dreno vai ao pino 3 de T1 em linha reta, com 13,9 mm (rede de dreno inteira, com o ramo do grampo: 31,6 mm)
- o grampo RCD fica junto a T1, e o laço do secundário (T1 → D1 → C10–C12) também é curto.

O UC3845 fica logo abaixo de Q1, R7 e D3 (slide 26): pino 6 a 19,0 mm do *gate* em linha reta, caminho do PWM (pino 6 → R7 → *gate*) de 22,4 mm e rede de *gate* com 12,4 mm de trilha. C6 fica a 3,5 mm do pino 7. A trilha de CS tem 37,8 mm: R11 (1 kΩ) fica junto ao R<sub>sense</sub>, C3 (100 pF) nos pinos 3 e 2 do CI, e a trilha acompanha o terra de sinal, longe do dreno (slide 33). O fluxo é linear, da rede (esquerda) à saída (direita), com T1 sobre a barreira (slide 16) e dobras de 45° (slide 23).

Sem vias, os cruzamentos usam *jumper* de fio nu (0,6 mm, rente à placa), só em sinal de baixa tensão e baixa corrente e nunca em alta tensão, dreno, *gate*, CS ou potência do secundário (indutância e área de laço). No primário, os corpos de R4, R7, R11, D3 e C6 fazem as pontes sobre as trilhas. Resta **1 *jumper*** (tabela 31).

**Tabela 31 – Jumper de fio (face de componentes).**

| Jumper | Rede | Comprimento | Por quê |
|---|---|---|---|
| W1 | terra de sinal do secundário | 7,5 mm | o terra da realimentação (TL431 e divisor) cruza a trilha de +12 V para chegar ao negativo de C13 |

### 6.6 Regras de layout e verificação

O DRC da placa (14/12/2026) com as regras da tabela 29 termina com **0 erros e 0 ligações não conectadas**. Os 172 avisos são de serigrafia e biblioteca, sem efeito elétrico, e contra o esquemático só W1 aparece a mais (é fio). Um ensaio de cobertura cria violações numa cópia da placa: **as 8 regras ensaiadas disparam** (HV, DRAIN, MV, primário × secundário, face simples, largura de alta tensão, largura do secundário de potência e distância à borda).

**Tabela 32 – Regras de layout e como foram atendidas.**

| Regra (Aula 08 / IPC-2221B / IEC 62368-1) | Como foi atendida | Verificação |
|---|---|---|
| Fluxo linear entrada → saída (slide 16) | J1 à esquerda → F1, RT1, RV1, CX1, L1, CX2 → BR1 → C1 → Q1/T1 → D1 → banco → L2 → J2 à direita | posicionamento |
| Laços de alta di/dt curtos (slide 24) | C1 → T1 → Q1 → R<sub>sense</sub> fechado · dreno de Q1 a 13,9 mm de T1.3 · grampo junto a T1 | medida no layout |
| Terra de sinal × terra de potência (slide 26) | estrela no lado frio do R<sub>sense</sub> (primário) e em C13− (secundário) · cobre só sob o controle e a realimentação | roteamento |
| Distâncias por tensão (slides 24 e 60) | IPC-2221B B2 em classes de rede (tabelas 29 e 30) | DRC |
| Isolação primário–secundário | 6,70 mm (mínimo 6,4 mm) + fendas de 1,2 mm · opto de 400 mil · isolação reforçada dentro do T1 | DRC, regra `isolacao_prim_sec` |
| Face simples | nenhuma trilha, zona ou via na face superior · 1 *jumper* de fio (W1) | DRC, regra `face_simples` |
| Fenolite | ilhas ≥ 2,0 mm · anel ≥ 0,3 mm (limitado pelo passo do TO-220 e do TL431) | DRC, regra `anel_fenolite` |
| Térmico (slide 16) | Q1 e D1 com FK 224 próprio (seção 4.11) · R5/R6 em pé | lista de materiais, posicionamento |
| Magnéticos e sensíveis afastados (slides 18 e 20) | potência no alto da placa (C1, Q1 e D1 a até 38 mm da borda superior, T1 centrado a 37,5 mm) · U1 a partir de 55 mm, U2 e U3 a partir de 63 mm · pino de dreno do T1 a 26,9 mm do pino mais próximo do U1 | medida no layout |
| *Driver* perto do MOSFET (slide 26) | pino 6 do U1 a 19,0 mm do *gate* de Q1 · rede de *gate* com 12,4 mm de trilha | medida no layout |
| DFM (slides 62–74) | só PTH, montagem e solda manual de protótipo (sem solda por onda) · ilhas grandes para fenolite · ilhas de passo alternativo em L1, CX1, CX2 e C2 · serigrafia com referências e polaridade | inspeção da placa |
| Pontos de medida no protótipo (slide 49) | 11 TPs com nome: BULK, DRAIN, SW, GATE, VCC, VREF, COMP, CS, PGND, VO, SGND | esquemático |
| Resultado | DRC: 0 erros e 0 ligações não conectadas (172 avisos de serigrafia e de biblioteca, sem efeito elétrico)<br>ensaio de cobertura: 8 de 8 regras | DRC do KiCad |

<div class="wide">

![Figura 27 – Placa completa (110 × 100 mm, rev. B5) vista da face de componentes: cobre da face inferior (azul), serigrafia (amarelo) e o jumper W1, junto a C13.](assets/pcb_final_completa.png)

</div>

<div class="fig2">

![Figura 28 – Face de cobre vista por baixo: retornos em estrela e cobre só sob o controle e a realimentação.](assets/pcb_final_cobre.png)

![Figura 29 – Serigrafia da face de componentes, com as referências e o jumper W1.](assets/pcb_final_serigrafia.png)

</div>

<div class="fig2">

![Figura 30 – Modelo 3D da placa (KiCad), vista superior.](assets/pcb_final_3d_topo.png)

![Figura 31 – Modelo 3D da placa (KiCad), vista isométrica.](assets/pcb_final_3d_iso.png)

</div>

**Cuidados de montagem.** O *footprint* do T1 (12 pinos, 6 + 6, fileiras a 23 mm, passo de 5 mm) foi conferido no carretel comprado. Restam três cuidados:

1. **FK 224.** Conferir a variante e a fixação no TO-220 de Q1 e D1 (seção 4.11).
2. **D1.** A aba é o catodo (+12 V): mica e bucha no dissipador.
3. **Fusível.** O soquete Littelfuse 560 é de 250 V. Para 264 V~ o fusível é soldado direto nas ilhas, de mesmo passo (seção 4.13).

## 7. Protótipo e resultados experimentais

A Possibilidade II do enunciado [2] pede o protótipo e os resultados experimentais com as principais formas de onda de tensão e de corrente. Esta seção apresenta a placa montada, o método de ensaio e a comparação de cada grandeza entre teoria [C], simulação [S] e bancada [M].

{{bancada_estado}}

### 7.1 Protótipo montado

A placa é a revisão B5 do layout (seção 6), feita por transferência térmica em fenolite de face simples. A montagem terminou em 17/12/2026 (figuras 32 e 33). Antes de energizar, a continuidade das trilhas, a ausência de curto entre ilhas vizinhas e os componentes foram conferidos com multímetro.

O enunciado (Obs. 2) permite trocar componentes por outros de função semelhante, conforme a disponibilidade. A tabela 33 lista as trocas que mudam o que se espera medir. A lista completa das peças montadas está em `08_Montagem/BOM_MONTAGEM_B2.md`. O esquemático da figura 26 traz essas peças; o CY1 aparece riscado e com a marca NM (não montado).

**Tabela 33 – Peças do protótipo diferentes do projeto e efeito no ensaio.**

| Peça | Projeto (seção 4) | Protótipo | Efeito |
|---|---|---|---|
| Q1 | STF13N65M2, 650 V | 6R190P6, 600 V | Critério do dreno passa a 480 V (80 % de 600 V). Ensaios até 220 V~, sem curto-circuito |
| D1 | STPS20150CT, Schottky de 150 V | MUR1020CT, ultrarrápido de 200 V | Perda de 2,6 a 3,0 W em vez de ≈ 2,1 W: 1 a 2 pontos a menos de rendimento. Limite de tensão reversa de 160 V |
| C1 | 150 µF / 400 V | 220 µF / 450 V | Vale do *bulk* mais alto e mais energia de partida no NTC |
| R12 | 6,04 kΩ | 6,2 kΩ | f<sub>s</sub> ≈ 63 kHz |
| R16 / R17 | 9,53 kΩ / 2,49 kΩ | 9,1 kΩ / 2,4 kΩ | V<sub>o</sub> = 2,495 × (1 + 9,1/2,4) = 11,96 V |
| F1, RT1 | T 2 A / 300 V, SL10 10003 | rápido de 2,5 A / 250 V, NTC 10D-11 | Entrada limitada a 220 V~ nos ensaios |
| CY1 | 2,2 nF Y1 | não montado | Sem medição de EMI |

<div class="wide">

![Figura 32 – Protótipo montado, face dos componentes (foto endireitada pelos furos e pontos de teste). 1 J1, entrada da rede · 2 F1 · 3 RT1, NTC · 4 RV1, varistor · 5 CX1 · 6 L1, choke de modo comum · 7 CX2 · 8 BR1 · 9 C1, *bulk* · 10 C2, R5/R6 e D2, grampo RCD · 11 Q1 no dissipador · 12 T1 · 13 D1 no dissipador · 14 R15 e C9 · 15 C10 a C12 · 16 L2 · 17 C13 · 18 J2, saída · 19 U1, UC3845 · 20 C5 · 21 U3, optoacoplador · 22 U2 (TL431) e C14 [M].](assets/foto_prototipo_blocos.jpg)

</div>

<div class="wide">

![Figura 33 – Face de cobre depois da solda, vista por baixo: primário à direita, secundário à esquerda e fenda de isolação sob o T1 [M].](assets/foto_prototipo_cobre.jpg)

</div>

### 7.2 Método de ensaio

A instrumentação segue a Aula 05 [1], slides 59 a 72: transformador isolador com o terra de proteção do osciloscópio mantido, variac, medição do dreno com ponteira ×100 ou sonda diferencial e descarga de C1 com resistor de potência antes de qualquer manuseio. A corrente do primário é lida como tensão em R9 ∥ R10 (TP3 ÷ 0,34 Ω), sem ponteira de corrente. Primário e secundário são medidos em telas separadas, com a referência em TP9 (PGND) ou TP11 (SGND). O roteiro completo, com escalas e nomes das telas, está em `08_Montagem/GUIA_ENSAIO_BANCADA.md`.

Cada etapa só começa depois da anterior aprovada (tabela 34). As telas são tiradas nos mesmos pontos de teste e na mesma escala de tempo das capturas de simulação da seção 5 (5 µs/div na comutação, 5 ms/div no ciclo da rede).

**Tabela 34 – Sequência de ensaios e critério de cada etapa.**

| Etapa | Condição | O que se mede | Critério |
|---|---|---|---|
| E1 Controle | U1 em 15 V de bancada, sem rede | VREF, oscilador, *gate* | 5,0 V · f<sub>s</sub> 60 a 70 kHz · D máx. < 50 % |
| E2 Primeira energização | variac de 0 a 127 V~, 0,3 A, lâmpada em série | partida e regulação | V<sub>o</sub> entre 11,4 e 12,6 V |
| E3 Regime em 127 V~ | 10, 50 e 100 % de carga | V<sub>o</sub>, I<sub>p</sub>, V<sub>ds</sub>, ondulação | tabela 35 |
| E4 Regime em 220 V~ | 10, 50 e 100 % de carga | idem, mais D1, VCC e COMP | V<sub>ds</sub> ≤ 480 V · V<sub>rev</sub> ≤ 160 V |
| E5 Rede baixa | 90 V~, 100 % | vale do *bulk*, razão cíclica máxima | vale ≥ 95 V · D < 0,48 |
| E6 Carga leve | 220 V~, 5 e 10 % | VCC e pulsos no CS | VCC > 9 V, sem *hiccup* |
| E7 Partida | 127 e 220 V~, 100 % | V<sub>o</sub> e VCC | V<sub>o</sub> em < 50 ms, sem sobressinal |
| E8 Degrau de carga | 50 ↔ 100 % | desvio e retorno de V<sub>o</sub> | sem oscilação, retorno < 5 ms |
| E9 Aquecimento | 30 min em 220 V~, 3 A | temperaturas e rendimento | dissipadores ≤ 80 °C |

Com as peças da tabela 33 não se ensaiam 264 V~, o curto-circuito na saída (o transitório de aplicação simulado passa de 560 V no dreno, seção 5.5) nem a EMI conduzida. Esses três pontos ficam verificados só por cálculo e simulação.

### 7.3 Regime permanente

A tabela 35 compara, em plena carga, o valor calculado, o simulado e o medido de cada grandeza. O desvio é o da medição em relação à simulação.

**Tabela 35 – Regime em plena carga: teoria × simulação × bancada.**

{{bancada_regime}}

**Tabela 36 – Regulação de linha e de carga e rendimento.**

{{bancada_linha_carga}}

### 7.4 Formas de onda

A tabela 37 lista as telas previstas, a figura de simulação com que cada uma é comparada e o valor esperado. As telas já capturadas aparecem em seguida, ao lado da simulação.

**Tabela 37 – Telas de osciloscópio e figuras de simulação correspondentes.**

{{bancada_capturas}}

### 7.5 Partida, degrau de carga e aquecimento

**Tabela 38 – Partida, degrau de carga e temperaturas.**

{{bancada_dinamico}}

## 8. Conclusão

**Requisito e projeto.** Fonte flyback de 12 V / 3 A, entrada de 90–264 V~, com UC3845, proteções, filtro de EMI, grampo e malha fechada [2].

- **Transformador** E-30/15/14 (Thornton NEE-30/15/14, IP12R), 30/5/7 espiras, L<sub>p</sub> = 299,4 µH, entreferro total de 0,46 mm, B = 0,17 T no ponto de projeto (B<sub>máx</sub> = 0,18 T).
- **Placa** de face simples em fenolite, 110 × 100 mm, regras IPC-2221B [10] e IEC 62368-1 [11] no DRC (0 erros, 0 ligações não conectadas), 6,70 mm entre primário e secundário e 1 *jumper* de fio.

**Cálculo e simulação.**

- V<sub>o</sub> = 12,067–12,079 V em todos os casos de regime, ondulação ≤ 6,8 mV, partida e degraus estáveis.
- V<sub>ds</sub> = 483 V em 264 V~ (74 % de 650 V). D1 de 150 V usa 57 % no pico reverso simulado.
- Curto-circuito: desligamento por UVLO em 230 ms e religamento sozinho. Em 90 V~ com 5 % de carga, VCC ≥ 12,2 V.

**Meta não atendida.** O rendimento em 220 V~ com plena carga é 84,6 % simulado, ou 83,6 % com os ≈ 0,5 W que o modelo não tem (seção 5.9), contra 81,8 % no orçamento de perdas. A meta interna de 85 % não é atingida: as maiores perdas são as de D1 e do grampo RCD (seções 4.11 e 5.3). O enunciado não fixa rendimento.

**Limites conhecidos.**

- MOSFET e UC3845 são simulados com modelos ajustados (os oficiais não convergiram): a rodada com modelos dos fabricantes não é verificação independente.
- No limite de corrente, B = 0,27–0,31 T na A<sub>e</sub> e 0,38 T na seção mínima, pouco abaixo dos 0,39 T do ferrite quente.
- O curto ideal em 264 V~ passa do limite de falha do dreno (seção 5.9). No protótipo, com Q1 de 600 V, o curto não é ensaiado (seção 7.2).
- O soquete do fusível vai até 250 V~: para 264 V~ o fusível é soldado nas ilhas.

**Protótipo e ensaios.**

{{bancada_conclusao}}

## Referências

1. MOIA, J. *Eletrônica de Potência II – apresentações das aulas*: 01 Revisão de eletrônica de potência; 02 Perdas e dissipadores; 03 Metodologia de projeto; 04A Revisão de eletromagnetismo; 04B Projeto de indutores de alta frequência; 04C Projeto de transformadores de alta frequência; 05 Circuito de comando; 06 Qualidade de energia e fator de potência; 07 Fontes chaveadas; 08 Layout de PCI e DFM. Florianópolis: IFSC, 2026.
2. IFSC. *Plano de Ensino – Eletrônica de Potência II (ELP22109), 2026-2*; *Projeto Semestral 2026-2* (enunciado). Florianópolis: IFSC, 2026.
3. BARBI, I. *Projeto de fontes chaveadas*. Florianópolis: Edição do Autor, 2003.
4. BARBI, I. *Eletrônica de potência*. 5. ed. Florianópolis: Edição do Autor, 2005.
5. ERICKSON, R. W.; MAKSIMOVIĆ, D. *Fundamentals of power electronics*. 2. ed. Kluwer, 2001.
6. MOHAN, N.; UNDELAND, T.; ROBBINS, W. *Power electronics: converters, applications and design*. 2. ed. Wiley, 1995.
7. TEXAS INSTRUMENTS. *UCx84x Current-Mode PWM Controllers* (SLUS223), seção de layout; *UCC28C4x* (modelo SPICE do UCC28C45); *TL431 / TL432* (SLVS543) e modelo SPICE SLVM071B; *Power Supply Design Seminar* (SLUP254).
8. STMICROELECTRONICS. *STF13N65M2* (DocID026893, rev. 2) e *STP13N65M2* (DS10587), com modelo SPICE; *STPS20150CT* (rev. 8), com modelo SPICE; *UC3845B*; ONSEMI. *UC3844B, UC3845B – High Performance Current Mode Controllers* (I<sub>CC</sub> 12 mA típ. / 17 mA máx.).
9. POWER INTEGRATIONS. *AN-18 – TOPSwitch flyback transformer construction guide*.
10. IPC. *IPC-2221B – Generic Standard on Printed Board Design*, 2012, tabela 6-1.
11. IEC. *IEC 62368-1 – Audio/video, information and communication technology equipment – Safety requirements*; *IEC 60664-1 – Insulation coordination for equipment within low-voltage systems*; *IEC 61000-3-2 – Limits for harmonic current emissions*.
12. SCHAFFNER. *RN series common-mode chokes* (RN214); LITTELFUSE. *TR5 subminiature fuses* e *560 series holders*; NICHICON. *UCY series*; RUBYCON. *ZLH series*; WIMA. *MKS2* e *FKP2*; VISHAY. *PR02/PR03*, *GBU4J*, *UF4004/UF4007* (com modelos SPICE); LITE-ON. *LTV-8X7 series* (DS-70-96-0016, ranks de CTR); VISHAY/AMETHERM. *SL10 – NTC thermistors, inrush current limiters* (doc. 24503); FISCHER ELEKTRONIK. *FK 224 SA 220*.
13. THORNTON ELETRÔNICA. *Núcleo de ferrite NEE-30/15/14* (A<sub>e</sub> = 122 mm², l<sub>e</sub> = 67 mm, V<sub>e</sub> = 8174 mm³; carretel CE-30/15/14, janela 85 mm²), disponível em https://www.thornton.com.br/pdf/nee_30_15_14.pdf; *Material IP12R*.
14. ANALOG DEVICES. *LTspice – Help*; KICAD. *KiCad 10 documentation – kicad-cli, custom design rules*.
15. ONSEMI (Fairchild). *AN-4147 – Design guidelines for RCD snubber of flyback converters*; *AN-4137 – Design guidelines for off-line flyback converters using FPS*; BASSO, C. *TND381 – The TL431 in the control of switching power supplies*.
16. TODD, P. C. *Snubber circuits: theory, design and application*. Unitrode/Texas Instruments (SLUP100).
17. LITTELFUSE. *383 Series TR5 time-lag fuses* (38312000000) e *Fuseology – fuse selection guide*; TDK. *SIOV metal oxide varistors S14K275*; VISHAY. *PR01/PR02/PR03* (doc. 28729) e *VY1 Y1 capacitors*; PHOENIX CONTACT. *MKDS 1,5/2-5,08* (1715721).
18. CISPR. *CISPR 32 – Electromagnetic compatibility of multimedia equipment – Emission requirements* (limites de emissão conduzida de 150 kHz a 30 MHz).
19. IEC. *IEC 60950-1 – Information technology equipment – Safety – Part 1: General requirements* (corrente de toque; substituída pela IEC 62368-1).

## Apêndice A – Verificação dos componentes por bloco

{{verificacao}}

## Apêndice B – Lista de materiais e custo

A lista de materiais tem 59 linhas e 77 peças por fonte, com *part number*, fabricante e código de distribuidor (`05_BOM_Custo/BOM.xlsx` e `custo.xlsx`). É orçamento de engenharia (preços de outubro e novembro de 2026, provisões para itens sem cotação, US$ 1 = R$ 5,50) e vale para as peças de projeto. As peças montadas no protótipo e as substituições (Obs. 2 do enunciado [2]) estão na seção 7.1.

- **Por fonte:** **US$ 43,25** (≈ R$ 238) em 1 unidade e **US$ 25,01** em 100 unidades.
- **Um único exemplar:** a placa entra com US$ 5,00, mas o lote mínimo é de 5 placas (≈ US$ 25 com frete): US$ 43,25 − 5,00 + 25 ≈ US$ 63 antes de impostos, menos se a placa for corroída no laboratório.
- **Pedido de compra do protótipo:** US$ 88,74 (≈ R$ 488) sem frete nem impostos, com lote de placas, sobressalentes das peças sensíveis a erro de montagem e dois núcleos e carretéis do T1.

Os blocos mais caros são o secundário (diodo com dissipador e capacitores), o transformador, o filtro de EMI (choke) e a placa (tabela B1).

**Tabela B1 – Custo por bloco funcional.**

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
