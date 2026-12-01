# Verificação técnica da rev. B1 — fonte flyback 12 V / 3 A (UC3845BN)

> **Documento datado.** Esta verificação é de 23/11/2026 e mantém os números daquela rodada. Depois dela as simulações foram refeitas (28/11) e os cálculos auditados contra as Aulas (30/11): os valores atuais estão em `02_Calculos/resultados/VERIFICACAO_POR_BLOCO.md`, em `03_Simulacao/ltspice_real/COMPARACAO.md` e no relatório. Exemplos do que mudou: D1 com 2,08 W e T<sub>j</sub> ≈ 83 °C (aqui 2,03 W e 82 °C), V<sub>DS</sub> ≤ 483 V em regime (aqui 497 V com L<sub>lk</sub> 3 %, hoje 498 V), degraus de ±108 mV (aqui ±115 mV). Nenhuma peça mudou por causa dessas diferenças.

Data: 23/11/2026. Objetivo: decidir se o projeto rev. B1 está alinhado (cálculo ↔ simulação ↔ esquemático/BOM ↔ datasheets) e pronto para a montagem do protótipo (Possibilidade II do enunciado).

Base usada:

- Cálculos: `02_Calculos/resultados/*.json`.
- Simulação LTspice da B1: 25 casos em `ELP2_sim_runs/REV_B1/*.raw`, relidos por memmap com `verifica_b1.py` nesta pasta. Usei também as `.meas` de `runs/medidas.json`, `runs/transitorios.json` e `runs/curto_220V_*.json`.
- Esquemático: `04_KiCad/netlist.net`. BOM: `05_BOM_Custo/BOM.csv`.
- Datasheets: lista na seção 13.
- Método e critérios: Aulas 02, 03, 04C, 05 e 07 e o Enunciado.

Nenhum arquivo fora de `03_Simulacao/verificacao/` foi alterado.

> **Adendo (23/11/2026, noite) – T1 no núcleo disponível E-30/15/14.** Depois desta verificação o T1 foi refeito no **E-30/15/14**
> (Thornton NEE-30/15/14, A<sub>e</sub> = 122 mm², A<sub>mín</sub> ≈ 98 mm² estimada) com **30/5/7 espiras**, L<sub>p</sub> = 299 µH (o mesmo),
> n = 6,0, entreferro total 0,46 mm e B = 0,17 T nominal. Os 32 casos foram rodados de novo (`runs/medidas.json`, `.raw` em
> `ELP2_sim_runs/REV_B1`) e `verifica_b1.py`/`resumo_b1.py` foram refeitos com A<sub>e</sub> e A<sub>mín</sub> lidos de `trafo.json`
> (`verificacao_B1.json`). A seção 4 abaixo já traz os números novos. Efeito na ressalva de saturação: no limite máximo de corrente
> (3,73 A) B = 0,305 T na A<sub>e</sub> e **0,381 T na A<sub>mín</sub>** (antes 0,351 / 0,430 T), abaixo dos 0,39 T adotados a 100 °C, mas
> com só 2 % de folga sobre uma A<sub>mín</sub> estimada: o ensaio de saturação a quente continua obrigatório. O resto do circuito
> não mudou; as diferenças na simulação são pequenas (V<sub>ds</sub> 483 V em 264 V/100 %, VCC +0,6–0,8 V por causa de
> N<sub>aux</sub>/N<sub>s</sub> = 7/5, hiccup em 220 V com 231 ms até o UVLO e religamento em 418 ms; a janela do `curto_220V`
> passou a 460 ms para mostrar a recuperação). **O curto ideal em 264 V piorou um pouco: V<sub>ds</sub> = 643 V na aplicação
> (99 % de 650 V; antes 634 V)**, ressalva que continua tratada por procedimento (seção 9). Nas demais seções os valores de T1
> citados (53/9/12, A<sub>mín</sub> = 49 mm²) são os do E-30/15/7 e ficam como registro.

Legenda: **OK** = atende com margem. **ATENÇÃO** = atende no limite, depende de premissa não confirmada ou tem incoerência de documento. **FALHA** = não atende. A marca [não verificado] indica que o dado não foi conferido na fonte primária.

---

## 1. Veredito

### **PRONTO PARA MONTAR, COM RESSALVAS**

Em regime permanente, em toda a faixa de 90–264 V~ e 5–100 % de carga, todos os componentes de potência ficam dentro dos limites de datasheet. A margem é boa:

- **Q1:** V<sub>DS</sub> ≤ 497 V (76 % de 650 V); T<sub>j</sub> ≈ 67 °C.
- **D1:** V<sub>R</sub> ≤ 91 V (60 % de 150 V); T<sub>j</sub> ≈ 82 °C.
- **T1:** B = 0,19 T. Opera em MCD com 7,3 % de margem no pior caso (C1 −20 %, vale de 101 V).
- **Saída:** V<sub>o</sub> = 12,06 V em todos os casos, ondulação ≤ 8 mV. A malha é estável (degrau ±115 mV, sem oscilação). O hiccup no curto funciona.

Nenhuma peça da placa precisa mudar para começar a montar. As ressalvas são de três tipos:

1. **Falhas no curto-circuito e no limite de corrente:**
   - Ao aplicar o curto em 220 V, a simulação dá I<sub>p</sub> = 8,0 A e V<sub>DS</sub> = 562 V (86 %).
   - Em 264 V a estimativa é **≈ 630 V (97 %)**, sem margem.
   - No limite de corrente, a densidade de fluxo na seção mínima do núcleo (A<sub>mín</sub> = 49 mm²) chega a **0,43 T**, acima dos 0,39 T adotados como B<sub>sat</sub> a 100 °C.

   Os dois pontos se resolvem com **procedimento de bancada**: ensaio de saturação a quente e curto primeiro em 127/220 V. Para o curto em 264 V, a liberação depende de uma simulação adicional com mitigação.
2. **Duas escolhas de compra** a acertar antes de pedir as peças: o rank de CTR do opto e a energia do NTC.
3. **Incoerências de documento** sem efeito na placa, listadas na seção 12.

A meta interna de rendimento de 85 % **não é atingida**: 83,0 % no cálculo e 83,5 % na simulação corrigida, em 220 V. Isso já está declarado em `requisitos.md`. O enunciado não fixa rendimento, então isso não impede a montagem.

---

## 2. Q1 — STF13N65M2 (650 V, TO-220FP) no dissipador FK 224

