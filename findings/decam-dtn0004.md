---
id: decam-dtn0004
name: DTN0004
short_description: "50-75 km cold classical Kuiper belt object on a near-circular, 308-year orbit"
subtitle: "TNO candidate · a = 45.5 AU · e = 0.045 · i = 1.5 deg · DECam 2019-2023 + CFHT 2024"
claim: "Candidate cold classical trans-Neptunian object (DTN0004) found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 12 nights from 2019 to 2024 (10 DECam, 2 CFHT). One orbit fits all positions: a = 45.5 AU, e = 0.045, i = 1.5 deg (barycentric), H_V ~ 8.8 (roughly 50-75 km)."
claim_type: new discovery
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with OpenAI Codex and Claude (Anthropic)"
discovered_date: "2026-12-15"
viewer: solar-orbit
coords:
  ra_deg: 353.5383428
  dec_deg: -4.4105386
  epoch_mjd: 58725.23649
identifiers:
  - DTN0004
  - "MPC submission 2026-12-15T16:38:17.220_0000CPv7"
  - "internal label B"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0004/stack_20201018.webp
      label: "DECam VR · 2020-10-18 · 96 frames stacked along the orbit · S/N 29.2"
      crosshair: [0.5, 0.5]
    - src: findings/assets/decam-dtn0004/stack_20211007.webp
      label: "DECam VR · 2021-10-07 · 97 frames stacked along the orbit · S/N 25.9"
      crosshair: [0.5, 0.5]
  cutout_label: "Stacked S/N maps: all frames of one night added along the orbit, +-20 detector pixels (+-5.3\") around the predicted place (cross). Detector axes, not north-up."
  fov_arcsec: 10.8
summary_rows:
  - label: orbit
    value: "a 45.5 AU · e 0.045 · i 1.5 deg"
    dim: "q 43.6 AU · Q 47.6 AU · P ~ 308 yr · cold classical"
  - label: data
    value: "12 nights from 2019 to 2024 (10 DECam, 2 CFHT)"
    dim: "9 positions reported to the MPC, 3 nights x 3 independent groups of exposures"
  - label: brightness
    value: "H_V ~ 8.8"
    dim: "roughly 50-75 km for typical albedos"
  - label: known check
    value: "no match in MPCORB, ITF, JPL, DEEP VI or public DECam candidate lists"
    dim: "2026-12-15"
  - label: reported
    value: "MPC, 2026-12-15, accepted for processing"
    dim: "submission 2026-12-15T16:38:17.220_0000CPv7"
