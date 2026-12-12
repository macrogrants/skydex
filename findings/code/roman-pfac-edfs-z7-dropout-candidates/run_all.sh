#!/bin/sh
# Roman dropout search (z >= 6.5 candidates brighter than 25.5 AB): commands in the order they were run.
# Run from the project root.  Every python step sets the four thread variables to 1 itself; start each one under
#   nice -n 19 ionice -c3   and only while the 1-minute load is below the machine gate (code/highz/when_free.sh does both; the gate was 50 until 2026-12-12 03:45 UTC and 28 after).
# Network: anonymous read-only requests (Roman public bucket, SVO, GitHub raw files, ar5iv, NED, SIMBAD, VizieR, IRSA), generic client name,
# at most 10 concurrent requests to the Roman bucket and 4 to any other host.
PY=.venv/bin/python
W=code/highz/when_free.sh

# 1. expected colours: filter curves, templates, IGM, extinction, luminosity functions (all fetched; manifest in work/highz/ext/manifest.csv)
$W $PY code/highz/02_fetch_ext.py
$W $PY code/highz/03_colours.py                 # work/highz/colours/summary.txt
$W $PY code/highz/lflib.py                      # prints the parsed luminosity-function parameters
$W $PY code/highz/11_expected.py                # surface densities above magnitude limits

# 2. catalogues of the per-visit coadds (L4) and master lists
for p in 1084 1088 1062 1020 1049; do $W $PY code/highz/01_fetch_l3cat.py $p 8; done
$W $PY code/highz/02b_ee.py                     # encircled-energy fractions from the catalogue metadata
$W $PY code/highz/01b_merge_1088.py             # program 1088 F106 visits into the 1084 field
for p in 1084 1062 1020 1049; do $W $PY code/highz/04_master.py $p; done
for p in 1084 1062 1020; do $W $PY code/highz/14_area.py $p; done

# 3. rules were written to work/highz/RULES_2026-12-12.md (with amendments) before any candidate was looked at
# 4. stage A (catalogue preselection) with the reversed and scrambled controls
for p in 1062 1084 1020; do $W $PY code/highz/05_preselect.py $p; done

# 5. known objects (NED, SIMBAD with controls; Bowler et al. 2014 from VizieR)
$PY code/highz/07_known.py
$PY code/highz/07b_known_list.py

# 6. pixel photometry, selection, vetting: see run_fields.sh (written as the runs were made)
sh code/highz/run_fields.sh

# 7. vetting of the sources that pass the pixel rules, photo-z, controls, completeness, expected numbers, novelty, final tables, draft entry
#    (exact calls in the second half of run_fields.sh)
