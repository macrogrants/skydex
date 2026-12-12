#!/bin/sh
# Roman LMC time series (program 1018): search for short symmetric brightenings.  Command sequence as run on 2026-12-12 (UTC).
# Run from the project root.  Every numeric job: nice -n 19 ionice -c3, single-threaded libraries.  Shared machine: analysis workers
# are started one at a time by gated_queue.py, each only while the 1-minute load is below 28 (nothing above 33).
#
# INPUT NOT REBUILT HERE: the light-curve matrices work/lmc/lc/ (38 GB; per-exposure catalogue fluxes of both dates, 18 detectors)
# were built by the first LMC short-event search of this project (its scripts 01_build_lc.py and common.py are attached to the
# Skydex entry roman-j052226-692032-hour-long-brightening).  They are read here and never written.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
N="nice -n 19 ionice -c3"; PY=".venv/bin/python -W ignore"

# 1. pilot on one detector, CONTROLS AND INJECTIONS ONLY (--noreal: the real sample is neither evaluated nor written), for the two
#    detrending options on date B; the cuts are those frozen for M13 (cuts.json), unchanged
for dec in fourier,fourier fourier,dmed; do d=${dec#*,}; mkdir -p work/lmcshort/pilot/$d
  for k in 0 1; do [ $d = dmed ] && [ $k = 0 ] && continue
    LMCSHORT_DECOR=$dec $N $PY code/lmcshort/03_search.py --det wfi01 --date $k --ninj 6000 --nflare 0 --noreal --outdir work/lmcshort/pilot/$d; done
  LMCSHORT_SEARCH=work/lmcshort/pilot/$d $PY code/lmcshort/04_select.py --tune
done
#    -> detrending fixed, vetting rules written, cuts.json frozen (frozen_utc) and copied to work/lmcshort/results/cuts_frozen_<UTC>.json

# 2. the search: 36 sets, each with inverted and time-scrambled controls and point-lens + flare injections (12,000 + 2,000 in the
#    first eight sets, 4,000 + 500 in the other 28: see the history in cuts.json)
mkdir -p work/lmcshort/search_logs work/lmcshort/queues
for k in 1 0; do for i in 01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16 17 18; do
  echo "$PY code/lmcshort/03_search.py --det wfi$i --date $k --ninj 4000 --nflare 500 > work/lmcshort/search_logs/wfi${i}_d$k.log 2>&1"; done; done > work/lmcshort/queues/search.txt
.venv/bin/python code/lmcshort/gated_queue.py work/lmcshort/queues/search.txt --par 6 --log work/lmcshort/queues/search.log

# 3. frozen cuts, cut flow, asymmetric list, efficiency and star-hours
$N $PY code/lmcshort/04_select.py
$N $PY code/lmcshort/05_efficiency.py

# 4. image-level injections on strips of detector rows (wfi08 and wfi11, both dates)
for sd in "wfi08 1" "wfi11 1" "wfi08 0" "wfi11 0"; do set -- $sd
  $N .venv/bin/python code/lmcshort/strip.py --det $1 --date $2 --row0 1900 --threads 6
  $N sh code/lmcshort/run_imginj.sh lmcshort $1 $2 1900 3000
done
$N $PY code/lmcshort/06_imgeff.py select --dir work/lmcshort/imginj/search
for sd in "wfi08 1" "wfi11 1" "wfi08 0" "wfi11 0"; do set -- $sd
  $N $PY code/lmcshort/imginj.py vet --det $1 --date $2 --row0 1900 --evaluated work/lmcshort/imginj/search/${1}_d${2}_imgi_eval.parquet --search work/lmcshort/imginj/search
done
$N $PY code/lmcshort/06_imgeff.py summary --dir work/lmcshort/imginj/search

# 5. pixel-level vetting of the real survivors (the positive control is among them or is added) and of a sample of the inverted control
$N $PY code/lmcshort/10_candidates.py lists
$N $PY code/lmcshort/07_vet.py --list work/lmcshort/results/vetlist_E.csv --label E --threads 5
$N $PY code/lmcshort/07c_v6_check.py --label E --list work/lmcshort/results/vetlist_E.csv     # V6 amendment: catalogue-centroid re-test
$N $PY code/lmcshort/07b_halfshift_diag.py --list work/lmcshort/results/vetlist_E.csv --row 0   # diagnostic behind the amendment (positive control)
$N $PY code/lmcshort/07_vet.py --list work/lmcshort/results/vetlist_inv_sample.csv --label inv --sign -1 --threads 5

# 6. known-object checks, verdicts, expected events, entry
$N $PY code/lmcshort/08_crossmatch.py --list work/lmcshort/results/xmatch_input.csv --out work/lmcshort/results/xmatch
$N $PY code/lmcshort/08b_event_lists.py --list work/lmcshort/results/xmatch_input.csv
#    Transient Name Server through the Fink mirror: code/skydex/tns_mirror.py csv work/lmcshort/results/xmatch_input.csv ra dec name 5
#    Skydex: code/skydex/build_index.py; code/skydex/match.py --csv work/lmcshort/results/xmatch_input.csv ra dec name 5
$N $PY code/lmcshort/latent.py --list work/lmcshort/results/latent_input.csv --label E      # V10: latent images of saturated stars (uses the cutouts cached by 07_vet.py)
$N $PY code/lmcshort/10_candidates.py verdict
$N $PY code/lmcshort/09_lens_expect.py
$N $PY code/lmcshort/11_entry_assets.py
$PY skydex/lmcshort/make_entry.py
$PY code/lmcshort/12_entry_bundle.py
#    staging (does not commit): sh skydex/stage_lmcshort.sh <skydex checkout>
