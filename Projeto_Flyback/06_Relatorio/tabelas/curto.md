| Janela (S, 220 VAC) | Id(Q1) máx (A) | I<sub>p</sub> máx (A) | B equiv. (T) | I(D1) máx (A) | I(D1) rms (A) | V<sub>ds</sub> máx (V) | VCC mín (V) | V<sub>o</sub> máx (V) | P<sub>D1</sub> média (W) |
|---|---|---|---|---|---|---|---|---|---|
| antes do curto (55–60 ms) | 2,10 | 2,10 | 0,17 | 13,8 | 4,9 | 423 | 16,32 | 12,07 | – |
| aplicação (2 ms) | 8,21 | 8,21 | 0,67 | 57,9 | 22,6 | 570 | 16,26 | 12,07 | 16,30 |
| curto sustentado | 3,49 | 3,49 | 0,29 | 25,7 | 15,7 | 434 | 7,60 | 0,18 | 9,77 |
| recuperação | 3,47 | 3,47 | 0,28 | 24,0 | 4,4 | 458 | 8,18 | 12,06 | 1,37 |

Releitura do .raw (`hiccup_tempos.py`): 230 ms do início do curto até o UVLO (cálculo: 165 ms), 127 ms desligado até religar (cálculo: 133 ms). O curto foi removido em 380 ms, com o CI ainda desligado; o CI religou em 417,0 ms e a saída voltou a 12 V pela partida normal (VCC = 15,09 V e subindo em 460 ms).

Janelas do .raw (`analisa_curto.py`): na aplicação, 130 pulsos de comando em 2 ms com Id(Q1) até 8,21 A (B equivalente 0,67 T no modelo linear); no curto sustentado o comando pula ciclos (frequência média 46 kHz) com Id(Q1) até 3,49 A e VCC mínimo 7,60 V; após a remoção do curto, V<sub>o</sub> volta a 11,4 V em 45,8 ms.
