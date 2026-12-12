# z>7 quasar search — artifacts (2026-12-12)

## Scripts (./)
- 00_stepzero_inventory.py, 00b_inventory2.py, 00c_footprint.py — step-zero inventory
- 01_fetch_imaging_cat.py — download imaging F158 L4 cat parquets
- 02_test_geom.py — geometry measurement test
- 03_measure.py — per-frame star trace geometry
- 04_fieldmodel.py / field_model.py — per-exposure geometry model
- 05_extract.py — per-candidate spectral extraction
- 06_stack.py — stack frames per candidate
- 07_break.py — Lyman-alpha break statistic
- 07_control_break.py — control break statistics
- 08b_controls.py — displaced-position controls extraction
- 09c_inject.py — synthetic quasar injection
- 10_report.py — verdict table
- speclib.py, tracegeom.py — copied/adapted helpers (from code/highz/, read-only reference)
- field_model.py — per-exposure geometry model

## Results (./)
- verdict.csv — per-candidate verdict (real 16-frame deficit, control deficit, red_snr, excess)
- candidates.csv — 635 candidates (the imaging-field source list after cuts)
- frames_caps.csv — per-candidate covering frames (cap 16)
- candidates_stacked.png — stacked profiles for the top candidates
- fieldmodel_summary.csv — per-exposure geometry model summary (106 frames)
- injection.csv — injection test results
- break.csv — real break statistics per (candidate, z)
- control_break.csv — control break statistics
- footprint_1014.csv — imaging footprint summary
- step0/ — step-zero inventory (one wcs.asdf per program)

## Notes
- Whole-mosaic coverage (~1.6 deg^2) is NOT searched (no source list for the mosaic).
- The 16-frame cap per candidate was deliberate; controls use only 2 frames each —
  the report notes this asymmetry explicitly.
- Local trace peak-targeting was attempted and rejected (contaminated strong neighbors
  and crowded fields); the y0-corrected median intercept model is used instead.
- Disk footprint ~1 GB (frame caches deleted; ext npz files retained).
