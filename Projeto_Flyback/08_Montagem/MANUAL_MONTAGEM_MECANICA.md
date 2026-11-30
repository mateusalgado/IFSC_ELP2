<!--
Manual de montagem mecânica (rev. B1). Gerado em HTML/PDF por: "C:\Program Files\KiCad\10.0\bin\python.exe" 08_Montagem/gera_manual_mecanico.py
Figuras: python3 08_Montagem/desenho_mecanico.py (WSL) -> 08_Montagem/assets/mec_*.png. Cotas extraídas de 04_KiCad/fonte_flyback_12V3A.kicad_pcb.
A parte elétrica (ordem de solda por blocos, enrolamento do T1, ensaios) fica no GUIA_MONTAGEM.md; este documento cobre só a parte mecânica.
-->

# Manual de montagem mecânica – Fonte flyback 12 V / 3 A (UC3845)

**Instituto Federal de Educação, Ciência e Tecnologia de Santa Catarina** · Campus Florianópolis · Departamento Acadêmico de Eletrônica · Engenharia Eletrônica

| | |
|---|---|
| **Disciplina** | ELP22109 – Eletrônica de Potência II (2026-2) |
| **Trabalho** | Projeto Semestral – Tema II (Possibilidade II: protótipo) |
| **Aluno** | Mateus Salgado Barboza Costa |
| **Professor** | Joabel Moia |
| **Revisão** | B1 – 28/11/2026 |
| **Documento complementar** | `08_Montagem/GUIA_MONTAGEM.md` (solda por blocos, transformador, ensaios) |

**Indicadores da montagem**

| Indicador | Valor | Observação |
|---|---|---|
| Placa [CAD] | 110 × 100 mm | fenolite FR-2 1,6 mm, face simples |
| Conjunto montado | 130 × 120 × ≈ 55 mm | base de 3 mm + espaçadores de 10 mm |
| Furos na placa [CAD] | 166 | 9 diâmetros, de 0,8 a 3,2 mm |
| Fixação | 4 × M3 | parafusos e espaçadores de náilon |
| Dissipadores | 2 × FK 224 | Q1 sem mica; D1 com mica e bucha |
| Fendas de isolação [CAD] | 2 × 1,2 mm | 48 mm e 14 mm, sob T1/CY1 e sob o opto |
| Componente mais alto | C1, 40 mm | Ø 18 mm, 150 µF / 400 V |
| Jumpers de fio | 7 | W1–W7, só sinal e retorno |

**Resumo.** Este manual descreve a montagem mecânica do protótipo da fonte flyback da revisão B1: preparação da placa de face simples (furação, fendas de isolação e acabamento), montagem dos semicondutores de potência nos dissipadores, montagem mecânica do núcleo do transformador, fixação dos componentes altos e pesados, conexão dos cabos de entrada e saída e fixação da placa numa chapa de base com espaçadores isolantes. Segue o que a Aula 08 pede que se preveja na estrutura mecânica de uma placa — dissipadores na PCI, fixação e conectores de entrada e saída — e as regras da Aula 02 para montar o semicondutor no dissipador. O enunciado dispensa o gabinete (Obs. 1); por isso o conjunto é uma base aberta, com uma tampa de acrílico opcional. Todas as cotas vêm do arquivo da placa no KiCad; as alturas marcadas com asterisco são estimadas e devem ser medidas nas peças compradas. Etiquetas de origem: [CAD] cota do projeto da placa; [M] medir na peça ou no conjunto.

## 1. Objetivo, escopo e segurança

O objetivo é transformar a placa corroída e os componentes comprados num conjunto **rígido, isolado por baixo e seguro de manusear na bancada**, sem esforço mecânico nas soldas da fenolite. Este manual cobre:

- a preparação mecânica da placa (seção 4);
- os dissipadores com Q1 e D1 (seção 5);
- o núcleo do transformador T1 (seção 6);
- os componentes altos e pesados e os jumpers (seção 7);
- o fusível, os bornes e os cabos (seção 8);
- a base, os espaçadores e a tampa opcional (seção 9);
- a inspeção final (seção 10).

