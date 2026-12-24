---
id: shcg002-subaru-decam-tno
name: "SHCG002"
short_description: "A candidate Kuiper belt object tracked for six years with Subaru, DECam and CFHT"
claim: "SHCG002 is a candidate trans-Neptunian object with a = 42.19 au, e = 0.106 and perihelion 37.70 au, seen 39.0 au from the Sun in November 2019. 44 positions from Subaru HSC, DECam and CFHT on 20 nights, 2015-09-10 to 2021-10-14, fit one orbit to 0.08 arcsec rms. COIAS previously reported detections from images taken on 27 October and 2 November 2019. We propose the linkage."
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
    value: "a 42.190 au · e 0.1064 · i 12.247°"
    dim: "formal 95% range of a: 42.187 to 42.194 au"
  - label: "Nearest and farthest"
    value: "37.70 and 46.68 au"
    dim: "formal 95% ranges: 37.697 to 37.704 and 46.676 to 46.684 au"
  - label: "Data"
    value: "30 Subaru HSC + 8 DECam + 6 CFHT positions"
    dim: "2015-09-10 to 2021-10-14 · χ² 69.0 for 82 degrees of freedom"
  - label: "Brightness"
    value: "r ≈ 23.8"
    dim: "median of 5 Subaru exposures · about 98 km across if it reflects 10% of sunlight (69 to 155 km for 20% to 4%)"
viewer_data:
  el:
    a: 42.190268
    e: 0.106413
    i: 12.246803
    node: 341.461522
    peri: 322.052223
    M0: 40.679088
    n: 0.00359895
    epoch: 2458803.887299
  obs_jd:
    - 2457275.848067
    - 2457275.849372
    - 2457275.850682
    - 2457277.013222
    - 2457277.015220
    - 2457277.017221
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
    - 2459471.759082
    - 2459471.766355
    - 2459471.788181
    - 2459471.795458
    - 2459499.592443
    - 2459501.556184
reproduce:
  command: null
  files:
    - path: findings/code/shcg002-subaru-decam-tno/subaru_T09.psv
      label: "30 Subaru HSC positions (ADES)"
    - path: findings/code/shcg002-subaru-decam-tno/decam_W84.psv
      label: "8 DECam positions (ADES)"
    - path: findings/code/shcg002-subaru-decam-tno/cfht_T14.psv
      label: "6 CFHT positions (ADES)"
    - path: findings/code/shcg002-subaru-decam-tno/residuals.csv
      label: "Offsets of all 44 positions from the orbit"
    - path: findings/code/shcg002-subaru-decam-tno/orbit.csv
      label: "Barycentric elements, ecliptic J2000"
    - path: findings/code/shcg002-subaru-decam-tno/exposures.csv
      label: "Input images, detector IDs, midpoint weights and star registration offsets in arcseconds (CFHT: Gaia DR3 minus Legacy Surveys)"
  repo: null
  data_inputs: "HSC-SSP Public Data Release 3; NOIRLab Astro Data Archive (DECam); Canadian Astronomy Data Centre (CFHT); MPC Isolated Tracklet File. Subaru visits are in ADES. See exposures.csv for the other frames."
credit:
  observed_by: "Subaru HSC-SSP; DECam at Cerro Tololo (2021: programmes 2020B-0288 and 2020B-0201); CFHT MegaCam (2015: programme 15BH98)"
  measured_by: "HSC-SSP pipeline source lists (T09); Ba Cong Vu (W84, T14)"
  found_by: "First reported by COIAS (unlinked tracklets H471227 and H471225); linked and followed by Ba Cong Vu, with AI tools"
data:
  survey: "HSC-SSP, DECam archive, CFHT archive"
  release: "HSC-SSP PDR3; NOIRLab and CADC public images"
  usage_rules: "Public data. HSC cutouts are from PDR3; credit NAOJ / HSC Collaboration."
known_check:
  date: "2026-12-24"
  sources: ["MPC orbit catalogue (MPCORB, 23 December)", "MPC isolated tracklet file (23 December)", "Skydex at commit db8e4dee", "SkyBoT"]
  result: "No independent orbit match. The COIAS identifiers appear above. SkyBoT lists one distant object within 10 arcmin, 2019 UO211, whose measured positions are at least 205 arcsec away. No dated position on Skydex lies within 1,000 arcsec of the refitted orbit."
