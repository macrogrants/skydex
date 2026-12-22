---
id: 2003-ue292-recovery
name: "2003 UE292, a Kuiper belt object lost since 2003"
short_description: "A distant object lost since 2003 turns up in Roman, CFHT and DECam images"
claim: "Ten positions from public Roman (2026), CFHT and DECam (2017) images fit one orbit with the four 2003 Kitt Peak positions of 2003 UE292 (a = 45.26 au, e = 0.186, i = 18.23 deg), a likely recovery that extends its arc from 29 days to 22.9 years; MPC confirmation is pending."
claim_type: recovery
status: candidate
kind: trans-neptunian-object
uat:
  - Trans-Neptunian objects
  - Kuiper belt
moving: true
discoverer: "Skafti Sveinsson (@skaftisveins)"
discovered_date: "2026-12-22"
viewer: solar-orbit
coords:
  ra_deg: 88.5290914
  dec_deg: 15.5854838
  epoch_mjd: 61311.39026
identifiers:
  - 2003 UE292
  - PD-1052-A
images:
  fov_arcsec: 16
  cutouts:
    - src: findings/assets/2003-ue292-recovery/cfht-0816.webp
      label: "CFHT MegaCam gri, 2017-01-27 08:16 UTC. Centered on the orbit's prediction. North up, east left."
      crosshair: [0.5, 0.5]
    - src: findings/assets/2003-ue292-recovery/cfht-0820.webp
      label: "CFHT MegaCam gri, 2017-01-27 08:20 UTC. Centered on the orbit's prediction. North up, east left."
      crosshair: [0.5, 0.5]
summary_rows:
  - label: new positions
    value: "10 on three nights"
    dim: "Roman 6 (2026-09-28), CFHT 2 (2017-01-27), DECam 2 (2017-01-16)"
  - label: observed arc
    value: "22.9 years, was 29 days"
    dim: "2003-10-23 to 2026-09-28"
  - label: orbit
    value: "a 45.26 au, e 0.186, i 18.23 deg"
    dim: "chi2 7.1 for 28 coordinates and 6 parameters"
  - label: CFHT offset from prediction
    value: "about 0.1 arcsec"
    dim: "S/N 13 and 11; prediction from 2003, Roman and DECam"
viewer_data:
  export_pill: "2003 UE292 · likely recovery · 2003 to 2026"
  el: {a: 45.256552, e: 0.18558417, i: 18.22972, node: 242.47221, peri: 141.18908, M0: 46.571695, n: 0.003237292, epoch: 2461311.9}
  obs_jd: [2452935.84395, 2452935.93156, 2452964.76228, 2452964.8394, 2457769.685047, 2457769.687138, 2457780.844682, 2457780.847114, 2461311.890264, 2461311.900044, 2461311.904855, 2461311.909847, 2461311.914707, 2461311.920034]
reproduce:
  command: "python3 findings/code/2003-ue292-recovery/fit_orbit.py"
  files:
    - path: findings/code/2003-ue292-recovery/positions.csv
      label: "The 14 positions used, with assumed errors and Roman's geocentric position"
    - path: findings/code/2003-ue292-recovery/fit_orbit.py
      label: "Joint orbit fit with the giant planets, with and without DECam"
    - path: findings/code/2003-ue292-recovery/fit_result.txt
      label: "Fit output: elements and residuals"
    - path: findings/code/2003-ue292-recovery/astrometry.psv
      label: "ADES PSV astrometry of the 10 new positions, as sent to the MPC"
  repo: null
  data_inputs: "Roman WFI program 1052 public L2 images (WFI18); CFHT MegaCam 2074181p and 2074183p (CADC); DECam c4d_170116_042832 and c4d_170116_043131 (NOIRLab); MPC observations of 2003 UE292."
credit:
  observed_by: "Discovered at Kitt Peak (695) in 2003 (MPS 95825). Roman Space Telescope commissioning program 1052; CFHT MegaCam program 16BH04; CTIO Blanco DECam."
  measured_by: "Skafti Sveinsson (analysis with AI assistants Claude and ChatGPT) for the 2017 and 2026 positions; original MPC contributors for 2003."
  found_by: "Skafti Sveinsson, recovery only. The discovery belongs to the 2003 Kitt Peak observers."
