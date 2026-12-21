---
parent: tyc-901-644-1-dark-companion-uv
id: joint-mass-light-and-rvs-forecast
kind: correction
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-21'
title: TYC 901-644-1 needs a joint mass and light test for the proposed white-dwarf pair
summary: A refit of 57 Gaia transits and 31 RVS spectra confirms the eccentric orbit. The proposed pair cannot be assessed at the marginal 1.06 solar mass estimate. With the parent UV assumptions the equal-mass pair fits the orbit best near 1.17 solar masses.
evidence:
- label: Mass and light correlation
  value: r = 0.959 in catalogue covariance draws
- label: Joint epoch refit
  value: P = 1757.1 d, e = 0.7710, K = 20.41 ± 0.74 km/s
- label: Predicted velocity extrema
  value: +34 km/s in early Dec 2028 and −7 km/s in late Mar 2029
images:
  figures:
  - src: findings/followups/tyc-901-644-1-dark-companion-uv/assets/joint-mass-light-and-rvs-forecast/audit.webp
    caption: A and B compare the joint epoch fit with Gaia positions and velocities measured from spectra. In C the blue density shows unconstrained catalogue draws, including formal negative light fractions. The red cross marks the fixed-mass pair example. D shows the central 68% model interval and both velocity extrema.
  crosshair: false
reproduce:
  command: python3 -I findings/followups/tyc-901-644-1-dark-companion-uv/code/joint-mass-light-and-rvs-forecast/reproduce.py
  data_inputs: ESA Gaia DR4 EPOCH_ASTROMETRY, EPOCH_SPECTRUM_RVS, EPOCH_PARAMETERS_RVS_SINGLE and AstroSpectroSB1 covariance, STScI BOSZ 2024, parent GALEX residuals, primary mass calibration and Montréal DA table.
  files:
  - path: findings/followups/tyc-901-644-1-dark-companion-uv/code/joint-mass-light-and-rvs-forecast/reproduce.py
    label: Start the offline audit (reproduce.py)
  - path: findings/followups/tyc-901-644-1-dark-companion-uv/code/joint-mass-light-and-rvs-forecast/ASTROMETRY.csv
    label: Gaia DR4 CCD astrometry (ASTROMETRY.csv)
  - path: findings/followups/tyc-901-644-1-dark-companion-uv/code/joint-mass-light-and-rvs-forecast/PARAMETERS_RVS_SINGLE.csv
    label: Gaia DR4 velocity catalogue cross-check (PARAMETERS_RVS_SINGLE.csv)
  - path: findings/followups/tyc-901-644-1-dark-companion-uv/code/joint-mass-light-and-rvs-forecast/constraints.py
    label: Profile the joint mass and light constraints (constraints.py)
  - path: findings/followups/tyc-901-644-1-dark-companion-uv/code/joint-mass-light-and-rvs-forecast/dynamics.py
    label: Astrometric and spectroscopic fits and covariance draws (dynamics.py)
  - path: findings/followups/tyc-901-644-1-dark-companion-uv/code/joint-mass-light-and-rvs-forecast/extract.py
    label: BOSZ velocity extraction (extract.py)
  - path: findings/followups/tyc-901-644-1-dark-companion-uv/code/joint-mass-light-and-rvs-forecast/fetch.py
    label: Optional Gaia DataLink refresh (fetch.py)
  - path: findings/followups/tyc-901-644-1-dark-companion-uv/code/joint-mass-light-and-rvs-forecast/forecast.csv
    label: Daily barycentric RV predictions for Nov 2028 through Apr 2029 (forecast.csv)
  - path: findings/followups/tyc-901-644-1-dark-companion-uv/code/joint-mass-light-and-rvs-forecast/forecast.py
    label: Joint orbital fit and ephemeris (forecast.py)
  - path: findings/followups/tyc-901-644-1-dark-companion-uv/code/joint-mass-light-and-rvs-forecast/joint.py
    label: Photocentre and white-dwarf consistency tests (joint.py)
  - path: findings/followups/tyc-901-644-1-dark-companion-uv/code/joint-mass-light-and-rvs-forecast/make_template.py
    label: Optional Albireo BOSZ template preparation (make_template.py)
  - path: findings/followups/tyc-901-644-1-dark-companion-uv/code/joint-mass-light-and-rvs-forecast/orbit.py
    label: Keplerian basis, CCD selection and Ca triplet fits (orbit.py)
  - path: findings/followups/tyc-901-644-1-dark-companion-uv/code/joint-mass-light-and-rvs-forecast/plot.py
    label: Render diagnostic panels (plot.py)
  - path: findings/followups/tyc-901-644-1-dark-companion-uv/code/joint-mass-light-and-rvs-forecast/spectra1.csv
    label: First 16 Gaia RVS spectra (spectra1.csv)
  - path: findings/followups/tyc-901-644-1-dark-companion-uv/code/joint-mass-light-and-rvs-forecast/spectra2.csv
    label: Remaining 15 Gaia RVS spectra (spectra2.csv)
  - path: findings/followups/tyc-901-644-1-dark-companion-uv/code/joint-mass-light-and-rvs-forecast/template.csv
    label: BOSZ template sampled in vacuum nm (template.csv)
  - path: findings/followups/tyc-901-644-1-dark-companion-uv/code/joint-mass-light-and-rvs-forecast/ultraviolet.py
    label: Montréal DA flux addition (ultraviolet.py)
