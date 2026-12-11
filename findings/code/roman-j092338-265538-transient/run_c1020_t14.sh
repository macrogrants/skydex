#!/bin/sh
# Command sequence for the program-1020 candidate C1020_T14 (Roman J092338.80+265538.6). Run from the project root.
# Every job was run with: nice -n 19 ionice -c3, OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1.
# The steps were run one by one on 2026-12-11; the sequence has not been re-executed end to end from a clean copy.
set -e
PY=.venv/bin/python; T=code/transients2; W=work/transients2/c1020_t; CUTS=work/transients2/CUTS_v2_2026-12-11.json
# 1. search of the field (cuts frozen 2026-12-11T20:43Z; amendments AM1-AM5 and AM1b are dated in CUTS_v2_2026-12-11.txt)
$PY $T/03_fetch_catalogs.py 1020                       # per-exposure L4 catalogues of program 1020
$PY $T/04b_gaia.py c1020                               # Gaia DR3 stars for the bright-star veto
$PY $T/05_search.py c1020 $CUTS v2 --blind             # appear/disappear and flux-change selection, real + scrambled-epoch + same-night split
$PY $T/07_post.py c1020 v2                             # frozen cuts, cut flow (cutflow_T.csv)
$PY $T/07b_amend.py c1020 v2                           # dated amendments (amend_counts.csv)
$PY $T/10_list.py c1020 v2                             # cat_candidates.csv: C1020_T14 is a tier-2 position (one filter, F062)
# 2. pixel-level forced photometry on the calibrated images (every detector-exposure covering the position)
mkdir -p $W/C1020_T14
# work/transients2/summary/vet4_cands.csv holds five positions: C1020_F02, C1020_T14, C1020_T16, C1020_T20 and the control S1009_F01.
# The cap of 4 detector-exposures per filter and epoch was not reached at this position (2 to 3 cover it), so every covering exposure is measured.
$PY $T/cls_lightcurve.py work/transients2/summary/vet4_cands.csv vet4 --cap 4 --threads 2
$PY $T/c1020_measure.py C1020_T14                      # per epoch, filter and detector position; limits; gained flux; motion; photometry.csv, plot_series.json
$PY $T/c1020_pixels.py C1020_T14                       # pixels and flags in the aperture, exposure by exposure
$PY $T/c1020_neighbours.py C1020_T14                   # pipeline catalogue rows at and around the position
$PY $T/c1020_mirror.py                                 # galaxy light at the same distance from the galaxy centre on the other sides
$PY $T/c1020_assets.py C1020_T14                       # cutouts
# 3. context and known-object checks (anonymous public queries)
$PY $T/c1020_host.py C1020_T14                         # NED, SIMBAD, dust service (VizieR TAP, SkyServer and Data Lab did not answer)
$PY $T/c1020_host2.py C1020_T14                        # SDSS DR16 and Legacy Surveys photometric redshifts (VizieR mirror), DESI DR1 layer, with controls
printf 'id,ra,dec\nC1020_T16,140.951956,26.979311\nC1020_T14,140.911679,26.927392\n' > $W/pos.csv
$PY $T/12_crossmatch.py c1020_t $W/pos.csv det --times 2026-11-01T11:40:00
$PY $T/c1020_xm_trim.py                                # per-candidate copy with the long Solar System lists shortened
$PY $T/c1020_ztf.py                                    # ZTF alert objects from ALeRCE, with a control
$PY $T/c1020_sso.py                                    # rates a Solar System object would show at this geometry; solar colours
$PY code/skydex/tns_mirror.py cone 263.03981 73.05540 10      # control: must return AT 2026amvp
$PY code/skydex/tns_mirror.py cone 140.911679 26.927392 60
$PY code/skydex/tns_mirror.py cone 140.911679 26.927392 900
$PY code/skydex/build_index.py; $PY code/skydex/match.py 140.911679 26.927392 30; $PY code/skydex/match.py 140.911679 26.927392 1200
printf 'id,ra,dec,utc\nC1020_T16,140.951956,26.979311,2026-11-01T11:45:00\nC1020_T14,140.911679,26.927392,2026-11-01T11:40:00\n' > $W/pos_utc.csv
$PY code/archives/coverage.py --csv $W/pos_utc.csv --out $W/archives --threads 2 --skip roman_bucket
printf 'id,ra,dec,date\nC1020_T16,140.951956,26.979311,2026-11-01\nC1020_T14,140.911679,26.927392,2026-11-01\n' > $W/pos_date.csv
$PY $T/spec_coverage.py $W/pos_date.csv $W/spec_coverage.csv
# 4. interpretation checks (no network) and the entry
$PY $T/c1020_interp.py C1020_T14
$PY skydex/c1020-t14/make_entry.py
