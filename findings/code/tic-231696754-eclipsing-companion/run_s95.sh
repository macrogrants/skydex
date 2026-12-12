#!/bin/sh
# Sector-95 post-processing, 2026-12-12 (EST), in the order it was run (grey, ~/sky/d6-recent-sector-ebs/p95; at most 2 compute workers,
# systemd units p95-proc, p95-deep, p95-fit, p95-nov, p95-cand, p95-arch, p95-cand2 with MemoryMax 2G, nice 10).
# Pipeline scripts not in this folder are the published ones (byte-identical, MD5-checked 2026-12-12):
#   findings/code/tic-219329329-transit-candidate/   proc_sector.sh, 05-30, 24, 28, 29, 30, core.py, tlscore.py, vetlib.py, tap.py, novx.py
#   findings/code/tic-349197137-eclipsing-companion/ 09_novelty_p93.py, 25_deep_p93.py, 33-35, 35b_ephem_p93.py, 36_hr_p93.py,
#                                                    39_dr4_cone_p93.py, 42_archives.py, fit_p93.py, tmodel.py
#   findings/code/tic-379195818-eclipsing-companion/ 37_gaia_epochs.py
#   findings/code/tic-121288508-eclipsing-companion/ 26_planet_tables_p93.py, 27_positional_p93.py, 43_pertransit_null_p99.py, 40_collect_p99.py
# Here: 38_fig_p95.py (label only), 40_collect_p95.py, xmatch_p95.py.
# User-Agent "skydex-client" forced for every step with a sitecustomize shim on PYTHONPATH (requests and urllib).
set -e
PY=python3

# 1. selection, rule E, mirrored-flux control, blind TOI recovery, triage, pixel vetting (05:30-06:02)
#    Gate: the six VizieR positive controls of 05_known_hits.py pass before; repeated after; accepted only if kostov.csv exists and
#    triage.csv has no lookup_error. (First attempt accepted.)
$PY -c 'import importlib,sys; K=importlib.import_module("05_known_hits"); b=[k for k,(r,d) in K.CTRL.items() if (lambda v: v is None or len(v[k])<1)(K.viz(r,d,5.0))]; sys.exit(1 if b else 0)'
sh proc_sector.sh 95 <dir with the sector-95 results.csv and meta.csv>
test -f kostov.csv

# 2. ExoFOP TOI/CTOI match of all 61 vetted hits (TIC or 21 arcsec; ExoFOP CSVs of 2026-12-12 04:39 EST)
$PY xmatch_p95.py vetted.csv toi.csv ctoi.csv chk/toi_queue.json

# 3. all-sector check: 4 pixel-clean unlisted stars not already on Skydex (deep_a) and the 1 unlisted single-pixel-rule failure (deep_b)
#    deep_a.csv / deep_b.csv = the vetted.csv rows of 206497169, 31635535, 425935610, 231696754 / 197982240
$PY 25_deep_p93.py deep_a.csv deep_a & $PY 25_deep_p93.py deep_b.csv deep_b & wait
ln -sfn deep_a deep

# 4. fits (TIC 8.2 densities; +-0.08 dex), one worker per star
$PY 28_fit.py 206497169 deep 1.41522 1.22 6257
(cd arch && TM_NR=50 $PY fit_p93.py ../deep/lc_206497169.npz prior -0.366 0.08 1.41522 0.08 4000 fitmc_206497169_TIC.json 1.615968230333243 3154.8127868005477)
(cd arch && TM_NR=50 $PY fit_p93.py ../deep/lc_206497169.npz free 0 1 1.41522 0.08 3000 fitmc_206497169_free.json 1.615968230333243 3154.8127868005477)
$PY 28_fit.py 231696754 deep 1.37275 1.05 5827
(cd arch && TM_NR=50 $PY fit_p93.py ../deep/lc_231696754.npz prior -0.392 0.08 1.37275 0.07 4000 fitmc_231696754_TIC.json 1.8836378943609766 3127.852965772275)
(cd arch && TM_NR=50 $PY fit_p93.py ../deep/lc_231696754.npz free 0 1 1.37275 0.07 3000 fitmc_231696754_free.json 1.8836378943609766 3127.852965772275)

