#!/bin/bash
cd /mnt/c/Users/mateu/ELP2/Projeto_Flyback/03_Simulacao
export ELP2_RUNS_LOCAL=/mnt/c/Users/mateu/ELP2_sim_runs/REV_B1
for c in $(ls $ELP2_RUNS_LOCAL/*.raw | grep -v '\.op\.raw' | xargs -n1 basename | sed 's/\.raw$//' | grep -v curto | sort | sed -n '8,40p'); do
  echo "== $c"; python3 plota.py $c 2>&1 | tail -1
done
