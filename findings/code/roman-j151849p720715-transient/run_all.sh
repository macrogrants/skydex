#!/bin/sh
# End-to-end reproducible execution pipeline for the untouched long-baseline
# Roman WFI commissioning supernova search (Roman J151849.06+720715.2 / SNU_055).
# Enforces single-threaded BLAS/OpenMP/PyArrow and nice/ionice background etiquette.
set -eu

export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export BLIS_NUM_THREADS=1
export PYTHONUNBUFFERED=1

SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
PY="${PYTHON_BIN:-python3}"

run_step() {
    echo ">>> Running $1 ..."
    nice -n 19 ionice -c3 "$PY" "$SCRIPT_DIR/$1"
}

run_step 01_inventory.py
run_step 02_positive_controls_census.py
run_step 03_fetch_and_extract_cats.py
run_step 03b_tweakreg_wfsc.py
run_step 04_search_controls_injections.py
run_step 04b_catalog_triage.py
run_step 04c_deep_lc_and_spike_audit.py
nice -n 19 ionice -c3 "$PY" "$SCRIPT_DIR/05_pixel_vet_and_latents.py" --max-per-date-filt 2 --prim-filt-only
run_step 05b_deep_f1a_and_merge.py
run_step 06_crossval_and_sn_fit.py
run_step 06b_euclid_and_spec_check.py
run_step 07_build_skydex_package.py

echo ">>> Pipeline complete."
