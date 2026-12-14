#!/bin/sh
# muse_bulgeebnative full chain. 1 worker; each compute step starts only while
# 1-min load < 40 (brief gate; never start at >=48). nice/ionice, threads=1.
set -e
cd "$(dirname "$0")/../.." 2>/dev/null || true
ROOT=$(pwd)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate() {
  while true; do
    L=$(cut -d" " -f1 /proc/loadavg 2>/dev/null || echo 0)
    OK=$(awk -v l="$L" 'BEGIN{print (l<40)?1:0}')
    [ "$OK" = "1" ] && break
    echo "gate: load $L >= 40, waiting before $1" >&2; sleep 30
  done
}
run() { gate "$1"; echo "=== $1 $(date -u +%FT%TZ) load=$(cut -d' ' -f1 /proc/loadavg)"; shift; nice -n 19 ionice -c3 .venv/bin/python "$@"; }
# per-unit search with per-unit gate (parts01 are resumable)
for u in $(ls work/bulge/lc/f?_n2_wfi??.npz | sed 's|.*/||; s|\.npz$||'); do
  if [ -f work/muse_bulgeebnative/parts01/$u.csv ]; then echo "skip $u (part exists)"; continue; fi
  gate "01_search $u"
  nice -n 19 ionice -c3 .venv/bin/python code/muse_bulgeebnative/01_search.py "$u"
done
run "01_search concat" code/muse_bulgeebnative/01_search.py "f?_n2_wfi??"
run "02_n1alias" code/muse_bulgeebnative/02_n1alias.py
run "03_exclude" code/muse_bulgeebnative/03_exclude.py
run "03b_inject" code/muse_bulgeebnative/03b_inject.py
run "04_pixel" code/muse_bulgeebnative/04_pixel.py
run "05_cones" code/muse_bulgeebnative/05_cones.py
run "06_figs" code/muse_bulgeebnative/06_figs.py
run "07_entry" code/muse_bulgeebnative/07_entry.py
echo "ALL DONE $(date -u +%FT%TZ)"
