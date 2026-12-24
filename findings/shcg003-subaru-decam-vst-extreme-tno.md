---
id: shcg003-subaru-decam-vst-extreme-tno
name: "SHCG003"
short_description: "A distant candidate on a 2,200-year orbit that takes it 300 times farther from the Sun than Earth"
claim: "SHCG003 is a candidate trans-Neptunian object with a = 168.4 au, e = 0.79 and perihelion 35.567 au, seen 36.1 au from the Sun in November 2019. 40 positions from Subaru HSC, DECam and VST on 21 nights, 2017-07-27 to 2020-12-03, fit one orbit to 0.08 arcsec rms. COIAS previously reported detections from images taken on 23 October 2019. We propose the linkage."
claim_type: link
status: candidate
kind: trans-neptunian-object
uat:
  - "Trans-Neptunian objects"
  - "Orbit determination"
moving: true
discoverer: "Ba Cong Vu (@souhhcong)"
affiliation: "Independent researcher"
discovered_date: "2026-12-24"
viewer: solar-orbit
images:
  crosshair: false
  fov_arcsec: 12
  cutout_label: "Subaru HSC-SSP PDR3, 12 arcsec wide, north up, east left"
  cutouts:
    - src: findings/assets/shcg003-subaru-decam-vst-extreme-tno/2019-11-28-g.webp
      label: "Subaru HSC g · 2019-11-28 (S/N 20)"
      crosshair: [0.50, 0.50]
    - src: findings/assets/shcg003-subaru-decam-vst-extreme-tno/2019-11-29-r.webp
      label: "Subaru HSC r · 2019-11-29 (S/N 35)"
      crosshair: [0.50, 0.50]
    - src: findings/assets/shcg003-subaru-decam-vst-extreme-tno/2019-12-02-i.webp
      label: "Subaru HSC i · 2019-12-02 (S/N 20)"
      crosshair: [0.50, 0.50]
    - src: findings/assets/shcg003-subaru-decam-vst-extreme-tno/2019-11-29-sky-in-december-empty.webp
      label: "Same sky as 2019-11-29 · Subaru HSC i · 2019-12-02, empty"
      crosshair: [0.50, 0.50]
coords:
  ra_deg: 351.519402
  dec_deg: -1.195277
  epoch_mjd: 58845.274933
identifiers:
  - "SHCG003"
summary_rows:
  - label: "Orbit"
    value: "a 168.4 au · e 0.7887 · i 21.695°"
    dim: "formal 95% range of a: 168.3 to 168.4 au"
  - label: "Nearest and farthest"
    value: "35.567 and 301.1 au"
    dim: "formal 95% ranges: 35.565 to 35.569 and 301.0 to 301.3 au"
  - label: "Data"
    value: "32 Subaru HSC + 7 DECam + 1 VST positions"
    dim: "2017-07-27 to 2020-12-03 · χ² 52.7 for 74 degrees of freedom"
  - label: "Brightness"
    value: "r ≈ 23.3"
    dim: "median of 6 Subaru exposures · about 107 km across if it reflects 10% of sunlight (75 to 169 km for 20% to 4%)"
viewer_data:
  el:
    a: 168.357389
    e: 0.788741
    i: 21.695361
    node: 347.522052
    peri: 350.841686
    M0: 1.108133
    n: 0.00045149
    epoch: 2458808.025933
  obs_jd:
    - 2457961.750595
    - 2457985.682720
    - 2458013.656767
    - 2458018.594314
    - 2458366.707489
    - 2458747.620369
    - 2458748.608571
    - 2458760.761164
    - 2458760.775133
    - 2458779.739692
    - 2458779.750182
    - 2458779.753680
    - 2458779.764209
    - 2458783.715833
    - 2458783.725638
    - 2458783.750140
    - 2458788.727705
    - 2458788.794953
    - 2458789.752319
    - 2458792.781719
    - 2458792.799516
    - 2458810.704572
    - 2458810.722172
    - 2458815.709825
    - 2458815.797718
    - 2458816.708279
    - 2458816.718279
    - 2458816.746746
    - 2458818.704285
    - 2458818.718476
    - 2458818.732612
    - 2458818.746696
    - 2458819.704867
    - 2458819.722811
    - 2458837.771613
    - 2458845.703782
    - 2458845.713662
    - 2458845.772495
    - 2458845.774933
    - 2459186.587166
