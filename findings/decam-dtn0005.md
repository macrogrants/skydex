---
id: decam-dtn0005
name: DTN0005
short_description: "35-55 km hot classical Kuiper belt object on a 296-year orbit, tilted 8 degrees"
subtitle: "TNO candidate · a = 44.0 AU · e = 0.121 · i = 8.2 deg · DECam 2019-2025"
claim: "Candidate hot classical trans-Neptunian object (DTN0005) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 7 nights from 2019 to 2025 (DECam). One orbit fits all positions: a = 44.0 AU, e = 0.121, i = 8.2 deg (barycentric), H_V ~ 10.2 (roughly 35-55 km)."
claim_type: new discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with OpenAI Codex and Claude (Anthropic)"
discovered_date: "2026-12-15"
viewer: solar-orbit
coords:
  ra_deg: 353.8253575
  dec_deg: -4.4115181
  epoch_mjd: 58725.24539
identifiers:
  - DTN0005
  - "MPC submission 2026-12-15T16:38:17.220_0000CPv7"
  - "internal label P008"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0005/stack_20190830.webp
      label: "DECam VR · 2019-08-30 · 101 frames stacked along the orbit · S/N 16.2"
      crosshair: [0.5, 0.5]
    - src: findings/assets/decam-dtn0005/stack_20201018.webp
      label: "DECam VR · 2020-10-18 · stacked along the orbit · S/N 14.7"
      crosshair: [0.5, 0.5]
    - src: findings/assets/decam-dtn0005/stack_20220824.webp
      label: "DECam VR · 2022-08-24 · 115 frames stacked along the orbit · S/N 15.6"
      crosshair: [0.5, 0.5]
  cutout_label: "Stacked S/N maps: all frames of one night added along the orbit, +-20 detector pixels (+-5.3\") around the predicted place (cross). Detector axes, not north-up."
  fov_arcsec: 10.8
summary_rows:
  - label: orbit
    value: "a 44.0 AU · e 0.121 · i 8.2 deg"
    dim: "q 38.9 AU · Q 50.0 AU · P ~ 296 yr · hot classical"
  - label: data
    value: "7 nights from 2019 to 2025 (DECam)"
    dim: "9 positions reported to the MPC, 3 nights x 3 independent groups of exposures"
  - label: brightness
    value: "H_V ~ 10.2"
    dim: "roughly 35-55 km for typical albedos"
  - label: known check
    value: "no match in MPCORB, ITF, JPL, DEEP VI or public DECam candidate lists"
    dim: "2026-12-15"
  - label: reported
    value: "MPC, 2026-12-15, accepted for processing"
    dim: "submission 2026-12-15T16:38:17.220_0000CPv7"