A ordem de solda dos componentes elétricos, a ficha de enrolamento do T1 e os ensaios ficam no `GUIA_MONTAGEM.md`. Os dois documentos se encaixam assim: a seção 4 deste manual vem **antes** de qualquer solda; as seções 5 a 8 acompanham a sequência de solda do guia; a seção 9 é feita **depois** da última solda e **antes** da primeira energização.

> **Segurança.** A montagem mecânica é feita **sempre com a placa desenergizada** e com o C1 descarregado (procedimento no `GUIA_MONTAGEM.md`). O primário fica em até 370 V CC e não é isolado da rede; numa placa sem máscara, todo o cobre do primário fica exposto na face de baixo. Por isso a placa nunca é apoiada direto na bancada metálica e só é energizada já fixada na base (seção 9). Use óculos ao furar, fresar e cortar terminais (as pontas cortadas voam), e trabalhe com a fenolite em local ventilado (o pó da fresagem irrita as vias respiratórias).

## 2. Peças mecânicas e ferramentas

### 2.1 Peças

As peças elétricas estão na BOM (`05_BOM_Custo/BOM.xlsx`); a tabela abaixo reúne as peças mecânicas e de fixação, incluindo as que a BOM não detalha (marcadas com "fora da BOM").

| Item | Qtd | Especificação | Uso | Observação |
|---|---|---|---|---|
| HS1, HS2 | 2 | Fischer FK 224 SA 220 1, 25 × 8,3 × 25,4 mm, 18 K/W, patas de solda | dissipadores de Q1 e D1 | conferir a variante e a fixação na peça (seção 5.1) |
| ISO2 | 1 | kit isolador TO-220: mica + bucha de ombro (Aavid 4880G) | D1 no HS2 | a aba do D1 é o catodo (+12 V) |
| — | 2 | parafuso M3 × 10 de aço, porca M3 e arruela lisa (fora da BOM) | Q1 e D1 no dissipador | só se a lingueta do FK 224 não prender o encapsulamento |
| — | 1 | pasta térmica de silicone (fora da BOM) | entre encapsulamento/mica e dissipador | camada fina |
| H1–H4 | 4 | espaçador M3 × 10 mm fêmea-fêmea **de náilon** | placa sobre a base | a BOM pede "espaçador M3 × 10 + parafuso e porca"; especificar náilon |
| — | 8 | parafuso M3 × 8 de náilon, cabeça panela (fora da BOM) | 4 por cima da placa, 4 por baixo da base | isolante: não leva potencial do cobre para a base |
| — | 1 | chapa de acrílico ou fenolite de 3 mm, 130 × 120 mm (fora da BOM) | base | furação na figura 2 |
| — | 4 | pé de borracha adesivo Ø 8–10 mm (fora da BOM) | sob a base | evita riscar a bancada e afasta a base dela |
| T1 | 2 | presilhas metálicas para núcleo E-30 (vêm com o núcleo, BOM) ou fita de poliéster | fechamento do núcleo | ver seção 6 |
| — | 1 | silicone RTV de **cura neutra** (fora da BOM) | apoio de C1, L1 e T1 | não usar silicone acético (corrói cobre e terminais) nem cola quente perto de R5/R6 e dos dissipadores |
| — | 1 m | fio nu estanhado 0,6 mm (BOM) | jumpers W1–W7 | |
| — | 1,5 m | cordão 2 × 0,75 mm² com plugue de 2 pinos, 10 A (fora da BOM) | entrada CA em J1 | a placa não tem terminal de terra de proteção |
| — | 1 m | cabo paralelo 2 × 1,0 mm² vermelho/preto (fora da BOM) | saída 12 V / 3 A em J2 | |
| — | 4 | ponteira (terminal tubular) 0,75 mm² e 1,0 mm² (fora da BOM) | pontas dos cabos nos bornes | evita fio desfiado sob o parafuso |
| — | 4 | abraçadeira de náilon 2,5 × 100 mm (fora da BOM) | alívio de tração dos cabos na base | |
| — | 1 | etiqueta "ALTA TENSÃO – DESCARREGAR C1" (fora da BOM) | base, ao lado do primário | |
| Opcional | 1 + 4 | tampa de acrílico 3 mm 130 × 120 mm + 4 espaçadores M3 de náilon somando 50 mm (2 × 25 mm macho-fêmea) | proteção contra toque por cima | seção 9.3 |

