---
id: decam-dtn0006
name: DTN0006
short_description: "12-21 km Centaur candidate on a tilted orbit, 19.5 AU from the Sun, seen on 6 nights in 2019"
subtitle: "Centaur candidate · r ~ 19.5 AU · a ~ 22 AU · e ~ 0.27 · i ~ 27 deg · DECam 2019 (one season)"
claim: "Candidate Centaur (DTN0006), 19.5 AU from the Sun in 2019, found by an AI-run shift-and-stack search of public CTIO DECam (W84) images and seen on 6 nights in August-September 2019. One season gives a first orbit: a = 22 +/- 4 AU, e = 0.27 +/- 0.13, i = 27 +/- 2 deg. H_V ~ 12.3 (roughly 12-21 km for albedo 0.15 to 0.05)."
claim_type: discovery
status: reported
kind: centaur
moving: true
discoverer: "Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-16"
viewer: solar-orbit
coords:
  ra_deg: 353.9166249
  dec_deg: -4.4216321
  epoch_mjd: 58723.20157
identifiers:
  - DTN0006
  - "MPC submission 2026-12-16T06:59:40.800_0000CQ1t"
  - "MPC submission 2026-12-16T19:02:57.619_0000CQ8b"
  - "Zenodo doi:10.5281/zenodo.25419876"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0006/stack_20190829.webp
      label: "DECam · night of 2019-08-29 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0006/stack_20190927.webp
      label: "DECam · night of 2019-09-27 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0006/empty_20190927_20190928.webp
      label: "same sky · night of 2019-09-28 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0006/stack_20190928.webp
      label: "DECam · night of 2019-09-28 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0006/empty_20190928_20190927.webp
      label: "same sky · night of 2019-09-27 · stacked with the same motion · empty"
  cutout_label: "CTIO DECam (W84) archival images · all frames of one night median-stacked along the orbit · 24\" stamps (N up, E left) · red circle marks the predicted place"
  fov_arcsec: 24
summary_rows:
  - label: orbit
    value: "a ~ 22 AU · e ~ 0.27 · i ~ 27 deg"
    dim: "one season: a +/- 4 AU, e +/- 0.13, i +/- 2 deg · perihelion 14-18 AU (90%) · r 19.5 AU in 2019"
  - label: data
    value: "6 nights, 2019"
    dim: "13 positions reported to the MPC · residuals rms 0.18\", max 0.48\""
  - label: brightness
    value: "H_V ~ 12.3"
    dim: "roughly 12-21 km for albedo 0.15 to 0.05"
  - label: known check
    value: "no match in MPCORB, ITF or public candidate lists"
    dim: "2026-12-19"
  - label: reported
    value: "MPC, 2026-12-16, held until the MPC verifies the submitter of archival data"
    dim: "submission 2026-12-16T06:59:40.800_0000CQ1t"
