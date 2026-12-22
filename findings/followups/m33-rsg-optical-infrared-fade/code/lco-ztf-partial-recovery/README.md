# A partial recovery at LGGS J013310.71+302714.9

Wentao Li (@VictorLiwentao), with AI assistance from GPT-Astra 6.3 in analysis, code and drafting. Prepared 2026-12-22 UTC.

## Replay

Work in the directory containing replay.py. Install the pinned analysis libraries with `python3 -m pip install -r requirements.txt` in a clean Python 3.12 environment. For offline analysis of the supplied differential apertures and sampled image stamps run

```sh
export OPENBLAS_NUM_THREADS=1
python3 replay.py
python3 check.py
python3 figure.py
```

For full extraction, first unpack the optional m33-cutouts.zip here, preserving raw/lco and raw/ztf, or let archive.py retrieve the frames online. Run `python3 archive.py` and `python3 extract.py` before the three commands above. The archive script checks SHA-256 of the image data as big-endian float32. It requests fresh LCO links by frame ID and generally fetches tiled FITS rows by HTTP range. Service or pixel changes can preclude a fresh download. The compact offline replay needs no external files.

## Data

* The sample is a targeted subset of accessible visits. manifest.csv fixes every input and archive URL, centered at 23.294458°, +30.454083°. [Las Cumbres Observatory](https://archive-api.lco.global/frames/) provided 157 public level-91 rp and ip frames. Search with covers=POINT(23.294458 30.454083), primary_optical_element=rp or ip, reduction_level=91, limit=100, with additional rp pages ending 2025-02-01, 2023-01-01 and 2020-09-01. Sampling favored long exposures and repeat dates around the low and recovery.
* [IRSA ZTF](https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci) supplied 110 of 124 requested r science cutouts. Fourteen unavailable files are missing observations. Search POS=23.294458,30.454083 and WHERE=filtercode='zr'. Seek clean 30 s images with maglimit ≥19, airmass <2.3 and seeing 1.1–2.4 arcsec. Subsample best-seeing daily field visits by 30-day block with denser sampling from 2025, supplemented in July 2025–July 2026. The exact selection is in the manifest. Neither archive constitutes an exhaustive census.
* controls.csv contains the ESA Gaia DR3 cone within 0.025° of the target. [Hubble Source Catalog v3](https://catalogs.mast.stsci.edu/api/v0.1/hsc/v3/summary.csv?ra=23.294458&dec=30.454083&radius=0.003) supplies the nearest 15 entries in hubble.csv. The blue neighbor LGGS J013310.80+302713.3 at 23.295°, +30.45369444° comes from [Massey et al.](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/AJ/131/2478). alerts.csv holds [ALeRCE detections](https://api.alerce.online/ztf/v1/objects/ZTF19abpgvxa/detections) for the coincident ZTF object. These ancillary catalogs are fixed extracts.

## Measurement choices and checks

The initial objective and subsequent exploratory window choices are in protocol.md and windows.md. Controls have Gaia G from 15 to 19.7, no VARIABLE flag, offsets within ±78 arcsec and ≥7 arcsec separation chosen brightest first. Their positions in arcsec east and north follow target index zero in results/positions.csv. We use a common nominal 4.2 arcsec Gaussian FWHM by smoothing from header seeing, rejecting ten frames outside 1–4.2 arcsec. A median field-star offset corrects local registration. On a 0.5 arcsec grid subtract the median in a 6–9 arcsec annulus, then sum inside 6 arcsec with Gaussian weights of sigma 2 arcsec or 1.1 and 3.5 for checks. apertures.csv stores instrumental magnitudes and pixels.csv stores the central 13×13 samples at 1 arcsec spacing.

Calibrate each archive and band separately with four passes of median field normalization, requiring control scatter below 0.25 mag and coverage ≥40% with a fallback if fewer than five stars meet those limits. Exclude the target from the ensemble and omit each control itself in its last calibration step. Require ≥8 controls, field scatter ≤0.16 mag and finite target magnitude. Of 257 measured images, 187 pass, giving 100 ZTF r, 43 LCO r′ and 32 LCO i′ series-nights. Compare medians of nightly medians. Include controls measured on at least two nights and at least half the nights in each window. These stars are local checks with different colors and magnitudes. Their ranks do not supply event probabilities.

In results/changes.csv, change means later minus earlier magnitude, so negative values indicate brightening. lo and hi are 2.5 and 97.5 percentiles from 4,000 independent resamples of nights in each window. Strict scatter, camera, field, alternate-night and aperture tests assess sensitivity. For difference images subtract median stacks of normalized nightly images and fit a Gaussian plus a tilted plane within radius √32 arcsec. Compare fixed sigma 1.9 arcsec centered at the target and at the neighbor. In centroids.csv, subset 0 uses all nights, 1 and 2 use alternating nights in each window. No astrometric error model is implied. The two-night early i′ comparison has a 2.34 arcsec offset and four larger control changes, so its attribution is poor.