### 2.2 Ferramentas

Furadeira de bancada (ou microrretífica em suporte) com brocas de 0,8 / 0,9 / 1,0 / 1,1 / 1,2 / 1,3 / 1,6 / 2,0 / 3,2 / 4,0 mm; fresa de topo ou disco de 1,0–1,2 mm para as fendas; lima fina e escareador para tirar rebarbas; paquímetro; régua de aço; chaves de fenda 2,5 mm (bornes) e Phillips nº 1; chave de boca de 5,5 mm (porca M3); alicate de corte rente; alicate de bico; alicate crimpador de ponteiras; ferro de solda ≤ 350 °C; multímetro com escala de MΩ; lupa.

## 3. Desenhos

A figura 1 mostra a placa vista pelo lado dos componentes, com o canto superior esquerdo como origem (mesma orientação da serigrafia: "PRIMÁRIO – ALTA TENSÃO" em cima à esquerda). As cotas dos furos de fixação, das fendas, das patas dos dissipadores e dos pinos do T1 são as do arquivo da placa no KiCad [CAD].

<div class="wide">

![Figura 1 – Vista superior: furos de fixação H1–H4, fendas de isolação, dissipadores HS1/HS2 com Q1/D1, carretel do T1, C1, L1 e bornes. Cotas em mm [CAD].](assets/mec_vista_superior.png)

</div>

<div class="wide">

![Figura 2 – Chapa de base de 130 × 120 mm: furos de Ø 3,2 mm para os espaçadores (os da placa deslocados de 10 mm), pares de furos de Ø 4 mm para as abraçadeiras dos cabos e posição dos pés.](assets/mec_chapa_base.png)

</div>

<div class="wide">

![Figura 3 – Vista lateral do conjunto: base, espaçadores de 10 mm, placa e os componentes mais altos. Altura total ≈ 55 mm. As alturas com asterisco são estimadas [M].](assets/mec_vista_lateral.png)

</div>

<div class="fig2">

![Figura 4 – Serigrafia da placa B1 (posição e referência de cada componente).](../06_Relatorio/assets/pcb_final_serigrafia.png)

![Figura 5 – Vista 3D da placa B1 montada (KiCad; os dissipadores não estão modelados).](../06_Relatorio/assets/pcb_final_3d_iso.png)

</div>

## 4. Preparação mecânica da placa (antes de qualquer solda)

### 4.1 Furação

A placa de face simples não tem furos metalizados: cada furo atravessa só a fenolite e a ilha de cobre. Furar **com a face de cobre para cima** e broca afiada, em rotação alta e avanço leve, apoiando a placa numa tábua de sacrifício: assim a ilha não arranca e a fenolite não lasca na saída. Conferir cada diâmetro com o paquímetro na primeira peça de cada grupo.

| Broca (mm) | Furos [CAD] | Componentes |
|---|---|---|
| 0,8 | 70 | resistores de 1/4 W (R1, R2, R7, R8, R11–R14, R16–R20), MLCC (C3, C4, C6–C8), C5, C9, C14, D3, U1 (soquete DIP-8), U3, jumpers W1–W7 |
| 0,9 | 3 | U2 (TL431, TO-92) |
| 1,0 | 25 | C10–C13, CX2, CY1, F1, pontos de teste TP1–TP11 |
| 1,1 | 4 | D2, D4 (DO-41) |
| 1,2 | 39 | C1, C2, CX1, D1, R3–R6, R9, R10, R15, RT1 (NTC SL10 10003, passo 7,8 mm), RV1, T1 (12 pinos) |
| 1,3 | 13 | J1, J2, L1, L2, Q1 |
| 1,6 | 4 | BR1 (GBU) |
| 2,0 | 4 | patas de solda dos dissipadores HS1 e HS2 |
| 3,2 | 4 | furos de fixação H1–H4 (sem cobre em volta: área livre de Ø 7 mm) |

