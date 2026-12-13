#!/usr/bin/env bash
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY="${PYTHON:-python3}"
"$PY" 01_inspect_schemas_and_footprints.py
"$PY" 02_crossmatch_gaia_dr4_roman.py
"$PY" 02b_finish_acceleration_xmatch.py
"$PY" 03_gaia_dedup_and_exposure_plan.py
"$PY" 04_exact_detector_footprints.py
"$PY" 05_l4_multiexp_screen_and_controls.py
"$PY" 05b_gaia_source_dedup_stageA.py
"$PY" 06_l2_psf_subtraction_and_controls.py
"$PY" 07a_merge_and_triage.py
"$PY" 07b_deep_vet_top_candidates.py
"$PY" 07c_crossval_58_and_cpm.py
"$PY" 08_make_figures.py
