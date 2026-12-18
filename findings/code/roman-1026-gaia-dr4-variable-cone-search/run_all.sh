#!/bin/bash
# muse_gaiadr41026var: sequential gated chain. 1 worker. Wait while load>=40 (refuse to
# start a step at >=40; never >=48), user must rerun to resume (caches make resume cheap).
set -e
cd "$(dirname "$0")/../.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY="nice -n 19 ionice -c3 .venv/bin/python -u -W ignore"
C=code/muse_gaiadr41026var; W=work/muse_gaiadr41026var
mkdir -p "$W/results" "$W/raw" "$W/fig"
gate() {
  L=$(cut -d" " -f1 /proc/loadavg)
  OK=$(awk -v l="$L" "BEGIN{print (l<40)?1:0}")
  if [ "$OK" != "1" ]; then echo "load gate closed: load=$L (need <40, never >=48); not starting step (rerun to resume)" >&2; exit 1; fi
  echo "load gate open: load=$L"
}
gate; $PY $C/00_stepzero.py > $W/00_stepzero.log 2>&1
gate; $PY $C/01_tap_inventory.py > $W/01_tap_inventory.log 2>&1
# RULES.md was frozen 2026-12-14T09:30Z before any cone count; it ships with this chain.
gate; $PY $C/02_tap_cone.py > $W/02_tap_cone.log 2>&1
gate; $PY $C/03_match.py > $W/03_match.log 2>&1
gate; $PY $C/04_rank_simbad.py > $W/04_rank_simbad.log 2>&1
gate; $PY $C/05_fig_tables.py > $W/05_fig_tables.log 2>&1
gate; $PY $C/06_entry.py > $W/06_entry.log 2>&1
echo "DONE run_all muse_gaiadr41026var"
