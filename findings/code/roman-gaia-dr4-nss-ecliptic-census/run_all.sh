#!/bin/sh
# muse_eclipticnss gated pipeline. Gate: start each step only while 1-min load <40;
# NEVER start at >=48. 1 worker. nice/ionice + threads=1 enforced here and in scripts.
set -e
cd "$(dirname "$0")/../.." 2>/dev/null || true
# allow running from project root: code/muse_eclipticnss/run_all.sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate() {
  L=$(cut -d' ' -f1 /proc/loadavg)
  echo "load gate: 1-min load=$L (start only <40, never >=48)"
  awk -v l="$L" 'BEGIN{exit !(l<40)}' || { echo "LOAD GATE CLOSED at $L - not starting step" >&2; exit 75; }
}
run() { gate; nice -n 19 ionice -c3 .venv/bin/python "$1"; }
run code/muse_eclipticnss/00_audit.py
run code/muse_eclipticnss/01_fetch.py
run code/muse_eclipticnss/02_canary.py
run code/muse_eclipticnss/03_match.py
run code/muse_eclipticnss/04_simbad_skydex.py
run code/muse_eclipticnss/05_fig.py
run code/muse_eclipticnss/06_make_entry.py
echo "RUN_ALL DONE"