reproduce:
  command: null
  files:
    - path: findings/code/shcg003-subaru-decam-vst-extreme-tno/subaru_T09.psv
      label: "32 Subaru HSC positions (ADES)"
    - path: findings/code/shcg003-subaru-decam-vst-extreme-tno/decam_W84.psv
      label: "7 DECam positions (ADES)"
    - path: findings/code/shcg003-subaru-decam-vst-extreme-tno/vst_X11.psv
      label: "One VST position, from a stack (ADES)"
    - path: findings/code/shcg003-subaru-decam-vst-extreme-tno/residuals.csv
      label: "Offsets of all 40 positions from the orbit"
    - path: findings/code/shcg003-subaru-decam-vst-extreme-tno/orbit.csv
      label: "Barycentric elements, ecliptic J2000"
    - path: findings/code/shcg003-subaru-decam-vst-extreme-tno/exposures.csv
      label: "Input images, detector IDs, midpoint weights and DECam registration offsets in arcseconds"
  repo: null
  data_inputs: "HSC-SSP Public Data Release 3; NOIRLab Astro Data Archive (DECam); ESO Science Archive Facility (VST); MPC Isolated Tracklet File. Subaru visits are in ADES. See exposures.csv for the other frames."
credit:
  observed_by: "Subaru HSC-SSP; DECam at Cerro Tololo; VST at Cerro Paranal"
  measured_by: "HSC-SSP pipeline source lists (T09); Ba Cong Vu (W84, X11)"
  found_by: "First reported by COIAS (unlinked tracklet H214665); linked and followed by Ba Cong Vu, with AI tools"
data:
  survey: "HSC-SSP, DECam archive, VST archive"
  release: "HSC-SSP PDR3; NOIRLab and ESO public images"
  usage_rules: "Public data. HSC cutouts are from PDR3; credit NAOJ / HSC Collaboration."
known_check:
  date: "2026-12-24"
  sources: ["MPC orbit catalogue (MPCORB, 23 December)", "MPC isolated tracklet file (23 December)", "Skydex at commit 7e8458ca", "SkyBoT"]
  result: "No independent orbit match. The COIAS identifiers appear above. SkyBoT lists no object beyond 10 au within 10 arcmin, on four dates from 2017 to 2020."
reported_to: "MPC, 2026-12-24, submissions 2026-12-24T11:01:56.152_0000CRor and 2026-12-24T11:01:57.556_0000CRos, pending review. 30 of the 40 measurements correspond to submitted exposures. The revised astrometry here is proposed for correction of the existing records. MPC application is unconfirmed."
---

## Plain-language summary
SHCG003 appears to follow a very eccentric orbit. It was 36 times farther from the Sun than Earth in 2019, close to its nearest point, and travels out to about 300 times. One trip around the Sun takes about 2,200 years.

## Introduction
The Minor Planet Center keeps many Subaru detections that were never linked to an orbit. COIAS previously reported detections from exposures taken on 23 October 2019 (tracklet H214665). These detections remained in the Isolated Tracklet File on 24 December 2026.

## Methods
Source lists of 56 public Subaru exposures on five nights from 23 November to 2 December 2019 were linked with an orbit model at 35 to 400 au and joined with unlinked reports. The same search on ten artificially shifted skies gave no link of four or more nights. We tested the orbit on DECam images from 2017–19 and VST images from 2020. We fixed the DECam rules before examining the predicted positions.

We converted Subaru DATE-AVG from TAI to UTC and registered DECam to Gaia DR3 at each exposure epoch. The exposure table gives shifts and leave-one-star-out RMS in arcseconds. Scores come from the original searches.

## Results
Seven usable DECam images from July 2017 to September 2018 scored 13.8 together. The best of 2,000 displaced searches scored 4.6. On 21 and 22 September 2019 UTC the scores were 8.22 and 7.02. None of 2,000 displaced searches matched the weaker-night score on a common orbit. A separate VST test also had zero matches in 2,000 trials. Find_Orb with DE421 independently supports this orbit. COIAS's own positions are not used in the fit.

| Element | Value (95% range, formal) |
|---|---|
| Semi-major axis | 168.4 au (168.3 to 168.4) |
| Eccentricity | 0.7887 (0.7886 to 0.7888) |
| Perihelion | 35.567 au (35.565 to 35.569) |
| Aphelion | 301.1 au (301.0 to 301.3) |
| Inclination | 21.695° (21.695 to 21.696) |

The elements are barycentric for 20 November 2019. Subaru positions agree with the Legacy Surveys catalogue to about 0.02″.

## Discussion
Independent confirmation is pending. An earlier trial had revealed the VST source. The independent 2017–18 DECam test supports the orbit. The object is not seen in a single short DECam exposure of November 2023, which was probably too shallow. Its nearest point is only about 5.5 au beyond Neptune's orbit, so Neptune has probably shaped its orbit.
