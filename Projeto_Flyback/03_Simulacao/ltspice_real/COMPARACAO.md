# Comparação: teoria × simulação ajustada × simulação "como o real" (modelos dos fabricantes)

Fonte flyback 12 V / 3 A com UC3845BN, rev. B1. Simulações rodadas em 28/11/2026 no LTspice 26.1.1.

- **Teoria**: cálculos de `02_Calculos/resultados/*.json`: `flyback.json`, `entrada.json`, `saida.json`, `snubber.json`, `semicondutores.json` (orçamento de perdas) e `uc3845.json`.
- **Simulação ajustada**: `03_Simulacao/gera_netlist.py`, com modelos comportamentais ajustados aos datasheets.
  Os números vêm de `03_Simulacao/runs/medidas.json` (regime: 2 ciclos da rede depois de 4 ciclos).
- **Simulação "como o real"**: esta pasta, com o mesmo circuito, componentes e redes do KiCad.
  Os números vêm de `medidas_real.json` (5 ms de acomodação a partir da `.ic` e 1 ciclo da rede medido).

## 1. Quais modelos oficiais entraram

| Peça | Modelo usado | Situação |
|---|---|---|
| D1 STPS20150CT | ST `STPS20150CT` (oficial) | funcionou |
| D2 UF4007 | Vishay `UF4007` (oficial) | funcionou |
| D4 UF4004 | Vishay, parâmetros do `uf4002` com BV = 400 V | funcionou; a Vishay não publica o UF4004 |
| BR1 GBU4J | Vishay `gbu4m` | funcionou; a Vishay só publica GBU4G e GBU4M |
| U2 TL431 | TI `TL431` (SLVM071B), com duas correções | funcionou depois das correções (seção 3) |
| D3 1N4148 | biblioteca do LTspice (onsemi) | funcionou |
| U3 LTV-817M | `PC817` da biblioteca do LTspice, Igain do rank B | funcionou; a Lite-On não publica modelo |
| T1, L1, RV1, L2 | nossos (`modelos_proprios/proprios.lib`) / indutor do LTspice | não existe modelo de fabricante |
| **Q1 STF13N65M2** | **`STF13N65M2_AJ`**: o VDMOS da simulação ajustada (parâmetros do datasheet ST) como subcircuito | **o modelo oficial ST (`STF13N65M2_V2`) não converge no circuito completo** |
| **U1 UC3845BN** | **`UC3845_AJ`**: o UC3845 comportamental da simulação ajustada como subcircuito de 8 pinos | **o modelo oficial TI (UCC28C45) não converge no circuito completo** |

### Por que o Q1 e o U1 ficaram com os modelos ajustados

