#!/bin/sh
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
L=work/muse_paalign/chain.log
: > "$L"
sh code/muse_paalign/gated_run.sh "$L" $PY code/muse_paalign/01_select_fetch.py
sh code/muse_paalign/gated_run.sh "$L" $PY code/muse_paalign/02_build.py
sh code/muse_paalign/gated_run.sh "$L" $PY code/muse_paalign/03_measure.py
sh code/muse_paalign/gated_run.sh "$L" $PY code/muse_paalign/04_figures.py
sh code/muse_paalign/gated_run.sh "$L" $PY code/muse_paalign/05_make_entry.py
# tables bundling is done inside 05_make_entry.py
sh code/muse_paalign/gated_run.sh "$L" $PY code/muse_paalign/06_tables.py
echo DONE >> "$L"
