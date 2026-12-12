#!/bin/bash
# Channel A (mid-infrared excess with a Roman image). Run from the project root. Cuts: work/dyson/chanA/cuts_A_2026-12-11.md
# Channel B commands are in run_all_B.sh.
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PY="nice -n 19 ionice -c3 .venv/bin/python -W ignore"
$PY code/dyson/a01_footprint_model.py            # detector layout from 18 _wcs.asdf files, validated on a second exposure
$PY code/dyson/a02_pointings.py                  # distinct imaging pointings and region labels
$PY code/dyson/a03_area_cells.py                 # footprint area and catalogue query cells
$PY code/dyson/a04_download.py wise 2            # AllWISE (IRSA TAP), one file per cell, resumable
$PY code/dyson/a04_download.py gaia 2            # Gaia DR3 parent sample (ESA archive TAP)
$PY code/dyson/a06_controls_fetch.py             # positive / negative control stars (SIMBAD, Gaia, AllWISE)
$PY code/dyson/a05_excess.py build               # parent sample in footprint, AllWISE table
$PY code/dyson/a05_excess.py run                 # locus, excess statistic, selection, controls N, C1, C2, C2b
$PY code/dyson/a09_controls_eval.py              # same statistic on the control stars
$PY code/dyson/a08_hephaistos_contam.py          # Legacy Survey neighbours of the Hephaistos candidates (control c)
$PY code/dyson/a10_wise_images.py work/dyson/chanA/controls_cand.csv work/dyson/chanA/wise_image_checks_controls.csv
$PY code/dyson/a08b_hephaistos_rule.py            # contamination rule applied to the Hephaistos candidates (control c)
$PY code/dyson/a16_main.py                       # main sample after amendment A9 (|b| >= 11 deg): cut flow, controls, cand.csv
$PY code/dyson/a03b_area_zones.py                # footprint area by latitude zone
$PY code/dyson/a15_sensitivity.py                # smallest detectable fractional luminosity per star class and magnitude
# unWISE cutouts (default image source; WISE_IMG_SOURCE=atlas selects the IRSA atlas path, which returned HTTP 503)
$PY code/dyson/a10_wise_images.py work/dyson/chanA/cand.csv      # W1/W3/W4 centroid offsets and cirrus measure, 1,139 stars
$PY code/dyson/a10b_offset_control_sample.py     # 400 S/N-matched non-excess stars
$PY code/dyson/a10_wise_images.py work/dyson/chanA/offset_control_cand.csv work/dyson/chanA/wise_image_checks_offset_control.csv
# Roman catalogues and pixel stamps by range request; the run was split over two processes (cand.csv and the same list reversed)
$PY code/dyson/a07_roman_neighbours.py work/dyson/chanA/cand.csv 2 3
$PY code/dyson/a11_vet.py work/dyson/chanA/excess_main.csv       # pre-written contamination rule -> vetting_verdicts.csv
$PY code/dyson/a13b_simbad_bulk.py work/dyson/chanA/cand.csv work/dyson/chanA/known_simbad.csv   # SIMBAD, one upload, two control rows
$PY code/dyson/a18_offset_counterparts.py        # Roman sources at displaced W3 centroids versus mirrored positions (descriptive)
$PY code/dyson/a19_rule_chance_rate.py           # chance rate of the Roman rule from the outer annulus (descriptive)
$PY code/dyson/a17_survivors.py                  # survivors: dust fit (a12), SIMBAD class, Gaia variability class
# post-hoc second look at the survivors (amendments A12, A13); changes no pre-registered verdict
$PY code/dyson/a20_survivor_notes.py             # P1 position, P2 W1-W2 colour, P3 point-like Roman source
$PY code/dyson/a21_pixel_check.py work/dyson/chanA/survivor_ids.csv work/dyson/chanA/survivors_pixel_peaks.csv
$PY code/dyson/a22_survivor_sheet.py work/dyson/chanA/survivor_ids.csv work/dyson/chanA/survivors_sheet
$PY code/dyson/a23_gaia_blend.py work/dyson/chanA/survivor_ids.csv work/dyson/chanA/survivors_gaia_blend.csv
$PY code/dyson/a24_growth.py                     # growth ratio of each survivor versus field point sources
$PY code/dyson/a25_vizier_lit.py work/dyson/chanA/survivor_ids.csv work/dyson/chanA/survivors_literature.csv
$PY code/dyson/a26_survivors_final.py            # survivors_final.csv with status
.venv/bin/python code/skydex/match.py --csv work/dyson/chanA/cand.csv --id-col id --radius 15 --out work/dyson/chanA/skydex_matches_cand.csv
# published-list cross-check (Kennedy & Wyatt 2012, 271 Kepler-field stars); the table is a download, read with python -I
mkdir -p work/dyson/chanA/lit
curl -s -m 150 -A "dyson-ir-check/1.0" "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/MNRAS/426/91&-out.max=9999&-out.all" -o work/dyson/chanA/lit/kennedy_wyatt_2012.tsv
nice -n 19 ionice -c3 .venv/bin/python -I -W ignore code/dyson/a27_kw2012_crosscheck.py
# expected number of unrefuted stars from the controls, then the draft entry (tables, plot series, cutouts, text)
$PY code/dyson/a28_expected_background.py
$PY code/dyson/a30_skydex_draft.py
$PY code/dyson/a31_bundle.py
$PY code/dyson/a31_make_entry.py
