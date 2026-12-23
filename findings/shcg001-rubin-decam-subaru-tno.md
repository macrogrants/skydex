---
id: shcg001-rubin-decam-subaru-tno
name: "SHCG001"
short_description: "Faint icy world on a 660-year orbit, seen by three telescopes over ten years"
claim: "SHCG001 is a candidate trans-Neptunian object at 41 au with a = 76.0 au, e = 0.530 and aphelion 116 au, linked from public Rubin alerts and found in archival DECam and 2016 Subaru HSC images. 23 positions over 10.1 years fit one orbit to 0.17 arcsec rms."
claim_type: new discovery
kind: trans-neptunian-object
uat:
  - "Trans-Neptunian objects"
  - "Orbit determination"
moving: true
discoverer: "Ba Cong Vu (@souhhcong)"
affiliation: "Independent researcher"
discovered_date: "2026-12-23"
viewer: solar-orbit
images:
  crosshair: false
  fov_arcsec: 12
  cutout_label: "Subaru HSC-SSP PDR3, 12 arcsec wide, north up, east left"
  cutouts:
    - src: findings/assets/shcg001-rubin-decam-subaru-tno/2016-01-11.webp
      label: "Subaru HSC g · 2016-01-11 (S/N 5.1)"
      crosshair: [0.50, 0.50]
    - src: findings/assets/shcg001-rubin-decam-subaru-tno/2016-01-15.webp
      label: "Subaru HSC z · 2016-01-15 (S/N 5.6)"
      crosshair: [0.50, 0.50]
    - src: findings/assets/shcg001-rubin-decam-subaru-tno/2016-02-06.webp
      label: "Subaru HSC i · 2016-02-06 (S/N 11.8)"
      crosshair: [0.50, 0.50]
    - src: findings/assets/shcg001-rubin-decam-subaru-tno/2019-04-empty.webp
      label: "Same sky as February 2016 · HSC i · April 2019, empty"
      crosshair: [0.50, 0.50]
coords:
  ra_deg: 148.43771379
  dec_deg: 1.58524216
  epoch_mjd: 61088.212015
identifiers:
  - "SHCG001"
summary_rows:
  - label: "Orbit"
    value: "a 76.0 au · e 0.530 · i 14.93°"
    dim: "formal 95% range of a: 75.9 to 76.1 au"
  - label: "Nearest and farthest"
    value: "35.7 and 116.2 au"
    dim: "formal 95% range of aphelion: 116.0 to 116.4 au"
  - label: "Data"
    value: "18 Rubin + 2 DECam + 3 Subaru positions"
    dim: "January 2016 to February 2026 · χ² 29.1 for 40 degrees of freedom"
  - label: "Brightness"
    value: "r ≈ 24.45"
    dim: "from stacked DECam images"
viewer_data:
  el:
    a: 75.971273
    e: 0.529843
    i: 14.932883
    node: 192.833461
    peri: 7.145731
    M0: 345.395943
    n: 0.00148943
    epoch: 2461088.712352
  obs_jd:
    - 2457398.931536
    - 2457402.935519
    - 2457424.991766
    - 2461006.827453
    - 2461028.817880
    - 2461028.818377
    - 2461028.823627
    - 2461028.824626
    - 2461028.831168
    - 2461028.831664
    - 2461053.749985
    - 2461054.757000
    - 2461058.797321
    - 2461058.797717
    - 2461058.799109
    - 2461058.800238
    - 2461059.795850
    - 2461060.792687
    - 2461060.793082
    - 2461060.794802
    - 2461060.862000
    - 2461088.711551
    - 2461088.712015
reproduce:
  command: null
  files:
    - path: findings/code/shcg001-rubin-decam-subaru-tno/rubin_X05.psv
      label: "18 Rubin alert detections, values as published (ADES)"
    - path: findings/code/shcg001-rubin-decam-subaru-tno/decam_W84.psv
      label: "Two DECam night stacks (ADES)"
    - path: findings/code/shcg001-rubin-decam-subaru-tno/subaru_T09.psv
      label: "Three Subaru HSC detections (ADES)"
    - path: findings/code/shcg001-rubin-decam-subaru-tno/residuals.csv
      label: "Offsets of all 23 positions from the orbit"
    - path: findings/code/shcg001-rubin-decam-subaru-tno/orbit.csv
      label: "Barycentric elements, ecliptic J2000"
  repo: null
  data_inputs: "Rubin public alerts through Fink; NOIRLab Astro Data Archive (DECam); HSC-SSP Public Data Release 3. The alert numbers and exposure names are in the ADES files."
credit:
  observed_by: "Vera C. Rubin Observatory; DECam at Cerro Tololo; Subaru HSC-SSP"
  measured_by: "Rubin LSST Science Pipelines (X05); Ba Cong Vu (W84, T09)"
  found_by: "Ba Cong Vu, with AI tools"
data:
  survey: "Rubin alert stream, DECam archive, HSC-SSP"
  release: "Alerts December 2025 to February 2026; NOIRLab public images; HSC-SSP PDR3"
  usage_rules: "Public data. Rubin values are unchanged. HSC cutouts are from PDR3; credit NAOJ / HSC Collaboration."
known_check:
  date: "2026-12-23"
  sources: ["MPC orbit catalogue (MPCORB)", "MPC isolated tracklet file", "Skydex at commit 480bff66"]
  result: "No match. Compared offline, so SkyBoT and MPChecker were not queried."
reported_to: "MPC, 2026-12-23, submissions 2026-12-23T16:20:03.984_0000CRgq, 2026-12-23T16:20:05.498_0000CRgr and 2026-12-23T16:20:06.880_0000CRgs, pending review"
---

## Plain-language summary
SHCG001 is a faint icy body now 41 times farther from the Sun than Earth, on a stretched orbit that takes about 662 years and reaches 116 times the Earth's distance. It was found in Rubin Observatory alerts from last winter and then traced back to Subaru images taken ten years earlier.

## Introduction
Rubin's own linking needs three nights of paired detections within two weeks, which this object did not have. Linking looser patterns can recover such objects, but it needs independent images to rule out chance.

## Methods
Alerts in the COSMOS field were linked with an orbit model at 25 to 180 au. The same search gave no chance links of five or more nights at 40 to 80 au in 40 repeats with every night shifted at random, and 4 at other distances. The Rubin orbit was then tested on 37 archival DECam exposures with a rule fixed in advance. The improved orbit was compared with the HSC-SSP source lists of early 2016, and the images were measured at places predicted without that night's data.

## Results
None of 2,000 displaced DECam searches scored as high as the object. All seven usable Subaru exposures show a signal within 0.3″ of the prediction, at S/N 2.0 to 11.8. All 23 submitted positions together fit one orbit:

| Element | Value (95% range, formal) |
|---|---|
| Semi-major axis | 76.0 au (75.9 to 76.1) |
| Eccentricity | 0.530 (0.529 to 0.531) |
| Perihelion | 35.72 au (35.70 to 35.73) |
| Aphelion | 116.2 au (116.0 to 116.4) |

## Discussion
It stays a candidate until someone independent confirms it. Two earlier DECam tests on 28 other exposures were inconclusive, the Subaru source lists alone gave only a lead (17 of 3,000 displaced searches scored as high), and no single DECam season from 2014 to 2022 shows it clearly. One z-band Rubin alert was left out because it is about 1 mag too bright, and so were weak or blended Subaru detections. A new detection at the predicted place in 2027 would settle it.