| Grandeza | Calculado | Simulado (caso) | Limite do componente (fonte) | Margem | Status |
|---|---|---|---|---|---|
| V<sub>DS</sub> pico em regime | 504 V (L<sub>lk</sub> 2 %), 522 V (3 %) | 481,5 V (264 V/100 %); 496,5 V (L<sub>lk</sub> 3 %, 264 V) | V<sub>(BR)DSS</sub> 650 V [DS-Q1]; critério ≤ 80 % = 520 V | 76 % de 650 V | **OK** |
| V<sub>DS</sub> na partida | 522 V (limite 3,73 A) | 517,4 V (partida 264 V, I<sub>p</sub> 3,69 A) | 520 V (80 %) | 79,6 % | **ATENÇÃO** (no limite do critério) |
| V<sub>DS</sub> na aplicação do curto | — | 561,9 V (curto 220 V: V<sub>bulk</sub> 301 V + grampo 260 V) | 650 V | 86 % | **ATENÇÃO** |
| V<sub>DS</sub> no curto em 264 V | — | **≈ 633 V** estimado (373 V + 260 V de grampo; caso não simulado) | 650 V | **97 %** | **ATENÇÃO** (sem margem; ver seção 9) |
| V<sub>DS</sub> sem snubber | — | 851 V (sem_snubber_264V) | 650 V | 131 % | confirma que o RCD é indispensável |
| I<sub>D</sub> pico | 2,12 A (regime); 3,73 A (limite) | 2,06 A (regime); 3,69 A (partida 264 V); 7,99 A (curto) | I<sub>DM</sub> 40 A [DS-Q1] | 20 % no curto | **OK** |
| I<sub>D</sub> eficaz | 0,81 A (94,6 V) | 0,711 A (bulk_min_90V) | I<sub>D</sub> 6,3 A a T<sub>C</sub> = 100 °C [DS-Q1] | 11 % | **OK** |
| V<sub>GS</sub> | V<sub>CC</sub> − 1,5 V ≈ 14 V | +14,2 V máx. (llk3 %); −4,3 V mín. (partida 264 V) | ±25 V [DS-Q1]; V<sub>GS(th)</sub> 2–4 V | 57 % | **OK** |
| Comutação | t<sub>f,ef</sub> = 24,5 ns; platô 5,0 V | subida de V<sub>DS</sub> 11 ns (90 V) a 27 ns (264 V). V<sub>GS</sub> com V<sub>DS</sub> a 50 % ≈ 2,6 V | Q<sub>gd</sub> 7 nC, Q<sub>g</sub> 17 nC [DS-Q1] | — | **OK** (ver nota 1) |
| Perdas | 1,14 W (264 V: cond. 0,15 + C<sub>oss</sub> 0,12 + desligamento 0,85) | 0,92 W (264 V/100 %: comut. 0,84 + cond. 0,08); 0,99 W (L<sub>lk</sub> 3 %); 1,00 W (partida 264 V); 0,48 W (90 V) | — | sim/calc = 0,81–0,88 | **OK** |
| T<sub>j</sub> (T<sub>a</sub> = 40 °C) | 66 °C (script, R<sub>θJC</sub> = 3,5) | 67 °C com 1,14 W e R<sub>θJC</sub> 5,0 + R<sub>θCS</sub> 1,0 + R<sub>θSA</sub> 18 °C/W; 77 °C com T<sub>a</sub> = 50 °C | T<sub>j,máx</sub> 150 °C [DS-Q1]; meta de projeto 125 °C | 58 °C abaixo da meta | **OK** |

Notas:

1. **Platô de Miller.** O modelo VDMOS desliga o canal antes de V<sub>DS</sub> subir: a corrente de 2 A carrega C<sub>oss</sub> a ≈ 12 V/ns. Por isso V<sub>GS</sub> com V<sub>DS</sub> a 50 % vale 2,6 V, e não os ≈ 5 V do datasheet. A perda de desligamento simulada (0,84 W) concorda com a calculada (0,85 W). A perda de ligamento por C<sub>oss</sub> (≈ 0,12 W) não aparece em V<sub>DS</sub>·I<sub>D</sub>, porque a descarga é interna ao componente. Somando esse valor, a simulação dá ≈ 1,04–1,11 W, perto dos 1,14 W calculados.
2. **R<sub>θJC</sub>.** O datasheet dá R<sub>θJC</sub> = **5 °C/W** (TO-220FP); o script usa 3,5. O efeito é +1,7 °C, irrelevante.
3. **R<sub>θSA</sub>.** O valor de 18 °C/W do FK 224 vem de distribuidor [não verificado]. Em convecção natural com ≈ 1 W de dissipação, o R<sub>θSA</sub> efetivo costuma ser maior. Com 25 °C/W, T<sub>j</sub> = 75 °C: continua OK.

## 3. D1 — STPS20150CT (2 × 10 A, 150 V), pernas em paralelo, com mica

| Grandeza | Calculado | Simulado (caso) | Limite (fonte) | Margem | Status |
|---|---|---|---|---|---|
| Tensão reversa de pico | 75 V | 90,6 V (L<sub>lk</sub> 3 %, 264 V); 87,3 V (264 V/100 %); 75 V (curto) | V<sub>RRM</sub> 150 V [DS-D1]; critério 80 % = 120 V | 60 % | **OK** |
| I<sub>F</sub> pico | 12,5 A | 13,7 A (90 V); 24,4 A (partida); 55,5 A (aplicação do curto, < 1 ms) | I<sub>FSM</sub> 180 A (10 ms) [DS-D1] | 31 % no curto | **OK** |
| I<sub>F</sub> médio | 3,0 A | 3,02 A; curto sustentado 11,5 A | I<sub>F(AV)</sub> 20 A por dispositivo | 15 % / 58 % | **OK** |
| I<sub>F</sub> eficaz | 5,37 A | 4,83 A; curto sustentado 14,6 A | I<sub>F(RMS)</sub> 30 A | 16 % / 49 % | **OK** |
| Perda | 2,03 W | 1,97 W (regime); 8,6 W no curto sustentado, por 208 ms até o UVLO | — | — | **OK** |
| T<sub>j</sub> (T<sub>a</sub> = 40 °C) | 80 °C (script, R<sub>θCS</sub> = 0,5, sem mica) | **82 °C** com R<sub>θJC</sub> 1,3 + R<sub>θCS</sub> 1,5 (mica + pasta) + R<sub>θSA</sub> 18; 92 °C com T<sub>a</sub> = 50 °C | T<sub>j,máx</sub> 175 °C; meta 125 °C | 43 °C abaixo da meta | **OK** (documento: R<sub>θCS</sub> da mica, item 12.4) |

No curto sustentado, a média de 8,6 W dura 208 ms. Depois vem o hiccup, com ≈ 10 % de ciclo de trabalho (≈ 0,9 W médio). A massa térmica do dissipador absorve isso sem problema.

## 4. T1 — E-30/15/14 IP12R (Thornton NEE-30/15/14), 30/5/7 espiras, L<sub>p</sub> = 299 µH, entreferro total 0,46 mm

