#!/bin/sh
# muse_gaiadr4bulgepm chain: 1 worker, gated (start only load<27, never >=32).
set -e
# Run from the project root on the analysis machine.
gate() {
  L=$(cut -d' ' -f1 /proc/loadavg)
  ok=$(awk -v l="$L" 'BEGIN{print (l < 27) ? 1 : 0}')
  [ "$ok" = "1" ] || { echo "gate: load $L >= 27, not starting worker"; exit 1; }
  echo "gate: load $L < 27"
}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiadr4bulgepm/01_canary.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiadr4bulgepm/02_cones.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiadr4bulgepm/03_roman_sample.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiadr4bulgepm/04_match.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiadr4bulgepm/05_verify.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiadr4bulgepm/06_figs.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiadr4bulgepm/07_entry.py
echo "ALL DONE"
