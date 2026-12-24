---
id: shcg002-subaru-decam-tno
name: "SHCG002"
short_description: "A candidate Kuiper belt object tracked for 98 days with Subaru and DECam"
claim: "SHCG002 is a candidate trans-Neptunian object with a = 42.28 au, e = 0.12 and perihelion 37.3 au, seen 39.0 au from the Sun in November 2019. 32 positions from Subaru HSC and DECam on 15 nights, 2019-09-21 to 2019-12-28, fit one orbit to 0.07 arcsec rms. COIAS previously reported detections from images taken on 27 October and 2 November 2019. We propose the linkage."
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
    - src: findings/assets/shcg002-subaru-decam-tno/2019-11-28-g.webp
      label: "Subaru HSC g · 2019-11-28 (S/N 10)"
      crosshair: [0.50, 0.50]
    - src: findings/assets/shcg002-subaru-decam-tno/2019-11-29-r.webp
      label: "Subaru HSC r · 2019-11-29 (S/N 27)"
      crosshair: [0.50, 0.50]
    - src: findings/assets/shcg002-subaru-decam-tno/2019-12-02-i.webp
      label: "Subaru HSC i · 2019-12-02 (S/N 19)"
      crosshair: [0.50, 0.50]
    - src: findings/assets/shcg002-subaru-decam-tno/2019-11-29-sky-in-december-empty.webp
      label: "Same sky as 2019-11-29 · Subaru HSC i · 2019-12-02, empty"
      crosshair: [0.50, 0.50]
coords:
  ra_deg: 351.224896
  dec_deg: -1.117569
  epoch_mjd: 58845.274933
identifiers:
  - "SHCG002"
summary_rows:
  - label: "Orbit"
    value: "a 42.28 au · e 0.118 · i 12.25°"
    dim: "formal 95% range of a: 42.16 to 42.45 au"
  - label: "Nearest and farthest"
    value: "37.3 and 47.3 au"
    dim: "formal 95% ranges: 36.6 to 37.9 and 46.4 to 48.3 au"
  - label: "Data"
    value: "30 Subaru HSC + 2 DECam positions"
    dim: "2019-09-21 to 2019-12-28 · χ² 55.6 for 58 degrees of freedom"
  - label: "Brightness"
    value: "r ≈ 23.8"
    dim: "median of 5 Subaru exposures · about 98 km across if it reflects 10% of sunlight (69 to 155 km for 20% to 4%)"
viewer_data:
  el:
    a: 42.281402
    e: 0.118279
    i: 12.251635
    node: 341.466121
    peri: 316.932107
    M0: 44.106958
    n: 0.00358732
    epoch: 2458803.887299
  obs_jd:
    - 2458747.620334
    - 2458748.607558
    - 2458760.761164
    - 2458760.764649
    - 2458779.767715
    - 2458783.715833
    - 2458783.725638
    - 2458788.727705
    - 2458788.794953
    - 2458788.883534
    - 2458788.963103
    - 2458789.727672
    - 2458789.741743
    - 2458789.755856
    - 2458792.771082
    - 2458792.785267
    - 2458792.799516
    - 2458810.704572
    - 2458810.722172
    - 2458815.709825
    - 2458815.797718
    - 2458816.718279
    - 2458816.728307
    - 2458816.746746
    - 2458818.704285
    - 2458818.732612
    - 2458819.704867
    - 2458819.722811
    - 2458837.771613
    - 2458845.703782
    - 2458845.748585
    - 2458845.774933
reproduce:
  command: null
  files:
    - path: findings/code/shcg002-subaru-decam-tno/subaru_T09.psv
      label: "30 Subaru HSC positions (ADES)"
    - path: findings/code/shcg002-subaru-decam-tno/decam_W84.psv
      label: "2 DECam positions (ADES)"
    - path: findings/code/shcg002-subaru-decam-tno/residuals.csv
      label: "Offsets of all 32 positions from the orbit"
    - path: findings/code/shcg002-subaru-decam-tno/orbit.csv
      label: "Barycentric elements, ecliptic J2000"
    - path: findings/code/shcg002-subaru-decam-tno/exposures.csv
      label: "Input images, detector IDs, midpoint weights and DECam registration offsets in arcseconds"
  repo: null
  data_inputs: "HSC-SSP Public Data Release 3; NOIRLab Astro Data Archive (DECam); MPC Isolated Tracklet File. Subaru visits are in ADES. See exposures.csv for the other frames."
