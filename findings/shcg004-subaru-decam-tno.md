---
id: shcg004-subaru-decam-tno
name: "SHCG004"
short_description: "Kuiper belt object on a 337-year orbit, seen by Subaru and DECam from 2016 to 2019"
claim: "SHCG004 is a candidate trans-Neptunian object with a = 48.44 au, e = 0.22 and perihelion 37.99 au, seen 38.2 au from the Sun in November 2019. 55 positions from Subaru HSC and DECam on 22 nights, 2016-07-03 to 2019-12-28, fit one orbit to 0.07 arcsec rms. COIAS reported it first, on 1 November 2019; the link and these measurements are new."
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
    - src: findings/assets/shcg004-subaru-decam-tno/2016-07-03-r.webp
      label: "Subaru HSC r · 2016-07-03 (S/N 18)"
      crosshair: [0.50, 0.50]
    - src: findings/assets/shcg004-subaru-decam-tno/2017-06-24-i.webp
      label: "Subaru HSC i · 2017-06-24 (S/N 25)"
      crosshair: [0.50, 0.50]
    - src: findings/assets/shcg004-subaru-decam-tno/2019-11-29-r.webp
      label: "Subaru HSC r · 2019-11-29 (S/N 21)"
      crosshair: [0.50, 0.50]
    - src: findings/assets/shcg004-subaru-decam-tno/2019-12-02-i.webp
      label: "Subaru HSC i · 2019-12-02 (S/N 14)"
      crosshair: [0.50, 0.50]
    - src: findings/assets/shcg004-subaru-decam-tno/2019-11-29-sky-in-december-empty.webp
      label: "Same sky as 2019-11-29 · Subaru HSC i · 2019-12-02, empty"
      crosshair: [0.50, 0.50]
coords:
  ra_deg: 351.017559
  dec_deg: -0.178336
  epoch_mjd: 58845.274923
identifiers:
  - "SHCG004"
summary_rows:
  - label: "Orbit"
    value: "a 48.44 au · e 0.2158 · i 4.723°"
    dim: "formal 95% range of a: 48.44 to 48.45 au"
  - label: "Nearest and farthest"
    value: "37.99 and 58.90 au"
    dim: "formal 95% ranges: 37.99 to 37.99 and 58.89 to 58.90 au"
  - label: "Data"
    value: "47 Subaru HSC + 8 DECam positions"
    dim: "2016-07-03 to 2019-12-28 · χ² 101.7 for 104 degrees of freedom"
  - label: "Brightness"
    value: "r ≈ 24.0"
    dim: "median of 13 Subaru exposures · about 87 km across if it reflects 10% of sunlight (61 to 137 km for 20% to 4%)"
viewer_data:
  el:
    a: 48.442868
    e: 0.215781
    i: 4.722636
    node: 219.412776
    peri: 119.058343
    M0: 9.101945
    n: 0.00292516
    epoch: 2458811.969334
  obs_jd:
    - 2457573.031518
    - 2457573.037870
    - 2457573.063440
    - 2457575.073227
    - 2457575.074974
    - 2457575.085980
    - 2457575.088678
    - 2457577.000952
    - 2457599.001304
    - 2457599.020192
    - 2457600.978397
    - 2457660.622136
    - 2457660.623511
    - 2457660.624877
    - 2457929.001678
    - 2457929.079948
    - 2457929.104305
    - 2458072.547858
    - 2458378.761864
    - 2458378.763241
    - 2458378.764623
    - 2458392.717693
    - 2458760.771640
    - 2458779.732716
    - 2458779.746692
    - 2458779.760718
    - 2458783.710834
    - 2458783.725627
    - 2458783.730533
    - 2458783.735432
    - 2458783.740357
    - 2458783.750128
    - 2458788.883524
    - 2458788.958208
    - 2458788.963092
    - 2458789.713634
    - 2458789.720650
    - 2458789.727661
    - 2458789.734734
    - 2458789.748819
    - 2458792.799504
    - 2458815.709814
    - 2458815.797708
    - 2458816.708268
    - 2458816.718268
    - 2458816.728296
    - 2458816.746735
    - 2458818.718464
    - 2458818.732600
    - 2458818.746684
    - 2458819.704856
    - 2458819.722800
    - 2458837.764599
    - 2458837.771601
    - 2458845.774923
