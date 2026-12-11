#!/bin/sh
# Slow-mover search of the Roman public release (catalogue level). Run from the project root.
# Rules and their amendments (with times): work/movers/RULES_preregistered_2026-12-11.txt
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PY="nice -n 19 ionice -c3 .venv/bin/python"
S1049="1049_1024_r150 1049_1112_r150 1049_1208_r150"
# 1. field ranking (release-wide visit index + bucket listing + Skydex index)
$PY code/skydex/build_index.py
$PY code/movers/01_rank_fields.py > work/movers/01_rank_fields.log
# 2. catalogues (program 1049 is read from the transient search's cache work/transients/cat/1049) and stares
$PY code/movers/02_fetch.py 1020 6
$PY code/movers/03_define_stares.py 1049:work/transients/cat/1049 1020
S1020=$(.venv/bin/python -c "import json;print(' '.join(k for k in json.load(open('work/movers/stares_cfg.json')) if k.startswith('1020')))")
# 3. search: program 1049 (tiers S5 and S35, full n>=3 enumeration), program 1020 (tier S5, --linkmin 4; rules A3-A6).
#    A7: 1020_0915_r240 and 1020_1025_r248 were finished with one SHUF, one DISP and MIRR (--controls-lite), reusing the
#    real-data tracklet table of the interrupted full run (--reuse-real); 1020_1025_r337 and 1020_1025_r305 were run
#    with --controls-lite (A7 and its addenda).
for s in $S1049; do for t in S5 S35; do $PY code/movers/04_search.py $s $t; done; done
for s in $S1020; do
  case $s in
    1020_0915_r240|1020_1025_r248|1020_1025_r337|1020_1025_r305) X="--controls-lite" ;;
    *) X="" ;;
  esac
  $PY code/movers/04_search.py $s S5 --linkmin 4 $X > work/movers/search/${s}_S5.out 2>&1