Antes de furar o T1, os dissipadores e o L1, **conferir as peças compradas** contra o desenho (figura 1): passo e diâmetro dos pinos do carretel (12 pinos, passo 5 mm, fileiras a 23,0 mm), distância entre as patas do FK 224 (23,8 mm) e furação do choke RN214. Se alguma peça não bater, corrigir o *footprint* e refazer a placa antes de corroer; furar "no olho" desloca a ilha e enfraquece a solda.

### 4.2 Fendas de isolação

As duas fendas ficam exatamente sobre a linha da barreira primário–secundário [CAD]:

| Fenda | x (mm) | y (mm) | Comprimento | Largura |
|---|---|---|---|---|
| sob CY1 e T1 | 73,3–74,5 | 6,0–54,0 | 48,0 mm | 1,2 mm |
| sob o opto U3 | 73,3–74,5 | 64,0–78,0 | 14,0 mm | 1,2 mm |

Fazer um furo de 1,2 mm em cada extremidade e unir os dois com a fresa (ou serra fina), guiada por uma régua presa à placa. Nenhuma lasca de cobre pode ficar na borda da fenda, e a fenda não pode ficar com menos de 1 mm de largura em nenhum ponto: é ela que interrompe a linha de fuga na superfície entre o primário e o secundário.

### 4.3 Furos de fixação e acabamento

1. Furar H1–H4 com 3,2 mm: H1 (4; 4), H2 (106; 4), H3 (26,1; 96), H4 (84; 96). Os furos não têm ilha; o anel de Ø 7 mm em volta é área livre de cobre para a cabeça do parafuso e o espaçador.
2. Escarear levemente todos os furos dos dois lados para tirar rebarba; lixar as bordas da placa.
3. Limpar com álcool isopropílico e **estanhar ou envernizar o cobre** logo em seguida (verniz deixando as ilhas livres), porque a placa não tem máscara de solda.
4. Conferir com a lupa: nenhuma trilha interrompida, nenhuma ilha trincada pela broca, fendas limpas.

## 5. Dissipadores e semicondutores de potência

### 5.1 Conferência do FK 224 antes de montar

O catálogo da Fischer classifica o FK 224 como dissipador de encaixe em chapa, com o encapsulamento preso por uma lingueta de mola e sem furo M3 desenhado, nas variantes "220 1" e "220 2". O *footprint* usa duas patas de solda de Ø 2,0 mm afastadas de 23,8 mm, e o semicondutor encosta na face do dissipador do lado mostrado na figura 1 (Q1 do lado esquerdo do HS1, D1 do lado direito do HS2). Com a peça na mão, verificar [M]:

1. se as patas entram nos furos de 2,0 mm com a distância de 23,8 mm;
2. se a lingueta prende o **TO-220FP do Q1** (encapsulamento todo plástico, mais grosso que o TO-220) com pressão firme e sem folga;
3. se a lingueta prende o **TO-220 do D1 com a mica** entre a aba e o dissipador.

Se a lingueta prender bem, a fixação é por ela. Se não prender, fixar com parafuso M3, como na seção 5.3: furar a chapa do dissipador com 3,2 mm, alinhado com o furo do encapsulamento já encostado na posição final, e tirar toda a rebarba (uma rebarba fura a mica do D1).

### 5.2 Q1 – STF13N65M2 (TO-220FP isolado) no HS1

O TO-220FP já é isolado: o dissipador **não recebe o potencial do dreno** e não precisa de mica (BOM, item Q1). Mesmo assim, o HS1 fica do lado do primário e é tratado como parte do primário: não tocar com a placa energizada.

