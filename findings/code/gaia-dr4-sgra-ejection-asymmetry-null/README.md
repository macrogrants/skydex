# Reproducing gaia-dr4-sgra-ejection-asymmetry-null

Scripts expect a working folder `hvs_work/` with `code/` (these scripts) and `data/`. Order:
1. Query Gaia DR4 `gaia_source` (ESA TAP) in 12 HEALPix base-pixel slices of `source_id` (subdivide a slice if a sync query is truncated; `rv_invalid_reason = 0` marks a valid RV) for: radial_velocity not null, RUWE < 1.4, (parallax - tentative_parallax_bias)/sqrt(parallax_error^2 + 0.025^2) >= 5, rv_expected_sig_to_noise >= 10, approximate v_GC >= 280 km/s. Keep exact astropy v_GC >= 300 (R0 = 8.122 kpc, v_sun = 12.9/245.6/7.78) -> 56,956 stars.
2. `screen.py` (median-orbit screen, McMillan17, both directions, 100 Myr), then `draws.py 100 2.0 pass1` (hit probabilities with 100 Gaia-covariance draws), then `draws.py 2000 0 fast2000 ids.csv` for the fast stars.
3. `mock_build.py` + `DRAWS_IN=<mock parquet> draws.py 100 2.0 mock1` (no-ejection mock sky); `inject_build.py` + `draws.py 100 2.0 inject1` (fake ejecta and fake infall); `BAR=40,0.02 draws.py ...` (rotating Dehnen bar).
Set `OMP_NUM_THREADS=1` and run as a subprocess (a multiprocessing pool inside a notebook kernel is very slow). Needs numpy, pandas, pyarrow, astropy, galpy, pyvo.
`seven_strict_stars.csv` lists the 7 stars with hit probability >= 0.8 at 0.5 kpc going backward and < 0.8 forward (2,000 draws).