done
$PY code/movers/11_summary.py S5 > work/movers/counts_S5.log; $PY code/movers/11_summary.py S35 > work/movers/counts_S35.log
# 4. injections (catalogue level): program 1049 all dates; program 1020 one 14-exposure and two 28-exposure stares
for s in $S1049; do $PY code/movers/04_search.py $s S5 --inject 6000 1; done
for s in 1020_1129_r325 1020_1024_r229 1020_0915_r240; do $PY code/movers/04_search.py $s S5 --linkmin 4 --inject 6000 1; done
# 5. positive controls: known objects from Roman's position (JPL sb_ident, one query at a time), published program-1020 tracks
for s in $S1049 $S1020; do $PY code/movers/05_known.py $s S5 > work/movers/known/known_$s.log 2>&1; done
$PY code/movers/08_external.py S5 > work/movers/external_1020.log
# 6. vetting: pixels (L2 files are streamed, nothing kept), block tests, orbits
$PY code/movers/06_vet_pixels.py 1049_1208_r150 S35 --threads 3 > work/movers/vet_1049_1208.log
$PY code/movers/06_vet_pixels.py 1049_1112_r150 S35 --threads 3 > work/movers/vet_1049_1112.log
$PY code/movers/10_block_tests.py 1049_1208_r150 S35; $PY code/movers/10_block_tests.py 1049_1112_r150 S35
$PY code/movers/07_orbits.py 1049_1208_r150 S35 --other 1049_1112_r150,1049_1024_r150 > work/movers/orbits_1049_1208.log
$PY code/movers/07_orbits.py 1049_1112_r150 S35 --other 1049_1208_r150,1049_1024_r150 > work/movers/orbits_1049_1112.log
# 8a (needed before the program-1020 vetting lists): class U and Trojan classification of every survivor
$PY code/movers/12_trojans.py classify S35 1049; $PY code/movers/12_trojans.py classify S5 1020
# program 1020: non-U survivors not matched to a published track are vetted (the lists used are in work/movers/vet_*.log):
#   fields not searched before: all survivors of r325, r326, r327; the fast non-U survivors of 0915_r240 and 1025_r248
#   (r329, 1024_r229: class U or slow only, see report)
for s in 1020_1129_r325 1020_1129_r326 1020_1129_r327; do $PY code/movers/06_vet_pixels.py $s S5 --threads 3 > work/movers/vet_$s.log; done
$PY code/movers/06_vet_pixels.py 1020_0915_r240 S5 --threads 3 --sid 1020_0915_r240_S5_000,1020_0915_r240_S5_001,1020_0915_r240_S5_222 > work/movers/vet_1020_0915_r240.log
$PY code/movers/06_vet_pixels.py 1020_1025_r248 S5 --threads 3 --sid 1020_1025_r248_S5_057,1020_1025_r248_S5_053 > work/movers/vet_1020_1025_r248.log
$PY code/movers/07_orbits.py 1020_1129_r325 S5 > work/movers/orbits_1020_1129_r325.log
#   fields searched before by others: only the fast (>= 0.6 arcsec/h) non-U survivors absent from the published list
V() { $PY code/movers/06_vet_pixels.py $1 S5 --threads 3 --sid $2 > work/movers/vet_$1.log; }
V 1020_1129_r316 1020_1129_r316_S5_000,1020_1129_r316_S5_001
V 1020_1129_r318 1020_1129_r318_S5_005
V 1020_1129_r319 1020_1129_r319_S5_002,1020_1129_r319_S5_004,1020_1129_r319_S5_005
V 1020_1129_r321 1020_1129_r321_S5_003,1020_1129_r321_S5_004,1020_1129_r321_S5_005
V 1020_1129_r322 1020_1129_r322_S5_004
V 1020_1129_r324 1020_1129_r324_S5_001
V 1020_1024_r155 1020_1024_r155_S5_003,1020_1024_r155_S5_026,1020_1024_r155_S5_039,1020_1024_r155_S5_062
V 1020_1024_r141 1020_1024_r141_S5_000,1020_1024_r141_S5_004,1020_1024_r141_S5_020
V 1020_0915_r229 1020_0915_r229_S5_003
V 1020_1024_r156 1020_1024_r156_S5_046
V 1020_1101_r141 1020_1101_r141_S5_003      # log of this run: work/movers/vet_1020_1101_r141_first.log
# field r141 has two visits (10-24, 11-01): cross-visit propagation of the fast non-U survivors, both directions
$PY code/movers/07_orbits.py 1020_1024_r141 S5 --sid $(for i in 000 001 002 003 004 005 008 020 025; do printf "1020_1024_r141_S5_%s," $i; done | sed 's/,$//') --other 1020_1101_r141 > work/movers/orbits_1020_1024_r141.log
$PY code/movers/07_orbits.py 1020_1101_r141 S5 --sid $(for i in 000 001 002 003 004 005 006 023; do printf "1020_1101_r141_S5_%s," $i; done | sed 's/,$//') --other 1020_1024_r141 > work/movers/orbits_1020_1101_r141.log
# 7. candidates: astrometry tables with Roman's barycentric position, full-astrometry ranging, displaced tracks, ITF
C="MOV-1049-A=1049_1208_r150_S5_001 MOV-1049-B=1049_1112_r150_S5_000 CT1-1208=1049_1208_r150_S5_000 CT1-1112=1049_1112_r150_S5_001 MOV-1020-A=1020_1129_r325_S5_000 MOV-1020-B=1020_1129_r326_S5_000 MOV-1020-C=1020_1129_r326_S5_001 MOV-1020-D=1020_1129_r327_S5_000 MOV-1020-E=1020_0915_r240_S5_000 MOV-1020-F=1020_0915_r240_S5_001"
ADD2="ADD-r155-003=1020_1024_r155_S5_003 ADD-r141-000-1024=1020_1024_r141_S5_000 ADD-r141-000-1101=1020_1101_r141_S5_003 ADD-r229-003=1020_0915_r229_S5_003 ADD-r156-046=1020_1024_r156_S5_046 ADD-r141-004=1020_1024_r141_S5_004 ADD-r141-020=1020_1024_r141_S5_020"
ADD="ADD-r316-000=1020_1129_r316_S5_000 ADD-r316-001=1020_1129_r316_S5_001 ADD-r318-005=1020_1129_r318_S5_005 ADD-r319-002=1020_1129_r319_S5_002 ADD-r319-004=1020_1129_r319_S5_004 ADD-r319-005=1020_1129_r319_S5_005 ADD-r321-003=1020_1129_r321_S5_003 ADD-r321-004=1020_1129_r321_S5_004 ADD-r321-005=1020_1129_r321_S5_005 ADD-r322-004=1020_1129_r322_S5_004 ADD-r324-001=1020_1129_r324_S5_001"
$PY code/movers/09_candidate_tables.py $C $ADD $ADD2
# every non-U survivor of the 2026-11-29 strip on the default grid (work/movers/orbits/fullfit_queue.txt), then the six
# candidates on the denser grid quoted in the report
$PY code/movers/15_fullfit.py $(cat work/movers/orbits/fullfit_queue.txt)
FULLFIT_NDELTA=400 FULLFIT_NRDOT=81 $PY code/movers/15_fullfit.py MOV-1020-A=1020_1129_r325_S5_000 MOV-1020-B=1020_1129_r326_S5_000 MOV-1020-C=1020_1129_r326_S5_001 MOV-1020-D=1020_1129_r327_S5_000 MOV-1049-A=1049_1208_r150_S5_001 MOV-1049-B=1049_1112_r150_S5_000 MOV-1020-E=1020_0915_r240_S5_000 MOV-1020-F=1020_0915_r240_S5_001
FULLFIT_NDELTA=400 FULLFIT_NRDOT=81 $PY code/movers/15_fullfit.py $(cat work/movers/orbits/fullfit_queue.txt) $(for i in 0 1 2 3 4 5; do printf "Kr305-00%d=1020_1025_r305_S5_00%d " $i $i; done) ADD-r155-003=1020_1024_r155_S5_003 ADD-r141-000-1024=1020_1024_r141_S5_000 ADD-r141-000-1101=1020_1101_r141_S5_003 ADD-r229-003=1020_0915_r229_S5_003 ADD-r156-046=1020_1024_r156_S5_046
$PY code/movers/14_displaced.py 1049_1208_r150_S35_000 1049_1208_r150_S35_001 1049_1112_r150_S35_000 1049_1112_r150_S35_001 1020_1129_r325_S5_000 1020_1129_r326_S5_000 1020_1129_r326_S5_001 1020_1129_r327_S5_000 \
  1020_0915_r240_S5_000 1020_0915_r240_S5_001 1020_1024_r155_S5_003 1020_1024_r155_S5_039 1020_1024_r141_S5_000 1020_1024_r141_S5_004 1020_1024_r141_S5_020 1020_1101_r141_S5_003 1020_0915_r229_S5_003 1020_1024_r156_S5_046 \
  1020_1129_r316_S5_000 1020_1129_r316_S5_001 1020_1129_r318_S5_005 1020_1129_r319_S5_002 1020_1129_r319_S5_004 1020_1129_r319_S5_005 1020_1129_r321_S5_003 1020_1129_r321_S5_004 1020_1129_r321_S5_005 1020_1129_r322_S5_004 1020_1129_r324_S5_001
