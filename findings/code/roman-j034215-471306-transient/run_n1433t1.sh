#!/bin/sh
# Command sequence for the program-1089 candidate G1089_T01 (Roman J034215.88-471306.2). Run from the project root.
# Every job was run with: nice -n 19 ionice -c3, OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1.
# The steps were run one by one on 2026-12-11; the sequence has not been re-executed end to end from a clean copy.
set -e
PY=.venv/bin/python; T=code/transients2; W=work/transients2/n1433t1; CUTS=work/transients2/CUTS_v2_2026-12-11.json
# 1. search of the field (cuts frozen 2026-12-11T20:43Z; amendments AM1-AM5 and AM1b are dated in CUTS_v2_2026-12-11.txt)
$PY $T/03_fetch_catalogs.py 1089                       # per-exposure L4 catalogues of program 1089
$PY $T/04b_gaia.py gap1089                             # Gaia DR3 stars for the bright-star veto
$PY $T/05_search.py gap1089 $CUTS v2 --blind           # appear/disappear and flux-change selection, real + scrambled-epoch + same-night split
$PY $T/07_post.py gap1089 v2                           # frozen cuts, cut flow (cutflow_T.csv)
$PY $T/07b_amend.py gap1089 v2                         # dated amendments (amend_counts.csv)
$PY $T/10_list.py gap1089 v2                           # cat_candidates.csv: G1089_T01 is the only appearing source in >= 2 filters
# 2. pixel-level forced photometry on the calibrated images
mkdir -p $W; printf 'id,ra,dec\nG1089_T01,55.566163,-47.218395\n' > $W/pos.csv
$PY $T/cls_lightcurve.py $W/pos.csv g1089_t01 --cap 5 --threads 2                          # all seven filters, up to 6 exposures per date
$PY $T/cls_lightcurve.py $W/pos.csv n1433t1 --cap 40 --threads 2 --filters f062,f087,f106  # every covering exposure in three filters
$PY $T/n1433_measure.py                                # per date, pass and detector; limits; motion; photometry.csv, plot_series.json
$PY $T/09_cand_rows.py gap1089 $W/pos.csv 1.0 > $W/catalogue_rows_1arcsec.txt   # pipeline catalogue rows within 1 arcsec
$PY $T/n1433_neighbours.py                             # neighbourhood, point-source comparison
$PY $T/n1433_assets.py                                 # cutouts
# 3. context and known-object checks (anonymous public queries)
$PY $T/n1433_host.py                                   # NED, SIMBAD, dust service
$PY $T/12_crossmatch.py n1433t1 $W/pos.csv xm --times 2026-11-16T23:30:00
$PY code/skydex/tns_mirror.py cone 263.03981 73.05540 10      # control: must return AT 2026amvp
$PY code/skydex/tns_mirror.py cone 55.566163 -47.218395 60
$PY code/skydex/tns_mirror.py cone 55.566163 -47.218395 300
$PY code/skydex/build_index.py; $PY code/skydex/match.py 55.566163 -47.218395 30
printf 'id,ra,dec,utc\nG1089_T01,55.566163,-47.218395,2026-11-16T23:30:00\n' > $W/pos_utc.csv
$PY code/archives/coverage.py --csv $W/pos_utc.csv --out $W/archives --threads 2 --skip roman_bucket
printf 'id,ra,dec,date\nG1089_T01,55.566163,-47.218395,2026-11-16\n' > $W/pos_date.csv
$PY $T/spec_coverage.py $W/pos_date.csv $W/spec_coverage.csv
# 4. interpretation checks (no network) and the entry
$PY $T/n1433_interp.py
$PY skydex/n1433t1/make_entry.py
