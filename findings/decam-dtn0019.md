---
id: decam-dtn0019
name: DTN0019
short_description: "Independent detection of GCT0076 (first listed by Gioele Cerati), a 29-50 km probable plutino"
subtitle: "Independent detection of GCT0076 · a = 39.3 AU · e = 0.181 · i = 9.2 deg · DECam 2021-2025 · first listed by Gioele Cerati"
claim: "Independent detection of GCT0076, a probable plutino first listed by Gioele Cerati (skydex.org/gct-archive-407-tnos, public by 10 December 2026). Our AI-run shift-and-stack search of public CTIO DECam (W84) images found the same object on 20 December without knowing of his entry, on 7 nights from 2021 to 2025, and we sent its positions to the MPC. One orbit fits all 13 positions: a = 39.3 AU, e = 0.181, i = 9.2 deg (barycentric), H_V ~ 10.4 (roughly 29-50 km for albedo 0.15 to 0.05)."
claim_type: "independent recovery"
status: reported
kind: trans-neptunian-object
moving: true
discoverer: "Gioele Cerati (@gioelecerati), GCT0076; independent detection by Danielius Stasiulis (@xndanius), with Claude (Anthropic)"
discovered_date: "2026-12-10"
viewer: solar-orbit
coords:
  ra_deg: 353.9330673
  dec_deg: -5.1136119
  epoch_mjd: 59489.04921
identifiers:
  - DTN0019
  - GCT0076
  - "MPC submission 2026-12-20T20:14:50.870_0000CRGK"
  - "Zenodo doi:10.5281/zenodo.25462211"
images:
  crosshair: false
  cutouts:
    - src: findings/assets/decam-dtn0019/stack_20211001.webp
      label: "DECam VR · 2021-10-01 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0019/empty_20211001_20190927.webp
      label: "same sky · 2019-09-27 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0019/stack_20230915.webp
      label: "DECam i · 2023-09-15 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0019/empty_20230915_20220823.webp
      label: "same sky · 2022-08-23 · stacked with the same motion · empty"
    - src: findings/assets/decam-dtn0019/stack_20230916.webp
      label: "DECam i · 2023-09-16 · frames stacked along the orbit · object in the circle"
    - src: findings/assets/decam-dtn0019/empty_20230916_20220823.webp
      label: "same sky · 2022-08-23 · stacked with the same motion · empty"
  cutout_label: "CTIO DECam (W84) archival images · all frames of one night median-stacked along the orbit · 24\" stamps (N up, E left) · red circle marks the predicted place"
  fov_arcsec: 24
summary_rows:
  - label: first listed by
    value: "Gioele Cerati, public by 10 December 2026"
    dim: "GCT0076 in his OrbitSift catalogue (orbit without positions) · our detection is independent, 20 December 2026"
  - label: orbit
    value: "a 39.3 AU · e 0.181 · i 9.2 deg"
    dim: "q 32.2 AU · Q 46.5 AU · P ~ 247 yr · probable plutino"
  - label: data
    value: "7 nights, 2021, 2023, 2025"
    dim: "13 positions reported to the MPC · residuals rms 0.14\", max 0.23\""
  - label: brightness
    value: "H_V ~ 10.4"
    dim: "roughly 29-50 km for albedo 0.15 to 0.05"
  - label: known check
    value: "same object as GCT0076: orbit planes 0.002 deg apart"
    dim: "compared by orbit on 2026-12-23 · no match in MPCORB or ITF"
  - label: reported
    value: "MPC, 2026-12-20"
    dim: "submission 2026-12-20T20:14:50.870_0000CRGK"
