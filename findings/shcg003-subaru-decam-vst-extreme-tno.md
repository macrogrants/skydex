---
id: shcg003-subaru-decam-vst-extreme-tno
name: "SHCG003 (scattering TNO candidate)"
short_description: "Scattering TNO candidate on an orbit reaching 301 au, with a 3.4-year observation arc"
claim: "SHCG003 is a candidate scattering trans-Neptunian object with barycentric a = 168.36 ± 0.03 au, e = 0.789, i = 21.7°, q = 35.6 au, Q = 301 au and H_r ≈ 7.7. We linked a COIAS tracklet of October 2019 to Subaru HSC, DECam and VST archive images: 40 positions on 21 nights over 3.4 years fit one orbit with 0.08″ RMS per axis."
claim_type: link
status: candidate
kind: trans-neptunian-object
uat:
  - "Trans-Neptunian objects"
  - "Scattered disk objects"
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
  - label: "Class"
    value: "scattering (candidate)"
    dim: "a changes by 3 to 24 au within 10 Myr in all 11 test orbits"
  - label: "Orbit"
    value: "a 168.36 ± 0.03 au · e 0.789 · i 21.70°"
    dim: "barycentric · formal 1σ error"
  - label: "Perihelion and aphelion"
    value: "q 35.57 au · Q 301.1 au"
    dim: "36.1 au from the Sun in November 2019, near perihelion"
  - label: "Orbital period"
    value: "2,180 years"
    dim: "barycentric"
  - label: "Observation arc"
    value: "3.4 years, July 2017 to December 2020"
    dim: "40 positions on 21 nights: 32 Subaru HSC, 7 DECam, 1 VST"
  - label: "Brightness and size"
    value: "r ≈ 23.3 · H_r ≈ 7.7"
    dim: "estimated 75 to 170 km across, for albedos of 0.20 to 0.04 and V − r = 0.25"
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
    - path: findings/code/shcg003-subaru-decam-vst-extreme-tno/notes.md
      label: "Detailed checks, failed tests and left-out data"
    - path: findings/code/shcg003-subaru-decam-vst-extreme-tno/dynamics.csv
      label: "10 Myr integrations of the test orbits"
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
SHCG003 is a candidate trans-Neptunian object (TNO), an icy body perhaps 75 to 170 km across on a very elongated orbit. It was near its closest point in 2019, 36 times farther from the Sun than Earth. At its farthest it is about 300 times farther than Earth, and one orbit takes about 2,180 years.

## Introduction
COIAS volunteers reported this object from Subaru images of 23 October 2019 (tracklet H214665). The tracklet was still in the MPC's Isolated Tracklet File, without an orbit, on 24 December 2026. Its perihelion lies only about 5.5 au beyond Neptune's orbit, close enough for Neptune to change it.

## Methods
We linked source lists from 56 Subaru HSC exposures of November and December 2019 with unlinked MPC reports. We then tested the orbit on DECam images of 2017 to 2019 and VST images of 2020, with the DECam rules fixed in advance. To find the dynamical class, we integrated the fitted orbit and 10 others with slightly different speeds for 10 Myr with the giant planets.

## Results
Seven DECam images of 2017 and 2018 score 13.8 together, against 4.6 for the best of 2,000 searches at displaced positions. Five of them give positions for the fit. In DECam images of September 2019 and in VST images of 2020, none of 2,000 displaced searches did as well. The same linking on ten artificially shifted skies gave no link of four or more nights.

In every test orbit a changes by 3 to 24 au within 10 Myr. The usual limit is 1.5 au, so SHCG003 is a scattering object. One of the 11 also spends most of its time in the distant 13:1 resonance.

## Discussion
Independent confirmation is pending. An earlier trial had already revealed the VST source, so the 2017 and 2018 DECam images are the stronger test. The object is not seen in a single short DECam exposure of November 2023, which was probably too shallow. Deeper images from 2023 or later would extend the arc and test the orbit.

## Corrections
- 2026-12-26: rewrote the page to be shorter and clearer and moved the detailed checks to notes.md. Added the dynamical class and the absolute magnitude. No position or orbit has changed.
