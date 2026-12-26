---
id: shcg001-rubin-decam-subaru-tno
name: "SHCG001 (4:1 resonant TNO candidate)"
short_description: "TNO candidate in Neptune's 4:1 resonance, linked in Rubin alerts, with a 10.9-year observation arc"
claim: "SHCG001 is a candidate trans-Neptunian object in Neptune's 4:1 mean-motion resonance, with barycentric a = 75.96 ± 0.01 au, e = 0.530, i = 14.9°, q = 35.7 au and H_r ≈ 8.4. We linked it in public Rubin alerts and found it in DECam, VST and Subaru HSC archive images: 27 positions on 15 nights over 10.9 years fit one orbit with 0.12″ RMS per axis."
claim_type: new discovery
status: candidate
kind: trans-neptunian-object
uat:
  - "Trans-Neptunian objects"
  - "Resonant Kuiper belt objects"
  - "Orbit determination"
moving: true
discoverer: "Ba Cong Vu (@souhhcong)"
affiliation: "Independent researcher"
discovered_date: "2026-12-23"
viewer: solar-orbit
images:
  crosshair: false
  fov_arcsec: 12
  cutout_label: "Subaru HSC-SSP PDR3 and VST OmegaCAM, 12 arcsec wide, north up, east left"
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
    - src: findings/assets/shcg001-rubin-decam-subaru-tno/vst-2021-01-13.webp
      label: "VST OmegaCAM r · 2021-01-13 (S/N 5.8)"
      crosshair: [0.50, 0.50]
    - src: findings/assets/shcg001-rubin-decam-subaru-tno/vst-2022-04-03.webp
      label: "VST OmegaCAM r · 2022-04-03 (S/N 6.1)"
      crosshair: [0.50, 0.50]
    - src: findings/assets/shcg001-rubin-decam-subaru-tno/vst-2022-04-03-empty.webp
      label: "Same sky as April 2022 · VST r · other nights, empty"
      crosshair: [0.50, 0.50]
coords:
  ra_deg: 150.96050297
  dec_deg: 1.08410977
  epoch_mjd: 61391.300095
identifiers:
  - "SHCG001"
summary_rows:
  - label: "Class"
    value: "4:1 resonant (candidate)"
    dim: "all 41 test orbits stay in the resonance for 10 Myr"
  - label: "Orbit"
    value: "a 75.96 ± 0.01 au · e 0.530 · i 14.93°"
    dim: "barycentric · formal 1σ error"
  - label: "Perihelion and aphelion"
    value: "q 35.7 au · Q 116.2 au"
    dim: "41.0 au from the Sun in February 2026"
  - label: "Orbital period"
    value: "662 years"
    dim: "barycentric"
  - label: "Observation arc"
    value: "10.9 years, January 2016 to December 2026"
    dim: "27 positions on 15 nights: 20 Rubin, 2 DECam, 2 VST, 3 Subaru HSC"
  - label: "Brightness and size"
    value: "r ≈ 24.5 (VST) · H_r ≈ 8.4"
    dim: "estimated 55 to 125 km across, for albedos of 0.20 to 0.04 and V − r = 0.25"
viewer_data:
  el:
    a: 75.964341
    e: 0.529799
    i: 14.932860
    node: 192.833538
    peri: 7.145967
    M0: 345.393656
    n: 0.00148963
    epoch: 2461088.712352
  obs_jd:
    - 2457398.931536
    - 2457402.935519
    - 2457424.991766
    - 2459227.740333
    - 2459672.533318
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
    - 2461382.806087
    - 2461391.800095
reproduce:
  command: null
  files:
    - path: findings/code/shcg001-rubin-decam-subaru-tno/rubin_X05.psv
      label: "18 Rubin alert detections, values as published (ADES)"
    - path: findings/code/shcg001-rubin-decam-subaru-tno/rubin_X05_december_2026.psv
      label: "Two Rubin alert detections of December 2026 (ADES, not submitted)"
    - path: findings/code/shcg001-rubin-decam-subaru-tno/decam_W84.psv
      label: "Two DECam night stacks (ADES)"
    - path: findings/code/shcg001-rubin-decam-subaru-tno/subaru_T09.psv
      label: "Three Subaru HSC detections (ADES)"
    - path: findings/code/shcg001-rubin-decam-subaru-tno/vst_309.psv
      label: "Two VST night stacks (ADES)"
    - path: findings/code/shcg001-rubin-decam-subaru-tno/residuals.csv
      label: "Offsets of all 27 positions from the orbit"
    - path: findings/code/shcg001-rubin-decam-subaru-tno/orbit.csv
      label: "Barycentric elements, ecliptic J2000"
    - path: findings/code/shcg001-rubin-decam-subaru-tno/notes.md
      label: "Detailed checks, failed tests and left-out data"
    - path: findings/code/shcg001-rubin-decam-subaru-tno/dynamics.csv
      label: "10 Myr integrations of the test orbits"
  repo: null
  data_inputs: "Rubin public alerts through Fink; NOIRLab Astro Data Archive (DECam); ESO Science Archive Facility (VST); HSC-SSP Public Data Release 3. The alert numbers and exposure names are in the ADES files."
