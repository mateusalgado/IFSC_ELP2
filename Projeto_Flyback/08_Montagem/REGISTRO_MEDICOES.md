# Registro de medições do protótipo – revisão B1 (Possibilidade II)

Preencher **durante** os ensaios, na ordem do `GUIA_MONTAGEM.md`. Cada linha tem a referência de cálculo [C] e de simulação [S] já preenchida pela revisão B1 (simulações de 28/11/2026); a coluna **[M]** é a medição física (instrumento, escala e condição anotados). Ao final, copiar os valores para `medicoes.json` (modelo em `medicoes.template.json`) — a revisão C do relatório lê esse arquivo. Nada aqui foi medido ainda: todas as células [M] estão vazias.

> Valores da revisão B1: T1 no **E-30/15/14 com 30/5/7 espiras** e entreferro total de 0,46 mm (um T1 enrolado num E-30/15/7 deve ser refeito antes de qualquer medição), PCI de **face simples** (os Gerbers de 2 camadas estão superados), D1 STPS20150CT, R13 = 47 Ω, dissipadores Fischer FK 224.

> **Valores esperados e curvas de referência (30/11/2026):** `03_Simulacao/ltspice_real/CADERNO_MEDICOES.md` traz, por componente, a captura da curva no LTspice (modelos dos fabricantes), o valor de cálculo, o simulado e o ponto de teste onde medir, com a coluna da bancada em branco. A última tabela do caderno dá os valores esperados nos 14 pontos de regime da seção 3 deste registro. Na bancada, salvar a tela do osciloscópio com a mesma escala de tempo da captura correspondente (5 µs/div nas formas de onda de chaveamento, 2 ms/div no ciclo da rede).

Identificação: data ____/____/2026 · bancada ____________ · responsável ____________ · instrumentos (modelo/série): osciloscópio ________ sonda diferencial ________ multímetro ________ wattímetro ________ LCR ________ carga ________

## 0. Divergências de montagem em relação à BOM B1

| Ref. | Previsto (BOM B1) | Montado | Motivo |
|---|---|---|---|
| | | | |

## 1. Transformador T1 (antes de montar na placa) – guia §3

| Ensaio | Aceite | T1 nº 1 [M] | T1 nº 2 [M] | Instrumento / condição |
|---|---|---|---|---|
| Espiras N<sub>p</sub> / N<sub>s</sub> / N<sub>aux</sub> (contagem ao enrolar) | 30 (15 + 15) / 5 (5 × 23 AWG) / 7 | | | |
| L<sub>p</sub> (pinos 1–3) | 269–329 µH (299 ± 10 %) | | | LCR, ___ kHz |
| L<sub>lk</sub> (1–3 com 6/7 curto a 9/10) | < 9 µH | | | |
| Relação 30:5 (5 V / 10 kHz em 1–3 → 6/7–9/10) | 0,83 V ± 5 %, mesma polaridade | | | |
| Relação 30:7 (→ 4–5) | 1,17 V ± 5 % | | | |
| Isolação prim–sec (500 V) | ≥ 100 MΩ | | | |
| Saturação a frio (pulso em 1–3) | rampa reta até ≥ 3,8 A | | | |
| Saturação a quente (núcleo a 80–100 °C, rampa direto até ≥ 3,8 A) | rampa reta até ≥ 3,8 A; se curvar abaixo de 3,7 A → R9/R10 de 0,68 para 0,75 Ω | | | T núcleo: ___ °C |
| Entreferro final / A<sub>L</sub> | espaçador 0,23 mm (ou ≈ 0,5 mm só na central) / ≈ 333 nH/esp² | | | |

## 2. Placa de face simples e blocos 1 e 2 – guia §4

| Grandeza | Aceite | [M] | Condição |
|---|---|---|---|
| Inspeção da corrosão (trilhas, ilhas ≥ 2 mm, furos) | sem trilha aberta ou em curto | | lupa / multímetro |
| Fendas de isolação sob Y1 + T1 e sob o opto | abertas, 1,2 mm, sem rebarba | | |
| Jumpers de fio W1…Wn (lista em `04_KiCad/rotas.json`) | todos no lugar, continuidade OK | | nº de jumpers: ____ |
| Isolação aba de D1 ↔ dissipador HS2 | sem continuidade (MΩ) | | multímetro |
| V<sub>bulk</sub> (TP1–TP9) em 127 V, bloco 1 | ≈ 175 V | | isolador + variac |
| VREF (TP6) com 15 V em TP5 | 5,0 V | | fonte de bancada |
| Dente de serra pino 4 | 1,2–2,8 V, ≈ 130 kHz | | |
| Saída pino 6 | ≈ 13 V, 65 kHz, D ≤ 48 % | | |
| Consumo do CI | 15–20 mA | | |
| Gate (TP4) com Q1 | bordas limpas, sem oscilação | | |
| Bloco 3: V<sub>o</sub> em 40–60 VAC, 40 Ω | 12 V regulando | | |

