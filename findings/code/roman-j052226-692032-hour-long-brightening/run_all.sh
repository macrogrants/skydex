#!/bin/bash
# Regenerates every number of the LMC short-event search (Roman program 1018, F146).
#   bash code/lmc/run_all.sh [first_step]        (default first_step = 1; steps are resumable / idempotent)
# Heavy steps are niced and limited to 10 processes.
# Cut definitions: code/lmc/cuts.json (pre-registered block frozen before unblinding; the "posthoc" and
# "posthoc_E" blocks were added afterwards and are labelled as such).
set -e
cd "$(dirname "$0")/../.."
PY=.venv/bin/python
N="nice -n 19 ionice -c3"
R=work/lmc/results
FROM=${1:-1}
mkdir -p work/lmc $R work/lmc/vet
step() { [ "$FROM" -le "$1" ]; }

# 1. light-curve matrices: per-exposure catalogues -> reference list per detector and date (range requests)
if step 1; then $N $PY code/lmc/01_build_lc.py --nproc 10 > work/lmc/01_build_lc.log 2>&1; fi
# 2. OGLE-IV OCVS tables for the field (known-variable test)
if step 2; then $N $PY code/lmc/02_ogle_catalog.py; fi
# 3. detrend, trigger, evaluate real / inverted / scrambled, PSPL and flare injections (36 sets)
if step 3; then $N $PY code/lmc/03_run_all.py --par 2 --nproc 4 > work/lmc/03_run_all.log 2>&1; fi
# 4. cut-flows (frozen, refined, E, EnoC11), real vs controls
if step 4; then $N $PY -W ignore code/lmc/04_select.py > $R/04_select.log 2>&1; fi
# 5. star counts, precision, injection efficiency, flare leakage
if step 5; then $N $PY -W ignore code/lmc/05_efficiency.py > $R/05_efficiency.log 2>&1; fi
# 6. blind variable flag vs OGLE, period recovery, published-variable recovery, by-catch tables
if step 6; then $N $PY -W ignore code/lmc/06_variables.py --nproc 8 > $R/06_variables.log 2>&1; fi
# 7. vetting incl. pixel-level photometry from cal images (range-request cutouts, cached as .npz):
#    candidates (union of refined, E and EnoC11 real survivors), positive controls of the pixel-level
#    method (known OGLE eclipses from the inverted sample, --sign -1), flare-like by-catch
if step 7; then
  $N $PY -W ignore code/lmc/07_make_lists.py > $R/07_make_lists.log 2>&1
  $N $PY -W ignore code/lmc/07_vet.py --list $R/vet_list_cand.csv --label cand --threads 8 > work/lmc/vet/vet_cand.log 2>&1
  $N $PY -W ignore code/lmc/07_vet.py --list $R/vet_list_dipcontrol.csv --label dipcontrol --sign -1 --threads 8 > work/lmc/vet/vet_dipcontrol.log 2>&1
  $N $PY -W ignore code/lmc/07_vet.py --list $R/vet_list_bycatch.csv --label bycatch --threads 8 > work/lmc/vet/vet_bycatch.log 2>&1
fi
# 8. novelty / known-object checks: Skydex index (findings published by others from the same Roman release),
#    then SIMBAD, Gaia, VizieR mirror, local OGLE tables, TNS attempt; query log and positive controls
if step 8; then
  $PY code/skydex/build_index.py > $R/skydex_build.log 2>&1 || true
  $PY code/skydex/match.py --program 1018 > $R/skydex_program1018.txt 2>&1 || true
  for f in xmatch_input bycatch_periodic bycatch_eclipses bycatch_flares; do
    idc=$([ $f = xmatch_input ] && echo name || echo sid)
    $PY code/skydex/match.py --csv $R/$f.csv --ra-col ra --dec-col dec --id-col $idc --radius 5 --out $R/skydex_matches_$f.csv > $R/skydex_matches_$f.txt 2>&1 || true
  done
  $PY code/lmc/08_crossmatch.py --list $R/xmatch_input.csv --out $R/xmatch > $R/08_crossmatch.log 2>&1
