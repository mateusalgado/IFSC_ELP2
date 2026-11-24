# Comparação: teoria × simulação ajustada × simulação "como o real" (modelos dos fabricantes)

Fonte flyback 12 V / 3 A com UC3845BN, rev. B1. Simulações rodadas em 23/11/2026 no LTspice 26.1.1.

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

Diferença = (como o real − ajustada) / ajustada.

### 220 V~ / 60 Hz, carga 4 Ω (3 A)

| Grandeza | Teoria | Simulação ajustada | Modelos dos fabricantes | Diferença | Comentário |
|---|---|---|---|---|---|
| Vo média (V) | 12,04 | 12,060 | 12,046 | −0,1 % | O TL431 da TI regula em 2,4956 V. O ajustado tinha transcondutância ideal (+16 mV). O oficial fica mais perto da teoria. |
| Vo pico a pico, chaveamento (mV) | 2,6 | 3,5 | 3,2 | −9 % | pós-filtro L2/C13 igual |
| Vds máx. (V) | 433,8 (grampo, Llk 2 %) | 421,7 | 416,5 | −1,2 % | UF4007 da Vishay com T<sub>T</sub> = 185 ns: parte da energia volta ao dreno na recuperação |
| Ip pico (A) | 2,12 | 2,063 | 2,048 | −0,7 % | |
| Ip eficaz (A) | 0,456 | 0,447 | 0,453 | +1,3 % | |
| Is pico (A) | 12,5 | 13,4 | 15,7 | +17 % | Pico curto de oscilação no início da condução do D1: C<sub>j</sub> do modelo ST (2 × 776 pF) com a dispersão do secundário (fig. 10) |
| Is eficaz (A) | 5,37 | 4,83 | 4,85 | +0,4 % | o aquecimento do D1 não muda |
| Tensão reversa do D1 (V) | 62,8 (sem oscilação) | 74,7 | 75,6 | +1,2 % | 50 % dos 150 V |
| VCC média (V) | 14,9 | 15,52 | 15,54 | 0 % | |
| VCOMP média (V) | não calculada | 3,21 | 3,22 | 0 % | |
| Pin (W) | 43,4 | 43,01 | 43,17 | +0,4 % | |
| Po (W) | 36,0 | 36,36 | 36,28 | −0,2 % | |
| Rendimento | 83,0 % | 84,5 % | 84,0 % | −0,5 p.p. | |
| P MOSFET (W) | 1,14 | 0,75 | 0,73 | −3 % | mesmo modelo do Q1; diferença de forma de onda do grampo |
| P diodo D1 (W) | 2,03 | 1,97 | 2,05 | +4 % | VF do modelo ST um pouco maior, igual à teoria |
| P grampo RCD (W) | 1,99 (Llk 2 %, Vc fixo) | 1,32 | 1,17 | −11 % | recuperação do UF4007 (ver Vds) |
| f<sub>sw</sub> (kHz) | 64,72 | 64,7 | 64,72 | 0 % | |
| Vbulk mín. / máx. (V) | 300,3 / 307,5 | 298,7 / 307,3 | 298,3 / 307,1 | 0 % | ponte Vishay GBU4M |

### 264 V~ / 60 Hz, 4 Ω

| Grandeza | Teoria | Ajustada | Fabricantes | Dif. | Comentário |
|---|---|---|---|---|---|
| Vo (V) | 12,04 | 12,060 | 12,046 | −0,1 % | |
| Vds máx. (V) | 497,3 | 481,5 | 476,4 | −1,1 % | 73 % de 650 V |
| Ip pico / eficaz (A) | 2,12 / 0,414 | 2,054 / 0,409 | 2,042 / 0,415 | −0,6 / +1,5 % | |
| Is pico / eficaz (A) | 12,5 / 5,37 | 13,3 / 4,83 | 15,4 / 4,85 | +16 / +0,4 % | como a 220 V |
| Tensão reversa do D1 (V) | 73,6 | 87,2 | 88,7 | +1,7 % | 59 % de 150 V |
| Pin / Po (W) | 43,5 / 36,0 | 43,33 / 36,36 | 43,51 / 36,28 | +0,4 / −0,2 % | |
| Rendimento | 82,7 % | 83,9 % | 83,4 % | −0,5 p.p. | |
| P MOSFET / D1 / grampo (W) | 1,14 / 2,03 / 1,99 | 0,93 / 1,97 / 1,26 | 0,91 / 2,05 / 1,12 | −2 / +4 / −11 % | |

### 90 V~ / 50 Hz, 4 Ω

