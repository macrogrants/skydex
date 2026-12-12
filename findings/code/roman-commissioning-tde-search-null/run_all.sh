#!/bin/bash
# Nuclear-transient (tidal disruption event) search in the Roman commissioning fields with repeat visits: every command, in order.
# Run from the project root.  One single-threaded process at a time as written; the stamp step (02) can be split into parts and was run with
# up to 10 processes under a load gate (run_stamps_queue.sh).  Everything reads the public bucket anonymously.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY="nice -n 19 ionice -c3 .venv/bin/python"; RULES=work/tde/RULES_tde_2026-12-12.json; FIELDS="cosmos1049 c1020 hltds1062 pfac1084"
mkdir -p work/tde/logs
$PY code/tde/00_programs.py                                   # program titles and investigators from file metadata
# --- pilot: the three leads handed over by the transient search (not part of the blind search)
$PY code/tde/p01_leads.py; $PY code/tde/p02_rubin_leads.py; $PY code/tde/p03_pilot_summary.py
$PY code/tde/x01_external.py work/tde/pilot/leads.csv work/tde/pilot/ext; $PY code/tde/x02_brokers.py work/tde/pilot/leads.csv work/tde/pilot/brokers_leads.csv 3
for f in $FIELDS; do
  $PY code/tde/01_sample.py $f                                # sample from the L4 per-exposure catalogues (objects seen on >= 2 dates)
  $PY code/tde/02_stamps.py $f 0 1                            # 27 x 27 pixel stamps of every sample object on every exposure (HTTP range requests)
  $PY code/tde/x03_fieldcats.py $f                            # field-wide X-ray, radio, Milliquas and WISE-colour tables
  code/tde/run_field_analysis.sh $f                           # 01b_gaia (star mask), 03_measure, then run_field_redo.sh:
                                                              #   04_diff (zero points, noise model, date pairs, controls), 06_inject, 03_measure --tag inj,
                                                              #   04_diff --tag inj --model base, 05_select (real and injected), 06b_efficiency, 08_known, 05b_after_select
  $PY code/tde/04b_psfcheck.py $f                             # concentration and relative flux of bright compact sources by date
  code/tde/run_field_cands.sh $f                              # 07_cand (geometry, cutouts), 11_nuclear, 10_lightcurve, x02_brokers, x01_external, 12_classify
  $PY code/tde/17_local.py $f                                 # do the neighbours on the sky share the change?
  $PY code/tde/12_classify.py $f                              # again, now with local_check.csv and notes.csv
  $PY code/tde/15_summaries.py $f                             # positional accuracy and AGN recovery tables
done
# --- follow-up of the closest objects
$PY code/tde/13_hostresidual.py c1020 6690 0 1; $PY code/tde/13_hostresidual.py c1020 19916 0 1
$PY code/tde/x04_legacy.py work/tde/c1020/cand_positions.csv work/tde/c1020/ext/legacy_dr10.csv
$PY code/tde/x04_legacy.py work/tde/c1020/ext/frame_check_gal_positions.csv work/tde/c1020/ext/frame_check_gal_legacy_dr10.csv 1.0   # positions and summary: see tables_c1020.txt
$PY code/tde/x04_legacy.py work/tde/hltds1062/ext/legacy_positions.csv work/tde/hltds1062/ext/legacy_dr10.csv
$PY code/tde/x04_legacy.py work/tde/hltds1062/ext/legacy_positions_b.csv work/tde/hltds1062/ext/legacy_dr10_box0p5.csv 0.5
$PY code/tde/x05_rubin_summary.py work/tde/cosmos1049/ext/rubin_lc/cosmos1049_23349_171312768036110459.json work/tde/cosmos1049/ext/rubin_nightly_23349.csv
$PY code/tde/x05_rubin_summary.py work/tde/hltds1062/ext/rubin_lc/hltds1062_106265_171141218160345167.json work/tde/hltds1062/ext/rubin_nightly_106265.csv
# --- pfac1084: the two filters share no pair of dates; candidate steps without the full catalogue pass first, then catalogues, approximate colour
#     (run_field_cands_internal.sh pfac1084 replaces run_field_cands.sh above for this field; x01_external.py was run in four parts and merged)
$PY code/tde/19_pfac_colour.py; $PY code/tde/12_classify.py pfac1084
$PY code/tde/x04_legacy.py work/tde/pfac1084/ext/legacy_positions.csv work/tde/pfac1084/ext/legacy_dr10.csv 0.7
$PY code/tde/14_luminosity.py                                 # needs work/tde/host_redshifts.csv (values copied from the saved catalogue answers)
# --- expected number, summary, draft
$PY code/tde/09_expected.py $FIELDS
$PY code/tde/18_fieldsummary.py $FIELDS
$PY code/tde/21_leads.py work/transients2/summary/candidates_all.csv      # leads of the general transient search, under the rules of this search
$PY code/skydex/build_index.py; $PY code/tde/x06_skydex.py $FIELDS          # Skydex duplicate check (index builder is the project's shared tool)
$PY code/tde/16_assets.py skydex/tde/roman-commissioning-tde-search-null/assets c1020:6690:0:1 hltds1062:9197:0:1 cosmos1049:23349:1:2 pfac1084:9166:5:11 pfac1084:9166:3:10
$PY code/tde/20_make_entry.py $FIELDS
