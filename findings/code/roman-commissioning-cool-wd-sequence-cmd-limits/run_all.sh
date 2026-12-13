#!/bin/sh
# muse_wdcool pipeline, run from the project root. Every step: 1 worker, load<27 gate
# is the caller's responsibility (see RULES.md); thread vars are set inside each script.
set -e
nice -n 19 ionice -c3 .venv/bin/python code/muse_wdcool/01_calib.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_wdcool/02_select.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_wdcool/03_gaia.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_wdcool/03b_skydex_query.py
nice -n 19 ionice -c3 .venv/bin/python code/skydex/build_index.py
nice -n 19 ionice -c3 .venv/bin/python code/skydex/match.py --csv work/muse_wdcool/results/skydex_query_1062.csv --radius 2 --out work/muse_wdcool/results/skydex_1062.csv
nice -n 19 ionice -c3 .venv/bin/python code/skydex/match.py --csv work/muse_wdcool/results/skydex_query_1084.csv --radius 2 --out work/muse_wdcool/results/skydex_1084.csv
nice -n 19 ionice -c3 .venv/bin/python code/muse_wdcool/04_pixel.py 1062
nice -n 19 ionice -c3 .venv/bin/python code/muse_wdcool/04_pixel.py 1084
nice -n 19 ionice -c3 .venv/bin/python code/muse_wdcool/05_simbad.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_wdcool/06_summary.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_wdcool/07_make_tables.py
echo "pipeline finished (entry text is in skydex/muse_wdcool/)"
