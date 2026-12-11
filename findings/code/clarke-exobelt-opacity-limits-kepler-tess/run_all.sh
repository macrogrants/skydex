#!/bin/sh
# Clarke-exobelt transit search.  Run from the project root.  Rules: code/exobelt/METHOD_2026-12-11.md
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PY=".venv/bin/python"; N="nice -n 19 ionice -c3"; UA="exobelt-search/0.1"
mkdir -p work/exobelt/targets
# 0. packages (binary wheels only): pymupdf (render the paper's figures), batman-package, setuptools (distutils shim)
# .tools/uv-x86_64-unknown-linux-musl/uv pip install --python .venv/bin/python --only-binary :all: pymupdf batman-package setuptools
# 1. NASA Exoplanet Archive tables (TAP, read-only), queried 2026-12-11
Q="select pl_name,hostname,tic_id,ra,dec,disc_facility,cb_flag,ttv_flag,pl_orbper,pl_orbpererr1,pl_tranmid,pl_tranmiderr1,pl_rade,pl_bmasse,pl_bmasselim,pl_bmassprov,pl_trandep,pl_trandur,pl_ratror,pl_ratdor,pl_imppar,pl_orbincl,pl_orbeccen,pl_insol,pl_eqt,pl_orbsmax,st_rad,st_mass,st_teff,st_logg,st_met,sy_kepmag,sy_tmag,sy_vmag,sy_dist from pscomppars where tran_flag=1"
[ -f work/exobelt/targets/pscomppars_transiting.csv ] || curl -sS -m 300 -A "$UA" -G "https://exoplanetarchive.ipac.caltech.edu/TAP/sync" --data-urlencode "query=$Q" --data-urlencode "format=csv" -o work/exobelt/targets/pscomppars_transiting.csv
[ -f work/exobelt/targets/keplernames.csv ] || curl -sS -m 300 -A "$UA" -G "https://exoplanetarchive.ipac.caltech.edu/TAP/sync" --data-urlencode "query=select kepid,koi_name,kepler_name,pl_name from keplernames" --data-urlencode "format=csv" -o work/exobelt/targets/keplernames.csv
# 2. model self-check against Socas-Navarro (2018) Fig. 4
$N $PY code/exobelt/beltmodel.py
# 3. target list (lists the public STScI bucket to count short-cadence months and TESS sectors)
$N $PY code/exobelt/01_targets.py > work/exobelt/targets/01_targets.log 2>&1
# 4. light curves from the public STScI bucket (FITS deleted after reduction to npz)
$N $PY -I code/exobelt/02_fetch.py > work/exobelt/02_fetch.log 2>&1
# 5. mechanical test on synthetic noise; bookkeeping-only check of windows and planet fits
$N $PY code/exobelt/03_run.py --synthetic
$N $PY code/exobelt/book.py "KOI-12 b" "Kepler-9 c" "TOI-700 d"
# 6. real transits, shifted-phase controls, injections (4 worker processes)
$N $PY code/exobelt/03_run.py --workers 4 > work/exobelt/03_run.log 2>&1
# 7. tables and figures
$N $PY code/exobelt/04_summary.py > work/exobelt/summary/summary.log 2>&1
# 8. follow-up of flagged planets and geometry sensitivity
$N $PY code/exobelt/05_followup.py > work/exobelt/summary/followup.log 2>&1
# 9. draft Skydex entry
$N $PY skydex/exobelt/clarke-exobelt-opacity-limits/make_entry.py
