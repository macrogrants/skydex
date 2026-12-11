# Reproducing DECam COSMOS KBO1 (CKB1301)

This directory contains all scripts, derived tables, and astrometry needed to verify the orbit analysis offline and to reproduce the candidate detection directly from public NOIRLab CTIO DECam `InstCal` archival images.

## Files in This Package

| File | Purpose |
|---|---|
| `astrometry.psv` | 21-observation IAU MPC ADES PSV (`v2022`, `W84`) generated directly from unrounded `float64` Gaia-DR3-anchored centroids with calibrated per-observation uncertainties |
| `astrometry_mpc80.txt` | Legacy 80-column MPC astrometry block derived from the same measurements (`0.01s` RA / `0.1"` Dec quantization) |
| `measurements.csv` | Full-precision pixel centroids (`x_pix_ccd`, `y_pix_ccd`), Gaia DR3 per-CCD zero-point biases/scatters, full ICRS coordinates, matched-filter and aperture SNRs, seeing, photometry, uncertainties, and quality flags |
| `exposure_manifest.csv` | Complete inventory of all 38 archival DECam InstCal MEFs (plus 1 corroborating `nsc_dr2` `g`-band cutout): exact filenames, MD5 checksums, `EXPNUM`, `PROPID`, `OBSERVER` headers, pipeline versions, `PHOTREF`, `WCSCAL`, CCD coverage, and inclusion/exclusion reasons |
| `astrometric_residuals.csv` | Per-observation Observed-minus-Calculated (`O-C`) RA, Dec, radial, and normalized weighted residuals from the 6-body TDB DOP853 cross-check |
| `orbit_clones.csv` | 242 reproducible orbital clones (`seed=20261211`) spanning both the bound admissible region without KBO population priors (`115` clones) and the KBO-prior-conditioned ensemble (`127` clones), with likelihood weights and 2014/2026 ephemerides |
| `results.json` | Single machine-readable source of truth from which all statistics and image captions in `findings/decam-cosmos-kbo1.md` are drawn |
| `verify_orbit.py` | Self-contained weighted TDB orbit verification, 2D `(Delta, v_r)` admissible-region scan, 6-body DOP853 cross-check, Leave-One-Night-Out validation, and clone generator |
| `extract_candidate.py` | Candidate-specific image-level extraction, Gaia DR3 anchoring, negative/injection controls, and WebP cutout builder starting directly from NOIRLab `.fits.fz` MEFs |
| `catalogue_checks.md` | Reproducible log of all external/offline catalogue and ITF searches performed on 2026-12-11 |
| `requirements.txt` | Exact tested Python dependency versions (CPU-only, 0% GPU) |

## 1. Quick Offline Orbit & Admissible-Region Verification (~20 s, CPU-only)

From the repository root:

```bash
pip install -r findings/code/decam-cosmos-kbo1/requirements.txt
python3 findings/code/decam-cosmos-kbo1/verify_orbit.py
```

This reads `astrometry.psv` and reproduces:
- The joint 2D `(Delta, v_r)` admissible-region scan without assuming a KBO prior,
- The full 6-parameter Jacobian conditioning diagnostic,
- The 6-body TDB DOP853 alternative-integrator cross-check (`astrometric_residuals.csv`),
- The 4-fold Leave-One-Night-Out (L1NO) astrometric cross-validation test, and
- Both orbital-clone ensembles (`orbit_clones.csv`) and `results.json`.

### Note on WebP Cutout Display Scaling
All five `512×512` WebP cutouts under `findings/assets/decam-cosmos-kbo1/` are unannotated (`20" × 20"`, North up, East left, `σ = 1.5 px` Gaussian matched filter) as required by the SkyDex viewer, which overlays crosshairs and scale labels dynamically. Each epoch uses a display stretch tailored to its SNR (`vmin = -2.0σ`; `vmax = 6.5σ` for Feb 10 `z`, `8.5σ` for Feb 11 `i` and blank-sky null, `15.0σ` for Feb 12 `r`, and `9.5σ` for Feb 13 `i`), so visual brightness should not be compared directly across epochs without referring to the reported SNR values in `results.json`.

## 2. Full Image-Level Reproduction from Public NOIRLab Archival MEFs

### Step A — Download the Public DECam InstCal MEFs
All 38 calibrated Multi-Extension FITS (`.fits.fz`) files listed in `exposure_manifest.csv` are publicly available via the NSF NOIRLab Astro Data Archive (`https://astroarchive.noirlab.edu/api/retrieve/<md5>/`) under:
- **NOIRLab Proposal `2013A-0351`** (PI: Arjun Dey, COSMOS field; 30 science exposures across `caldat` `2013-02-09` through `2013-02-12`), and
- **NOIRLab Proposal `2012B-0003`** (PI: Joshua Frieman; 8 Full Moon non-detection exposures on `caldat` `2013-02-22`).

Place each night's downloaded `.fits.fz` files into four subdirectories under a local data directory (e.g., `./decam_mef/`):
- `decam_mef/cosmos_20130209_z/` (4 files from `2013-02-10 UTC`)
- `decam_mef/cosmos_20130210_i/` (6 files from `2013-02-11 UTC`)
- `decam_mef/cosmos_20130211_r/` (12 files from `2013-02-12 UTC`)
- `decam_mef/cosmos_20130212_i/` (8 files from `2013-02-13 UTC`)
- Optional: `decam_mef/cosmos_20130222_i/` (8 Full Moon non-detection files from `2013-02-23 UTC`)

Verify file integrity against the `md5` column in `exposure_manifest.csv`.

### Step B — Run Candidate Extraction, Gaia DR3 Anchoring, and Controls

```bash
python3 findings/code/decam-cosmos-kbo1/extract_candidate.py \
  --data-dir ./decam_mef \
  --out-dir ./repro_out \
  --run-controls \
  --build-cutouts-dir ./repro_cutouts
```

This runs entirely on CPU (`0%` GPU), queries ESA Gaia DR3 TAP for public field stars around `(150.00°, +2.045°)` for per-CCD astrometric anchoring, reproduces `exposure_manifest.csv`, `measurements.csv`, `astrometry.psv`, `astrometry_mpc80.txt`, the 5 synchronized `512×512` WebP cutouts, decoupled-template checks, 64 null-velocity controls, 25 scrambled-timestamp permutations, 25 random blank-sky patches, and 50 raw-pixel synthetic PSF injections.

## 3. IAU MPC Archival Reporting Procedure for W84 (DECam)

Before submitting `astrometry.psv` to the IAU Minor Planet Center:
1. Per MPC **Singletons and Archival Observations Committee (SARC)** policy (`https://docs.minorplanetcenter.net/mpc-ops-docs/data-and-services/sarc/`), third-party archival submissions from **DECam (`W84`)** should first be coordinated with the designated SARC point-of-contact for `W84` (**Tyler Linder**).
2. Confirm with SARC/MPC:
   - Whether a dedicated archival `W84` program code should be assigned (per MPC's evolving post-August-2025 program-code policy), and
   - How `# observers` should be formatted for `2013A-0351` (FITS headers record `OBSERVER = 'Dey, Atlee, Smith'` on 2013-02-10/11 and `'Dey, Atlee'` on 2013-02-12/13; verified individuals include `A. Dey` and `D. W. Atlee`, while `Smith`'s full initial is not specified in the FITS header).
3. Validate `astrometry.psv` against MPC's official PSV validator (`https://minorplanetcenter.net/submit_psv_test`) immediately prior to official submission.
