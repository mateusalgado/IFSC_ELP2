#!/bin/bash
# Janelas dos curtos da verificacao (264 V; sem/com R21; curto de 50 mohm; Schottky reverso). Uso (WSL, LTspice fechado): bash runs/curto_verif.sh
cd /mnt/c/Users/mateu/ELP2/Projeto_Flyback/03_Simulacao
export ELP2_RUNS_LOCAL=/mnt/c/Users/mateu/ELP2_sim_runs/REV_B1
R=$ELP2_RUNS_LOCAL
python3 analisa_curto.py $R/curto_264V.raw 60 380 2>&1 | tail -7
python3 analisa_curto.py $R/curto_264V_amort.raw 60 380 2>&1 | tail -7
python3 analisa_curto.py $R/curto_264V_50m.raw 60 100 2>&1 | tail -7
python3 analisa_curto.py $R/curto_264V_drev.raw 60 100 2>&1 | tail -7
python3 hiccup_tempos.py $R/curto_264V.raw 60 380 | grep -E "t_ate_uvlo|t_recarga|religou"
python3 hiccup_tempos.py $R/curto_264V_amort.raw 60 380 | grep -E "t_ate_uvlo|t_recarga|religou"
cd verificacao && python3 plota_curto_264.py && python3 plota_verificacao.py && ls -la *.png
