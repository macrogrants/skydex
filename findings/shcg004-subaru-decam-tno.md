---
id: shcg004-subaru-decam-tno
name: "SHCG004 (outer classical KBO candidate)"
short_description: "Outer classical Kuiper belt object candidate with a 3.5-year observation arc"
claim: "SHCG004 is a candidate outer classical Kuiper belt object, just beyond Neptune's 2:1 resonance, with barycentric a = 48.443 ± 0.003 au, e = 0.216, i = 4.7°, q = 38.0 au and H_r ≈ 8.2. We linked a COIAS tracklet of November 2019 to Subaru HSC and DECam archive images: 55 positions on 22 nights over 3.5 years fit one orbit with 0.07″ RMS per axis."
claim_type: link
status: candidate
kind: trans-neptunian-object
uat:
  - "Trans-Neptunian objects"
  - "Classical Kuiper belt objects"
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
  - label: "Class"
    value: "outer classical (candidate)"
    dim: "stable, with no lasting resonance, in all 11 test orbits over 10 Myr"
  - label: "Orbit"
    value: "a 48.443 ± 0.003 au · e 0.216 · i 4.72°"
    dim: "barycentric · formal 1σ error"
  - label: "Perihelion and aphelion"
    value: "q 37.99 au · Q 58.90 au"
    dim: "38.2 au from the Sun in November 2019"
  - label: "Orbital period"
    value: "337 years"
    dim: "barycentric"
  - label: "Observation arc"
    value: "3.5 years, July 2016 to December 2019"
    dim: "55 positions on 22 nights: 47 Subaru HSC, 8 DECam"
  - label: "Brightness and size"
    value: "r ≈ 24.0 · H_r ≈ 8.2"
    dim: "estimated 60 to 135 km across, for albedos of 0.20 to 0.04 and V − r = 0.25"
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
    - path: findings/code/shcg004-subaru-decam-tno/notes.md
      label: "Detailed checks, failed tests and left-out data"
    - path: findings/code/shcg004-subaru-decam-tno/dynamics.csv
      label: "10 Myr integrations of the test orbits"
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
SHCG004 is a candidate Kuiper belt object (KBO), an icy body perhaps 60 to 135 km across that moves between 38 and 59 times Earth's distance from the Sun. It belongs to the outer classical belt: its orbit is stable and is not locked to Neptune's.

## Introduction
COIAS volunteers reported this object from Subaru images of 1 November 2019 (tracklet H229357). The tracklet was still in the MPC's Isolated Tracklet File, without an orbit, on 24 December 2026.

## Methods
We linked source lists from 56 Subaru HSC exposures of November and December 2019 with unlinked MPC reports. We then followed the orbit back one season at a time through DECam and Subaru data of 2018, 2017 and 2016, refitting after each season, with rules fixed in advance. To find the dynamical class, we integrated the fitted orbit and 10 others with slightly different speeds for 10 Myr with the giant planets.

## Results
In DECam images of September 2018 the object scores 7.6 without its best exposure, against 3.9 for the best of 2,000 searches at displaced positions. Subaru images of July 2016 and June 2017 show it at S/N 7 to 28. The same linking on ten artificially shifted skies gave no link of four or more nights.

No test orbit stays in a resonance with Neptune, and a stays between 48.4 and 48.6 au. With a beyond the 2:1 resonance and e below 0.24, SHCG004 is an outer classical object.

## Discussion
Independent confirmation is pending. In November 2017 SHCG004 is about 0.4 mag fainter than expected, which is unexplained. An independent fit with Find_Orb kept 54 of the 55 positions and gave a consistent orbit. It rejected Subaru visit 187590, which we did not send to the MPC.

Searches of DECam images of 2019, 2023 and 2025 did not find the object, but they recover only 33%, 16% and 25% of artificial copies, so they say little either way. Two of the eight DECam positions, both of 29 September 2016, are below S/N 4. Deeper images from 2023 or later would extend the arc.

## Corrections
- 2026-12-26: rewrote the page to be shorter and clearer and moved the detailed checks to notes.md. Added the dynamical class and the absolute magnitude. No position or orbit has changed.