credit:
  observed_by: "Vera C. Rubin Observatory; DECam at Cerro Tololo; VST at Cerro Paranal; Subaru HSC-SSP"
  measured_by: "Rubin LSST Science Pipelines (X05); Ba Cong Vu (W84, 309, T09)"
  found_by: "Ba Cong Vu, with AI tools"
data:
  survey: "Rubin alert stream, DECam archive, VST archive, HSC-SSP"
  release: "Alerts December 2025 to December 2026; NOIRLab and ESO public images; HSC-SSP PDR3"
  usage_rules: "Public data. Rubin values are unchanged. HSC cutouts are from PDR3; credit NAOJ / HSC Collaboration. VST: based on data obtained from the ESO Science Archive Facility, programmes 106.216P.001 and 1103.A-0801(C)."
known_check:
  date: "2026-12-23"
  sources: ["MPC orbit catalogue (MPCORB)", "MPC isolated tracklet file", "Skydex at commit c74946af"]
  result: "No match, also with the object's place on each day since 1996. Compared offline, so SkyBoT and MPChecker were not queried."
reported_to: "MPC, 2026-12-23, submissions 2026-12-23T16:20:03.984_0000CRgq, 2026-12-23T16:20:05.498_0000CRgr and 2026-12-23T16:20:06.880_0000CRgs, pending review. The two VST positions and the two Rubin alerts of December 2026 were added later and are not submitted."
---

## Plain-language summary
SHCG001 is a candidate trans-Neptunian object (TNO), an icy body perhaps 55 to 125 km across. In February 2026 it was 41 times farther from the Sun than Earth. It circles the Sun once for every four orbits of Neptune, so the two stay in step: this is called the 4:1 resonance.

## Introduction
Rubin's own linking needs three nights of paired detections within two weeks, which SHCG001 did not have. Looser linking can recover such objects, but it needs independent images to rule out chance.

## Methods
We linked public Rubin alerts in the COSMOS field from December 2025 to February 2026. We then predicted the object's place in archival DECam, VST and Subaru HSC images, with the DECam and VST pass rules fixed in advance. To find the dynamical class, we integrated the fitted orbit and 40 others drawn from its full uncertainties for 10 Myr with the giant planets.

## Results
None of 2,000 searches at displaced positions scored as high as SHCG001 in DECam, and none of 2,000 did in VST. The orbit fitted to the first 25 positions also passes 0.11″ and 0.23″ from two Rubin alerts of December 2026. We knew of both alerts before, so this is not a blind prediction.

All 41 test orbits stay in the 4:1 resonance for the full 10 Myr, with a oscillating between about 75.4 and 76.2 au.

![Rubin alerts of 8 and 17 December 2026: new image, the same sky earlier, and the difference. Red circles mark the place given by the orbit. 5.2 arcsec wide, north up, east left, lightly smoothed.](findings/assets/shcg001-rubin-decam-subaru-tno/rubin-december-2026.webp)

## Discussion
SHCG001 stays a candidate until someone independent confirms it. The main open problem is its brightness in older DECam images: 40 exposures from 2014 to 2022 together give 6.8σ where about 9.5σ was expected, and we cannot fully explain the difference. Two earlier DECam tests on 28 other exposures were inconclusive. The Subaru source lists alone gave only a lead: 17 of 3,000 displaced searches scored as high.

Both December 2026 alerts are near Rubin's detection limit, and the i-band one is about 0.4 mag brighter than the Subaru i image implies.

We left out one Rubin z-band alert that is about 1 mag too bright, and weak or blended Subaru and VST detections. Rubin's own checker found the first 18 alerts in Rubin's database but did not sign the file, in part because fewer than six nights fall within 30 days. New detections in early 2027 would test the orbit.

## Corrections
- 2026-12-23: added the VST search and two VST positions, refitted the orbit (it was a = 76.0 au, 75.9 to 76.1, from 23 positions), and added the result of Rubin's checker. No earlier value was withdrawn.
- 2026-12-23: added two Rubin alerts of December 2026 and refitted the orbit with 27 positions (a and e did not change within their errors). Replaced the statement that no DECam season shows it clearly with a new measurement at the improved place. No earlier value was withdrawn.
- 2026-12-26: rewrote the page to be shorter and clearer and moved the detailed checks to notes.md. Added the dynamical class, the absolute magnitude and the size range. No position or orbit has changed. The RMS is now given per axis: 0.12″, the same fit as the 0.17″ separation given before.
