#!/bin/sh
# muse_deepvar run order (from project root). Worker/thread rules: see RULES.md.
set -e
P=".venv/bin/python"
E="env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1"
nice -n 19 ionice -c3 $E $P -u code/muse_deepvar/01_build.py
nice -n 19 ionice -c3 $E $P -u code/muse_deepvar/01b_sanity.py
nice -n 19 ionice -c3 $E $P -u code/muse_deepvar/02_search.py 0 2 &
nice -n 19 ionice -c3 $E $P -u code/muse_deepvar/02_search.py 1 2 &
wait
nice -n 19 ionice -c3 $E $P -u code/muse_deepvar/03_controls.py scramble &
nice -n 19 ionice -c3 $E $P -u code/muse_deepvar/03_controls.py sine &
wait
nice -n 19 ionice -c3 $E $P -u code/muse_deepvar/03_controls.py eclipse
nice -n 19 ionice -c3 $E $P -u code/muse_deepvar/04_vet.py
nice -n 19 ionice -c3 $E $P -u code/muse_deepvar/04b_catalogues.py
nice -n 19 ionice -c3 $E $P -u code/muse_deepvar/04c_vsx_vizier.py
nice -n 19 ionice -c3 $E $P -u code/muse_deepvar/05_figures_summary.py
nice -n 19 ionice -c3 $E $P -u code/muse_deepvar/06_make_entry.py