viewer_data:
  export_pill: "a ~ 22 AU · e ~ 0.27 · i ~ 27 deg · Centaur candidate · H_V ~ 12.3"
  el:
    a: 22.4315
    e: 0.26811
    i: 26.8754
    node: 354.8405
    peri: 281.4971
    M0: 47.1456
    n: 0.009283394
    epoch: 2458723.70237
  obs_jd:
    - 2458723.701569
    - 2458723.891381
    - 2458724.708015
    - 2458725.740466
    - 2458725.799067
    - 2458725.857301
    - 2458753.508146
    - 2458754.535902
    - 2458754.595253
    - 2458754.654356
    - 2458755.537385
    - 2458755.596920
    - 2458755.655849
  nights:
    - [2458723.701569, 0, W84]
    - [2458723.891381, 0, W84]
    - [2458724.708015, 0, W84]
    - [2458725.740466, 0, W84]
    - [2458725.799067, 0, W84]
    - [2458725.857301, 0, W84]
    - [2458753.508146, 0, W84]
    - [2458754.535902, 0, W84]
    - [2458754.595253, 0, W84]
    - [2458754.654356, 0, W84]
    - [2458755.537385, 0, W84]
    - [2458755.596920, 0, W84]
    - [2458755.655849, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0006/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (13 DECam positions)"
    - path: findings/code/decam-dtn0006/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: "https://doi.org/10.5281/zenodo.25419876"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: programs 2019A-0337 (DEEP)"
credit:
  observed_by: "CTIO 4-m Blanco DECam: DEEP program 2019A-0337 (PI D. Trilling)"
  measured_by: "Danielius Stasiulis with Claude (Anthropic)"
  found_by: "Danielius Stasiulis with Claude (Anthropic)"
data:
  survey: "CTIO 4-m Blanco DECam (W84)"
  release: "DECam InstCal via the NOIRLab Astro Data Archive"
  usage_rules: "Public archival data"
known_check:
  date: "2026-12-19"
  sources:
    - "MPC orbit file (MPCORB, full, 1.6 million orbits) and Distant.txt, 19 Dec 2026, propagated to every reported epoch"
    - "MPC Isolated Tracklet File (ITF), all stations since 2019, 19 Dec 2026"
    - "OpenRSI/Huang decam-tno-candidates (Hugging Face, revision 8a4843a7), Skydex moving entries (main, 19 Dec 2026), Giorgi 2026 Kuiper Belt catalogue tables (Zenodo 25157200): 4,299 IDs"
    - "X search for prior claims (Grok), 19 Dec 2026"
  result: "No listed object fits. Its one-season orbit is wide in other years, so 12 listed objects fell inside 3 sigma of the earlier 9-position orbit; joint orbit fits with each failed by factors of 100,000 or more. The DEEP survey images contain it, so unpublished detections by other teams cannot be ruled out."
reported_to: "IAU Minor Planet Center, 2026-12-16, submission 2026-12-16T06:59:40.800_0000CQ1t, held until the MPC verifies the submitter of archival data"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images.
- It is seen on 6 nights in 2019 (28, 29, 30 Aug and 27, 28, 29 Sep UTC). Three nights give three positions each from separate groups of exposures, every group stacked along one path; four shorter visits give one position each.
- One orbit fits all 13 positions with rms 0.18" (largest residual 0.48").
- Its motion over a month fixes its distance at about 19.5 AU, much farther than any main-belt asteroid and closer than the Kuiper belt.
- The cutouts show the object in the circle on the stacked nights and the same sky empty on another night.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0006/astrometry.psv`). Each is the mean of one group of exposures, measured in a stack along the motion. Errors are random 1-sigma terms in arcsec.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2019-08-28T04:50:15.588Z | 353.91662491 | -4.4216321 | 0.1080 | 0.1080 | UNK |
| 2019-08-28T09:23:35.324Z | 353.90935035 | -4.4238517 | 0.1500 | 0.1500 | UNK |
| 2019-08-29T04:59:32.532Z | 353.87812892 | -4.4325148 | 0.0950 | 0.0950 | UNK |
| 2019-08-30T05:46:16.298Z | 353.83827840 | -4.44377396 | 0.1614 | 0.1610 | UNK |
| 2019-08-30T07:10:39.425Z | 353.83600211 | -4.44436815 | 0.1389 | 0.1371 | UNK |
| 2019-08-30T08:34:30.847Z | 353.83370535 | -4.44498140 | 0.1297 | 0.1264 | UNK |
| 2019-09-27T00:11:43.811Z | 352.72087274 | -4.7535463 | 0.2210 | 0.2210 | UNK |
| 2019-09-28T00:51:41.965Z | 352.67999884 | -4.76434359 | 0.1368 | 0.1353 | UNK |
| 2019-09-28T02:17:09.891Z | 352.67762822 | -4.76497430 | 0.1252 | 0.1275 | UNK |
| 2019-09-28T03:42:16.348Z | 352.67523155 | -4.76559416 | 0.1226 | 0.1248 | UNK |
| 2019-09-29T00:53:50.085Z | 352.64049097 | -4.77477779 | 0.1230 | 0.1262 | UNK |
| 2019-09-29T02:19:33.901Z | 352.63810932 | -4.77538728 | 0.1252 | 0.1252 | UNK |
| 2019-09-29T03:44:25.393Z | 352.63573752 | -4.77603769 | 0.1281 | 0.1783 | UNK |

## Inferred
- Distance: 19.5 AU from the Sun in 2019, between the orbits of Uranus and Neptune, well set by the motion over one month.
- Orbit: a first orbit from one season: a = 22.4 +/- 4.1 AU, e = 0.27 +/- 0.13, i = 26.9 +/- 2.4 deg; 90% range of perihelion 14-18 AU. The viewer shows the best-fit orbit.
- Class: Centaur candidate (perihelion and semimajor axis inside Neptune's orbit, high inclination); the class can change once more seasons are found.
- Brightness: H_V ~ 12.3 from stacked VR fluxes with V - VR = 0.25 assumed, no phase correction. Size roughly 12-21 km for albedo 0.15 to 0.05.

## Confidence
Real: 95%, a judgment: six nights over one month fit one orbit and the stacked groups beat translated control tracks, but it has only one season, so it rests on fewer independent checks than our multi-year objects. First to find it: about 70%, a judgment; the DEEP team has reported unpublished finds in these fields (11 YOSO objects), and other teams' private lists cannot be checked.

## Left out
The four shorter 2019 visits were sent to the MPC separately (submission 2026-12-16T19:02:57.619_0000CQ8b); their lines in astrometry.psv are rebuilt from the measurement file used for that send, with matching times, and may differ from the sent lines in rounding. A visit at 2019-08-29 09:29 UTC and one at 2019-09-27 04:14 UTC were too weak to report. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The orbit: archival images from other years could pin it down; a search of other DECam seasons is planned.
- The MPC's own checks, including near-duplicates among reports that are not yet public.
- Recovery would need a large telescope and stacking.

## Reproduce
`findings/code/decam-dtn0006/astrometry.psv` holds the MPC report lines for this object: the 9 lines of submission CQ1t exactly, and the 4 CQ8b lines rebuilt as described under Left out; `orbit.json` holds the fitted state vector and covariance. The images are public in the NOIRLab Astro Data Archive under the programs listed above. Orbit fits, cutouts, check tables and code for all four objects: Zenodo doi:10.5281/zenodo.25419876.

## Corrections
