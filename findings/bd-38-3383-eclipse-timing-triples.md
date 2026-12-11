---
id: bd-38-3383-eclipse-timing-triples
name: "BD+38 3383 and three more Gaia DR4 outer orbits seen in eclipse timing"
batch_count: 4
short_description: "Eclipses arrive 3 minutes late and early as a third star swings the pair around"
claim: "Eclipse timing confirms the Gaia DR4 outer orbit of BD+38 3383 as a hierarchical triple (184 +/- 5 s delay vs 180 s predicted); TYC 4288-1592-1 and HD 66647 are probable triples, ATO J252.7030-13.8665 a candidate, and TYC 3926-1844-1 is refuted."
claim_type: confirmation
kind: "hierarchical triple stars (eclipse timing)"
moving: false
discoverer: "Jack Wallner (@4Jackle4), with Claude (Anthropic)"
discovered_date: "2026-12-03"
viewer: data-plot
viewer_data:
  plot:
    mode: timeseries
    x_label: "BTJD (BJD - 2457000)"
    y_label: "Eclipse timing O-C (s)"
    series:
      - label: "BD+38 3383 TESS eclipse 1"
        points: [[1686.09, 259.74, 8.6719], [1692.39, 247.083, 8.88896], [1699, 266.162, 16.1269], [1704.98, 240.575, 9.39333], [1709.18, 250.717, 6.08623], [2013.52, -41.4217, 10.0632], [2019.29, -80.5235, 13.235], [2026.12, -84.7324, 23.3066], [2032.41, -75.8624, 6.62198], [2393.43, 109.918, 4.44986], [2399.73, 95.7777, 4.52313], [2406.03, 109.587, 7.84104], [2412.32, 62.5426, 5.41601], [2417.05, 104.529, 8.06632], [2422.82, 118.988, 5.20792], [2429.12, 68.1739, 6.88274], [2435.41, 60.5683, 11.7915], [2441.71, 21.6842, 17.0153], [2445.91, 70.3078, 10.3945], [2747.1, -226.38, 7.08255], [2753.4, -211.872, 13.0647], [2759.7, -212.676, 9.56559], [2765.99, -212.929, 9.81182], [2773.34, -200.263, 7.12696], [2779.64, -154.378, 7.21046], [2786.46, -187.128, 6.68228], [2792.23, -96.4058, 14.5875], [2795.9, -107.727, 5.75595], [3482.79, 27.5423, 6.75377], [3489.08, 37.017, 5.67651], [3495.38, 34.241, 10.4194], [3501.68, 19.4109, 10.8598], [3505.87, 52.8181, 4.87687], [3509.02, 43.4775, 5.72624], [3515.32, 4.30189, 4.58984], [3521.62, 24.9531, 4.39393], [3527.91, 20.2207, 8.06541], [3532.11, 27.4972, 4.84429]]
      - label: "BD+38 3383 TESS eclipse 2"
        points: [[1686.64, 268.275, 17.6751], [1692.94, 239.802, 15.2177], [1699.76, 325.208, 11.7865], [1705.53, 280.519, 15.7292], [1709.73, 279.036, 10.8491], [2013.03, -48.2616, 14.6277], [2019.32, -47.6925, 31.5247], [2025.62, -80.1166, 23.0637], [2031.92, -94.2506, 13.8961], [2393.99, 152.668, 8.16022], [2400.28, 149.82, 10.3952], [2406.9, 154.674, 14.298], [2412.88, 156.704, 8.82704], [2417.6, 173.448, 10.7271], [2423.37, 157.059, 9.20935], [2429.67, 118.52, 15.6051], [2436.49, 82.4648, 26.5667], [2442.26, 88.2479, 20.0374], [2445.94, 144.64, 6.50535], [2746.61, -227.474, 7.82253], [2752.9, -267.272, 12.0191], [2759.72, -182.715, 20.7919], [2765.5, -191.685, 12.3197], [2772.84, -238.453, 11.9024], [2779.14, -166.65, 9.41946], [2785.96, -181.87, 9.58884], [2791.73, -110.282, 13.8468], [2795.41, -116.827, 9.42774], [3483.34, 9.08741, 5.24907], [3489.63, 16.2373, 6.1682], [3495.93, -34.6645, 9.97212], [3502.23, 42.803, 9.25429], [3505.9, 54.3026, 7.133], [3509.57, 1.82134, 5.84225], [3515.87, 0.110252, 8.32452], [3522.69, 26.2715, 7.58617], [3528.47, 7.99341, 10.3641], [3532.66, 68.5245, 7.15385]]
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 60
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: 284.761729750252
  dec_deg: 38.2223773119381
  epoch_mjd: null
