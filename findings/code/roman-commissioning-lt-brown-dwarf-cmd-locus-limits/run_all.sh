#!/bin/sh
set -e
nice -n 19 ionice -c3 .venv/bin/python code/muse_bdseq/01_calib.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_bdseq/02_select.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_bdseq/02b_control_diag.py > work/muse_bdseq/results/control_diag.out 2>&1
nice -n 19 ionice -c3 .venv/bin/python code/muse_bdseq/03_gaia.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_bdseq/03b_skydex_query.py
nice -n 19 ionice -c3 .venv/bin/python code/skydex/build_index.py
nice -n 19 ionice -c3 .venv/bin/python code/skydex/match.py --csv work/muse_bdseq/results/skydex_query_1062.csv --radius 2 --out work/muse_bdseq/results/skydex_1062.csv
nice -n 19 ionice -c3 .venv/bin/python code/skydex/match.py --csv work/muse_bdseq/results/skydex_query_1084.csv --radius 2 --out work/muse_bdseq/results/skydex_1084.csv
nice -n 19 ionice -c3 .venv/bin/python code/muse_bdseq/04_pixel.py 1062
nice -n 19 ionice -c3 .venv/bin/python code/muse_bdseq/04_pixel.py 1084
nice -n 19 ionice -c3 .venv/bin/python code/muse_bdseq/05_simbad.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_bdseq/06_summary.py
nice -n 19 ionice -c3 .venv/bin/python code/muse_bdseq/07_make_tables.py
echo "pipeline finished (entry text is in skydex/muse_bdseq/)"
