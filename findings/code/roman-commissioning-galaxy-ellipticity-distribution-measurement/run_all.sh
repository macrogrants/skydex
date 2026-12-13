#!/bin/sh
set -e
# run from the project root
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
L=work/muse_galellip/chain.log
: > "$L"
for p in 1049 1062 1084; do sh code/muse_galellip/gated_run.sh "$L" $PY code/muse_galellip/01_build.py $p; done
sh code/muse_galellip/gated_run.sh "$L" $PY code/muse_galellip/02_measure.py
sh code/muse_galellip/gated_run.sh "$L" $PY code/muse_galellip/03_figures.py
sh code/muse_galellip/gated_run.sh "$L" $PY code/muse_galellip/04_planted.py
sh code/muse_galellip/gated_run.sh "$L" $PY code/muse_galellip/05_make_entry.py
echo DONE >> "$L"
