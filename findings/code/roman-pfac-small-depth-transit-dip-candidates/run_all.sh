#!/bin/bash
# muse_transits chain. 1 worker at a time, load<35 gate re-checked before
# every launch, nice/ionice, threads=1 (set in each script + env here).
cd .
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate() {
  L=$(cut -d' ' -f1 /proc/loadavg)
  echo "gate check load=$L (need <35)"
  awk -v l="$L" 'BEGIN{exit !(l<35)}' || { echo "LOAD GATE >=35, aborting chain step"; exit 2; }
}
mkdir -p work/muse_transits/results
gate && nice -n 19 ionice -c3 .venv/bin/python code/muse_transits/01_bls.py real > work/muse_transits/results/log_real.txt 2>&1; echo "real rc=$?"
gate && nice -n 19 ionice -c3 .venv/bin/python code/muse_transits/01_bls.py scramble > work/muse_transits/results/log_scramble.txt 2>&1; echo "scramble rc=$?"
gate && nice -n 19 ionice -c3 .venv/bin/python code/muse_transits/01_bls.py inverted > work/muse_transits/results/log_inverted.txt 2>&1; echo "inverted rc=$?"
gate && nice -n 19 ionice -c3 .venv/bin/python code/muse_transits/01_bls.py inject > work/muse_transits/results/log_inject.txt 2>&1; echo "inject rc=$?"
gate && nice -n 19 ionice -c3 .venv/bin/python code/muse_transits/02_vet.py > work/muse_transits/results/log_vet.txt 2>&1; echo "vet rc=$?"
gate && nice -n 19 ionice -c3 .venv/bin/python code/muse_transits/04_catalogues.py > work/muse_transits/results/log_catalogues.txt 2>&1; echo "catalogues rc=$?"
gate && nice -n 19 ionice -c3 .venv/bin/python code/muse_transits/03_figures_summary.py > work/muse_transits/results/log_03.txt 2>&1; echo "figures rc=$?"
gate && nice -n 19 ionice -c3 .venv/bin/python code/muse_transits/03b_folded_candidates.py > work/muse_transits/results/log_03b.txt 2>&1; echo "folded4 rc=$?"
gate && nice -n 19 ionice -c3 .venv/bin/python code/muse_transits/05_make_entry.py > work/muse_transits/results/log_05.txt 2>&1; echo "entry rc=$?"
echo "CHAIN DONE"
# (appended 2026-12-13 after candidates figure/entry scripts were added)
