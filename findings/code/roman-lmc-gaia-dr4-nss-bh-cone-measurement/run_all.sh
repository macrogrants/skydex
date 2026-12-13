#!/bin/sh
# muse_gaiadr4nsslmc pipeline in order. 1 worker, load gate before EACH remote-query/compute step.
# Regenerates essential work/muse_gaiadr4nsslmc/raw caches (01,02,02b,04) and results (00,03,05,06).
set -e
cd "$(dirname "$0")/../.." 2>/dev/null || cd the project root
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate(){ L=$(cut -d" " -f1 /proc/loadavg); echo "load=$L"; awk -v l=$L "BEGIN{exit !(l<27)}" || { echo "GATE-SKIP load>=27"; exit 1; }; }
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiadr4nsslmc/00_stepzero.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiadr4nsslmc/01_tap_inventory.py
echo "RULES.md must already be frozen (work/muse_gaiadr4nsslmc/RULES.md) before cone counts"
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiadr4nsslmc/02_tap_cone.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiadr4nsslmc/02b_tap_masses.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiadr4nsslmc/03_match.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiadr4nsslmc/04_simbad_ned.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaiadr4nsslmc/05_fig.py
.venv/bin/python code/muse_gaiadr4nsslmc/06_entry.py
# Draft validation (separate short step): sh code/muse_gaiadr4nsslmc/07_validate.sh
