#!/bin/sh
# Command sequence for the two program-1049 (COSMOS) candidates C1049_T07 (Roman J095945.84+022342.1) and C1049_T08 (Roman J100103.52+022338.9).
# Run from the project root. Every job was run with: nice -n 19 ionice -c3, OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1.
# The steps were run one by one on 2026-12-11; the sequence has not been re-executed end to end from a clean copy.
set -e
PY=.venv/bin/python; T=code/transients2; W=work/transients2/cosmos_t; CUTS=work/transients2/CUTS_v2_2026-12-11.json
# 1. search of the field (cuts frozen 2026-12-11T20:43Z; amendments AM1-AM5 and AM1b are dated in CUTS_v2_2026-12-11.txt)
$PY $T/03_fetch_catalogs.py 1049                       # per-exposure L4 catalogues of program 1049
$PY $T/04b_gaia.py cosmos1049                          # Gaia DR3 stars for the bright-star veto
$PY $T/05_search.py cosmos1049 $CUTS v2 --blind        # appear/disappear and flux-change selection, real + scrambled-epoch + same-night split
$PY $T/07_post.py cosmos1049 v2                        # frozen cuts, cut flow (cutflow_T.csv)
$PY $T/07b_amend.py cosmos1049 v2                      # dated amendments (amend_counts.csv)
$PY $T/10_list.py cosmos1049 v2                        # cat_candidates.csv: C1049_T07 and C1049_T08 are tier-2 appearing sources (one filter in the catalogue)
# 2. pixel-level forced photometry on the calibrated images (40 detector-exposures read: every one covering either position, except one per filter 4 pixels from a detector edge)
mkdir -p $W; printf 'id,ra,dec\nC1049_T07,149.940998,2.395029\nC1049_T08,150.264663,2.394148\n' > $W/pos.csv
$PY $T/cls_lightcurve.py $W/pos.csv cosmos_t --cap 40 --threads 2
$PY $T/cos_measure.py                                  # per date and detector; limits; gained flux; aperture ratio; motion; photometry.csv, plot_series.json
$PY $T/09_cand_rows.py cosmos1049 $W/pos.csv 1.0 > $W/catalogue_rows_1arcsec.txt   # pipeline catalogue rows within 1 arcsec
$PY $T/cos_neighbours.py                               # catalogue neighbourhood within 3 arcsec, point-source comparison
$PY $T/cos_assets.py                                   # stacks, difference stacks, cutouts
# 3. context and known-object checks (anonymous public queries)
$PY $T/cos_host.py                                     # COSMOS2020, COSMOS2015, DEIMOS, Chandra, VLA (IRSA), NED, dust service
$PY $T/12_crossmatch.py cosmos_t $W/pos.csv xm --times 2026-12-08T03:00:00
$PY code/skydex/tns_mirror.py cone 263.03981 73.05540 10      # control: must return AT 2026amvp
for p in "149.940998 2.395029" "150.264663 2.394148"; do $PY code/skydex/tns_mirror.py cone $p 60; $PY code/skydex/tns_mirror.py cone $p 300; done
$PY code/skydex/build_index.py; $PY code/skydex/match.py 149.940998 2.395029 30; $PY code/skydex/match.py 150.264663 2.394148 30
printf 'id,ra,dec,utc\nC1049_T07,149.940998,2.395029,2026-12-08T03:00:00\nC1049_T08,150.264663,2.394148,2026-12-08T03:00:00\n' > $W/pos_utc.csv
$PY code/archives/coverage.py --csv $W/pos_utc.csv --out $W/archives --threads 2 --skip roman_bucket
$PY $T/cos_rubin.py                                    # Rubin alert objects at the two positions (ALeRCE): light curves, positions, drift
printf 'id,ra,dec,date\nC1049_T07,149.940998,2.395029,2026-12-08\nC1049_T08,150.264663,2.394148,2026-12-08\n' > $W/pos_date.csv
$PY $T/spec_coverage.py $W/pos_date.csv $W/spec_coverage.csv
# 4. Solar System rates, interpretation checks and the entries
$PY $T/cos_motion.py                                   # expected rates for circular orbits 3-3000 au; colour of sunlight in the Roman bandpasses
$PY $T/cos_interp.py; $PY $T/cos_interp.py --rubin     # supernova-template grids: Roman only, and Roman with the Rubin fluxes of the same date
$PY skydex/cosmos-t07/make_entry.py; $PY skydex/cosmos-t08/make_entry.py