1. Dobrar os terminais de Q1 só se necessário, a mais de 3 mm do corpo, com alicate de bico segurando entre o corpo e a dobra (a dobra junto ao corpo trinca o encapsulamento).
2. Passar uma camada **fina** de pasta térmica no dorso de Q1 (a pasta preenche as irregularidades; em excesso, vira isolante térmico).
3. Encaixar Q1 na lingueta do HS1 ou, no caso do parafuso, M3 × 10 com arruela lisa do lado do encapsulamento e porca do lado do dissipador. Apertar com **≈ 0,5 N·m** (aperto firme com chave pequena, sem forçar): o encapsulamento plástico trinca com aperto excessivo [conferir o torque recomendado no datasheet do encapsulamento].
4. Limpar a pasta que sair pelas bordas.

### 5.3 D1 – STPS20150CT (TO-220, aba = catodo +12 V) no HS2

A Aula 02 lembra que a parte metálica do semicondutor costuma ser o catodo (ou o dreno) e que, montado direto no dissipador, ele passa o potencial ao dissipador; e que **um parafuso metálico é uma conexão elétrica e acaba com a isolação**, por isso se usa arruela (bucha) plástica. No D1 a aba é o catodo, ligado à saída de +12 V. O HS2 fica isolado com **mica + bucha de ombro** (kit ISO2):

1. Pasta fina nos **dois lados** da mica.
2. Montar, de fora para dentro: parafuso M3 → arruela lisa → **bucha de ombro** (o ombro entra no furo da aba e centraliza o parafuso, de modo que o parafuso não encosta na aba) → aba do D1 → **mica** → dissipador → arruela → porca. Na fixação por lingueta: só a mica entre a aba e o dissipador.
3. Apertar com ≈ 0,5 N·m. Aperto excessivo trinca a mica ou esmaga a bucha.
4. **Teste de isolação, obrigatório:** multímetro na escala de MΩ entre a aba (ou o pino 2, catodo) e o corpo do HS2. Aceite: **circuito aberto** (sem leitura). Se houver continuidade, desmontar, trocar a mica e procurar rebarba no furo.

### 5.4 Montagem na placa

1. Montar cada conjunto **fora da placa** (dissipador + semicondutor) e apresentar na placa: as patas do dissipador e os três terminais têm de entrar juntos, sem forçar.
2. Com o conjunto encostado na placa, soldar **primeiro as duas patas do dissipador** (ilhas de 2,0 mm, ferro na potência máxima permitida e no máximo 3 s por vez, porque a ilha da fenolite descola com calor prolongado) e só depois os terminais do semicondutor. Assim o peso e a alavanca do dissipador ficam nas patas, e não nos terminais nem nas suas ilhas.
3. Os dissipadores ficam **na vertical**, com as aletas em pé. A Aula 02 observa que a resistência térmica do catálogo vale para o dissipador vertical, porque o próprio ar aquecido sobe entre as aletas ("efeito chaminé"); deitado, o dissipador troca menos calor. Não montar a placa na vertical nem cobrir os dissipadores por cima.
4. Repetir o teste de isolação do D1 com o conjunto já soldado.

| Verificação | Como | Aceite |
|---|---|---|
| D1 isolado do HS2 | multímetro, escala de MΩ, aba (catodo) × dissipador | circuito aberto |
| Q1 bem assentado | luz contra a junta | sem fresta entre o dorso e o dissipador |
| Patas soldadas | lupa, face de cobre | filete de solda em volta das duas patas de cada dissipador |
| Folga do HS2 ao C10 | régua | o HS2 não encosta no C10 (o HS2 termina em y = 40,1 mm e o C10 começa em y = 42 mm) |

## 6. Transformador T1 – montagem mecânica do núcleo

O enrolamento, o entreferro e os ensaios elétricos do T1 estão na seção 3 do `GUIA_MONTAGEM.md`. Aqui ficam só os cuidados mecânicos.

