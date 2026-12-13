#!/usr/bin/env bash
# End-to-end single-threaded reproduction runner for:
# roman-radio-ifrs-and-multicore-agn
# Run from the repository root containing Roman visit index and keys.tsv.
set -euo pipefail

export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1

PY="${PYTHON:-python3}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "[1/5] Querying VLASS (3 GHz), RACS-mid (1368 MHz), RACS-low (888 MHz), and LoTSS DR2 (144 MHz)..."
nice -n 19 ionice -c3 "$PY" "$HERE/01_query_radio_catalogs.py"

echo "[2/5] Streaming Roman L4 catalogs across 17 extragalactic programs (+ 4x displaced-sky null controls)..."
nice -n 19 ionice -c3 "$PY" "$HERE/02_roman_l4_crossmatch.py"

echo "[3/5] Running null-control P_chance calibration, blind positive controls, and Channel 1 / Channel 2 selection..."
nice -n 19 ionice -c3 "$PY" "$HERE/03_select_candidates_and_controls.py"

echo "[4/5] Streaming Roman L2 _cal.asdf frames (deleting each after cutout extraction) for empirical PSF, Sersic, and dual-PSF fits..."
nice -n 19 ionice -c3 "$PY" "$HERE/04_extract_l2_cutouts_and_psf_fit.py"

echo "[5/5] Rendering WebP figures (<= 150 KB each)..."
nice -n 19 ionice -c3 "$PY" "$HERE/05_make_figures.py"
echo "Done."
