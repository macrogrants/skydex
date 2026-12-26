---
id: 2026-eb130-decam-precovery
name: "2026 EB130 (hot classical KBO, candidate precoveries to 2013)"
short_description: "Candidate DECam precoveries extend the observation arc from 13 days to 12.9 years and give a hot classical KBO orbit"
claim: "Five candidate DECam precovery positions from 2013, 2016 and 2021 extend the observation arc of the Rubin discovery 2026 EB130 from 13 days to 12.9 years. If they hold, it is a hot classical Kuiper belt object with barycentric a = 46.72 ± 0.01 au, e = 0.200, i = 9.1° and q = 37.4 au, not the a ≈ 2,350 au of the JPL orbit from the 13-day arc."
claim_type: precovery
status: candidate
kind: trans-neptunian-object
uat:
  - "Trans-Neptunian objects"
  - "Classical Kuiper belt objects"
  - "Orbit determination"
moving: true
discoverer: "Rubin Observatory (discovery), Ba Cong Vu (@souhhcong) (precovery)"
affiliation: "Independent researcher"
discovered_date: "2026-12-24"
viewer: solar-orbit
images:
  crosshair: false
  fov_arcsec: 10
  cutout_label: "DECam matched-filter S/N, 10 arcsec wide, north up, east left. Black −3, white +7. Masks shown at zero."
  cutouts:
    - src: findings/assets/2026-eb130-decam-precovery/204976.webp
      label: "7 May 2013 · r · 204976 · S/N 6.4"
      crosshair: [0.5, 0.5]
    - src: findings/assets/2026-eb130-decam-precovery/204984.webp
      label: "7 May 2013 · r · 204984 · S/N 7.5"
      crosshair: [0.5, 0.5]
    - src: findings/assets/2026-eb130-decam-precovery/205128.webp
      label: "9 May 2013 · r · 205128 · S/N 10.5"
      crosshair: [0.5, 0.5]
    - src: findings/assets/2026-eb130-decam-precovery/may7-field-on-may9.webp
      label: "Control · 9 May at the first 7 May position"
      crosshair: [0.5, 0.5]
    - src: findings/assets/2026-eb130-decam-precovery/march2016.webp
      label: "28 March 2016 · VR · 5 exposures · S/N 6.9"
      crosshair: [0.5, 0.5]
    - src: findings/assets/2026-eb130-decam-precovery/march2021.webp
      label: "4 March 2021 · i · 2 exposures · S/N 5.7"
      crosshair: [0.5, 0.5]
coords:
  ra_deg: 167.345795
  dec_deg: -0.028008
  epoch_mjd: 56419.978395498
identifiers: ["2026 EB130", "K26ED0B"]
summary_rows:
  - label: "Class"
    value: "hot classical (if the precoveries hold)"
    dim: "stable, with no lasting resonance, in all 11 test orbits over 10 Myr"
  - label: "Orbit"
    value: "a 46.72 ± 0.01 au · e 0.200 · i 9.11°"
    dim: "barycentric · formal 1σ error"
  - label: "Perihelion and aphelion"
    value: "q 37.36 au · Q 56.09 au"
    dim: "41.1 au from the Sun in March 2026"
  - label: "Orbital period"
    value: "319 years"
    dim: "barycentric"
  - label: "Observation arc"
    value: "12.9 years, May 2013 to March 2026"
    dim: "5 DECam precoveries and 28 published Rubin positions · was 13 days"
  - label: "Brightness and size"
    value: "i ≈ 23.4 · H_i ≈ 7.3"
    dim: "estimated 70 to 190 km across, for albedos of 0.20 to 0.04 and V − i of 0.4 to 0.9"
viewer_data:
  el:
    a: 46.7242345133
    e: 0.2003861811
    i: 9.1115817714
    node: 316.9062370237
    peri: 169.2876754233
    M0: 44.0425383698
    n: 0.0030880240
    epoch: 2461124.7118017594
  obs_jd:
    - 2456420.47839550
    - 2456420.49901883
    - 2456421.50539981
    - 2457475.55871141
    - 2459277.65574869
    - 2461111.73677155
    - 2461111.73719226
    - 2461111.74021845
    - 2461111.74192176
    - 2461111.74363015
    - 2461111.74492515
    - 2461111.74621015
    - 2461112.74393385
    - 2461113.73204836
    - 2461113.73462795
    - 2461113.73676166
    - 2461113.73763806
    - 2461113.74063495
    - 2461114.72875556
    - 2461114.72917416
    - 2461114.73004196
    - 2461114.73688235
    - 2461114.73858166
    - 2461118.71914135
    - 2461118.72000885
    - 2461118.72258306
    - 2461118.72299976
    - 2461118.72686315
    - 2461124.70371036
    - 2461124.70499625
    - 2461124.70583355
    - 2461124.70799875
    - 2461124.71100116