Os dois modelos oficiais funcionam sozinhos (testes em `C:\Users\mateu\ELP2_sim_runs\REAL\testes\`).

- **ST**: R<sub>DS(on)</sub> = 0,364 Ω com V<sub>GS</sub> = 10 V a 27 °C.
- **TI**, depois da conversão VSWITCH → SW:
  - UVLO liga em 8,40 V; VREF = 5,00 V.
  - Oscilador a 128 kHz, que dá f<sub>sw</sub> = 64,0 kHz e D<sub>máx</sub> = 50 %.
  - I<sub>CC</sub> ≈ 14 mA com o adaptador de consumo do UC3845B.

No circuito completo, porém:

- **ST `STF13N65M2_V2`**: as capacitâncias são calculadas por derivada (capacitor de 1 pF em série com 1 µΩ e fontes controladas).
  Durante a oscilação do dreno em MCD, o LTspice aceitou um passo errado e as tensões foram a ±10⁸ V em 1,4 ms, 2,3 ms, 5 ms ou 12 ms, conforme as opções.
  Com as opções padrão o passo de tempo travou.
  Testamos gear/trap, reltol 0,003 e 0,005, abstol/vntol/gmin/itl4 padrão ou alterados, `cshunt` e o solver alternativo.
- **TI UCC28C45**: as portas lógicas internas têm constante de tempo de 2 ns (100 Ω e 20 pF) e fontes com `IF` abrupto.
  No circuito completo o passo de tempo travou logo no início (0,1 ms em 15 min), tanto com o MOSFET da ST quanto com o VDMOS.
- Com os dois ajustados e os demais oficiais, o caso de 220 V roda em 46 s (seção 4).

Os oficiais continuam disponíveis: basta trocar o *Value* do símbolo (`Q1` → `STF13N65M2_V2`, `U1` → `UC3845BN`) ou gerar com `ELP2_Q1` / `ELP2_U1`.
Servem para estudos curtos, por exemplo alguns ciclos de chaveamento a partir da `.ic`.

## 2. Tabela de comparação

Diferença = (fabricantes − ajustada) / ajustada. T1 E-30/15/14 com Np/Ns/Naux = 30/5/7 nas três colunas.

### 220 V~ / 60 Hz, carga 4 Ω (3 A)

| Grandeza | Teoria | Simulação ajustada | Modelos dos fabricantes | Diferença | Comentário |
|---|---|---|---|---|---|
| Vo média (V) | 12,044 | 12,068 | 12,049 | −0,2 % | TL431 da TI (2,4956 V); o ajustado tem transcondutância ideal |
| Vo pico a pico, chaveamento (mV) | 2,6 | 5,2 | 3,2 | −38,8 % | depois do pós-filtro L2/C13 |
| Vds máx. (V) | 444,6 (grampo, Llk 2 %) | 423,4 | 418,1 | −1,2 % | 64 % de 650 V; UF4007 da Vishay com recuperação reversa |
| Ip pico (A) | 2,124 | 2,067 | 2,050 | −0,8 % |  |
| Ip eficaz (A) | 0,456 | 0,448 | 0,454 | +1,4 % |  |
| Is pico (A) | 12,7 | 13,7 | 16,0 | +17,0 % | pico curto no início da condução do D1: Cj do modelo ST com a dispersão do secundário |
| Is eficaz (A) | 5,42 | 4,87 | 4,89 | +0,4 % | a teoria integra o triângulo ideal no vale do bulk |
| Tensão reversa do D1 (V) | 63,2 (sem oscilação) | 73,6 | 74,8 | +1,7 % | 50 % de 150 V |
| VCC média (V) | 16,88 | 16,33 | 16,13 | −1,3 % |  |
| VCOMP média (V) | não calculada | 3,21 | 3,22 | +0,4 % |  |
| Pin (W) | 43,44 | 43,04 | 43,22 | +0,4 % |  |
| Po (W) | 36,00 | 36,41 | 36,30 | −0,3 % |  |
| Rendimento (%) | 82,9 | 84,6 | 84,0 | −0,6 p.p. |  |
| P MOSFET (W) | 1,03 | 0,75 | 0,74 | −2,2 % | mesmo modelo do Q1 nas duas simulações |
| P diodo D1 (W) | 2,08 | 1,97 | 2,06 | +4,3 % | VF do modelo ST |
| P grampo RCD (W) | 2,02 (Vc fixo) | 1,35 | 1,20 | −11,2 % | o cálculo fixa Vc = 1,8·Vr e Llk = 2 % |
| f<sub>sw</sub> (kHz) | 64,72 | — | 64,72 | — | a simulação ajustada não mede f<sub>sw</sub> |
| Vbulk mín. (V) | 300,3 | 298,7 | 298,3 | −0,1 % |  |
| Vbulk máx. (V) | 307,5 | 307,3 | 307,1 | −0,1 % |  |

### 264 V~ / 60 Hz, 4 Ω

| Grandeza | Teoria | Simulação ajustada | Modelos dos fabricantes | Diferença | Comentário |
|---|---|---|---|---|---|
| Vo média (V) | 12,044 | 12,069 | 12,050 | −0,2 % | TL431 da TI (2,4956 V); o ajustado tem transcondutância ideal |
| Vo pico a pico, chaveamento (mV) | 2,6 | 6,8 | 3,6 | −47,8 % | depois do pós-filtro L2/C13 |
| Vds máx. (V) | 506,8 (grampo, Llk 2 %) | 483,2 | 478,1 | −1,1 % | 74 % de 650 V; UF4007 da Vishay com recuperação reversa |
| Ip pico (A) | 2,124 | 2,062 | 2,047 | −0,7 % |  |
| Ip eficaz (A) | 0,414 | 0,410 | 0,416 | +1,4 % |  |
| Is pico (A) | 12,7 | 13,6 | 15,8 | +16,2 % | pico curto no início da condução do D1: Cj do modelo ST com a dispersão do secundário |
| Is eficaz (A) | 5,42 | 4,87 | 4,89 | +0,4 % | a teoria integra o triângulo ideal no vale do bulk |
| Tensão reversa do D1 (V) | 73,6 (sem oscilação) | 85,9 | 87,3 | +1,6 % | 58 % de 150 V |
| VCC média (V) | 16,88 | 16,36 | 16,14 | −1,3 % |  |
| Pin (W) | 43,69 | 43,37 | 43,55 | +0,4 % |  |
| Po (W) | 36,00 | 36,41 | 36,30 | −0,3 % |  |
| Rendimento (%) | 82,4 | 84,0 | 83,3 | −0,6 p.p. |  |
| P MOSFET (W) | 1,14 | 0,94 | 0,92 | −2,5 % | mesmo modelo do Q1 nas duas simulações |
| P diodo D1 (W) | 2,08 | 1,97 | 2,06 | +4,3 % | VF do modelo ST |
| P grampo RCD (W) | 2,02 (Vc fixo) | 1,30 | 1,16 | −11,0 % | o cálculo fixa Vc = 1,8·Vr e Llk = 2 % |
| Vbulk mín. (V) | 363,6 | 361,9 | 361,5 | −0,1 % |  |
| Vbulk máx. (V) | 369,6 | 369,5 | 369,3 | −0,1 % |  |

### 90 V~ / 50 Hz, 4 Ω

| Grandeza | Teoria | Simulação ajustada | Modelos dos fabricantes | Diferença | Comentário |
|---|---|---|---|---|---|
| Vo média (V) | 12,044 | 12,067 | 12,049 | −0,1 % | TL431 da TI (2,4956 V); o ajustado tem transcondutância ideal |
| Vo pico a pico, chaveamento (mV) | 2,6 | 3,0 | 3,4 | +14,9 % | depois do pós-filtro L2/C13 |
| Vds máx. (V) | 260,9 (grampo, Llk 2 %) | 247,6 | 242,2 | −2,2 % | 37 % de 650 V; UF4007 da Vishay com recuperação reversa |
| Ip pico (A) | 2,124 | 2,053 | 2,337 | +13,8 % |  |
| Ip eficaz (A) | 0,773 | 0,717 | 0,725 | +1,0 % |  |
| Is pico (A) | 12,7 | 13,9 | 16,9 | +20,9 % | pico curto no início da condução do D1: Cj do modelo ST com a dispersão do secundário |
| Is eficaz (A) | 5,42 | 4,88 | 4,91 | +0,6 % | a teoria integra o triângulo ideal no vale do bulk |
| Tensão reversa do D1 (V) | 32,6 (sem oscilação) | 38,4 | 39,5 | +2,9 % | 26 % de 150 V |
| VCC média (V) | 16,88 | 16,25 | 16,11 | −0,8 % |  |
| Pin (W) | 44,10 | 44,37 | 44,51 | +0,3 % |  |
| Po (W) | 36,00 | 36,40 | 36,30 | −0,3 % |  |
| Rendimento (%) | 81,6 | 82,0 | 81,6 | −0,5 p.p. |  |
| P MOSFET (W) | 0,98 | 0,48 | 0,48 | −0,9 % | mesmo modelo do Q1 nas duas simulações |
| P diodo D1 (W) | 2,08 | 1,97 | 2,06 | +4,5 % | VF do modelo ST |
| P grampo RCD (W) | 2,02 (Vc fixo) | 1,55 | 1,37 | −11,8 % | o cálculo fixa Vc = 1,8·Vr e Llk = 2 % |
| Vbulk mín. (V) | 104,1 | 103,7 | 103,4 | −0,4 % |  |
| Vbulk máx. (V) | 124,0 | 124,2 | 123,9 | −0,2 % |  |

### 264 V~, carga leve 5 % (80 Ω)

| Grandeza | Teoria | Simulação ajustada | Modelos dos fabricantes | Diferença | Comentário |
|---|---|---|---|---|---|
| Vo (V) | 12,044 | 12,079 | 12,051 | −0,2 % |  |
| VCC média (V) | > 10,7 (UVLO desliga 7,6 V) | 12,88 | 12,54 | −2,7 % | o auxiliar mantém o VCC com 5 % de carga |
| VCOMP (V) | não calculada | 1,646 | 1,650 | +0,2 % |  |
| Ip pico (A) | 0,475 | 0,529 | 0,546 | +3,2 % | teoria: Ip ∝ √P |
| Vds máx. (V) | — | 449,2 | 449,2 | −0,0 % |  |
| Pin (W) | não calculado | 4,35 | 4,63 | +6,4 % | grampo e partida dominam as perdas |
| Po (W) | 1,80 | 1,82 | 1,82 | −0,5 % |  |
| P grampo (W) | não calculada | 0,62 | 0,61 | −1,3 % |  |

### Partida a 90 V~ (carga plena; começa com o C1 carregado e VCC logo acima do UVLO)

| Grandeza | Teoria | Simulação ajustada | Modelos dos fabricantes | Diferença | Comentário |
|---|---|---|---|---|---|
| VCC mínima na partida (V) | > 7,6 (UVLO desliga) | 8,31 | 8,35 | +0,5 % | o C5 segura o VCC até o auxiliar assumir (fig. 06) |
| Tempo até Vo = 11,4 V (ms) | não calculado | 8,7 | 8,1 | −7,1 % | sem sobressinal; Vo máx. = 11,96 V |
| Ip pico na partida (A) | 2,6 a 3,7 (limite 1 V / 0,34 Ω) | 3,06 | 3,07 | +0,5 % | limite de corrente do UC3845 |
| Vds máx. na partida (V) | não calculada | 265,8 | 252,0 | −5,2 % |  |

## 3. Correções que os modelos da TI precisaram

1. **UC3845 (UCC28C45): `VSWITCH` → `SW`.**
   O LTspice lê `VSWITCH` com a semântica do PSpice e ignora os parâmetros VT/VH do modelo.
   Sem a troca, a chave do UVLO fecha com 0,5 V e a simulação trava quando o VCC passa por 6 V.
   Também ficou escrito o valor 0 V que faltava no amperímetro `V3`.
2. **TL431: N do grampo interno** passou de 0,001 para 0,1, para tirar o aviso do LTspice.
3. **TL431: o REF passou a ser medido contra o anodo, e não contra o terra global.**
   Esta foi a causa da **perda de regulação** vista na primeira versão: Vo subindo para 15 V e caindo para 9 V a cada ~8 ms.
   O modelo da TI compara `V(REF, nó 0)` com 2,495 V e só vale com o anodo no terra.
   Na flyback o anodo do U2 está no SGND, isolado do PGND, e o SGND oscilava alguns volts a cada pico de carga do C1.
   Com `V(REF, anodo)` o modelo fica idêntico ao original quando o anodo está no terra.
4. **Referência do SGND.** Antes, o único caminho CC do secundário era um Rpar de 100 MΩ no CY1, para o BULK.
   Com isso o SGND subia devagar para o potencial do BULK.
   No gráfico, `V(vo)` contra o terra chegava a 22-24 V, embora `V(vo,sgnd)` e a corrente de carga estivessem certos.
   Agora a referência é a resistência de isolação primário-secundário de 10 MΩ dentro do modelo do T1 (o mesmo valor do R_sg da simulação ajustada).

Os arquivos originais dos fabricantes não foram alterados. As cópias corrigidas são geradas por `converte_modelos_ti.py`.

## 4. Tempo de simulação

LTspice 26.1.1 em lote, com `.tran` de 5-10 ms de acomodação mais 1 ciclo da rede, reltol 0,003, gear e compressão padrão.

| Caso | Tempo simulado | Tempo de execução |
|---|---|---|
| 220 V / 100 % | 21,7 ms | 575 s |
| 90 V / 100 % | 25,0 ms | 603 s |
| 264 V / 100 % | 21,7 ms | 582 s |
| 264 V / 5 % | 26,7 ms | 562 s |
| partida 90 V | 25,0 ms | 1263 s |

Os três casos de plena carga rodaram em paralelo enquanto outra simulação do LTspice (interface gráfica) ocupava a CPU, por isso levaram mais de uma hora.
O número de iterações foi o mesmo da rodada anterior (≈ 4,3 milhões), que levou 35-60 s por caso com a máquina livre.
Antes das mudanças (50 ms simulados, opções da simulação ajustada, modelos ST e TI), 2 ms levavam cerca de 10 s com a máquina livre.
O caso completo levaria cerca de 4 min, e a simulação divergia antes do fim.

## 5. Formas de onda

![Esquemático](prints/00_esquema_220V.png)

![Dreno e corrente do primário, 220 V](prints/01_vds_ip_220V.png)

![Dreno e corrente do primário, 264 V](prints/02_vds_ip_264V.png)

![Gate, SW e CS](prints/03_gate_cs_220V.png)

![Diodo D1](prints/04_diodo_d1_220V.png)

![Saída](prints/05_vo_ripple_220V.png)

![Partida a 90 V](prints/06_partida_90V.png)

![Bulk a 90 V](prints/07_bulk_90V.png)

![Carga leve](prints/08_carga_leve_264V.png)

![Malha](prints/09_malha_220V.png)

![Comparação dos modelos](prints/10_comparacao_modelos.png)

As versões "tela de osciloscópio" dos mesmos sinais são `prints/a_*.png` a `prints/f_*.png`. As legendas estão em [prints/LEGENDAS.md](prints/LEGENDAS.md).

## 6. Conclusões

1. **Os modelos dos fabricantes confirmam a simulação ajustada.**
   - Tensões, correntes eficazes, perdas e rendimento ficam dentro de poucos por cento (tabelas da seção 2).
   - A saída regula entre 12,049 e 12,051 V nos três extremos de rede e com 5 % de carga.
   - A f<sub>sw</sub> fica em 64,7 kHz, em MCD em todos os casos.
2. **As diferenças vêm dos modelos dos diodos.**
   - O Schottky da ST tem C<sub>j</sub> maior: aparece um pico de corrente curto e oscilante no início da condução do D1 (Is pico +17,0 % a 220 V).
     A corrente eficaz e a perda praticamente não mudam: P(D1) = 2,06 W contra 2,08 W da teoria.
   - O UF4007 da Vishay tem recuperação reversa de 185 ns: o pico de dreno fica 5 V abaixo e a perda no grampo −11,2 %.
   - O TL431 da TI regula em 12,049 V, mais perto da teoria (12,044 V) que o modelo ajustado (12,068 V).
3. **Nenhuma decisão de projeto muda.**
   - O pior Vds fica em 478 V, 74 % dos 650 V do STF13N65M2. Na partida a 90 V o dreno chega a 252 V, longe do pior caso.
   - A tensão reversa do D1 fica em 87 V, 58 % de 150 V.
   - O R5//R6 dissipa menos do que o previsto: 1,2-1,4 W contra 2,02 W.
   - O VCC fica em 12,5 V com carga leve e não cai abaixo de 8,35 V na partida.
   - O dissipador do D1 (FK 224) foi dimensionado para 2,08 W; o modelo ST dá 2,06 W.
   - Na bancada, vale conferir a oscilação no início da condução do D1, que o RC R15/C9 amortece, com a ponta no TP10/anodo do D1.
4. **Limitação**: o MOSFET e o UC3845 oficiais não convergiram no circuito completo do LTspice.
   Por isso essas duas peças continuam com os modelos ajustados do datasheet, e essa parte do resultado não é uma verificação independente.
   O UC3845 oficial da TI foi conferido sozinho: UVLO, frequência e ciclo máximo iguais ao modelo ajustado.
