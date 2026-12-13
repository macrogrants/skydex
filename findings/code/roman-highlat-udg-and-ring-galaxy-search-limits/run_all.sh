#!/bin/sh
# End-to-end reproduction script for roman-highlat-udg-and-ring-galaxy-search-limits
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY="${PYTHON_BIN:-python3}"
$PY 01_inventory.py
$PY 02_fetch_masks_known.py
$PY 02b_supplement_lsb_known.py
$PY run_stream_2workers.py
$PY 04_channel_a_udg.py --all
$PY 05_channel_b_ring.py
$PY 06_vet_latent_crossval.py
$PY 06b_deep_vet_final.py
$PY 06c_latent_and_catalog_audit.py
$PY 07_package_skydex.py
