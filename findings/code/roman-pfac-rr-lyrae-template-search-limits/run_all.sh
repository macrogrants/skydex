#!/bin/bash
# muse_rrpfsc full chain. Run from project root: bash code/muse_rrpfsc/run_all.sh
# 1 worker, load<35 gate re-checked before each launch, nice/ionice, threads=1.
set -u
cd .
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
for mode in real scramble inverted inject; do
  load=$(cut -d' ' -f1 /proc/loadavg)
  echo "$(date -u +%FT%TZ) gate check before $mode load=$load (require <35)" | tee -a work/muse_rrpfsc/results/log_gate.txt
  while awk -v l="$load" 'BEGIN{exit !(l>=35)}'; do
    sleep 20
    load=$(cut -d' ' -f1 /proc/loadavg)
    echo "$(date -u +%FT%TZ) gate still closed load=$load" >> work/muse_rrpfsc/results/log_gate.txt
  done
  echo "$(date -u +%FT%TZ) launching $mode load=$load" | tee -a work/muse_rrpfsc/results/log_gate.txt
  nice -n 19 ionice -c3 .venv/bin/python code/muse_rrpfsc/01_rr.py $mode > work/muse_rrpfsc/results/log_01_${mode}.txt 2>&1
  echo "$(date -u +%FT%TZ) DONE $mode rc=$?" | tee -a work/muse_rrpfsc/results/log_gate.txt
done
for step in 02_vet 03_figures_summary 04_catalogues 05_make_entry; do
  load=$(cut -d' ' -f1 /proc/loadavg)
  echo "$(date -u +%FT%TZ) launching $step load=$load" | tee -a work/muse_rrpfsc/results/log_gate.txt
  nice -n 19 ionice -c3 .venv/bin/python code/muse_rrpfsc/${step}.py > work/muse_rrpfsc/results/log_${step}.txt 2>&1
  echo "$(date -u +%FT%TZ) DONE $step rc=$?" | tee -a work/muse_rrpfsc/results/log_gate.txt
done
echo "$(date -u +%FT%TZ) CHAIN DONE" | tee -a work/muse_rrpfsc/results/log_gate.txt
