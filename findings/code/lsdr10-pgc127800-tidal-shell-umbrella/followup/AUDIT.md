# PGC 127800 — independent exposure-level validation (2026-12-26)

Independent replication of the published Skydex candidate, not a new discovery claim. Original: https://skydex.org/lsdr10-pgc127800-tidal-shell-umbrella ; original commit https://github.com/macrogrants/skydex/commit/fe43410. Target RA 12.113283°, Dec −59.124091°; pixel scale 0.262 arcsec for coadds. The primary measurement uses prespecified published W/SW sector PA 210–285° and south sector 155–210°; east comparison PA 45–120°. No galaxy-model subtraction is performed in this audit.

## Result: disjoint exposures reproduce the feature

The public [Legacy Survey exposure list](https://www.legacysurvey.org/viewer/data-for-radec/?ra=12.113283&dec=-59.124091&layer=ls-dr10) lists seven distinct r-band DECam exposure IDs overlapping the target. Downloaded all seven; the three later frames have full target coverage within 100 arcsec. The four early frames have CCD-edge truncations and are not included in the primary split. Use 687877/S9 (2017-10-17) and 697936/S27 (2017-11-20) for group A, 797090/N8 (2018-11-28) for group B. All 90 seconds, all program 2012B-0001, separate observing nights and CCDs. These disjoint sets are neither independent instruments nor independent survey calibration pipelines.

| Metric (relative flux, nMgy per reference pixel) | 2017 (2 exposures) | 2018 (1 exposure) |
|---|---:|---:|
| W/SW 2.5 arcsec bin at 60 arcsec | 0.0024913 | 0.0022400 |
| W/SW at 75 arcsec | 0.0032585 | 0.0028917 |
| W/SW at 87.5 arcsec | 0.0006476 | 0.0002059 |
| W/SW 72–82 minus 87–97 arcsec | 0.00184334 | 0.00168959 |
| East same radial contrast | 0.00002758 | 0.00019975 |
| W/SW contrast, 45 arcsec star mask | 0.00144987 | 0.00134573 |
| South 72–82 minus 87–97 arcsec | 0.00194885 | 0.00157329 |

Both split images show a westward arc and southern protrusion, and the W/SW profile rises 30.8% and 29.1% from 60 to 75 arcsec, then falls 80.1% and 92.9% by 87.5 arcsec, respectively. The same five disjoint 15° W/SW sectors have positive rim-minus-outer contrasts in both splits, also with a 45 arcsec foreground-star mask. The contrasts and sector counts are descriptive, not a Gaussian significance or a global false-positive rate. Common mask keeps 80.96% of pixels within 100 arcsec (70.31% with 45 arcsec star mask). The coadd-only independent median radial profiles also show the same general rise and cutoff; the exact published slope −16.1 is not recovered with our different estimator, and no attempt is made to force it.

## Method and limitations

Download the public CP-reduced individual CCD files and data quality maps using the URLs in sources.tsv. WCS-resample each image to a 700 × 700 grid with 0.524 arcsec sampling using bilinear interpolation. Derive each frame's relative photometric scale from 55 coadd-selected compact star apertures (not diffuse shell pixels); this establishes comparable plotting units, not a standalone absolute calibration. Remove an independently robust-fit sky plane from 120–175 arcsec, masking compact features and known stars. Use fixed foreground mask from high-pass compact structure of the LS image and common valid data pixels; not a fully independent blind selection. DQ flags nonzero excluded. The primary mask radius is 30 arcsec around the nearby G≈14.49 star; repeat at 45 arcsec. No host model subtraction. Retain same published angular sectors. The shared mask/photo scale cannot independently introduce a coherent structure in raw flux, but can affect its measured profile. The local sky model, correlated resampling, foreground scattering/cirrus, selection of candidate via 400-galaxy sweep, and alternative astrophysical interpretations still warrant study. No independent-instrument confirmation, global significance, physical association by spectroscopy, unique shell/umbrella classification or exhaustive novelty certification. The cutoff at about 75–80 arcsec corresponds to ~42–45 kpc at the reported 0.559 kpc/arcsec scale. This follow-up records independent checks; the original finding remains a candidate.

Reproduce with Python 3.12, astropy 8.0.3, numpy 2.5.5, scipy 1.17.0 and matplotlib 3.10.8. Download files for each filename in sources.tsv into the working directory; verify SHA-256. Run `python coadd_check.py`, `python split_check.py`, and `python split_mask45.py`. Outputs CSV, JSON, plots and recorded logs. NaN for fully masked radial bins is expected; plot gaps are not zeros. CP exposure IDs and data file hashes retained for provenance. Raw files not included in small bundle (public archive links provided); full original FITS bytes are accessible at the listed URLs. No synthetic images.

Run `python reproduce_followup.py` to obtain and verify the subset of archived inputs required for all five analyses; the historical source manifest also contains unused early frames.
