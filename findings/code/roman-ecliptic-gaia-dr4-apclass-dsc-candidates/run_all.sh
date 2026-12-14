#!/bin/sh
# muse_gaiadr4eclipticapclass pipeline, run from project root on kurn.
# 1 worker, gates wait>=40 never>=48 (gated.sh), single-threaded env.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=".venv/bin/python"
G="sh code/muse_gaiadr4eclipticapclass/gated.sh work/muse_gaiadr4eclipticapclass/gate.log"
$G $PY code/muse_gaiadr4eclipticapclass/00_canary.py || CANARY_RC=$?
if [ "${CANARY_RC:-0}" != "0" ]; then
  echo "CANARY FAIL: TAP NOT CHECKED frozen-waiter path (frozen rules)" >&2
  $G $PY code/muse_gaiadr4eclipticapclass/06_figs_entry.py
  $G $PY code/muse_gaiadr4eclipticapclass/07_entry.py
  echo "PIPELINE_DONE_NOT_CHECKED"
  exit 0
fi
$G $PY code/muse_gaiadr4eclipticapclass/01_join.py
$G $PY code/muse_gaiadr4eclipticapclass/02_controls.py
$G $PY code/muse_gaiadr4eclipticapclass/03_dedupe.py
$G $PY code/muse_gaiadr4eclipticapclass/04_pixel.py
$G $PY code/muse_gaiadr4eclipticapclass/05_cones.py
$G $PY code/muse_gaiadr4eclipticapclass/06_figs_entry.py
$G $PY code/muse_gaiadr4eclipticapclass/07_entry.py
echo "PIPELINE_DONE"
