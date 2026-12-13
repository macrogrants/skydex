#!/bin/sh
# muse_hvsdr4 pipeline. 1 computing worker; launch gates are in the header of HANDOFF (load<27 practice).
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
P=".venv/bin/python"
nice -n 19 ionice -c3 $P code/muse_hvsdr4/01_match_tail.py
nice -n 19 ionice -c3 $P code/muse_hvsdr4/02_dedupe_traceback.py
nice -n 19 ionice -c3 $P code/skydex/match.py --csv work/muse_hvsdr4/tables/skydex_query.csv --ra-col ra --dec-col dec --id-col qid --radius 10 --out work/muse_hvsdr4/tables/skydex_matches.csv
nice -n 19 ionice -c3 $P code/muse_hvsdr4/03_pixel.py
nice -n 19 ionice -c3 $P code/muse_hvsdr4/04_fig_entry.py
nice -n 19 ionice -c3 $P code/muse_hvsdr4/05_make_entry.py
