#!/bin/sh
# Sector-93 post-processing, 2026-12-11, in the order it was run (grey, ~/sky/d6-recent-sector-ebs/p93; 3 workers at most).
# Pipeline scripts not in this folder are the published ones in findings/code/tic-219329329-transit-candidate/ (unchanged);
# 33_centroid_sky.py, 34_secondary.py, 35_timing.py, 38_fig.py are the sector-101 versions (38_fig.py: control label changed to S93).
# User-Agent "skydex-client" was forced for steps 2 onwards with a sitecustomize shim on PYTHONPATH (requests and urllib).
set -e
PY=python3
# 1. selection, rule E, mirrored-flux control, blind TOI recovery (03:12)
#    proc_sector.sh 93 <dir> stopped at 05_known_hits.py: VizieR positive control failed (CfA mirror and Strasbourg down).
# 2. pixel vetting of all 205 periodic hits before triage, 3 shards (cache vet/<tic>.json is reused by proc_sector.sh)
for i in 0 1 2; do D6_SECTOR=93 $PY 06_vet.py hits.csv 1 $i 3 & done; wait
mkdir -p preview && (cd preview && ln -sfn ../vet vet && $PY ../10_assemble.py ../hits.csv)        # verdicts for all 205
# 3. the 7 pixel-clean stars not on the ExoFOP TOI/CTOI lists by TIC -> pre7.csv; host screens
$PY 24_planet_lists.py pre7.csv planet_lists_pre7.csv
$PY 27_positional_p93.py pre7.csv positional_pre7.json      # = 27_positional.py importing 09_novelty_p93
$PY 36_hr_p93.py cand/hr_pre7.json pre7.csv
$PY 25_deep_p93.py deep_a.csv deep_a & $PY 25_deep_p93.py deep_b.csv deep_b & wait               # 4 stars still open; merged into deep/
# 4. official run once the VizieR controls passed (03:53); VizieR failed again mid-run (see CRITERIA_transits.txt)
#    proc_sector.sh 93 <dir>
# 5. novelty for the leads (survivors.csv)
$PY 09_novelty_p93.py survivors.csv novelty.csv novelty_log.json
$PY 26_planet_tables_p93.py survivors.csv planet_tables.json # = 26_planet_tables.py importing 09_novelty_p93
$PY 29_gaia_dr4.py survivors.csv gaia_dr4.json
$PY 39_dr4_cone_p93.py cand/dr4_cone.json survivors.csv
# 6. fits for TIC 349197137 (TIC: R 1.0831, M 0.97, Teff 5523; Gaia DR3 FLAME R 1.131)
$PY 28_fit.py 349197137 deep 1.0831 0.97 5523
(cd arch && TM_NR=50 $PY fit_p93.py ../deep/lc_349197137.npz prior -0.117 0.08 1.083 0.054 4000 fitmc_349197137_TIC.json 1.63692 2965.15557)
(cd arch && TM_NR=50 $PY fit_p93.py ../deep/lc_349197137.npz prior -0.174 0.08 1.131 0.05 4000 fitmc_349197137_Gaia.json 1.63692 2965.15557)
(cd arch && TM_NR=50 $PY fit_p93.py ../deep/lc_349197137.npz free 0 1 1.083 0.054 3000 fitmc_349197137_free.json 1.63692 2965.15557)
# 7. candidate products
$PY 30_candidate.py 349197137 109.053368584 -63.5901780988 deep 93,1,13,27,38,61,69,87,98 cand   # sectors 1, 13 failed here
$PY 34_secondary.py 349197137 0.07 cand/secondary_349197137.json
$PY 35_timing.py 349197137 cand/timing_349197137.json
$PY 35b_ephem_p93.py 349197137
$PY 33_centroid_sky.py 349197137 109.053368584 -63.5901780988 1.6369198428415888 3600.281468910193 0.07 1,5,9,13,27,31,35,38,61,64,67,69,87,90,93,95,98 cand/centroid_349197137.json
$PY 33_centroid_sky.py 141768070 91.937419 -73.391733 2.785056 3832.16579 0.0574 93 cand/ctrl_centroid_141768070.json
$PY 33_centroid_sky.py 467931774 282.204934 -75.431601 1.350775 3830.73468 0.0749 93 cand/ctrl_centroid_467931774.json
$PY 33_centroid_sky.py 300868410 117.190093 -69.059294 3.142754 3831.51687 0.0711 93 cand/ctrl_centroid_300868410.json
$PY 33_centroid_sky.py 260304800 94.535513 -57.558838 3.442276 3832.24542 0.0894 93 cand/ctrl_centroid_260304800.json
$PY 33_centroid_sky.py 401704685 318.863288 -83.164481 4.214140 3832.58330 0.1156 93 cand/ctrl_centroid_401704685.json
$PY 43_pertransit_null_p93.py 349197137 cand/pertransit_null_349197137.json
$PY 42_archives.py 349197137 109.053368584 -63.5901780988 1.6369198428415888 3600.281468910193 2.1e-06 0.0005 0.07 0.00249 cand/archives_349197137.json
$PY 32_extra.py 349197137 deep 0.97 0.7817461 46 cand/extra_349197137.json       # RV bound; its box timing failed (not used)
$PY 38_fig.py 349197137 cand/349197137-checks.png
$PY 30_candidate.py 349197137 109.053368584 -63.5901780988 deep 93,38,87 cand    # page figure
# stellar parameters (TIC 8.2 via MAST; Gaia DR3 astrophysical_parameters; DR4 vari_rotation_modulation) -> cand/stellar_349197137.json
# Gaia DR4 epoch photometry: ESA data server RETRIEVAL_TYPE=EPOCH_PHOTOMETRY for Gaia DR4 5285719395382900480 - 6 attempts failed.
# 8. merge
$PY 40_collect_p93.py stage
