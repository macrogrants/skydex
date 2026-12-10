#!/bin/bash
# Star and catalogue check of the 22 point-source pairs in euclid-dr1-lens-candidates.
# Python 3.9 standard library + curl only. Run from this directory. Outputs go to ../out (staged copy: tables/).
# Input: ../raw/catalog.csv = findings/code/euclid-dr1-lens-candidates/catalog.csv (parent, Joshua Wolk).
#
# Lists that 05_lensdb.py reads from ../raw (fetched 2026-12-10 UT; not redistributed here):
#   lenscat.csv                  https://raw.githubusercontent.com/lenscat/lenscat/main/lenscat/data/catalog.csv
#   glqd_wayback.html            https://web.archive.org/web/20241011061912/https://research.ast.cam.ac.uk/lensedquasars/index.html
#   he2026/paper.html            https://arxiv.org/html/2611.39459v1
#   cooper2026/final_candidates.csv   https://arxiv.org/src/2611.38152v1/anc/final_candidates.csv
#   he2023/H22.csv, RLQ.csv      https://github.com/EigenHermit/lensed_qso_cand_catalogue_He-22
#   zen/eclipse/...              https://zenodo.org/records/19654904 (ECLIPSE_object_catalogue.zip)
#   zen/q1_discovery_engine_lens_catalog.csv   https://zenodo.org/records/15025832
#   ax_2206.07714/main.tex       https://arxiv.org/e-print/2206.07714 (Lemon et al. 2023)
#   dawes2023/*.csv              Google Sheets linked from https://sites.google.com/usfca.edu/neuralens/publications/lensed-qso-candidates-dawes-2022 (export?format=csv)
#
# Offline or failing on 2026-12-10 UT: CDS Strasbourg (VizieR, TAPVizieR, cdsarc), all VizieR mirrors tried,
# the live Gravitationally Lensed Quasar Database page (HTTP 500), the IRSA Euclid deep_survey MER table (timeout),
# SkyServer DR18 (timeouts) and DR19 for part of the session.
set -e
python3 01_components.py            # Euclid DR1 MER sources within 6" (IRSA TAP)
python3 01b_pick_components.py      # the two images of each pair
python3 02_gaia.py                  # Gaia DR3 + DR4 cones, pairs and known lenses
python3 03_gaia_assign.py --control # 3-sigma tests + field-star control
python3 04_wise_phz.py              # CatWISE2020, unWISE, Euclid PHZ classes
python3 05_lensdb.py                # downloaded lens / dual-quasar lists
python3 06_remote.py Milliquas SIMBAD
python3 06_remote.py NED
python3 06_remote.py Gaia           # Gaia FPR + DR4 lens-search tables, DR3/DR4 qso_candidates
python3 07_spectra.py "DESI DR1" "SDSS DR17 specobj" SPARCL
python3 07_spectra.py LAMOST
bash 07b_skyserver_north.sh         # SDSS DR19, the 7 northern pairs
python3 08_nsc_pm.py                # NSC DR2 proper motions + Gaia-star control
python3 09_summary.py               # per_pair_summary.csv, per_pair_table.md
