#!/bin/sh
# Proper-motion search: Roman positions against earlier deep surveys. Run from the project root, in this order.
# Every step is single-threaded; at most three were run at once. Rules: work/pm/RULES_preregistered_2026-12-11.txt
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
P="nice -n 19 ionice -c3 .venv/bin/python -W ignore"

# ---------- field A: COSMOS, Roman program 1049 against HST ACS F814W (2003-2005) ----------
$P code/pm/01_fetch_acs.py                                         # COSMOS ACS catalogue (IRSA)
$P code/pm/02_fetch_gaia.py cosmos 149.60 150.90 1.62 2.92         # Gaia DR3
$P code/pm/03_roman_master.py cosmos work/transients/cat/1049      # Roman master catalogue from L4 per-exposure catalogues
                                                                   # (the catalogue directory is the one used on 2026-12-11)
$P code/pm/04_prep_acs.py                                          # first-epoch catalogue, tiles, epochs
$P code/pm/05_cosmos_pm.py                                         # frame tie, noise model, cut flow, Gaia and AGN controls
$P code/pm/05_cosmos_pm.py 20 0 _shE                               # shifted-catalogue controls (four directions)
$P code/pm/05_cosmos_pm.py -20 0 _shW
$P code/pm/05_cosmos_pm.py 0 20 _shN
$P code/pm/05_cosmos_pm.py 0 -20 _shS
$P code/pm/06_cosmos_wide.py                                       # motions beyond the 1 arcsec radius, with shifted controls
$P code/pm/07_gaia_control.py cosmos
$P code/pm/08_fetch_cosmos2020.py                                  # COSMOS2020 Classic (IRSA)
$P code/pm/09_cosmos_chance_default.py                             # chance pairings in the default channel
$P code/pm/10_cosmos_inject.py                                     # injections through the matching
$P code/pm/11_cosmos_verify.py                                     # three-epoch test with COSMOS2020
$P code/pm/15_simbad_recovery.py                                   # blind recovery of SIMBAD objects
$P code/pm/13_cosmos_products.py                                   # star tables and figures
$P code/pm/16_cosmos_candidates.py                                 # candidate table
$P code/pm/18_hsc_check.py                                         # second HST epoch from the Hubble Source Catalog v3
$P code/pm/19_cosmos_final.py                                      # final table (amendment A9)
$P code/pm/12_known_checks.py work/pm/cosmos/products/final_cand_for_known.csv work/pm/cosmos/products/final_known
sh code/pm/17_cutout_batch.sh                                      # two-epoch cutouts (14_cutouts.py)
$P skydex/pm/cosmos-fast-wd/make_tables.py && .venv/bin/python skydex/pm/cosmos-fast-wd/make_entry.py
$P skydex/pm/cosmos-pm-batch/make_tables.py && .venv/bin/python skydex/pm/cosmos-pm-batch/make_entry.py

# ---------- field B: Roman program 1062 against Euclid Q1 (2024-09) ----------
$P code/pm/02_fetch_gaia.py edfs1062 58.00 59.80 -49.92 -48.72
$P code/pm/03_roman_master.py edfs1062 work/transients/cat/1062
$P code/pm/20_fetch_euclid_q1.py edfs1062 58.00 59.80 -49.92 -48.72   # Euclid Q1 MER catalogue (IRSA)
$P code/pm/20b_euclid_dates.py edfs1062                               # observation dates from VIS frame headers
$P code/pm/21_euclid_pm.py edfs1062 prep                              # flag and morphology tables only (before amendment A8a)
$P code/pm/21_euclid_pm.py edfs1062 run                               # measurement, cut flow, Gaia table
$P code/pm/22_euclid_third_epoch.py edfs1062                          # third epoch from Legacy Surveys DR10
$P code/pm/25_euclid_products.py edfs1062
$P code/pm/12_known_checks.py work/pm/edfs1062/cand_for_known.csv work/pm/edfs1062/cand
sh code/pm/24_euclid_cutout_batch.sh                                  # two-epoch cutouts (23_euclid_cutouts.py)

# ---------- field B completion (amendments A10-A10d) ----------
$P code/pm/26_euclid_inject.py edfs1062 8                             # injection through the matching
$P code/pm/27_euclid_recovery.py edfs1062                             # blind recovery: Gaia stars above threshold, SIMBAD objects
$P code/pm/28_euclid_band.py edfs1062                                 # band test: Roman positions from one filter group
$P code/pm/32_decam_pixel_epoch.py edfs1062                           # third epoch from DECam coadd pixels (independent of Gaia)
$P code/pm/34_euclid_null_control.py edfs1062                         # enlarged zero-motion control: list
$P code/pm/22_euclid_third_epoch.py edfs1062 _null                    #   ... through the catalogue test
$P code/pm/32_decam_pixel_epoch.py edfs1062 _null                     #   ... through the pixel test
$P code/pm/35_nisp_epoch.py edfs1062                                  # same-band test with Euclid NISP
# lists for the next steps: ten.csv = the candidates of 25_euclid_products.py that pass the third epoch, rej.csv = the others (columns name, fid)
$P code/pm/29_euclid_epochs.py edfs1062 work/pm/edfs1062/ten.csv work/pm/edfs1062/ten    # VHS, DR10, Gaia, CatWISE, HSC and Roman-only epochs; straight-line fit
$P code/pm/29_euclid_epochs.py edfs1062 work/pm/edfs1062/rej.csv work/pm/edfs1062/rej
$P code/pm/37_vhs_control.py edfs1062 make
$P code/pm/29_euclid_epochs.py edfs1062 work/pm/edfs1062/gctl.csv work/pm/edfs1062/gctl  # VHS epoch on Gaia control stars
$P code/pm/37_vhs_control.py edfs1062
$P code/pm/33_euclid_vizier.py edfs1062 work/pm/edfs1062/ten.csv work/pm/edfs1062/ten    # VizieR mirror: DES DR2 and white-dwarf / ultracool catalogues
$P code/pm/12_known_checks.py work/pm/edfs1062/final_for_known.csv work/pm/edfs1062/final
sh code/pm/31_decam_cutout_batch.sh                                   # DECam, Euclid and Roman cutouts on one grid (30_decam_cutouts.py)
$P code/pm/36_euclid_final.py edfs1062                                # final table
$P skydex/pm/edfs-pm-batch/make_tables.py && .venv/bin/python skydex/pm/edfs-pm-batch/make_entry.py
