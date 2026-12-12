#!/bin/sh
# muse_galaxypairs rebuild chain from the project root. Frozen rules: work/muse_galaxypairs/RULES.md
# Step 01 verifies (read-only) the wave-3 photo-z table; it does not rebuild it.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_galaxypairs/01_verify.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_galaxypairs/02_pairs.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_galaxypairs/03_pixel.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_galaxypairs/03b_zoom.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_galaxypairs/03c_verdicts.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_galaxypairs/04_summary.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_galaxypairs/05_checks.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_galaxypairs/07_figs.py
nice -n 19 ionice -c3 .venv/bin/python -u code/muse_galaxypairs/06_draft.py
