---
parent: gaia-dr4-1328877935244212608-dark-companion
id: lamost-epoch-refits-and-dark-mass
kind: follow-up
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-21'
title: Two archival LAMOST spectra and independent Gaia orbit fits for TIC 17564322
summary: Gaia epoch fits recover a 905-day orbit. Correcting the parallax gives a dark companion mass of 1.45 solar masses. Two LAMOST spectra yield a change of +5 km/s, with a resampling interval of −6 to +13 km/s. The neutron-star interpretation remains open.
evidence:
- label: Longarc period search
  value: 904.81 d, e = 0.629, a₀ = 2.315 mas
- label: Bias-corrected dark mass
  value: 1.454 [1.344, 1.575] M☉ (central 68%)
- label: LAMOST DR11 velocity change
  value: 2017 minus 2015 ≈ +5 km/s. Gaia predicts ±4.97 km/s.
- label: Predicted RV semiamplitude
  value: 18.2 [16.7, 19.8] km/s
images:
  figures:
  - src: findings/followups/gaia-dr4-1328877935244212608-dark-companion/assets/lamost-epoch-refits-and-dark-mass/velocities.webp
    caption: LAMOST robust losses and paired wavelength resampling, Gaia RVS search over systemic velocity, and the two allowed RV curves. Shaded forecast bands contain the central 68% of draws.
  - src: findings/followups/gaia-dr4-1328877935244212608-dark-companion/assets/lamost-epoch-refits-and-dark-mass/orbit.webp
    caption: Along-scan displacements, dark-mass sensitivity to parallax, ZTF residuals and ordinary-star models consistent with the combined G and Ks light. The dashed vertical lines mark 1.4 solar masses in B and the observed absolute G in D.
  crosshair: false
reproduce:
  command: python3 -I findings/followups/gaia-dr4-1328877935244212608-dark-companion/code/lamost-epoch-refits-and-dark-mass/reproduce.py
  data_inputs: ESA Gaia DR4 DataLink and TAP, LAMOST DR11 LRS observations 344116200 and 566816214, STScI BOSZ 2024, IRSA ZTF, 2MASS Ks and the Pecaut–Mamajek dwarf sequence.
  files:
  - path: findings/followups/gaia-dr4-1328877935244212608-dark-companion/code/lamost-epoch-refits-and-dark-mass/reproduce.py
    label: Run the offline audit and generate both figures
  - path: findings/followups/gaia-dr4-1328877935244212608-dark-companion/code/lamost-epoch-refits-and-dark-mass/orbit.py
    label: Reduce Gaia CCDs and fit the along-scan orbit
  - path: findings/followups/gaia-dr4-1328877935244212608-dark-companion/code/lamost-epoch-refits-and-dark-mass/dynamics.py
    label: Refit both reductions and propagate the orbital covariance
  - path: findings/followups/gaia-dr4-1328877935244212608-dark-companion/code/lamost-epoch-refits-and-dark-mass/lamost.py
    label: Fit the two LAMOST spectra and resample wavelength regions
  - path: findings/followups/gaia-dr4-1328877935244212608-dark-companion/code/lamost-epoch-refits-and-dark-mass/rvs.py
    label: Stack Gaia RVS spectra and test noise and phase sensitivity
  - path: findings/followups/gaia-dr4-1328877935244212608-dark-companion/code/lamost-epoch-refits-and-dark-mass/light.py
    label: Check ZTF dimming and ordinary dwarf photocentres
  - path: findings/followups/gaia-dr4-1328877935244212608-dark-companion/code/lamost-epoch-refits-and-dark-mass/plot.py
    label: Render both diagnostic figures
  - path: findings/followups/gaia-dr4-1328877935244212608-dark-companion/code/lamost-epoch-refits-and-dark-mass/prepare.py
    label: Optional public archive queries and template preparation
  - path: findings/followups/gaia-dr4-1328877935244212608-dark-companion/code/lamost-epoch-refits-and-dark-mass/arc.py
    label: Optional Longarc period search
  - path: findings/followups/gaia-dr4-1328877935244212608-dark-companion/code/lamost-epoch-refits-and-dark-mass/ASTROMETRY.csv
    label: Gaia DR4 epoch astrometry
  - path: findings/followups/gaia-dr4-1328877935244212608-dark-companion/code/lamost-epoch-refits-and-dark-mass/longarc_epochs.csv
    label: Longarc reduction of 94 transits
  - path: findings/followups/gaia-dr4-1328877935244212608-dark-companion/code/lamost-epoch-refits-and-dark-mass/longarc.csv
    label: Longarc period search minima
  - path: findings/followups/gaia-dr4-1328877935244212608-dark-companion/code/lamost-epoch-refits-and-dark-mass/nss_two_body_orbit.csv
    label: Gaia Orbital solution and covariance
  - path: findings/followups/gaia-dr4-1328877935244212608-dark-companion/code/lamost-epoch-refits-and-dark-mass/nss_masses.csv
    label: Gaia mass estimates
  - path: findings/followups/gaia-dr4-1328877935244212608-dark-companion/code/lamost-epoch-refits-and-dark-mass/gaia_source.csv
    label: Gaia source and tentative parallax bias
  - path: findings/followups/gaia-dr4-1328877935244212608-dark-companion/code/lamost-epoch-refits-and-dark-mass/344116200.csv
    label: LAMOST DR11 heliocentric spectrum, April 2015
  - path: findings/followups/gaia-dr4-1328877935244212608-dark-companion/code/lamost-epoch-refits-and-dark-mass/566816214.csv
    label: LAMOST DR11 heliocentric spectrum, April 2017
  - path: findings/followups/gaia-dr4-1328877935244212608-dark-companion/code/lamost-epoch-refits-and-dark-mass/lowres.csv
    label: Six BOSZ templates broadened to R = 1800
  - path: findings/followups/gaia-dr4-1328877935244212608-dark-companion/code/lamost-epoch-refits-and-dark-mass/highres.csv
    label: Two BOSZ templates broadened to R = 11500
  - path: findings/followups/gaia-dr4-1328877935244212608-dark-companion/code/lamost-epoch-refits-and-dark-mass/rvs_flux.csv
    label: 45 unflagged Gaia RVS spectra and median errors
  - path: findings/followups/gaia-dr4-1328877935244212608-dark-companion/code/lamost-epoch-refits-and-dark-mass/PARAMETERS_RVS_SINGLE.csv
    label: Gaia epoch RV validity flags
  - path: findings/followups/gaia-dr4-1328877935244212608-dark-companion/code/lamost-epoch-refits-and-dark-mass/phot.csv
    label: ZTF per-object median-subtracted photometry
  - path: findings/followups/gaia-dr4-1328877935244212608-dark-companion/code/lamost-epoch-refits-and-dark-mass/sequence.csv
    label: Empirical dwarf sequence subset for the light test
