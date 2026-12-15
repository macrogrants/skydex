---
parent: gaia-dr4-1826385849976147840
id: independent-orbit-and-light-test
kind: correction
author: Tharindu Jayasinghe (@tjayasinghe)
date: 2026-12-15
title: "The 164-day orbit holds up. A reciprocal ratio and the parallax calibration change the companion-light test."
summary: "101 scans and 38 spectra give 5.23 solar masses for a 3.70 solar-mass primary. The light-test code reverses the fitted ratio. Raw parallax allows darkness, while subtracting the Gaia bias favors 8% companion light. A stellar pair remains viable."
evidence:
  - label: Joint epoch fit
    value: "P = 164.48 d, K = 46.87 km/s, i = 83.04°, e = 0.020, photocentre = 0.1847 mas."
  - label: Spectral check
    value: "At the catalog ephemeris, the 7000 K template gives K = 47.63 km/s, or 47.36 excluding 12 deblended epochs."
  - label: Light fraction
    value: "At fixed primary mass, forcing zero light costs Δχ² = 0.20 raw or 8.23 with Gaia’s tentative parallax bias subtracted."
  - label: Primary
    value: "7852 K is from ap_hot. GSP-Phot reports 9031 K. Dereddened BP−RP is 0.205 mag."
images:
  figure: findings/followups/gaia-dr4-1826385849976147840/assets/independent-orbit-and-light-test/audit.webp
  figure_caption: "Independent scan and RV checks above. C profiles the shared eccentric orbit at fixed companion fractions for a 3.70 solar-mass primary. D varies the primary mass with light unconstrained. Shading marks the parent’s primary interval."
  crosshair: false
reproduce:
  command: python3 -I findings/followups/gaia-dr4-1826385849976147840/code/independent-orbit-and-light-test/audit.py
  files:
    - path: findings/followups/gaia-dr4-1826385849976147840/code/independent-orbit-and-light-test/audit.py
      label: Offline orbit and light tests, control counts and figure
    - path: findings/followups/gaia-dr4-1826385849976147840/code/independent-orbit-and-light-test/rebuild.py
      label: Optional Gaia and BOSZ retrieval and Albireo reductions
    - path: findings/followups/gaia-dr4-1826385849976147840/code/independent-orbit-and-light-test/archives.py
      label: Optional archive queries
    - path: findings/followups/gaia-dr4-1826385849976147840/code/independent-orbit-and-light-test/al.csv
      label: Gaia scan geometry and transit centroids
    - path: findings/followups/gaia-dr4-1826385849976147840/code/independent-orbit-and-light-test/g.csv
      label: Matched G photometry
    - path: findings/followups/gaia-dr4-1826385849976147840/code/independent-orbit-and-light-test/rv.csv
      label: Gaia and independently measured velocities
    - path: findings/followups/gaia-dr4-1826385849976147840/code/independent-orbit-and-light-test/orbits.csv
      label: Albireo RV-only fits
    - path: findings/followups/gaia-dr4-1826385849976147840/code/independent-orbit-and-light-test/curves.csv
      label: Velocity likelihood curves for 38 spectra
    - path: findings/followups/gaia-dr4-1826385849976147840/code/independent-orbit-and-light-test/secondary.csv
      label: Secondary-template projections
    - path: findings/followups/gaia-dr4-1826385849976147840/code/independent-orbit-and-light-test/controls.csv
      label: Rush 2026 control_sample.csv, CC BY 4.0, Zenodo 25105725
  data_inputs: "ESA Gaia DR4 TAP and DataLink, DR3, BOSZ 2024, Rush 2026 Zenodo 25105725 and 24752647, SDSS DR17, RAVE DR6, LAMOST DR9, GALAH DR4 and AllWISE."
---

## What the orbit establishes

The velocity amplitude and inclination support the reported mass **conditional on the visible star’s mass**. I would retain this as an interesting binary with an uncertain companion. An ordinary single star looks disfavored. A compact object and an unresolved pair deserve further tests.

I reduced the AGIS-used along-scan CCDs to 101 weighted transit means, giving each transit equal weight with an empirical residual scale. Independent circular searches give 164.75 d from astrometry (164.56 with CCD medians) and 164.48 d from the 38 Gaia velocities. I fit positions, proper motions, parallax, photocentre size and orientation with the period, mean longitude, eccentricity vector, K and systemic velocity shared where appropriate. The joint solution gives P = 164.48 ± 0.32 d, K = 46.87 ± 1.57 km/s, i = 83.04 ± 2.45°, systemic velocity 19.91 km/s and raw parallax 0.2522 ± 0.0077 mas. Errors here are delete-group jackknife scales from 40 observing groups separated by gaps over four days. Separate fields of view give 5.09 and 5.28 solar masses.

The spectroscopic mass function is 1.754 solar masses. With M1 = 3.70 I obtain M2 = 5.23 ± 0.29 from orbital uncertainty alone. The parent’s M1 endpoints give 4.90 and 5.54 at fixed orbit. M1 = 1 gives 3.12, but a stripped star below 0.88 would put M2 below 3 at this orbit. I have not independently reproduced the evolutionary mass posterior. Gaia’s preferred atmospheric values come from ap_hot. The separate ap_xp GSP-Phot solution gives 9031 K and log g 3.05, and GSP-Spec gives 7241 K. With BP−RP = 0.952 and Gaia reddening 0.747, the red-giant label is misleading.

