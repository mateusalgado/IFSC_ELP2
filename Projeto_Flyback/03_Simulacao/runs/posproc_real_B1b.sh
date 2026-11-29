#!/bin/bash
# Figuras do LTspice com modelos oficiais e curto 264 V (lote de 28/11/2026). Uso (WSL): bash runs/posproc_real_B1b.sh
set -e
cd /mnt/c/Users/mateu/ELP2/Projeto_Flyback/03_Simulacao/verificacao
ELP2_RUNS_LOCAL=/mnt/c/Users/mateu/ELP2_sim_runs/REV_B python3 -W ignore plota_curto_264.py
cd ../ltspice_real
python3 -W ignore plota_real.py 2>&1 | tail -3
python3 -W ignore prints_ltspice.py 2>&1 | tail -3
python3 -W ignore desenha_esquema.py flyback_real_220V_100pct.asc prints/00_esquema_220V.png 2>&1 | tail -1
python3 -W ignore gera_comparacao.py 2>&1 | tail -2
cd ../..
cp 03_Simulacao/verificacao/fig_curto_264V_amort.png 06_Relatorio/assets/
for f in 03_Simulacao/ltspice_real/prints/[0-9][0-9]_*.png; do cp $f 06_Relatorio/assets/lt_$(basename $f); done
cd 02_Calculos && python3 verificacao_blocos.py | tail -3
echo "ok"