viewer_data:
  export_pill: "a = 39.3 AU · e = 0.181 · i = 9.2 deg · H_V ~ 10.4"
  el:
    a: 39.3484
    e: 0.18101
    i: 9.1718
    node: 6.7960
    peri: 32.3796
    M0: 327.2384
    n: 0.003995813
    epoch: 2459489.55001
  obs_jd:
    - 2459489.549212
    - 2459489.595801
    - 2459489.643029
    - 2460203.581566
    - 2460203.644671
    - 2460203.706027
    - 2460204.583844
    - 2460204.664704
    - 2460204.746533
    - 2460916.806440
    - 2460960.619858
    - 2460962.631449
    - 2460974.630140
  nights:
    - [2459489.549212, 0, W84]
    - [2459489.595801, 0, W84]
    - [2459489.643029, 0, W84]
    - [2460203.581566, 0, W84]
    - [2460203.644671, 0, W84]
    - [2460203.706027, 0, W84]
    - [2460204.583844, 0, W84]
    - [2460204.664704, 0, W84]
    - [2460204.746533, 0, W84]
    - [2460916.806440, 0, W84]
    - [2460960.619858, 0, W84]
    - [2460962.631449, 0, W84]
    - [2460974.630140, 0, W84]
reproduce:
  command: null
  files:
    - path: findings/code/decam-dtn0019/astrometry.psv
      label: "ADES PSV astrometry as reported to the MPC (13 DECam positions)"
    - path: findings/code/decam-dtn0019/orbit.json
      label: "Fitted barycentric state vector and covariance"
  repo: "https://doi.org/10.5281/zenodo.25462211"
  data_inputs: "DECam InstCal images from the NOIRLab Astro Data Archive: programs 2019A-0337 (DEEP), 2022B-563562 and 2025B-213846"
credit:
  observed_by: "CTIO 4-m Blanco DECam: DEEP program 2019A-0337 (PI D. Trilling), 2022B-563562 and 2025B-213846"
  measured_by: "Danielius Stasiulis with Claude (Anthropic)"
  found_by: "Gioele Cerati (GCT0076), first; independent detection by Danielius Stasiulis with Claude (Anthropic)"
data:
  survey: "CTIO 4-m Blanco DECam (W84)"
  release: "DECam InstCal via the NOIRLab Astro Data Archive"
  usage_rules: "Public archival data"
known_check:
  date: "2026-12-23"
  sources:
    - "Gioele Cerati's OrbitSift catalogue (skydex.org/gct-archive-407-tnos, 509 objects), compared by orbit, 23 Dec 2026"
    - "MPC orbit file (MPCORB, full, 1.6 million orbits) and Distant.txt, 19 Dec 2026, propagated to every reported epoch"
    - "MPC Isolated Tracklet File (ITF), all stations since 2019, 19 Dec 2026"
    - "OpenRSI/Huang decam-tno-candidates (Hugging Face, revision 8a4843a7), Skydex findings (main, 19 Dec 2026), Giorgi 2026 Kuiper Belt catalogue tables (Zenodo 25157200)"
    - "X search for prior claims (Grok), 20 Dec 2026"
    - "Five catalogue objects with similar orbits (Huang C002, C014, C054; Giorgi FMG1094, FMG1229): 19-149 deg away at their own detection times"
  result: "Same object as GCT0076: the orbit planes are 0.002 deg apart, a is 39.35 AU and e 0.181 in both, and the longitudes of perihelion agree within 0.3 deg. His entry was public by 10 Dec 2026 and gives the orbit without positions. Nothing in MPCORB or the ITF lies within 120 arcsec or 3 sigma of the orbit at any epoch (nearest 1371 arcsec)."
reported_to: "IAU Minor Planet Center, 2026-12-20, submission 2026-12-20T20:14:50.870_0000CRGK"
---

## Evidence
- An AI-run shift-and-stack search (Claude, Anthropic, working under my direction) found it in public CTIO DECam (W84) images from the DEEP survey (2021), a 2023 DECam program near Neptune and 2025 DECam fields near Neptune.
- It is seen on 7 nights in 3 seasons (2021, 2023, 2025). A one-night tie on 2021-10-01 gave an orbit with the 2025 arc; a cloud of 200 orbits from that fit, carried to every searched night, landed on detections on both 2023-09-15 and 2023-09-16 (Neptune-field images, i band), and the joint fit of all of them is consistent. Moving the cloud to 300 random places on the two 2023 nights gave 0 chance links in 93 on-chip trials per night. Each 2021 and 2023 night was measured on three separate groups of exposures (S/N 3.6-7.9 per group), and the same sky on the other 2023 night is empty.
- One n-body orbit fits all 13 reported positions: chi2 2.6 for 20 degrees of freedom, rms 0.14", largest residual 0.23".
- It moves at about 3-4"/h, as a body beyond Neptune should; main-belt asteroids in these fields move 20-35"/h.
- The cutouts show the object in the circle on each stacked night and the same sky empty on another night.

