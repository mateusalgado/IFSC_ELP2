"""Gera cópias dos modelos OFICIAIS da TI adaptadas ao LTspice, em modelos_proprios/. Os originais não mudam.

1) UC3845 (TI SLUM533, UCC28C45/UCC38C45) -> modelos_proprios/ucc28c45_ltspice.lib
   a) ".MODEL ... VSWITCH (RON ROFF VT VH)" -> ".MODEL ... SW (...)": a TI escreve os limiares com VT/VH (nomes do
      LTspice). O LTspice aceita "VSWITCH", mas com a semântica do PSpice (VON/VOFF), e ignora VT/VH: a chave do
      UVLO fecha já com 0,5 V e o modelo trava quando o VCC passa por 6 V (testes/t4.net, 23/11/2026).
      Com SW os limiares ficam os da TI: UVLO 8,4/7,6 V; oscilador entre 0,5 V e 2,4 V.
   b) "V3 13 10" (sem valor; no PSpice vale 0 V) -> "V3 13 10 0": é o amperímetro da corrente do VREF, usado por
      GB6 (I(V3)). O valor pretendido é 0 V; escrever explicitamente tira o aviso "Missing value" do LTspice.
2) TL431 (TI SLVM071B) -> modelos_proprios/tl431_ltspice.lib
   ".model DCLAMP d ... n=0.001" -> n=0.1: com N = 0,001 o LTspice avisa "Emission coefficient too small" e o
   passo de tempo despenca quando o grampo interno conduz. Com N = 0,1 (0,05 ainda dá o aviso) o grampo continua abrupto
   (0,1 x 26 mV x ln 10 = 6 mV por década de corrente).
   "E_E27 VREF 0 VALUE { IF(V(11,0)<2.495,V(11,0),2.495) }" -> V(11,6): o modelo TI mede o pino REF (11) contra o
   TERRA GLOBAL (nó 0) e não contra o anodo (6); só vale com o anodo no terra. Na flyback o anodo do U2 fica no SGND
   (secundário isolado), que não é o nó 0: com o SGND fora de 0 V o limiar se desloca e a saída perdia a regulação
   (Vo caía para 9-10 V entre os picos de carga do bulk, quando o SGND voltava a ~0 V). Medindo contra o anodo, o
   modelo fica idêntico ao original quando o anodo está no terra e correto quando não está.
Só lê texto dos arquivos baixados (não executa nada deles).
"""
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
OF = HERE / "modelos_oficiais"
PR = HERE / "modelos_proprios"


def cabecalho(src, mud):
    return ("* ==== CÓPIA ADAPTADA AO LTspice (gerada por converte_modelos_ti.py; não editar) ====\n"
            f"* Origem: modelos_oficiais/{src.relative_to(OF).as_posix()}\n"
            + "".join(f"* Alteração: {m}\n" for m in mud)
            + "* Nada mais foi alterado.\n* ==============================================================================\n")


def converte(src, dst, regras):
    txt = src.read_text(encoding="latin-1")
    mud = []
    for padrao, novo, n_esp, desc in regras:
        txt, n = re.subn(padrao, novo, txt)
        assert n == n_esp, (desc, n)
        mud.append(f"{desc} ({n} ocorrência{'s' if n > 1 else ''})")
    dst.write_text(cabecalho(src, mud) + txt, encoding="latin-1")
    print("gerado", dst.name, "|", "; ".join(mud))


converte(OF / "ti_uc3845/UCC28C45_PSPICE_TRANS_UNENCR_16MAR2016/ucc28c45_trans_unencrypted.lib", PR / "ucc28c45_ltspice.lib",
         [(r"(?im)^(\.MODEL\s+\S+\s+)VSWITCH\b", r"\1SW", 4, "'.MODEL ... VSWITCH' -> '.MODEL ... SW' (mesmos RON/ROFF/VT/VH)"),
          (r"(?m)^V3 13 10[ \t]*$", "V3 13 10 0", 2, "'V3 13 10' -> 'V3 13 10 0' (valor implícito do PSpice escrito)")])
converte(OF / "ti_tl431/TL431_PSPICE_AIO_30NOV2017/TL431_PSPICE/TL431.lib", PR / "tl431_ltspice.lib",
         [(r"(?m)^\+ n=0\.001[ \t]*$", "+ n=0.1", 1, "DCLAMP n=0.001 -> n=0.1"),
          (r"IF\(V\(11,0\)<2\.495,V\(11,0\),2\.495\)", "IF(V(11,6)<2.495,V(11,6),2.495)", 1,
           "E_E27: V(11,0) -> V(11,6) (REF medido contra o anodo, não contra o terra global)")])
