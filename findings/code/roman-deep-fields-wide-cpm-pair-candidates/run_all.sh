#!/bin/sh
# muse_deepwidebin gated pipeline (1 worker; launch only while 1-min load <26, never >=40)
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate(){ L=$(cut -d" " -f1 /proc/loadavg); awk "BEGIN{exit !($L<26)}" || { echo "load gate hold: $L"; exit 9; }; }
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_deepwidebin/01_pool.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_deepwidebin/02_pairs.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_deepwidebin/03_rank.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_deepwidebin/04_checks.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_deepwidebin/04b_simbad_dr4pos.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_deepwidebin/05_pixels.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_deepwidebin/06_figs.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_deepwidebin/06b_montage.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_deepwidebin/06c_montage.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_deepwidebin/07_entry.py
gate; nice -n 19 ionice -c3 .venv/bin/python code/muse_deepwidebin/07b_fix.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_deepwidebin/07c_bundle.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_deepwidebin/08_draft.py