## Measured
Positions reported to the MPC (ADES PSV in `findings/code/decam-dtn0019/astrometry.psv`). 2021 and 2023: three positions per night, each from its own group of exposures stacked along the motion; 2025: one shift-and-stack position per night. Errors are random 1-sigma terms in arcsec.

| UTC | RA (deg) | Dec (deg) | rmsRA (") | rmsDec (") | astCat |
|---|---|---|---|---|---|
| 2021-10-02T01:10:51.884Z | 353.9330673 | -5.1136119 | 0.0930 | 0.0940 | UNK |
| 2021-10-02T02:17:57.191Z | 353.9320399 | -5.1139897 | 0.0840 | 0.1860 | UNK |
| 2021-10-02T03:25:57.674Z | 353.9309762 | -5.1144428 | 0.1020 | 0.0820 | UNK |
| 2023-09-16T01:57:27.328Z | 357.7270400 | -2.8119323 | 0.8310 | 0.7540 | UNK |
| 2023-09-16T03:28:19.582Z | 357.7254986 | -2.8124697 | 0.3990 | 0.2820 | UNK |
| 2023-09-16T04:56:40.702Z | 357.7241545 | -2.8130444 | 0.1220 | 0.2110 | UNK |
| 2023-09-17T02:00:44.122Z | 357.7040433 | -2.8209584 | 0.1440 | 0.0990 | UNK |
| 2023-09-17T03:57:10.400Z | 357.7021915 | -2.8216765 | 0.0970 | 0.0880 | UNK |
| 2023-09-17T05:55:00.465Z | 357.7002762 | -2.8224298 | 0.2640 | 0.1660 | UNK |
| 2025-08-29T07:21:16.407Z | 1.5597800 | -0.4615000 | 0.3000 | 0.3000 | UNK |
| 2025-10-12T02:52:35.764Z | 0.5806700 | -0.8445000 | 0.3000 | 0.3000 | UNK |
| 2025-10-14T03:09:17.185Z | 0.5372600 | -0.8608700 | 0.3000 | 0.3000 | UNK |
| 2025-10-26T03:07:24.060Z | 0.2956400 | -0.9508000 | 0.3000 | 0.3000 | UNK |

## Inferred
- Orbit (barycentric osculating): a = 39.35 AU, e = 0.181, i = 9.17 deg; perihelion 32.2 AU, aphelion 46.5 AU, period about 247 years. Fitted with our own n-body code; the MPC will refit it.
- Class: probable plutino (a at Neptune's 3:2 resonance; libration not yet checked by long integration). Cerati's catalogue lists it as a scattering object.
- Brightness: H_V ~ 10.4 from stacked VR fluxes with V - VR = 0.25 assumed. Size roughly 29-50 km for albedo 0.15 to 0.05.

## Confidence
Real: 99.9%. Two searches found it independently, and their orbits agree. First to find it: 0%. Gioele Cerati had it as GCT0076 in his public catalogue by 10 December 2026, ten days before our detection. The first positions sent to the MPC are ours (20 December 2026).

## Left out
Nights where the object fell in a CCD gap, on a chip edge or below the detection limit are not reported. Magnitudes are diagnostic and are not in the MPC report.

## Open questions
- The MPC's own checks, including near-duplicates among reports that are not yet public.
- Recovery would need a large telescope and stacking: the object is far below single-exposure limits.

## Reproduce
`findings/code/decam-dtn0019/astrometry.psv` is the exact MPC report lines for this object; `orbit.json` holds the fitted state vector and covariance. The images are public in the NOIRLab Astro Data Archive under the programs listed above. Orbit fits, cutouts, check tables and code: Zenodo doi:10.5281/zenodo.25462211.

## Corrections
- 2026-12-23: credit corrected. This entry first said "First to find it: about 55%" and "no match in public DECam candidate lists". Gioele Cerati had the same object, GCT0076, in his public catalogue by 10 December 2026. His list gives orbits without positions, and our check of 20 December compared positions only, so it missed the match. We now compare orbits as well.
