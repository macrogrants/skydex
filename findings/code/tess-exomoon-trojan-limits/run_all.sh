#!/bin/bash
# Exomoon / Trojan search in TESS 2-minute photometry. Run from the project root. At most 3 processes at a time.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=".venv/bin/python -I"; N="nice -n 19 ionice -c3"
W=work/exomoon; mkdir -p $W/cat $W/sectors $W/lc
UA="astro-archive-client/1.0"
# 0. inputs: sector file lists (which TIC has a SPOC 2-min light curve in which sector) and the planet catalogue
for s in $(seq 1 109); do [ -s $W/sectors/lc_$s.sh ] || curl -s -A "$UA" -o $W/sectors/lc_$s.sh \
  "https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_${s}_lc.sh"; done
[ -s $W/cat/pscomppars_transit.csv ] || curl -s -A "$UA" -G "https://exoplanetarchive.ipac.caltech.edu/TAP/sync" \
  --data-urlencode "query=select pl_name,hostname,tic_id,ra,dec,sy_tmag,sy_vmag,disc_year,disc_facility,pl_orbper,pl_orbpererr1,pl_tranmid,pl_tranmiderr1,pl_trandur,pl_trandep,pl_ratror,pl_ratdor,pl_imppar,pl_rade,pl_bmasse,pl_bmassprov,pl_orbsmax,pl_orbeccen,pl_orbeccenerr1,pl_orbeccenlim,pl_orblper,st_mass,st_rad,st_teff,st_logg,st_met,st_age,sy_pnum,sy_snum,ttv_flag from pscomppars where tran_flag=1" \
  --data-urlencode "format=csv" -o $W/cat/pscomppars_transit.csv
[ -s $W/cat/exofop_toi.csv ] || curl -s -A "$UA" -o $W/cat/exofop_toi.csv "https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=toi&output=csv"
# 1. catalogue-only predictions and target selection (rules: work/exomoon/PREREG_2026-12-11.md)
$N $PY code/exomoon/01_targets.py
$N $PY code/exomoon/02_select.py
$N $PY code/exomoon/04_expected.py
# 2. light curves from the public STScI bucket (two streams)
$N $PY code/exomoon/03_download.py 0 2 & $N $PY code/exomoon/03_download.py 1 2 & wait
# 3. Channel B (Trojans): real, controls, injections; then summary
$N $PY code/exomoon/10_trojan.py 0 2 & $N $PY code/exomoon/10_trojan.py 1 2 & wait
$N $PY code/exomoon/11_trojan_summary.py
# 4. Channel A (moons): real, shifted-phase controls, subsets, injections; then summary
$N $PY code/exomoon/20_moon.py 0 3 & $N $PY code/exomoon/20_moon.py 1 3 & $N $PY code/exomoon/20_moon.py 2 3 & wait
$N $PY code/exomoon/21_moon_summary.py
# 5. follow-up of anything above threshold, figures, Skydex draft tables
$N $PY code/exomoon/12_trojan_vet.py > $W/trojan_summary/vet.log
$N $PY code/exomoon/30_figures.py
$N $PY code/exomoon/31_skydex_draft.py
$N $PY code/exomoon/32_make_entry.py
