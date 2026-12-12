#!/bin/sh
# muse_carbonstars pipeline, in order. Cap 1 worker; check 1-min load (<27 to start
# a worker, >=32 start nothing) before each numbered worker step. All steps run
# nice -n 19 ionice -c3 with single-threaded numeric libs (set in shell + script tops).
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
# POSITIVE-CONTROL PROBE (SIMBAD; short, sequential)
nice -n 19 ionice -c3 $PY code/muse_carbonstars/01_simbad_probe.py
# WORKER 1: frozen selection + controls (long; gate first)
nice -n 19 ionice -c3 $PY code/muse_carbonstars/02_select.py 1062 1084 1049
# WORKER 2: synthetic injection positive control (gate first)
nice -n 19 ionice -c3 $PY code/muse_carbonstars/03_inject.py
# Pixel input (frozen >250 contingency) + pixel verification (gate first; long, network-bound)
nice -n 19 ionice -c3 $PY code/muse_carbonstars/04b_pixel_input.py
nice -n 19 ionice -c3 $PY code/muse_carbonstars/04_pixel.py work/muse_carbonstars/pixel_input_carbon.csv work/muse_carbonstars/pixel_verdicts_carbon.csv
nice -n 19 ionice -c3 $PY code/muse_carbonstars/05b_make_passed.py
# WORKER: epochs + latent (gate first)
nice -n 19 ionice -c3 $PY code/muse_carbonstars/05_epochs.py work/muse_carbonstars/pixel_passed_carbon.csv
nice -n 19 ionice -c3 $PY code/muse_carbonstars/08_latent.py
# Known-object checks (sequential TAP; gate first for the Gaia/SIMBAD workers)
nice -n 19 ionice -c3 $PY code/muse_carbonstars/06_known.py work/muse_carbonstars/pixel_passed_carbon.csv
nice -n 19 ionice -c3 $PY code/muse_carbonstars/07_gaia.py
nice -n 19 ionice -c3 $PY code/muse_carbonstars/12_shifted_simbad.py
# Skydex index check (existing index, no rebuild; short)
nice -n 19 ionice -c3 $PY code/skydex/match.py --csv work/muse_carbonstars/candidates_carbon.csv --radius 10 --out work/muse_carbonstars/skydex_matches_carbon.csv
# Figures + entry + staging (short steps)
nice -n 19 ionice -c3 $PY code/muse_carbonstars/09_figures.py
nice -n 19 ionice -c3 $PY code/muse_carbonstars/11_bundle.py
nice -n 19 ionice -c3 $PY code/muse_carbonstars/10_make_entry.py
