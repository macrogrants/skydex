#!/bin/bash
# muse_lmcceph: sequential catalogue-level CMD strip census. 1 worker.
# Gate: read 1-min load before EACH step; start only <27, nothing >=32.
set -e
cd "./../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY="nice -n 19 ionice -c3 .venv/bin/python -u -W ignore"
C=code/muse_lmcceph; W=work/muse_lmcceph
gate() {
  L=$(cut -d" " -f1 /proc/loadavg)
  OK=$(awk -v l="$L" "BEGIN{print (l<27)?1:0}")
  if [ "$OK" != "1" ]; then echo "load gate closed: load=$L (need <27); not starting step" >&2; exit 1; fi
  echo "load gate open: load=$L"
}
gate; $PY $C/00_stepzero.py > $W/00_stepzero.log 2>&1
# RULES.md must be frozen (dated, before counting) between stepzero and census.
gate; $PY $C/01_census.py > $W/01_census.log 2>&1
gate; $PY $C/02_fig.py > $W/02_fig.log 2>&1
gate; $PY $C/03_entry.py > $W/03_entry.log 2>&1