---

## What the archival spectra can tell us

The 905-day orbit survives independent fits. The visible star already has **two [LAMOST DR11](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=V/162/dr11l) spectra** under J161541.37+340928.7, both matched to this Gaia ID within 0.26 arcsec. They sample nearly the same predicted radial velocity (RV) despite being two years apart.

| UT date | LAMOST observation | DR11 pipeline cz | Robust refit |
|---|---|---:|---:|
| 2015 Apr 24 | [344116200](https://www.lamost.org/dr11/v2.0/spectrum/fits/344116200) | −32.8 ± 9.8 km/s | −68 km/s |
| 2017 Apr 28 | [566816214](https://www.lamost.org/dr11/v2.0/spectrum/fits/566816214) | −70.7 ± 26.9 km/s | −63 km/s |

The earlier [DR5 reductions](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=V/164/dr5) of these same exposures give −73 and −61 km/s. Given the discrepancy, I refitted the heliocentric vacuum spectra with a shared [BOSZ](https://archive.stsci.edu/hlsp/bosz) template prepared with Albireo, separate velocities and cubic continua in 13 wavelength regions. I used six templates at log g = 4.5, R ≈ 1,800, a 3.5% flux floor and robust residual weighting.

Resampling those regions jointly 10,000 times at the preferred template gives **ΔRV = +5 km/s**, central 68% range **−6 to +13** and 95% range −24 to +19 km/s. The two astrometric node choices predict +4.97 and −4.97 km/s. Both fit, as does zero. [Wavelength and fiber calibration uncertainties](https://doi.org/10.3847/1538-4365/ae6265) can widen this range. The 2017 DR11 stellar solution gives [Fe/H] = −0.81 ± 0.42. The fit favors the cool, metal-poor grid boundary. Spectroscopy should revisit the assumed near-solar metallicity before adopting a narrow primary-mass prior.

## Two astrometric reductions

I searched 30–6,000 days with Longarc, then separately fitted AGIS-used CCDs averaged by inverse variance with a 0.05 mas transit error floor. The second fit starts near the published period and solves for five astrometric parameters and four Thiele–Innes coefficients at each trial period, eccentricity and periastron time. Both use the same Gaia observations.

| Fit | Period (d) | e | a₀ (mas) | Inclination |
|---|---:|---:|---:|---:|
| Gaia Orbital | 904.71 | 0.639 | 2.311 | 135.24° |
| Longarc, 94 transits | 904.81 | 0.629 | 2.315 | 133.93° |
| Separate fit, 95 transits | 909.00 | 0.652 | 2.380 | 131.74° |
| One pass removing two >3σ residuals | 905.82 | 0.637 | 2.350 | 132.71° |

For 95 transits χ² falls from 3,235 for five parameters to 122 for the orbit (83 degrees of freedom). Adding scan-angle harmonics of orders 2–5 gives 910.7 d. Omitting one of 53 visit groups at a time gives 906–911 d. Removing all points within 65 days of the first observed periastron lowers the inferred mass to 1.35 M☉. The mass is more sensitive to phase coverage than the period.

## Which mass follows from the parallax?

I drew 200,000 samples from the 12-parameter Orbital covariance, with an independent Gaussian primary mass of 0.58546 ± 0.013 M☉ and negligible companion light. A missing flux ratio cannot establish darkness. The parent combines raw-parallax distance and AMRF with a mass reproduced by subtracting the tentative bias of −0.05459 mas. I hold that correction fixed in the second row.

| Parallax | Distance | AMRF | Dark mass, median and central 68% |
|---|---:|---:|---:|
| Raw 1.34143 mas | 745.5 pc | 1.125 | 1.570 [1.447, 1.707] M☉ |
| Corrected 1.39602 mas | 716.3 pc | 1.081 | 1.454 [1.344, 1.575] M☉ |

The corrected 95% interval is 1.246–1.708 M☉. The 68.3% of corrected draws above 1.4 M☉ measures sensitivity to a mass threshold. It cannot give neutron-star odds. Varying the primary from 0.50 to 0.70 M☉ moves the central dark mass from 1.38 to 1.55 M☉.

Using the [Pecaut–Mamajek sequence](https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt), I allowed unequal ordinary dwarfs of 0.10–0.85 M☉ and required combined G and Ks within 0.5 mag of the observed values at 716 pc. I adopted A_G = 0.040 and A_Ks = 0.006 mag. Including the G-band photocentre shift, the largest mass function for a triple was 0.068 M☉ versus 0.739 M☉ measured. This independent test supports the parent’s rejection of ordinary companions. The [GAMS dr4-dev record](https://gams-triage.org/object/1328877935244212608/) gives AMRF 1.081 ± 0.046 from the same Gaia orbit.

## Gaia spectra and the next RV test

[Gaia DataLink](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_spectroscopy/ssec_dm_rvs_epoch_spectrum.html) supplies 49 RVS spectra, with no valid individual RVs. I stacked the 45 without contamination flags, testing a constant velocity and both signs of K₁ = 18.2 km/s over systemic velocities from −400 to +400 km/s. Sign reversals by visit group gave equally strong or stronger blind peaks in 14% of 5,000 trials for the solar template and 11% for the metal-poor one. In an exploratory −80 to −50 km/s window motivated by LAMOST, the preferred sign reverses relative to the LAMOST central difference. Phase shuffles give tail fractions 0.044 and 0.061. I would leave the node unresolved.

**The system remains a strong neutron-star candidate.** An ultramassive white dwarf or a tight pair containing remnants remains possible, as discussed for similar systems by [El-Badry et al.](https://arxiv.org/abs/2405.00089). Consistently calibrated spectra around 15 May 2028 and 15 February 2029 should give an absolute change of **29.2 [24.9, 33.7] km/s**. A February 2027 visit provides an earlier baseline.

## Reproduction

The command below runs offline with Python 3.10+, NumPy 2, SciPy, pandas, Matplotlib and Pillow. It refits both transit reductions, repeats the covariance, spectral and light tests and writes two figures and a numerical log. The compact tables retain the fitted spectral regions and pre-broadened templates. The optional prepare.py rebuilds the extracts from public archives in a scratch directory with requests and Astropy. The optional arc.py repeats the wider period search with Longarc installed.

This research has made use of the [gams-triage catalog service](https://gams-triage.org) and data from ESA Gaia/DPAC, LAMOST, IRSA and STScI. The analysis and write-up were prepared with AI assistance.
