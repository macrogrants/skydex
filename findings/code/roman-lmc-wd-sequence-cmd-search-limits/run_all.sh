#!/bin/bash
# muse_lmcwdseq sequential chain. 1 worker. Gate load<27 before each segment (brief <35; stricter AGENTS_COMMON gate honoured).
set -e
ROOT=$(cd "$(dirname "$0")/../.." && pwd); cd "$ROOT"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY="nice -n 19 ionice -c3 .venv/bin/python -u -W ignore"
gate() { L=$(cut -d" " -f1 /proc/loadavg); echo "load1=$L"; awk -v l="$L" "BEGIN{exit !(l<27)}" || { echo "load gate: not starting" >&2; exit 1; }; }
gate; $PY code/muse_lmcwdseq/00_inventory.py > work/muse_lmcwdseq/results/00_inventory.log 2>&1
gate; $PY code/muse_lmcwdseq/01_select.py > work/muse_lmcwdseq/results/01_select.log 2>&1
gate; $PY code/muse_lmcwdseq/02_gaia_dedupe.py > work/muse_lmcwdseq/results/02_gaia_dedupe.log 2>&1
gate; $PY code/muse_lmcwdseq/03_fig_entry.py > work/muse_lmcwdseq/results/03_fig_entry.log 2>&1
echo DONE run_all muse_lmcwdseq