## 3. Regime permanente – guia §5.1 (carga 100 % = 4 Ω; 50 % = 8 Ω; 10 % = 40 Ω; 5 % = 80 Ω)

| V<sub>ac</sub> | carga | V<sub>o</sub> [M] (V) | ΔV<sub>o</sub> chav. [M] (mV) | excursão total [M] (mV) | I<sub>p</sub> [M] (A, TP3÷0,34) | V<sub>ds</sub> máx [M] (V, dif.) | V<sub>rev</sub> D1 [M] (V) | VCC [M] (V) | P<sub>in</sub> [M] (W) | η [M] (%) | V<sub>bulk</sub> mín [M] (V) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 90 | 5 % | | | | | | | | | | |
| 90 | 10 % | | | | | | | | | | |
| 90 | 50 % | | | | | | | | | | |
| 90 | 100 % | | | | | | | | | | |
| 127 | 10 % | | | | | | | | | | |
| 127 | 50 % | | | | | | | | | | |
| 127 | 100 % | | | | | | | | | | |
| 220 | 10 % | | | | | | | | | | |
| 220 | 50 % | | | | | | | | | | |
| 220 | 100 % | | | | | | | | | | |
| 264 | 5 % | | | | | | | | | | |
| 264 | 10 % | | | | | | | | | | |
| 264 | 50 % | | | | | | | | | | |
| 264 | 100 % | | | | | | | | | | |

Referências B1 (plena carga, 90 / 127 / 220 / 264 V): V<sub>o</sub> **12,07 V** [S] em toda a faixa (12,04 V [C]); ondulação de chaveamento ≤ 6,8 mV / excursão total ≤ 9,9 mV [S]; I<sub>p</sub> 2,05–2,07 A [S] (2,12 A [C]); V<sub>ds</sub> 248 / 298 / 423 / **483 V** [S] (261 / 313 / 445 / 507 V [C], grampo em 1,8·V<sub>r</sub>); V<sub>rev</sub> D1 38 / 47 / 74 / 86 V [S] (aceite ≤ 120 V); η 82,0 / 84,0 / 84,6 / 84,0 % [S] (calculado **81,6 / 82,8 / 82,9 / 82,4 %** [C]); VCC **16,2–16,4 V** a 100 %, **13,8–14,1 V** a 10 % e **≥ 12,2 V** a 5 % [S] (aceite > 9 V, sem hiccup); V<sub>bulk</sub> mín 104 V em 90 V/50 Hz [C].

Carga leve em 264 V (10 % e 5 %): VCC (TP5) **> 9 V** (S: ≥ 12,2 V; ≥ 11,4 V com I<sub>CC</sub> = 17 mA) — se ficar abaixo, R13 de 47 para 33 Ω e repetir o curto; pico de borda no CS (TP8) abaixo do nível de corte (S: pico de 0,097 V contra o nível de corte de 0,129 V em 10 % e 0,083 V em 5 %) — se houver pulsos truncados, C3 de 100 para 220 pF. VCC [M] 10 % ____ V / 5 % ____ V; pico CS [M] ____ V.

Formas de onda a salvar (PNG/CSV do osciloscópio, nome `osc_<Vac>V_<carga>pct_<sinal>.png`): dreno (TP2, diferencial), SW (TP3), V<sub>o</sub> AC acoplado (TP10), VCC (TP5) em 5 e 10 %, corrente da rede (sonda de corrente no cabo de fase) em 90 e 264 V plena carga.

## 4. Partida a frio – guia §5.2

