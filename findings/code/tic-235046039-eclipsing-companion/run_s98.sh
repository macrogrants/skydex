#!/bin/sh
# Sector-98 post-processing, 2026-12-12 (EST), in the order it was run (grey, ~/sky/d6-recent-sector-ebs/p98; at most 2 compute workers,
# systemd units p98-proc, p98-deep, p98-fit, p98-nov, p98-cand, p98-cand2, p98-arch, p98-diag, p98-diag1, p98-arch2, p98-cen2 with
# MemoryMax 2G, nice 10).
# Pipeline scripts not in this folder are the published ones (byte-identical, MD5-checked 2026-12-12):
#   findings/code/tic-219329329-transit-candidate/   proc_sector.sh, 05-30, 24, 28, 29, 30, core.py, tlscore.py, vetlib.py, tap.py, novx.py
#   findings/code/tic-349197137-eclipsing-companion/ 09_novelty_p93.py, 25_deep_p93.py, 33-35, 35b_ephem_p93.py, 36_hr_p93.py,
#                                                    39_dr4_cone_p93.py, 42_archives.py, fit_p93.py, tmodel.py
#   findings/code/tic-379195818-eclipsing-companion/ 37_gaia_epochs.py
#   findings/code/tic-121288508-eclipsing-companion/ 26_planet_tables_p93.py, 27_positional_p93.py, 43_pertransit_null_p99.py
# Here: 38_fig_p98.py (label only), 40_collect_p98.py, xmatch_p98.py, scan_phase_p98.py, tesscut_shift_p98.py.
# User-Agent "skydex-client" forced for every step with a sitecustomize shim on PYTHONPATH (requests and urllib).
set -e
PY=python3
T=235046039; RA=82.4030626654196; DE=-48.4358189654605; SID=4797018774988969472

# 1. selection, rule E, mirrored-flux control, blind TOI recovery, triage, pixel vetting (10:37-10:53)
#    Gate: the six VizieR positive controls of 05_known_hits.py pass before; repeated after; accepted only if kostov.csv exists and
#    triage.csv has no lookup_error. (First attempt accepted.)
$PY -c 'import importlib,sys; K=importlib.import_module("05_known_hits"); b=[k for k,(r,d) in K.CTRL.items() if (lambda v: v is None or len(v[k])<1)(K.viz(r,d,5.0))]; sys.exit(1 if b else 0)'
sh proc_sector.sh 98 <dir with the sector-98 results.csv and meta.csv>
test -f kostov.csv

# 2. ExoFOP TOI/CTOI match of all 49 vetted hits (TIC or 21 arcsec; ExoFOP CSVs of 2026-12-12 04:39 EST)
$PY xmatch_p98.py vetted.csv toi.csv ctoi.csv chk/toi_queue.json

# 3. all-sector check: 2 pixel-clean unlisted stars (deep_a) and the 4 unlisted single-pixel-rule failures (deep_b, post hoc)
#    deep_a.csv / deep_b.csv = the vetted.csv rows of 235046039, 231729075 / 143351211, 300384329, 138825140, 399756350
$PY 25_deep_p93.py deep_a.csv deep_a & $PY 25_deep_p93.py deep_b.csv deep_b & wait
ln -sfn deep_a deep

# 4. fits (TIC 8.2: R 1.01867, M 0.84, Teff 5054, rho 0.79 solar; no TIC error -> prior width 0.15 dex)
$PY 28_fit.py $T deep 1.01867 0.84 5054
(cd arch && TM_NR=50 $PY fit_p93.py ../deep/lc_$T.npz prior -0.100 0.15 1.01867 0.10 4000 fitmc_${T}_TIC.json 1.5888216025341313 3663.551596580135)
(cd arch && TM_NR=50 $PY fit_p93.py ../deep/lc_$T.npz free 0 1 1.01867 0.10 3000 fitmc_${T}_free.json 1.5888216025341313 3663.551596580135)

# 5. lookups (surv1.csv = the vetted row of 235046039); ran alongside step 4 (network-bound)
$PY 24_planet_lists.py surv1.csv planet_lists_p98.csv
$PY 09_novelty_p93.py surv1.csv novelty_p98.csv novelty_log_p98.json
$PY 26_planet_tables_p93.py surv1.csv planet_tables_p98.json
$PY 27_positional_p93.py surv1.csv positional_p98.json
$PY 29_gaia_dr4.py surv1.csv gaia_dr4_p98.json
$PY 39_dr4_cone_p93.py cand/dr4_cone.json surv1.csv
$PY 36_hr_p93.py cand/hr_p98.json surv1.csv
#    by hand (recorded in novelty_<tic>.json, hand_run_lookups): Kostov+ 2025 cone with control TIC 1051 before and after, SIMBAD CfA TAP
#    with pi Men before and after, Gaia DR4 nss_resolved_pair / nss_multiplicity / gaia_source rows of the star and its 0.65-arcsec
#    companion, Skydex main grep and PR searches.

