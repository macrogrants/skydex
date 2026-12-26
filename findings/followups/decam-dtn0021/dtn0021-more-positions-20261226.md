---
parent: decam-dtn0021
id: dtn0021-more-positions-20261226
title: "DTN0021: three more positions from 2019"
kind: follow-up
author: Danielius Stasiulis (@xndanius)
date: 2026-12-26
summary: "Three more positions of DTN0021, measured in public archive images of 28 August 2019 (nights by their date in Chile), extend its orbit. The orbit fitted to the 15 earlier positions alone puts the object within 0.2 arcsec of the new places. All 18 positions together give a = 43.8362 +/- 0.0033 AU, e = 0.067808 +/- 0.000060, i = 2.73736 +/- 0.00015 deg."
evidence:
  - label: "New positions"
    value: "2019-08-28: 3 (101 exposures, VR); program 2019A-0337 (PI Trilling)"
  - label: "Prediction from the earlier positions"
    value: "2019-08-28: 0.19 arcsec off, expected error 0.29 x 0.08 arcsec (1 sigma)"
  - label: "Image test"
    value: "2019-08-28: S/N 15, none of 200 empty places as bright"
  - label: "Blind review"
    value: "2019-08-28: 92% (chance that the night is real, estimated by a separate AI session of ours that did not know whose claims these were)"
  - label: "Orbit (barycentric)"
    value: "a = 43.8362 +/- 0.0033 AU, e = 0.067808 +/- 0.000060, i = 2.73736 +/- 0.00015 deg; rms 0.17 arcsec, chi2 26.3 for 30 degrees of freedom"
  - label: "MPC"
    value: "These positions have not been sent. The MPC allows one temporary name for several nights only inside one message, so they wait until the object has an official name; the report with the earlier positions is in the queue."
reproduce:
  command: null
  files:
    - path: findings/followups/decam-dtn0021/code/more-positions-20261226/new_positions.psv
      label: "The new positions in the format of the MPC, not sent yet (ADES)"
    - path: findings/followups/decam-dtn0021/code/more-positions-20261226/orbit.json
      label: "Orbit from all positions: state vector, covariance, elements"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: program 2019A-0337 (PI Trilling)"
---

## Findings

**Three more positions of DTN0021, measured in public archive images of 28 August 2019 (nights by their date in Chile), extend its orbit.** The orbit fitted to the 15 earlier positions alone puts the object within 0.2 arcsec of the new places. All 18 positions together give a = 43.8362 +/- 0.0033 AU, e = 0.067808 +/- 0.000060, i = 2.73736 +/- 0.00015 deg.

The [page of DTN0021](https://skydex.org/decam-dtn0021) does not mention this night. With them the error of the semimajor axis falls from 0.0084 to 0.0033 AU. 2019 is a new season for this object.

### New positions

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") |
|---|---|---|---|---|
| 2019-08-29T05:25:32.573Z | 352.6685126 | -4.8009404 | 0.071 | 0.083 |
| 2019-08-29T06:41:49.474Z | 352.6676151 | -4.8013400 | 0.065 | 0.071 |
| 2019-08-29T08:31:26.688Z | 352.6661569 | -4.8019655 | 0.074 | 0.078 |

Each position comes from one group of exposures (about a third of the night), added along the motion of the object. The sky coordinates are those of the archive images, whose headers do not name the star catalogue. Errors are 1 sigma. A group that shows the object too faintly gives no position.

### Checks

- **Prediction.** On 2019-08-28 the object stands 0.19" from the place that the earlier positions alone give; the expected error there is 0.29" by 0.08" (long and short axis, 1 sigma).
- **Image test.** 2019-08-28: all 101 exposures added along the motion give S/N 15, and none of 200 empty places on the same detector is as bright.
- **No star.** The same places on the sky, treated in the same way, are empty on another night: on 2019-09-28 (S/N 1.9, against 15 with the object).
- **Brightness.** No calibrated brightness: the night has no zero point of its own against Gaia.
- **Blind review.** A separate AI session of ours judged this night with a program of its own, without knowing whose claims these were or that false ones were among them: 2019-08-28 real (chance 92%). The chances are its own estimates. All four claims that were false for certain it called false.

### Orbit

Barycentric, ecliptic J2000, errors 1 sigma from the errors of the positions.

| Positions | a (AU) | e | i (deg) | rms (") |
|---|---|---|---|---|
| 15 before | 43.8409 +/- 0.0084 | 0.06788 +/- 0.00013 | 2.73755 +/- 0.00023 | 0.17 |
| all 18 | 43.8362 +/- 0.0033 | 0.067808 +/- 0.000060 | 2.73736 +/- 0.00015 | 0.17 |

### Left out

- 2019-09-26: a bright star lies 2.2 arcsec from the track and the second half of the night is weaker (S 5.8 against 9.1), so the positions could be pulled by it.
- 2022-08-21: the object comes out 0.5 mag brighter than on its other nights and one of 200 empty places is as bright, so the night stays out.

### What this does not settle

The object stays a candidate until the MPC has processed the reports. Nobody outside this search has checked the new positions.
