#!/bin/sh
# Fetch the public inputs, then rerun every test; outputs land in ./out (compare with results/).
set -e
python fetch_inputs.py
mkdir -p out
python galex_check.py inputs > out/galex_visits.json
python galex_mis.py inputs > out/galex_mis.json
for t in 0.3 0.5 1.0; do
  python period_test.py inputs/unified_optical_nightly_clean.csv $t 1000 > out/period_test_thr$t.json
  python oos_test.py inputs/unified_optical_nightly_clean.csv $t > out/oos_test_thr$t.json
done
python bootstrap.py inputs/unified_optical_nightly_clean.csv > out/bootstrap.json
