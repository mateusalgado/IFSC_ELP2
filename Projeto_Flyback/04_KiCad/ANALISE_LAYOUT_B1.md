# Análise do layout da PCI — face simples (23/11/2026)

> **Rev. B5 (14/12/2026):** o L2 passou a ser um toroide de 21 × 7 mm enrolado à mão, em pé, e o R16 ficou em pé; o resto é a B4. Ver a seção "Rev. B5" no fim.
>
> **Rev. B4 (09/12/2026):** o U1 subiu para logo abaixo de R7/D3 (PWM de 28,6 para 22,4 mm) e os componentes do controle foram redistribuídos; 1 jumper (W1). Ver as seções "Rev. B3" e "Rev. B4" no fim; as seções 1 a 5 descrevem a B1.

Placa de **face simples** em fenolite FR-2 1,6 mm, cobre de 35 µm só na face inferior (B.Cu), componentes PTH na face superior, **110 × 100 mm**, sem máscara de solda (estanhar ou envernizar depois da corrosão).

| Verificação | Resultado |
|---|---|
| DRC do KiCad (`drc_B1.json`, regras IPC-2221B B2) | **0 erros, 0 ligações não conectadas** (178 avisos de serigrafia/biblioteca, sem efeito elétrico) |
| Paridade com o esquemático (`drc_B1_paridade.json`) | só os 7 jumpers W1–W7 aparecem como "a mais" — são fio, não componente elétrico |
| Ensaio de cobertura das regras (`utils/testa_regras.py`) | as 8 regras disparam com violações deliberadas (HV, DRAIN, MV, primário×secundário, face simples, larguras, borda) |
| Medidas do layout (`mede_layout.py` → `medidas_layout.json`) | todas as distâncias ≥ o mínimo da classe |

Fluxo reprodutível: `gera_sch.py` → `kicad-cli sch erc / export netlist` → `utils/fp_info.py` → `placement.py` (+ `otimiza_placement.py`) → `router_1f.py` → `exporta_fab.py` (PCI, DRC, Gerbers, imagens, medidas) → `utils/testa_regras.py`.

## 1. Pedidos de revisão e como foram atendidos

| Pedido | Solução adotada |
|---|---|
| **Sem malha de terra na potência; transistor perto do sinal** | Potência (entrada, barramento, chave, saída) só com trilhas largas em estrela. Malha de cobre **apenas** sob o bloco de controle (UC3845 e desacoplamentos) e sob a realimentação (TL431 e divisor). O terra de potência é proibido dentro dessas malhas pelo roteador. Q1 fica entre o barramento e o controle, com gate e sensor de corrente descendo direto para o UC3845. |
| **Excesso de jumpers** | O roteador de face simples só usa jumper como último recurso: em sinal de baixa tensão e baixa corrente, quando o desvio economizado passa de 30 mm ou não há caminho. Resultado: **7 jumpers de fio** (lista na seção 5). Nenhum em alta tensão, dreno, gate, sensor de corrente ou potência do secundário. |
| **Placa de face simples, ~10 × 10 cm** | 110 × 100 mm. Reduzir para 100 × 100 mm não cabe sem violar as distâncias de alta tensão: a coluna de entrada precisa de duas fileiras (~25 mm) e ainda há a barreira de 6,4 mm, os dois dissipadores FK 224 (25 mm cada) e C1 Ø18 mm. |
| **Capacitores: todos cerâmicos?** | Não. Cada tecnologia segue a função (tabela no relatório, seção 4.12): eletrolíticos no barramento, na saída e no VCC; filme X2 entre linhas; cerâmico Y1 entre primário e secundário; filme PP no grampo e no RC do diodo; filme poliéster no compensador; cerâmico C0G no oscilador, no filtro do CS e no COMP; X7R nos desacoplamentos. |
| **Distâncias IPC-2221 entre trilhas e entre trilha e terra** | IPC-2221B, tabela 6-1, coluna B2 (condutor externo sem revestimento): 0,4 mm para sinais (a norma pede 0,1 mm; 0,4 pelo processo), 0,6 mm até 100 V, 2,5 mm de 301 a 500 V, 2,8 mm no dreno (560 V) e 6,4 mm entre primário e secundário (IEC 62368-1, isolação reforçada). O roteador usa 0,1 mm de folga sobre esses valores e o DRC confere. |