| Grandeza | Calculado | Simulado (caso) | Limite (fonte) | Margem | Status |
|---|---|---|---|---|---|
| I<sub>p</sub> pico em regime | 2,12 A (vale 94,6 V) | 2,06 A (264 V/100 %) | limite do CI: 2,65–3,73 A (V<sub>th</sub> 0,9–1,1 V + atraso 150–300 ns) [DS-U1] | I<sub>lim,mín</sub>/I<sub>p</sub> = 1,29 | **OK** |
| I<sub>p</sub> no limite | 2,65–3,73 A | 3,06 A (partida 90 V); 3,69 A (partida 264 V); 3,50 A (curto sustentado) | — | — | **OK** (age como previsto) |
| B pico em regime, B = L<sub>p</sub>·I<sub>p</sub>/(N<sub>p</sub>·A) | 0,174 T | 0,168 T (A<sub>e</sub> = 122 mm²); 0,209 T (A<sub>mín</sub> ≈ 98 mm²) | B<sub>sat</sub> IP12R ≈ 0,50 T (23 °C), ≈ 0,415 T (80 °C), 0,39 T (100 °C, adotado) [DS-T1] | 46 % | **OK** |
| B no limite de corrente | 0,305 T (A<sub>e</sub>) / 0,381 T (A<sub>mín</sub>), 3,73 A | 0,302 T (partida 264 V, A<sub>e</sub>); 0,376 T (A<sub>mín</sub>). No limite máximo: 0,305 / 0,381 T | 0,39 T a 100 °C | 22 % (A<sub>e</sub>) / **2 % (A<sub>mín</sub>)** | **OK** (folga pequena; A<sub>mín</sub> estimada) |
| Corrente de saturação a 100 °C | — | 4,77 A pela A<sub>e</sub>; 3,82 A pela A<sub>mín</sub> (acima dos 3,50–3,73 A do limite) | — | — | **OK**, confirmar no ensaio de saturação a quente (seção 11) |
| MCD (corrente do secundário zera antes do próximo ciclo) | D + D₂ = 0,98 (94,6 V) | D + D₂ = **0,920**; tempo morto mín. **1,24 µs** (bulk_min_90V, C1 = 120 µF, V<sub>bulk</sub> = 101 V) | D + D₂ < 1 | **8,0 %** do período | **OK** (MCD confirmado) |
| Razão cíclica máxima | 0,397 (104 V); 0,437 (94,6 V) | 0,403 (bulk_min_90V); na partida, MCC transitório | D<sub>máx</sub> do UC3845B: 47–50 % [DS-U1] | 15 % | **OK** |
| I<sub>p,ef</sub> (fio do primário) | 0,81 A → 1 × 23 AWG | 0,72 A → J = 280 A/cm² | J de projeto 450 A/cm² (Aula 04C) | 38 % | **OK** |
| I<sub>s,ef</sub> (fio do secundário) | 5,42 A → 5 × 23 AWG | 4,88 A → J = 378 A/cm² | 450 A/cm² | 16 % | **OK** |
| f<sub>s</sub> | 64,7 kHz | 64,72 kHz em todos os casos | — | — | **OK** |

Sobre a coluna de B: com núcleo E e entreferro na perna central, a saturação começa na seção mínima. A Thornton dá A<sub>e</sub> = 122 mm² para o NEE-30/15/14, mas não publica A<sub>mín</sub> ("- - -" no catálogo); usei 6,7 × 14,6 mm = 97,8 mm² (largura mínima da perna central pela tolerância, mesma regra que dá os 49 mm² do 30/15/7). Com a profundidade também na tolerância mínima (14,1 mm) seriam 94 mm² e 0,39 T no limite máximo: por isso o ensaio de saturação a quente continua obrigatório (seção 11). No E-30/15/7 anterior (53 espiras) eram 0,351 T na A<sub>e</sub> e 0,430 T na A<sub>mín</sub>.

## 5. Snubber RCD (R5/R6 = 2 × 18 kΩ / 3 W, C2 = 22 nF / 630 V, D2 = UF4007) e RC de D1 (R15 = 15 Ω / 2 W, C9 = 2,2 nF / 250 V)

| Grandeza | Calculado | Simulado (caso) | Limite (fonte) | Margem | Status |
|---|---|---|---|---|---|
| Tensão de grampo V<sub>C2</sub> | 134 V (L<sub>lk</sub> 2 %); 153 V (3 %) | 127 V (L<sub>lk</sub> 3 %, regime); 157 V (partida); 260 V (aplicação do curto) | C2: 630 V | 41 % (curto) | **OK** |
| Potência no grampo (total) | 1,99 W (2 %); 2,58 W (3 %); 5,99 W no limite (3,73 A, L<sub>lk</sub> 3 %) | 1,26–1,63 W (regime); 1,55 W (partida); 2,24 W (aplicação do curto); 1,00 W (curto sustentado) | 2 × 3 W = 6 W [DS-PR03] | — | — |
| Potência por resistor (R5, R6) | 1,0–1,3 W nominal; **3,0 W** no limite | 0,81 W máx. em regime (27 %); 1,12 W (curto) | 3 W a 70 °C [DS-PR03] | 27 % nominal; **100 %** em sobrecarga contínua no limite | **ATENÇÃO** (só em sobrecarga prolongada; afastar de C1) |
| Tensão reversa em D2 | ≤ 590 V | 506 V (partida 264 V); 487 V (L<sub>lk</sub> 3 %) | V<sub>RRM</sub> 1000 V [DS-D2] | 51 % | **OK** |
| Corrente de pico em D2 | = I<sub>p</sub> | 3,06 A (partida) | I<sub>FSM</sub> 30 A | — | **OK** |
| Potência em R15 (RC de D1) | 0,87 W (`snubber.json`) / 0,58–0,78 W (BOM) | ≈ 0,80 W estimado: C·V<sup>2</sup>·f<sub>s</sub> com V = 370/5,89 + 12 V = 74,9 V. **Não medido**: V(nrc) não foi salvo no `.save` | 2 W [DS-PR02] | 40 % | **OK** |
| Tensão em C9 | ≈ 89 V | 90,6 V (pico reverso de D1) | 250 V | 36 % | **OK** |

Observação: em carga leve, o grampo fica em V<sub>C</sub> ≈ V<sub>r</sub> (74–77 V) e dissipa ≈ V<sub>r</sub>²/R = 0,6 W fixos, absorvendo parte da energia magnetizante. Isso explica o rendimento de 58–71 % com 10 % de carga. Não há requisito de carga leve nem de consumo em vazio.

## 6. Entrada (fusível, NTC, ponte, C1)

