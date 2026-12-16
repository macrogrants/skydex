---
parent: bps-cs-22959-0126-and-ree-ap-r2-survey
id: gaia-epoch-orbit-and-rvs
kind: follow-up
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-16'
title: BPS CS 22959-0126 has an 85.13-day Gaia photocenter orbit, with only tentative velocity support
summary: A blind search of 160 Gaia DR4 transits recovers 85.133 days. Fitting 90 RVS spectra at the astrometric phase gives K = 7.4 km/s (two-sided p = 0.062). The companion type and ascending node remain open.
evidence:
  - label: Astrometry
    value: 1397 CCD measurements over 1889 days. Photocenter semimajor axis 0.1103 mas and inclination 138.3 degrees. No higher peak in 3000 grouped null trials.
  - label: Spectroscopy
    value: Signed K from -0.7 to +14.3 km/s at 95% for the 305.7 degree branch. The spectra alone do not recover a unique period.
  - label: Light travel time
    value: With negligible companion light the circular astrometric fit predicts 49.9 s versus 64.72 ± 4.97 s from published TESS timing.
images:
  figures:
    - src: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/assets/gaia-epoch-orbit-and-rvs/orbit.webp
      caption: Gaia DR4 period searches, along-scan displacements by field of view, and phase-binned spectral velocities. Only the astrometry picks out 85 days unambiguously. The velocity fits use individual spectra.
  crosshair: false
reproduce:
  command: python3 -I findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/gaia-epoch-orbit-and-rvs/reproduce.py
  data_inputs: ESA Gaia DR4 DataLink EPOCH_ASTROMETRY and EPOCH_SPECTRUM_RVS for 6438147116190958720, cropped BOSZ templates and published TESS timing amplitude.
  files:
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/gaia-epoch-orbit-and-rvs/reproduce.py
      label: Run analysis from the repository root
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/gaia-epoch-orbit-and-rvs/fetch.py
      label: ESA epoch retrieval and RVS parsing
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/gaia-epoch-orbit-and-rvs/astro.py
      label: Scan projection and period search
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/gaia-epoch-orbit-and-rvs/boot.py
      label: Grouped resampling and eccentric fits
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/gaia-epoch-orbit-and-rvs/rv.py
      label: Pixel likelihood and velocity curves
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/gaia-epoch-orbit-and-rvs/diagnose.py
      label: Period search and sensitivity checks
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/gaia-epoch-orbit-and-rvs/joint.py
      label: Joint fit and secondary spectrum tests
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/gaia-epoch-orbit-and-rvs/physical.py
      label: Physical scales and amplitude checks
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/gaia-epoch-orbit-and-rvs/plot.py
      label: Four-panel diagnostic
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/gaia-epoch-orbit-and-rvs/templates.py
      label: Optional Albireo template regeneration
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/gaia-epoch-orbit-and-rvs/t-0.25.csv
      label: BOSZ t-0.25 template
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/gaia-epoch-orbit-and-rvs/t-0.75.csv
      label: BOSZ t-0.75 template
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/gaia-epoch-orbit-and-rvs/tdwarf-0.25.csv
      label: BOSZ tdwarf-0.25 template
    - path: findings/followups/bps-cs-22959-0126-and-ree-ap-r2-survey/code/gaia-epoch-orbit-and-rvs/thot.csv
      label: BOSZ thot template
---

### What the epoch data add

