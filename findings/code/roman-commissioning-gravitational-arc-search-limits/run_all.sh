#!/bin/bash
# muse_arcs pipeline. Run from project root. Each numeric step: single-threaded,
# nice/ionice; check 1-min load <26 before launching each worker (max 2 workers).
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
$PY code/muse_arcs/00_simbad_clusters.py
$PY code/muse_arcs/02_catalogue.py
for p in 1062 1049 1084 1061; do nice -n 19 ionice -c3 $PY code/muse_arcs/01_render.py $p; done
# replacement 1049 controls (amendments A2/A3)
$PY code/muse_arcs/01c_pick_controls.py
ARCS_CONTROLS_CSV=work/muse_arcs/results/controls_1049_fix2.csv ARCS_ONLY_CONTROLS=1 nice -n 19 ionice -c3 $PY code/muse_arcs/01_render.py 1049
$PY code/muse_arcs/03_zoom.py work/muse_arcs/results/features_input.csv 25
$PY code/muse_arcs/03_zoom.py work/muse_arcs/results/features_input2.csv 20
$PY code/muse_arcs/04_checks.py
$PY code/muse_arcs/05_features.py
$PY code/muse_arcs/06_make_entry.py
