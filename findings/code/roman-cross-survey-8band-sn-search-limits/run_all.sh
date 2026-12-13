#!/usr/bin/env bash
# Reproducible end-to-end runner for the Roman 8-band Cross-Survey Supernova Search (sn_cross_survey).
# Enforces single-threaded numeric libraries and polite load-gated execution under nice -n 19 ionice -c3.
set -euo pipefail

export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export BLIS_NUM_THREADS=1

PY="${PYTHON_BIN:-.venv/bin/python}"
CODE_DIR="agy/sn_cross_survey/code"
if [ ! -d "$CODE_DIR" ] && [ -d "$(dirname "$0")" ]; then
    CODE_DIR="$(dirname "$0")"
fi

run_step() {
    echo "[sn_cross_survey] Running $1 ..."
    nice -n 19 ionice -c3 "$PY" "$CODE_DIR/$1"
}

run_step 01a_verify_skycell_grid.py
run_step 01_build_host_catalog.py
run_step 02_ingest_roman_and_search.py
run_step 02b_blind_search_and_controls.py
run_step 03_verify_dither_latent_l2.py
run_step 04_psf_convolved_pixel_check.py
run_step 04b_f8_variability_and_rev_ctrl.py
run_step 05_synthetic_injections.py
run_step 06_sed_and_56archive_crossval.py
run_step 06b_forensic_vet_and_rev_ctrl_stamps.py
run_step 06c_compute_sn_rate_limits.py
run_step 07_make_figures_and_cutouts.py
run_step 08_package_skydex_entry.py
echo "[sn_cross_survey] Pipeline complete."