reproduce:
  command: null
  files:
    - path: findings/code/shcg004-subaru-decam-tno/subaru_T09.psv
      label: "47 Subaru HSC positions (ADES)"
    - path: findings/code/shcg004-subaru-decam-tno/decam_W84.psv
      label: "8 DECam positions (ADES)"
    - path: findings/code/shcg004-subaru-decam-tno/residuals.csv
      label: "Offsets of all 55 positions from the orbit"
    - path: findings/code/shcg004-subaru-decam-tno/orbit.csv
      label: "Barycentric elements, ecliptic J2000"
  repo: null
  data_inputs: "HSC-SSP Public Data Release 3; NOIRLab Astro Data Archive (DECam); MPC Isolated Tracklet File. Exposure names are in the ADES files."
credit:
  observed_by: "Subaru HSC-SSP; DECam at Cerro Tololo"
  measured_by: "HSC-SSP pipeline source lists (T09); Ba Cong Vu (W84)"
  found_by: "First reported by COIAS (unlinked tracklet H229357); linked and followed by Ba Cong Vu, with AI tools"
data:
  survey: "HSC-SSP, DECam archive"
  release: "HSC-SSP PDR3; NOIRLab public images"
  usage_rules: "Public data. HSC cutouts are from PDR3; credit NAOJ / HSC Collaboration."
known_check:
  date: "2026-12-24"
  sources: ["MPC orbit catalogue (MPCORB, 23 December)", "MPC isolated tracklet file (23 December)", "Skydex at commit 170b9d9b", "SkyBoT"]
  result: "No match. SkyBoT was asked on four dates from 2016 to 2019. The only object beyond 10 au within 10 arcmin was 2013 SN106 in 2017, a well-observed object that is 43 arcmin away in 2019."
reported_to: "MPC, 2026-12-24, submissions 2026-12-24T11:01:56.152_0000CRor and 2026-12-24T11:01:57.556_0000CRos, pending review. 47 of the 55 positions here were submitted."
---

## Plain-language summary
SHCG004 is a small icy body beyond Neptune that circles the Sun once in about 337 years, between 38 and 59 times Earth's distance. It appears in Subaru and DECam images over three and a half years, so its orbit is well known.

## Introduction
The Minor Planet Center keeps many Subaru detections that were never linked to an orbit. The COIAS project reported this object on 1 November 2019 (tracklet H229357), and it stayed unlinked.

## Methods
Source lists of 56 public Subaru exposures on five nights from 23 November to 2 December 2019 were linked with an orbit model at 35 to 400 au and joined with unlinked reports. The same search on ten artificially shifted skies gave no link of four or more nights. The orbit was then followed back one season at a time through DECam and Subaru data of 2018, 2017 and 2016, refitting after each, with rules fixed in advance.

## Results
In DECam images of September 2018 the object scores 7.6 even without its best exposure, against 3.9 for the best of 2,000 searches at displaced places. It is also there in DECam images of 2016 and 2017, and in Subaru data of July 2016 and June 2017 at S/N 7 to 28. Find_Orb, an independent program, gives the same orbit. COIAS's own positions are not used in the fit.

| Element | Value (95% range, formal) |
|---|---|
| Semi-major axis | 48.44 au (48.44 to 48.45) |
| Eccentricity | 0.2158 (0.2157 to 0.2159) |
| Perihelion | 37.99 au (37.99 to 37.99) |
| Aphelion | 58.90 au (58.89 to 58.90) |
| Inclination | 4.723° (4.723 to 4.723) |

The elements are measured from the centre of mass of the Solar System, for 24 November 2019. Subaru positions agree with the Legacy Surveys catalogue to about 0.05″.

## Discussion
It stays a candidate until someone independent confirms it. In November 2017 it was about 0.4 mag fainter than expected. It was not found in DECam images of 2019, 2023 or 2025, but those searches recover only 33%, 16% and 25% of artificial copies, so they do not count against it.
