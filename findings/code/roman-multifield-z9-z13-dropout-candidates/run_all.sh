#!/usr/bin/env bash
# Reproducible end-to-end pipeline for the multi-field Roman WFI commissioning search:
#   Channel A: Ultra-high-redshift z ~ 8.5-13.5 Lyman-break galaxies (F106 & F129 dropouts)
#   Channel B: Spatially resolved massive quiescent / strong-Balmer-break galaxies (z ~ 2.5-5.0)
set -euo pipefail

export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export BLIS_NUM_THREADS=1

CODE_DIR="$(cd "$(dirname "$0")" && pwd)"
PY="${PYTHON_BIN:-python3}"

"$PY" "$CODE_DIR/00_fetch_ext.py"
"$PY" "$CODE_DIR/01_template_tracks.py"
"$PY" "$CODE_DIR/02_build_masters.py"
"$PY" "$CODE_DIR/03_map_1036_l2.py"
"$PY" "$CODE_DIR/04_preselect_and_controls.py"
"$PY" "$CODE_DIR/05_forced_phot_and_sersic.py" --stage pass1_chanA --part 0 --nparts 2
"$PY" "$CODE_DIR/05_forced_phot_and_sersic.py" --stage pass1_chanA --part 1 --nparts 2
"$PY" "$CODE_DIR/05_forced_phot_and_sersic.py" --stage decide_pass1
"$PY" "$CODE_DIR/05_forced_phot_and_sersic.py" --stage pass2_all --part 0 --nparts 2
"$PY" "$CODE_DIR/05_forced_phot_and_sersic.py" --stage pass2_all --part 1 --nparts 2
"$PY" "$CODE_DIR/05_forced_phot_and_sersic.py" --stage evaluate_all
"$PY" "$CODE_DIR/07_vet_survivors.py"
"$PY" "$CODE_DIR/06_injections_and_veff.py"
"$PY" "$CODE_DIR/08_make_figures_and_draft.py"
