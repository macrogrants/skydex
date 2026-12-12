#!/bin/bash
# Order of the transit-search steps (run from the repository root).  Every numeric job is niced and single-threaded;
# run_sets.sh keeps at most the given number of worker processes (second argument).
# Nothing here writes outside code/exoplanet/, work/exoplanet/ and skydex/exoplanet/.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PY="nice -n 19 ionice -c3 .venv/bin/python -u"
ALL18="wfi01 wfi02 wfi03 wfi04 wfi05 wfi06 wfi07 wfi08 wfi09 wfi10 wfi11 wfi12 wfi13 wfi14 wfi15 wfi16 wfi17 wfi18"

# 1. light curves of the program 1092 stare (M13 and LMC light curves are read from work/m13/lc and work/lmc/lc)
$PY code/exoplanet/01_build_lc_1092.py
# 2. external catalogues: Gaia DR3 boxes, NASA Exoplanet Archive boxes (read-only TAP)
$PY code/exoplanet/02_gaia_fields.py
$PY code/exoplanet/03_known_planets.py
# 3. target populations and radii
for ds in m13 lmc s1092; do $PY code/exoplanet/04_targets.py $ds; done
# 4. search + scrambled control + injections (cuts: work/exoplanet/PREREG_2026-12-11.md)
code/exoplanet/run_sets.sh s1092 2 2 all $(for d in $ALL18; do echo $d:0; done)
code/exoplanet/run_sets.sh m13 2 1 all $(for d in $ALL18; do echo $d:0 $d:1; done)
code/exoplanet/run_sets.sh lmc 2 3 targets $(for d in $ALL18; do echo $d:1 $d:0; done)
# 5. controls only (real dips hidden) -> thresholds appended to the dated file -> survivors
for ds in s1092 m13 lmc; do $PY code/exoplanet/06_select.py $ds; done
$PY code/exoplanet/06_select.py s1092 --unblind --sthr 7.0 --bthr 8.0
$PY code/exoplanet/06_select.py m13 --unblind --sthr 7.5 --bthr 9.5
$PY code/exoplanet/06_select.py lmc --unblind --sthr 7.0 --bthr 8.0
for ds in s1092 m13 lmc; do
  $PY code/exoplanet/07_efficiency.py $ds
  $PY code/exoplanet/15_yield.py $ds
  $PY code/exoplanet/10_known.py $ds
done
# post-hoc variant of Amendment 2 (M13 without the extended-flag star cut; outputs in results/noext/)
$PY code/exoplanet/06_select.py m13 --noext --unblind --sthr 7.5 --bthr 9.5
# 6. systematics figures
$PY code/exoplanet/09_systematics.py m13 wfi12 0 m13 wfi15 1 m13 wfi14 1 m13 wfi02 0 lmc wfi01 1 s1092 wfi07 0
# 7. characterisation of survivors (trapezoid fit, depth per flux type, centroid)
$PY code/exoplanet/11_characterise.py s1092 work/exoplanet/results/s1092_survivors_se.csv --kind se
$PY code/exoplanet/11_characterise.py s1092 work/exoplanet/results/s1092_survivors_bls.csv --kind bls
$PY code/exoplanet/11_characterise.py m13 work/exoplanet/results/m13_survivors_se.csv --kind se
$PY code/exoplanet/11_characterise.py m13 work/exoplanet/results/m13_survivors_bls.csv --kind bls
$PY code/exoplanet/11_characterise.py m13 work/exoplanet/results/noext/m13_new_se.csv --kind se --tag _ph
$PY code/exoplanet/11_characterise.py m13 work/exoplanet/results/noext/m13_new_bls.csv --kind bls --tag _phb
$PY code/exoplanet/11_characterise.py lmc work/exoplanet/results/lmc_fg_se.csv --kind se --tag _fg
# 8. the M13 candidate: pixel-level vetting on both dates, joint fit, catalogue checks, entry assets
$PY code/exoplanet/08_pixvet.py m13 wfi12 0 1850 9.2267 0.92
$PY code/exoplanet/08_pixvet.py m13 wfi15 1 6072 7.63 0.89
$PY code/exoplanet/08_pixvet.py m13 wfi15 1 6072 7.63 0.89 --half 38 --label m13_wfi15_d1_6072_big
# 13_fit_candidate.py <lc date 0> <lc date 1> <t0_0 h> <t0_1 h> <flux column> <R*> <rho*> <out prefix> <ra> <dec>   (arguments as in work/exoplanet/cand/c1850_fit.log)
# 12_catalogs.py <csv id,ra,dec> <out prefix> --control ... [--simbad-mirror]                                   (queries logged in work/exoplanet/cand/*_catalog_log.csv)
$PY code/exoplanet/14_entry_assets.py skydex/exoplanet/m13-transit-candidate
# post-hoc follow-up checks on the candidate (see the note at the end of the dated file)
$PY code/exoplanet/16_periodic_check.py skydex/exoplanet/m13-transit-candidate/lightcurve.csv work/exoplanet/cand/c1850_periodic_check.json
$PY code/exoplanet/17_bracket_blocks.py work/exoplanet/cand/c1850_bracket_blocks.json
$PY code/exoplanet/18_dithered_f146.py work/exoplanet/cand/c1850_dithered_f146
$PY code/exoplanet/18b_dithered_aliases.py work/exoplanet/cand/c1850_dithered_f146
$PY code/exoplanet/21_edge_aliases.py skydex/exoplanet/m13-transit-candidate/lightcurve.csv work/exoplanet/cand/c1850_edge_aliases.csv
$PY code/exoplanet/19_sed_radius.py work/exoplanet/cand/c1850_sed_radius.json
# tables and plot for the occurrence-limit entry
$PY code/exoplanet/20_limit_products.py skydex/exoplanet/m13-hot-jupiter-limit
.venv/bin/python skydex/exoplanet/m13-hot-jupiter-limit/make_entry.py
.venv/bin/python skydex/exoplanet/m13-transit-candidate/make_entry.py
# 9. Kepler-field (program 1087) recovery test: code/exoplanet/kepler/run_all.sh
