# Esquemático LTspice "como o real" (modelos dos fabricantes)

Esta pasta tem o esquemático LTspice da fonte flyback 12 V / 3 A (rev. B1).
Ele tem os **mesmos componentes, referências, valores e ligações do KiCad** (`04_KiCad/netlist.net`) e usa os **modelos SPICE dos fabricantes** onde eles funcionam.
Cada peça da placa é um símbolo só (U1, U2, U3, T1, L1, Q1, D1, BR1, RV1...).
Os modelos internos não aparecem desenhados.
Os rótulos de rede têm os nomes da placa, para "medir" no LTspice nos mesmos pontos de teste da bancada.

A comparação com a teoria e com a simulação ajustada (`03_Simulacao/gera_netlist.py`) está em [COMPARACAO.md](COMPARACAO.md).
As figuras estão em [prints/](prints/LEGENDAS.md).
As medições por ponto de teste e as capturas de tela das curvas no LTspice, por componente, estão em [CADERNO_MEDICOES.md](CADERNO_MEDICOES.md).
Para refazer: `caderno_medicoes.py` (Python do KiCad) mede nos `.raw` e escreve as vistas; `captura_ltspice.ps1` abre cada `.raw` no LTspice e salva a janela em `capturas/`.

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `flyback_real_220V_100pct.asc` | regime, 220 V~ / 60 Hz, carga 4 Ω (3 A) |
| `flyback_real_90V_100pct.asc` | regime, 90 V~ / 50 Hz, 4 Ω |
| `flyback_real_264V_100pct.asc` | regime, 264 V~ / 60 Hz, 4 Ω |
| `flyback_real_264V_5pct.asc` | regime, 264 V~, carga leve 80 Ω (5 %, 0,15 A) |
| `flyback_real_partida_90V.asc` | partida a 90 V~ com carga plena (C1 carregado, VCC logo acima do UVLO) |
| `*.asy` | símbolos das peças com modelo em subcircuito (U1 DIP-8, T1, L1, BR1, D1, U2, U3, RV1), com os números de pino da placa |
| `modelos_oficiais/` | modelos baixados dos fabricantes, sem alteração. Origem, data, hash e licença em [modelos_oficiais/FONTES.md](modelos_oficiais/FONTES.md) |
| `modelos_proprios/proprios.lib` | modelos nossos: T1, L1, RV1, U3 (PC817 com o CTR do LTV-817M rank A; o rank B continua disponível como LTV817M_B), UF4004, os alternativos `STF13N65M2_AJ` e `UC3845_AJ` e os adaptadores do U1 |
| `modelos_proprios/ucc28c45_ltspice.lib`, `tl431_ltspice.lib` | cópias dos modelos da TI adaptadas ao LTspice, geradas por `converte_modelos_ti.py` (ver COMPARACAO.md, seção 3) |
| `gera_asc_real.py` | gera os `.asc` e os `.asy`; com `--verifica`, netlista no LTspice e confere peça a peça contra o netlist do KiCad |
| `executa_real.py` | roda os casos em lote (fora do repositório) e grava `medidas_real.json`; os logs vão para `logs/` |
| `prints_ltspice.py`, `plota_real.py`, `desenha_esquema.py` | figuras (Python do WSL, com matplotlib) |

Os `.asc` são gerados por script; não edite à mão.
Para mudar algo, altere `gera_asc_real.py` (lista `P(...)`, que segue o KiCad) e rode:

```
"C:\Program Files\KiCad\10.0\bin\python.exe" gera_asc_real.py --verifica
```

## Como abrir e rodar

