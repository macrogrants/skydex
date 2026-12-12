#!/bin/bash
# muse_expdisk run order. Each numeric step is gated on 1-min load <27 (nothing at >=32),
# 1 worker, nice -n 19 ionice -c3, thread env=1. Run from project root.
set -e; cd the project root
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate(){ while :; do L=$(cut -d" " -f1 /proc/loadavg); if awk -v l="$L" "BEGIN{exit !(l<27)}"; then break; fi; sleep 20; done; }
for p in 1049 1062 1084; do gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_expdisk/01_build_parent.py $p; done
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_expdisk/02_stamps.py
# blind visual classification -> work/muse_expdisk/classifications.csv (code,class,comment)
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_expdisk/04_fractions.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_expdisk/07_inject.py
.venv/bin/python code/muse_expdisk/05_summary.py
.venv/bin/python code/muse_expdisk/03_checks.py work/muse_expdisk/highlighted.csv 10
.venv/bin/python code/muse_expdisk/06_make_entry.py