viewer_data:
  export_pill: "a = 44.0 AU · e = 0.121 · i = 8.2 deg · H_V ~ 10.2"
  el:
    a: 44.4558
    e: 0.12435
    i: 8.2068
    node: 3.0894
    peri: 286.6576
    M0: 53.8887
    n: 0.0033251614
    epoch: 2459815.81664
  obs_jd:
    - 2458725.745387
    - 2458725.796254
    - 2458725.853877
    - 2459140.537911
    - 2459140.594213
    - 2459140.649257
    - 2459815.750008
    - 2459815.813789
    - 2459815.879406
  nights:
    - [2458725.745387, 0, W84]
    - [2458725.796254, 0, W84]
    - [2458725.853877, 0, W84]
    - [2459140.537911, 0, W84]
    - [2459140.594213, 0, W84]
    - [2459140.649257, 0, W84]
    - [2459815.750008, 0, W84]
    - [2459815.813789, 0, W84]
    - [2459815.879406, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0005/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (9 DECam positions)"
    - path: findings/code/decam-dtn0005/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: null
  data_inputs: "DECam InstCal images and masks from the NOIRLab Astro Data Archive: programs 2019A-0337 (DEEP), 2022B-563562 and 2025B-213846; CFHT MegaCam program 24AP34 (CLASSY) via CADC"
credit:
  observed_by: "CTIO 4-m Blanco DECam: DEEP program 2019A-0337 (PI D. Trilling), 2022B-563562 and 2025B-213846; CFHT MegaCam 24AP34 (CLASSY, PI W. Fraser)"
  measured_by: "Danielius Stasiulis with OpenAI Codex (positions) and Claude, Anthropic (independent checks)"
  found_by: "Danielius Stasiulis with OpenAI Codex and Claude (Anthropic)"
data:
  survey: "CTIO 4-m Blanco DECam (W84)"
  release: "DECam InstCal via the NOIRLab Astro Data Archive"
  usage_rules: "Public archival data"
known_check:
  date: "2026-12-15"
  sources:
    - "MPC orbit file (MPCORB, full, 14 Dec 2026) and JPL Small-Body Database distant objects, propagated to every reported epoch"
    - "MPC Isolated Tracklet File (ITF) for W84 and other stations, 15 Dec 2026"
    - "DEEP VI (110 TNOs) and public DECam candidate lists: OpenRSI/Huang decam-tno-candidates, Barbaste astronomy-candidates, the Skydex 407-object DECam list, OrbitSift tables"
    - "X search for prior claims (Grok), 15 Dec 2026"
  result: "No known or claimed object matches the orbit or any reported position. The DEEP survey images contain it, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-15, submission 2026-12-15T16:38:17.220_0000CPv7 (accepted for processing), together with DTN0004"
---

## Evidence
- AI coding agents (OpenAI Codex), working under my direction, found it with a shift-and-stack search of public CTIO DECam (W84) images. A second AI system (Claude, Anthropic) then re-measured it in the pixels with separate code.
- Re-measured on seven nights: S/N 16.2 (2019-08-30), 8.1 (2019-09-28), 14.7 (2020-10-18), 5.6 (2021-09-06), 15.6 (2022-08-24), 5.1 and 6.0 (2025-10-12 and 14). On each night the stack along the orbit is stronger than all 216 control tracks stacked the same way.
- An orbit fitted without the 2020 data predicted the 2020 October detection to within 0.12". The seven-night orbit leaves no residual larger than 0.21".
- The MPC report holds three positions per night on 2019-08-30, 2020-10-18 and 2022-08-24, each from its own group of 28 to 39 exposures; all nine groups passed their control tests.
- Against the orbit fit, none of the nine reported positions is off by more than 0.20" in either coordinate, and the motion measured within each night agrees with the orbit to 0.1"/h.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0005/astrometry.psv`). Each is the mean of one group of exposures, measured in a stack along the orbit. Errors are the random 1-sigma terms in arcsec; a common plate term (about 0.12-0.13" for the 2019-2022 nights) is not included. astCat UNK: the 2019 and 2023 image headers do not name the Gaia release of the pipeline's astrometric solution.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2019-08-30T05:53:21.438Z | 353.8253575 | -4.4115181 | 0.1199 | 0.1742 | UNK |
| 2019-08-30T07:06:36.386Z | 353.8244743 | -4.4118800 | 0.0559 | 0.0611 | UNK |
| 2019-08-30T08:29:34.989Z | 353.8234352 | -4.4123041 | 0.1331 | 0.1643 | UNK |
| 2020-10-18T00:54:35.503Z | 354.1390206 | -4.0252910 | 0.0618 | 0.0843 | Gaia2 |
| 2020-10-18T02:15:39.979Z | 354.1381094 | -4.0256828 | 0.0940 | 0.0922 | Gaia2 |
| 2020-10-18T03:34:55.843Z | 354.1372091 | -4.0259897 | 0.1096 | 0.1409 | Gaia2 |
| 2022-08-24T06:00:00.703Z | 357.5370966 | -2.1603469 | 0.0887 | 0.1177 | Gaia2 |
| 2022-08-24T07:31:51.402Z | 357.5360477 | -2.1608514 | 0.0738 | 0.0928 | Gaia2 |
| 2022-08-24T09:06:20.705Z | 357.5349694 | -2.1612971 | 0.0987 | 0.1029 | Gaia2 |

## Inferred
- Orbit (barycentric osculating): a = 44.04 AU, e = 0.1207, i = 8.24 deg; perihelion 38.9 AU, aphelion 50.0 AU, period about 296 years. Fitted with my own n-body code (Sun with the inner planets' mass, four giant planets, light time, topocentric observer); the MPC will refit it.
- Class: hot classical Kuiper belt object (main classical belt; the usual cold/hot divide is i = 4.5 deg).
- Distance from Earth on 2026-12-15: 42.0 AU.
- Brightness: H_V ~ 10.2 from uncorrected Gaussian-PSF fluxes in VR with V - VR = 0.25 assumed. Size roughly 35-55 km for typical albedos.

## Confidence
Real: 99%, a judgment based on the control tests, the forecasts across seasons and two independent reductions. First to find it: about 65%, a judgment; the main open risk is detections by other teams that are not public.

## Left out
The weaker detections (2019-09-28, 2021-09-06, 2025-10-12 and 2025-10-14) are not in this first MPC report. The magnitudes are diagnostic and are not reported to the MPC.

## Open questions
- The MPC's own checks, including its near-duplicate test against reports that are not yet public.
- The DEEP survey and other teams have searched the same DECam images; their unpublished candidate lists may contain this object.
- New observations would need a large telescope and stacking: the object is far below single-exposure limits.

## Reproduce
`findings/code/decam-dtn0005/astrometry.psv` is the exact MPC report for this object; `orbit.json` holds the fitted state vector and covariance (barycentric, ICRF axes, au and au/day, epoch TDB). The images are public in the NOIRLab Astro Data Archive under the programs listed above.

## Corrections