data:
  survey: "Roman WFI, CFHT MegaCam, DECam"
  release: "Public archives: MAST/AWS, CADC, NOIRLab Astro Data Archive"
  usage_rules: "Public archival data. Based in part on observations obtained with MegaPrime/MegaCam at the Canada-France-Hawaii Telescope and with DECam at CTIO."
known_check:
  date: "2026-12-22"
  sources:
    - "MPC database: 2003 UE292 has 4 observations over 29 days, one opposition, uncertainty 9."
    - "JPL Small-Body Identification API, trans-Neptunian objects and centaurs within 2 deg of the CFHT position on 2017-01-27: 9 objects. The nominal 2003 UE292 is the nearest, 19 arcmin away; the next is 2018 VG18, 31 arcmin away and moving less than half as fast."
    - "Fink LSST alerts at the 2026 position: none."
    - "Skydex: no entry for 2003 UE292 and no listed position within 1 arcmin in RA and Dec of the 2026 position."
    - "Not checked: the MPC isolated tracklet file."
  result: "Known object, listed by the MPC with observations from 2003 only. No other known distant object fits."
reported_to: "IAU Minor Planet Center, 2026-12-22, submission 2026-12-22T11:39:53.053_0000CRW1 (10 positions); no decision yet."
---

## Plain-language summary
2003 UE292 is a distant icy body that was seen on two nights in 2003 and then lost, because a month of data was too little to predict where it would go. It now appears to have turned up in public images from the Roman Space Telescope, and in pictures taken in Hawaii and Chile nine years earlier.

## Introduction
Objects seen for only a few weeks have orbits so uncertain that they are effectively lost. A slow, unlisted point in Roman commissioning images offered a chance to test old, lost objects against new data.

## Methods
I found the point in six exposures from 2026-09-28 (F062 to F184, 43 minutes) and measured it after aligning the images on neighbouring stars. I then fitted it jointly with the 2003 observations of lost distant objects; 2003 UE292 gave a good fit on an ordinary orbit. That orbit predicted a narrow line on two DECam images from 2017-01-16, where a faint source was found, and the refined orbit then predicted the CFHT positions of 2017-01-27. All 2017 positions are tied to Gaia DR3.

As a control, 3,714 random but realistic distant objects were put through the same joint fit. Thirty fitted about as well, none of them with an eccentricity below 0.2.

## Results
| date (UTC) | telescope | positions | S/N | largest residual (arcsec) |
|---|---|---|---|---|
| 2003-10-23, 2003-11-21 | Kitt Peak (695) | 4 | | 0.15 |
| 2017-01-16 | DECam (W84) | 2 | 8, 7 | 0.11 |
| 2017-01-27 | CFHT (T14) | 2 | 13, 11 | 0.04 |
| 2026-09-28 | Roman (289) | 6 | 7 to 20 | 0.015 |

CFHT shows a source about 0.1 arcsec from the prediction in both images. It is not a star: four DECam images of the same spot (two from 2015-03-11, two from 2017-01-16) show nothing, where a star that bright should reach S/N 6 to 8 in each. The orbit barely changes when the DECam positions are left out. The object was 36.6 au from Earth in 2003 and 40.4 au in 2026.

## Discussion
Brightness is the main loose end. The object is about 1 magnitude fainter in 2017 (roughly 23.2 on the Gaia G scale) than the 2003 values of R 21.9 and 22.2 imply. Rotation, a rough 2003 calibration or the different filters may explain part of it, but this has not been tested.

The DECam source was chosen because it lies on the predicted line, with about a 1% chance of a coincidence, so the CFHT detection carries most of the weight. A CFHT image from 2023-03-23 is too shallow to help: about 1.3 sigma was expected and 1.5 sigma measured. On Roman's second visit to the field, 2026-10-15, the object fell in a gap between detectors.

The MPC has not yet accepted the link. A new image near RA 86.82, Dec +15.28 on 2027-01-15 (06:00 UTC, uncertainty about 0.2 arcsec) would settle it. Agreement between AI systems used in the analysis is not independent confirmation.
