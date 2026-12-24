---
id: shcg002-subaru-decam-tno
name: "SHCG002"
short_description: "Kuiper belt object about 100 km across, followed for 98 days in 2019 Subaru images"
claim: "SHCG002 is a candidate trans-Neptunian object with a = 42.27 au, e = 0.12 and perihelion 37.3 au, seen 39.0 au from the Sun in November 2019. 32 positions from Subaru HSC and DECam on 15 nights, 2019-09-21 to 2019-12-28, fit one orbit to 0.08 arcsec rms. COIAS reported it first, on 27 October and 2 November 2019; the link and these measurements are new."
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
  epoch_mjd: 58845.274923
identifiers:
  - "SHCG002"
summary_rows:
  - label: "Orbit"
    value: "a 42.27 au · e 0.117 · i 12.25°"
    dim: "formal 95% range of a: 42.15 to 42.44 au"
  - label: "Nearest and farthest"
    value: "37.3 and 47.2 au"
    dim: "formal 95% ranges: 36.7 to 37.9 and 46.4 to 48.2 au"
  - label: "Data"
    value: "30 Subaru HSC + 2 DECam positions"
    dim: "2019-09-21 to 2019-12-28 · χ² 56.6 for 58 degrees of freedom"
  - label: "Brightness"
    value: "r ≈ 23.8"
    dim: "median of 5 Subaru exposures · about 98 km across if it reflects 10% of sunlight (69 to 155 km for 20% to 4%)"
viewer_data:
  el:
    a: 42.274630
    e: 0.117436
    i: 12.251140
    node: 341.465648
    peri: 317.252694
    M0: 43.903021
    n: 0.00358818
    epoch: 2458803.887299
  obs_jd:
    - 2458747.620334
    - 2458748.607558
    - 2458760.761153
    - 2458760.764637
    - 2458779.767703
    - 2458783.715823
    - 2458783.725627
    - 2458788.727693
    - 2458788.794942
    - 2458788.883524
    - 2458788.963092
    - 2458789.727661
    - 2458789.741732
    - 2458789.755844
    - 2458792.771070
    - 2458792.785255
    - 2458792.799504
    - 2458810.704561
    - 2458810.722161
    - 2458815.709814
    - 2458815.797708
    - 2458816.718268
    - 2458816.728296
    - 2458816.746735
    - 2458818.704274
    - 2458818.732600
    - 2458819.704856
    - 2458819.722800
    - 2458837.771601
    - 2458845.703772
    - 2458845.748574
    - 2458845.774923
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
  repo: null
  data_inputs: "HSC-SSP Public Data Release 3; NOIRLab Astro Data Archive (DECam); MPC Isolated Tracklet File. Exposure names are in the ADES files."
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
  sources: ["MPC orbit catalogue (MPCORB, 23 December)", "MPC isolated tracklet file (23 December)", "Skydex at commit 170b9d9b", "SkyBoT"]
  result: "No match. SkyBoT lists one distant object within 10 arcmin, 2019 UO211, whose measured positions are at least 205 arcsec away."
reported_to: "MPC, 2026-12-24, submission 2026-12-24T11:01:56.152_0000CRor, pending review. 24 of the 32 positions here were submitted."
---

## Plain-language summary
SHCG002 is a small icy body beyond Neptune, about 39 times farther from the Sun than Earth, on a modestly stretched orbit of about 275 years. It was followed for 98 days in late 2019 and has not been found in other years, so its orbit is only roughly known.

## Introduction
The Minor Planet Center keeps many Subaru detections that were never linked to an orbit. The COIAS project reported this object on 27 October and 2 November 2019 (tracklets H471227 and H471225), and it stayed unlinked.

## Methods
Source lists of 56 public Subaru exposures on five nights from 23 November to 2 December 2019 were linked with an orbit model at 35 to 400 au and joined with unlinked reports. The same search on ten artificially shifted skies gave no link of four or more nights. The orbit was then tested on DECam images of 20 and 21 September 2019, with a rule fixed in advance.

## Results
Of 2,000 searches at displaced places on each of the two DECam nights, none scored as high as the object. In the Subaru lists of other nights, 19 of 24 exposures have a source at the predicted place, where about one is expected by chance. Find_Orb, an independent program, gives the same orbit. COIAS's own positions are not used in the fit.

| Element | Value (95% range, formal) |
|---|---|
| Semi-major axis | 42.27 au (42.15 to 42.44) |
| Eccentricity | 0.117 (0.101 to 0.136) |
| Perihelion | 37.3 au (36.7 to 37.9) |
| Aphelion | 47.2 au (46.4 to 48.2) |
| Inclination | 12.25° (12.24 to 12.26) |

The elements are measured from the centre of mass of the Solar System, for 16 November 2019. Subaru positions agree with the Legacy Surveys catalogue to about 0.02″.

## Discussion
It stays a candidate until someone independent confirms it. All sightings are from one season. It failed one of our own tests, which asked for a match on most Subaru nights but could not count nights with only one or two exposures. It was also not found in DECam images of 2017 or VST images of 2020; those searches recover 73% and 29% of artificial copies, so they do not rule it out. A detection in any other year would settle the orbit.
