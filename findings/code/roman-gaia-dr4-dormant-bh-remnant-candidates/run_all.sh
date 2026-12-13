#!/usr/bin/env bash
# Reproducible end-to-end pipeline for the All-53-Program Nancy Grace Roman Space Telescope
# x ESA Gaia DR4 Dormant Black Hole & Dark Compact-Remnant Binary Search.
# Enforces single-threaded BLAS/OpenMP and /proc/loadavg < 25.5 under nice -n 19 ionice -c3.
set -euo pipefail

export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export BLIS_NUM_THREADS=1

CODE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ "${1:-}" == "--offline-verify" ]] || [[ -f "${CODE_DIR}/verify_offline.py" && ! -d "${CODE_DIR}/../work" ]]; then
    python3 "${CODE_DIR}/verify_offline.py"
    exit 0
fi

ROOT_DIR="$(cd "${CODE_DIR}/../../.." && pwd)"
PY_BIN="${PYTHON_BIN:-${ROOT_DIR}/.venv/bin/python}"
if [[ ! -x "${PY_BIN}" ]]; then
    PY_BIN="python3"
fi

run_gated() {
    local script="$1"
    echo "[run_all] Launching ${script} under nice -n 19 ionice -c3..."
    nice -n 19 ionice -c3 "${PY_BIN}" "${CODE_DIR}/${script}"
}

run_gated "00_inspect_schemas.py"
run_gated "01_build_footprints.py"
run_gated "02_gaia_dr4_crossmatch.py"
run_gated "02b_vet_channel_d_ellipsoidal.py"
run_gated "03_audit_gaia_orbits.py"
run_gated "04_roman_pixel_contrast.py"
run_gated "04b_polish_top_candidates.py"
run_gated "05_multiarchive_sed_crossval.py"
run_gated "06_synthesize_and_figures.py"

if [[ -f "${CODE_DIR}/../skydex/roman-gaia-dr4-dormant-bh-remnant-candidates/code/verify_offline.py" ]]; then
    "${PY_BIN}" "${CODE_DIR}/../skydex/roman-gaia-dr4-dormant-bh-remnant-candidates/code/verify_offline.py"
fi
echo "[run_all] Pipeline complete."
