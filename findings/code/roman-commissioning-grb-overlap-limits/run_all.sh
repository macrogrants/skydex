#!/bin/sh
# Gamma-ray-burst tracks: commands in order.  Run from the project root.  Analysis steps go through gate.sh
# (1-minute load below 27, nice 19, single-threaded).  State on 2026-12-12 20:00 UTC: every step below has run.
set -e
PY=.venv/bin/python
# 0  downloads (short, sequential, generic client name): see work/grb/HANDOFF.md section "Done" for the URLs
$PY -I code/grb/01_gcn_index.py                 # GCN tarball -> work/grb/gcn_circulars.jsonl
sh code/grb/gate.sh $PY code/grb/02_footprints.py   # detector outlines + check against real outlines
$PY code/grb/03_heasarc.py                      # Fermi GBM and GRB tables from HEASARC TAP (with control)
$PY -I code/grb/04_lists.py                     # Swift table, UKSSDC XRT list, Greiner, HEASARC -> positions_lists.csv
$PY code/grb/05_gcn_positions.py                # positions parsed from all circulars, tested against the footprint
$PY code/grb/06_overlap_lists.py                # Track B overlap table (its 200k-point area control is superseded: 212 deg2)
$PY code/grb/07_trackA_events.py                # Track A events from circulars
$PY code/grb/07b_trackA_table.py                # Track A burst table with classes
$PY code/grb/08_gbm_maps.py                     # GBM HEALPix localisation maps
sh code/grb/gate.sh $PY code/grb/09_healpix_footprint.py   # footprint raster for probability overlap
$PY code/grb/10_targets.py                      # Track B target table
sh code/grb/gate.sh $PY code/grb/11_fetch_cutouts.py       # L3 visit-coadd cutouts (skips files already present)
for b in 101224A 131108A 220518A 060116 060105 090422 101112A 111208A 150801B 160917A 191031D 200127A 230818A 231111A; do
  sh code/grb/gate.sh $PY code/grb/12_measure.py $b           # Track B measurement (101224A = positive control first)
done
sh code/grb/gate.sh $PY code/grb/17_ext_controls.py         # random-position controls, extended candidates only (R2a) -> trackB_summary.csv
sh code/grb/gate.sh $PY code/grb/16_latent.py ctrl_P1084_T61 262.67856 73.111889 101224A_host 285.924663 45.713572 \
   060116_s188 84.692869 -5.436943 060116_s180 84.692353 -5.437547 101112A_s155 292.228665 39.352989 230818A_s286 285.887969 40.896983 \
   191031D_s116 283.289801 47.644400 090422_s267 294.749571 40.384192 220518A_s165 55.343019 -47.583551   # latent-image test (first = known latent)
sh code/grb/gate.sh $PY code/grb/13_gbm_overlap.py         # GBM probability imaged after the trigger, rotated controls
sh code/grb/gate.sh $PY code/grb/14_gbm_xmatch.py          # GBM x Roman transients (rules A2-A4)
sh code/grb/gate.sh $PY code/grb/14b_xmatch_controls.py    # 35 rotations + 200 time permutations (amendment A4a)
sh code/grb/gate.sh $PY code/grb/15_orphan.py              # power-law test of fading transients (rule A5)
$PY skydex/grb/make_entries.py                             # the two Skydex drafts
