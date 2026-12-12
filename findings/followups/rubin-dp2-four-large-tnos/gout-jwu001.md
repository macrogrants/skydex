---
parent: rubin-dp2-four-large-tnos
id: gout-jwu001
title: Independent recovery of DP2-U001 with a 28 cm telescope
kind: follow-up
author: "Jean-François Gout (@jfgout)"
date: 2026-12-12
summary: "Independent telescopic recovery of DP2-U001 at W05, with two new astrometric measurements submitted to the MPC."

images:
  crosshair: false
  cutouts:
    - src: findings/followups/rubin-dp2-four-large-tnos/assets/gout-jwu001/JWU001_2026-12-12_01.webp
      label: "2026-12-12 04:59:55 UTC - W05"
    - src: findings/followups/rubin-dp2-four-large-tnos/assets/gout-jwu001/JWU001_2026-12-12_02.webp
      label: "2026-12-12 07:27:28 UTC - W05"



---

# Independent recovery of TNO candidate DP2-U001 with a 28 cm telescope

**Author:** Jean-François Gout  
**Date:** December 12, 2026  
**Observatory:** W05 — Starkville, Mississippi, USA  
**Result:** Positive observational follow-up

## Summary

I successfully recovered the trans-Neptunian object candidate DP2-U001 (also known as JWU001 and AP3612) on December 12, 2026, using a 28 cm amateur telescope.

The target was selected using the publicly available archival astrometry and orbital solution published by Joshua Wolk, Will DePue and Luke Farritor in their Skydex report:

[Four large trans-Neptunian objects from Rubin DP2](https://skydex.org/rubin-dp2-four-large-tnos)

The object was detected in two separate image stacks, with a signal-to-noise ratio of approximately 10 in each stack. Its measured displacement over approximately 2.46 hours is consistent with the expected slow apparent motion of a distant Solar System object.

## Instrumentation and methodology

- Telescope: Celestron C11 EdgeHD with HyperStar, 280 mm aperture, f/1.9.
- Camera: ZWO ASI2600MM Duo.
- Image scale: 1.44 arcsec/pixel.
- Observatory MPC code: W05.
- Individual exposure duration: 240 seconds.
- Total integration time: 16,080 seconds (4 hours and 28 minutes).
- Astrometric and photometric analysis: Tycho Tracker 13.3.
- Astrometric and photometric reference catalogue: Gaia DR3.

The observations were divided into two separate stacks containing 34 and 33 exposures, respectively.

## Astrometric results

| Observation time (UTC) | RA (J2000, deg) | Dec (J2000, deg) | G mag | SNR |
|---|---:|---:|---:|---:|
| 2026-12-12 04:59:55 | 112.49468 | +13.27305 | 20.0 ± 0.13 | 10.47 |
| 2026-12-12 07:27:28 | 112.49301 | +13.27292 | 20.4 ± 0.13 | 10.00 |

The reported astrometric uncertainties are approximately 0.4 arcsec per coordinate for both measurements.

The measured angular displacement is approximately 5.87 arcsec, corresponding to an apparent motion of 2.39 arcsec/hour at a position angle of approximately 265.4 degrees.

## Detection images


![First observation](assets/gout-jwu001/epoch1.webp)

![Second observation](assets/gout-jwu001/epoch2.webp)



*Animated comparison of the two independently acquired image stacks. The images are centered on the moving object, marked by the red crosshair. The displacement of the background stars relative to the candidate illustrates its apparent motion between the two observing epochs.*

## MPC submission

Both astrometric measurements were submitted to the Minor Planet Center in ADES 2022 format under the tracklet identifier JWU001.

- Observatory code: W05
- Submission ID: `2026-12-12T12:54:08.327_0000COqr`
- Number of observations: 2

The ADES submission explicitly acknowledges the original researchers and references their Skydex discovery report.

## Full ADES astrometry

The following ADES 2022 report was submitted to the Minor Planet Center
on December 12, 2026.

Submission ID: `2026-12-12T12:54:08.327_0000COqr`

```text
# version=2022
# observatory
! mpcCode W05
# submitter
! name J.-F. Gout
# observers
! name J.-F. Gout
# measurers
! name J.-F. Gout
# telescope
! design SCT
! aperture 0.28
! fRatio 1.9
! detector CMO
# software
! astrometry Tycho 13.3
! photometry Tycho 13.3
# comment
! line Follow-up observations of TNO candidate DP2-U001 (JWU001 / AP3612).
! line Originally identified by Joshua Wolk, Will DePue and Luke Farritor.
! line Targeted using their published archival astrometry and orbital solution.
! line Reference: https://skydex.org/rubin-dp2-four-large-tnos
permID |provID     |trkSub  |mode|stn |obsTime                |ra         |dec        |rmsRA|rmsDec|rmsFit|astCat  |mag  |rmsMag|band|photCat |photAp|logSNR|exp |notes|remarks
       |           |  JWU001| CMO|W05 |2026-12-12T04:59:55Z   |112.49468  |+13.27305  |0.42 |0.41  |0.59  |  Gaia3E|20.0 |0.13  |   G|  Gaia3E| 7.5  |1.02  |8160|    K|
       |           |  JWU001| CMO|W05 |2026-12-12T07:27:28Z   |112.49301  |+13.27292  |0.43 |0.42  |0.60  |  Gaia3E|20.4 |0.13  |   G|  Gaia3E| 7.5  |1.00  |7920|    K|
```

[Download the original ADES report (PSV)](JWU001_2026-12-12.psv)

## Conclusion

These new telescopic observations provide independent observational support for the identification of DP2-U001. They demonstrate that this candidate can be recovered using a relatively modest ground-based telescope with sufficient integration time.

Additional observations on subsequent nights would help confirm the linkage and further constrain its orbit.

## Acknowledgements

Credit for the original archival identification and published orbital solution belongs to Joshua Wolk, Will DePue and Luke Farritor. The present report describes new follow-up observations acquired independently using the W05 observatory.