1. **Carretel × placa:** antes de enrolar, encaixar o carretel vazio nos furos da placa. O *footprint* tem 12 pinos (6 + 6), passo de 5 mm e fileiras a 23,0 mm, com os pinos 1–5 e 11 do lado do primário (x = 62,5 mm) e 6–10 e 12 do lado do secundário (x = 85,5 mm) [CAD]. A fenda de 48 mm passa **por baixo do carretel**, entre as duas fileiras.
2. **Fechamento do núcleo com entreferro** (Aula 04C, montagem do núcleo com entreferro): espaçador de 0,23 mm nas três pernas, ou entreferro só na perna central, conforme o guia. Juntar as duas metades com as faces limpas (sem poeira de ferrite, que muda o entreferro) e prender com as duas presilhas metálicas do núcleo ou com 3 voltas de fita de poliéster bem esticada. Depois de ajustar o L<sub>p</sub>, fixar as metades com um ponto de verniz ou de cola epóxi na junta externa, para o entreferro não mudar com a vibração.
3. **O núcleo não pode encostar na placa:** a ferrite é levemente condutora e fica sobre a barreira primário–secundário. Conferir que as abas do carretel mantêm o núcleo afastado da placa; se não mantiverem, colar uma tira de fita de poliéster sob o núcleo. As presilhas metálicas não podem tocar nenhum pino do carretel nem ilhas.
4. **Fixação:** soldar os pinos com o carretel encostado na placa e, depois do ensaio do L<sub>p</sub>, aplicar um cordão de silicone RTV neutro entre a base do carretel e a placa, nos dois lados maiores. O T1 é a peça mais pesada da placa e não pode ficar pendurado só nos pinos.
5. Medir a altura total do T1 montado [M] (estimada em 34 mm na figura 3).

## 7. Componentes altos e pesados, resistores em pé e jumpers

### 7.1 Componentes que recebem apoio

Na fenolite a ilha descola com mais facilidade que no FR-4. Componentes pesados ou altos, sujeitos a alavanca no transporte, recebem um apoio de silicone RTV neutro **depois** da solda e da primeira inspeção (o silicone dificulta trocar a peça):

| Componente | Massa/altura | Apoio |
|---|---|---|
| C1 (150 µF / 400 V, Ø 18 × 40 mm) | o mais alto do conjunto | encostado na placa; cordão de RTV em volta de metade da base. Não deixar o corpo do C1 encostar em R5/R6 (os resistores do grampo esquentam) |
| L1 (choke RN214) | pesado, 4 terminais | RTV na base, dos dois lados |
| T1 | o mais pesado | ver seção 6 |
| CX1 (X2 de 18 mm) e RV1 (disco de 15,5 mm) | altos e estreitos | ponto de RTV na base |
| C10–C12 (1000 µF / 25 V) | altos | encostados na placa; RTV opcional |

### 7.2 Resistores em pé com afastamento

R5 e R6 (18 kΩ / 3 W) e R15 (15 Ω / 2 W) são montados **em pé, com o corpo 2 mm acima da placa**: dissipam até 3 W no limite de corrente e não podem queimar a fenolite. Usar um calço de papelão de 2 mm sob o corpo durante a solda e retirá-lo depois. O terminal de volta (por cima do corpo) não pode encostar em componente vizinho; manter pelo menos 2 mm de ar.

### 7.3 Jumpers de fio W1–W7

Os jumpers ficam no lado dos componentes, **rentes à placa**, com fio nu estanhado de 0,6 mm. Dobrar o fio em U com o alicate de bico na medida exata entre os furos, encostar na placa e soldar; nenhum jumper atravessa a barreira primário–secundário.

| Jumper | Comprimento [CAD] | Rede | Lado |
|---|---|---|---|
| W1 | 7,5 mm | VCC | primário |
| W2 | 12,5 mm | COMP | primário |
| W3 | 10,0 mm | COMP | primário |
| W4 | 7,5 mm | VREF | primário |
| W5 | 7,5 mm | PGND | primário |
| W6 | 10,0 mm | PGND | primário |
| W7 | 7,5 mm | SGND | secundário |

### 7.4 Corte dos terminais

Cortar todos os terminais na face de cobre com no máximo **2 mm** além da solda, com alicate de corte rente e a ponta voltada para baixo, longe dos olhos. A figura 3 mostra por quê: com o espaçador de 10 mm, sobram cerca de 8 mm de ar entre as pontas e a base.

