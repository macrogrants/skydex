#!/bin/bash
# M13 (Roman program 1055) time-series search: commands in the order they were run.
# Run from the project root.  Shared machine: everything niced, single-threaded numerics, <= 8 processes.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PY=".venv/bin/python"; N="nice -n 19 ionice -c3"

# 1. light-curve matrices from the per-exposure L4 catalogues (range requests; ~11 GB in work/m13/lc)
$N $PY code/m13/01_build_lc.py --nproc 7
$N $PY code/m13/01b_quicklook.py wfi14 1          # precision of each flux type versus magnitude (one set)

# 2. external lists: known variables (Clement, VSX via VizieR mirror, Gaia DR3, SIMBAD, ATNF), further
#    published variable / X-ray tables, and colours from the program's coadd catalogues
$N $PY code/m13/02_known_variables.py
$N $PY code/m13/02c_extra_catalogues.py
$N $PY code/m13/02b_coadd_colors.py

# 3. search every detector x date: detrending, triggers (real + inverted + scrambled + flare + reversed),
#    periodograms, and injections of PSPL events, flares, sinusoids and eclipses.
#    Cluster-centred detectors with the default 12000/6000/6000/6000 injections, the others with fewer
#    (run time); 05b_efficiency.py weights every injection by searched stars / injections of its set.
$N $PY code/m13/03_run_all.py --par 2 --nproc 3 --dets wfi02,wfi14,wfi01
$N $PY code/m13/03_run_all.py --par 2 --nproc 3 --extra "--ninj 3000 --nflare 2000 --nsin 3000 --necl 2000"

# 4. star table (cross-date identification, Gaia proper motions, colours, known-variable matches)
$N $PY code/m13/05_startable.py
$N $PY code/m13/08_datamap.py

# 5. tune on controls and injections only, then FREEZE code/m13/cuts.json (dated), then unblind
$N $PY code/m13/04b_tune.py
$N $PY code/m13/04_select.py --tune
#    ---- cuts.json frozen here (see its "status" field) ----
$N $PY code/m13/04_select.py
$N $PY code/m13/06_variables.py
$N $PY code/m13/06b_onedate.py
$N $PY code/m13/05b_efficiency.py

# 6. pixel-level vetting of survivors, measurements, cross-matches, figures
#    (as run on 2026-12-11; survivors_E_real.csv was empty, so the event vetting was run on the flare survivor and on
#     the strongest pre-triggers that failed cuts; the vetlist_*.csv files are subsets of evaluated_{flr,real,inv}.parquet,
#     the rows are listed in the report and in work/m13/results/vetlist_*.csv)
$N $PY code/m13/07_vet.py --list work/m13/results/vetlist_flare.csv --label flare --kind flare --threads 5
$N $PY code/m13/07_vet.py --list work/m13/results/vetlist_event.csv --label event --threads 5
$N $PY code/m13/10_candidates.py
$N $PY code/m13/11_crossmatch.py --list work/m13/results/candidates_positions.csv --out work/m13/results/xmatch_periodic
$N $PY code/m13/11_crossmatch.py --list work/m13/results/events_positions.csv --out work/m13/results/xmatch_events
$N $PY code/m13/14_known_limits.py
$N $PY code/m13/09_vet_periodic.py --list work/m13/results/periodic_for_pixel_vet.csv --label final --step 3
$N $PY code/m13/07_vet.py --list work/m13/results/vetlist_dips.csv --label dips --sign -1 --threads 5
$N $PY code/m13/07b_onedate_vet.py
$N $PY code/m13/12_final_tables.py
$N $PY code/m13/13_figures.py

# 7. as run on 2026-12-11/12, after the steps above:
#    - ten stars failed in 09_vet_periodic.py (saturated pixels in the aperture); the script was made robust and re-run on them:
#      $N $PY code/m13/09_vet_periodic.py --list work/m13/results/periodic_for_pixel_vet_retry.csv --label final2 --step 3
#    - the last dip star was vetted by a second worker (label dipsb; list vetlist_dips_b.csv); summaries merged into
#      work/m13/vet/vet_summary_dips_all.csv
#    - 07b_onedate_vet.py was stopped after 15 of 85 sources (no usable fluxes; see cuts.json history)
#    - Transient Name Server check through the Fink mirror: code/skydex/tns_mirror.py csv <positions> ra dec name 5
#      (output work/m13/results/tns_mirror_check.txt)
#    - Skydex: code/skydex/build_index.py; code/skydex/match.py --csv <positions> 5  (work/m13/results/skydex_match_*.txt)
#    - final tables were completed by short inline steps recorded in the report (Skydex column, period notes,
#      bycatch_dips_final.csv, gaia_dr3_shortperiod_check.csv, var_SL_isolated.csv)

# 8. added 2026-12-12 for the Skydex drafts (skydex/m13var, skydex/m13null)
$N $PY code/m13/12b_inline_tables.py                 # the inline table steps of step 7, collected (reproduces the tables byte for byte)
$N $PY code/m13/02d_retry_catalogues.py              # second attempt at the tables not served; VSX live and SIMBAD controls
$N $PY code/m13/11b_vsx_live.py work/m13/results/candidates_final.csv work/m13/results/bycatch_dips_final.csv
$N $PY code/m13/15_entry_tables.py                   # counting rules and tiers -> skydex/m13var/objects.csv
$N $PY code/m13/16_entry_assets.py lc                # light-curve tables, fold figures, plot series
$N $PY code/m13/16_entry_assets.py cutouts           # 4 x 48 small cutouts from the public bucket, WebP images
$N $PY code/m13/17_v55.py                            # Roman-only period of V55
$N $PY code/m13/18_lens_scale.py                     # lens masses and optical depths for the null result
$N $PY code/m13/20_null_assets.py                    # plot series, near-miss table, leftover lists
#    near-miss positions: 11_crossmatch.py --list work/m13/results/nearmiss_positions.csv --out work/m13/results/xmatch_nearmiss
#    Skydex: code/skydex/build_index.py; code/skydex/match.py --csv work/m13/results/entry_positions.csv ra dec name 3
$PY skydex/m13var/make_entry.py; $PY skydex/m13null/make_entry.py
$PY code/m13/19_entry_bundle.py var; $PY code/m13/19_entry_bundle.py null
#    staging (does not commit): sh skydex/stage_m13var.sh <skydex checkout>; sh skydex/stage_m13null.sh <skydex checkout>