| Grandeza | Calculado | Simulado (caso) | Limite (fonte) | Margem | Status |
|---|---|---|---|---|---|
| V<sub>bulk</sub> mínimo, 90 V/50 Hz | 104,1 V (150 µF); o trafo foi projetado para 94,6 V | 103,7 V (150 µF); **99,5 V** (120 µF, −20 %) | ≥ 94,6 V (premissa do T1) | 5 % | **OK** |
| Ondulação de V<sub>bulk</sub> | 19,9 V | 20,4 V (150 µF); 25,0 V (120 µF) | — | — | **OK** |
| Corrente eficaz em C1 (BF + AF) | 0,80 A (só BF; a AF faltava, apontado na revisão B) | 0,97 A total (BF 0,73 A + AF 0,63 A, partida 90 V); 0,95 A em regime 90 V | I<sub>ripple</sub> 1,03 A (120 Hz, 105 °C); multiplicadores 0,94 (100 Hz, interpolado) e ≈ 1,9 (65 kHz) [DS-C1] | I<sub>eq,120 Hz</sub> = 0,85 A → **82 %** | **OK** |
| Vida de C1 | — | — | 12 000 h a 105 °C [DS-C1]; a 50 °C ≈ 12 000·2<sup>5,2</sup> ≈ 4·10<sup>5</sup> h | — | **OK** |
| Corrente de entrada eficaz | 0,89 A | 0,816 A (90 V/100 %) | fusível T 2 A → 2,45 × I<sub>in</sub> (Aula 07: 2–3×) | — | **OK** |
| Pico de corrente na rede / na ponte | 2,7 A | 2,50 A / 3,25 A (partida 90 V) | GBU4J: I<sub>FSM</sub> 150 A, I<sup>2</sup>t 93 A²s [DS-BR1] | 2 % | **OK** |
| Inrush (NTC frio, ligado no pico de 264 V) | 31 A | 13 A na pré-carga simulada (liga no cruzamento por zero); pior fase estimada 33 A, I<sup>2</sup>t ≈ 0,93 A²s | fusível 372 T2A: I<sup>2</sup>t de fusão 23–30 A²s [DS-F1] | 3–4 % do I<sup>2</sup>t | **OK** |
| Energia no NTC (SL10 10002) na partida a frio | — | ½·C·V² = **10,4 J** em 264 V (12,5 J com C1 +20 %); 7,3 J em 220 V | E<sub>máx</sub> recomendada 10 J; C<sub>máx</sub> 135 µF a 240 V~ (Ametherm 2008) [DS-RT1] | **104–125 %** em 264 V | **ATENÇÃO** |
| Fusível TR5 T2A | 250 V | — | 250 V~, capacidade de ruptura 35 A a 250 V~ [DS-F1] | 264 V~ > 250 V | **ATENÇÃO** (protótipo: aceitável e documentado) |

## 7. Saída (C10–C12 = 3 × ZLH 1000 µF / 25 V, L2 = RLB0914-3R3, C13 = ZLH 470 µF) e malha

| Grandeza | Calculado | Simulado (caso) | Limite (fonte) | Margem | Status |
|---|---|---|---|---|---|
| V<sub>o</sub> em regime | 12,04 V | 12,058–12,063 V (14 casos de regime, 5–100 %, 90–264 V) | 11,4–12,6 V (`requisitos.md`) | ±0,05 % entre casos | **OK** |
| Ondulação de V<sub>o</sub> (plena carga) | 2,6 mV (após o LC); 86 mV no banco | 2,5 mV de comutação; 7,6 mV pico a pico incluindo 120 Hz; 100 mV no banco | ≤ 120 mV pico a pico | 6 % | **OK** |
| Corrente eficaz por capacitor C10–C12 | 4,45/3 = 1,48 A | 1,26 A (regime); 1,42 A (partida) | 2,25 A (ZLH 1000 µF 10 × 23, 100 kHz, 105 °C) [DS-Cout] | 63 % (ver nota) | **OK** |
| Corrente eficaz em C13 | — | 16 mA | 1,33 A | 1 % | **OK** |
| Corrente em L2 | 3,0 A DC | 3,02 A médio; 3,63 A pico (partida); **11,5 A médio no curto** | I<sub>DC</sub> 3,6 A (ΔT 20 °C); I<sub>sat</sub> 11,3 A [não verificado]; DCR 27 mΩ [DS-L2] | 84 % em regime | **OK** (no curto L2 satura, o que é aceitável com o hiccup) |
| Degrau 50 ↔ 100 % (CTR 1,0) | MF 88°, f<sub>c</sub> 0,79 kHz | −115 / +116 mV; retorno a ±0,5 % em 3,5–4,5 ms; sem oscilação (90 V e 264 V) | ±2 % = ±240 mV | 48 % | **OK** |
| Degrau com CTR 0,5 | MF 90°, f<sub>c</sub> 0,38 kHz | −201 / +203 mV; retorno a ±1 % em 4,2 ms | ±240 mV | 84 % | **OK** |
| CTR do opto comprado | análise com CTR 0,5–1,6 ("PC817 rank B/C") | — | BOM: **LTV-817M rank B = 130–260 %** [DS-U3] | MG estimada com CTR 2,6: 9,35 − 20·log(2,6/1,6) ≈ **5,1 dB** (< 6 dB) | **ATENÇÃO** (antes de comprar) |

Notas:

- A divisão de corrente entre C10–C12 não é igual: o capacitor mais próximo de D1 leva mais. Mesmo com 50 % do total (1,9 A), fica abaixo de 2,25 A.
- O resultado do degrau (sem sobressinal oscilatório e com cauda lenta de ≈ 4 ms) é coerente com a MF calculada de 86–90° e com o zero do compensador em 27–28 Hz.

## 8. Controle (UC3845BN)

| Grandeza | Calculado | Simulado (caso) | Limite (fonte) | Margem | Status |
|---|---|---|---|---|---|
| V<sub>CC</sub> mínimo em regime | 11,0 V (5 %, I<sub>CC</sub> típ.); 8,7 V (5 %, I<sub>CC</sub> máx.); 10,9 V (10 %, I<sub>CC</sub> máx.) | 10,68 V (90 V/5 %, ainda subindo, 11,70 V no fim); 12,8 V (10 %); 15,4 V (100 %) | UVLO de desligamento 7,0 / 7,6 / **8,2 V** (mín./típ./máx.) [DS-U1] | ≥ 2,5 V acima de 8,2 V (simulado) / 0,5 V (cálculo com I<sub>CC</sub> máx., em 5 %, abaixo da faixa exigida) | **OK** em 10–100 %; **ATENÇÃO** em 5 % (verificar na bancada) |
| I<sub>CC</sub> do modelo | 19,2 mA máx. (CI + gate) | o modelo usa **11 mA** | 12 mA típ. / 17 mA máx. [DS-U1] | — | **ATENÇÃO** (modelo otimista; ver item 12.6) |
| Partida: tempo até o UVLO | 4,3 s (90 V, I<sub>start</sub> típ.); 1,0 s (264 V) | 7,34 s (90 V, com o máximo de 0,5 mA); 1,05 s (264 V) | sem requisito; GUIA_MONTAGEM aceita < 10 s | — | **ATENÇÃO** (lento em 90 V, sem requisito) |
| Partida: afundamento de V<sub>CC</sub> | sustentação de 9,2 ms | 8,40 → 8,30 V em 1,9 ms (90 V); 8,32 V (264 V). Com I<sub>CC</sub> de 17 mA estimo ≈ 8,25 V | desliga em 7,6 V típ. (histerese de 0,8 V típ.) | 0,65 V | **OK** |
| Partida: V<sub>o</sub> | — | 11,4 V em 5,3 ms (90 V) e 4,1 ms (264 V); V<sub>o,máx</sub> 12,06 V (sem sobressinal) | 12,6 V | — | **OK** |
| COMP | 1,4–4,4 V úteis | 1,64 V (264 V/5 %) a 3,38 V (90 V/100 %); 5 V só na partida e no curto | limiar = (COMP − 1,4)/3 ≤ 1 V | a plena carga usa 66 % do limiar | **OK** |
| Sinal de CS e pico de borda | filtro 1 kΩ / 100 pF, τ = 100 ns | pico em V(sw) ≤ 0,27 V; após o filtro ≤ 0,098 V. Limiar do comparador: 0,129 V em 264 V/10 %, **0,088 V em 264 V/5 %** | o pico após o filtro deve ficar abaixo do limiar | 24 % em 10 %; **sem folga em 5 %** | **OK** em 10–100 %; **ATENÇÃO** em 5 % (bancada) |
| t<sub>on</sub> mínimo | 555 ns (264 V/10 %) | 521 ns (264 V/10 %); 403 ns (264 V/5 %) | > 2·τ + atraso ≈ 350 ns | — | **OK** |
| Frequência | 64,7 kHz | 64,72 kHz | — | — | **OK** |
| Tensão auxiliar | 16,0 V (platô 16,9 V) | V<sub>CC</sub> = 15,4–15,8 V a plena carga (V(aux) não foi salvo) | zener 30 V mín. [DS-U1] | — | **OK** |

