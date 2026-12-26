---
parent: decam-dtn0005
id: dtn0005-more-positions-20261226
title: "DTN0005: three more positions from 2025"
kind: follow-up
author: Danielius Stasiulis (@xndanius)
date: 2026-12-26
summary: "Three more positions of DTN0005, measured in public archive images of 13 October 2025 (nights by their date in Chile), extend its orbit. The orbit fitted to the 9 earlier positions alone puts the object within 1.1 arcsec of the new places. All 12 positions together give a = 44.0424 +/- 0.0028 AU, e = 0.120548 +/- 0.000081, i = 8.23527 +/- 0.00019 deg."
evidence:
  - label: "New positions"
    value: "2025-10-13: 3 (159 exposures, VR); program 2025B-213846 (PI Pandey)"
  - label: "Prediction from the earlier positions"
    value: "2025-10-13: 1.08 arcsec off, expected error 3.82 x 0.16 arcsec (1 sigma)"
  - label: "Image test"
    value: "2025-10-13: S/N 12, none of 200 empty places as bright"
  - label: "Blind review"
    value: "2025-10-13: 85% (chance that the night is real, estimated by a separate AI session of ours that did not know whose claims these were)"
  - label: "Orbit (barycentric)"
    value: "a = 44.0424 +/- 0.0028 AU, e = 0.120548 +/- 0.000081, i = 8.23527 +/- 0.00019 deg; rms 0.16 arcsec, chi2 18.9 for 18 degrees of freedom"
  - label: "MPC"
    value: "These positions have not been sent. The MPC allows one temporary name for several nights only inside one message, so they wait until the object has an official name; the report with the earlier positions is in the queue."
reproduce:
  command: null
  files:
    - path: findings/followups/decam-dtn0005/code/more-positions-20261226/new_positions.psv
      label: "The new positions in the format of the MPC, not sent yet (ADES)"
    - path: findings/followups/decam-dtn0005/code/more-positions-20261226/orbit.json
      label: "Orbit from all positions: state vector, covariance, elements"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: program 2025B-213846 (PI Pandey)"
---

## Findings

**Three more positions of DTN0005, measured in public archive images of 13 October 2025 (nights by their date in Chile), extend its orbit.** The orbit fitted to the 9 earlier positions alone puts the object within 1.1 arcsec of the new places. All 12 positions together give a = 44.0424 +/- 0.0028 AU, e = 0.120548 +/- 0.000081, i = 8.23527 +/- 0.00019 deg.

The [page of DTN0005](https://skydex.org/decam-dtn0005) already named this night, but gave no positions. With them the error of the semimajor axis falls from 0.0034 to 0.0028 AU. 2025 is a new season for this object.

### New positions

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") |
|---|---|---|---|---|
| 2025-10-14T01:13:53.707Z | 0.1610403 | -0.3472449 | 0.191 | 0.210 |
| 2025-10-14T02:51:46.612Z | 0.1598094 | -0.3478346 | 0.159 | 0.150 |
| 2025-10-14T05:10:15.042Z | 0.1581895 | -0.3483871 | 0.166 | 0.173 |

Each position comes from one group of exposures (about a third of the night), added along the motion of the object. The sky coordinates are those of the archive images, which the observatory tied to Gaia DR3. Errors are 1 sigma. A group that shows the object too faintly gives no position.

### Checks

- **Prediction.** On 2025-10-13 the object stands 1.08" from the place that the earlier positions alone give; the expected error there is 3.82" by 0.16" (long and short axis, 1 sigma).
- **Image test.** 2025-10-13: all 159 exposures added along the motion give S/N 12, and none of 200 empty places on the same detector is as bright.
- **No star.** The same places on the sky, treated in the same way, are empty on another night: on 2025-10-11 (S/N 0.2, against 12 with the object).
- **Brightness.** VR 25.7, as on the other nights within half a magnitude.
- **Blind review.** A separate AI session of ours judged this night with a program of its own, without knowing whose claims these were or that false ones were among them: 2025-10-13 real (chance 85%). The chances are its own estimates. All four claims that were false for certain it called false.

### Orbit

Barycentric, ecliptic J2000, errors 1 sigma from the errors of the positions.

| Positions | a (AU) | e | i (deg) | rms (") |
|---|---|---|---|---|
| 9 before | 44.0419 +/- 0.0034 | 0.1201 +/- 0.0016 | 8.23517 +/- 0.00032 | 0.13 |
| all 12 | 44.0424 +/- 0.0028 | 0.120548 +/- 0.000081 | 8.23527 +/- 0.00019 | 0.16 |

### Left out

- 2019-09-27: S 5.1 from only 53 of 97 exposures, because part of the track lies off the CCD, too weak to add.
- 2021-09-05: S 5.5 from 50 exposures of a short night, too weak to add.
- 2025-10-11: the two positions of this night fit the orbit, but an independent check of the images found too little light to confirm them, so the night stays out.

### What this does not settle

The object stays a candidate until the MPC has processed the reports. Nobody outside this search has checked the new positions.
