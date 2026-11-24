# Modelos SPICE oficiais: origem dos arquivos

Todos os arquivos desta pasta foram baixados em **23/11/2026** dos sites dos próprios fabricantes.
Cada download ficou numa subpasta própria e não foi editado.
Dos `.zip`, só os arquivos de texto `.lib` foram extraídos; os `.OLB`, `.DSN` e `.opj` do OrCAD ficaram dentro do zip.
Nada desses pacotes foi executado: os arquivos são só lidos pelo LTspice (`.lib` / `.include`).
O hash é o SHA-256 (16 primeiros dígitos) do arquivo como ficou no disco.

| Peça na placa | Fabricante | URL | Arquivo (tamanho) | SHA-256 | Uso no esquemático |
|---|---|---|---|---|---|
| Q1 STF13N65M2 | STMicroelectronics | https://www.st.com/resource/en/spice_model/stf13n65m2_spice.zip (link da aba *CAD resources* de https://www.st.com/en/power-transistors/stf13n65m2.html) | `stf13n65m2_spice.zip` (10 624 B) → `STF13N65M2_V2.LIB`, `_V3.LIB`, `_TN.LIB` | zip `0f3829fc89439182`; V2 `18b101cf0f3fef36` | `STF13N65M2_V2`: modelo com temperatura pelo `TEMP` da simulação, 3 pinos D G S. O V3 tem dois pinos térmicos a mais (Tj, Tcase) e não foi usado. |
| D1 STPS20150CT | STMicroelectronics | https://www.st.com/resource/en/spice_model/st_power_schottky_diodes_pspice_models_v6.zip (link da página https://www.st.com/en/diodes-and-rectifiers/stps20150c.html) | `st_power_schottky_diodes_pspice_models_v6.zip` (180 341 B) → `ST_POWER_SCHOTTKY_V10.LIB` | zip `36169e895d25ae28`; lib `633fb9263215d27c` | subcircuito `STPS20150CT` (anodo 1, catodo 2, anodo 3), igual ao TO-220AB da placa |
| U1 UC3845BN | Texas Instruments | https://www.ti.com/lit/zip/slum533 (página do UC3845: *Design & development → Simulation model*, "UCCx8C45 Unencrypted PSpice Transient Model") | `slum533.zip` (5 150 B) → `ucc28c45_trans_unencrypted.lib` | zip `b3de7ce0cad1de26`; lib `0ff6a97b9c21edf9` | modelo do UCC28C45/UCC38C45 (equivalente BiCMOS do UC3845, mesmo UVLO 8,4/7,6 V). Para o LTspice usamos uma cópia convertida em `../modelos_proprios/ucc28c45_ltspice.lib` (ver abaixo). |
| U2 TL431ACLP | Texas Instruments | https://www.ti.com/lit/zip/slvm071 (página do TL431, "TL431 Family Unencrypted PSpice Transient and AC Model", rev. B) | `slvm071b.zip` (133 596 B) → `TL431_PSPICE_AIO_30NOV2017/TL431_PSPICE/TL431.lib` | zip `4088a3a91d919311`; lib `7192f0f1383b70be` | subcircuito `TL431` (K A REF); no LTspice entra a cópia `../modelos_proprios/tl431_ltspice.lib`, com N do grampo interno e a referência do comparador corrigidos (ver abaixo) |
| D2 UF4007 | Vishay | https://www.vishay.com/docs/88184/uf4007.txt (aba *Design Tools* de https://www.vishay.com/en/product/88755/) | `uf4007.txt` (513 B) | `397fc424c372501d` | `.model UF4007`, sem alteração |
| D4 UF4004 | Vishay | https://www.vishay.com/docs/88183/uf4002.txt (mesma página; a Vishay só publica UF4002 e UF4007 dessa família) | `uf4002.txt` (523 B) | `385050300575dc41` | os parâmetros do UF4002 com BV = 400 V viram o `.model UF4004` em `../modelos_proprios/proprios.lib` |
| BR1 GBU4J | Vishay | https://www.vishay.com/docs/88055/gbu4m.txt (aba *Design Tools* de https://www.vishay.com/en/product/88614/; a Vishay só publica GBU4G e GBU4M dessa família) | `gbu4m.txt` (663 B) | `61a367803016068e` | subcircuito `gbu4m` (mesma família e mesmo encapsulamento; BV 1000 V em vez de 600 V, sem efeito com 373 V de pico) |

## Peças sem download