## 8. Fusível, bornes e cabos

### 8.1 Fusível F1

O soquete Littelfuse série 560 é especificado até 250 V; o fusível Littelfuse 383 (T 2 A, TR5) é de 300 V. Escolher pela tensão dos ensaios:

- ensaios até 250 V~: fusível no soquete (troca sem dessoldar);
- ensaios acima de 250 V~ (264 V~): **soldar o fusível direto nas ilhas do F1**, que têm o mesmo passo de 5,08 mm, com o corpo encostado na placa.

### 8.2 Bornes J1 e J2 e cabos

Os bornes MKDS 1,5/2-5,08 são horizontais, com a entrada do fio voltada para a borda da placa: J1 para a esquerda, J2 para a direita (figura 1).

1. **Entrada (J1):** cordão 2 × 0,75 mm² com plugue. Descascar 7 mm, crimpar ponteira de 0,75 mm² e apertar com chave de fenda de 2,5 mm a **0,5–0,6 N·m** (torque do fabricante para essa série [conferir no datasheet Phoenix]). Ligar fase em **L** e neutro em **N**, conforme a serigrafia. A placa não tem terra de proteção; o terra do laboratório não é ligado à fonte.
2. **Saída (J2):** cabo vermelho/preto de 1,0 mm² (3 A), com ponteiras de 1,0 mm²: vermelho em **+12 V**, preto em **0 V**, conforme a serigrafia.
3. **Alívio de tração:** cada cabo passa por uma abraçadeira presa nos dois furos de Ø 4 mm da base, junto ao borne (figura 2), deixando uma pequena folga entre a abraçadeira e o borne. Puxar o cabo não pode transmitir força ao borne nem às soldas.
4. Puxar levemente cada fio depois de apertado: ele não pode sair da ponteira nem do borne.

## 9. Fixação na base e proteção do conjunto

### 9.1 Chapa de base

Cortar a chapa de 130 × 120 mm (acrílico ou fenolite de 3 mm) e furar conforme a figura 2: os quatro furos de Ø 3,2 mm repetem H1–H4 deslocados de 10 mm, em (14; 14), (116; 14), (36,1; 106) e (94; 106). Os dois pares de furos de Ø 4 mm são das abraçadeiras dos cabos. Colar os quatro pés de borracha nos cantos. A margem de 10 mm em volta da placa protege as bordas e os bornes contra batidas.

### 9.2 Montagem

1. Parafusar os quatro espaçadores de náilon M3 × 10 na base, por baixo, com parafusos M3 × 8 de náilon.
2. Apoiar a placa nos espaçadores, com o cobre para baixo, e prender com os outros quatro parafusos de náilon, por cima. Apertar à mão (o náilon espana com aperto forte).
3. **Por que náilon:** H1 e H3 ficam do lado do primário, e um parafuso metálico, se tocar uma ilha ou trilha próxima, leva o potencial da rede para a base e para a mão de quem segura o conjunto. Com náilon a fixação não conduz.
4. Passar os cabos pelas abraçadeiras (seção 8.2).
5. Colar a etiqueta "ALTA TENSÃO – DESCARREGAR C1" na base, ao lado do primário.

### 9.3 Tampa opcional e ventilação

O enunciado dispensa o gabinete (Obs. 1). Para os ensaios na bancada, recomenda-se uma **tampa de acrílico transparente de 3 mm** (130 × 120 mm, mesma furação da base), apoiada em espaçadores de náilon somando 50 mm sobre os parafusos da placa. Com C1 de 40 mm sobram cerca de 8 mm de ar sob a tampa [M: medir depois de montar]. A tampa impede o toque acidental no primário por cima, mas deixa ver os componentes; as laterais ficam abertas para o ar subir pelas aletas dos dissipadores. Se a tampa for usada, repetir a medição de temperatura de Q1, D1 e T1 do `GUIA_MONTAGEM.md` (30 min a plena carga) **com a tampa**, porque ela reduz a convecção.

## 10. Inspeção final mecânica (antes da primeira energização)