---

### The mass and the allowed light must come from the same orbit

The high-eccentricity orbit and the large unseen mass survive independent fits. The correction concerns the comparison of a two-white-dwarf model at a fixed 1.063 M☉ with the marginal 1.9% upper limit on companion light. The parent reports that 5.6% of nonnegative light draws reach its faintest pair. That statistic cannot tell us how often the pair fits at that mass.

I sampled the full published AstroSpectroSB1 covariance 120,000 times with a primary mass of 0.628 ± 0.013 M☉, approximating the parent's infrared calibration. Let B be the companion mass fraction and β its fraction of total G flux. For a photocentre on the primary's side, β = B(1 − a₀/a₁), with photocentre and primary semimajor axes in the same units. A larger spectroscopic orbit raises both the inferred mass and β.

* The marginal median companion mass is 1.064 M☉ and the formal median β is −1.22%. Their correlation is **+0.959**.
* Keeping β ≥ 0 gives a 95th percentile of 1.89% and shifts the median mass to 1.129 M☉.
* Draws with β between 1.8% and 2.0% give **1.177 M☉** (central 68% interval 1.162–1.192). These are conditional summaries of Gaussian draws, without population priors.

### Which ultraviolet models remain possible?

I used the parent's residual absolute magnitudes NUV = 12.105 and FUV = 13.839, its parallax bias correction, and its Montréal hydrogen-atmosphere grid. I added fluxes in each band and divided model G flux by the **observed total** G flux. For a pair I solved for both temperatures at each trial mass. For a single heavy white dwarf I matched the far-UV and assigned the remaining near-UV to the primary. I then minimized the squared distance from the catalogue orbit in its Gaussian covariance, allowing the primary mass to vary with the stated uncertainty and enforcing each light curve β(M₂). The same Gaia data enter the epoch check below, so I did not add its likelihood again.

| Light prescription | Best total companion mass (M☉) | β | K (km/s) | Orbital and primary-mass χ² cost |
|---|---:|---:|---:|---:|
| Zero light, dynamical reference | 1.107 | 0 | 20.28 | 0.85 |
| One DA matched to FUV | 1.122 | 0.40% | 20.40 | 1.51 |
| Two equal-mass DAs | 1.174 | 1.79% | 20.83 | 5.25 |
| Two DAs, one at 0.40 M☉ | 1.176 | 1.86% | 20.85 | 5.48 |

Holding the equal pair at 1.063 M☉ instead gives 1.88% light and a cost of 65.9. That conflict applies to the fixed example only. **A heavier pair remains possible.** The costs omit any penalty for the unusual UV output required of the primary in the single-DA case. They are neither odds nor a determination of the number of white dwarfs.