- **D3 1N4148**: `.model 1N4148` da biblioteca padrão do LTspice (`lib/cmp/standard.dio`, marcado *mfg=OnSemi*).
- **U3 LTV-817M**: a Lite-On não publica modelo SPICE (busca em 23/11/2026).
  Usamos o `PC817.sub` que vem com o LTspice (Linear Technology), equivalente pino a pino.
  O CTR é ajustado pelo parâmetro `Igain` para o meio do rank B, dentro de `../modelos_proprios/proprios.lib`.
- **L2 RLB0914-3R3ML**: a Bourns não publica modelo SPICE. Usamos o indutor ideal do LTspice, 3,3 µH com Rser = 27 mΩ (DCR máxima do datasheet).
- **T1, L1, RV1** (transformador enrolado no laboratório, choke Schaffner e varistor TDK) não têm modelo de fabricante.
  Os modelos são nossos, em `../modelos_proprios/proprios.lib`.

## Licença e uso

- **ST**: os cabeçalhos dizem que os modelos representam um dispositivo típico, sem garantia, e que o datasheet prevalece.
  O uso é livre para simulação de projetos com peças ST.
- **TI** (modelos feitos pela AEi Systems): "provided solely on an *as is* basis", sem garantia, para uso de clientes da TI.
  Não redistribuir comercialmente; o uso aqui é acadêmico, dentro do projeto.
- **Vishay** (modelos feitos pela Thomatronik GmbH, 1999–2000): copyright da Thomatronik, distribuídos gratuitamente pela Vishay para simulação.
- **LTspice** (1N4148, PC817): biblioteca que acompanha o LTspice (Analog Devices), uso livre com o simulador.

Os pacotes ficam no repositório só como referência e para o esquemático rodar quando a pasta é copiada.
Se o repositório ficar público, conferir com o professor se é melhor trocar os `.zip` por estes links.

## Como os arquivos foram obtidos

- **TI e Vishay**: download direto (`curl`) das URLs acima.
- **ST**: o site recusa clientes de script (timeout).
  Os `.zip` foram baixados pelo navegador, da própria página do produto, e salvos no disco sem alteração.
  O SHA-256 calculado no navegador é igual ao do arquivo gravado.

## Conversões necessárias para o LTspice (modelos da TI)

`../converte_modelos_ti.py` gera cópias adaptadas em `../modelos_proprios/`. Os originais desta pasta não mudam.

| Cópia | Alterações |
|---|---|
| `ucc28c45_ltspice.lib` | (a) `VSWITCH` → `SW` em 4 linhas (explicado abaixo). (b) `V3 13 10` → `V3 13 10 0` em 2 linhas: é o amperímetro da corrente do VREF, usado em `GB6`. O PSpice assume 0 V quando falta o valor; aqui o 0 fica escrito e o aviso "Missing value" some. |
| `tl431_ltspice.lib` | (a) `.model DCLAMP` com `n=0.001` → `n=0.1`. Com N = 0,001 o LTspice avisa "Emission coefficient too small" e o passo de tempo cai quando o grampo interno conduz. Com 0,05 o aviso continua; com 0,1 some (teste em `testes/dn.net`). O grampo continua abrupto: cerca de 6 mV por década de corrente. (b) `E_E27`: `V(11,0)` → `V(11,6)`. O modelo da TI mede o pino REF contra o **terra global** (nó 0), não contra o anodo, e só vale com o anodo no terra. Na flyback o anodo do U2 está no SGND isolado; com o SGND fora de 0 V, o limiar de 2,495 V se deslocava e a saída perdia a regulação. Medindo contra o anodo, o modelo fica idêntico ao original quando o anodo está no terra. |

### Detalhe da troca VSWITCH → SW

O modelo da TI declara as chaves do UVLO e do oscilador como `.MODEL ... VSWITCH (RON ROFF VT VH)`.
O LTspice aceita o tipo `VSWITCH`, mas com a semântica do PSpice (VON/VOFF) e ignora VT/VH.
Com isso a chave do UVLO fecha com cerca de 0,5 V, e a simulação trava quando o VCC passa por 6 V.
Os testes ficaram em `C:\Users\mateu\ELP2_sim_runs\REAL\testes\`: `t4.net` mostra a diferença; `t1`/`t3` são os que travaram.

Na troca `VSWITCH` → `SW`, os parâmetros continuam os mesmos.
Com ela, o UVLO liga em 8,40 V e desliga em 7,6 V, e o oscilador fica em 128 kHz com RT = 6,04 kΩ e CT = 2,2 nF (fsw = 64,0 kHz).
O arquivo original desta pasta não foi alterado.
