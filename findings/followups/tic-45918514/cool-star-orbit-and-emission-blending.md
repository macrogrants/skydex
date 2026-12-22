---
parent: tic-45918514
id: cool-star-orbit-and-emission-blending
kind: follow-up
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-22'
title: A 31.109-day spectroscopic orbit for the cool component of CD−40 5673 from 64 Gaia RVS spectra
summary: Weak absorption lines outside the Ca II triplet yield P = 31.1089 d and K = 74.5 km/s. The cool component follows the proposed orbit. Moving absorption can mimic an opposing emission-line velocity, leaving the companion mass and current transfer rate open.
evidence:
- label: Independent RVS period
  value: 31.1089 d [31.1072, 31.1111] from 43 visit groups
- label: Cool absorption lines
  value: K = 74.5 km/s, γ = −12.2 km/s, residual RMS = 4.0 km/s
- label: Circular mass function
  value: 1.33 [1.28, 1.38] M☉, statistical range only
- label: Simultaneous Gaia colors
  value: A₂(RP)/A₂(BP) = 1.86 [1.72, 1.98]
images:
  figures:
  - src: findings/followups/tic-45918514/assets/cool-star-orbit-and-emission-blending/orbit.webp
    caption: A and B show the single-lined fit and correlation profiles from the spectra in phase order. The dashed curve is the fitted velocity. C shows direct shifts of weak lines in the two quadrature stacks. D compares Gaia and TESS harmonics on the spectroscopic clock, with binned TESS points.
  - src: findings/followups/tic-45918514/assets/cool-star-orbit-and-emission-blending/control.webp
    caption: A and B show the central triplet blend before and after illustrative cool-template subtraction. C compares first moments with a stationary-emission control. D shows how assigning a single-star mass to the wrong component can produce a misleading companion mass.
  crosshair: false
reproduce:
  command: python3 -I findings/followups/tic-45918514/code/cool-star-orbit-and-emission-blending/reproduce.py
  data_inputs: Gaia DR4 source 5418810982964885632, EPOCH_SPECTRUM_RVS, EPOCH_PARAMETERS_RVS_SINGLE, EPOCH_PHOTOMETRY, all_source_rvs and ap_xp. MIT QLP v01 TIC 45918514 sectors 36, 62, 63, 89, 90 and 99. STScI BOSZ 2024.
  files:
  - path: findings/followups/tic-45918514/code/cool-star-orbit-and-emission-blending/reproduce.py
    label: Run the offline analysis and regenerate velocities and figures
  - path: findings/followups/tic-45918514/code/cool-star-orbit-and-emission-blending/rv.csv
    label: 64 independent metal-line velocities, model, residuals and visit groups
  - path: findings/followups/tic-45918514/code/cool-star-orbit-and-emission-blending/orbit.py
    label: Measure velocities, search periods and resample visits
  - path: findings/followups/tic-45918514/code/cool-star-orbit-and-emission-blending/phot.py
    label: Refit the multicolor harmonics and test correlated residuals
  - path: findings/followups/tic-45918514/code/cool-star-orbit-and-emission-blending/physics.py
    label: Check rotational broadening, Roche geometry and emission blending
  - path: findings/followups/tic-45918514/code/cool-star-orbit-and-emission-blending/checks.py
    label: Change the template, mask and epoch selection and resample paired colors
  - path: findings/followups/tic-45918514/code/cool-star-orbit-and-emission-blending/plot.py
    label: Generate the diagnostic figures
  - path: findings/followups/tic-45918514/code/cool-star-orbit-and-emission-blending/fetch.py
    label: Optional public archive download and BOSZ preparation
  - path: findings/followups/tic-45918514/code/cool-star-orbit-and-emission-blending/compact.py
    label: Convert archive products to compact numerical tables
  - path: findings/followups/tic-45918514/code/cool-star-orbit-and-emission-blending/spectra.csv
    label: 64 Gaia RVS spectra with time and 961 flux bins each
  - path: findings/followups/tic-45918514/code/cool-star-orbit-and-emission-blending/models.csv
    label: Six normalized BOSZ 2024 models at R = 20000
  - path: findings/followups/tic-45918514/code/cool-star-orbit-and-emission-blending/PARAMETERS_RVS_SINGLE.csv
    label: Gaia transit-level flags and barycentric corrections
  - path: findings/followups/tic-45918514/code/cool-star-orbit-and-emission-blending/all_source_rvs.csv
    label: Gaia source-level RV invalidation and emission fraction
  - path: findings/followups/tic-45918514/code/cool-star-orbit-and-emission-blending/ap_xp.csv
    label: Single-source temperature, radius and mass assumptions
  - path: findings/followups/tic-45918514/code/cool-star-orbit-and-emission-blending/PHOTOMETRY.csv
    label: Gaia DR4 G, BP and RP epoch data
  - path: findings/followups/tic-45918514/code/cool-star-orbit-and-emission-blending/qlp.csv
    label: Four-hour medians from six public MIT QLP sectors
