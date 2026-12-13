#!/bin/zsh
cd "$(cd "$(dirname "$0")/../.." && pwd)"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate() { while true; do L=$(cut -d" " -f1 /proc/loadavg); echo "gate load $L $(date -u +%H:%M:%S)"; awk -v l="$L" "BEGIN{exit !(l<27)}" && break; sleep 20; done; }
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_intrastars/01_setup.py > work/muse_intrastars/results/setup.log 2>&1
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_intrastars/02_measure.py > work/muse_intrastars/results/measure.log 2>&1
echo DONE $(date -u)
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_intrastars/03_checks.py > work/muse_intrastars/results/checks.log 2>&1
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_intrastars/04_pixel.py > work/muse_intrastars/results/pixel.log 2>&1
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_intrastars/04b_visual.py > work/muse_intrastars/results/pixel_visual.log 2>&1
# (next line is the original pixel step tail, kept harmless)
true # 2>&1
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_intrastars/05_figs.py > work/muse_intrastars/results/figs.log 2>&1
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_intrastars/06_make_entry.py > work/muse_intrastars/results/entry.log 2>&1