## Which way does the ratio go?

The [original fitter](https://doi.org/10.5281/zenodo.24752647) in gaiabh/joint.py multiplies the photocentre size in AU by its fitted r to predict K. Thus **R = a1 / a_phot = K / K_dark**. The [v2 test](https://doi.org/10.5281/zenodo.25105725) in massgap_tests.py instead compares that fitted number with 1 − β/B, where β is the secondary fraction of total G light and B = M2/(M1+M2). That expression is **1/R** on the primary-dominated branch. The dynamical mass calculation uses the correct direction.

Holding the parent’s rounded light models fixed, its 4.4 and 1.4 scores imply predicted photocentre ratios 0.754 and 0.898. In the fitter’s convention those become 1.327 and 1.114. Against 0.965 ± 0.048 this would give nominal offsets of 7.5 and 3.1 standard errors. These are algebra checks only. Parallax changes both R and the luminosity used in the comparison. The code also treats the observed system magnitude as primary-only when adding model light. A consistent calculation should compare predicted secondary flux directly to total observed flux.

## The parallax matters more than the formal errors

The refit gives a1 = 0.714 AU. I imposed a0 = (π_raw − bias) a1 (1 − β/B), reoptimizing the orbit and parallax at each β. I used zero and the source’s −0.04949 mas [Gaia tentative bias](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_main_source_catalogue/ssec_dm_gaia_source.html). The latter follows ESA’s subtraction convention. Its uncertainty for this individual orbit is outside the formal fit.

| Calibration | R | Unconstrained β | Δχ² at 0% | At 8% | At 14% |
|---|---:|---:|---:|---:|---:|
| Raw | 0.975 ± 0.067 | −1.5 ± 4.0% | 0.20 | 8.59 | 23.93 |
| Bias subtracted | 1.166 ± 0.077 | 8.3 ± 3.4% | 8.23 | 0.01 | 4.20 |

The negative estimate is consistent with the physical boundary at zero. In the corrected case, forcing darkness shifts M2 to 4.77. The two fields separately favor 4% and 11% light after correction. Gaia nss_masses gives M1 = 3.86, M2 = 5.30 and fluxratio = 0.086 (0.036–0.133) from the same system. There is no secure measurement of a second star here.

## Spectroscopy and controls

I used Albireo to read the epoch spectra and fit RV orbits. I profiled a quadratic continuum and template amplitude over 848–868 nm with three BOSZ templates. Circular RV-only fits give K = 47.47–48.70 km/s. Joint eccentric fits with these velocities give M2 = 5.21–5.59. At fixed Gaia elements the 7000 K likelihood curves favor 47.63 km/s, compared with dark predictions of 49.12 raw and 40.94 corrected. Fixed-element penalties overstate the precision because they freeze the astrometric orbit. Panel C allows that orbit to move.

In the 26 non-deblended spectra, a counter-moving 9000 K template at M1/M2 = 0.7 and projected rotation 100 km/s gives an apparent RVS fraction 0.101 ± 0.043 using 12 time groups. It rises to 0.283 ± 0.116 near the Ca triplet and falls to 0.017 ± 0.149 outside those windows. Reversing the relative motion gives a large negative coefficient. These projections are sensitive to line residuals, rotation and velocity assumptions. The linear injection checks normalization only. I would not claim a secondary detection or equate this fraction with G light.

I reproduce 0/825 distinct controls at dz > 0.85 and zr < 1. Only 264 have finite tabulated temperatures, and 43 have both temperature above 7000 K and M1 above 3.2. The count cannot give a false-positive rate for this hot source. I found no matching velocities in the DR3 RAVE crossmatch, LAMOST DR9 LRS/MRS, SDSS DR17 apogeeVisit/specObjAll or GALAH DR4 queries. AllWISE W1 − W3 = 0.028 ± 0.076 mag. This color alone cannot settle the reported near-IR residuals.

## Observing priorities

Freeing eccentricity improves χ² by only 0.41 for two extra parameters. Gaia lists a 49-day uncertainty in the periastron epoch. I would avoid scheduling on December 25 alone. The circular fit predicts an RV minimum around 2027 January 26 and maximum around April 18, with about a week of accumulated period uncertainty. Obtain high-resolution spectra near opposite extrema to measure gravity, abundances and counter-moving lines. A stripped primary or a close inner pair would change the interpretation substantially.

Run audit.py with NumPy, SciPy, Astropy and Matplotlib with Pillow. The optional rebuild.py needs requests and Albireo at the revision in its header. Time columns in the transit CSVs are days from JD 2455197.5. Credits to ESA/Gaia/DPAC, BOSZ 2024 (Mészáros et al.), NASA/IPAC IRSA and the listed surveys. The control table is Bryan Rush’s [v2 data](https://doi.org/10.5281/zenodo.25105725), renamed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