| Item | Como verificar | Aceite |
|---|---|---|
| Fendas de isolação | lupa e luz por trás | contínuas, ≥ 1 mm de largura, sem lasca de cobre |
| Terminais cortados | régua na face de cobre | ≤ 2 mm além da solda; nenhuma ponta encostando em ilha vizinha |
| Ilhas | lupa | nenhuma ilha levantada ou trincada; filete de solda completo |
| D1 × HS2 | multímetro, escala de MΩ | circuito aberto |
| Q1 e D1 | luz contra a junta, mão | assentados, sem folga, sem trinca no encapsulamento |
| Dissipadores | mão (leve) | firmes nas patas, sem balançar; verticais |
| T1 | visual e mão | núcleo fechado e travado, presilhas sem tocar pinos, carretel apoiado com RTV |
| C1, L1, CX1, RV1 | mão (leve) | não balançam; RTV curado (24 h) |
| R5, R6, R15 | visual | corpo 2 mm acima da placa, sem encostar em vizinhos nem no C1 |
| Jumpers W1–W7 | lista da seção 7.3 | rentes, no lugar certo, nenhum cruzando a barreira |
| F1 | visual | no soquete (≤ 250 V~) ou soldado direto (> 250 V~), conforme a seção 8.1 |
| Cabos | puxar de leve | ponteiras firmes, L/N e +/− certos, abraçadeiras segurando o cabo |
| Fixação | mão | quatro parafusos de náilon apertados; a placa não encosta na base |
| Altura e folga | régua | altura total ≈ 55 mm; com tampa, folga ≥ 5 mm sobre o C1 [M] |
| Limpeza | lupa | sem respingo de solda, limalha de furação ou pó de fenolite na placa |

## 11. Pendências e cuidados que dependem das peças compradas

1. **FK 224:** variante ("220 1" ou "220 2") e forma de fixação (lingueta ou parafuso M3) conferidas na peça (seção 5.1).
2. **Carretel do T1:** número de pinos, passo, distância entre fileiras e diâmetro do pino medidos antes de furar a placa (seções 4.1 e 6).
3. **Alturas estimadas** (T1, C10–C12) medidas nas peças, para confirmar a folga da tampa opcional.
4. **NTC RT1:** a placa usa o SL10 10003 (17 J, disco de Ø ≈ 11 mm, passo de 7,8 mm, furos de 1,2 mm) desde o commit 3e88c48. Conferir o passo dos terminais da peça comprada antes de furar; o SL10 10002 (passo 5 mm) não serve nesta placa.

## Referências

1. IFSC. *Eletrônica de Potência II* – Aula 02: Perdas e dissipadores (montagem do semicondutor e do dissipador).
2. IFSC. *Eletrônica de Potência II* – Aula 04C: Projeto de transformadores de alta frequência (montagem do núcleo com entreferro).
3. IFSC. *Eletrônica de Potência II* – Aula 08: Layout de PCI e DFM (planejamento da PCI, estrutura mecânica, furação).
4. IFSC. *Projeto Semestral 2026-2* – Enunciado (Tema II, Possibilidade II, Obs. 1).
5. FISCHER ELEKTRONIK. *FK 224 SA 220 – U-shaped heatsink for TO-220*, catálogo, pág. C 11.
6. STMICROELECTRONICS. *STF13N65M2* (TO-220FP) e *STPS20150CT* (TO-220AB), datasheets.
7. BOYD/AAVID. *4880G – TO-220 mica insulator and shoulder bushing kit*.
8. PHOENIX CONTACT. *MKDS 1,5/2-5,08 – PCB terminal block*, datasheet (bitola e torque de aperto).
9. LITTELFUSE. *383 series TR5 fuses* e *560 series fuse holders*.
10. NICHICON. *UCY series* (dimensões do C1).
11. IPC. *IPC-2221B – Generic Standard on Printed Board Design* (furação e distâncias).
12. IEC. *IEC 62368-1 – Audio/video, information and communication technology equipment – Safety requirements* (isolação primário–secundário).
