#!/bin/sh
# Ultracool-dwarf search in the Roman commissioning release: the commands in the order they were run.
# Run from the project root. PY is the project's interpreter; every analysis step is one single-threaded process started
# through code/ucd/gate.sh, which waits until the 1-minute load is below 27 and fewer than 6 workers of this search run, then runs it
# at nice 19 (limits in force from 2026-12-12 04:45 UTC; before that below 28 and 10 workers, and before 03:45 UTC a gate at 50). under nice/ionice.
# Inputs not rebuilt here: the per-exposure L4 catalogues merged per exposure by the other searches of this project
# (work/<search>/cat/<program>/<exposure>_<filter>.parquet with footprints.csv) and the Euclid Q1 MER catalogue box and tile
# dates of the proper-motion search (work/pm/ext/euclid_q1_edfs1062.parquet, euclid_q1_edfs1062_tiles.csv).
set -e
PY=.venv/bin/python; G="sh code/ucd/gate.sh"; L=work/ucd/logs; mkdir -p $L

# 1. filter curves and templates (network), synthetic colours
$PY code/ucd/01_fetch_filters.py                 # Roman effective areas (GitHub), other filters (SVO)
$PY code/ucd/02_fetch_templates.py spex          # SpeX Prism Library spectra (SPLAT, GitHub)
$PY code/ucd/02_fetch_templates.py qso           # Selsing et al. quasar composite
$PY code/ucd/02_fetch_templates.py eazy          # EAZY FSPS galaxy templates
$PY code/ucd/02b_fetch_models_svo.py             # ATMO 2020 and BT-Settl CIFIST spectra (SVO theory server)
$G $L/03_synth.log $PY code/ucd/03_synth.py      # template magnitudes, colours by type, check against Sanghi et al. 2024

# 2. fields, master catalogues, known objects
$PY code/ucd/09_pointings.py 1020 s1020          # (and 1089 n1089, 1084 p1084, 1012 nep1012, 1015 nep1015): pointing lists
sh code/ucd/10_batch.sh s1020_p00 s1020_p01 s1020_p02 s1020_p03 s1020_p04 s1020_p05 s1020_p06 s1020_p07 s1020_p08 s1020_p09 \
   s1020_p10 s1020_p11 s1020_p12 s1020_p13 s1020_p14 s1020_p15 s1020_p16 s1020_p17 s1020_p18 n1089_p00 nep_p00 nep_p01
EXTRA="--max-per-filter 80" sh code/ucd/10_batch.sh p1084_p00
$G $L/10_master_edfs1062.log $PY code/ucd/10_master.py edfs1062
$PY code/ucd/05_known.py                         # SIMBAD, VizieR lists, UltracoolSheet per field (network)
$PY code/ucd/05b_simbad_footprint.py                # SIMBAD T/Y dwarfs per field, narrow query (added 2026-12-12; network)

# 3. rules (work/ucd/RULES_preregistered_2026-12-11.txt, RULES.json) were written here, before stage A was run

# 4. stage A (catalogue), known-object control
sh code/ucd/11_batch.sh edfs1062 s1020_p00 s1020_p01 s1020_p02 s1020_p03 s1020_p04 s1020_p05 s1020_p06 s1020_p07 s1020_p08 s1020_p09 \
   s1020_p10 s1020_p11 s1020_p12 s1020_p13 s1020_p14 s1020_p15 s1020_p16 s1020_p17 s1020_p18 n1089_p00 nep_p00 nep_p01 p1084_p00
$G $L/23_known.log $PY code/ucd/23_known_recovery.py

# 5. stage B (pixels): forced photometry, assessment with visual-check pages, completeness, latent-image test
#    (program 1062 first; then the other fields in the order of 20_chain.sh. The chain was stopped by hand after
#    s1020_p12 on 2026-12-12 05:01 UTC: amendment 5 in the rules file; s1020_p13 to p18 and n1089_p00 have no pixel stage,
#    and none was planned for the program-1084 field: amendment 4)
sh code/ucd/20_fields.sh b1 edfs1062
sh code/ucd/21_field.sh edfs1062; sh code/ucd/22_fields.sh edfs1062
$G $L/25_contaminants.log $PY code/ucd/25_contaminant_control.py
nohup sh code/ucd/20_chain.sh > $L/20_chain.out 2>&1 &                    # s1020_p04, p06, p08, p00-p03, p05, p07, nep_p00, nep_p01, p09-p12 (stopped there)
sh code/ucd/21_follow.sh s1020_p00 s1020_p01 s1020_p02 s1020_p03 s1020_p04 s1020_p05 s1020_p06 s1020_p07 s1020_p08 nep_p00 nep_p01 \
   s1020_p09 s1020_p10 s1020_p11 s1020_p12                                # assessment, montage pages, completeness
