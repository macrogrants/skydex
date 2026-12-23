---
id: shcg001-rubin-decam-subaru-tno
name: "SHCG001"
short_description: "Faint icy world on a 660-year orbit, seen by four telescopes over ten years"
claim: "SHCG001 is a candidate trans-Neptunian object at 41 au with a = 76.0 au, e = 0.530 and aphelion 116 au, linked from public Rubin alerts and found in archival DECam, VST and 2016 Subaru HSC images. 27 positions over 10.9 years fit one orbit to 0.17 arcsec rms."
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
  - label: "Orbit"
    value: "a 76.0 au · e 0.530 · i 14.93°"
    dim: "formal 95% range of a: 75.94 to 75.99 au"
  - label: "Nearest and farthest"
    value: "35.7 and 116.2 au"
    dim: "formal 95% range of aphelion: 116.17 to 116.26 au"
  - label: "Data"
    value: "20 Rubin + 2 DECam + 2 VST + 3 Subaru positions"
    dim: "January 2016 to December 2026 · χ² 36.2 for 48 degrees of freedom"
  - label: "Brightness"
    value: "r ≈ 24.45"
    dim: "from stacked DECam images; VST gives 24.54 ± 0.19 and 24.37 ± 0.18"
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
SHCG001 is a faint icy body now 41 times farther from the Sun than Earth, on a stretched orbit that takes about 662 years and reaches 116 times the Earth's distance. It was found in Rubin Observatory alerts from last winter and then traced back through VST images of 2021 and 2022 to Subaru images taken ten years earlier.

## Introduction
Rubin's own linking needs three nights of paired detections within two weeks, which this object did not have. Linking looser patterns can recover such objects, but it needs independent images to rule out chance.

## Methods
Alerts in the COSMOS field were linked with an orbit model at 25 to 180 au. The same search gave no chance links of five or more nights at 40 to 80 au in 40 repeats with every night shifted at random, and 4 at other distances. The Rubin orbit was then tested on 37 archival DECam exposures with a rule fixed in advance. The improved orbit was compared with the HSC-SSP source lists of early 2016, and the images were measured at places predicted without that night's data.

With the orbit from the Rubin, DECam and Subaru data, 20 public VST r exposures from five nights in 2020 to 2022 were searched within its errors, about 2″, again with a rule fixed in advance and the other nights subtracted.

## Results
None of 2,000 displaced DECam searches scored as high as the object. All seven usable Subaru exposures show a signal within 0.3″ of the prediction, at S/N 2.0 to 11.8. None of 2,000 displaced VST searches scored as high as the object either, with or without its best night. It is clear on 13 January 2021 (S/N 5.8) and 3 April 2022 (S/N 6.1). On 16 December 2020 it is weaker (S/N 4.8, about half a magnitude fainter than expected, 0.31″ from the orbit) and is left out of the fit, which uses S/N of at least 5. On the other two nights a bright star covers the place.

Rubin's own checker (v0.16.0) found all 18 alerts in Rubin's database and fitted them alone with a = 77.8 au and e = 0.543. It did not sign the file, because all detections come from the alert stream, fewer than six nights fall within 30 days, and the optional rmsCorr column was left blank.

**Seen again in December 2026.** The orbit from the 25 earlier positions gives the object's place in December 2026 to 0.13″ (95%). Two Rubin alerts lie 0.11″ and 0.23″ from it, on 8 December (i, S/N 5.7) and 17 December (r, S/N 5.3). We knew of both alerts before, but they were not used in that orbit. None of 20,000 displaced paths had alerts within 0.3″ on two nights. Both show a point source in the new image and nothing there in the earlier one. About three alerts were expected in those nights, so two is normal.

![Rubin alerts of 8 and 17 December 2026: new image, the same sky earlier, and the difference. Red circles mark the place given by the orbit. 5.2 arcsec wide, north up, east left, lightly smoothed.](findings/assets/shcg001-rubin-decam-subaru-tno/rubin-december-2026.webp)

The 27 positions together fit one orbit:

| Element | Value (95% range, formal) |
|---|---|
| Semi-major axis | 75.96 au (75.94 to 75.99) |
| Eccentricity | 0.5298 (0.5297 to 0.5299) |
| Perihelion | 35.719 au (35.717 to 35.720) |
| Aphelion | 116.21 au (116.17 to 116.26) |

## Discussion
It stays a candidate until someone independent confirms it. Two earlier DECam tests on 28 other exposures were inconclusive, the Subaru source lists alone gave only a lead (17 of 3,000 displaced searches scored as high), and DECam images from 2014 to 2022 show it only weakly: 40 of them together give 6.8σ at the predicted place, where about 9.5σ was expected. We cannot fully explain the difference. The VST images do show it in two of those years. One z-band Rubin alert was left out because it is about 1 mag too bright, and so were weak or blended Subaru detections. The December 2026 alerts are both near Rubin's detection limit, and the i-band one is about 0.4 mag brighter than the Subaru i image implies, as such faint detections often are. More detections in early 2027, or an independent measurement, would settle it.

## Corrections
- 2026-12-23: added the VST search and two VST positions, refitted the orbit (it was a = 76.0 au, 75.9 to 76.1, from 23 positions), and added the result of Rubin's checker. No earlier value was withdrawn.
- 2026-12-23: added two Rubin alerts of December 2026 and refitted the orbit with 27 positions (a and e did not change within their errors). Replaced the statement that no DECam season shows it clearly with a new measurement at the improved place. No earlier value was withdrawn.
