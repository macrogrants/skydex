#!/bin/bash
# LMC short-period variable catalogue (program 1018, F146).  Run from the project root (the project root).
# Reads the light-curve matrices of the earlier search in work/lmc/lc (read-only); writes only to work/lmcvar.
# Rules and their dated amendments: code/lmcvar/CUTS.md.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY="nice -n 19 ionice -c3 .venv/bin/python -W ignore"
C=code/lmcvar; W=work/lmcvar
mkdir -p $W/s1 $W/sel $W/pix $W/ext $W/fig $W/catalogue

# 1. detrending, periodogram, controls (time-shuffle, block-shuffle), dip filter, injections; 36 sets, <= 6 at a time
#    (one set: 01_search.py --det wfi01 --date 1)
$PY $C/01_search.py --nproc 6 > $W/01_search.log 2>&1
# 2. external catalogues (OGLE-IV/III, Gaia DR3 variability, VSX, EROS-2, MACHO, VMC, SIMBAD); query log in $W/ext
$PY $C/02_fetch_catalogs.py
# 3. colours from program 1006
$PY $C/03_colors.py > $W/03_colors.log 2>&1;  $PY $C/03b_colors_fill.py > $W/03b_colors_fill.log 2>&1
# 4. thresholds, cut-flow, artefact bins, neighbour copies, detector cells, date-A test, injection efficiency
$PY $C/04_select.py > $W/04_select.log 2>&1
# 5. eclipse-like dips;  8. light-curve features
$PY $C/05_dips.py > $W/05_dips.log 2>&1
$PY $C/08_features.py > $W/08_features.log 2>&1
# 10. classes and working catalogues;  9. cross-match (needs 10)
$PY $C/10_classify.py > $W/10_classify.log 2>&1
$PY $C/09_xmatch.py > $W/09_xmatch.log 2>&1
# 6-7. pixel level.  The random strips were drawn once (seed 20261211) and are recorded in $W/pix/strips.json;
#      the strips of the highlighted objects in $W/pix/highlight_strips.json.  Each strip: 648 range requests of 4 MiB.
for s in wfi03:4 wfi18:4 wfi17:13 wfi09:15 wfi09:8 wfi10:2 wfi15:7 wfi17:2 wfi16:8 wfi09:13 wfi03:5; do
  d=${s%%:*}; k=${s##*:}
  [ -f $W/pix/${d}_c${k}.npz ] || $PY $C/06_pixphot.py --det $d --chunk $k --targets $W/pix/stamp_targets.csv --threads 4 > $W/pix/${d}_c${k}.log 2>&1
done
$PY $C/06b_targets.py
$PY $C/07_pixverify.py --all > $W/07_pixverify.log 2>&1
$PY $C/07b_localise.py > $W/07b_localise.log 2>&1
$PY $C/07c_dipverify.py > $W/07c_dipverify.log 2>&1
# 11-14. highlighted objects, catalogue files, figures, purity tables
$PY $C/11_highlights.py > $W/11_highlights.log 2>&1
$PY $C/12_deliver.py > $W/12_deliver.log 2>&1
$PY $C/13_figures.py > $W/13_figures.log 2>&1
$PY $C/14_purity.py > $W/14_purity.log 2>&1
# Skydex index (refresh, then match my positions)
.venv/bin/python code/skydex/build_index.py
.venv/bin/python code/skydex/match.py --csv $W/sel/all_positions_for_skydex.csv --ra-col ra --dec-col dec --id-col name --radius 5 --out $W/sel/skydex_matches.csv

# Transient Name Server (Fink mirror) on all catalogue positions, with the control
.venv/bin/python code/skydex/tns_mirror.py csv $W/sel/all_positions_for_skydex.csv ra dec name 5 > $W/sel/tns_mirror_all.txt
.venv/bin/python code/skydex/tns_mirror.py cone 263.03981 73.05540 10 > $W/sel/tns_mirror_control.txt

# 20-27. Follow-up of the pulsating white dwarf candidate RLMCV 09-011245 (rules Z1-Z3 in CUTS.md); outputs in $W/zz
mkdir -p $W/zz/models
$PY $C/20_zz_gaia.py                                        # Gaia DR3 record, variability tables, distance
$PY $C/21_zz_astrometry.py                                  # parallax significance in the field, LMC proper motion, Roman-epoch position
$PY $C/21b_zz_pairs.py > $W/zz/21b_pairs.log                # close-pair calibration of the position shift (post hoc)
$PY $C/22_zz_pulsation.py > $W/zz/22_pulsation.log 2>&1     # halves, pixel photometry, neighbours, shuffles, amplitude map
$PY $C/23_zz_multiband.py > $W/zz/23_multiband.log 2>&1     # per-exposure fluxes in programs 1006, 1008, 1028, 1029, 1041, 1047
$PY $C/24_zz_known.py                                       # known-object checks with controls
$PY $C/25_zz_multiband_test.py > $W/zz/25_multiband_test.log 2>&1   # pre-registered independent-epoch test (program 1006)
# model inputs for step 26 (fetched 2026-12-11 into $W/zz/models): Table_DA from https://www.astro.umontreal.ca/~bergeron/CoolingModels/,
# filter curves svo_<facility>_<filter>.xml from the SVO Filter Profile Service (fps.php?ID=Roman/WFI.F146 etc.),
# vincent2020_ar5iv.txt = text of https://ar5iv.labs.arxiv.org/html/2010.02376
$PY $C/26_zz_sed.py > $W/zz/26_sed.log 2>&1                 # white dwarf model fit, published ZZ Ceti sample
$PY $C/27_zz_extra.py > $W/zz/27_extra.log 2>&1             # pointing-cycle fold, neighbours, off-harmonic census, companion search
# Skydex drafts
.venv/bin/python skydex/lmcvar/roman-lmc-short-period-variable-candidates/make_assets.py
.venv/bin/python skydex/lmcvar/roman-lmc-short-period-variable-candidates/make_entry.py
.venv/bin/python skydex/lmcvar_zzceti/roman-j052051-691151-pulsating-white-dwarf-candidate/make_assets.py
.venv/bin/python skydex/lmcvar_zzceti/roman-j052051-691151-pulsating-white-dwarf-candidate/make_entry.py
