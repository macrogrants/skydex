# Code for `cwise-j225942-061001`

Common-proper-motion search for ultracool companions to Gaia DR3 stars within 100 pc in CatWISE2020. Produced with
AI assistance (Claude Code). Python 3 with numpy, scipy, astropy, astroquery, requests, pillow, matplotlib, pyyaml.
Run from a working folder that has this folder as `code/` and empty `raw/` and `res/` folders.

| Step | Script | What it does |
|---|---|---|
| 1 | `01f_primaries_50_100pc.py` (`01e_primaries_50pc.py` for the 50 pc pass) | Gaia DR3 primaries from the IRSA mirror, in blocks of 3,000 by descending proper motion |
| 2 | `run_block_chain.sh` | One block at a time: `02_catwise.py` (CatWISE cones), `03_match.py` (stage 1 + swapped-cone control), `05_refine.py` (field zero point, final cut, Gaia veto), `07_followup.py` + `10_evaluate.py` (colour-magnitude and second-epoch tests, real and control alike), `11_simbad.py` |
| 3 | `04_truth.py`, `01d_truth_primaries.py`, `06_recall.py`, `06b_recall_reasons.py` | Blind recovery of published companions |
| 4 | `12a_fetch_epochs.py`, `12_astrometry.py`, `14_page_plot.py` | Epoch astrometry for the candidate (`ps1_detections.csv`, `neowise_single_exposures.csv`, `astrometry_config.json`) |
| 5 | `08_cutouts.py`, `13_assets.py` | Vetting sheet and page cutouts from public HiPS surveys |
| - | `05b_calibrate.py`, `09_sequence.py`, `tap.py` | Error-model calibration, ultracool sequence (`ucd_sequence.json`), TAP client |
| - | `01_primaries.py`, `01b_wd_primaries.py`, `01c_all_primaries.py` | Primaries for the earlier white-dwarf pass (not used in this finding) |

`THRESHOLDS.txt` holds the selection rules and when they were fixed. `catalog.csv` lists every source of the
50-100 pc shell that passed both automated tests, with its status. `control_passes.csv` is the same for the control.
`recall.csv` is the per-object result of the recovery test. `NOTES.md` has the counts and the dated novelty log;
`novelty/` holds the raw novelty tables (six targets, three positive controls).
