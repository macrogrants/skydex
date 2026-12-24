---
id: shcg004-subaru-decam-tno
name: "SHCG004"
short_description: "Candidate Kuiper belt object on a 337-year orbit, seen by Subaru and DECam from 2016 to 2019"
claim: "SHCG004 is a candidate trans-Neptunian object with a = 48.44 au, e = 0.22 and perihelion 37.990 au, seen 38.2 au from the Sun in November 2019. 55 positions from Subaru HSC and DECam on 22 nights, 2016-07-03 to 2019-12-28, fit one orbit to 0.07 arcsec rms. COIAS previously reported detections from images taken on 1 November 2019. We propose the linkage."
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
  epoch_mjd: 58845.274933
identifiers:
  - "SHCG004"
summary_rows:
  - label: "Orbit"
    value: "a 48.44 au · e 0.2158 · i 4.7226°"
    dim: "formal 95% range of a: 48.44 to 48.45 au"
  - label: "Nearest and farthest"
    value: "37.990 and 58.90 au"
    dim: "formal 95% ranges: 37.988 to 37.991 and 58.89 to 58.90 au"
  - label: "Data"
    value: "47 Subaru HSC + 8 DECam positions"
    dim: "2016-07-03 to 2019-12-28 · χ² 104.1 for 104 degrees of freedom"
  - label: "Brightness"
    value: "r ≈ 24.0"
    dim: "median of 13 Subaru exposures · about 87 km across if it reflects 10% of sunlight (61 to 137 km for 20% to 4%)"
viewer_data:
  el:
    a: 48.443108
    e: 0.215786
    i: 4.722633
    node: 219.412819
    peri: 119.055364
    M0: 9.103717
    n: 0.00292514
    epoch: 2458811.969334
  obs_jd:
    - 2457573.031529
    - 2457573.037881
    - 2457573.063450
    - 2457575.073237
    - 2457575.074985
    - 2457575.085991
    - 2457575.088689
    - 2457577.000962
    - 2457599.001315
    - 2457599.020203
    - 2457600.978407
    - 2457660.622136
    - 2457660.623511
    - 2457660.624877
    - 2457929.001688
    - 2457929.079958
    - 2457929.104316
    - 2458072.547858
    - 2458378.761864
    - 2458378.763241
    - 2458378.764623
    - 2458392.717693
    - 2458760.771652
    - 2458779.732727
    - 2458779.746703
    - 2458779.760730
    - 2458783.710845
    - 2458783.725638
    - 2458783.730544
    - 2458783.735443
    - 2458783.740368
    - 2458783.750140
    - 2458788.883534
    - 2458788.958219
    - 2458788.963103
    - 2458789.713646
    - 2458789.720661
    - 2458789.727672
    - 2458789.734746
    - 2458789.748830
    - 2458792.799516
    - 2458815.709825
    - 2458815.797718
    - 2458816.708279
    - 2458816.718279
    - 2458816.728307
    - 2458816.746746
    - 2458818.718476
    - 2458818.732612
    - 2458818.746696
    - 2458819.704867
    - 2458819.722811
    - 2458837.764611
    - 2458837.771613
    - 2458845.774933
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
    - path: findings/code/shcg004-subaru-decam-tno/exposures.csv
      label: "Input images, detector IDs, midpoint weights and DECam registration offsets in arcseconds"
  repo: null
  data_inputs: "HSC-SSP Public Data Release 3; NOIRLab Astro Data Archive (DECam); MPC Isolated Tracklet File. Subaru visits are in ADES. See exposures.csv for the other frames."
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
  sources: ["MPC orbit catalogue (MPCORB, 23 December)", "MPC isolated tracklet file (23 December)", "Skydex at commit 7e8458ca", "SkyBoT"]
  result: "No independent orbit match. The COIAS identifiers appear above. SkyBoT was asked on four dates from 2016 to 2019. The only object beyond 10 au within 10 arcmin was 2013 SN106 in 2017, a well-observed object that is 43 arcmin away in 2019."
reported_to: "MPC, 2026-12-24, submissions 2026-12-24T11:01:56.152_0000CRor and 2026-12-24T11:01:57.556_0000CRos, pending review. 47 of the 55 measurements correspond to submitted exposures. The revised astrometry here is proposed for correction of the existing records. MPC application is unconfirmed."
---

## Plain-language summary
SHCG004 appears to be a small icy body beyond Neptune that circles the Sun once in about 337 years, between 38 and 59 times Earth's distance. It appears in Subaru and DECam images over three and a half years, so its orbit is well known.

## Introduction
The Minor Planet Center keeps many Subaru detections that were never linked to an orbit. COIAS previously reported detections from exposures taken on 1 November 2019 (tracklet H229357). These detections remained in the Isolated Tracklet File on 24 December 2026.

## Methods
Source lists of 56 public Subaru exposures on five nights from 23 November to 2 December 2019 were linked with an orbit model at 35 to 400 au and joined with unlinked reports. The same search on ten artificially shifted skies gave no link of four or more nights. The orbit was then followed back one season at a time through DECam and Subaru data of 2018, 2017 and 2016, refitting after each, with rules fixed in advance.

We converted Subaru DATE-AVG from TAI to UTC and registered DECam to Gaia DR3 at each exposure epoch. The exposure table gives shifts and leave-one-star-out RMS in arcseconds. Scores come from the original searches.

## Results
In DECam images of September 2018 the object scores 7.6 even without its best exposure, against 3.9 for the best of 2,000 searches at displaced places. It is also there in DECam images of 2016 and 2017, and in Subaru data of July 2016 and June 2017 at S/N 7 to 28. Our fit uses all 55 positions. Find_Orb with DE421 retained 54, excluding Subaru visit 187590, and obtained a consistent orbit. The original MPC submission omitted that visit. COIAS's own positions are not used in the fit.

| Element | Value (95% range, formal) |
|---|---|
| Semi-major axis | 48.44 au (48.44 to 48.45) |
| Eccentricity | 0.2158 (0.2157 to 0.2159) |
| Perihelion | 37.990 au (37.988 to 37.991) |
| Aphelion | 58.90 au (58.89 to 58.90) |
| Inclination | 4.7226° (4.7226 to 4.7227) |

The elements are barycentric for 24 November 2019. Subaru positions agree with the Legacy Surveys catalogue to about 0.05″.

## Discussion
Independent confirmation is pending. In November 2017 it was about 0.4 mag fainter than expected. It was not found in DECam images of 2019, 2023 or 2025, but those searches recover only 33%, 16% and 25% of artificial copies, so they do not count against it.
