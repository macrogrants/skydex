#!/bin/sh
# muse_barfrac pipeline (RULES.md frozen 2026-12-12). Every compute step gated: 1-min load <27 before launch, nothing at >=32 (run_chain.sh implements the gate, cap 1 computing worker).
# nice -n 19 ionice -c3 and single-threaded env in run_chain.sh and at top of every script.
set -e
cd the project root
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=.venv/bin/python
# 1. parent sample + detectability ranking (top30/field + 10 controls/field) from cached mergers parents (read-only)
$PY code/muse_barfrac/01_build.py
# 2-5. gated chain: stamps+sheets, frozen moment classifier, blind injections (gen then separate scorer)
sh code/muse_barfrac/run_chain.sh
# 6. injection v2 (gen+score, gated in chain text above) and visual classes for all sheets
$PY code/muse_barfrac/04b_inject_gen2.py
$PY code/muse_barfrac/05b_inject_score2.py
$PY code/muse_barfrac/09_visual.py
# 6b. visual veto of bar_clear/bar_weak/artefact sheets -> work/muse_barfrac/visual_veto.csv (manual, after viewing sheets)
# 7. apply veto, fractions vs mag/colour/ellipticity, figures, clear/check lists
$PY code/muse_barfrac/06_summary.py
# 8. SIMBAD (NGC 1300 control) + Skydex cones on bar_clear cases
$PY code/muse_barfrac/07_checks.py work/muse_barfrac/clear.csv 10
# 9. draft census/limits entry + cutouts + tables bundle under skydex/muse_barfrac/
$PY code/muse_barfrac/08_make_entry.py
# 10. stage into scratch checkout + planted-file test + offline validator (record exits)
sh skydex/muse_barfrac/stage_muse_barfrac.sh "SCRATCH_CHECKOUT" plant
sh skydex/muse_barfrac/stage_muse_barfrac.sh "SCRATCH_CHECKOUT"
