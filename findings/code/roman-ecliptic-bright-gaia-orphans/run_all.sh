#!/bin/sh
# muse_eclipticorphan gated pipeline (1 worker; start only while load<40, never>=48).
set -e
cd "$(dirname "$0")/../.."
gate() { while [ "$(cut -d' ' -f1 /proc/loadavg | cut -d. -f1)" -ge 40 ]; do sleep 20; done; }
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_eclipticorphan/00_stepzero.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_eclipticorphan/01_match.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_eclipticorphan/02_select.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_eclipticorphan/03_pixels.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_eclipticorphan/04_cones.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_eclipticorphan/05_figs.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_eclipticorphan/06_verdicts.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_eclipticorphan/07_draft.py
echo DONE