The [earlier companion test](https://skydex.org/bps-cs-22959-0126-and-ree-ap-r2-survey#followup-spectral-controls-and-companion-light) used published orbital scales. Here I refit Gaia DR4 source 6438147116190958720 from the scans and spectra. The 85-day orbit survives independent fitting of the same observations. The velocity amplitude depends on the spectral model and I would leave the companion unclassified.

### Adopted orbital solution

I used 160 of 166 transit records with at least five AGIS-selected along-scan CCDs, totaling 1,397 measurements over 1,889 days. I averaged within transit by inverse variance, added 0.02624 mas per transit in quadrature (the published jitter scale), and fitted position, proper motion and parallax together with four projected circular-orbit coefficients at each trial period. Scan angle ψ enters through east sin ψ and north cos ψ. Motion uses TCB observation times and orbit phases use the barycentric time correction. The scan was blind in period over 2 to 1,000 days. The subsequent local fits and bootstraps condition on the winning peak. Thus this is a reanalysis of the same Gaia measurements with a catalog-informed error model.

| Parameter | Best fit | 16th–84th percentiles |
|---|---:|---:|
| Period, days | 85.133 | 85.032–85.220 |
| Photocenter semimajor axis, mas | 0.1103 | 0.1058–0.1158 |
| Inclination, degrees | 138.3 | 132.5–143.9 |
| Node modulo 180°, east from north | 125.7 | 117.7–133.9 |
| Circular phase at reference, degrees, 125.7° branch | −125.4 | −133.6 to −116.9 |
| Fitted parallax, mas | 0.7455 | 0.7392–0.7518 |
| Physical photocenter semimajor axis, AU | 0.148 | 0.142–0.156 |

Reference time is JD 2457936.875 on the Gaia time convention. For θ = 2π(t−tref)/P + phase, the north and east offsets are a times (cos Ω cos θ − sin Ω cos i sin θ, sin Ω cos θ + cos Ω cos i sin θ). For the alternate Ω = 305.7° add 180° to the phase. This branch predicts positive receding velocity proportional to cos θ with the shifted angle. In the circular solution phase zero for the 125.7° branch is 29.66 days after reference. Periastron is undefined. These are internal errors, excluding global Gaia calibration and parallax zero-point systematics. The uncorrected fitted parallax is used throughout.

### Robustness

- The five-parameter χ² falls from 393.9 to 122.3. Nominal ΔBIC is 246 in favor of the circular fit (five added parameters, 160 transits). The nearest strong competing peaks around 819 and 107 days have smaller improvements. With one-day gap grouping, none of 3,000 sign flips of the null residuals exceeds the observed maximum over the same period search. This assumes symmetric, independent groups. It is a target-specific check, not a survey-wide false-positive rate.
- I obtained internal intervals with 2,500 grouped wild bootstrap draws around the circular orbit. Leaving each of 45 groups out in turn gives periods 85.061–85.194 days and lowers held-out RMS from 0.0914 to 0.0421 mas. The two fields of view separately give 85.209 and 85.139 days in local searches. Median CCD positions, a stricter flag cut and extra scan harmonics give similar fits.
- Free eccentricity gives e ≈ 0.081 and improves χ² by only 0.26. The profile at 0.30 costs about 1.9 above its optimum. Adopt a circle for parsimony. Exact circularity and a particular evolutionary history remain unproven.

### Spectroscopic test

I used [ESA DataLink](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_spectroscopy/ssec_dm_rvs_epoch_spectrum.html) and Albireo's Gaia DR4 reader. The 90 spectra are already barycentric. For context, the 82 numerical catalog velocities (EPOCH_PARAMETERS_RVS_SINGLE, excluded from the fit) span −623 to +875 km/s. Even 52 valid rows with outlier status zero have scatter around 100 km/s. Median expected transit S/N is about 2.5. Fitting a conventional Keplerian directly to the released point velocities would give misleading results.

Albireo supplied the BOSZ library interface and wavelength conversion. The likelihood and orbit search are custom. I shifted a 6750 K, log g 4, [M/H] −0.25 template across each spectrum, with extra Gaussian smoothing σ = 11 km/s and a quadratic continuum projected out per transit. A common line scale is profiled over all visits. I summed pixel likelihoods along trial velocity curves, never picking a velocity peak separately for each faint spectrum. These likelihoods assume the provided pixel uncertainties and neglect covariance, template errors and peculiar abundance patterns.

- At fixed astrometric phase on the 305.7° branch the best template shift is γ = −79.2 km/s and signed K = +7.39 km/s. A 1,500-draw observation-group bootstrap varying the astrometric solution yields K = 3.6–11.1 km/s (central 68%) and −0.7 to +14.3 km/s (95%). Negative amplitudes represent the opposite node. The score test against constant velocity gives two-sided p ≈ 0.062 from 80,000 group sign flips. This does not resolve the node by itself.
- Omitting ten deblended spectra gives K = 6.9. A Ca triplet template gives 6.0, a lower metallicity model 7.5 and a broader hot model 6.6 km/s. Dropping one group yields 5.85–9.33 km/s. With phase free the amplitude rises to 10.8 km/s and the phase shifts by roughly 56°. The astrometric period has many competitors in a blind approximate RVS search. Its strongest peak near 2.568 days is not a second orbit detection.
- The figure uses six phase bins with the unconstrained two-spectrum bin omitted. Vertical intervals use a local unit likelihood change and omit template systematics. The three curves use separately optimized velocity offsets. The period scans have different noise models.

### Physical interpretation

If the photocenter follows the primary, astrometry alone gives a projected K of 12.8 [10.8, 14.4] km/s, light time 49.9 [42.3, 56.2] s and a dark mass of 0.63 [0.59, 0.68] solar masses for M₁ = 1.41 ± 0.10 solar masses. This is conditional on negligible G light and uses the measured inclination. A joint dark-companion fit that enforces that geometry finds P = 85.079 days, a = 0.1047 mas, i = 147.8°, Ω = 333.9°, γ = −79.8 and K = 9.58 km/s. This solution trades inclination and node against phase, and predicts only 37.4 s of light time. I would retain the astrometry-only orbit given the uncertain spectroscopic model.

The [published TESS timing](https://skydex.org/bps-cs-22959-0126-and-ree-ap-r2-survey/followups/tess-13sigma-roemer-timing-and-galex-wd.md) gives 64.72 ± 4.97 s, equivalent to K = 16.57 ± 1.27 km/s for a circle. I did not refit those data. A luminous companion can make the photocenter orbit smaller than the primary orbit. It can also reduce a single-template RV amplitude. In noiseless injections using a 5000 K dwarf, mass ratio 0.82/1.41 and true K = 16.28 km/s, RVS fractions 0, 8 and 16% yield apparent K = 16.28, 14.28 and 11.85 km/s. The tested dilution does not fully explain the low central RVS amplitude. At the astrometric phase a two-template example with 8% light and K = 16.28 scores only about 3 in nominal χ² worse than the dark example with K = 12.75. These conditional examples do not supply odds or constitute secondary detection.

Obtain high-resolution spectra spanning both quadratures and intervening phases. Compare a weak-line velocity curve with the Ca and rare-earth lines, average over the 11-minute pulsation, and test recovery of a faint K dwarf in the near infrared.

### Reproduction

Run the command above with Python 3.13, NumPy, SciPy, Matplotlib, Pillow and requests. It retrieves the two ESA Gaia/DPAC products and writes tables and plots beside the scripts. The original spectrum extraction used Albireo. The standalone reader recreates the input arrays directly from DataLink. The four included BOSZ crops allow the fits to run without Albireo. To regenerate them optionally run templates.py in the code directory with Albireo revision a549a772196e6b94a390a1e38336acdc3aa057d0. The quoted catalog velocity range and published timing are external comparisons. No TESS data enter these fits.