# every montage page work/ucd/<field>/montage_b1_NN.png was looked at; verdicts and notes are in work/ucd/visual_b1.csv
# completeness of s1020_p10 and nep_p00 was run again after the pooled detection curve was added (note in the rules file)
# rule B8 (amendment 6): what was on the same detector pixels in the preceding exposures (L4 catalogues from the bucket, Gaia DR3)
$G $L/37_latent_a.log $PY code/ucd/37_latent.py b1 edfs1062
$G $L/37_latent_b.log $PY code/ucd/37_latent.py b1 s1020_p00 s1020_p01 s1020_p02 s1020_p03 s1020_p04 s1020_p05 s1020_p06 s1020_p07 s1020_p08 \
   s1020_p09 s1020_p10 s1020_p11 nep_p00 nep_p01
$G $L/37_latent_c.log $PY code/ucd/37_latent.py b1 s1020_p12

# 6. second evidence and characterisation
$G $L/30_pm.log $PY code/ucd/30_pm_euclid.py work/ucd/edfs1062/stageA_candidates.csv work/ucd/pm/pm_b1 --null 3000
$PY code/ucd/33_euclid_scale.py; $PY code/ucd/34_euclid_coverage.py; $PY code/ucd/09b_program_info.py
$PY code/ucd/31_characterise.py b1 positions                             # work/ucd/final/positions_b1.csv (one row per object)
$PY code/skydex/build_index.py --no-pull                                 # the Skydex position index (shared script of this project)
# catalogue checks, run in three batches as the fields finished (positions_b1_batch1.csv: 112 objects in four parallel
# parts; batch2: 33 objects; batch3: 1 object; never more than 4 requests at a time per host); VizieR rows of batch 1
# whose control failed were repeated one request at a time; the two local checks were repeated for all objects at the end
for k in 0 1 2 3; do $PY code/ucd/32_novelty.py work/ucd/final/positions_b1_batch1.csv work/ucd/final/nov1 $k 4 & done; wait
$PY code/ucd/32_novelty.py --merge work/ucd/final/nov1 work/ucd/final/nov1_part0 work/ucd/final/nov1_part1 work/ucd/final/nov1_part2 work/ucd/final/nov1_part3
$PY code/ucd/32b_novelty_recheck.py work/ucd/final/nov1 work/ucd/final/positions_b1_batch1.csv
$PY code/ucd/32_novelty.py work/ucd/final/positions_b1_batch2.csv work/ucd/final/nov2
$PY code/ucd/32_novelty.py work/ucd/final/positions_b1_batch3.csv work/ucd/final/nov3
$PY code/ucd/32_novelty.py --merge work/ucd/final/novelty_b1 work/ucd/final/nov1 work/ucd/final/nov2 work/ucd/final/nov3
$PY code/skydex/build_index.py --no-pull
$PY code/ucd/32c_skydex_recheck.py work/ucd/final/novelty_b1 work/ucd/final/positions_b1_batch1.csv work/ucd/final/positions_b1_batch2.csv work/ucd/final/positions_b1_batch3.csv

# 7. final tables and draft entry (skydex/ucd/roman-wfi-t-dwarf-candidates/): the steps of 90_final_build.sh are
#    31_characterise.py b1 final (applies B8; types, distances, Euclid joint fit), 35_catwise_motion.py b1,
#    38_exposure_consistency.py b1, 41_overlap.py, 60_products.py b1, 40_expected.py, 60_products.py b1 again,
#    36_external_list.py (lists handed over by the high-redshift dropout search), then entry_numbers.py,
#    make_assets.py 10 (uses 50_panels.py and 51_sheets.py), entry_numbers.py, make_entry.py
sh code/ucd/90_final_build.sh 10
# staging dry run into a scratch copy of the Skydex checkout, then the validator there:
# sh skydex/stage_ucd.sh roman-wfi-t-dwarf-candidates roman-wfi-t-dwarf-candidates <scratch copy>
# (cd <scratch copy> && <project>/.venv/bin/python scripts/check_finding.py --offline findings/roman-wfi-t-dwarf-candidates.md)