identifiers: ["BD+38 3383", "Gaia DR4 2100093047575452032", "TYC 4288-1592-1", "HD 66647", "ATO J252.7030-13.8665", "TYC 3926-1844-1"]
summary_rows:
  - label: "BD+38 3383"
    value: "delay 184 +/- 5 s vs 180 s predicted, outer P 604.6 d"
  - label: "TYC 4288-1592-1"
    value: "195 +/- 25 s, probable"
  - label: "HD 66647"
    value: "172 +/- 25 s, probable"
  - label: "TYC 3926-1844-1"
    value: "refuted"
reproduce:
  command: "Download code.zip from https://doi.org/10.5281/zenodo.24784850 and follow its README"
  files:
    - path: findings/code/bd-38-3383-eclipse-timing-triples/bd383383_TESS_sap_timings.csv
      label: "BD+38 3383 TESS eclipse times and O-C"
    - path: findings/code/bd-38-3383-eclipse-timing-triples/predictions.csv
      label: "Predicted delays and RV amplitudes from the DR4 photocentre orbits"
  repo: "https://doi.org/10.5281/zenodo.24784850"
  data_inputs: "Gaia DR4 NSS orbits and RVS epochs; TESS and Kepler light curves (MAST); ASAS-SN Sky Patrol V3"
credit:
  observed_by: "ESA Gaia; NASA TESS; Kepler; ASAS-SN"
  measured_by: "Gaia DPAC (DR4); TESS-SPOC; ASAS-SN Sky Patrol V3"
  found_by: "Jack Wallner, with Claude (Anthropic) and OpenAI models as analysis agents"
data:
  survey: "Gaia; TESS; Kepler; ASAS-SN"
  release: "Gaia DR4; TESS; Kepler"
  usage_rules: "Public data; no proprietary pixels used"
known_check:
  date: "2026-12-03"
  sources: ["SIMBAD bibliography", "VSX", "Tokovinin MSC", "Kepler and TESS eclipsing-binary catalogues", "IJspeert OBA list", "timing papers by Gaia, TIC, KIC names", "arXiv announcements of 2026-12-02 and 03", "Skydex index (2026-12-11; later entries that list some of these stars are noted under Open questions)"]
  result: "To our knowledge the first eclipse-timing confirmations of these outer orbits; KIC 5039441 is a known triple used as control."
reported_to: "Zenodo doi:10.5281/zenodo.24784851 (2026-12-03); research note submitted to Research Notes of the AAS"
---

## Evidence
- Only the amplitude of the light-travel-time delay and of the pair's reflex RV were fitted, on the fixed Gaia DR4 outer orbit.
- BD+38 3383: 76 TESS timings in eight sectors give 184 +/- 5 s against 180 s predicted from the photocentre orbit, checking the DR4 orbit size to 2%; both eclipse types move together; 32 RV epochs give an 11.2 +/- 2.6 km/s reflex.
- Controls: two non-triple eclipsing binaries per system through the same pipeline and Gaia orbit; none of the 10 with usable TESS timing shows a signal (largest 1.4 sigma), and delays injected into them come back within 1.5 sigma.
- Known triple KIC 5039441 recovered: 194 +/- 4 s on the 675.7 d Gaia orbit.

## Measured
- TYC 4288-1592-1: 195 +/- 25 s on the 625.4 d orbit. HD 66647: 172 +/- 25 s on the 241.4 d orbit. ATO J252.7030-13.8665: 400 +/- 73 s from ASAS-SN on the 1,279 d orbit.
- TYC 3926-1844-1: no eclipse and an RV reflex of -0.36 +/- 0.72 km/s against 4.39 km/s predicted, so the proposed eclipsing triple is refuted.

## Inferred
- Tertiary masses follow from the delay and the Gaia inclination under a faint-tertiary assumption (predictions.csv).

## Confidence
Computed: delay amplitudes and control tests. Judgment call: "probable" and "candidate" labels where sampling limits significance.

## Left out
- The full timing tables, RV fits and controls are in triples_evidence.zip in the Zenodo record.

## Open questions
- Independent high-resolution spectra at outer quadratures would detect the third star directly.

## Corrections
