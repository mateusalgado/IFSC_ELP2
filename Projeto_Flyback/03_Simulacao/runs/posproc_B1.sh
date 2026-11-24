#!/bin/bash
# Pos-processamento do lote B1 (WSL). Uso: bash runs/posproc_B1.sh  (a partir de 03_Simulacao)
set -e
export ELP2_RUNS_LOCAL=/mnt/c/Users/mateu/ELP2_sim_runs/REV_B1
R=$ELP2_RUNS_LOCAL
cd /mnt/c/Users/mateu/ELP2/Projeto_Flyback/02_Calculos && python3 run_all.py > /dev/null && echo "calculos ok"
cd /mnt/c/Users/mateu/ELP2/Projeto_Flyback/03_Simulacao
python3 analisa_transitorios.py
python3 hiccup_tempos.py $R/curto_220V.raw 60 380
python3 plota_curto.py $R/curto_220V.raw 60 380
casos=$(ls $R/*.raw | grep -v '\.op\.raw' | xargs -n1 basename | sed 's/\.raw$//' | grep -v curto | grep -v pre_carga)
python3 plota.py $casos
echo "posproc ok"
