---
parent: decam-dtn0016
id: dtn0016-more-positions-20261226
title: "DTN0016: three more positions from 2019"
kind: follow-up
author: Danielius Stasiulis (@xndanius)
date: 2026-12-26
summary: "Three more positions of DTN0016, measured in public archive images of 28 September 2019 (nights by their date in Chile), extend its orbit. The orbit fitted to the 11 earlier positions alone puts the object within 0.4 arcsec of the new places. All 14 positions together give a = 45.4876 +/- 0.0034 AU, e = 0.069997 +/- 0.000089, i = 2.39244 +/- 0.00016 deg."
evidence:
  - label: "New positions"
    value: "2019-09-28: 3 (96 exposures, VR); program 2019A-0337 (PI Trilling)"
  - label: "Prediction from the earlier positions"
    value: "2019-09-28: 0.32 arcsec off, expected error 0.39 x 0.07 arcsec (1 sigma)"
  - label: "Image test"
    value: "2019-09-28: S/N 33, none of 200 empty places as bright"
  - label: "Blind review"
    value: "2019-09-28: 98% (chance that the night is real, estimated by a separate AI session of ours that did not know whose claims these were)"
  - label: "Orbit (barycentric)"
    value: "a = 45.4876 +/- 0.0034 AU, e = 0.069997 +/- 0.000089, i = 2.39244 +/- 0.00016 deg; rms 0.13 arcsec, chi2 16.0 for 22 degrees of freedom"
  - label: "MPC"
    value: "These positions have not been sent. The MPC allows one temporary name for several nights only inside one message, so they wait until the object has an official name; the report with the earlier positions is in the queue."
reproduce:
  command: null
  files:
    - path: findings/followups/decam-dtn0016/code/more-positions-20261226/new_positions.psv
      label: "The new positions in the format of the MPC, not sent yet (ADES)"
    - path: findings/followups/decam-dtn0016/code/more-positions-20261226/orbit.json
      label: "Orbit from all positions: state vector, covariance, elements"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: program 2019A-0337 (PI Trilling)"
---

## Findings

**Three more positions of DTN0016, measured in public archive images of 28 September 2019 (nights by their date in Chile), extend its orbit.** The orbit fitted to the 11 earlier positions alone puts the object within 0.4 arcsec of the new places. All 14 positions together give a = 45.4876 +/- 0.0034 AU, e = 0.069997 +/- 0.000089, i = 2.39244 +/- 0.00016 deg.

The [page of DTN0016](https://skydex.org/decam-dtn0016) already named this night, but gave no positions. With them the error of the semimajor axis falls from 0.017 to 0.0034 AU. 2019 is a new season for this object.

### New positions

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") |
|---|---|---|---|---|
| 2019-09-29T01:25:51.334Z | 353.3339425 | -4.2612588 | 0.055 | 0.054 |
| 2019-09-29T02:43:12.298Z | 353.3329823 | -4.2616335 | 0.057 | 0.069 |
| 2019-09-29T03:46:56.486Z | 353.3321858 | -4.2619587 | 0.059 | 0.061 |

Each position comes from one group of exposures (about a third of the night), added along the motion of the object. The sky coordinates are those of the archive images, whose headers do not name the star catalogue. Errors are 1 sigma. A group that shows the object too faintly gives no position.

### Checks

- **Prediction.** On 2019-09-28 the object stands 0.32" from the place that the earlier positions alone give; the expected error there is 0.39" by 0.07" (long and short axis, 1 sigma).
- **Image test.** 2019-09-28: all 96 exposures added along the motion give S/N 33, and none of 200 empty places on the same detector is as bright.
- **No star.** The same places on the sky, treated in the same way, are empty on another night: on 2020-10-17 (S/N -1.2, against 33 with the object).
- **Brightness.** VR 24.6, as on the other nights within half a magnitude.
- **Blind review.** A separate AI session of ours judged this night with a program of its own, without knowing whose claims these were or that false ones were among them: 2019-09-28 real (chance 98%). The chances are its own estimates. All four claims that were false for certain it called false.

### Orbit

Barycentric, ecliptic J2000, errors 1 sigma from the errors of the positions.

| Positions | a (AU) | e | i (deg) | rms (") |
|---|---|---|---|---|
| 11 before | 45.474 +/- 0.017 | 0.06958 +/- 0.00054 | 2.39216 +/- 0.00027 | 0.17 |
| all 14 | 45.4876 +/- 0.0034 | 0.069997 +/- 0.000089 | 2.39244 +/- 0.00016 | 0.13 |

### What this does not settle

The object stays a candidate until the MPC has processed the reports. Nobody outside this search has checked the new positions.
