#!/bin/bash
# muse_lmcrsg: sequential catalogue-level bright-red census. 1 worker. Gate load<27 before each segment.
# RULES.md (dated, in work/muse_lmcrsg) must be frozen after 00_stepzero and before 01_census.
set -e
cd the project root
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY="nice -n 19 ionice -c3 .venv/bin/python -u -W ignore"
C=code/muse_lmcrsg; W=work/muse_lmcrsg
gate() {
  L=$(cut -d" " -f1 /proc/loadavg)
  OK=$(awk -v l="$L" 'BEGIN{print (l<27)?1:0}')
  if [ "$OK" != "1" ]; then echo "load gate: load $L >= 27, not starting segment $1" >&2; exit 1; fi
  echo "load gate $1: load $L < 27"
}
gate 00_stepzero; $PY $C/00_stepzero.py > $W/00_stepzero.log 2>&1
if [ ! -s "$W/RULES.md" ]; then echo "RULES.md missing: freeze dated rules from step-zero aggregates before census" >&2; exit 1; fi
gate 01_census; $PY $C/01_census.py > $W/01_census.log 2>&1
gate 02_fig; $PY $C/02_fig.py > $W/02_fig.log 2>&1
gate 03_entry; $PY $C/03_entry.py > $W/03_entry.log 2>&1
echo "DONE run_all muse_lmcrsg"