fi
# 9. light-curve figures and model comparison (point-source lens, finite-source lens, Gaussian, flare)
if step 9; then $N $PY -W ignore code/lmc/09_candidate_fig.py > $R/09_candidate_fig.log 2>&1; fi
# 10. colours and sparse multi-band light curves of the candidate stars from program 1006 (other dates)
if step 10; then $N $PY -W ignore code/lmc/10_colors_1006.py --threads 4 > $R/10_colors.log 2>&1; fi
# 11. final candidate table
if step 11; then $PY code/lmc/11_report_tables.py > $R/11_report_tables.log 2>&1; fi
# ---------------------------------------------------------------------------------------------------------
# Follow-up of individual events (steps 12-22): wfi04 46793 (all), wfi09 8186 and wfi18 11128 (steps 12-18, 21).
# Pass/fail rules: code/lmc/followup_rules.json (declared before the tests; addenda are dated).  Outputs: work/lmc/followup/
FUP=work/lmc/followup; mkdir -p $FUP
# 12. 13.3 arcsec cutouts of every 1018 exposure around the targets (range requests)
if step 12; then $N $PY -W ignore code/lmc/12_fu_cutouts.py --threads 8 > $FUP/12_fu_cutouts.log 2>&1; fi
# 13. moving-object tests with control stars and injected movers / stationary brightenings
if step 13; then for n in c46793 c8186 c11128; do $N $PY -W ignore code/lmc/13_fu_mover.py --names $n > $FUP/13_fu_mover_$n.log 2>&1; done; fi
# 14. coverage by other Roman programs (L3 sky cells via the shared script code/transients/27_skycell_coverage.py, not
#     modified) and forced photometry / astrometry in every covering exposure
if step 14; then
  grep -E '_0[78][0-9]m(6[6-9]|7[0-2])x[0-9]+y[0-9]+_' data/index/keys.tsv > $FUP/keys_lmc_cells.tsv
  skycell() { $PY code/transients/27_skycell_coverage.py $2 $3 1018 $FUP/keys_lmc_cells.tsv $FUP/skycell_$1 > $FUP/skycell_$1.log 2>&1 || true; }
  skycell c46793 80.61218233006753 -69.34243333972438; skycell c8186 80.38931032214948 -69.15781562177874; skycell c11128 79.61746750179762 -69.88102738731322
  $N $PY -W ignore code/lmc/14_fu_forced.py --threads 8 > $FUP/14_fu_forced.log 2>&1
fi
# 15. external catalogues (VMC, SAGE, CatWISE/unWISE, Gaia, HSC, MAST footprints, NOIRLab optical surveys); read-only
if step 15; then $N $PY -W ignore code/lmc/15_fu_external.py > $FUP/15_fu_external.log 2>&1; fi
# 16. template spectra, filter curves, dwarf absolute magnitudes (public, read-only)
if step 16; then $N $PY code/lmc/16_fu_templates.py > $FUP/16_fu_templates.log 2>&1; fi
# 17. SED, model fits (reddened LMC star, M/L/T dwarfs), point-like test, motion within the Roman data
if step 17; then $N $PY -W ignore code/lmc/17_fu_sed.py > $FUP/17_fu_sed.log 2>&1; fi
# 18. all Roman time series at the positions: scatter, other pulses, excluded periods
if step 18; then $N $PY -W ignore code/lmc/18_fu_repeat.py > $FUP/18_fu_repeat.log 2>&1; fi
# 19. event models with uncertainties and inferred lens / companion quantities (wfi04 46793)
if step 19; then $N $PY -W ignore code/lmc/19_fu_models.py > $FUP/19_fu_models.log 2>&1; fi
# 20. instrument checks (wfi04 46793)
if step 20; then $N $PY -W ignore code/lmc/20_fu_instrument.py --name c46793 > $FUP/20_fu_instrument_c46793.log 2>&1; fi
# 21. proper motion against VMC (2012-2014)
if step 21; then $N $PY -W ignore code/lmc/21_fu_vmc_pm.py > $FUP/21_fu_vmc_pm.log 2>&1; fi
# 22. page assets for wfi04 46793 (skydex/lmc46793/; no entry text)
if step 22; then $N $PY -W ignore code/lmc/22_fu_assets.py > $FUP/22_fu_assets.log 2>&1; fi
echo "run_all finished $(date -u +%Y-%m-%dT%H:%M:%SZ)"