A complementary prediction starts with the photocentre, before using the measured K as a constraint. The equal pair requires about 1.155 M☉ and K = 20.88 km/s, with temperatures near 9,100 and 11,200 K. Raising the primary to 0.74 M☉ raises the required pair mass to 1.238 M☉, leaving K near 20.87. Changing the residual NUV by ±0.10 mag shifts the predicted K by about 0.04 km/s. The single DA requires K near 20.43 km/s and primary NUV − G near 5.58 mag. The difference of about 0.45 km/s is a useful target for precise velocities.

I have not imposed a formation history, coeval cooling, a resolved inner orbit or a population prior. Two temperatures fitted to two bands leave no independent color check. UV spectroscopy and a well-calibrated estimate of the primary's own UV emission would be more discriminating than another measurement of the same two fluxes at the same precision.

### Independent Gaia epoch check

I downloaded epoch astrometry, velocities and spectra from [ESA](https://gea.esac.esa.int/archive/). I averaged the AGIS-used along-scan CCDs by inverse variance for 57 of 64 transits. I fitted period, eccentricity and epoch of periastron locally around the reported solution while solving linearly for five astrometric parameters and four Thiele–Innes coefficients. Astrometry alone gives P = 1757.27 d, e = 0.7695, inclination 106.59° and photocentre semimajor axis 27.85 mas. I added a 0.10 mas transit floor in quadrature because the nominal CCD errors give χ² = 720 for 45 degrees of freedom. The floor gives 51.6 for 45.

I refitted all 31 [barycentric RVS spectra](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_spectroscopy/ssec_dm_rvs_epoch_spectrum.html) against a [BOSZ](https://stdatu.stsci.edu/hlsp/bosz) template prepared with Albireo (5000 K, log g 4.5, [M/H] −0.25), fitting continuum terms and line scale. With the astrometry-only shape, I find K = 20.31 ± 0.62 km/s versus 19.91 ± 0.54 from catalogue velocities. Excluding the calcium triplet gives 20.14 ± 0.80. The full-spectrum velocity errors were scaled by √(42.97/29). The measurements share photons and can share calibration errors.

The combined fit with the new spectrum velocities gives **K = 20.41 ± 0.74 km/s** and an unconstrained companion mass of 1.11 M☉ (1.05–1.18). Changing the transit floor from 0.05 to 0.15 mas gives K = 20.35–20.48. Adding two sky acceleration terms gives 20.35. The epoch fit supports the orbit but lacks the precision to count white dwarfs.

### Planning observations around periastron

The joint refit predicts periastron **17 January 2029** (central 68% interval 12–22 January). Omitting each visit group in turn, with boundaries at gaps over 1.5 days, shifts the joint prediction within 16–19 January. Astrometry alone is more fragile, particularly when the final observing day is omitted.

| Approximate date | Predicted barycentric RV (km/s) | Purpose |
|---|---:|---|
| 2 Dec 2028 | +34.2 | Near maximum |
| 1 Jan 2029 | +28.7 | Descending branch |
| 17 Jan 2029 | +17.3 | Rapid change near periastron |
| 1 Feb 2029 | +5.0 | Descending branch |
| 27 Mar 2029 | −6.5 | Near minimum |

For the full 41 km/s span, cover both extrema roughly 114 days apart. January is most useful for timing. Aim for repeated measurements on the same velocity system with precision appreciably better than 0.45 km/s. The daily forecast covers November 2028 through April 2029. Its intervals describe orbital uncertainty and exclude new measurement noise and instrument offsets.

### Reproduction

This AI-assisted audit runs from a SkyDex checkout with Python 3.11+, NumPy, SciPy, Matplotlib and Pillow. The script writes to a new directory, reassembles the RVS spectra, refits the astrometry and spectra, tests the UV models and generates the figure and daily forecast. The parent provides the covariance, catalogue velocity table and Montréal grid. The UV residuals are held fixed as specified above. Optional --fetch uses requests to refresh the Gaia epochs. Optional --template uses Albireo to rebuild the supplied vacuum-wavelength template from STScI.
