#!/bin/sh
# Command sequence for the PFAC-field candidate P1084_T57 (Roman J174023.13+730300.6). Run from the project root.
# Every job was run with: nice -n 19 ionice -c3, OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1.
# The steps were run one by one on 2026-12-11 and 2026-12-12 (UT); the sequence has not been re-executed end to end from a clean copy.
# The two candidates of this field (P1084_T57, P1084_T60) share the tables written by steps 2 to 4.
set -e
PY=.venv/bin/python; T=code/transients2; W=work/transients2/p1084_t; CUTS=work/transients2/CUTS_v2_2026-12-11.json
# 1. search of the field (cuts frozen 2026-12-11T20:43Z; amendments AM1-AM5 and AM1b are dated in CUTS_v2_2026-12-11.txt)
$PY $T/03_fetch_catalogs.py 1084; $PY $T/03_fetch_catalogs.py 1088; $PY $T/03_fetch_catalogs.py 1033   # per-exposure L4 catalogues
$PY $T/04b_gaia.py pfac1084                           # Gaia DR3 stars for the bright-star veto
$PY $T/05_search.py pfac1084 $CUTS v2 --blind         # appear/disappear and flux-change selection, real + scrambled-date + same-night split
$PY $T/07_post.py pfac1084 v2                         # frozen cuts, cut flow (cutflow_T.csv)
$PY $T/07b_amend.py pfac1084 v2                       # dated amendments (amend_counts.csv)
$PY $T/10_list.py pfac1084 v2                         # cat_candidates.csv: P1084_T57 is a tier-1 appearing position (F129, F184)
# pixel-level screening of the tier-1 list in F158 and F184 (vet_p1084_multiepoch.csv, vet_p1084_roll.csv); the forced photometry of the
# whole list was made in three batches with cls_lightcurve.py (tags vet_p1084_0, vet_p1084_1, vet_p1084_2; filters F158 and F184)
$PY $T/19_multiepoch_verdict.py work/transients2/summary/vet_p1084_multiepoch.csv work/transients2/pfac1084/v2/cand_tier1.csv vet_p1084_0 vet_p1084_1 vet_p1084_2
$PY $T/20_roll_check.py work/transients2/summary/vet_p1084_flagged.csv pfac1084 work/transients2/summary/vet_p1084_roll.csv vet_p1084_0 vet_p1084_1 vet_p1084_2   # input: the 42 positions that change by 5 sigma in at least one filter
# 2. forced photometry in every filter and on every date (up to two detector-exposures per filter and date)
mkdir -p $W/P1084_T57 $W/P1084_T60
printf 'id,ra,dec\nP1084_T57,265.096375,73.050169\nP1084_T60,264.882793,72.960745\n' > $W/cands.csv
$PY $T/cls_lightcurve.py $W/cands.csv p1084_t --cap 2 --threads 3
$PY $T/p1084_measure.py P1084_T57                     # per date and filter; level before the rise; pair consistency; aperture ratio; motion; photometry.csv, plot_series.json
$PY $T/p1084_pixels.py P1084_T57                      # pixels and flags in the aperture, exposure by exposure
$PY $T/p1084_neighbours.py P1084_T57                  # pipeline catalogue rows at and around the position
$PY $T/p1084_roll.py P1084_T57                        # roll angles, bright stars, identical pointings, ring test
$PY $T/p1084_assets.py P1084_T57                      # cutouts
# 3. context and known-object checks (anonymous public queries, 2026-12-12 02:46 to 03:14 UT)
$PY $T/p1084_host.py P1084_T57                        # NED, SIMBAD, dust service (VizieR TAP at CDS and Data Lab did not answer)
$PY $T/p1084_host2.py P1084_T57                       # SDSS DR16 and Legacy Surveys photometric redshifts (VizieR mirror), DESI DR1 layer, with controls
cp $W/cands.csv $W/pos.csv
$PY $T/12_crossmatch.py p1084_t $W/pos.csv det --times 2026-10-29T13:02:57
$PY $T/17_rubin_cone.py $W/pos.csv $W/rubin_cone.csv  # Rubin alert objects from ALeRCE, with a control
$PY code/skydex/tns_mirror.py cone 263.03981 73.05540 10      # control: must return AT 2026amvp
$PY code/skydex/tns_mirror.py cone 265.096375 73.050169 30
$PY code/skydex/tns_mirror.py cone 265.096375 73.050169 900
$PY code/skydex/build_index.py; $PY code/skydex/match.py 265.096375 73.050169 10; $PY code/skydex/match.py 265.096375 73.050169 120
printf 'id,ra,dec,utc\nP1084_T57,265.096375,73.050169,2026-10-29T13:02:57\nP1084_T60,264.882793,72.960745,2026-10-29T13:19:04\n' > $W/pos_utc.csv
$PY code/archives/coverage.py --csv $W/pos_utc.csv --out $W/archives --threads 2 --skip roman_bucket
printf 'id,ra,dec,date\nP1084_T57,265.096375,73.050169,2026-10-29\nP1084_T60,264.882793,72.960745,2026-10-29\n' > $W/pos_date.csv
$PY $T/spec_coverage.py $W/pos_date.csv $W/spec_coverage.csv
# 4. host association, class fits under the fixed rules (work/transients2/cls/RULES_classification.txt), and the entry
$PY $T/cls_host.py p1084_t                            # hosts.csv
# objects.csv (attached) was written by hand from hosts.csv: flux mode "baseline" (an extended source within 1 arcsec), no redshift
$PY $T/cls_classify.py $W/objects.csv --out $W/fits
$PY $T/p1084_entry.py P1084_T57