## 2. Localização dos circuitos (fluxo da esquerda para a direita)

| Bloco | Posição na placa | Critério |
|---|---|---|
| Entrada (J1, F1, RT1, RV1, CX1, R1/R2, L1, CX2) | coluna esquerda, de baixo para cima | linha de fase (L) e neutro (N) paralelas, sem cruzar; o borne fica na borda |
| Ponte BR1 e capacitor C1 | canto superior esquerdo | + da ponte e de C1 no tronco BULK; − na estrela de potência |
| Grampo RCD (D2, R5, R6, C2) | acima do tronco BULK, junto ao T1 | laço do grampo curto: T1.1 → R/C → D2 → T1.3 |
| Q1 + dissipador HS1 | entre C1 e T1 | dreno até T1.3 em linha reta (13,9 mm) |
| Sensor R9/R10 e estrela (R10.2) | à esquerda de Q1 | fonte → Rsense → estrela, sob o dissipador |
| Controle (UC3845 e passivos) | abaixo de Q1/T1, com malha de terra de sinal | gate, driver e CS curtos, longe do dreno e do T1 |
| T1 sobre a barreira | centro (x = 74 mm), fenda de 1,2 mm entre as fileiras | primário à esquerda, secundário à direita |
| Y1 (CY1) | acima do T1, sobre a fenda | corrente de modo comum volta pelo caminho mais curto |
| Opto U3 | sobre a fenda inferior (x = 74 mm) | 8,6 mm entre as ilhas do LED e do transistor (LTV-817M de 400 mil) |
| D1 + HS2, RC R15/C9 | direita do T1, no alto | anodos alinhados com T1.10/T1.9; catodo sai por baixo do dissipador |
| Capacitores de saída, L2, C13, J2 | coluna direita | escada catodo × retorno; borne na borda |
| Realimentação (TL431, R16–R20, C14) | abaixo do secundário de potência, com malha de terra de sinal | retorno Kelvin no C13− |

## 3. Larguras e comprimentos medidos

| Rede | Comprimento total (mm) | Largura mín. (mm) | Observação |
|---|---|---|---|
| Dreno (T1.3–Q1–D2) | 29,8 | 1,2 | inclui o ramo do grampo; distância Q1–T1.3 de 13,9 mm |
| Fonte/SW (Q1–Rsense) | 32,8 | 1,2 | |
| Gate (Q1–R7/D3/R8) | 20,7 | 0,8 | |
| Driver (UC3845 OUT–R7/D3) | 14,5 | 0,8 | |
| CS (Rsense–R11–UC3845) | 14,6 | 0,5 | filtro de 1 kΩ / 100 pF junto ao CI |
| Terra de potência (BR1−, C1−, Rsense) | 25,2 | 1,5 | 1,5 mm só no pescoço junto à BR1 (2,0 mm no resto) |
| Barramento BULK | 109,7 | 1,5 | inclui a cadeia de partida e o Y1 |
| S2 do secundário | 38,1 | 1,4 | 1,4 mm só junto aos pinos do D1 (3,0 mm no resto) |
| Catodo do D1 (banco de saída) | 70,7 | 1,4 | idem |

Larguras pela IPC-2221 (condutor externo de 35 µm, elevação ≤ 20 °C). Os pescoços de 1,4–1,5 mm têm poucos milímetros, junto aos pinos de passo fixo.

## 4. Distâncias medidas por par de classes