1. **Grave o `.raw` fora do repositório e do OneDrive.** Copie a pasta `ltspice_real` inteira para, por exemplo, `C:\Users\mateu\ELP2_sim_runs\REAL\` e abra o `.asc` de lá. O `executa_real.py` já faz isso.
   - Os `.raw` têm 200-350 MB.
   - Com o OneDrive sincronizando um arquivo que cresce, o LTspice fica muito mais lento.
2. **File → Open** e escolha um `flyback_real_*.asc`.
   - Os `.asy` e as pastas `modelos_oficiais/` e `modelos_proprios/` precisam ficar junto do `.asc`; as linhas `.lib` são relativas a essa pasta.
   - `PC817.sub` e `standard.dio` (1N4148) vêm com o próprio LTspice.
3. **Run**. Tempo esperado nesta máquina, rodando um caso por vez:

   | Caso | Simulado | Execução |
   |---|---|---|
   | 220 V / 100 % | 21,7 ms | ~45 s |
   | 90 V / 100 % | 25 ms | ~60 s |
   | 264 V / 100 % | 21,7 ms | ~45 s |
   | 264 V / 5 % | 26,7 ms | ~35 s |
   | partida 90 V | 25 ms | ~65 s |

   - Não rode dois LTspice ao mesmo tempo: cada um usa todos os núcleos, e os dois ficam várias vezes mais lentos.
   - Se o WSL estiver ligado e sem uso, `wsl --shutdown` também ajuda.
   - Cada caso começa perto do regime pela `.ic`, acomoda por 5 a 10 ms e mede 1 ciclo da rede.
4. **View → SPICE Error Log** (Ctrl+L) mostra as medições: Vo_avg, Vo_pp, Vds_max, Ip_pk, Ip_rms, Is_pk, Is_rms, Vd_min, Vcc_avg, Vcomp_avg, Pin, Po, Eff, Pmos, Pdiode, Psnub, fsw...
   Se uma simulação for interrompida no meio, o LTspice não abre o `.raw` ("Unexpected file format"); rode de novo até o fim.

## Pontos de teste (iguais aos da placa)

Os rótulos de rede têm o nome do ponto de teste. No esquemático, cada um tem uma etiqueta `TPn` ao lado de um dos rótulos.

| TP | Rede no LTspice | Como plotar | O que se vê |
|---|---|---|---|
| TP1 BULK | `BULK` | `V(bulk)` | tensão no C1 e ondulação de 100/120 Hz |
| TP2 DRAIN | `DRAIN` | `V(drain)` | platô de reflexão e pico do grampo |
| TP3 SW | `SW` | `V(sw)` | tensão em R9 // R10 (0,34 Ω) = corrente da chave × 0,34 Ω, com o pico de borda |
| TP4 GATE | `GATE` | `V(gate)` | comando do MOSFET |
| TP5 VCC | `VCC` | `V(vcc)` | alimentação do UC3845 |
| TP6 VREF | `VREF` | `V(vref)` | 5 V do UC3845 |
| TP7 COMP | `COMP` | `V(comp)` | tensão de controle |
| TP8 CS | `CS` | `V(cs)` | sensor de corrente depois do filtro R11/C3 (pino 3) |
| TP9 PGND | `0` (terra) | referência do primário | |
| TP10 VO | `VO` | `V(vo,sgnd)` | saída 12 V |
| TP11 SGND | `SGND` | referência do secundário | |

O SGND é isolado do PGND, como na placa.
No simulador, a referência CC dele é a resistência de isolação de 10 MΩ entre primário e secundário, dentro do modelo do T1 (`RISO`).
Por isso `V(vo)` sozinho fica perto de 12 V, mas o SGND oscila alguns volts em relação ao terra 0 (corrente de modo comum pelo CY1).
**Meça sempre o secundário contra o SGND**, por exemplo `V(vo,sgnd)`, como na bancada com a garra no TP11.

Correntes úteis (**Add Traces** ou clique no pino com o "alicate"):

| Sinal | Significado |
|---|---|
| `Ix(T1:P1)` | corrente do primário (entra pelo pino 1 do T1) |
| `-Ix(D1:2)` | corrente do diodo de saída (sai pelo catodo, pino 2) |
| `Ix(Q1:drain)` | corrente de dreno |
| `-I(VREDE)` | corrente da rede |
| `I(RCARGA)` | corrente de carga |
| `Ix(U1:VCC)` | consumo do UC3845 |

Outros sinais: `V(aux)` (auxiliar), `V(t1_s2)` (anodos do D1), `V(d1_k)` (catodo do D1 = C10-C12), `V(d2_k)` (grampo), `V(rc)` (pino 4), `V(drv)` (pino 6), `V(ka)` e `V(u2_ref)` (TL431).

## Como mudar tensão de rede e carga

Na linha `.param`:

```
.param VAC=220 FREDE=60 VPK={VAC*sqrt(2)} RLOAD=4 RNTC=1.9 RREDE=0.3 FASE=0.00
```

- `VAC`: tensão eficaz da rede. `FREDE`: frequência (50 Hz para 90 V, como nos cálculos).
- `RLOAD`: carga em J2. 4 Ω = 3 A (100 %), 8 Ω = 50 %, 40 Ω = 10 %, 80 Ω = 5 %.
- `RNTC`: resistência do NTC RT1. 1,9 Ω aquecido; 10 Ω a frio, na partida.
- `RREDE`: impedância da rede (Rser da fonte VREDE).
- Ajuste também a `.ic`, que dá o ponto de partida perto do regime: `V(bulk)` ≈ 0,97 × VAC × √2, `V(d2_k)` ≈ V(bulk) + 110 V, e `V(comp)`, `V(ka)`, `V(vcc)` do caso mais parecido.
  - O `V(rc)=1.5` fixa o oscilador do UC3845 no ponto de operação inicial. Não tire.
  - Se a `.ic` não combinar com o caso, a simulação ainda converge, mas a saída demora mais a acomodar: o integrador R18·C14 tem constante de tempo de 5,8 ms. Aumente o tempo da `.tran`.
- Para varrer, use `.step param RLOAD list 4 8 40`. Cada passo soma o tempo de um caso.

## Modelos usados

| Peça | Modelo | Origem |
|---|---|---|
| D1 STPS20150CT | `STPS20150CT` | ST (oficial) |
| D2 UF4007 | `UF4007` | Vishay (oficial) |
| D4 UF4004 | parâmetros do `uf4002` com BV = 400 V | Vishay (oficial, da mesma família) |
| BR1 GBU4J | `gbu4m` | Vishay (oficial, da mesma família) |
| U2 TL431 | `TL431` | TI (oficial; cópia com o REF medido contra o anodo e N do grampo = 0,1) |
| D3 1N4148 | `1N4148` | biblioteca do LTspice (onsemi) |
| U3 LTV-817M | `PC817` com Igain = 1,0 m (CTR ≈ 1,23 a 5 mA e 1,05 a 2 mA, meio do rank A; Igain = 0,7 m dá o CTR mínimo do rank A, 0,82 a 5 mA) | biblioteca do LTspice; a Lite-On não publica modelo |
| **Q1 STF13N65M2** | **`STF13N65M2_AJ`** (VDMOS da simulação ajustada) | nosso. O oficial ST `STF13N65M2_V2` diverge no circuito completo |
| **U1 UC3845BN** | **`UC3845_AJ`** (comportamental da simulação ajustada, 8 pinos) | nosso. O oficial TI `UC3845BN` (UCC28C45 + adaptador) trava no circuito completo |
| T1, L1, RV1 | `T1_EE30_15_14_30_5_7`, `CHOKE_CM_RN214`, `VAR_S14K275` | nossos |
| L2 RLB0914 | indutor do LTspice 3,3 µH, Rser 27 mΩ | sem modelo da Bourns |
| capacitores | Rser = ESR do datasheet (C1 0,8 Ω; C5 80 mΩ; C10-C12 19 mΩ; C13 40 mΩ) | |

Para testar os modelos oficiais do Q1 e do U1, troque o *Value* do símbolo para `STF13N65M2_V2` ou `UC3845BN`.
Na partida, use `UC3845BN_ST`, a versão "START" do modelo TI.
Também dá para gerar tudo com eles: `set ELP2_Q1=STF13N65M2_V2` e/ou `set ELP2_U1=UC3845BN` antes de `gera_asc_real.py`.
Neste circuito eles divergem ou travam depois de alguns milissegundos; veja COMPARACAO.md.
