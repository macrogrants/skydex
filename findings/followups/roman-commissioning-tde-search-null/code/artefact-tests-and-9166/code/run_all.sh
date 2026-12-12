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

# ================= 2026-12-12, after publication: follow-up (artefact tests, object 9166, added fields) and the variable-nucleus list =========
# Every launcher below starts a process only after gate (gate_lib.sh: 1-minute load below the value in work/tde/gate.txt, my worker count below its cap).
# --- detector-artefact tests of every object above threshold (rules and dated changes: NOTES_pixtest_2026-12-12.txt)
#     recheck_oids.csv of each field = objects of classification.csv, the leads, and (later) the variable-nucleus objects
for f in cosmos1049 hltds1062 pfac1084; do
  $PY code/tde/02_stamps.py $f 0 1 --oids work/tde/$f/recheck_oids.csv --tag chk    # stamps of those objects only
  $PY code/tde/23_pixtest.py $f                                # detector positions per date, per-position fluxes, brightest-pixel shares, footprint
  $PY code/tde/25_latent.py $f                                 # latent images of saturated stars: same pixel one and two exposures earlier
done
code/tde/run_c1020_recheck.sh                                  # the same for c1020 after fetching its catalogues again (00b_fetch_cat.py 1020 2 --filters f062,f129)
$PY code/tde/23b_starshares.py nep1042; $PY code/tde/23b_starshares.py gap1089   # how concentrated real stars are (limit of the pixel test), from full stamp sets
# --- object 9166 of pfac1084 in five filters (tables of the general transient search, read only)
$PY code/tde/24_9166_sed.py work/transients2/p1084_x/B_by_date.csv work/transients2/p1084_x/B_exposures.csv
# --- repeat-visit fields added: catalogues, sample, stamps (in parts, queued), then the same chain as the published fields
$PY code/tde/27_not_searched.py                                # census of the seven repeat-visit fields and why each was or was not searched
#   $PY code/tde/00b_fetch_cat.py 1089 3; $PY code/tde/01_sample.py gap1089; code/tde/run_stamps_queue2.sh 1 "run_stamps_queue.sh gap1089" "gap1089 0 4" ... ; code/tde/run_new_field.sh gap1089
#   the same for nep1042 (programs 1042, 1096, 1012, 1015, 1033, 1034; six stamp parts)
#   run_new_field.sh = x03_fieldcats, run_field_analysis.sh, run_field_cands_internal.sh, x01_external (4 parts), 12_classify, 30_var_select, 23_pixtest --stamps stamps
# --- variable galaxy nuclei (rules: RULES_variable_nuclei_2026-12-12.txt)
for f in cosmos1049 pfac1084; do $PY code/tde/30_var_select.py $f; done           # nep1042: inside run_new_field.sh
#   x01_external.py on the positions not yet checked -> work/tde/<field>/ext/var/
code/tde/run_var_pix.sh                                        # stamps, pixel test and latent test of the listed objects that were not above the transient threshold
$PY code/tde/31_var_list.py cosmos1049 pfac1084 nep1042
$PY code/tde/x02_brokers.py work/tde/summary/variable_nuclei_positions.csv work/tde/summary/variable_nuclei_brokers.csv 3
$PY code/skydex/build_index.py; $PY code/skydex/match.py --csv work/tde/summary/variable_nuclei_positions.csv --id-col id --radius 30 --out work/tde/summary/variable_nuclei_skydex.csv
$PY code/tde/32_var_entry.py cosmos1049 pfac1084 nep1042
# --- totals with the added fields, follow-up and correction drafts (the published tables are kept in work/tde/published_v1/)
$PY code/tde/09_expected.py $FIELDS gap1089 nep1042
$PY code/tde/18_fieldsummary.py $FIELDS gap1089 nep1042
$PY code/tde/28_pixfig.py skydex/tde/followup-artefact-tests/pixel_frames.webp "pfac1084:9166:f087:5:11:pfac1084_9166|F087" "pfac1084:9166:f129:3:10:pfac1084_9166|F129" "hltds1062:9197:f062:0:1:hltds1062_9197|F062" "hltds1062:81109:f062:0:1:hltds1062_81109|(D1062_003) F062" "hltds1062:23427:f129:0:1:hltds1062_23427|(D1062_004) F129" "hltds1062:37065:f062:0:1:hltds1062_37065|F062, one pixel" "pfac1084:104260:f129:8:10:pfac1084_104260|F129, one pixel"
$PY code/tde/26_make_followup.py artefact-tests-and-9166 gap1089 nep1042
# staging (dry run in a scratch copy of the repository, then the offline validator there):
#   sh skydex/tde/stage_tde_followup.sh <checkout> artefact-tests-and-9166; sh skydex/tde/stage_tde_followup.sh <checkout> correction-single-pixel-artefacts; sh skydex/tde/stage_var_nuclei.sh <checkout>
# --- 2026-12-12, after the resume (second agent)
code/tde/run_nep_resume.sh nep1042                             # nep1042 from 06_inject on (06_inject.py now skips stamp archives without objects)
$PY code/tde/25_latent.py gap1089
$PY code/tde/35_control_reason.py nep1042                      # nep1042: the frozen rules fail their controls -> NOT_SEARCHED_REASON.txt
$PY code/tde/27_not_searched.py                                # reads work/tde/<field>/NOT_SEARCHED_REASON.txt where present (std1009: not attempted)
$PY code/tde/09_expected.py $FIELDS gap1089; $PY code/tde/18_fieldsummary.py $FIELDS gap1089
$PY code/tde/33_9166_spikes.py; $PY code/tde/34_9166_withinroll.py   # 9166: spike-light bound; same-roll changes (tables of the general transient search, read only)
TDE_FOLLOWUP_OUT=skydex/tde/followup-v2/ $PY code/tde/26_make_followup.py artefact-tests-and-9166 gap1089
$PY code/tde/31_var_list.py cosmos1049 pfac1084; $PY code/tde/32_var_entry.py cosmos1049 pfac1084   # nep1042 excluded: controls fail
#   staging: TDE_FOLLOWUP_DIR=skydex/tde/followup-v2 sh skydex/tde/stage_tde_followup2.sh <checkout> artefact-tests-and-9166; sh skydex/tde/stage_var_nuclei.sh <checkout>
