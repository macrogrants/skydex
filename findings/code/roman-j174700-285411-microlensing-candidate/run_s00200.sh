#!/bin/sh
# Command sequence for the S00200 numbers (Roman program 1054). These are lines of the project's bulge run_all.sh, in order.
# They were run one by one on 2026-12-11; the sequence has not been re-executed end to end from a clean copy.
# PY = Python 3.12 with numpy scipy pandas pyarrow asdf gwcs roman_datamodels astropy pillow requests; N = worker count.
# Earlier steps of the same project (01_fetch.py, 02_lightcurves.py) download the per-exposure catalogues and build the star tables.
$PY code/bulge/07_twoepoch.py $N                   # night-1 vs night-2 photometry
$PY code/bulge/11_twoepoch_select.py               # two-epoch selection E1-E3 + controls
$PY code/bulge/12_multiband.py work/bulge/twoepoch/multiband_targets.csv work/bulge/twoepoch/multiband_F087.csv F087
$PY code/bulge/12_multiband.py work/bulge/twoepoch/multiband_targets.csv work/bulge/twoepoch/multiband_F213.csv F213
$PY code/bulge/17_twoepoch_vet.py                  # post-hoc vetting V1/V2, tiers, known-variable match
$PY code/bulge/12_multiband.py work/bulge/twoepoch/tierA_targets.csv work/bulge/twoepoch/multiband_oct_tierA.csv F184,F062
$PY code/bulge/21_tierA_pspl_screen.py             # achromatic point-lens screen of Tier A
$PY code/bulge/19_candidate_lc.py S00200,S00843,S00117,S00041,S00366 work/bulge/twoepoch/candidates_multiepoch
$PY code/bulge/18_pixel2.py work/bulge/twoepoch/pixel2_in.csv work/bulge/twoepoch/pixel2_out.csv     # pixel check night 1 vs 2
$PY code/bulge/20_epoch_cutouts.py S00200 work/bulge/twoepoch/multiband_F213.csv,work/bulge/twoepoch/multiband_oct_tierA.csv F213,F184
# ---------------------------------------------------------------- follow-up of the two-epoch candidate S00200 (266.753121 -28.903165)
# all outputs in work/bulge/s00200/ ; page assets in skydex/s00200/
grep -E "/L3/.*_asn.json" data/index/keys.tsv > work/bulge/tmp/l3_asn_keys.tsv
$PY code/transients/27_skycell_coverage.py 266.753121 -28.903165 1054 work/bulge/tmp/l3_asn_keys.tsv work/bulge/s00200/skycell   # (transients agent's script, unchanged) sky cells + all programs on them
$PY code/bulge/22_s00200_coverage.py               # every exposure/detector of any program that contains the position (coverage_S00200.csv)
$PY -W ignore code/bulge/23_s00200_archives.py ABCDEFG  # VIRAC2 time series (ESO TAP), VizieR IR/X-ray catalogues, CSC 2.1, HEASARC, MAST, SIMBAD, alert pages
$PY code/bulge/24_forced_phot.py S00200 266.753121 -28.903165 work/bulge/s00200/coverage_S00200.csv   # forced pixel photometry, 77 exposures, 8 filters
$PY code/bulge/28_s00200_virac.py                  # 2010-2019 VVV baseline, astrometric identity, Roman-VIRAC2 calibration, baseline estimates
$PY -u -W ignore code/bulge/25_s00200_lightcurve.py    # epoch table, within-night slope, PSPL / Gaussian / exponential fits, MCMC, profile likelihood
$PY -W ignore code/bulge/26_chromatic_control.py build ; $PY -W ignore code/bulge/26_chromatic_control.py run        # first control set (10 catalogued variables, F146+F213+F184)
$PY -W ignore code/bulge/26_chromatic_control.py pick
CTRL2=1 RISE_ONLY=1 $PY -W ignore code/bulge/26_chromatic_control.py build ; CTRL2=1 RISE_ONLY=1 $PY -W ignore code/bulge/26_chromatic_control.py run   # second control set (26 variables, F146+F213 to 09-30)
$PY -W ignore code/bulge/26_chromatic_control.py report   # chromatic test of S00200 against controls and the null from constant stars
$PY code/bulge/27_s00200_assets.py                 # skydex/s00200: WebP cutouts, lightcurve.csv, plot_series.json; updates twoepoch/candidates_multiepoch.csv
$PY skydex/s00200/make_entry.py   # entry header and plot from the tables