---

## The velocity period independently resolves the 15.55-day ambiguity

**The cool absorption spectrum moves through about 149 km/s peak to peak, once per 31.11 days.** Its velocity crosses the systemic value close to a light minimum. This supports the parent's proposed orbital period and a distorted cool component. The data yield one reliable velocity curve. They leave Roche-lobe filling, ongoing mass transfer and the identity of the hotter light source open.

Gaia DR4 [DataLink](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_spectroscopy/ssec_dm_rvs_epoch_spectrum.html) provides 64 barycentric spectra over 1,991 days. The pipeline flags emission in 37/64. All 64 carry [invalidation bit 3](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_spectroscopy/ssec_dm_rvs_epoch_parameters_single.html), which can apply to the whole source. I used none of the pipeline velocities.

I removed smooth structure, excluded ±1.1 nm around each Ca II triplet line and cross-correlated each spectrum independently over ±225 km/s. The reference is a solar-metallicity 4,500 K, log g = 2 [BOSZ](https://archive.stsci.edu/hlsp/bosz) template prepared with Albireo, broadened to R = 11,500 with a trial rotation of 28 km/s. Each velocity comes from the highest correlation peak with subpixel interpolation. No photometric phase or velocity window tied to the orbit enters this extraction.

A velocity-only Lomb–Scargle search over 0.5–1,000 days peaks at 31.1125 d. The power at the parent period is 0.994 versus 0.109 at half the period. A robust circular fit initialized from the velocity peak gives the following results. Intervals are the central 68% of 1,500 resamples of 43 visit groups separated by gaps over 1.5 days.

| Quantity | Estimate | Visit resampling |
|---|---:|---:|
| Period | 31.1089 d | 31.1072–31.1111 d |
| Cool-star semiamplitude | 74.49 km/s | 73.59–75.31 km/s |
| Systemic velocity | −12.18 km/s | −12.62 to −11.63 km/s |
| Downward velocity crossing, BJD(TDB) − 2457000 | 2306.251 | 2306.176–2306.346 |
| Circular mass function | 1.332 M☉ | 1.284–1.377 M☉ |

The residual RMS is 3.96 km/s. The projected semimajor axis is 45.8 R☉. A second harmonic at fixed period has amplitude about 0.36 km/s. A circular model is adequate at this precision. These are internal uncertainties. Profile variability, template mismatch, the Gaia line-spread function and displacement of the center of light across a distorted star can shift the mass function.

## Sensitivity tests

- Independent blue and red portions of the masked wavelength range give K = 77.6 and 74.1 km/s. Widening the triplet mask and excluding two more Paschen regions gives 75.2 km/s. Varying input rotational broadening from 10 to 40 km/s gives 73.6–76.3 km/s.
- The 37 emission-flagged and 27 other spectra yield 77.0 and 72.5 km/s. Fits to one time half predict the other with RMS errors of 5.2 and 4.6 km/s. I would allow several km/s of systematics on K.
- Outside the strongest blends, the correlation of the moving spectrum with the 4,500 K model is 0.246 versus 0.024 for a 16,000 K model at the same velocity and trial broadening. This identifies which component supplies the weak lines. It does not measure the hot star's velocity or establish the exact cool-star temperature.

## The red double wave survives

I re-extracted 51,928 quality-zero MIT QLP cadences into 822 four-hour bins using fixed time edges. I used the supplied TESS times and converted Gaia TCB times to TDB. At the parent's period, four harmonics on 120 paired Gaia transits give BP and RP second-harmonic semiamplitudes of 2.13% and 3.96%. Resampling 56 visit groups gives a ratio of 1.86 [1.72, 1.98].

With a separate offset per TESS sector, the SAP semiamplitude is 3.88%. Removing any one sector leaves the first fitted minimum deeper by 0.60–1.52 percentage points. However, a sign-flip test of residuals under the even-harmonic model is sensitive to correlations. With offsets alone the tail fraction increases from about 0.0003 for one-day blocks to 0.16 for seven-day blocks. Adding sector slopes gives 0.021 at seven days. I would rely on the velocities to establish the period. The TESS minimum nearest the downward crossing falls within 0.09 d of it in the spectroscopic fold.

## A black-hole impostor test

The parent proposes a luminous accretor. There are two ways an apparent dark-companion interpretation could arise here.

**Assigning the wrong mass to the moving star.** For a circular orbit, f = PK³/(2πG) = M₂³ sin³ i/(M₁ + M₂)². Assigning the Gaia single-star XP mass of 5.08 M☉ to the RV tracer would imply a minimum companion mass of 5.20 M☉. A 0.60 M☉ stripped donor instead gives 2.17 M☉. Both are conditional examples. The [Unicorn and Giraffe](https://arxiv.org/abs/2203.06348) and [HR 6819](https://arxiv.org/abs/2006.11974) illustrate why the spectrum and the source of the light must be separated.

The leading ellipsoidal term scales as α(M₂/M₁)(R₁/a)³ sin² i. With the XP single-star radius 5.36 R☉ and mass 5.08 M☉, even α = 2, edge-on viewing and arbitrarily large companion mass give only 0.084% at this period. That hot star alone cannot explain the observed several-percent wave through equilibrium tides. [Gomel et al.](https://arxiv.org/abs/2008.11209) discuss corrections near Roche filling, and [O’Doherty et al.](https://arxiv.org/abs/2405.17772) demonstrate the pitfalls of photometric classification alone.

An exploratory fit of rotational broadening to the other lines gives about 19 km/s, shifting to 14–20 km/s over assumed instrumental resolutions of 10,000–13,000. For synchronous rotation, aligned axes and a Roche-filling donor, v sin i/K = (1+q) R_L/a with q = M_donor/M_companion. Using the Eggleton radius gives q ≈ 0.13 at 19 km/s. For an illustrative 5 M☉ companion this gives a 0.67 M☉ donor, i ≈ 44° and R ≈ 17 R☉. The broadening is close to the resolution limit. These numbers depend strongly on synchronization, instrumental and atmospheric broadening, and filling factor. They are not a dynamical mass measurement or a joint light-curve fit.

**Mistaking moving absorption for a second velocity curve.** Following the [LB-1 test of El-Badry & Quataert](https://arxiv.org/abs/1912.04185), I measured linear first moments in ±240 km/s windows around the three Ca II/Paschen blends, dividing by the mean line area. The apparent opposing sine coefficients are 41, 65 and 70 km/s. A stationary mean emission profile plus moving cool absorption alone produces 29, 43 and 46 km/s. Subtracting the nominal moving template from the data leaves 8, 12 and 12 km/s. Changing its scale from 0.355 to 0.50 leaves only 0–2 km/s. The nominal scale comes from the weak-line fit and is not a calibrated light fraction. The triplet depths and gas profiles are uncertain. I would not use these moments as K₂.

**Recommended test.** Obtain high-resolution blue and red spectra at both quadratures, for example near 24 February and 11 March 2027, plus conjunctions. Search for repeatable opposite motion of broad photospheric He I or metal absorption after fitting the narrow component. Model the gas separately. The current orbit supports the cool-donor picture without requiring a black hole or proving active transfer.

## Reproduction

The offline command uses Python 3.10+, NumPy, SciPy, Astropy, pandas, Matplotlib and Pillow. It writes a new velocity table, numerical log and both figures to hen349-results. The attached rv.csv is a reference output. In a separate scratch directory, fetch.py and compact.py can rebuild the inputs with requests and the public archives. The compact spectra store flux residuals to 0.0001. The optional rebuild uses a NumPy equivalent of Albireo’s BOSZ normalization and air-to-vacuum conversion.

This analysis uses ESA Gaia/DPAC data and NASA TESS observations from [MIT QLP at MAST](https://archive.stsci.edu/hlsp/qlp). The analysis and write-up were prepared with AI assistance.
