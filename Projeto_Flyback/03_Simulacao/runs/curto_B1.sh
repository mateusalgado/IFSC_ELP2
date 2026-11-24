#!/bin/bash
# Janelas do curto-circuito (rev. B1). Uso (WSL): bash runs/curto_B1.sh
cd /mnt/c/Users/mateu/ELP2/Projeto_Flyback/03_Simulacao
export ELP2_RUNS_LOCAL=/mnt/c/Users/mateu/ELP2_sim_runs/REV_B1
python3 analisa_curto.py $ELP2_RUNS_LOCAL/curto_220V.raw 60 380 2>&1 | tail -15
