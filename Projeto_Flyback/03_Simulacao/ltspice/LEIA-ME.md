# Esquemático LTspice desenhado: regime 220 V / 100 %

Arquivos desta pasta:

- `flyback_regime_220V_100pct.asc`: esquemático desenhado (só símbolos padrão do LTspice; não precisa de .lib/.asy extra).
- `flyback_regime_220V_100pct_esquema.png`: imagem do esquemático para os slides. Ela foi desenhada por script a partir do .asc e não é uma captura de tela do LTspice; fontes e posição dos textos podem ser um pouco diferentes.
- `flyback_regime_220V_100pct.log`: resultado das medições (.meas) da simulação de conferência.

## Origem: gerado, não editar à mão

O .asc é gerado por `03_Simulacao/gera_asc.py` a partir de `netlists/regime_220V_100pct.net`, que por sua vez é gerado por `gera_netlist.py` com os valores da rev. B1.
Nós, valores, modelos e diretivas (.param, .model, .ic, .options, .tran, .save, .meas, K1) são copiados do netlist. O script só desenha.
Se os cálculos mudarem, rode:

```
python gera_netlist.py regime_220V_100pct
python gera_asc.py regime_220V_100pct --verifica
```

Com `--verifica`, o LTspice gera o netlist do .asc (`-netlist`) e o script o compara com o original, elemento por elemento (nós na mesma ordem e mesmos valores), e diretiva por diretiva.

## Como usar no LTspice

1. **File → Open** → `flyback_regime_220V_100pct.asc`.
   - O `.raw` tem cerca de 450 MB. Para não pesar no OneDrive, copie o .asc para `C:\Users\mateu\ELP2_sim_runs\` e rode lá, ou apague o .raw depois (o git ignora `*.raw`).
   - Desligue o WSL antes (`wsl --shutdown`): ele deixa o LTspice muito mais lento.
2. **Run** (botão do boneco correndo). São 100 ms de simulação, cerca de 50 s.
3. **Add Traces** (clique direito no gráfico, ou Ctrl+A no visualizador). Só aparecem os sinais da linha `.save`. Para ver outros, apague ou comente a `.save` (o .raw fica bem maior).
4. **View → SPICE Error Log** (Ctrl+L): resultados das `.meas` (Vo_avg, Vds_max, Ip_pk, potências...).

Sinais sugeridos (dê zoom em 2 ou 3 períodos de chaveamento no fim, por exemplo 99,95 a 100 ms):

| Sinal | O que mostra |
|---|---|
| `V(drain)` ou `V(drain,sw)` | tensão dreno-fonte: platô de reflexão + pico do grampo (cerca de 422 V) |
| `I(L_p)` / `Id(M1)` | corrente do primário / da chave (rampa até cerca de 2,06 A) |
| `V(gate)`, `V(drv)` | comando do gate (saída do UC3845) |
| `V(isns)` | sensor de corrente após o filtro RC, comparado ao limiar `V(uc_th)` |
| `V(snub)` | tensão do grampo RCD |
| `I(D_out)`, `V(secn)` | corrente e tensão do secundário (Schottky) |
| `V(vcc)` | alimentação do CI pelo auxiliar (cerca de 15,5 V) |
| `V(vo)` (ou `V(vo,sgnd)`) | saída 12,06 V; ripple de poucos mV |
| `V(comp)` | tensão de controle no pino COMP (cerca de 3,2 V) |
| `V(bulk)`, `I(V_ac)` | ondulação do bulk e corrente de entrada |

Para ligar dois nós por rótulo, o esquema usa o mesmo nome do netlist (drain, gate, sw, isns, vcc, comp, vo, sgnd...).
O UC3845 é o modelo comportamental do netlist, desenhado com fontes B, fontes PULSE e as portas digitais SCHMITT e SRFLOP. Os nós internos dele começam com `uc_`.

## Conferência (rodada em 23/11/2026, LTspice 26.1.1)

Netlist do .asc = netlist original: 75 elementos e 48 diretivas, sem diferenças.
As medições batem com `runs/regime_220V_100pct.log` dentro de 0,05 %, por exemplo Vo_avg 12,060 V e Vds_max 421,9 V (original 421,7 V).
As exceções são os dois ripples pico a pico, de poucos mV:

- `Vo_pp`: 3,34 mV contra 3,55 mV.
- `Ripple_total`: 6,89 mV contra 7,59 mV.

A diferença vem só da ordem dos elementos no netlist (o .asc lista os componentes na ordem do desenho), que muda a sequência de passos do solver.
Rodar o netlist original com as linhas na mesma ordem do .asc dá resultados idênticos aos do .asc, dígito por dígito.
