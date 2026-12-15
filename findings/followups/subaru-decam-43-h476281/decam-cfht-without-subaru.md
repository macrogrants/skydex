---
parent: subaru-decam-43-h476281
id: decam-cfht-without-subaru
title: "Can DECam and CFHT alone predict the four Subaru tracks?"
kind: follow-up
author: "Luke Heitman (@lheitman0)"
date: "2026-12-15"
summary: "An orbit fit to 17 candidate positions from 2014–2022, excluding all Subaru and 2013 data, predicts the 18 Subaru positions to 0.308″ radial RMS and the two published 2013 endpoints to 0.173″ and 0.398″. The image selection was not blind."
evidence:
  - label: Fit sample
    value: "13 DECam and 4 MegaCam positions over 16 UTC dates"
  - label: Largest Subaru miss
    value: "0.553″, on H494812"
  - label: Without 2022
    value: "0.300″ Subaru RMS; 2013 endpoint misses 0.382″ and 0.526″"
plot:
  mode: timeseries
  x_label: "East residual, observed minus predicted (arcsec)"
  y_label: "North residual (arcsec)"
  series:
    - label: H476281
      style: points
      points: [[0.0771, 0.0318], [-0.2653, 0.2659], [-0.3359, 0.0579], [-0.1795, 0.0203], [0.0495, 0.0840], [-0.1311, -0.1868]]
    - label: H496504
      style: points
      points: [[0.1053, -0.1307], [-0.1580, 0.3657], [-0.2540, 0.2090], [-0.1229, 0.1200]]
    - label: H473897
      style: points
      points: [[-0.0122, 0.0990], [-0.0803, 0.0280], [-0.0013, 0.0557]]
    - label: H494812
      style: points
      points: [[0.2679, 0.4835], [0.0907, 0.4002], [0.0547, 0.1140], [0.1777, 0.4870], [-0.0430, 0.4967]]
    - label: Luo 2013 endpoints
      style: points
      points: [[0.1652, 0.0500], [0.1142, 0.3817]]
reproduce:
  command: python3 findings/followups/subaru-decam-43-h476281/code/decam-cfht-without-subaru/replay.py de440s.bsp
  data_inputs: "Parent F.mpc and precovery.csv; JPL DE440s; positions.csv identifies every additional DECam exposure and CADC MegaCam product."
  files:
    - path: findings/followups/subaru-decam-43-h476281/code/decam-cfht-without-subaru/positions.csv
      label: "17 derived candidate positions, UTC, ICRS degrees, assumed per-axis errors and image IDs"
    - path: findings/followups/subaru-decam-43-h476281/code/decam-cfht-without-subaru/replay.py
      label: "Rebuild four fits and print the residuals"
    - path: findings/followups/subaru-decam-43-h476281/code/decam-cfht-without-subaru/dynamics.py
      label: "Topocentric observation model and orbit solver"
---

## What the later images predict

Jackie Luo's [original linkage](https://skydex.org/subaru-decam-43-h476281) reports two weak DECam peaks on 3 November 2013 roughly 2.7″ from the Subaru prediction. Do later images predict that offset without fitting either peak or applying a common shift?

I fit only candidate positions from DECam and CFHT between 24 September 2014 and 31 October 2022. **Not one measurement from the parent finding enters this fit.** I then compared the orbit with the parent's exact `F.mpc` and `precovery.csv`. The Subaru measurements match the 18 public records used in my earlier search byte for byte.

| Input to fit | Positions | Subaru radial RMS | Miss at 250174 | Miss at 250206 |
| --- | ---: | ---: | ---: | ---: |
| DECam + CFHT, 2014–22 | 17 | 0.308″ | 0.173″ | 0.398″ |
| DECam + CFHT, 2014–17 | 14 | 0.300″ | 0.382″ | 0.526″ |
| Subaru alone | 18 | 0.204″ | 2.718″ | 2.760″ |
| All three telescopes, 2014–22 | 35 | in fit | 0.328″ | 0.382″ |

The first two Subaru comparisons are predictions; the third is an in-fit reference. No row includes 2013. The 17-position fit has 0.165″ radial training RMS. Its largest Subaru residuals cluster on H494812, predominantly northward, so the 18 residuals should not be counted as independent trials. The 2013 middle exposure is not a third published endpoint and is not scored here.

## Selection and limits

This is a retrospective consistency test. Earlier orbits informed where to search and which faint sources to measure. Withholding rows from the fit does not undo that selection. The two 2013 endpoints are Luo's measurements, not independent remeasurements here. The smaller misses support the association, not a probability of discovery or an official designation. I am not claiming priority for the link, a new resonant class or an MPC identification.

The DECam table uses individual positions outside 2015 and three band-specific moving stacks on 30 October and 19 November 2015 instead of counting their component exposures separately. The 16 October diagnostic was not included. The 2016 MegaCam triplet contributes one epoch; the three October 2022 dates are separate, with a 0.35″ error allowance on 5 October. Shared reference images, astrometric offsets and selection can correlate errors. A fresh reduction of the listed exposures without supplying the target track would be a stronger check.

## Reproduce the astrometric test

From the Skydex root, place [JPL DE440s](https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp) in the working directory and run the command above. The script checks the kernel and both parent files by SHA-256. It starts each orbit from a straight-line intersection of that subset's rays, then fits six state coordinates with a Newtonian Sun and nine planetary systems, light time, MPC station geometry and topocentric IERS-B times. Weights use the listed per-axis uncertainties and 0.16″ for Subaru. No clipping. The replay starts from measured positions; it does not redo the pixel searches. Reference environment: Python 3.14, NumPy 2.5.5, SciPy 1.18.1, Astropy 8.0.3, astropy-iers-data 0.2026.12.7.0.34.41, jplephem 2.24 and REBOUND 5.2.4.

## Credit

Subaru HSC, original COIAS contributors and MPC for the four tracklets; Jackie Luo for the published link and endpoint centroids. Additional images: [NOIRLab](https://astroarchive.noirlab.edu/) Blanco DECam, Dark Energy Survey 2012B-0001 (J. Frieman); [CADC](https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/en/cfht/) CFHT MegaCam 16BH96 (R. Wainscoat) and 22BC18 (S. Lawler), CFHT QSO team. The search, measurements, analysis and drafting used OpenAI coding agents. No MPC submission made for this follow-up.
