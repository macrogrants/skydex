#!/bin/sh
# Gated chain: 1 worker at a time; each step starts only while 1-min load <27; nothing starts at >=32.
set -e
cd "$(dirname "$0")/../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate() {
  L=$(cut -d" " -f1 /proc/loadavg)
  echo "$(date -u +%FT%TZ) gate load=$L step=$1"
  GOOD=$(awk -v l="$L" "BEGIN{print (l<27)?1:0}")
  if [ "$GOOD" != "1" ]; then echo "GATE CLOSED load=$L; exiting without starting $1 (relaunch later)"; exit 3; fi
}
gate 01_extract; nice -n 19 ionice -c3 .venv/bin/python code/muse_lmcdipperiods/01_extract.py > work/muse_lmcdipperiods/01_extract.log 2>&1
gate 02_bls; nice -n 19 ionice -c3 .venv/bin/python code/muse_lmcdipperiods/02_bls.py > work/muse_lmcdipperiods/02_bls.log 2>&1
gate 04_exclude; nice -n 19 ionice -c3 .venv/bin/python code/muse_lmcdipperiods/04_exclude.py > work/muse_lmcdipperiods/04_exclude.log 2>&1
gate 05_inject; nice -n 19 ionice -c3 .venv/bin/python code/muse_lmcdipperiods/05_inject.py > work/muse_lmcdipperiods/05_inject.log 2>&1
gate 06_ogle; nice -n 19 ionice -c3 .venv/bin/python code/muse_lmcdipperiods/06_ogle.py > work/muse_lmcdipperiods/06_ogle.log 2>&1
gate 07_checks; nice -n 19 ionice -c3 .venv/bin/python code/muse_lmcdipperiods/07_checks.py > work/muse_lmcdipperiods/07_checks.log 2>&1
gate 08_figs; nice -n 19 ionice -c3 .venv/bin/python code/muse_lmcdipperiods/08_figs_summary.py > work/muse_lmcdipperiods/08_figs.log 2>&1
echo DONE
