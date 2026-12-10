# Code for `cwise-j052859-425952`

Common-proper-motion search for ultracool companions to Gaia white dwarfs in CatWISE2020. Produced with AI
assistance (Claude Code). Python 3 with numpy, scipy, astropy, astroquery, requests, pillow, matplotlib, pyyaml.
Run from a working folder that has this folder as `code/` and empty `raw/` and `res/` folders.

| Step | Script | What it does |
|---|---|---|
| 1 | `01b_wd_primaries.py` | White-dwarf primaries from Gentile Fusillo et al. 2021 (VizieR table saved as `raw/gf21_100pc.tsv`) |
| 2 | `02_catwise.py` | CatWISE2020 sources in each primary's cone (IRSA TAP upload) |
| 3 | `03_match.py` | Stage 1 proper-motion + WISE colour/magnitude match, and the shifted-cone control |
| 4 | `05b_calibrate.py` | Error-model calibration on the primaries' own CatWISE motions |
| 5 | `05_refine.py` | Stage 2: field zero point, final proper-motion cut, Gaia DR3 veto |
| 6 | `07_followup.py`, `10_evaluate.py` | 2MASS / PS1 / UKIDSS / UHS / VHS lookups; colour-magnitude (F1) and second-epoch motion (F2) tests, applied identically to real and control lists |
| 7 | `04_truth.py`, `01d_truth_primaries.py`, `06_recall.py`, `06b_recall_reasons.py` | Blind recovery of published companions (Rothermich et al. 2024; Deacon et al. 2014 table 12) |
| 8 | `11_simbad.py` | SIMBAD (CfA mirror) track search for every survivor |
| 9 | `12_astrometry.py`, `14_page_plot.py` | Epoch astrometry fits for the candidate (inputs: `ps1_detections.csv`, `neowise_single_exposures.csv`, `astrometry_config.json`) |
| 10 | `08_cutouts.py`, `13_assets.py` | Vetting sheet and page cutouts from public HiPS surveys |
| - | `tap.py` | Small TAP client used by the query scripts |
| - | `09_sequence.py` | Ultracool sequence (`ucd_sequence.json`) from the UltracoolSheet |
| - | `01_primaries.py`, `01c_all_primaries.py` | Primaries for the unfinished all-star extension (not used in this finding) |

`THRESHOLDS.txt` holds the selection rules and when they were fixed. `catalog.csv` lists every source that passed
the proper-motion cut and Gaia veto, with its test results and status. `control_eval.csv` is the same table for the
control. `recall.csv` is the per-object result of the recovery test, with the reason for each miss (`06b_recall_reasons.py`). `survivors_simbad.tsv` is the SIMBAD track search for every survivor. `NOTES.md` has the dated novelty log.
`novelty/` holds the raw novelty-check tables (target and three positive controls).
