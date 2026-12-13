#!/bin/bash
# muse_gaia4pm pipeline. Each step: load gate <35 re-checked, 1 worker,
# nice/ionice, thread vars =1 (also set at top of every script before numpy).
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
gate() {
  L=$(cut -d' ' -f1 /proc/loadavg)
  ok=$(awk -v l="$L" 'BEGIN{print (l<35)?1:0}')
  if [ "$ok" != "1" ]; then echo "load $L >=35, not starting $1"; exit 3; fi
  echo "load $L <35, starting $1"
}
gate 01_inventory;   nice -n 19 ionice -c3 .venv/bin/python code/muse_gaia4pm/01_inventory.py
gate 01b_controls;   nice -n 19 ionice -c3 .venv/bin/python code/muse_gaia4pm/01b_controls.py
gate 02b_dr4_cones;  nice -n 19 ionice -c3 .venv/bin/python code/muse_gaia4pm/02b_dr4_cones.py
gate 03_match;       nice -n 19 ionice -c3 .venv/bin/python code/muse_gaia4pm/03_match.py
gate 04_romanpm;     nice -n 19 ionice -c3 .venv/bin/python code/muse_gaia4pm/04_romanpm.py
gate 06_summary;     nice -n 19 ionice -c3 .venv/bin/python code/muse_gaia4pm/06_summary.py
# 05_pixel only for the claimed subset (candidates.csv = 06 output candidates_raw.csv):
# cp work/muse_gaia4pm/candidates_raw.csv work/muse_gaia4pm/candidates.csv
# gate 05_pixel; nice -n 19 ionice -c3 .venv/bin/python code/muse_gaia4pm/05_pixel.py
gate 07_verdicts;    nice -n 19 ionice -c3 .venv/bin/python code/muse_gaia4pm/07_verdicts.py
gate 08_make_entry;  nice -n 19 ionice -c3 .venv/bin/python code/muse_gaia4pm/08_make_entry.py
