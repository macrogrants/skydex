#!/bin/bash
# muse_grism_lmc chain (geometry gate failed -> stops at 46b_hiermodel + summary; see RULES.md).
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=".venv/bin/python"
nice -n 19 ionice -c3 $PY code/muse_grism_lmc/00_inventory.py
nice -n 19 ionice -c3 $PY code/muse_grism_lmc/01_sources.py
nice -n 19 ionice -c3 $PY code/muse_grism_lmc/02_simbad.py
nice -n 19 ionice -c3 $PY code/muse_grism_lmc/03_controls.py
nice -n 19 ionice -c3 $PY code/muse_grism_lmc/44_geom.py work/muse_grism_lmc/spec/geom_list_a.csv
nice -n 19 ionice -c3 $PY code/muse_grism_lmc/44_geom.py work/muse_grism_lmc/spec/geom_list_b.csv
nice -n 19 ionice -c3 $PY code/muse_grism_lmc/46b_hiermodel.py
nice -n 19 ionice -c3 $PY code/muse_grism_lmc/06_geom_summary.py
nice -n 19 ionice -c3 $PY code/muse_grism_lmc/19_draft.py
echo "STOP: geometry gate evaluated in hiermodel_summary.csv (see RULES.md). No detector passed -> no extraction/search."
