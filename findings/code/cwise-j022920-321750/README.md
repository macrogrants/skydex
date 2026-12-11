# Code for `cwise-j022920-321750`

Common-proper-motion search for ultracool companions to Gaia DR3 stars at 100–150 pc in CatWISE2020. Produced with
AI assistance (Claude Code). Python 3 with numpy, scipy, astropy, astroquery, requests, pillow, matplotlib.
Run from a working folder that has this folder as `code/` and empty `raw/` and `res/` folders.

This is the 100–150 pc extension of the search that produced `cwise-j225942-061001`; the matching code is the same
and `THRESHOLDS.txt` is unchanged. `CRITERIA.md` holds what was set for this shell before any CatWISE data were
fetched, and the timed amendments (none of them changes a selection threshold).

| Step | Script | What it does |
|---|---|---|
| 1 | `01g_primaries_100_150pc.py` | Gaia DR3 primaries, 6.667 < parallax <= 10 mas, S/N > 10, PM > 80 mas/yr, in blocks of 3,000 by descending proper motion |
| 2 | `run_block_chain.sh` | One block at a time: `02_catwise.py` (CatWISE cones, 10,000 AU), `03_match.py` (stage 1 + swapped-cone control), `05_refine.py` (field zero point, final cut, Gaia veto), `07_followup.py` + `10_evaluate.py` (colour-magnitude and second-epoch tests, real and control alike), `11_simbad.py` |
| 3 | `04_truth.py`, `04b_truth_dalponte.py`, `01h/01i_truth_primaries_*.py`, `06_recall.py`, `06b_recall_reasons.py` | Blind recovery of published companions in this distance range |
| 4 | `15_gaia_vet.py`, `12a_fetch_epochs.py`, `12b_fit_epochs.py` | Gaia DR3/DR4 astrometry near the track; NEOWISE-R single exposures; motion fits (`astrometry_config.json` -> `astrometry.json`) |
| 5 | `08b_cutouts_des.py`, `13b_assets_des.py` | Vetting sheet and page cutouts from public HiPS surveys (DES DR2 in place of Pan-STARRS1, which does not reach Dec -32) |
| - | `05b_calibrate.py`, `09_sequence.py`, `08_cutouts.py`, `tap.py` | Error-model calibration and ultracool sequence from the earlier pass, generic cutout sheet, TAP client |
| - | `novelty/` | Novelty-check scripts and their raw result tables (SIMBAD, VizieR, local lists), with positive controls |

`catalog.csv` lists every source of this shell that passed both automated tests, with its fate.
`control_passes.csv` is the same for the control. `recall.csv` is the per-object result of the recovery test.
`NOTES.md` has the counts and the dated novelty log.