| Par | Medido (mm) | Mínimo (mm) | Situação |
|---|---|---|---|
| Dreno × alta tensão | 2,96 | 2,80 | OK |
| Dreno × sinal | 3,02 | 2,80 | OK |
| Dreno × gate, saída dos pinos do TO-220 | 0,80 | 0,80 (área `pinos_Q1`) | OK: entre os próprios pinos o encapsulamento tem 0,54 mm; as trilhas saem a ≥ 0,8 mm e passam a 2,8 mm fora da área |
| Alta tensão × alta tensão | 2,59 | 2,50 | OK |
| Alta tensão × MV | 3,48 | 2,50 | OK |
| Alta tensão × sinal (BULK × malha de terra do controle, junto ao R3) | 2,50 | 2,50 | OK, no limite: medida exata com a geometria do KiCad (`SHAPE::Collide`); o `mede_layout.py` aproxima ilhas retangulares e dá 2,47 mm. O DRC confere a mesma regra e dá 0 erros |
| MV × sinal | 0,77–0,78 | 0,60 | OK |
| Sinal × sinal | 0,50 | 0,40 | OK |
| **Primário × secundário** | **7,50** | **6,40** | OK (com fendas de 1,2 mm sob Y1/T1 e sob o opto) |

## 5. Jumpers de fio (face de componentes, fio nu 0,6 mm rente à placa)

| Jumper | Rede | Comprimento | Por quê |
|---|---|---|---|
| W1 | VCC | 7,5 mm | o VCC cruza o retorno do auxiliar entre T1 e o UC3845 |
| W2 | COMP | 12,5 mm | o sinal do opto atravessa o terra de sinal até o pino 1 |
| W3 | COMP | 10,0 mm | idem, lado do pull-up R14 |
| W4 | VREF | 7,5 mm | VREF até R12/R14/C7 sobre o driver |
| W5 | PGND (sinal) | 7,5 mm | fecha a malha de terra do controle |
| W6 | PGND (sinal) | 10,0 mm | idem, lado do retorno do auxiliar |
| W7 | SGND (sinal) | 7,5 mm | terra da realimentação até o divisor |

São todos de baixa tensão e baixa corrente. É a topologia clássica do UC384x em face simples: o terra de sinal precisa alcançar o CI pelos dois lados, enquanto VCC, gate, CS e COMP entram por cima.

## 6. Pendências antes de fabricar

1. **Carretel do T1 (E-30/15/14):** o footprint usa um carretel horizontal de 12 pinos (6 + 6), fileiras a 23 mm e passo de 5 mm, conforme dados de distribuidor, sem desenho do fabricante. **Conferido em 10/12/2026 no carretel comprado:** 12 pinos, 23 mm entre as fileiras, 5 mm entre pinos, corpo plástico de 27 × 27 mm (a placa reserva 33 × 33 mm). O footprint fica como está. Só o diâmetro do pino não foi medido (furo de 1,2 mm).
2. **FK 224:** conferir a altura do furo M3 e se o TO-220 encosta na base. Q1 e D1 foram posicionados para encostar.
3. **D1:** a aba é o catodo (+12 V). Montar com mica e bucha no dissipador.

## Referências

- IPC-2221B, *Generic Standard on Printed Board Design*, tabela 6-1 (distâncias entre condutores, coluna B2) e seção 6.2 (largura × corrente).
- IEC 62368-1 (isolação reforçada, distância de escoamento e fendas) e IEC 60664-1 (ranhura ≥ 1 mm interrompe a linha de fuga).
- Aula 08 — Layout de PCI e DFM (laços de alta di/dt, terra em estrela, separação entre potência e sinal).
- Texas Instruments, UC3845 (SLUS223), seção "Layout"; Power Integrations AN-18 (layout de flyback).

## Rev. B2 (07/12/2026): peças da montagem do protótipo

