# Reproduction notes: c5, fading source toward NGC 300

Scope: these files reproduce the derived measurements and tests quoted in the finding; they are not a single end-to-end pipeline run from a clean checkout (not replayed). `summarize.py` only recomputes the tabulated F150W ratio from `photometry.csv`.

| File | What it does | External inputs required |
|---|---|---|
| `dolphot_c5.param`, `dolphot_near.py` | DOLPHOT 2.1 photometry of HST ACS FLC exposures (prog. 13515, jcfp02*) and parsing near c5 | DOLPHOT 2.1 with ACS module and PSF libraries; MAST FLC/DRC files |
| `psfphot_roman.py` | Per-exposure empirical ePSF on native Roman WFI L2 frames | Roman L2 `*_cal.asdf` (s3://stpubdata/roman/public/1089/L2/), `roman_datamodels`, `photutils` |
| `calib_f062.py` | External calibration of Roman PSF photometry on common HST stars | Roman L2 frames; DOLPHOT catalogue of the HST field |
| `roman_pair_frac.py`, `roman_pair_frac_combine.py`, `pred_c5_f062_perframe.json`, `roman_pair_frac_f062_result.txt` | Joint c5 + neighbour fit with physical per-exposure injections at 200 matched controls; binomial bounds | Roman L2 frames; outputs of `calib_f062.py` |
| `dusty_make_grid2.py`, `dusty_fit_c5_v2.py` | DUSTY 4.0 input grid (spherical r^-2 shell, Rout/Rin = 1000, blackbody source, MRN grains) and filter-integrated fit to the 2026 NIRCam SED | DUSTY 4.0 (github.com/ivezic/dusty); SVO filter curves (env `FILTER_DIR`); DUSTY spectra (env `DUSTY_GRID_DIR` / `DUSTY_DIR`) |
| `c5_sed_inputs.csv`, `photometry.csv` | Measured photometry with uncertainty categories | none |
| `jwst-native/` | Native JWST/NIRCam multi-source PSF measurements (see its README) | MAST JWST cal exposures listed in its manifest |

Total uncertainties are not validated; sensitivity ranges are not confidence intervals.