credit:
  observed_by: "Subaru HSC-SSP; DECam at Cerro Tololo"
  measured_by: "HSC-SSP pipeline source lists (T09); Ba Cong Vu (W84)"
  found_by: "First reported by COIAS (unlinked tracklets H471227 and H471225); linked and followed by Ba Cong Vu, with AI tools"
data:
  survey: "HSC-SSP, DECam archive"
  release: "HSC-SSP PDR3; NOIRLab public images"
  usage_rules: "Public data. HSC cutouts are from PDR3; credit NAOJ / HSC Collaboration."
known_check:
  date: "2026-12-24"
  sources: ["MPC orbit catalogue (MPCORB, 23 December)", "MPC isolated tracklet file (23 December)", "Skydex at commit 7e8458ca", "SkyBoT"]
  result: "No independent orbit match. The COIAS identifiers appear above. SkyBoT lists one distant object within 10 arcmin, 2019 UO211, whose measured positions are at least 205 arcsec away."
reported_to: "MPC, 2026-12-24, submission 2026-12-24T11:01:56.152_0000CRor, pending review. 24 of the 32 measurements correspond to submitted exposures. The revised astrometry here is proposed for correction of the existing records. MPC application is unconfirmed."
---

## Plain-language summary
SHCG002 appears to be a small icy body beyond Neptune, about 39 times farther from the Sun than Earth, on a modestly stretched orbit of about 275 years. It was followed for 98 days in late 2019 and has not been found in other years, so its orbit is only roughly known.

## Introduction
The Minor Planet Center keeps many Subaru detections that were never linked to an orbit. COIAS previously reported detections from exposures taken on 27 October and 2 November 2019 (tracklets H471227 and H471225). These detections remained in the Isolated Tracklet File on 24 December 2026.

## Methods
Source lists of 56 public Subaru exposures on five nights from 23 November to 2 December 2019 were linked with an orbit model at 35 to 400 au and joined with unlinked reports. The same search on ten artificially shifted skies gave no link of four or more nights. We then tested the orbit on DECam images taken on 21 and 22 September 2019 UTC.

We converted Subaru DATE-AVG from TAI to UTC and registered DECam to Gaia DR3 at each exposure epoch. The exposure table gives shifts and leave-one-star-out RMS in arcseconds. Scores come from the original searches.

## Results
We scored each trial orbit by its weaker DECam night. The winning orbit scored 5.10 and 4.07. The ADES remarks give the local stack peaks after centering, 5.1 on each night. None of 2,000 displaced searches matched its weaker-night score. In the Subaru lists of other nights, 19 of 24 exposures have a source at the predicted place, where about one is expected by chance. Find_Orb with DE421 independently supports this orbit. COIAS's own positions are not used in the fit.

| Element | Value (95% range, formal) |
|---|---|
| Semi-major axis | 42.28 au (42.16 to 42.45) |
| Eccentricity | 0.118 (0.102 to 0.137) |
| Perihelion | 37.3 au (36.6 to 37.9) |
| Aphelion | 47.3 au (46.4 to 48.3) |
| Inclination | 12.25° (12.24 to 12.26) |

The elements are barycentric for 16 November 2019. Subaru positions agree with the Legacy Surveys catalogue to about 0.02″.

## Discussion
Independent confirmation is pending. A Subaru recovery test failed. It required matches on most nights but could only count nights with at least three exposures. The 2017 DECam and 2020 VST searches missed SHCG002. Those searches recover 73% and 29% of artificial copies, so they do not rule it out. A second season would constrain the orbit.
