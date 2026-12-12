#!/usr/bin/env sh
set -eu
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1
PY="${PYTHON:-.venv/bin/python}"
BASE="${SCRIPT_DIR:-findings/code/roman-kepler-transit-recovery-exomoon-limits}"

"$PY" "$BASE/01_crossmatch_exoplanets.py"
"$PY" "$BASE/02_build_exp_and_footprint.py"
"$PY" "$BASE/03_roman_lightcurves.py"
"$PY" "$BASE/04_roman_transit_moon_analysis.py"
"$PY" "$BASE/05_kepler_cool_giants.py"
"$PY" "$BASE/06_vetting_and_pixels.py"
"$PY" "$BASE/06b_vet_channelB_triggers.py"
"$PY" "$BASE/07_make_figures_and_draft.py"