reproduce:
  command: null
  files:
    - path: findings/code/2026-eb130-decam-precovery/2026-EB130-W84.psv
      label: "Five DECam precoveries in ADES"
    - path: findings/code/2026-eb130-decam-precovery/exposures.csv
      label: "Ten input images, midpoints and predicted motion relative to the group mean"
    - path: findings/code/2026-eb130-decam-precovery/residuals.csv
      label: "33 input positions in degrees, uncertainties and observed minus computed offsets in arcseconds"
    - path: findings/code/2026-eb130-decam-precovery/orbit.csv
      label: "Barycentric orbit in the J2000 ecliptic at the last Rubin observation"
    - path: findings/code/2026-eb130-decam-precovery/notes.md
      label: "Detailed checks, failed tests and left-out data"
    - path: findings/code/2026-eb130-decam-precovery/dynamics.csv
      label: "10 Myr integrations of the test orbits"
  repo: null
  data_inputs: "NOIRLab Astro Data Archive DECam images and masks. MPC observations of 2026 EB130. Gaia DR3 and DESI Legacy Imaging Surveys."
credit:
  observed_by: "DECam on the Víctor M. Blanco 4 m Telescope at CTIO and Rubin Observatory (X05)"
  measured_by: "Ba Cong Vu (DECam) and Rubin Observatory (published X05 positions)"
  found_by: "Rubin Observatory discovered 2026 EB130. Ba Cong Vu identified the proposed precoveries with AI assistance."
data:
  survey: "DECam and Rubin Observatory"
  release: "Public NOIRLab archive images and published MPC astrometry"
  usage_rules: "DECam image products from CTIO/NOIRLab/NSF/AURA. Proposal IDs are in exposures.csv."
known_check:
  date: "2026-12-24"
  sources: ["MPC observations", "JPL SBDB E2026O11", "Local MPC orbit catalogue", "SkyDex 7e8458ca"]
  result: "Known object. The MPC arc held 28 X05 observations from March 2026. No competing catalogue orbit was found at the archival detections. No SkyDex match by designation or orbit. DSO0009, DSO0089 and DSO0090 are separate objects."
reported_to: "MPC, 24 December 2026, submission 2026-12-24T11:54:41.889_0000CRpK. Five W84 precoveries submitted, pending review."
---

## Plain-language summary
2026 EB130 is a Kuiper belt object (KBO) that Rubin Observatory discovered in March 2026 and followed for 13 days, too short to know its orbit. We found what appears to be the same object in archive images going back to 2013, called precoveries. They give an ordinary Kuiper belt orbit between 37 and 56 times Earth's distance from the Sun.

## Introduction
The [JPL orbit](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2026%20EB130&full-prec=true) (solution E2026O11) uses only the 13-day arc. It gives a ≈ 2,350 au and e ≈ 0.99, with very large uncertainties.

## Methods
A lead in DECam and VST images of 2023 to 2025 gave a first orbit. We used it to predict the object's place in DECam images of 2021, then 2013 and 2016, with the predictions and pass rules fixed before opening the images. The search was repeated at about 2,000 displaced positions for each year. To find the dynamical class, we integrated the fitted orbit and 10 others with slightly different speeds for 10 Myr with the giant planets.

## Results
The object moved 33″ between 7 and 9 May 2013, and each position is empty on the other night.

| Year | Combined S/N | Displaced searches as strong |
|---|---:|---:|
| 2013 | 14.3 | 1 of 1,899 |
| 2016 | 6.9 | 4 of 1,979 |
| 2021 | 5.65 | 1 of 2,000 |

The 5 DECam and 28 Rubin positions fit one orbit with χ² = 23.3 for 60 degrees of freedom. The RMS is 0.07″ per axis. No test orbit stays in a resonance with Neptune, and i stays between 8° and 12°, so this is a hot classical orbit.

## Discussion
The precoveries stay candidates until someone independent confirms them. The 2013 images carry most of the weight. The 2016 stack scores almost as well when it is not shifted along the motion (6.1 against 6.9), so alone it says little about motion.

The 2023 to 2025 lead is weak, with 4 of 500 displaced searches as strong, and its positions are not in the fit. A separate Find_Orb fit keeps all 33 positions and gives a heliocentric a of 46.82 au. New images in the 2027 season would test the orbit.

## Corrections
- 2026-12-26: rewrote the page to be shorter and clearer and moved the detailed checks to notes.md. Added the dynamical class, the magnitudes and the size range. No position or orbit has changed. Corrected residuals.csv: the east offsets of the 28 Rubin positions were wrong by a full turn in right ascension. The fit was not affected.