## 9. Curto-circuito na saída (curto_220V: curto em 60 ms, retirado em 380 ms)

| Grandeza | Calculado | Simulado | Limite (fonte) | Margem | Status |
|---|---|---|---|---|---|
| I<sub>p</sub> na aplicação (escada) | — | **7,99 A** em 60,42 ms. Ficou acima de 4,1 A por 23 ciclos (60,25–60,59 ms) | I<sub>DM</sub> 40 A [DS-Q1]; B<sub>sat</sub> do núcleo real a ≈ 3,4–4,1 A | 20 % do I<sub>DM</sub> | **ATENÇÃO** (o núcleo real satura) |
| V<sub>DS</sub> na aplicação | — | 561,9 V (220 V); ≈ 633 V estimado em 264 V | 650 V; I<sub>AR</sub> 1,8 A, E<sub>AS</sub> 350 mJ (avalanche não pode ser repetitiva com 8 A) | 86 % / **97 %** | **ATENÇÃO** |
| Causa da escada | — | o banco C10–C12 descarrega pelo L2 (linear no modelo, 225 A de pico) e **V(vout) vai a −2,5 V** em 60,31 ms. Com o secundário em tensão negativa o núcleo não reseta e I<sub>p</sub> sobe a cada ciclo | — | — | ver nota |
| Curto sustentado | 3,5 A | I<sub>p</sub> 3,49 A; I<sub>D1</sub> 11,5 A médio / 14,6 A eficaz; P<sub>Q1</sub> 0,96 W; V<sub>DS</sub> 433 V; V<sub>C2</sub> 125 V | — | — | **OK** |
| Hiccup | 163 ms até o UVLO; 133 ms de recarga; 15,5 ms ligado; 10,4 % de ciclo de trabalho (220 V) | 208 ms até o UVLO; 127 ms de recarga. Só o 1.º ciclo foi simulado | — | — | **OK** |
| Recuperação | — | religa em 395 ms; V<sub>o</sub> ≥ 11,4 V 19,4 ms após a retirada; I<sub>p</sub> 3,51 A; V<sub>CC,mín</sub> 8,31 V; sem sobretensão (12,02 V) | — | — | **OK** |

**Avaliação do risco.** A escada até 8 A depende de três idealizações do modelo:

- L2 linear: a peça real tem I<sub>sat</sub> ≈ 11 A e satura logo no início da descarga do banco, o que aumenta o amortecimento do LC.
- Curto de 10 mΩ: na bancada, a chave e o fio somam ≥ 20–50 mΩ.
- Núcleo linear.

As duas primeiras tendem a reduzir a ondulação negativa de V(vout) e, portanto, a escada. A terceira vai no sentido contrário: acima de ≈ 3,4–4,1 A a indutância cai e o di/dt cresce até o comparador cortar.

Mesmo no pior cenário, o pico de corrente fica muito abaixo do I<sub>DM</sub> de 40 A. Os limites de verdade são dois:

- **a tensão no dreno em 264 V** (≈ 633 V, sem margem para avalanche repetitiva);
- **a energia no grampo**: 2,2 W médios por 2 ms.

**Não bloqueia a montagem.** O curto é um ensaio planejado e restrito: na seção 5.4 do GUIA, primeiro em 127 V. Eu bloquearia **o ensaio de curto em 264 V** até:

1. medir V<sub>DS</sub> na aplicação do curto em 220 V e confirmar que fica ≤ 520 V; ou
2. simular `curto_264V` com uma mitigação e confirmar V<sub>DS</sub> ≤ 585 V (90 %).

Mitigação sugerida para simular, sem mudar a PCI: **resistor de 1 Ω / 0,5 W em paralelo com L2**, soldado nas ilhas do L2. Ele amortece o LC de saída e impede que o banco fique negativo. O custo é a atenuação do pós-filtro em 65 kHz: o polo R/(2πL) fica em 48 kHz, a atenuação cai de 30 dB para ≈ 26 dB e a ondulação estimada fica em ≈ 5 mV, ainda muito abaixo de 120 mV. Alternativa: Schottky reverso no banco, anodo em SGND e catodo em VOUT (ex.: 1N5822), limitando V(vout) a ≈ −0,4 V.

## 10. Rendimento

| Condição (plena carga) | Calculado | Simulado (P<sub>o</sub>/P<sub>in</sub>) | Simulado corrigido¹ | Requisito | Status |
|---|---|---|---|---|---|
| 90 V | 81,9 % | 81,9 % | 81,0 % | — | — |
| 127 V | 82,9 % | 83,9 % | 83,0 % | — | — |
| 220 V | 83,0 % | 84,5 % | **83,5 %** | ≥ 85 % (meta interna, `requisitos.md`) | **FALHA da meta interna** (já declarada; o enunciado não exige) |
| 264 V | 82,7 % | 83,9 % | 82,9 % | — | — |

¹ Somei 0,51 W que o modelo não contém: perda no núcleo, 0,36 W (`trafo.json`), e a DCR real do L2, 27 mΩ contra 10 mΩ no modelo (+0,15 W). Mesmo assim faltam no modelo a ESR real dos eletrolíticos e o I<sub>CC</sub> real do CI. A estimativa de 83–84 % em 220 V é coerente com o cálculo (82,0–83,0 %) e com a hipótese de projeto η = 82 %. O maior item do orçamento é o grampo RCD (1,3–1,6 W). Para chegar a 85 % seria preciso reduzir a dispersão (L<sub>lk</sub> < 1,5 %) e a perda do diodo, o que é trabalho para uma revisão C, não para o protótipo.

Em 50 % de carga a simulação dá 80,5–83,3 %; em 10 %, 58–71 %. Não há requisito nessas cargas.

## 11. Mudanças e verificações

### 11.1 Antes de montar (decisão de compra; a PCI não muda)

