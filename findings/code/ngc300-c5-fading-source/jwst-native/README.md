# c5 native JWST analysis sources

Prepared for review only. No public submission has been made.

This directory contains the retained native-frame analysis and metadata for 16 actually covering cal exposures, from five associations (9320, PI Silas Laycock; 10046, PI Adam Leroy). Native SCI/ERR/DQ/AREA pixels are downloaded from public MAST, not bundled. The 16 metadata records contain exposure identifiers, archive URLs, headers, byte offsets and first-64-KiB SHA256 values. The fetcher stops if an archive header has changed. `native_coverage_manifest.csv` lists the covering exposures, not all 504 association members. Running `inventory.py` can rebuild the wider inventory from the five association files; review new results before replacing frozen metadata.

## Run on a suitable workstation

For this project, CPU fits and validation must run on the Mac mini, not the shared VPS. Serial wrappers are supplied. Set OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1 and MKL_NUM_THREADS=1. See environment.json for the versions used by the original analysis. Install numpy, scipy, astropy and photutils in an isolated environment. Run from this directory, in order:

```
python restore_seeds.py
python fetch_native.py
python fit_all.py
python fit_long.py
python calibrate_absolute.py
python validate_f150.py
python validate_long.py
python export.py
```

Six empirical PSF seeds from the original short-channel pass are frozen as lossless JSON arrays. restore_seeds.py restores those arrays to local NPZ caches; long-channel fits rebuild their own empirical PSFs. This reproduces the retained fitting pass conditional on those frozen PSFs; it is not an independent derivation of the PSF seeds. DOLPHOT reference positions and quality cuts are included in reference_catalogues/. The reference catalogue is a derived public-HST measurement, not an external astrometric truth catalogue.

The calibration JSON stores only filter, radius and encircled-energy columns used by this code from CRDS jwst_nircam_apcorr_0005.fits, with the original file SHA256. Numerics were preserved in JSON round-trip. Calibration reading changed from FITS to these three columns; the scientific fitting equations have not been changed. No FITS/NPZ binary data are committed in this package.

## Validation and limits

The original analysis ran and yielded the attached five-row epoch table. This review package has passed Python syntax checks, metadata count/size checks and summary arithmetic checks. The newly packaged raw-download-to-export workflow has NOT yet been rerun from a clean directory on the Mac mini. Do not claim that validation until it has happened. Syntax checking does not validate scientific software.

Conditional statistical/bootstrap intervals and model-perturbation ranges are distinct. Neither is a validated total uncertainty. F150W fading does not establish a stellar classification, distance, bolometric decline or novelty. F277W in 2025 is not the same filter as F300M/F360M in 2026. Image pixels and generated model caches are excluded; they are recreated locally.
