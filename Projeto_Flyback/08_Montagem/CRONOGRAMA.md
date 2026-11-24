# Cronograma do protótipo (Possibilidade II) – decisão de 04/11/2026, replanejado na revisão B1 (23/11/2026), apresentação 21/12/2026

A revisão B1 (23/11) mudou o transformador (E-30/15/14, 30/5/7 espiras, entreferro total 0,46 mm, carretel de 12 pinos), a placa (face simples em fenolite, 110 × 100 mm) e vários componentes (D1 STPS20150CT, dissipadores Fischer FK 224, LTV-817M, fusível TR5 em soquete, resistores de 3 W e 2 W). Por isso o cronograma foi refeito a partir da semana 3. O caminho crítico agora é a **chegada dos importados trocados** (STPS20150CT, LTV-817M, FK 224, TR5 + soquete 560); a placa de face simples pode ser corroída no laboratório em um dia e o transformador é rebobinado enquanto as peças não chegam. Cada etapa tem um entregável verificável e aponta para a seção do `GUIA_MONTAGEM.md` que a descreve.

| Semana | Datas | Etapa | Entregável / critério de saída | Guia |
|---|---|---|---|---|
| 1–2 | 04–22/11 | (revisão B) decisão de montar, confirmação da bancada, primeiras compras e primeiro enrolamento de T1 | bancada confirmada; o que foi comprado da lista B anotado em `REGISTRO_MEDICOES.md` §0 | §1, §2 |
| 3 | 23–29/11 | **Revisão B1:** comprar os itens novos do `PEDIDO_COMPRA.md` B1 (prioridade 1–2); **não** pedir a placa de 2 camadas (Gerbers superados). **Enrolar T1 no E-30/15/14 com 30/5/7** (conferir o carretel de 12 pinos contra o footprint) — 2 unidades — e medir L<sub>p</sub>, L<sub>lk</sub>, relação, fase e saturação | pedidos B1 feitos; dois trafos com L<sub>p</sub> = 269–329 µH, L<sub>lk</sub> < 9 µH, fase correta, rampa reta até ≥ 3,8 A, registrados em `REGISTRO_MEDICOES.md` §1 | §2, §3 |
| 4 | 30/11–06/12 | **PCI B1 de face simples**: corroer no laboratório (ou receber do fornecedor nacional) a partir dos Gerbers B1 (`04_KiCad/gerbers/`, B.Cu + Edge.Cuts + furação); furar, fresar as fendas, estanhar/envernizar; soldar os jumpers W1…Wn; **montagem dos blocos 1 e 2** e ensaios de cada bloco | placa conferida contra `04_KiCad/imagens/pcb_B.Cu.png`; V<sub>bulk</sub> ≈ 175 V em 127 V; VREF 5,0 V; 65 kHz no pino 6 com D ≤ 48 %; registros §2 | §4 |
| 5 | 07–13/12 | **Blocos 3 e 4** (potência em tensão reduzida; malha fechada) e **regime permanente** em 90/127/220/264 V × 5/10/50/100 % | tabela 5.1 do guia preenchida com [M] (inclusive VCC em 5 e 10 %); formas de onda salvas (dreno, SW, V<sub>o</sub>, VCC) | §4, §5.1 |
| 6 | 14–16/12 | Partida a frio, degraus, térmico (Q1, D1, R5/R6, R15, T1 após 30 min), rendimento com wattímetro; **curto-circuito só se os limites da §5.4 forem atendidos**, 127 V primeiro, 2 s | tabelas 5.2–5.4 preenchidas; fotos do protótipo e das telas | §5.2–5.4, §6 |
| 7 | 17–19/12 | **Revisão C**: `medicoes.json` → relatório com coluna [M] (teoria × simulação × medição, desvios e explicações), slides com fotos e formas de onda | relatório e apresentação da revisão C em PDF | — |
| — | 20/12 | Ensaio da apresentação (15 min), kit e protótipo embalados para a bancada | — | — |
| **21/12** | | **Apresentação** com o protótipo funcionando | | |

Regras de contingência:

- Importados B1 não chegam até 06/12: STPS20150CT → MBR20150CT (nacional, 150 V); LTV-817M → EL817 opção M (400 mil); FK 224 → dissipador em U parafusado com R<sub>θSA</sub> ≤ 18 °C/W (nunca clip de mola no TO-220FP); fusível TR5 → TR5 T 2 A de outro fabricante. Registrar cada troca no `REGISTRO_MEDICOES.md` §0 e no relatório C.
- PCI B1 com defeito de corrosão: corroer outra (o layout de face simples é feito para o laboratório); enquanto isso, validar o bloco 2 (UC3845, driver) em placa padrão.
- STF13N65M2 em falta: IPA65R400CE (TO-220FP) ou FQPF13N65 (nacional).
- Choke Schaffner em falta: choke 10 mH / ≥ 1 A de fonte ATX com L e R<sub>dc</sub> medidos (anotar).
- T1 fora de faixa após duas tentativas: ajustar só o entreferro (L<sub>p</sub>) — não mudar as espiras 30/5/7; L<sub>lk</sub> > 9 µH é aceitável para o ensaio se V<sub>ds</sub> medido em 264 V ficar ≤ 520 V (caso L<sub>lk</sub> 3 % simulado na revisão B1: 496 V).
- Sem sonda diferencial: **não medir o primário**; validar só pelo secundário (V<sub>o</sub>, ondulação, degraus, rendimento com wattímetro) e registrar a limitação.
- Qualquer evento de fumaça/fusível: desligar, descarregar C1, seguir a tabela de diagnóstico (§6) antes de religar.
