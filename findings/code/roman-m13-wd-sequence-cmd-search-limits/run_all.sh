#!/bin/sh
# muse_m13wd pipeline, run from the project root. 1 worker; load gate per RULES.md.
set -e
nice -n 19 ionice -c3 .venv/bin/python code/muse_m13wd/01_audit.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_m13wd/01b_audit2.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_m13wd/02_select.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_m13wd/02b_select.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_m13wd/03_pixel.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_m13wd/04_simbad.py
nice -n 19 ionice -c3 .venv/bin/python code/skydex/build_index.py
nice -n 19 ionice -c3 .venv/bin/python code/skydex/match.py 263.03981 73.05540 10
nice -n 19 ionice -c3 .venv/bin/python code/skydex/match.py --csv work/muse_m13wd/results/passers_ab.csv --ra-col ra --dec-col dec --id-col pid --radius 2 --out work/muse_m13wd/results/skydex_ab.csv
nice -n 19 ionice -c3 .venv/bin/python code/muse_m13wd/05_inject.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_m13wd/06_summary.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_m13wd/07_make_tables.py
echo pipeline finished