- **C1 de 220 µF / 450 V, Ø 22 mm, passo 10 mm** (footprint `CP_Radial_D22.0mm_P10.00mm_SnapIn`, furo de 2 mm: serve para terminal de fio e snap-in). Para caber, a ponte BR1 foi 3 mm para a esquerda e o grampo (R5, R6, D2) 3 mm para a direita; o centro do C1 ficou em (32,6; 16,6) mm.
- Só as redes que tocam essas peças foram roteadas de novo (`reroteia_b2.py`: /DRAIN, /BULK, PGND_P, as duas fases CA da ponte e o nó do grampo). O resto da placa é o da B1.
- DRC: 0 erros, 0 não conectados; paridade com o esquemático só com os 7 jumpers de fio (W1–W7), como antes. ERC: 0 violações.
- Valores trocados no esquemático (sem mudar footprint): U1 UC3845AN, Q1 6R190P6, D1 MUR1020CT, D4 UF4007, BR1 GBU08L, RV1 07D431K, RT1 10D-11, C2 33 nF / 1600 V, C7 100 nF, CX2 68 nF X2, U3 PC817, R12 6,2 k, R16 9,1 k, R17 2,4 k, R18 22 k, R19 910 Ω. Lista completa e situação de cada peça: `08_Montagem/BOM_MONTAGEM_B2.md`.
- Os nomes dos arquivos de fabricação continuam `*_B1*` (gerbers, imagens, DRC); o carimbo da placa e o texto da serigrafia dizem rev. B2.

## Rev. B3 (08/12/2026): controle junto ao gate, um jumper e ilhas de passo alternativo

Versão para imprimir e corroer. As seções 1 a 5 descrevem a B1; o que mudou está aqui.

| Verificação (B3) | Resultado |
|---|---|
| DRC (`drc_B1.json`) | **0 erros, 0 não conectados** (162 avisos de serigrafia e biblioteca) |
| Paridade com o esquemático | só o jumper W1 "a mais" |
| ERC do esquemático (`erc.json`) | 0 violações |
| Menores distâncias (`medidas_layout.json`) | HV × HV 2,59 / 2,5 mm; HV × BT 2,58 / 2,5 mm; dreno × HV 2,96 / 2,8 mm; primário × secundário 6,70 / 6,4 mm |

**Bloco de controle refeito.** O UC3845 subiu e ficou deitado logo abaixo do MOSFET, com o pino 6 (OUT) na linha do gate:

| Medida | B2 | B3 |
|---|---|---|
| Q1.G → U1.6 em linha reta | ≈ 35 mm | 27,8 mm |
| Trilha do gate (/GATE) + trilha do driver (/DRV) | – | 17,5 + 7,9 mm, 0,8 mm de largura |
| C6 (desacoplamento) → U1.7 | 19,7 mm | 3,5 mm |
| Jumpers de fio | 7 (6 no primário) | **1** (W1, SGND da realimentação, 7,5 mm) |

- D3 e R7 ficam em pé sobre o tronco do gate e servem de ponte para o terra de sinal; C6 abraça o pino 6, entre os pinos 7 e 5.
- **D4 invertido**, encostado no T1 (anodo no pino 5); R13 logo abaixo e C5 à direita. R4 deitado (passo 12,7 mm) serve de ponte.
- R3 foi para junto do +BULK; o nó entre R3 e R4 desce por uma trilha de 0,8 mm em x = 70,4 mm, por baixo do T1, a 2,58 mm do terra de sinal.
- VCC, VREF e CS passam pelo canal de 5,2 mm entre as fileiras do DIP-8; o COMP contorna o bloco por baixo até o opto.
- Roteamento: `reroteia_parcial.py` refaz só as redes pedidas a partir de `rotas_B2_base.json`, com as trilhas traçadas a mão em `guia_controle.json` (o roteador automático não fechava essas redes sem jumper). O posicionamento novo está em `placement_otim.json`.

**Footprints que dependiam de medida** (`utils/fp_tolerantes.py` gera os arquivos em `fonte.pretty`):

| Peça | Footprint B3 | Aceita |
|---|---|---|
| L1 (choke, corpo 17 × 19 mm) | `Choke_CM_17x19_ilhas_largas` | ilhas de 4,0 × 5,1 mm em torno de 10 × 12,5 mm: pinos de 8 a 12 mm por 9,5 a 15,5 mm; contorno de 19,5 × 19,5 mm (o corpo cabe nos dois sentidos). Furar onde o pino cair |
| CX1 | `C_Rect_L18.0mm_W8.0mm_P15.00mm_ou_P22.50mm` | passo de 15 ou 22,5 mm (segunda ilha ligada por trilha) |
| CX2 | `C_Rect_L13.0mm_W6.0mm_P10.00mm_ou_P15.00mm` | passo de 10 ou 15 mm |
| C2 | `C_Rect_L18.0mm_W5.0mm_P15.00mm_ou_P20.00mm` | passo de 15 ou 20 mm; corpo de até 7 mm de espessura |

