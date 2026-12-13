#!/usr/bin/env bash
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python3 01_audit_hopskotch_ac.py
python3 02b_antares_young2026_complete.py
python3 03_roman_l2_photometry.py --targets-csv l2_targets.csv --out-dir l2_phot
python3 04_fit_sn_and_vet.py --l2-dir l2_phot --out-dir vetting
python3 05_deep_characterize_top2.py
