#!/bin/sh
# Commands of the near-infrared large-amplitude variable search, in the order they were run.
# Every analysis step goes through gated.sh (starts only while the 1-minute load is below 27, nice 19, idle I/O class).
# FIELD is one of: orion carina p1019 p1053 ; SURVEYS per field: orion "tmass vision gcs vhs", carina "tmass vcns",
# p1019 "tmass virac2", p1053 "tmass gps".
cd "$(dirname "$0")/../.."   # the project root
PY=.venv/bin/python; G="sh code/irvar/gated.sh"
$PY code/irvar/00_selftest.py                                   # separation units
for FIELD in orion carina p1019 p1053; do
  $G work/irvar/logs/fetch_l4_$FIELD.log code/irvar/01_fetch_l4.py $FIELD 10        # Roman L4 per-exposure catalogues (compact copy)
  $G work/irvar/logs/fetch_arch_$FIELD.log code/irvar/02_fetch_arch.py $FIELD      # archival catalogues (VizieR, CfA then IDIA mirror)
  $G work/irvar/logs/known_$FIELD.log code/irvar/04_known.py $FIELD                # SIMBAD box and published lists
  $G work/irvar/logs/master_$FIELD.log code/irvar/03_master.py $FIELD              # master source list, WCS fits
done
$G work/irvar/logs/satcheck.log code/irvar/05a_saturation_check.py                 # aggregate check of the SATURATED bit (amendment 2)
# calibration (blind), real selection, 8 displaced controls, 2 injection runs per survey:
$PY code/irvar/run_suite.py orion vision tmass,gcs,vhs 3
$PY code/irvar/run_suite.py orion tmass vision,gcs,vhs 3
$PY code/irvar/run_suite.py orion gcs tmass,vision,vhs 3
$PY code/irvar/run_suite.py orion vhs tmass,vision,gcs 2
$G work/irvar/logs/ava.log code/irvar/07_arch_vs_arch.py orion tmass vision        # archive-against-archive control
$G work/irvar/logs/cand_orion.log code/irvar/08_candidates.py orion tmass,vision,gcs,vhs   # section-7 vetoes, real and controls
$G work/irvar/logs/positive_orion.log code/irvar/11_positive.py orion tmass,vision  # known large-amplitude variables
$G work/irvar/logs/triage_orion_B.log code/irvar/09_triage.py orion B              # Roman pixel triage of disappearances
$G work/irvar/logs/triage_orion_C.log code/irvar/09_triage.py orion C              # archival image triage of appearances
$PY code/irvar/12_epochs.py orion tmass,vision,gcs,vhs                             # multi-epoch consensus (amendment 7)
$PY code/irvar/15_dcheck.py orion                                                  # split-source check of channel D
$PY code/irvar/13a_latent_control.py orion 11 250                                  # latent-image positive control
$G work/irvar/logs/latent_orion_AD.log code/irvar/13_latent.py orion work/irvar/tmp/latent_AD.csv AD
$G work/irvar/logs/sheet1.log code/irvar/10_sheet.py orion work/irvar/tmp/sheet1.csv   # inspection sheets
$PY code/irvar/18_cclass.py orion tmass,vision,gcs,vhs                             # channel C by catalogue (amendment 8)
$PY code/irvar/17_summary.py orion tmass,vision,gcs,vhs                            # summary JSON and final candidate table
$PY code/irvar/14_novelty.py work/irvar/tmp/novelty1.csv work/irvar/cand/orion_novelty.csv 5   # literature checks with controls
$PY code/irvar/16_fieldtable.py orion carina                                       # field table
$PY skydex/irvar/orion-j05345802-deep-dimming/make_tables.py                       # tables of the draft entry
$PY code/irvar/20_cutouts.py orion 83.741760 -5.633009 skydex/irvar/orion-j05345802-deep-dimming 40 tmass:J,vhs:J,vhs:K f106,f213
$PY skydex/irvar/orion-j05345802-deep-dimming/make_entry.py                        # assemble the draft entry
# per-object tools: lookup.py <field> <ra> <dec> [radius]; wise.py (NEOWISE light curve); 14_novelty.py <csv> <out.csv>
