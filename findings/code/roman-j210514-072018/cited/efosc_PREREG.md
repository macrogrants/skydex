# PREREG — EFOSC2 redshift of the host of Roman J210514.06-072018.9 (SDSS J210514.07-072019.0)

Written 2026-12-21, before any redshift was measured from the new reduction.
What was already known when this was written: the earlier quick-look (`<analysis>/efosc_J2105-0720_*`) found no line above 4σ and no stable cross-correlation peak; spikes at 5240, 5800 and 8900 Å in that quick-look are cosmic rays.
Nothing in this file may be changed after the first redshift run. Any later change is added below a dated "AMENDMENT" line with its reason, and results are reported both ways.

## Data and setup (fixed)
- Science: `EFOSC.2024-09-11T02:40:39.902` (2000 s, Gr#13, slit#1.0, ESO programme 113.26B6.002). Only one science exposure exists.
- Calibrations: 3 zero-second frames (DARK, 0 s) as bias; 5 Gr#13 slit#1.0 dome flats (3 local + 2 fetched) of 2024-09-10; HeAr arc `EFOSC.2024-09-10T15:52:28.329` (and `15:18:27.372` as a check); flux standard `EFOSC.2024-09-09T23:36:49.062` from the ESO calSelector association (another night; used for relative response only).

## Template set (fixed before any fit)
- SDSS DR2 galaxy templates spDR2-023, 024, 025, 026, 027, 028 (all six galaxy templates). No template is added or dropped after seeing results.
- Cross-correlation uses eigen-row 0 of each template. The χ²(z) fit uses all eigen-rows of each template plus a multiplicative-free additive Legendre polynomial of order 4 (fixed), fit by linear least squares.
- Search range z = 0.05–1.20, step 0.0002.

## Masks (fixed)
- Telluric bands: 6860–6930 Å (B), 7580–7700 Å (A), 7150–7350 Å (H2O), 8130–8350 Å (H2O), 8950–9250 Å (H2O).
- Sky-line residuals: ±1.0 resolution FWHM around [OI] 5577.34, 5889.95/5895.92 (Na D sky), 6300.30, 6363.78 Å, and any sky pixel whose sky flux is above the 95th percentile of the smoothed sky.
- Pixels flagged as cosmic ray or bad column, and pixels below 3700 Å or above 9250 Å.

## Measurements
1. Individual features, each fit with a Gaussian (absorption or emission) on a local linear continuum, centre free within ±0.03 in z of the χ²/xcorr trial, width tied to the instrumental resolution measured from the arc (free up to 3× for emission). Features: [OII] 3727 (doublet as one), Ca II K 3933.7, Ca II H 3968.5, Hδ 4101.7, G band 4304, Hγ 4340.5, Hβ 4861.3, [OIII] 4958.9/5006.8, Mg b 5175, Na D 5892.5; and the D4000 break (Balogh narrow definition) as a z-dependent amplitude.
2. Significance of a feature = fitted amplitude / its error, where the error comes from the propagated variance scaled by the reduced χ² of the residuals in a ±150 Å window (never scaled below 1).
3. Cross-correlation: Tonry & Davis (1979) r value of the highest peak.
4. χ²(z) minimum, its 1σ interval from Δχ² = 1 after rescaling χ² so that χ²_min/dof = 1, and Δχ² between the best z in [0.40, 0.53] and the best z in [0.55, 0.59].

## What counts as a SECURE host redshift
Either (A) or (B), and in both cases (C):
- (A) at least 2 independent features at ≥ 3σ each, consistent within Δz ≤ 0.002, at least one of them not Ca II H or K (H and K together count as 2 features only if each is ≥ 3σ). No counted feature may lie within ±1 FWHM of a masked sky line, in a telluric band, or on a CR/bad pixel.
- (B) a cross-correlation peak with r > 5 whose z agrees within 0.002 with at least one ≥ 3σ feature, and the same peak (±0.002) is the global χ²(z) minimum.
- (C) validation passed: (i) the star on the slit gives |z| < 0.001 with the same pipeline; (ii) at least one known-redshift object from the same programme/night gives its published z within 0.01 (QSO broad lines) — or within 0.002 for a narrow-line/absorption galaxy; (iii) a fake line injected into the host spectrum at the expected strength (see below) is recovered at ≥ 3σ in ≥ 80 % of 50 random placements over 5500–8800 Å avoiding masks, and fake lines at 0 strength give ≥ 3σ in ≤ 5 % (false-alarm check).
- Expected injected strength: [OII] 3727 with rest EW = 10 Å (a typical star-forming disk); absorption Ca II K with rest EW = 5 Å.

## TENTATIVE
- One feature ≥ 3σ plus a cross-correlation peak with 3 < r ≤ 5 at the same z (±0.002), or (A)/(B) met but (C) failed. Reported as "tentative", never as a redshift.

## If nothing reaches the bar
Report "no secure redshift", plus: the top 3 cross-correlation peaks (z, r); the χ²(z) curve and the Δχ² between [0.40, 0.53] and [0.55, 0.59] labelled "not a measurement"; 3σ upper limits on [OII] 3727 flux (counts, relative) and rest EW over z = 0.40–0.65; the continuum S/N per pixel.

## Arc piece (NW knot, SDSS J210514.01-072017.4)
Two-profile fit along the slit, positions fixed by the 1.65" offset projected on PA 151.5° and the measured trace of the host; widths fixed to the seeing profile measured on the star. Same feature list and the same bar, applied separately. An emission line in the knot at a different z from the host would be reported as a candidate only.

## Hard rules
- A cosmic ray or detector feature is never a line: any counted feature must be present in both halves of the slit-profile (two independent spatial half-apertures) at consistent strength (within 2σ) and must not be a ≤ 2-pixel spike in the 2D frame.
- No redshift from one feature.
- Every number reported comes from `<analysis>/results.json`, written by a script.

## AMENDMENT 2026-12-21 (before any redshift run; after reduction, extraction and the response were built)
1. **Which trace is the host.** The acquisition image, fitted to 42 Gaia DR3 stars (rms 0.11"), puts the host at raw column 550 and the NW knot at 543 on the slit row; the trace at column ~620 is the wings of a G = 14.46 star 3.3" off the slit plus a G = 19.6 star 1.4" off it. So the host is the trace at column ~544, not the one at ~620 used by the earlier quick-look. The ~620 trace becomes the "star on the slit" for validation (i).
2. **Star validation tolerance.** Starlight from stars off the slit enters near one slit edge, which can shift its wavelengths by up to about half a slit width (~1 px, ~0.001 in z). Test (i) is kept at |z| < 0.001 as written. If it fails only by that margin, the result is reported with this caveat and the QSO test (ii) is the deciding check of the wavelength scale.
3. **Meaning of "χ²(z) minimum".** The SDSS templates start at 3500 Å rest (3000 Å for 028), so the set of usable pixels changes with z. The statistic is therefore Δχ²_T(z) = χ²(polynomial only) − χ²(template + polynomial), computed on the same pixels at each z. "χ² minimum" means the maximum of Δχ²_T. The 1σ interval is where Δχ²_T drops by 1 after rescaling by the reduced χ² at the peak. The [0.40, 0.53] vs [0.55, 0.59] comparison uses the best Δχ²_T in each range.
4. **Wavelength frame.** Observed wavelengths are in air (HeAr arc). They are converted to vacuum before any comparison with SDSS templates or rest wavelengths (vacuum).
5. **Local background.** A local linear background (offsets −32…−16 and +16…+34 px from the host trace) is subtracted before extraction, to remove the wings of the G = 14.46 star.

## AMENDMENT 2 2026-12-21 (found on the QSO validation frame J0230-0704, before any host redshift run)
The template + polynomial fit allowed a negative weight on the mean template (eigen-row 0), so an inverted QSO template fitted absorption troughs and gave z = 1.877 instead of 2.005. From now on, a trial z where the eigen-row-0 weight is ≤ 0 gets Δχ²_T = 0. This applies equally to the validation objects and to the host.