R1 e R2 (descarga do X2) foram para uma fileira entre o choke e o CX1; TP8 (CS) desceu para (34,6; 65,6) mm.

**Dissipadores.** HS1 (Q1) e HS2 (D1) continuam no lugar, com 27,4 × 9,7 mm reservados para cada FK 224 SA 220 (perfil U de 25 × 8,3 mm). Vizinhos do HS1: R9 e R10 à esquerda, D4 à direita e R8, D3 e R7 abaixo, todos fora do contorno. O footprint passou a `fonte:Dissipador_FK224_SA220`, igual ao da biblioteca mas com modelo 3D (o STEP da biblioteca não vem com o KiCad). O choke também ganhou modelo (`utils/modelos_3d.py`).

**L2 (pós-filtro, 3,3 µH).** O footprint radial de passo 5 mm fica. Para enrolar à mão, o núcleo previsto é o **T37-26** (pó de ferro, amarelo/branco): 11 espiras de 20 AWG em uma camada, montado em pé; 3,45 µH sem carga e ≈ 2,8 µH com 3 A, DCR ≈ 6 mΩ. É o único que cabe nos 12,3 mm entre C12 e J2 (cálculo em `02_Calculos/saida.py`).

**Impressão.** `imagens/pcb_B1_impressao_A4.pdf` (gerado por `imprime_placa.py`) tem três folhas A4 em escala 1:1, cada uma com uma barra de 100 mm para conferir a escala: (1) cobre para transferência térmica, **sem espelhar**, em duas cópias; (2) cobre visto pelo lado do cobre; (3) lado dos componentes. A imagem `pcb_B1_transferencia` das revisões anteriores saía espelhada, o que daria a placa invertida na transferência térmica; agora sai na vista de cima.

**Pendências antes de corroer:** as da seção 6 (FK 224, mica do D1; o carretel do T1 foi conferido em 10/12) e conferir com o multímetro que cada enrolamento do L1 fica no sentido de 12,5 mm.

## Rev. B4 (09/12/2026): U1 logo abaixo de R7/D3 e controle redistribuído

O gate do Q1 passou a sair para **oeste**, por baixo da parede do dissipador (a trilha fica na face inferior), e não mais para o sul. R7 e D3 ficam deitados lado a lado ao lado do dissipador, e o U1 imediatamente abaixo deles. Esquemático sem mudança de ligação: só o footprint do R8 mudou (em pé, passo 2,54 mm).

| Medida | B3 | B4 |
|---|---|---|
| Q1.G → U1.6 (OUT), linha reta | 27,8 mm | **19,0 mm** |
| Caminho do PWM, U1.6 → R7 → gate (trilhas + corpo do R7) | 28,6 mm | **22,4 mm** |
| Trilha do gate, de Q1.G até o R7 | 13,1 mm | 8,3 mm |
| Estrela (R10.2) → U1.5 (GND), linha reta | 33,3 mm | 22,1 mm |
| C6 → U1.7 (VCC) | 3,5 mm | 3,5 mm |
| Trilha /SW (fonte do Q1, sensor, R8, R11) | 30,6 mm | 19,2 mm |
| Trilha /CS (R11 → C3 → pino 3) | 23,5 mm | 37,8 mm |
| Jumpers de fio | 1 (W1, secundário) | 1 (W1, secundário) |
| DRC / ERC | 0 erros / 0 violações | 0 erros / 0 violações |

Distâncias entre classes iguais às da B3 (HV × HV 2,59/2,5 mm; HV × LV 2,58/2,5; DRAIN × HV 2,96/2,8; primário × secundário 6,70/6,4).

Como ficou o bloco:

