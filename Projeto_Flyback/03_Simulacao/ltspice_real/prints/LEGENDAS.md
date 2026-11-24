# Legendas das figuras (simulação LTspice "como o real")

Todas as figuras saem dos esquemáticos `03_Simulacao/ltspice_real/flyback_real_*.asc`.
O circuito é o mesmo do KiCad, com os mesmos componentes e pontos de teste, e usa os modelos SPICE dos fabricantes onde eles funcionam no circuito completo.
Os nomes entre colchetes são os pontos de teste da placa.

As figuras `01` a `09` imitam a janela de formas de onda do LTspice: painéis empilhados, fundo preto e o nome do traço acima de cada painel.
Elas são desenhadas por `prints_ltspice.py` a partir dos `.raw` gravados pelo LTspice, com os mesmos dados que o LTspice mostraria.
Não são capturas de tela.
As figuras `a` a `f` mostram os mesmos sinais no estilo de tela de osciloscópio, com escala por divisão (`plota_real.py`).

| Arquivo | Legenda sugerida |
|---|---|
| `00_esquema_220V.png` | Esquemático LTspice da fonte, com os mesmos componentes e redes da placa (KiCad), organizado nos blocos da placa e com os pontos de teste TP1 a TP11. |
| `01_vds_ip_220V.png` | Tensão de dreno do Q1 (TP2), tensão do grampo RCD e do C1 (TP1), corrente do primário do T1 e corrente de dreno a 220 V~ e carga de 3 A. A corrente sobe em rampa até cerca de 2,1 A e a tensão fica no platô de reflexão (bulk + n·Vo). Depois do desmagnetizar aparece a oscilação de MCD entre Lp e a capacitância do dreno. |
| `02_vds_ip_264V.png` | Os mesmos sinais a 264 V~: a tensão máxima de dreno chega a cerca de 476 V, 73 % dos 650 V do STF13N65M2. |
| `03_gate_cs_220V.png` | Comando do gate (TP4) e saída do U1 (pino 6). Embaixo, a tensão no resistor de sensoriamento antes (TP3, SW) e depois (TP8, CS) do filtro R11/C3. O pico de borda na entrada em condução (descarga das capacitâncias) aparece em SW e fica bem atenuado em CS, sem desligar o MOSFET antes da hora. |
| `04_diodo_d1_220V.png` | Corrente e tensão no diodo de saída D1 (STPS20150CT, modelo ST). A corrente cai a zero antes do novo ciclo (modo descontínuo). A tensão reversa máxima é de cerca de 76 V em 150 V, com a oscilação amortecida pelo RC R15/C9. |
| `05_vo_ripple_220V.png` | Tensão de saída medida em TP10 contra TP11, tensão sobre C10-C12 (antes do pós-filtro L2/C13) e corrente na carga, ao longo de um ciclo da rede. |
| `06_partida_90V.png` | Partida a 90 V~ com carga plena, a partir do instante em que o UVLO liga. A saída chega a 11,4 V em cerca de 5 ms, sem sobressinal. O VCC desce pouco, de 8,45 para 8,34 V, até o enrolamento auxiliar assumir. O COMP satura em 6 V e o pico de corrente do primário fica limitado em 3,1 A. |
| `07_bulk_90V.png` | Tensão no capacitor de entrada C1 (TP1) e corrente da rede a 90 V~ / 50 Hz e carga plena: ondulação de cerca de 20 V, com mínimo de 103 V. |
| `08_carga_leve_264V.png` | Operação com 5 % de carga a 264 V~: pulsos curtos, COMP em cerca de 1,65 V e VCC de 12 V mantido pelo auxiliar. |
| `09_malha_220V.png` | Malha de realimentação a 220 V~: COMP (TP7), tensão no REF do TL431 (2,496 V) e catodo do TL431 / anodo do LED do opto, todos medidos contra o SGND. |
| `10_comparacao_modelos.png` | Comparação entre os modelos dos fabricantes (linha contínua) e o modelo ajustado de `gera_netlist.py` (tracejado): tensão de dreno, corrente do primário e corrente do secundário refletida (Is·Ns/Np), a 220 e 264 V~. |
| `a_dreno_corrente_primario.png` | Estilo osciloscópio: dreno (TP2) e corrente do primário a 220 e 264 V~ (5 µs/div). |
| `b_gate_cs_leading_edge.png` | Estilo osciloscópio: gate, CS e SW; à direita, zoom na entrada em condução (50 ns/div). |
| `c_diodo_saida_dcm.png` | Estilo osciloscópio: corrente e tensão do D1 a 220 e 264 V~. |
| `d_vo_ripple_e_partida.png` | Estilo osciloscópio: ondulação de saída (acoplamento AC) e partida a 90 V~. |
| `e_vcc_partida_uvlo.png` | Estilo osciloscópio: VCC e gate na partida, com os limiares de UVLO (8,4 / 7,6 V). |
| `f_bulk_90V.png` | Estilo osciloscópio: tensão no C1 e corrente de rede a 90 V~. |

Nota para o texto do relatório: nesta simulação, o Q1 (STF13N65M2) e o U1 (UC3845BN) usam os nossos modelos ajustados.
Eles são os mesmos da simulação principal, embalados como subcircuito de uma peça.
Os modelos oficiais da ST (MOSFET) e da TI (UCC28C45, equivalente do UC3845) funcionam sozinhos, mas no circuito completo o LTspice diverge ou trava; os detalhes estão em `COMPARACAO.md`.
As demais peças usam os modelos dos fabricantes: D1 (ST), D2, D4 e BR1 (Vishay), U2 (TI), D3 e U3 (biblioteca do LTspice).