| Grandeza | Teoria | Ajustada | Fabricantes | Dif. | Comentário |
|---|---|---|---|---|---|
| Vo (V) | 12,04 | 12,059 | 12,047 | −0,1 % | |
| Vbulk mín. / máx. (V) | 104,1 / 124,0 | 103,7 / 124,2 | 103,4 / 123,9 | −0,3 % | fig. 07 |
| Vds máx. (V) | 238,7 | 246,3 | 240,8 | −2,2 % | |
| Ip pico (A) | 2,12 | 2,052 | 2,04 | −0,6 % | A `.meas` dá 2,42 A, mas é um pico de uma amostra no desligamento; a rampa chega a 2,04 A |
| Ip eficaz (A) | 0,773 | 0,717 | 0,724 | +1,0 % | |
| Is pico / eficaz (A) | 12,5 / 5,37 | 13,7 / 4,83 | 16,5 / 4,86 | +21 / +0,7 % | |
| Pin (W) / rendimento | 44,0 / 81,9 % | 44,37 / 81,9 % | 44,51 / 81,5 % | +0,3 % / −0,4 p.p. | |
| P MOSFET / D1 / grampo (W) | 0,97 / 2,03 / 1,99 | 0,48 / 1,97 / 1,52 | 0,48 / 2,06 / 1,34 | 0 / +5 / −12 % | |

### 264 V~, carga leve 5 % (80 Ω)

| Grandeza | Teoria | Ajustada | Fabricantes | Comentário |
|---|---|---|---|---|
| Vo (V) | 12,04 | 12,058 | 12,047 | |
| VCC (V) | 11,0 (I<sub>CC</sub> típico) | 11,85 | 12,21 | O C5 (220 µF) acomoda devagar; os dois casos acima de 10,7 V |
| VCOMP (V) | não calculada | 1,647 | 1,647 | |
| Ip pico (A) | 0,47 (5 %) | 0,544 | 0,557 | |
| Pin / Po (W) | não calculado | 4,45 / 1,82 | 4,58 / 1,81 | grampo e partida dominam as perdas |
| P grampo (W) | não calculada | 0,59 | 0,59 | |

### Partida a 90 V~ (carga plena; começa com o C1 carregado e VCC = 8,45 V, logo após o UVLO ligar)

| Grandeza | Teoria | Ajustada | Fabricantes | Comentário |
|---|---|---|---|---|
| VCC mínima na partida (V) | > 7,6 (UVLO desliga) | 8,30 | 8,34 | o C5 segura o VCC até o auxiliar assumir (fig. 06) |
| Tempo até Vo = 11,4 V (ms) | não calculado | não medido | 5,4 | sem sobressinal; Vo máx. = 12,04 V |
| Ip pico na partida (A) | 2,9 a 3,7 (limite 1 V / 0,34 Ω) | 3,06 | 3,09 | limite de corrente do UC3845 |
| Vds máx. na partida (V) | não calculada | 274,9 | 257,8 | |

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
Outro lote do LTspice rodava ao mesmo tempo na máquina.

| Caso | Tempo simulado | Tempo de execução |
|---|---|---|
| 220 V / 100 % | 21,7 ms | 46 s |
| 90 V / 100 % | 25 ms | 60 s |
| 264 V / 100 % | 21,7 ms | 45 s |
| 264 V / 5 % | 26,7 ms | 36 s |
| partida 90 V | 25 ms | 66 s |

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
   - Tensões, correntes eficazes, perdas e rendimento ficam dentro de 0,5 % a 5 %.
   - A saída regula em 12,05 V nos três extremos de rede e com 5 % de carga.
   - A f<sub>sw</sub> fica em 64,7 kHz, em MCD em todos os casos.
2. **As diferenças vêm dos modelos dos diodos.**
   - O Schottky da ST tem C<sub>j</sub> maior: aparece um pico de corrente curto e oscilante no início da condução do D1, com Is pico +17 %.
     A corrente eficaz e a perda praticamente não mudam: P(D1) +4 %, igual à teoria.
   - O UF4007 da Vishay tem recuperação reversa de 185 ns: o pico de dreno cai 5 V e a perda no grampo cai 11 %.
   - O TL431 da TI regula em 12,046 V, mais perto da teoria (12,044 V) que o modelo ajustado (12,060 V).
3. **Nenhuma decisão de projeto muda.**
   - O pior Vds continua em 476 V, 73 % dos 650 V do STF13N65M2. O pico de partida também fica abaixo do de regime.
   - A tensão reversa do D1 fica em 89 V, 59 % de 150 V.
   - O R5//R6 dissipa menos do que o previsto: 1,1-1,3 W contra 1,99 W.
   - O VCC fica acima de 12 V com carga leve e não cai abaixo de 8,3 V na partida.
   - O dissipador do D1 (FK 224) foi dimensionado para 2,03 W; o modelo ST dá 2,05 W, praticamente o mesmo.
   - Na bancada, vale conferir a oscilação no início da condução do D1, que o RC R15/C9 amortece, com a ponta no TP10/anodo do D1.
4. **Limitação**: o MOSFET e o UC3845 oficiais não convergiram no circuito completo do LTspice.
   Por isso essas duas peças continuam com os modelos ajustados do datasheet, e essa parte do resultado não é uma verificação independente.
   O UC3845 oficial da TI foi conferido sozinho: UVLO, frequência e ciclo máximo iguais ao modelo ajustado.