| Grandeza | Aceite | 90 V [M] | 264 V [M] |
|---|---|---|---|
| Tempo até o UVLO (VCC chega a 8,4 V) | < 10 s (S: 7,3 / 1,05 s com I<sub>start</sub> máx.; C: 4,3 / 1,0 s) | | |
| V<sub>o</sub> ≥ 11,4 V após início do chaveamento | < 50 ms, sem sobretensão > 12,6 V (S: 8,7 / 8,6 ms) | | |
| V<sub>o</sub> máximo na partida | ≤ 12,6 V (S: 12,07 V) | | |
| V<sub>ds</sub> máx na partida | ≤ 552 V (85 %, transitório; S: **517 V** em 264 V); se passar → L<sub>lk</sub> alta, refazer o sanduíche | | |
| Pico de I<sub>p</sub> na partida | ≤ 3,8 A por < 1 ms (S: 3,06–3,69 A; limite do CI 2,65–3,73 A) | | |
| VCC mínimo após o UVLO | > 7,6 V (S: 8,3 V com I<sub>CC</sub> 11 mA; 8,28 V com 17 mA) | | |
| Energia no NTC (RT1 SL10 10003, 17 J) | partida a frio até 264 V~ (exige 10,5 J; 12,5 J com C1 +20 %); esperar ≈ 1,5 min entre desligar e religar | | |

## 5. Degraus de carga 50 ↔ 100 % – guia §5.3

| V<sub>ac</sub> | sentido | ΔV<sub>o</sub> [M] (mV) | retorno a ±1 % [M] (ms) | oscilação? | Referência B1 |
|---|---|---|---|---|---|
| 90 | 50 → 100 % | | | | −108 mV, não sai de ±1 % [S] |
| 90 | 100 → 50 % | | | | +108 mV [S] |
| 264 | 50 → 100 % | | | | −107 mV [S] |
| 264 | 100 → 50 % | | | | +108 mV [S] |

## 6. Térmico (após 30 min em 220 V / 3 A, T<sub>a</sub> = ____ °C)

| Componente | Previsto [C] (T<sub>a</sub> = 40 °C) | T medida [M] (°C) | Método |
|---|---|---|---|
| Q1 (dissipador FK 224, 18 °C/W) | 1,14 W → T<sub>j</sub> ≈ 67 °C (R<sub>θJC</sub> 5 °C/W); dissipador ≤ 70–80 °C | | |
| D1 (dissipador FK 224, com mica) | 2,08 W → T<sub>j</sub> ≈ 83 °C (mica + pasta 1,5 °C/W); dissipador ≤ 70–80 °C | | |
| Ponte BR1 | 0,67 W → T<sub>j</sub> ≈ 55 °C | | |
| R5 / R6 (grampo, 3 W em pé) | ≈ 1,0 W cada em regime | | |
| R15 (RC do diodo, 2 W) | ≤ 0,9 W (264 V); sem escurecer | | |
| T1 (núcleo / cobre) | ΔT ≈ 19 °C (0,82 W × 22,7 °C/W; aceite ΔT ≤ 40 °C) | | |
| L2 | ΔT ≤ 25 °C | | |
| C1, C10–C12 | < 60 °C; C1 frio (> 10 mm de R5/R6) | | |
| Rendimento em 220 V / 3 A (wattímetro) | esperado 83–84 % (S: 84,6 %; ≈ 83,5 % com núcleo e DCR do L2); meta interna de 85 % não atingida | | |

## 7. Curto-circuito – guia §5.4 (SÓ se liberado: saturação do T1 a quente conferida, isolador, 127 V → 220 V, 2 s, chave ≤ 50 mΩ; 264 V só se V<sub>ds</sub> na aplicação em 220 V ≤ 520 V)

| Grandeza | Limite de parada / referência | [M] 127 V | [M] 220 V | [M] 264 V (se liberado) |
|---|---|---|---|---|
| I<sub>p</sub> sustentada (TP3) | > 3,8 A → parar (S: 3,5 A) | | | |
| VCC cai abaixo de 8 V em ≤ 300 ms? | não cair → parar (S: **≈ 230 ms** até o UVLO em 220 V; C: 165 ms) | | | |
| Período do hiccup (desligado / ligado) | S: **127 ms desligado** em 220 V | | | |
| V<sub>ds</sub> máx na aplicação (sonda diferencial, disparo no curto) | ≤ 585 V (90 %); em 220 V ≤ 520 V libera o ensaio em 264 V (S, curto de 10 mΩ: 570 V em 220 V; 644 V em 264 V; 508 V em 264 V com curto de 50 mΩ) | | | |
| I<sub>p</sub> de pico na aplicação (TP3) | S, 10 mΩ: 8,2 A (220 V) / 8,6 A (264 V); 3,3 A com 50 mΩ; I<sub>DM</sub> 40 A | | | |
| Temperatura de D1 após 30 s de curto | < 100 °C | | | |
| Religamento ao remover o curto | sim, sem sobretensão (S: V<sub>o</sub> volta a 12,06 V) | | | |

## 8. Ocorrências e diagnósticos (guia §6)

| Data/hora | Sintoma | Causa encontrada | Ação |
|---|---|---|---|
| | | | |
