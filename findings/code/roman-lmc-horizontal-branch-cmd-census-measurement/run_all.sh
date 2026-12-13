#!/bin/bash
# muse_lmchb: sequential HB CMD census. 1 worker. Gate load<27 before each launch segment.
set -e
ROOT=$(cd "$(dirname "$0")/../.." && pwd); cd "$ROOT"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY="nice -n 19 ionice -c3 .venv/bin/python -u -W ignore"
gate() { L=$(cut -d" " -f1 /proc/loadavg); echo "load1=$L"; awk -v l="$L" "BEGIN{exit !(l<27)}" || { echo "load gate: not starting" >&2; exit 1; }; }
gate; $PY code/muse_lmchb/00_stepzero.py > work/muse_lmchb/00_stepzero.log 2>&1
gate; $PY code/muse_lmchb/01_census.py > work/muse_lmchb/01_census.log 2>&1
gate; $PY code/muse_lmchb/01b_ogle.py > work/muse_lmchb/01b.log 2>&1
gate; $PY code/muse_lmchb/02_fig.py > work/muse_lmchb/02_fig.log 2>&1
gate; $PY code/muse_lmchb/03_entry.py > work/muse_lmchb/03_entry.log 2>&1
echo DONE run_all
