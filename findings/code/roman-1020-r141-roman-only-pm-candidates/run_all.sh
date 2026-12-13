#!/bin/sh
# muse_eclipticpm pipeline. Run from project root. 1 worker; start each step only while 1-min load <40, never >=48.
set -e
cd "$(dirname "$0")/../../.." 2>/dev/null || true
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
step() {
  L=$(cut -d' ' -f1 /proc/loadavg)
  awk "BEGIN{exit !($L<40)}" || { echo "load gate: $L >= 40, not starting $1" >&2; exit 75; }
  echo "=== $1 (load $L) ==="
  nice -n 19 ionice -c3 .venv/bin/python "$1"
}
step code/muse_eclipticpm/00_audit.py > work/muse_eclipticpm/audit.txt 2>&1
step code/muse_eclipticpm/01_build.py > work/muse_eclipticpm/01_build.log 2>&1
step code/muse_eclipticpm/02_pmfit.py > work/muse_eclipticpm/02_pmfit.log 2>&1
step code/muse_eclipticpm/03_controls.py > work/muse_eclipticpm/03_controls.log 2>&1
step code/muse_eclipticpm/04_gaia.py > work/muse_eclipticpm/04_gaia.log 2>&1
step code/muse_eclipticpm/04b_diag.py > work/muse_eclipticpm/04b_diag.log 2>&1
step code/muse_eclipticpm/05_disposition.py > work/muse_eclipticpm/05_disposition.log 2>&1
step code/muse_eclipticpm/06_figs.py
step code/muse_eclipticpm/07_entry.py
echo "ALL DONE (staging/validator separate: code/muse_eclipticpm/08_stage.sh)"