1. **U3: comprar LTV-817M rank A (CTR 80–160 %)**, ex.: LTV-817M-A [conferir PN], no lugar do rank B (130–260 %).
   - Por quê: a malha foi analisada e simulada com CTR de 0,5 a 1,6. Com o rank B (CTR até 2,6), a margem de ganho estimada cai para ≈ 5 dB (< 6 dB).
   - O rank A ainda garante o CTR mínimo de ≈ 0,55 necessário para levar o COMP ao mínimo.
   - Alternativa: manter o rank B e rodar `compensador.py` e `ctr05_90V` com CTR = 2,6 antes de montar.
2. **RT1: NTC com mais energia**, ou restringir a tensão de ensaio.
   - O SL10 10002 tem E<sub>máx</sub> recomendada de 10 J. Em 264 V, uma partida a frio exige 10,4 J (12,5 J com C1 +20 %). O catálogo Ametherm de 2008 dá C<sub>máx</sub> = 135 µF a 240 V~, abaixo dos 150 µF de C1.
   - Proposta: NTC de 10 Ω / ≥ 2 A com E ≥ 15 J (ex.: Ametherm SL12 10003 ou SL15 10003), conferindo energia, Ø e passo contra o footprint Ø 10,5 mm / P5 [não verificado].
   - Se ficar o SL10: no protótipo, só partir a frio até 240 V~ (7,3 J em 220 V) e registrar a limitação.
3. **Correções de documento** (seção 12): fazer antes de regerar o relatório. Nenhuma muda a placa.

### 11.2 Simulação complementar recomendada (paralela à montagem, antes do ensaio de curto em 264 V)

4. **Criar o caso `curto_264V`**, com L2 saturável (ou com 1 Ω em paralelo com L2) e curto de 30–50 mΩ.
   - Critério: V<sub>DS</sub> ≤ 585 V (90 %) e I<sub>p</sub> sem escada acima de 4 A.
   - Se precisar, adotar o resistor de 1 Ω / 0,5 W em paralelo com L2 (seção 9).
5. **Repetir `regime_90V_5pct`, `regime_264V_5pct` e `partida_90V` com I<sub>CC</sub> = 17 mA no modelo** (hoje 11 mA), para confirmar V<sub>CC</sub> > 8,2 V e o afundamento na partida.

### 11.3 Verificar na bancada (procedimento do GUIA_MONTAGEM, com estes critérios)

6. **T1, ensaio de saturação a quente.**
   - Fazer a rampa de I<sub>p</sub> (TP3) até ≥ 3,8 A com o núcleo a ≈ 80–100 °C. Por exemplo, logo após 30 min a plena carga.
   - Motivo: pela A<sub>mín</sub> = 49 mm², a corrente de saturação a 100 °C é 3,4 A, abaixo do limite máximo de 3,73 A.
   - Se a rampa curvar abaixo de 3,7 A: trocar **R9/R10 de 0,68 Ω para 0,75 Ω** (R<sub>s</sub> = 0,375 Ω, limite 2,40–3,38 A). Em 90 V/100 % isso ainda deixa V<sub>cs</sub> = 0,77 V < 0,9 V.
   - Conferir também L<sub>p</sub> = 299 µH ± 5 % e L<sub>lk</sub> < 9 µH (3 %) com o LCR.
7. **V<sub>DS</sub> com sonda diferencial.**
   - Em 264 V/100 %: ≤ 520 V (simulado 481–497 V).
   - Na partida a frio em 264 V: ≤ 552 V, 85 % do V<sub>(BR)DSS</sub>, critério de transitório (simulado 517 V).
   - Se passar: L<sub>lk</sub> alta → refazer o sanduíche.
8. **Curto-circuito** (seção 5.4 do GUIA): 127 V → 220 V, 2 s, com I<sub>p</sub> (TP3) e V<sub>DS</sub>.
   - **Só fazer em 264 V** se V<sub>DS,curto</sub>(220 V) ≤ 520 V ou se o item 4 estiver resolvido.
   - Confirmar o hiccup (V<sub>CC</sub> abaixo de 7,6 V em ≈ 150–250 ms) e a recuperação.
9. **CS em carga leve**: TP8 em 264 V com 10 % e 5 % de carga.
   - O pico de borda após o filtro deve ficar abaixo do limiar (simulado 0,098 V contra 0,129 V em 10 %).
   - Se houver pulsos truncados ou funcionamento errático: **C3 de 100 pF para 220 pF** (τ = 220 ns < t<sub>on,mín</sub>/2 ≈ 260 ns).
10. **V<sub>CC</sub> em 5 % e 10 % de carga** (TP5): manter > 9 V. Se ficar abaixo, **R13 de 47 Ω para 33 Ω** e repetir o ensaio de curto: o hiccup precisa continuar.
11. **Temperaturas após 30 min a plena carga** (90 V e 264 V).
    - Dissipadores de Q1 e D1 ≤ 70–80 °C (T<sub>j</sub> calculada: 67 °C e 82 °C).
    - R5/R6 e R15 sem escurecer; C1 frio (> 10 mm de R5/R6).
    - T1: ΔT ≤ 40 °C. L2: ΔT ≤ 25 °C.
12. **D1**: tensão reversa ≤ 120 V (80 %) em 264 V (simulado 91 V).
13. **Rendimento** em 220 V/100 % com wattímetro: esperado 83–84 %. Registrar a meta de 85 % como não atingida.
14. **Tempo de partida em 90 V**: até 7,3 s no pior caso. Aceitar, ou trocar C5 de 220 µF para 100 µF e repetir o item 10 e o afundamento da partida (estimativa com 100 µF: ≈ 0,3 V, ainda acima do UVLO típico).

## 12. Coerência cálculo ↔ simulação ↔ esquemático/BOM ↔ datasheet