reported_to: "MPC, 2026-12-24, submission 2026-12-24T11:01:56.152_0000CRor, pending review. 24 of the 44 measurements correspond to submitted exposures. The 12 positions of 2015 and 2021 have not been sent. The revised astrometry here is proposed for correction of the existing records. MPC application is unconfirmed."
---

## Plain-language summary
SHCG002 appears to be a small icy body beyond Neptune, about 39 times farther from the Sun than Earth, on a modestly stretched orbit of about 274 years. It is now seen in images from 2015, 2019 and 2021, so its orbit is well known.

## Introduction
The Minor Planet Center keeps many Subaru detections that were never linked to an orbit. COIAS previously reported detections from exposures taken on 27 October and 2 November 2019 (tracklets H471227 and H471225). These detections remained in the Isolated Tracklet File on 24 December 2026.

## Methods
Source lists of 56 public Subaru exposures on five nights from 23 November to 2 December 2019 were linked with an orbit model at 35 to 400 au and joined with unlinked reports. The same search on ten artificially shifted skies gave no link of four or more nights. We then tested the orbit on DECam images of 21 and 22 September 2019 UTC, on DECam narrow-band images of September and October 2021 and, after refitting, on CFHT images of 10 and 11 September 2015. The rules for 2021 and 2015 were fixed before those images were downloaded. One fault in the CFHT star matching was corrected after a run on empty sky and before the object's place was examined.

We converted Subaru DATE-AVG from TAI to UTC and registered DECam and CFHT to Gaia DR3 at each exposure epoch. The exposure table gives shifts and leave-one-star-out RMS in arcseconds. Scores come from the original searches.

## Results
Each score below is compared with 2,000 searches at displaced places, and none of them did as well.

| Images | Score | Best displaced |
|---|---|---|
| DECam, 21 and 22 September 2019, weaker night | 4.07 | below 4.07 |
| DECam N708, 14 September 2021, without the best exposure | 13.2 | 3.4 |
| DECam N673, 12 to 15 October 2021, without the best exposure | 4.7 | 2.7 |
| CFHT r and gri, 10 and 11 September 2015, weaker night | 14.5 | 5.1 |

On 14 September 2021 it moved 3.2″ per hour, as predicted, while nearby stars stayed still. The two CFHT nights are 91″ apart along the orbit. In the Subaru lists of other nights, 19 of 24 exposures have a source at the predicted place, where about one is expected by chance. COIAS's own positions are not used in the fit. Find_Orb with DE421 keeps 43 of the 44 positions and gives a = 42.190 au for the same date and centre.

| Element | Value (95% range, formal) |
|---|---|
| Semi-major axis | 42.190 au (42.187 to 42.194) |
| Eccentricity | 0.1064 (0.1064 to 0.1065) |
| Perihelion | 37.701 au (37.697 to 37.704) |
| Aphelion | 46.680 au (46.676 to 46.684) |
| Inclination | 12.2468° (12.2466 to 12.2470) |

The elements are barycentric for 16 November 2019. Subaru positions agree with the Legacy Surveys catalogue to about 0.02″.

## Discussion
Confirmation by others is pending. The October 2021 images are shallow: that search finds 57 to 69% of artificial copies, and SHCG002 is clear only in their sum. In 2015 it is 0.3 mag (r) and about 0.7 mag (gri) brighter than expected from 2019, which is unexplained. A source of about r = 25 may lie under it on 11 September. Only one CFHT image of that night covers its place of 10 September, and it is empty there.

A Subaru recovery test failed. It required matches on most nights but could only count nights with at least three exposures. The 2017 DECam and 2020 VST searches missed SHCG002. Those searches recover 73% and 29% of artificial copies, so they do not rule it out.

## Corrections
- 2026-12-24: added six CFHT positions of September 2015 and six DECam positions of September and October 2021, and refitted the orbit. From the 32 positions of 2019 it was a = 42.28 au (42.16 to 42.45), e = 0.118, perihelion 37.3 au. The 32 earlier positions are unchanged.
