#!/bin/sh
# muse_gaiadr4eclipticspec pipeline, run from project root on kurn.
# 1 worker, gates wait>=40 never>=48 (gated.sh), single-threaded env.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=".venv/bin/python"
G="sh code/muse_gaiadr4eclipticspec/gated.sh work/muse_gaiadr4eclipticspec/gate.log"
$G $PY code/muse_gaiadr4eclipticspec/00_audit.py
if ! $G $PY code/muse_gaiadr4eclipticspec/01_canary.py; then
  echo "CANARY FAIL: TAP NOT CHECKED fallback (frozen rules)" >&2
  $G $PY code/muse_gaiadr4eclipticspec/05_figs_entry.py
  exit 0
fi
$G $PY code/muse_gaiadr4eclipticspec/02_fetch.py
$G $PY code/muse_gaiadr4eclipticspec/03_match.py
$G $PY code/muse_gaiadr4eclipticspec/04_pixel.py
$G $PY code/muse_gaiadr4eclipticspec/06_checks.py
$G $PY code/muse_gaiadr4eclipticspec/05_figs_entry.py
echo "PIPELINE_DONE"