| # | Item | Situação | Status |
|---|---|---|---|
| 12.1 | Valores do circuito simulado × esquemático | Iguais: R<sub>s</sub> 2 × 0,68 Ω; filtro do CS 1 kΩ/100 pF; R<sub>T</sub>/C<sub>T</sub> 6,04 kΩ/2,2 nF; R<sub>g</sub> 10 Ω; R<sub>gs</sub> 10 kΩ; RCD 9 kΩ (2 × 18 k)/22 nF; RC 15 Ω/2,2 nF; R13 47 Ω; R3 + R4 = 164 kΩ; C5 220 µF; C1 150 µF; saída 3 × 1000 µF + 3,3 µH + 470 µF; R<sub>a</sub>/R<sub>b</sub> 9,53/2,49 kΩ; R<sub>LED</sub>/R<sub>bias</sub> 2,74 k/1 k; C<sub>z</sub> 270 nF; R<sub>pu</sub> 4,7 k; C<sub>p</sub> 1 nF; T1 30/5/7 (E-30/15/14) com L<sub>p</sub> 299 µH (simulação refeita, adendo) | **OK** |
| 12.2 | R18 (R<sub>z</sub>) | Esquemático/BOM 21,5 kΩ (E96); `compensador.json` e a simulação usam 21,0 kΩ. f<sub>z</sub> muda de 28,1 para 27,4 Hz e o ganho em +0,2 dB: efeito desprezível. Atualizar `compensador.py` para 21,5 k ou anotar | **ATENÇÃO** (documento) |
| 12.3 | Potência de R15 | `snubber.json` 0,87 W; BOM 0,58–0,78 W; minha estimativa 0,80 W (264 V). Todos < 2 W. Padronizar em "≤ 0,9 W (264 V)" | **ATENÇÃO** (documento) |
| 12.4 | R<sub>θCS</sub> de D1 | A BOM tem mica (ISO2, aba no catodo), mas `semicondutores.py` usa R<sub>θCS</sub> = 0,5 °C/W (sem mica). Com mica + pasta, 1,0–1,5 °C/W → T<sub>j</sub> 80 → 82 °C | **ATENÇÃO** (documento) |
| 12.5 | R<sub>θJC</sub> de Q1 | Script 3,5 °C/W; datasheet 5,0 °C/W → T<sub>j</sub> 66 → 67 °C | **ATENÇÃO** (documento) |
| 12.6 | I<sub>CC</sub> do UC3845 no modelo | 11 mA no modelo; datasheet 12 mA típ. / 17 mA máx. O cálculo usa 19,2 mA (com o gate). Os V<sub>CC</sub> simulados em carga leve são otimistas (item 5) | **ATENÇÃO** |
| 12.7 | Opto | `compensador.json`: "PC817 rank B/C 0,8–1,6". BOM: LTV-817M rank B (1,3–2,6). Item 1 | **ATENÇÃO** |
| 12.8 | B do núcleo | `uc3845.json`/`trafo.json` usam A<sub>e</sub> = 0,60 cm². Falta a verificação na A<sub>mín</sub> = 49 mm² (B = 0,43 T no limite). O valor de B<sub>sat</sub> a 100 °C (0,39 T) não é publicado pela Thornton: a curva dá ≈ 0,415 T a 80 °C [não verificado] | **ATENÇÃO** |
| 12.9 | Capacitores de saída | `saida.py` diz "ZLH 1000 µF 10 × 20, 2,0 A". No catálogo, 1000 µF/25 V só existe em 10 × 23 (2,25 A), que é o que a BOM pede. Atualizar o texto do script | **ATENÇÃO** (documento) |
| 12.10 | Capacitor do grampo | `snubber.json`: "EPCOS B32521 / KEMET R82". BOM: B32642B6223J (P15) e footprint L18 × W5 P15. Alinhar o script com a BOM | **ATENÇÃO** (documento) |
| 12.11 | Limites pulsados citados no GUIA | GUIA_MONTAGEM: Q1 "44 A", D1 "I<sub>FSM</sub> 200 A". Datasheets consultados: I<sub>DM</sub> **40 A**, I<sub>FSM</sub> **180 A** (rev. 8). Corrigir | **ATENÇÃO** (documento) |
| 12.12 | Corrente nominal de L2 | REVISAO cita "I<sub>rms</sub> 3,6 A (ΔT 40 °C)"; o datasheet Bourns define I<sub>DC</sub> 3,6 A para **ΔT 20 °C** | **ATENÇÃO** (documento; a 3 A fica folgado) |
| 12.13 | Modelo do D1 | Is = 4 nA, n = 1,1, R<sub>s</sub> = 6 mΩ → V<sub>F</sub>(10 A, 27 °C) ≈ 0,67 V com as duas pernas. É coerente com o datasheet (0,69–0,75 V a 10 A por perna, 125 °C). P<sub>sim</sub> 1,97 W × P<sub>calc</sub> 2,03 W | **OK** |
| 12.14 | Modelo de Q1 | O VDMOS se chama STP13N65M2: mesma pastilha do STF, muda só a térmica. R<sub>DS(on)</sub> a T<sub>j</sub> ≈ 72 °C | **OK** |
| 12.15 | Casos curtos (llk3pct, sem_snubber, 25 ms) | P<sub>in</sub> desses casos (70 W) inclui a carga do bulk, e V<sub>o</sub> = 12,19 V ainda não acomodou. Valem para V<sub>DS</sub>, V<sub>R</sub> e grampo; não valem para rendimento | observação |
| 12.16 | Grandezas não salvas no `.save` | V(nrc) (potência de R15), V(auxn), I(L_a). Sugestão para a próxima rodada: incluir `V(nrc)`, `V(auxn)` e `I(L_a)` | observação |

### Requisitos do enunciado (Tema II) e de `requisitos.md`

| Requisito | Evidência | Status |
|---|---|---|
| Ponte completa a diodos + filtro capacitivo + flyback | BR1 GBU4J + C1 150 µF + T1/Q1 (esquemático e simulação) | **OK** |
| Proteção contra surtos da rede | RV1 S14K275 + F1 T2A + RT1 NTC. O MOV não está no modelo | **OK** (ver RT1 e F1 nas seções 6 e 11) |
| Entrada 220 V~ ou multitensão | 90–264 V~ simulados (90/127/220/264 V) | **OK** |
| Saída < 25 V | 12 V | **OK** |
| CI UC3845 | UC3845BN (versão B, I<sub>start</sub> ≤ 0,5 mA, obrigatória com 164 kΩ) | **OK** |
| Filtro de EMI | CX1/CX2/L1 (2 × 10 mH)/CY1. Só o modo diferencial está no modelo; não há simulação nem medição de EMI conduzida | **OK** (presença) / sem verificação quantitativa |
| Grampeamento sobre o transistor (snubber) | RCD: 851 V sem grampo → 481 V com grampo | **OK** |
| Malha fechada de uma tensão de saída | TL431 + opto + tipo 2; V<sub>o</sub> 12,06 V em todos os casos | **OK** (ver CTR, item 1) |
| Cálculos, simulação, projeto físico, esquemático, BOM com custo, layout | presentes. O layout da B1 face simples consta como "em finalização" em `requisitos.md` e não foi verificado aqui | **ATENÇÃO** (layout fora do escopo) |
| Possibilidade II: resultados experimentais | pendentes (é o objetivo da montagem) | — |
| V<sub>o</sub> 12 V ± 5 % | 12,058–12,063 V; transitórios 11,86–12,24 V | **OK** |
| I<sub>o</sub> 0,3–3 A | simulado de 0,15 a 3 A | **OK** |
| Ondulação ≤ 120 mV pico a pico | ≤ 7,6 mV | **OK** |
| Rendimento ≥ 85 % (220 V, 100 %) | 83,0 % calc. / 83,5 % sim. corrigida | **FALHA** (meta interna, já declarada) |
| Regulação ±2 % | estática < 0,05 %; dinâmica ±1 % (±1,7 % com CTR 0,5) | **OK** |
| f<sub>s</sub> 65 kHz | 64,72 kHz | **OK** |
| Proteções: limitação ciclo a ciclo, hiccup, RCD | simuladas (curto 220 V). Em 264 V a aplicação do curto não está validada (seção 9) | **ATENÇÃO** |
| Isolação ≥ 6,4 mm, opto de 400 mil | LTV-817M (10,16 mm) na BOM; distâncias de CAD não verificadas aqui | fora do escopo |
| T<sub>a</sub> 40 °C, T<sub>j</sub> ≤ 125 °C | Q1 67 °C, D1 82 °C, ponte 57 °C (cálculo) | **OK** |