# 5. lookups (surv1.csv = the vetted rows of 206497169 and 231696754); ran alongside step 4 (network-bound)
$PY 24_planet_lists.py surv1.csv planet_lists_p95.csv
$PY 09_novelty_p93.py surv1.csv novelty_p95.csv novelty_log_p95.json
$PY 26_planet_tables_p93.py surv1.csv planet_tables_p95.json
$PY 27_positional_p93.py surv1.csv positional_p95.json
$PY 29_gaia_dr4.py surv1.csv gaia_dr4_p95.json
$PY 39_dr4_cone_p93.py cand/dr4_cone.json surv1.csv
$PY 36_hr_p93.py cand/hr_p95.json surv1.csv
#    by hand (recorded in novelty_<tic>.json, hand_run_lookups): Kostov+ 2025 cone with control TIC 1051 before and after, SIMBAD CfA TAP
#    with pi Men before and after, Gaia DR4 vari_classifier_result row, GALAH DR3 (VizieR J/MNRAS/506/150), Gaia DR4 NSS row of the
#    17.9-arcsec neighbour of 231696754, Skydex main grep and PR searches.

# 6. candidate products (one worker per star), then the centroid-method control on 5 pixel-clean TOIs of sector 95 (TLS ephemerides)
for X in "206497169 332.150005059 -23.2476810109 95,1,28,68,92" "231696754 327.785062307 -55.6207237724 95,1,27,28,67,68,102,103,104,105"; do
  set -- $X; T=$1
  T14=$($PY -c "import csv; print({r['tic']: r for r in csv.DictReader(open('deep/deep.csv'))}['$T']['trap_T14_d'])")   # 0.06 / 0.08
  $PY 30_candidate.py $T $2 $3 deep $4 cand
  $PY 34_secondary.py $T $T14 cand/secondary_$T.json
  $PY 35_timing.py $T cand/timing_$T.json
  $PY 35b_ephem_p93.py $T
  $PY 43_pertransit_null_p99.py $T cand/pertransit_null_$T.json
  EP=$($PY -c "import json; e=json.load(open('cand/timing_$T.json'))['ephemeris']; print(e['P'], e['T0'])")
  $PY 33_centroid_sky.py $T $2 $3 $EP $T14 $4 cand/centroid_$T.json
done
$PY 33_centroid_sky.py 141768070 91.9374190789 -73.3917326943 2.787020172442814 3885.099800142247 0.0696313787535083 95 cand/ctrl_centroid_141768070.json
$PY 33_centroid_sky.py 234489976 8.98044732262 -64.7224289052 3.8679152920670443 3885.158356247843 0.07078924862347767 95 cand/ctrl_centroid_234489976.json
$PY 33_centroid_sky.py 278821913 100.1986572 -56.5464892235 6.063156480031158 3886.357077224403 0.07146414626783473 95 cand/ctrl_centroid_278821913.json
$PY 33_centroid_sky.py 350153977 53.159261324 -81.2507437265 3.1839268377151684 3883.856174543624 0.1021152303811473 95 cand/ctrl_centroid_350153977.json
$PY 33_centroid_sky.py 231833236 24.1745227056 -64.8761020661 4.776151662204658 3888.162945550118 0.0715581355289774 95 cand/ctrl_centroid_231833236.json

# 7. ground archives (control WASP-4 b), Gaia DR3 FLAME, Gaia DR4 epoch photometry (2 tries per star, both HTTP 500: not available)
for X in "206497169 6818682829225196672 332.150005059 -23.2476810109" "231696754 6460664044877147520 327.785062307 -55.6207237724"; do
  set -- $X; T=$1
  E=$($PY -c "import json; e=json.load(open('cand/timing_$T.json'))['ephemeris']; print(e['P'], e['T0'], e['P_err'], e['T0_err'])")
  T14=$($PY -c "import csv; print({r['tic']: r for r in csv.DictReader(open('deep/deep.csv'))}['$T']['trap_T14_d'])")
  DEP=$($PY -c "import json; print(round(json.load(open('cand/pertransit_null_$T.json'))['mean_depth_ppt']/1000, 5))")
  $PY 42_archives.py $T $3 $4 $E $T14 $DEP cand/archives_$T.json
  #  FLAME: SELECT radius_flame, mass_flame, ... FROM gaiadr3.astrophysical_parameters WHERE source_id = $2  -> cand/flame_$T.json
done

# 8. figures (30_candidate.py re-run with sector 1 last, because sector 1 failed and left an empty panel), merge
$PY 30_candidate.py 206497169 332.150005059 -23.2476810109 deep 95,28,92,68,1 cand
$PY 30_candidate.py 231696754 327.785062307 -55.6207237724 deep 95,102,27,28,67,68,103,104,105,1 cand
$PY 38_fig_p95.py 206497169 cand/206497169-checks.png
$PY 38_fig_p95.py 231696754 cand/231696754-checks.png
$PY 40_collect_p95.py out 206497169 231696754
