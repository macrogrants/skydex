---
parent: decam-dtn0004
id: dtn0004-more-positions-20261226
title: "DTN0004: six more positions from 2021 and 2023"
kind: follow-up
author: Danielius Stasiulis (@xndanius)
date: 2026-12-26
summary: "Six more positions of DTN0004, measured in public archive images of 6 October 2021 and 15 September 2023 (nights by their date in Chile), extend its orbit. The orbit fitted to the 9 earlier positions alone puts the object within 44.4 arcsec of the new places. All 15 positions together give a = 45.4929 +/- 0.0055 AU, e = 0.04473 +/- 0.00017, i = 1.531974 +/- 0.000081 deg."
evidence:
  - label: "New positions"
    value: "2021-10-06: 3 (97 exposures, VR); 2023-09-15: 3 (105 exposures, g+r+i); programs 2019A-0337 (PI Trilling) and 2022B-563562 (PI Pena)"
  - label: "Prediction from the earlier positions"
    value: "2021-10-06: 44.39 arcsec off, expected error 40.66 x 0.05 arcsec (1 sigma); 2023-09-15: 0.66 arcsec off, expected error 0.53 x 0.09 arcsec (1 sigma)"
  - label: "Image test"
    value: "2021-10-06: S/N 24, none of 200 empty places as bright; 2023-09-15: S/N 16, none of 200 empty places as bright"
  - label: "Blind review"
    value: "2021-10-06: 92%; 2023-09-15: 97% (chance that the night is real, estimated by a separate AI session of ours that did not know whose claims these were)"
  - label: "Orbit (barycentric)"
    value: "a = 45.4929 +/- 0.0055 AU, e = 0.04473 +/- 0.00017, i = 1.531974 +/- 0.000081 deg; rms 0.11 arcsec, chi2 13.7 for 24 degrees of freedom"
  - label: "MPC"
    value: "These positions have not been sent. The MPC allows one temporary name for several nights only inside one message, so they wait until the object has an official name; the report with the earlier positions is in the queue."
reproduce:
  command: null
  files:
    - path: findings/followups/decam-dtn0004/code/more-positions-20261226/new_positions.psv
      label: "The new positions in the format of the MPC, not sent yet (ADES)"
    - path: findings/followups/decam-dtn0004/code/more-positions-20261226/orbit.json
      label: "Orbit from all positions: state vector, covariance, elements"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: programs 2019A-0337 (PI Trilling) and 2022B-563562 (PI Pena)"
---

## Findings

**Six more positions of DTN0004, measured in public archive images of 6 October 2021 and 15 September 2023 (nights by their date in Chile), extend its orbit.** The orbit fitted to the 9 earlier positions alone puts the object within 44.4 arcsec of the new places (3 of the positions sent before are not in the public file and not in this fit). All 15 positions together give a = 45.4929 +/- 0.0055 AU, e = 0.04473 +/- 0.00017, i = 1.531974 +/- 0.000081 deg.

The [page of DTN0004](https://skydex.org/decam-dtn0004) already named these nights, but gave no positions. With them the error of the semimajor axis falls from 0.42 to 0.0055 AU. 2021 is a new season for this object.

### New positions

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") |
|---|---|---|---|---|
| 2021-10-07T00:45:57.846Z | 354.9560227 | -3.7772582 | 0.073 | 0.066 |
| 2021-10-07T02:06:20.488Z | 354.9551429 | -3.7776178 | 0.060 | 0.066 |
| 2021-10-07T03:25:36.122Z | 354.9542696 | -3.7779540 | 0.071 | 0.063 |
| 2023-09-16T02:30:21.437Z | 357.3485584 | -2.7231799 | 0.112 | 0.109 |
| 2023-09-16T03:55:36.714Z | 357.3475822 | -2.7236032 | 0.123 | 0.123 |
| 2023-09-16T05:04:43.437Z | 357.3467531 | -2.7239476 | 0.124 | 0.125 |

Each position comes from one group of exposures (about a third of the night), added along the motion of the object. The sky coordinates are those of the archive images, which the observatory tied to Gaia DR2 (2021) and Gaia DR3 (2023). Errors are 1 sigma. A group that shows the object too faintly gives no position.

### Checks

- **Prediction.** On 2021-10-06 the object stands 44.39" from the place that the earlier positions alone give; the expected error there is 40.66" by 0.05" (long and short axis, 1 sigma). On 2023-09-15 the object stands 0.66" from the place that the earlier positions alone give; the expected error there is 0.53" by 0.09" (long and short axis, 1 sigma).
- **Image test.** 2021-10-06: all 97 exposures added along the motion give S/N 24, and none of 200 empty places on the same detector is as bright. 2023-09-15: all 105 exposures added along the motion give S/N 16, and none of 200 empty places on the same detector is as bright.
- **No star.** The same places on the sky, treated in the same way, are empty on another night: on 2022-08-23 (S/N -0.1, against 16 with the object).
- **Brightness.** VR 24.9 and 24.8, as on the other nights within half a magnitude.
- **Blind review.** A separate AI session of ours judged both nights with a program of its own, without knowing whose claims these were or that false ones were among them: 2021-10-06 real (chance 92%) and 2023-09-15 real (chance 97%). The chances are its own estimates. All four claims that were false for certain it called false.

### Orbit

Barycentric, ecliptic J2000, errors 1 sigma from the errors of the positions.

| Positions | a (AU) | e | i (deg) | rms (") |
|---|---|---|---|---|
| 9 before | 45.30 +/- 0.42 | 0.11 +/- 0.10 | 1.5332 +/- 0.0012 | 0.09 |
| all 15 | 45.4929 +/- 0.0055 | 0.04473 +/- 0.00017 | 1.531974 +/- 0.000081 | 0.11 |

### What this does not settle

The object stays a candidate until the MPC has processed the reports. Nobody outside this search has checked the new positions.
