---
parent: decam-dtn0023
id: dtn0023-more-positions-20261226
title: "DTN0023: six more positions from 2025"
kind: follow-up
author: Danielius Stasiulis (@xndanius)
date: 2026-12-26
summary: "Six more positions of DTN0023, measured in public archive images of 11 October 2025 and 13 October 2025 (nights by their date in Chile), extend its orbit. The orbit fitted to the 11 earlier positions alone puts the object within 1.5 arcsec of the new places. All 17 positions together give a = 42.9424 +/- 0.0086 AU, e = 0.01651 +/- 0.00015, i = 1.821874 +/- 0.000034 deg."
evidence:
  - label: "New positions"
    value: "2025-10-11: 3 (167 exposures, VR); 2025-10-13: 3 (159 exposures, VR); program 2025B-213846 (PI Pandey)"
  - label: "Prediction from the earlier positions"
    value: "2025-10-11: 1.39 arcsec off, expected error 1.32 x 0.26 arcsec (1 sigma); 2025-10-13: 1.43 arcsec off, expected error 1.32 x 0.24 arcsec (1 sigma)"
  - label: "Image test"
    value: "2025-10-11: S/N 10, none of 200 empty places as bright; 2025-10-13: S/N 12, none of 200 empty places as bright"
  - label: "Blind review"
    value: "2025-10-11: 78%; 2025-10-13: 75% (chance that the night is real, estimated by a separate AI session of ours that did not know whose claims these were)"
  - label: "Orbit (barycentric)"
    value: "a = 42.9424 +/- 0.0086 AU, e = 0.01651 +/- 0.00015, i = 1.821874 +/- 0.000034 deg; rms 0.13 arcsec, chi2 14.7 for 28 degrees of freedom"
  - label: "MPC"
    value: "These positions have not been sent. The MPC allows one temporary name for several nights only inside one message, so they wait until the object has an official name; the report with the earlier positions is in the queue."
reproduce:
  command: null
  files:
    - path: findings/followups/decam-dtn0023/code/more-positions-20261226/new_positions.psv
      label: "The new positions in the format of the MPC, not sent yet (ADES)"
    - path: findings/followups/decam-dtn0023/code/more-positions-20261226/orbit.json
      label: "Orbit from all positions: state vector, covariance, elements"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: program 2025B-213846 (PI Pandey)"
---

## Findings

**Six more positions of DTN0023, measured in public archive images of 11 October 2025 and 13 October 2025 (nights by their date in Chile), extend its orbit.** The orbit fitted to the 11 earlier positions alone puts the object within 1.5 arcsec of the new places. All 17 positions together give a = 42.9424 +/- 0.0086 AU, e = 0.01651 +/- 0.00015, i = 1.821874 +/- 0.000034 deg.

The [page of DTN0023](https://skydex.org/decam-dtn0023) already named these nights, but gave no positions. With them the error of the semimajor axis falls from 0.013 to 0.0086 AU. 2025 is a new season for this object.

### New positions

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") |
|---|---|---|---|---|
| 2025-10-12T01:26:01.851Z | 0.2047005 | -1.9059866 | 0.241 | 0.264 |
| 2025-10-12T03:02:04.572Z | 0.2035311 | -1.9064405 | 0.259 | 0.284 |
| 2025-10-12T05:05:41.534Z | 0.2020671 | -1.9070670 | 0.206 | 0.235 |
| 2025-10-14T01:17:27.469Z | 0.1713757 | -1.9198311 | 0.182 | 0.213 |
| 2025-10-14T02:59:45.498Z | 0.1701299 | -1.9202887 | 0.178 | 0.198 |
| 2025-10-14T05:13:39.983Z | 0.1685198 | -1.9209116 | 0.160 | 0.191 |

Each position comes from one group of exposures (about a third of the night), added along the motion of the object. The sky coordinates are those of the archive images, which the observatory tied to Gaia DR3. Errors are 1 sigma. A group that shows the object too faintly gives no position.

### Checks

- **Prediction.** On 2025-10-11 the object stands 1.39" from the place that the earlier positions alone give; the expected error there is 1.32" by 0.26" (long and short axis, 1 sigma). On 2025-10-13 the object stands 1.43" from the place that the earlier positions alone give; the expected error there is 1.32" by 0.24" (long and short axis, 1 sigma).
- **Image test.** 2025-10-11: all 167 exposures added along the motion give S/N 10, and none of 200 empty places on the same detector is as bright. 2025-10-13: all 159 exposures added along the motion give S/N 12, and none of 200 empty places on the same detector is as bright.
- **No star.** The same places on the sky, treated in the same way, are empty on another night: on 2025-10-13 (S/N -1.7, against 10 with the object) and on 2025-10-11 (S/N 0.0, against 12 with the object).
- **Brightness.** VR 25.9 and 25.9, as on the other nights within half a magnitude.
- **Blind review.** A separate AI session of ours judged both nights with a program of its own, without knowing whose claims these were or that false ones were among them: 2025-10-11 real (chance 78%) and 2025-10-13 real (chance 75%). The chances are its own estimates. All four claims that were false for certain it called false.

### Orbit

Barycentric, ecliptic J2000, errors 1 sigma from the errors of the positions.

| Positions | a (AU) | e | i (deg) | rms (") |
|---|---|---|---|---|
| 11 before | 42.933 +/- 0.013 | 0.01673 +/- 0.00026 | 1.821846 +/- 0.000069 | 0.14 |
| all 17 | 42.9424 +/- 0.0086 | 0.01651 +/- 0.00015 | 1.821874 +/- 0.000034 | 0.13 |

### Left out

- 2025-10-25: S 5.9 in g, r and i from 151 exposures, too weak to add.

### What this does not settle

The object stays a candidate until the MPC has processed the reports. Nobody outside this search has checked the new positions.