- **PWM:** U1.6 → 6,5 mm de trilha → R7 (deitado, 7,62 mm) → 8,3 mm de trilha → gate. O C6 fica em ponte sobre essa trilha, com uma ilha em cima do pino 7 e a outra em cima do pino 5, como na B3.
- **R8 (10 kΩ, gate–fonte):** em pé, furos a 2,54 mm, entre o R7 e o D3. O corpo vai no furo de baixo (lado do gate).
- **R11 (1 kΩ do filtro de CS):** saiu de perto do U1 e foi para junto de R9/R10 (R11.2 a 6 mm do R10.1). O terra de sinal passa por baixo do corpo dele. Por isso a trilha /CS ficou mais longa (37,8 mm); ela corre ao lado da trilha de terra, longe do dreno, e o C3 está colado nos pinos 3 e 2 do U1.
- **Terra de sinal:** estrela (R10.2) → TP9 → por baixo do R11 → por baixo de D3 e R7 → C6 → pino 5. A ilha de terra de sinal agora cobre também a região de R7/D3.
- **Em volta do U1:** C7 e R14 a oeste (VREF e COMP), C4 a leste (RC), C3 e C8 ao sul, R12 e TP6 a sudeste. R13, D4, C5, R4, TP5 e TP7 não se moveram.
- **Pontos de teste:** TP3 (SW) ao norte do R9, TP4 (gate) na ponta do barramento do gate, TP8 (CS) na trilha de CS, TP9 (terra) ao lado da estrela.

O que limita encurtar mais o PWM: o dissipador do Q1 ocupa até y = 48,7 mm a leste de x = 44 mm (nada com corpo cabe ali) e o próprio R7 tem 7,62 mm entre furos.

Montagem: o corpo do R7 fica a 0,6 mm da parede do dissipador HS1. Soldar o R7 antes de fixar o dissipador.

## Rev. B5 (14/12/2026): L2 enrolado em toroide de 21 × 7 mm

O L2 (3,3 µH do pós-filtro) passa a ser enrolado no toroide em mãos: pó de ferro −26 (amarelo com uma face branca), 21 × 7 mm, tamanho T80. Só o canto da saída mudou; primário, controle e o resto do secundário são os da B4.

| Item | B4 | B5 |
|---|---|---|
| L2 | radial Ø 9,5 mm, passo 5 mm | toroide T80-26, **9 espiras de 20 AWG**, em pé (`fonte:L_Toroide_T80_em_pe_P5.00mm`) |
| Ilhas do L2 | (104,5; 76) e (104,5; 81) mm | as mesmas |
| R16 (9,1 kΩ) | deitado, abaixo do U2 | **em pé**, furos a 2,54 mm, ao lado do U2 |
| DRC / ERC | 0 erros / 0 violações | 0 erros / 0 violações |
| Jumpers de fio | 1 (W1) | 1 (W1) |

- **Indutância (`02_Calculos/saida.py`):** 9 espiras dão 3,7 µH sem carga e ≈ 3,6 µH com 3 A; DCR ≈ 8 mΩ. Com 8 espiras ficaria em 2,8 µH e com 10 em 4,4 µH, ainda dentro da faixa de 2,2 a 4,7 µH.
- **Posição:** o toroide fica em pé e atravessado, entre o C12 e o borne J2, do R19 até a borda direita. A placa reserva 23,5 × 9,5 mm (com o fio ele mede cerca de 22 × 8,5 mm). O centro fica 6,5 mm à esquerda dos dois furos; uma ponta do fio sai por cada face do núcleo e desce para o furo do seu lado.
- **Por baixo dele** passam só os terminais de baixo do R17 e do R19 e o jumper W1, que são baixos; a parte redonda do toroide já está a mais de 1,8 mm da placa nesses pontos. O R16 deitado ficava no caminho e por isso foi para pé, com o corpo no furo da direita (lado do +12 V).
- **Trilhas:** a do +12 V ganhou um ramo de 0,8 mm até o R16; nenhuma outra mudou (`guia_controle.json`, rede /VO).
- **Montagem:** soldar R17, R19, R16 e o jumper W1 antes do toroide. Prender o toroide com uma gota de cola quente ou silicone, porque só os dois fios o seguram.
- **Fio:** dois fios 23 AWG em paralelo (o mesmo do T1) têm a mesma seção de um 20 AWG e servem no lugar dele.