# ITF: fetched once (129 MB), subset near the searched fields kept, full file deleted (see header of 13_itf.py)
$PY code/movers/13_itf.py
# 8. Trojans: geometry, lists, known Trojans in the footprints, propagated Neptune Trojans
$PY code/movers/12_trojans.py geometry > work/movers/trojans/geometry.log
$PY code/movers/12_trojans.py lists; $PY code/movers/12_trojans.py known > work/movers/trojans/known.log
$PY code/movers/12_trojans.py neptune > work/movers/trojans/neptune.log
# 9. merged survivor table and per-candidate summary
$PY code/movers/16_final_tables.py > work/movers/survivors_final.log
$PY code/movers/18_candidate_summary.py > work/movers/candidates/candidates_final.log
# 10. observer-position offset test (coordinator's addition): needs jplephem and JPL kernels (de421, de430_1850-2150, de438s,
#     de440s from https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/) under $EPHDIR for part C; both were kept only in a scratch
#     directory and deleted. Result: work/movers/observer_offset_test.txt
$PY code/movers/17_observer_offset.py > work/movers/observer_offset_test.log
# 11. Follow-up of 2026-12-11 (worker cap 6): the two-visit object in stare r141, the eleven other single-visit movers, the CT1 check.
#     Rules: work/movers/r141/RULES_r141_vetting_2026-12-11.txt (written before the checks; amendments R1 to R6 dated).
$PY code/movers/19_r141_pixels.py > work/movers/r141/pixels.log                 # streams 84 calibrated images; cut-outs and forced photometry
$PY code/movers/21_r141_frame.py                                                # frame offset between the two visits
$PY code/movers/20_jointfit.py r141_horizons r141 --obs horizons --frame-sys 0.005 > work/movers/r141/fit_r141_horizons.log
$PY code/movers/20_jointfit.py r141_meta r141 --obs meta --frame-sys 0.005 > work/movers/r141/fit_r141_meta.log
$PY code/movers/20_jointfit.py r141_twobody r141 --obs horizons --frame-sys 0.005 --twobody > work/movers/r141/fit_r141_twobody.log
$PY code/movers/20_jointfit.py r141_rescaled r141 --obs horizons --frame-sys 0.005 --rescale > work/movers/r141/fit_r141_rescaled.log
$PY code/movers/22_r141_displaced.py > work/movers/r141/displaced.log           # rules (a) and (b)
$PY code/movers/23_r141_mislink.py 1020_1024_r141 1020_1101_r141 --nreal 200 --nmin2 8 > work/movers/r141/mislink_fwd_n8.log
$PY code/movers/23_r141_mislink.py 1020_1101_r141 1020_1024_r141 --nreal 200 --nmin2 8 > work/movers/r141/mislink_rev_n8.log
$PY code/movers/23_r141_mislink.py 1020_1024_r141 1020_1101_r141 --nreal 10 --nmin2 3 --sid 1020_1024_r141_S5_000 > work/movers/r141/mislink_fwd_obj_n3.log
$PY code/movers/23_r141_mislink.py 1020_1101_r141 1020_1024_r141 --nreal 10 --nmin2 3 --sid 1020_1101_r141_S5_003 > work/movers/r141/mislink_rev_obj_n3.log
$PY code/movers/27_r141_mislink_fit.py > work/movers/r141/mislink_joint_fits.log # joint fits of every link with a stored second-visit track
$PY code/movers/24_r141_known.py > work/movers/r141/known_checks.log            # after the r141_horizons fit (uses its allowed-orbit family)
$PY skydex/movers_r141/make_assets.py; $PY skydex/movers_r141/make_entry.py     # cut-outs, tables and the draft entry
$PY code/movers/25_other_movers.py                                              # table of the eleven other single-visit movers
$PY code/movers/20_jointfit.py ct1_meta ct1 --obs meta > work/movers/r141/fit_ct1_meta.log
$PY code/movers/20_jointfit.py ct1_horizons ct1 --obs horizons > work/movers/r141/fit_ct1_horizons.log
$PY code/movers/20_jointfit.py ct1_meta_unprop ct1 --obs meta_unprop > work/movers/r141/fit_ct1_meta_unprop.log
$PY code/movers/20_jointfit.py ct1_meta_de441 ct1 --obs meta_de441 > work/movers/r141/fit_ct1_meta_de441.log
$PY code/movers/26_ct1_refit_summary.py                                         # -> work/movers/ct1_refit_check.txt