# 6. centroid-method control on 4 pixel-clean TOIs and TIC 349197137 of sector 98 (TLS ephemerides of this search)
$PY 33_centroid_sky.py 141768070 91.937419 -73.391733 2.785802 3996.561774 0.061710 98 cand/ctrl_centroid_141768070.json
$PY 33_centroid_sky.py 260541432 97.080239 -56.965209 0.871501 3995.984035 0.045302 98 cand/ctrl_centroid_260541432.json
$PY 33_centroid_sky.py 235078021 86.427608 -45.029484 5.221506 3997.027702 0.083794 98 cand/ctrl_centroid_235078021.json
$PY 33_centroid_sky.py 278821913 100.198657 -56.546489 6.062315 3995.430075 0.057747 98 cand/ctrl_centroid_278821913.json
$PY 33_centroid_sky.py 349197137 109.053369 -63.590178 1.637155 3996.413325 0.043512 98 cand/ctrl_centroid_349197137.json

# 7. candidate products (after 28_fit.py; a first attempt started too early and produced nothing)
T14=$($PY -c "import csv; print({r['tic']: r for r in csv.DictReader(open('deep/deep.csv'))}['$T']['trap_T14_d'])")   # 0.05
$PY 30_candidate.py $T $RA $DE deep 98,87,4,5,6,31,32,33 cand
$PY 34_secondary.py $T $T14 cand/secondary_$T.json
$PY 35_timing.py $T cand/timing_$T.json
$PY 35b_ephem_p93.py $T
$PY 43_pertransit_null_p99.py $T cand/pertransit_null_$T.json
EP=$($PY -c "import json; e=json.load(open('cand/timing_$T.json'))['ephemeris']; print(e['P'], e['T0'])")
$PY 33_centroid_sky.py $T $RA $DE $EP $T14 98,87,4,5,6,31,32,33 cand/centroid_$T.json     # later kept as centroid_<tic>_2sector.json
$PY scan_phase_p98.py $T $T14 cand/scan_phase_$T.json                                       # post hoc: where is the 3.22-sigma box?

# 8. ground archives (control WASP-4 b), Gaia DR3 FLAME, Gaia DR4 epoch photometry (2 tries, both HTTP 500: not available),
#    30_candidate.py re-run with the failed TESScut sectors last, second figure
E=$($PY -c "import json; e=json.load(open('cand/timing_$T.json'))['ephemeris']; print(e['P'], e['T0'], e['P_err'], e['T0_err'])")
DEP=$($PY -c "import json; print(round(json.load(open('cand/pertransit_null_$T.json'))['mean_depth_ppt']/1000, 5))")
$PY 42_archives.py $T $RA $DE $E $T14 $DEP cand/archives_$T.json                         # later kept as archives_<tic>_2sector.json
#  FLAME: SELECT radius_flame, mass_flame, ... FROM gaiadr3.astrophysical_parameters WHERE source_id = $SID  -> cand/flame_$T.json
$PY 30_candidate.py $T $RA $DE deep 98,31,87,32,33,4,5,6 cand
$PY 38_fig_p98.py $T cand/$T-checks.png

# 9. post hoc: the 2020 TESScut dips are shallower at the 2-sector ephemeris; scan a time shift (5-min, then 1-min steps)
$PY tesscut_shift_p98.py $RA $DE 1.5888264701353827 3846.2655739271167 0.05 31,32,33,87,98 cand/tesscut_shift_$T.json
$PY tesscut_shift_p98.py $RA $DE 1.5888264701353827 3846.2655739271167 0.05 31,32,33 cand/tesscut_shift1_$T.json 1
#    -> +20 +- 2 min at mean epoch -1044.7 -> P = 1.5888132 +- 0.0000015 d (same T0); re-run centroids and archives with it
cp cand/archives_$T.json cand/archives_${T}_2sector.json
$PY 42_archives.py $T $RA $DE 1.5888132 3846.2655739271167 0.0000015 0.000737 0.05 0.00733 cand/archives_$T.json
cp cand/centroid_$T.json cand/centroid_${T}_2sector.json
$PY 33_centroid_sky.py $T $RA $DE 1.5888132 3846.2655739271167 0.05 98,87,4,5,6,31,32,33 cand/centroid_$T.json
$PY 38_fig_p98.py $T cand/$T-checks.png

# 10. merge
$PY 40_collect_p98.py out $T
