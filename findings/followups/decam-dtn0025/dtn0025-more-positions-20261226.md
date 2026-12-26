---
parent: decam-dtn0025
id: dtn0025-more-positions-20261226
title: "DTN0025: four more positions from 2021 and 2023"
kind: follow-up
author: Danielius Stasiulis (@xndanius)
date: 2026-12-26
summary: "Four more positions of DTN0025, measured in public archive images of 4 September 2021 and 16 September 2023 (nights by their date in Chile), extend its orbit. The orbit fitted to the 10 earlier positions alone puts the object within 1.2 arcsec of the new places. All 14 positions together give a = 42.8145 +/- 0.0069 AU, e = 0.04310 +/- 0.00010, i = 1.73569 +/- 0.00021 deg."
evidence:
  - label: "New positions"
    value: "2021-09-04: 2 (59 exposures, VR); 2023-09-16: 2 (176 exposures, g+r+i); programs 2019A-0337 (PI Trilling) and 2022B-563562 (PI Pena)"
  - label: "Prediction from the earlier positions"
    value: "2021-09-04: 0.31 arcsec off, expected error 0.29 x 0.22 arcsec (1 sigma); 2023-09-16: 1.11 arcsec off, expected error 2.33 x 0.23 arcsec (1 sigma)"
  - label: "Image test"
    value: "2021-09-04: S/N 6, none of 200 empty places as bright; 2023-09-16: S/N 8, none of 200 empty places as bright"
  - label: "Blind review"
    value: "2021-09-04: 75%; 2023-09-16: 85% (chance that the night is real, estimated by a separate AI session of ours that did not know whose claims these were)"
  - label: "Orbit (barycentric)"
    value: "a = 42.8145 +/- 0.0069 AU, e = 0.04310 +/- 0.00010, i = 1.73569 +/- 0.00021 deg; rms 0.18 arcsec, chi2 12.1 for 22 degrees of freedom"
  - label: "MPC"
    value: "These positions have not been sent. The MPC allows one temporary name for several nights only inside one message, so they wait until the object has an official name; the report with the earlier positions is in the queue."
reproduce:
  command: null
  files:
    - path: findings/followups/decam-dtn0025/code/more-positions-20261226/new_positions.psv
      label: "The new positions in the format of the MPC, not sent yet (ADES)"
    - path: findings/followups/decam-dtn0025/code/more-positions-20261226/orbit.json
      label: "Orbit from all positions: state vector, covariance, elements"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: programs 2019A-0337 (PI Trilling) and 2022B-563562 (PI Pena)"
---

## Findings

**Four more positions of DTN0025, measured in public archive images of 4 September 2021 and 16 September 2023 (nights by their date in Chile), extend its orbit.** The orbit fitted to the 10 earlier positions alone puts the object within 1.2 arcsec of the new places. All 14 positions together give a = 42.8145 +/- 0.0069 AU, e = 0.04310 +/- 0.00010, i = 1.73569 +/- 0.00021 deg.

The [page of DTN0025](https://skydex.org/decam-dtn0025) already named these nights, but gave no positions. With them the error of the semimajor axis falls from 0.019 to 0.0069 AU. 2023 is a new season for this object.

### New positions

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") |
|---|---|---|---|---|
| 2021-09-05T02:56:41.058Z | 355.0324522 | -3.8382167 | 0.274 | 0.276 |
| 2021-09-05T04:05:34.242Z | 355.0316981 | -3.8386415 | 0.261 | 0.323 |
| 2023-09-17T04:44:37.208Z | 357.0879085 | -2.9898628 | 0.186 | 0.193 |
| 2023-09-17T06:53:32.738Z | 357.0862629 | -2.9905109 | 0.143 | 0.158 |

Each position comes from one group of exposures (about a third of the night), added along the motion of the object. The sky coordinates are those of the archive images, which the observatory tied to Gaia DR2 (2021) and Gaia DR3 (2023). Errors are 1 sigma. A group that shows the object too faintly gives no position.

### Checks

- **Prediction.** On 2021-09-04 the object stands 0.31" from the place that the earlier positions alone give; the expected error there is 0.29" by 0.22" (long and short axis, 1 sigma). On 2023-09-16 the object stands 1.11" from the place that the earlier positions alone give; the expected error there is 2.33" by 0.23" (long and short axis, 1 sigma).
- **Image test.** 2021-09-04: all 59 exposures added along the motion give S/N 6, and none of 200 empty places on the same detector is as bright. 2023-09-16: all 176 exposures added along the motion give S/N 8, and none of 200 empty places on the same detector is as bright.
- **No star.** The same places on the sky, treated in the same way, show no light on another night: on 2022-08-23 (S/N -4.0, a dark spot and not light, against 8 with the object).
- **Brightness.** VR 26.1 and 26.1, as on the other nights within half a magnitude.
- **Blind review.** A separate AI session of ours judged both nights with a program of its own, without knowing whose claims these were or that false ones were among them: 2021-09-04 real (chance 75%) and 2023-09-16 real (chance 85%). The chances are its own estimates. All four claims that were false for certain it called false.

### Orbit

Barycentric, ecliptic J2000, errors 1 sigma from the errors of the positions.

| Positions | a (AU) | e | i (deg) | rms (") |
|---|---|---|---|---|
| 10 before | 42.812 +/- 0.019 | 0.04272 +/- 0.00086 | 1.73595 +/- 0.00039 | 0.15 |
| all 14 | 42.8145 +/- 0.0069 | 0.04310 +/- 0.00010 | 1.73569 +/- 0.00021 | 0.18 |

### What this does not settle

The object stays a candidate until the MPC has processed the reports. Nobody outside this search has checked the new positions.