viewer_data:
  export_pill: "a = 45.5 AU · e = 0.045 · i = 1.5 deg · H_V ~ 8.8"
  el:
    a: 45.6241
    e: 0.04426
    i: 1.5315
    node: 63.7841
    peri: 146.3796
    M0: 138.5977
    n: 0.003198261
    epoch: 2458725.79941
  obs_jd:
    - 2458725.736493
    - 2458725.799254
    - 2458725.859274
    - 2458754.54364
    - 2458754.596688
    - 2458754.650407
    - 2460204.603207
    - 2460204.706352
    - 2460204.813338
  nights:
    - [2458725.736493, 0, W84]
    - [2458725.799254, 0, W84]
    - [2458725.859274, 0, W84]
    - [2458754.54364, 0, W84]
    - [2458754.596688, 0, W84]
    - [2458754.650407, 0, W84]
    - [2460204.603207, 0, W84]
    - [2460204.706352, 0, W84]
    - [2460204.813338, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0004/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (9 DECam positions)"
    - path: findings/code/decam-dtn0004/orbit.json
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
reported_to: "IAU Minor Planet Center, 2026-12-15, submission 2026-12-15T16:38:17.220_0000CPv7 (accepted for processing), together with DTN0005"
---

## Evidence
- AI coding agents (OpenAI Codex), working under my direction, found it with a shift-and-stack search of public CTIO DECam (W84) images. A second AI system (Claude, Anthropic) then re-measured it in the pixels with separate code.
- On the two nights re-measured in the pixels, the stack of all frames along the orbit reaches S/N 29.2 (2020-10-18, 96 frames) and 25.9 (2021-10-07, 97 frames), stronger than all 216 control tracks stacked the same way.
- Each season fell where the earlier seasons predicted. The DECam orbit predicted the two July 2024 CFHT MegaCam (T14) positions to within 0.22".
- The MPC report holds three positions per night on 2019-08-30, 2019-09-28 and 2023-09-17, each from its own group of exposures. On 2019-09-28 the three groups (30, 30 and 32 frames) beat 852 to 933 translated control tracks with at most 2 controls reaching their peak, and the reversed-motion stacks are negative.
- Against the orbit fit, none of the nine reported positions is off by more than 0.18" in either coordinate, and the motion measured within each night agrees with the orbit to 0.05"/h.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0004/astrometry.psv`). Each is the mean of one group of exposures, measured in a stack along the orbit. Errors are the random 1-sigma terms in arcsec; a common plate term (about 0.12-0.13" for the 2019-2022 nights) is not included. astCat UNK: the 2019 and 2023 image headers do not name the Gaia release of the pipeline's astrometric solution.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2019-08-30T05:40:33.011Z | 353.5383428 | -4.4105386 | 0.1112 | 0.1178 | UNK |
| 2019-08-30T07:10:55.567Z | 353.5373563 | -4.4109958 | 0.0995 | 0.1076 | UNK |
| 2019-08-30T08:37:21.314Z | 353.5363258 | -4.4113594 | 0.1246 | 0.1438 | UNK |
| 2019-09-28T01:02:50.480Z | 353.0621187 | -4.6142398 | 0.1361 | 0.1725 | UNK |
| 2019-09-28T02:19:13.869Z | 353.0612546 | -4.6146116 | 0.0934 | 0.1077 | UNK |
| 2019-09-28T03:36:35.190Z | 353.0603357 | -4.6149721 | 0.0720 | 0.0810 | UNK |
| 2023-09-17T02:28:37.121Z | 357.3319870 | -2.7304176 | 0.0611 | 0.1820 | UNK |
| 2023-09-17T04:57:08.783Z | 357.3302150 | -2.7311287 | 0.0657 | 0.0884 | UNK |
| 2023-09-17T07:31:12.403Z | 357.3284059 | -2.7319292 | 0.0819 | 0.1288 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 45.49 AU, e = 0.0447, i = 1.53 deg; perihelion 43.6 AU, aphelion 47.6 AU, period about 308 years. Fitted with my own n-body code (Sun with the inner planets' mass, four giant planets, light time, topocentric observer); the MPC will refit it.
- Class: cold classical Kuiper belt object (main classical belt; the usual cold/hot divide is i = 4.5 deg).
- Distance from Earth on 2026-12-15: 47.2 AU.
- Brightness: H_V ~ 8.8 from uncorrected Gaussian-PSF fluxes in VR with V - VR = 0.25 assumed. Size roughly 50-75 km for typical albedos.

## Confidence
Real: 99%, a judgment based on the control tests, the forecasts across seasons and two independent reductions. First to find it: about 65%, a judgment; the main open risk is detections by other teams that are not public.

## Left out
The other DECam nights and the two CFHT nights are not in this first MPC report: they were measured as whole-night stacks, not as three separate groups. The 2020-10-18 night is being split into groups for a second batch. The magnitudes are diagnostic and are not reported to the MPC.

## Open questions
- The MPC's own checks, including its near-duplicate test against reports that are not yet public.
- The DEEP survey and other teams have searched the same DECam images; their unpublished candidate lists may contain this object.
- New observations would need a large telescope and stacking: the object is far below single-exposure limits.

## Reproduce
`findings/code/decam-dtn0004/astrometry.psv` is the exact MPC report for this object; `orbit.json` holds the fitted state vector and covariance (barycentric, ICRF axes, au and au/day, epoch TDB). The images are public in the NOIRLab Astro Data Archive under the programs listed above.

## Corrections