## 13. Datasheets consultados

- **[DS-Q1]** ST STF13N65M2, DocID026893 rev. 2. Cópia: https://www.farnell.com/datasheets/2819066.pdf
  - V<sub>(BR)DSS</sub> 650 V; V<sub>GS</sub> ±25 V; I<sub>D</sub> 10 A (25 °C) / 6,3 A (100 °C); I<sub>DM</sub> 40 A.
  - R<sub>θJC</sub> 5 °C/W; R<sub>θJA</sub> 62,5 °C/W; R<sub>DS(on)</sub> 0,37/0,43 Ω.
  - Q<sub>g</sub>/Q<sub>gs</sub>/Q<sub>gd</sub> 17/3,3/7 nC; V<sub>GS(th)</sub> 2–4 V; I<sub>AR</sub> 1,8 A; E<sub>AS</sub> 350 mJ; T<sub>j</sub> 150 °C; V<sub>ISO</sub> 2500 V.
- **[DS-D1]** ST STPS20150CT rev. 8. Cópia: https://docs.rs-online.com/1eb1/0900766b80ed0413.pdf
  - V<sub>RRM</sub> 150 V; I<sub>F(AV)</sub> 10 A/perna, 20 A/dispositivo; I<sub>FSM</sub> 180 A; I<sub>F(RMS)</sub> 30 A.
  - V<sub>F</sub>(10 A, 125 °C) 0,69/0,75 V; R<sub>θJC</sub> 2,2 °C/W por perna, 1,3 °C/W total; T<sub>j</sub> 175 °C.
  - A revisão 12 (2018) não pôde ser aberta.
- **[DS-U1]** onsemi UC3844B/UC3845B: https://www.onsemi.com/download/data-sheet/pdf/uc3844b-d.pdf
  - UVLO liga em 7,8/8,4/9,0 V e desliga em 7,0/7,6/8,2 V; I<sub>start</sub> ≤ 0,5 mA; I<sub>CC</sub> 12/17 mA.
  - V<sub>th,CS</sub> 0,9/1,0/1,1 V; atraso 150/300 ns; D<sub>máx</sub> 47–50 %; zener 30 V mín.
- **[DS-C1]** Nichicon UCY (CAT.8100M): https://www.nichicon.co.jp/english/series_items/catalog_pdf/e-ucy.pdf
  - UCY2G151MHD: 1,03 A a 120 Hz/105 °C; multiplicadores 0,80 (50 Hz), 1,00 (120 Hz), 1,8 (10 kHz), 2,0 (≥ 100 kHz); 12 000 h.
- **[DS-Cout]** Rubycon ZLH: https://www.rubycon.co.jp/wp-content/uploads/catalog-aluminum/ZLH.pdf
  - 1000 µF/25 V 10 × 23: 2,25 A. 470 µF/25 V 10 × 12,5: 1,33 A. 10 000 h.
- **[DS-L2]** Bourns RLB0914-3R3ML: https://www.farnell.com/datasheets/1647944.pdf
  - DCR ≤ 27 mΩ; I<sub>DC</sub> 3,6 A (ΔT 20 °C). I<sub>sat</sub> 11,3 A só em listagem de distribuidor [não verificado].
- **[DS-HS]** Fischer FK 224 SA 220: 18 K/W, listagem element14/elpro [não verificado na fonte primária].
- **[DS-T1]** Thornton
  - NEE-30/15/7: https://www.thornton.com.br/pdf/nee_30_15_7.pdf. A<sub>e</sub> 60 mm²; A<sub>mín</sub> 49 mm²; l<sub>e</sub> 67 mm; V<sub>e</sub> 4000 mm³.
  - IP12R: https://www.thornton.com.br/materiais_ip12r.htm. B ≈ 0,50 T (23 °C) e ≈ 0,415 T (80 °C) a 10 Oe, lido a olho na curva. B<sub>sat</sub> a 100 °C não publicado.
- **[DS-RT1]** SL10 10002
  - Vishay: https://www.vishay.com/docs/24503/sl10.pdf. E<sub>máx</sub> recomendada 10 J; 2 A; 265 V~.
  - Ametherm 2008: 135 µF a 240 V~.
- **[DS-F1]** Littelfuse 372 T2A: https://www.farnell.com/datasheets/2243708.pdf
  - 250 V~; ruptura 35 A a 250 V~; I<sup>2</sup>t de fusão 30 A²s. A página do produto dá 23 A²s.
- **[DS-BR1]** Vishay GBU4: https://www.vishay.com/docs/88614/gbu4a.pdf. I<sub>FSM</sub> 150 A; I<sup>2</sup>t 93 A²s.
- **[DS-D2]** Vishay UF4007: https://www.vishay.com/docs/88755/uf4001.pdf. 1000 V; 1 A; t<sub>rr</sub> 75 ns; I<sub>FSM</sub> 30 A.
- **[DS-PR03/PR02]** Vishay PR01/02/03: https://www.vishay.com/docs/28729/pr010203.pdf. PR03 3 W a 70 °C, 750 V. PR02 2 W, 500 V.
- **[DS-U3]** Lite-On LTV-8X7 (DS-70-96-0016)
  - CTR: rank A 80–160 %, B 130–260 %, C 200–400 %, D 300–600 %.
  - Sufixo M = terminais com espaçamento de 10,16 mm.

O critério de 80 % de V<sub>(BR)DSS</sub> em regime não aparece numericamente nas Aulas 02/03 (os slides são imagens). Ele já é adotado pelo projeto (`flyback.py`). Para transitórios usei 85 % e, para falha, 90 %. O critério de T<sub>j</sub> (125 °C) e a T<sub>a</sub> do exemplo (50 °C) vêm da Aula 02. O fusível de 2–3 × I<sub>nominal</sub> vem da Aula 07. A densidade de corrente de 450 A/cm² vem da Aula 04C.

## 14. Arquivos desta verificação

- `verifica_b1.py`: relê os `.raw` da B1 por memmap e mede tudo por caso.
  - Saídas: `verificacao_B1_medidas.json` e `dados_figuras.npz`.
  - Python do KiCad (numpy). Uso: `"C:\Program Files\KiCad\10.0\bin\python.exe" verifica_b1.py`.
- `resumo_b1.py`: junta medidas, cálculo e limites de datasheet e grava `verificacao_B1.json` (margens, T<sub>j</sub>, rendimento).
- `plota_verificacao.py`: figuras a partir do `.npz`. Precisa de matplotlib, então roda no WSL, com o LTspice fechado:
  - `fig_dreno_corrente_primario.png`
  - `fig_secundario_MCD.png`
  - `fig_B_nucleo.png`
  - `fig_VCC_partida.png`
  - `fig_curto.png`
