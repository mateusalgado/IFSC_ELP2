#!/bin/bash
# Pós-processamento do lote de 28/11/2026 (R14 1,5 k / R19 866 Ω / C8 3,3 nF). Uso (WSL): bash runs/posproc_B1b.sh
set -e
export ELP2_RUNS_LOCAL=/mnt/c/Users/mateu/ELP2_sim_runs/REV_B
R=$ELP2_RUNS_LOCAL
cd /mnt/c/Users/mateu/ELP2/Projeto_Flyback/03_Simulacao
python3 -W ignore analisa_transitorios.py | tail -3
for c in curto_220V curto_264V curto_264V_amort curto_264V_50m curto_264V_drev; do
  echo "== $c"; python3 -W ignore analisa_curto.py $R/$c.raw 60 380 2>&1 | tail -3
done
for c in curto_220V curto_264V curto_264V_amort; do python3 -W ignore hiccup_tempos.py $R/$c.raw 60 380 2>&1 | tail -2; done
python3 -W ignore plota_curto.py $R/curto_220V.raw 60 380 2>&1 | tail -2
casos=$(ls $R/*.raw | grep -v '\.op\.raw' | xargs -n1 basename | sed 's/\.raw$//' | grep -v curto | grep -v pre_carga)
python3 -W ignore plota.py $casos 2>&1 | tail -5
echo "posproc ok"
