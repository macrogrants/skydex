---
id: shcg002-subaru-decam-tno
name: "SHCG002 (TNO candidate near the 5:3 resonance)"
short_description: "TNO candidate in or near Neptune's 5:3 resonance, with a 6.1-year observation arc"
claim: "SHCG002 is a candidate trans-Neptunian object in or near Neptune's 5:3 mean-motion resonance, with barycentric a = 42.190 ± 0.002 au, e = 0.106, i = 12.2°, q = 37.7 au and H_r ≈ 7.9. We linked two COIAS tracklets of October and November 2019 to Subaru HSC, DECam and CFHT archive images: 44 positions on 20 nights over 6.1 years fit one orbit with 0.08″ RMS per axis."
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
  - label: "Class"
    value: "undecided: 5:3 resonant or hot classical (candidate)"
    dim: "6 of 41 test orbits stay in the resonance for 10 Myr, 27 more for over half of it"
  - label: "Orbit"
    value: "a 42.190 ± 0.002 au · e 0.106 · i 12.25°"
    dim: "barycentric · formal 1σ error"
  - label: "Perihelion and aphelion"
    value: "q 37.70 au · Q 46.68 au"
    dim: "39.0 au from the Sun in November 2019"
  - label: "Orbital period"
    value: "274 years"
    dim: "barycentric"
  - label: "Observation arc"
    value: "6.1 years, September 2015 to October 2021"
    dim: "44 positions on 20 nights: 30 Subaru HSC, 8 DECam, 6 CFHT"
  - label: "Brightness and size"
    value: "r ≈ 23.8 · H_r ≈ 7.9"
    dim: "estimated 70 to 155 km across, for albedos of 0.20 to 0.04 and V − r = 0.25"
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
    - path: findings/code/shcg002-subaru-decam-tno/notes.md
      label: "Detailed checks, failed tests and left-out data"
    - path: findings/code/shcg002-subaru-decam-tno/dynamics.csv
      label: "10 Myr integrations of the test orbits"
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
SHCG002 is a candidate trans-Neptunian object (TNO), an icy body perhaps 70 to 155 km across that was 39 times farther from the Sun than Earth in 2019. Its orbit is in or near the 5:3 resonance, in which an object circles the Sun three times for every five orbits of Neptune.

## Introduction
COIAS volunteers reported this object from Subaru images of 27 October and 2 November 2019 (tracklets H471227 and H471225). Both were still in the MPC's Isolated Tracklet File, without an orbit, on 24 December 2026.

## Methods
We linked source lists from 56 Subaru HSC exposures of November and December 2019 with unlinked MPC reports. We then predicted the object's place in DECam images of 2019 and 2021 and CFHT images of 2015. The rules for 2021 and 2015 were fixed before those images were downloaded. To find the dynamical class, we integrated the fitted orbit and 40 others drawn from its full uncertainties for 10 Myr with the giant planets.

## Results
SHCG002 is found in the DECam images of 2019 and 2021 and the CFHT images of 2015. In each case none of 2,000 searches at displaced positions did as well. The same linking on ten artificially shifted skies gave no link of four or more nights.

All 41 test orbits librate in the 5:3 resonance for part of the 10 Myr, 33 of them for more than half of it, but only 6 throughout. The amplitude is large, typically about 140°, so the orbit lies near the edge of the resonance. If it is not resonant, SHCG002 is a hot classical object.

## Discussion
Independent confirmation is pending. In September 2015 SHCG002 is 0.3 mag (r) and about 0.7 mag (gri) brighter than the 2019 data predict, which is unexplained. A source of about r = 25 may lie under it on 11 September. The October 2021 images are shallow and show it clearly only when summed.

Find_Orb keeps 43 of the 44 positions and gives the same a. One Subaru recovery test failed. It required matches on most nights but could only count nights with at least three exposures. Searches of DECam images of 2017 and VST images of 2020 missed the object, but they recover only 73% and 29% of artificial copies, so they do not rule it out. An independent measurement of the archive images, or new ones, would test the link.

## Corrections
- 2026-12-24: added six CFHT positions of September 2015 and six DECam positions of September and October 2021, and refitted the orbit. From the 32 positions of 2019 it was a = 42.28 au (42.16 to 42.45), e = 0.118, perihelion 37.3 au. The 32 earlier positions are unchanged.
- 2026-12-26: rewrote the page to be shorter and clearer and moved the detailed checks to notes.md. Added the dynamical class and the absolute magnitude. No position or orbit has changed.
