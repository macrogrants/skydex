#!/bin/sh
# muse_bcglens run_all: FA3128-1 BCG-strand assessment. Run from project root.
# Each step: load<26 gate is the operator's responsibility (see RULES.md);
# all steps single-threaded under nice/ionice in the calling shell.
set -e
PY=.venv/bin/python
E="OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1"
env $E $PY code/muse_bcglens/01_catalogue.py
env $E $PY code/muse_bcglens/02_checks.py
env $E $PY code/muse_bcglens/03_fetch_stamps.py
env $E $PY code/muse_bcglens/03b_cell_headers.py
env $E $PY code/muse_bcglens/03c_fetch_neighbours.py
env $E $PY code/muse_bcglens/04_measure.py
env $E $PY code/muse_bcglens/05_l4detail.py
env $E $PY code/muse_bcglens/06_quicklook.py
env $E $PY code/muse_bcglens/07_crops.py
env $E $PY code/muse_bcglens/08_ridges.py
env $E $PY code/muse_bcglens/09_measure2.py
env $E $PY code/muse_bcglens/10_stage3.py
env $E $PY code/muse_bcglens/11_final_phot.py
env $E $PY code/muse_bcglens/12_verdict_figs.py
env $E $PY code/muse_bcglens/13_controls_figs.py
env $E $PY code/muse_bcglens/14_fix_verdict.py
echo DONE
