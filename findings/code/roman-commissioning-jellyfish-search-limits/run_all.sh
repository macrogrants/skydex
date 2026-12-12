#!/bin/bash
# muse_jellyfish — executed pipeline (see work/muse_jellyfish/RULES.md incl. A1-A4).
# Every step run gated (1-min load <26 before launch), cap 2 workers,
# nice -n 19 ionice -c3, single-threaded env set before numpy import.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
$PY code/muse_jellyfish/01_samples.py
$PY code/muse_jellyfish/01b_cells.py
for prog in 1062 1049 1084 1061; do $PY code/muse_jellyfish/02_measure.py $prog; done
$PY code/muse_jellyfish/03_summary.py
for prog in 1062 1084 1049 1061; do $PY code/muse_jellyfish/03_render_inspect.py $prog; done
for prog in 1062 1084 1049 1061; do $PY code/muse_jellyfish/03b_edge_render.py $prog; done
$PY code/muse_jellyfish/04_triage_sheets.py
# manual pixel inspection of all 867 passers (batch1-7.csv -> classifications.csv
# via classify_append.py), then:
$PY code/muse_jellyfish/05_recheck.py
$PY code/muse_jellyfish/06_checks.py
$PY code/skydex/match.py --csv work/muse_jellyfish/results/recheck_shortlist.csv --id-col passer_id --radius 30 --out work/muse_jellyfish/results/skydex_shortlist.csv
$PY code/muse_jellyfish/06_make_entry.py
bash skydex/muse_jellyfish/stage_muse_jellyfish.sh <scratch-checkout>
