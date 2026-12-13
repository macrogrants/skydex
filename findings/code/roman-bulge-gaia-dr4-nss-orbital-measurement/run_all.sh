#!/bin/sh
# muse_gaiadr4bulgenss pipeline in order. 1 worker, load gate before EACH remote-query/compute step.
set -e
cd "$(dirname "$0")/../.." 2>/dev/null || cd the project root
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate(){ L=$(cut -d" " -f1 /proc/loadavg); echo "load=$L"; awk -v l=$L "BEGIN{exit !(l<27)}" || { echo "GATE-SKIP load>=27"; exit 1; }; }
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiadr4bulgenss/00_stepzero.py
echo "RULES.md must already be frozen (work/muse_gaiadr4bulgenss/RULES.md) before box counts"
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiadr4bulgenss/01_canary.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiadr4bulgenss/02_tap_box.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiadr4bulgenss/02c_tap_rvs_byid.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiadr4bulgenss/02b_tap_byid.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiadr4bulgenss/03_match.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiadr4bulgenss/04_simbad_skydex.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiadr4bulgenss/05_fig.py
.venv/bin/python code/muse_gaiadr4bulgenss/06_entry.py
# Draft validation (separate short step): sh code/muse_gaiadr4bulgenss/07_validate.sh
