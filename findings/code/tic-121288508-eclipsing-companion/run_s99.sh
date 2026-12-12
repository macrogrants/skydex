#!/bin/sh
# Sector-99 post-processing, 2026-12-11 (EST), in the order it was run (grey, ~/sky/d6-recent-sector-ebs/p99; at most 2 workers).
# Pipeline scripts not in this folder are the published ones (byte-identical, MD5-checked):
#   findings/code/tic-219329329-transit-candidate/   proc_sector.sh, 05-30, 24, 28, 29, 30, core.py, tlscore.py, vetlib.py, tap.py, novx.py
#   findings/code/tic-349197137-eclipsing-companion/ 09_novelty_p93.py, 25_deep_p93.py, 33-35, 35b_ephem_p93.py, 36_hr_p93.py,
#                                                    39_dr4_cone_p93.py, 42_archives.py, fit_p93.py, tmodel.py
#   findings/code/tic-379195818-eclipsing-companion/ 37_gaia_epochs.py
# Here: 26_planet_tables_p93.py, 27_positional_p93.py (sector-93 copies, not published before), 43_pertransit_null_p99.py,
# 38_fig_p99.py, 40_collect_p99.py.
# User-Agent "skydex-client" forced for every step with a sitecustomize shim on PYTHONPATH (requests and urllib).
set -e
PY=python3; T=121288508; RA=128.687215933; DE=-4.94132659132; SID=3065433199855457792

# 1. selection, rule E, mirrored-flux control, blind TOI recovery, triage, pixel vetting (19:50-20:03)
#    Gate: the six VizieR positive controls of 05_known_hits.py pass before; repeated after; accepted only if kostov.csv exists and
#    triage.csv has no lookup_error. (First attempt accepted.)
$PY -c 'import importlib,sys; K=importlib.import_module("05_known_hits"); b=[k for k,(r,d) in K.CTRL.items() if (lambda v: v is None or len(v[k])<1)(K.viz(r,d,5.0))]; sys.exit(1 if b else 0)'
sh proc_sector.sh 99 <dir with the sector-99 results.csv and meta.csv>
test -f kostov.csv

# 2. all-sector check: the pixel-clean unlisted star (deep_a) and the unlisted single-pixel-rule failures 53673305, 60727141, 448535938 (deep_b)
$PY 25_deep_p93.py deep_a.csv deep_a & $PY 25_deep_p93.py deep_b.csv deep_b & wait
ln -sfn deep_a deep

# 3. fits (TIC 8.2: R 1.39784, M 1.18, Teff 6178, density 0.432 solar; Gaia DR3 FLAME: R 1.434, M 1.071)
$PY 28_fit.py $T deep 1.39784 1.18 6178
(cd arch && TM_NR=50 $PY fit_p93.py ../deep/lc_$T.npz prior -0.365 0.08 1.398 0.07 4000 fitmc_${T}_TIC.json 3.027081694406192 2964.3918087295347)
(cd arch && TM_NR=50 $PY fit_p93.py ../deep/lc_$T.npz free 0 1 1.398 0.07 3000 fitmc_${T}_free.json 3.027081694406192 2964.3918087295347)

# 4. lookups (surv1.csv = the vetted row of TIC 121288508)
$PY 24_planet_lists.py surv1.csv planet_lists_$T.csv
$PY 09_novelty_p93.py surv1.csv novelty_$T.csv novelty_log_$T.json
$PY 26_planet_tables_p93.py surv1.csv planet_tables_$T.json
$PY 27_positional_p93.py surv1.csv positional_$T.json
$PY 29_gaia_dr4.py surv1.csv gaia_dr4_$T.json
$PY 39_dr4_cone_p93.py cand/dr4_cone.json surv1.csv
$PY 36_hr_p93.py cand/hr_$T.json surv1.csv
#    by hand (recorded in novelty_121288508.json, hand_run_lookups): Kostov+ 2025 cone with control TIC 1051 before and after,
#    SIMBAD CfA TAP retry with pi Men before and after, ExoFOP CSV 21-arcsec cone, Skydex main grep and PR searches.

# 5. candidate products and centroid-method control (5 known TOIs of sector 99, TLS ephemerides of this search)
T14=0.09   # trap_T14_d of deep/deep.csv
$PY 30_candidate.py $T $RA $DE deep 99,7,34,61,88 cand     # re-run with order 99,34,88,61,7 for the figure (sector 7 failed in the first run)
$PY 34_secondary.py $T $T14 cand/secondary_$T.json
$PY 35_timing.py $T cand/timing_$T.json
$PY 35b_ephem_p93.py $T
$PY 43_pertransit_null_p99.py $T cand/pertransit_null_$T.json
$PY 33_centroid_sky.py $T $RA $DE 3.0270768550113796 3581.9188123513613 $T14 7,34,61,88,99 cand/centroid_$T.json
$PY 33_centroid_sky.py 158588995 164.587438 -36.858093 1.977467 4047.614534 0.043137 99 cand/ctrl_centroid_158588995.json
$PY 33_centroid_sky.py 13349647 131.580407 -8.026948 1.536632 4050.551929 0.068328 99 cand/ctrl_centroid_13349647.json
$PY 33_centroid_sky.py 286099128 140.845651 2.932543 3.778091 4052.659902 0.089726 99 cand/ctrl_centroid_286099128.json
$PY 33_centroid_sky.py 448589187 166.318926 -34.122771 3.064571 4048.981498 0.094734 99 cand/ctrl_centroid_448589187.json
$PY 33_centroid_sky.py 49043968 164.349384 -29.997128 6.241250 4048.501097 0.141998 99 cand/ctrl_centroid_49043968.json
$PY 30_candidate.py $T $RA $DE deep 99,34,88,61,7 cand

# 6. ground archives, Gaia DR3 FLAME, Gaia DR4 epoch photometry (3 download attempts failed: HTTP 500 / no data), Gaia-radius MCMC, figure
$PY 42_archives.py $T $RA $DE 3.0270768550113796 3581.9188123513613 5.77e-06 0.00086 $T14 0.0107 cand/archives_$T.json
#    FLAME: SELECT radius_flame, mass_flame, ... FROM gaiadr3.astrophysical_parameters WHERE source_id = $SID  -> cand/flame_$T.json
(cd arch && TM_NR=50 $PY fit_p93.py ../deep/lc_$T.npz prior -0.440 0.08 1.434 0.04 4000 fitmc_${T}_Gaia.json 3.027081694406192 2964.3918087295347)
$PY 38_fig_p99.py $T cand/$T-checks.png

# 7. merge
$PY 40_collect_p99.py out
