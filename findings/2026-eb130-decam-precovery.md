---
id: 2026-eb130-decam-precovery
name: "2026 EB130"
short_description: "DECam images from 2013 extend Rubin’s 13-day arc to nearly 13 years"
claim: "Five proposed DECam precovery positions from 2013, 2016 and 2021 link to the 28 published Rubin observations of 2026 EB130 and give a barycentric semimajor axis of 46.72 au."
claim_type: precovery
status: candidate
kind: trans-neptunian-object
uat:
  - "Trans-Neptunian objects"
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
  - label: "Observed arc"
    value: "7 May 2013 to 25 March 2026"
    dim: "5 DECam precoveries and 28 published Rubin positions"
  - label: "Barycentric orbit"
    value: "a 46.724 au · e 0.2004 · i 9.112°"
    dim: "Perihelion 37.36 au · aphelion 56.09 au"
  - label: "Fit"
    value: "χ² 23.34 for 60 degrees of freedom"
    dim: "Formal uncertainty in a is 0.013 au"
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
Rubin Observatory tracked 2026 EB130 for 13 days. We found a moving source in images taken nearly 13 years earlier. If the link holds, this object stays between about 37 and 56 times Earth’s distance from the Sun.

## Introduction
The [JPL short-arc solution](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2026%20EB130&full-prec=true) E2026O11 gave a poorly constrained semimajor axis near 2,353 au. We tested the identification using earlier images from the Dark Energy Camera.

## Methods
Four of 500 displaced searches matched or exceeded the initial score in 2023–25 images. We fixed predictions and test rules before opening older images. The 2021 result informed the 2013 and 2016 predictions. We tested those two years separately.

We registered the images against Gaia DR3, subtracted and masked catalogued sources in 2013 and 2016, and combined matched-filter maps along the predicted motion. We searched for a common shift inside the three-sigma prediction region. The control counts below compare the same search at displaced positions.

## Results
The source moved 33″ between 7 and 9 May 2013. Each position was empty on the other night, despite a galaxy near the first position. We measured all three exposures separately. For each later year we report one stack at the mean UTC midpoint.

| Year | Combined S/N | Controls as high |
|---|---:|---:|
| 2013 | 14.3 | 1 of 1,899 |
| 2016 | 6.9 | 4 of 1,979 |
| 2021 | 5.65 | 1 of 2,000 |

The 2021 pair moved 1.52″ against 1.46″ predicted. Fixed-sky stacking gave S/N 2.69. In 2016 the fixed-sky score was 6.1, so that stack alone gives little evidence of motion.

## Discussion
Fitting the five DECam and 28 Rubin positions gives barycentric a = 46.724 ± 0.013 au. We used a Sun and four giant planet model, a broad velocity prior and a shared 0.03″ nightly error. The uncertainty is formal. Omitting each stack in turn predicts its position within 0.31″. The 2023–25 measurements are excluded.

To check the linkage, combine the attached ADES with the 28 published MPC 80-column positions in Find_Orb using DE421. It retained all 33 with mean residual 0.08″. The heliocentric semimajor axis was 46.82 au with both stacks and 46.88 au without them at 25 March 2026. Independent confirmation is pending.
