---
parent: decam-dtn0024
id: dtn0024-more-positions-20261226
title: "DTN0024: six more positions from 2025"
kind: follow-up
author: Danielius Stasiulis (@xndanius)
date: 2026-12-26
summary: "Six more positions of DTN0024, measured in public archive images of 11 October 2025 and 13 October 2025 (nights by their date in Chile), extend its orbit. The orbit fitted to the 10 earlier positions alone puts the object within 0.8 arcsec of the new places. All 16 positions together give a = 43.7884 +/- 0.0082 AU, e = 0.05712 +/- 0.00042, i = 2.25566 +/- 0.00017 deg."
evidence:
  - label: "New positions"
    value: "2025-10-11: 3 (167 exposures, VR); 2025-10-13: 3 (159 exposures, VR); program 2025B-213846 (PI Pandey)"
  - label: "Prediction from the earlier positions"
    value: "2025-10-11: 0.71 arcsec off, expected error 1.61 x 0.36 arcsec (1 sigma); 2025-10-13: 0.77 arcsec off, expected error 1.61 x 0.34 arcsec (1 sigma)"
  - label: "Image test"
    value: "2025-10-11: S/N 8, none of 200 empty places as bright; 2025-10-13: S/N 8, none of 200 empty places as bright"
  - label: "Blind review"
    value: "2025-10-11: 65%; 2025-10-13: 85% (chance that the night is real, estimated by a separate AI session of ours that did not know whose claims these were)"
  - label: "Orbit (barycentric)"
    value: "a = 43.7884 +/- 0.0082 AU, e = 0.05712 +/- 0.00042, i = 2.25566 +/- 0.00017 deg; rms 0.17 arcsec, chi2 11.1 for 26 degrees of freedom"
  - label: "MPC"
    value: "These positions have not been sent. The MPC allows one temporary name for several nights only inside one message, so they wait until the object has an official name; the report with the earlier positions is in the queue."
reproduce:
  command: null
  files:
    - path: findings/followups/decam-dtn0024/code/more-positions-20261226/new_positions.psv
      label: "The new positions in the format of the MPC, not sent yet (ADES)"
    - path: findings/followups/decam-dtn0024/code/more-positions-20261226/orbit.json
      label: "Orbit from all positions: state vector, covariance, elements"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: program 2025B-213846 (PI Pandey)"
---

## Findings

**Six more positions of DTN0024, measured in public archive images of 11 October 2025 and 13 October 2025 (nights by their date in Chile), extend its orbit.** The orbit fitted to the 10 earlier positions alone puts the object within 0.8 arcsec of the new places. All 16 positions together give a = 43.7884 +/- 0.0082 AU, e = 0.05712 +/- 0.00042, i = 2.25566 +/- 0.00017 deg.

The [page of DTN0024](https://skydex.org/decam-dtn0024) already named these nights, but gave no positions. With them the error of the semimajor axis falls from 0.016 to 0.0082 AU. 2025 is a new season for this object.

### New positions

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") |
|---|---|---|---|---|
| 2025-10-12T01:24:00.146Z | 0.1957835 | -2.1674718 | 0.341 | 0.306 |
| 2025-10-12T02:59:21.819Z | 0.1946627 | -2.1679037 | 0.325 | 0.383 |
| 2025-10-12T05:02:28.172Z | 0.1932741 | -2.1684057 | 0.327 | 0.318 |
| 2025-10-14T01:10:29.933Z | 0.1636122 | -2.1807365 | 0.299 | 0.302 |
| 2025-10-14T02:46:58.128Z | 0.1625271 | -2.1810552 | 0.251 | 0.265 |
| 2025-10-14T05:09:59.238Z | 0.1609125 | -2.1817110 | 0.263 | 0.288 |

Each position comes from one group of exposures (about a third of the night), added along the motion of the object. The sky coordinates are those of the archive images, which the observatory tied to Gaia DR3. Errors are 1 sigma. A group that shows the object too faintly gives no position.

### Checks

- **Prediction.** On 2025-10-11 the object stands 0.71" from the place that the earlier positions alone give; the expected error there is 1.61" by 0.36" (long and short axis, 1 sigma). On 2025-10-13 the object stands 0.77" from the place that the earlier positions alone give; the expected error there is 1.61" by 0.34" (long and short axis, 1 sigma).
- **Image test.** 2025-10-11: all 167 exposures added along the motion give S/N 8, and none of 200 empty places on the same detector is as bright. 2025-10-13: all 159 exposures added along the motion give S/N 8, and none of 200 empty places on the same detector is as bright.
- **No star.** The same places on the sky, treated in the same way, are empty on another night: on 2025-10-13 (S/N 0.2, against 8 with the object) and on 2025-10-11 (S/N 0.3, against 8 with the object).
- **Brightness.** VR 26.1 and 26.2, as on the other nights within half a magnitude.
- **Blind review.** A separate AI session of ours judged both nights with a program of its own, without knowing whose claims these were or that false ones were among them: 2025-10-11 real (chance 65%) and 2025-10-13 real (chance 85%). The chances are its own estimates. All four claims that were false for certain it called false.

### Orbit

Barycentric, ecliptic J2000, errors 1 sigma from the errors of the positions.

| Positions | a (AU) | e | i (deg) | rms (") |
|---|---|---|---|---|
| 10 before | 43.795 +/- 0.016 | 0.05729 +/- 0.00057 | 2.25578 +/- 0.00040 | 0.17 |
| all 16 | 43.7884 +/- 0.0082 | 0.05712 +/- 0.00042 | 2.25566 +/- 0.00017 | 0.17 |

### What this does not settle

The object stays a candidate until the MPC has processed the reports. Nobody outside this search has checked the new positions.
