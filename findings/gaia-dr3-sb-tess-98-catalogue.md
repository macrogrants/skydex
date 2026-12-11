---
id: gaia-dr3-sb-tess-98-catalogue
name: "98 Gaia DR3 binaries tied to TESS by orbital phase"
batch_count: 98
short_description: "98 bright binaries whose TESS dips land where their Gaia orbits predict"
claim: "98 bright Gaia DR3 spectroscopic binaries vary in TESS at the Gaia orbital period with minima at the Gaia-predicted conjunctions; 74 are first variable-star classifications, 11 reclassify a published signal, 12 were already published and 1 is a candidate."
claim_type: new discovery
kind: "variable stars in spectroscopic binaries (EA, EB, ELL, HB, ROT, RS)"
moving: false
discoverer: "Jack Wallner (@4Jackle4), with Claude (Anthropic)"
discovered_date: "2026-11-27"
viewer: data-plot
viewer_data:
  plot:
    mode: scatter
    x_label: "Gaia DR3 orbital period (d)"
    y_label: "TESS minus Gaia period (ppm)"
    y_ref: 0
    series:
      - label: "first classification (74)"
        points: [[9.40315, 26.1558, 43.9239], [9.77766, 11.3448, 103.51], [7.12562, 86.1817, 64.8331], [7.81276, -1.78061, 29.9705], [5.05362, 20.9586, 99.3877], [1.38542, 3.45286, 3.32985], [9.08483, -3.80278, 75.9259], [4.20518, 18.0188, 20.02], [7.36322, -87.8472, 133.1], [6.64777, -49.2877, 27.6991], [5.42195, -23.0732, 35.7324], [4.1657, -45.154, 25.5167], [2.82282, -8.53023, 33.5353], [5.11058, -58.7462, 70.9897], [5.91201, 152.12, 54.2229], [6.63899, -13.6551, 105.526], [2.02007, 108.043, 134.578], [3.69956, -52.8711, 42.4261], [5.56628, -73.9702, 27.4384], [3.42188, -0.423583, 10.5648], [2.31393, -59.285, 46.0338], [3.88756, -47.908, 201.866], [4.63565, -11.3456, 24.7164], [1.77441, -0.0457672, 20.6926], [5.40232, -7.50234, 113.07], [4.00341, 1.21305, 7.75493], [4.95621, 12.2873, 17.7587], [2.20611, 41.3683, 48.9136], [0.587744, -5.88517, 24.2791], [1.44335, 20.7251, 7.14094], [3.98485, -43.626, 31.5632], [3.81756, -26.5257, 111.207], [3.53709, -24.3464, 16.4829], [1.37314, -0.499744, 5.20097], [5.05587, 4.37364, 43.4956], [5.02181, -2.40868, 32.3197], [0.868182, -15.4422, 5.91395], [4.67699, -0.911388, 19.9506], [3.61472, 123.449, 41.3969], [4.01102, 17.0833, 9.08968], [1.65273, 3.94388, 11.3838], [4.22643, 48.061, 32.4142], [3.14992, -22.8179, 14.5121], [1.2352, 68.5397, 81.8935], [2.01415, -25.9284, 23.8801], [6.36795, -29.8773, 76.5453], [2.48792, 17.5311, 28.1028], [3.73698, 42.463, 22.9491], [1.5763, -83.4898, 96.9516], [5.12897, -42.318, 37.7447], [2.22902, 21.5444, 17.6996], [4.86495, -35.7533, 22.0896], [4.02693, -65.2404, 35.6872], [4.88677, 37.4462, 53.3902], [1.72928, 9.29474, 15.9572], [4.24155, -49.1304, 23.3571], [1.43174, -7.91023, 31.4947], [5.47769, -11.9466, 20.8461], [5.39193, 77.307, 70.2379], [5.02724, -11.3608, 35.4094], [3.37859, 28.8257, 17.7782], [3.19035, -148.586, 65.7697], [5.75449, 91.6934, 77.4266], [4.6797, -117.141, 93.3328], [1.53593, 35.6344, 47.5894], [2.77982, 47.9227, 112.473], [3.45062, -11.9853, 5.30263], [0.811385, 42.8713, 47.7767], [3.62731, 39.1926, 47.8334], [2.97505, 32.547, 43.4484], [1.96946, -21.5109, 68.9077], [2.53923, 13.1964, 14.9473], [2.11895, 111.239, 51.3586], [3.7616, 67.8047, 52.6055]]
      - label: "reclassification (11)"
        points: [[2.97691, -4.02954, 13.2597], [6.41634, -39.4294, 34.3037], [6.32837, -53.795, 28.4558], [6.94689, -39.0849, 60.5714], [2.38333, -16.3849, 9.46814], [5.5918, 24.1827, 35.6528], [5.70527, 178.232, 65.1931], [2.41914, 86.3184, 57.1192], [1.55939, -25.907, 13.2632], [3.60082, 3.81556, 10.9925], [3.83922, -20.7869, 21.8595]]
      - label: "already published (12) or candidate (1)"
        points: [[5.986, -85.1521, 228.618], [2.90097, 17.9407, 50.1443], [5.96609, 115.625, 115.742], [5.1255, -27.2165, 38.9581], [2.23664, 1.11186, 13.1229], [2.74124, -21.9189, 76.9038], [8.07818, -52.6754, 67.8008], [3.17124, 40.6978, 29.8879], [3.16657, -8.3884, 13.929], [3.96293, -138.886, 76.5201], [4.05817, 38.2076, 50.8098], [3.62085, 29.0612, 25.0864], [4.67615, -19.4841, 18.2853]]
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
  ra_deg: 126.703611209
  dec_deg: -49.4801276411
  epoch_mjd: null
identifiers: ["Gaia DR3 5515227363762591872", "Gaia DR3 4594555150528464768", "Gaia DR3 5457268738601233792", "Gaia DR3 2068151478876679168", "Gaia DR3 5348342423752784384", "Gaia DR3 1901472839026009344", "Gaia DR3 1904322292128388096", "Gaia DR3 142390054331988736", "Gaia DR3 2699348496989329536", "Gaia DR3 6477619446187396352", "Gaia DR3 525803026097260800", "Gaia DR3 1558979055781011712", "Gaia DR3 1834764536559315712", "Gaia DR3 923996517914746624", "Gaia DR3 5692695515513691520", "Gaia DR3 4561305128630471168", "Gaia DR3 1935410193132790528", "Gaia DR3 1836852238564204416", "Gaia DR3 4931306631215537920", "Gaia DR3 5680108783129696000"]
summary_rows:
  - label: "checked"
    value: "17,283 Gaia DR3 orbits, 0.5 to 10 d, G < 12"
  - label: "signal at P or P/2"
    value: "3,718; 159 strongest vetted"
  - label: "kept"
    value: "98: 74 first, 11 reclassified, 12 published, 1 candidate"
  - label: "median phase offset"
    value: "0.007 cycles"
reproduce:
  command: "Download code.zip from https://doi.org/10.5281/zenodo.24597043 and follow its README"
  files:
    - path: findings/code/gaia-dr3-sb-tess-98-catalogue/keeps.csv
      label: "All 98 stars: periods, phases, types, prior work, Gaia DR4 check"
  repo: "https://doi.org/10.5281/zenodo.24597043"
  data_inputs: "Gaia DR3 nss_two_body_orbit; TESS-SPOC and QLP FFI light curves (MAST); Gaia DR4 variability tables for the prior-work check"
credit:
  observed_by: "ESA Gaia; NASA TESS"
  measured_by: "Gaia DPAC (DR3 NSS orbits, DR4 variability); TESS-SPOC and QLP"
  found_by: "Jack Wallner, with Claude (Anthropic) and OpenAI models as analysis agents"
data:
  survey: "Gaia; TESS"
  release: "Gaia DR3 and DR4; TESS"
  usage_rules: "Public data; no proprietary pixels used"
known_check:
  date: "2026-11-27"
  sources: ["AAVSO VSX (live and VizieR copy, identity check to 30 arcsec)", "SIMBAD", "Gaia DR3 and DR4 variability and eclipsing-binary tables", "KELT (Oelkers et al. 2018)", "Green et al. 2023", "Kliapets et al. 2025", "Callahan et al. 2025, 2026", "Li et al. 2024", "Rowan et al. 2021, 2022", "Christy et al. 2023", "ASAS-SN variable catalogue", "Skydex index (2026-12-11; later entries that list some of these stars are noted under Open questions)"]
  result: "74 first classifications under one rule (no published variability type, and no published period within 2 percent of P, P/2 or 2P); the rest are credited in keeps.csv (prior_source)."
reported_to: "Zenodo doi:10.5281/zenodo.24597044 (v1, 2026-11-27), 10.5281/zenodo.24985622 (v3, 2026-12-08, with paper)"
---

## Evidence
- TESS period agrees with Gaia's within 3 sigma for all 98 (88 within 2 sigma).
- TESS minima propagated to the Gaia epoch fall at the Gaia-predicted conjunctions: median offset 0.007 cycles; 87 of the 91 tested within 2 sigma with a 0.01-cycle floor. The seven spotted stars are matched on period only.
- TESS amplitude-image fits put the signal on the target rather than any Gaia neighbour brighter than G_target + 5 within 60 arcsec.
- In four eccentric eclipsing binaries (TYC 8158-1607-1, TYC 2084-1284-1, TYC 6646-1583-1, BD+41 3794) both eclipses fall where Gaia's e and omega place them.

## Measured
- keeps.csv: P_TESS, P_Gaia, epochs, amplitudes, phase offsets, centroids, types and prior-work class for each star.
- Types: 29 EA, 2 EA2, 1 EA/HB, 7 EB, 3 EB:, 43 ELL, 1 ELL:, 2 HB, 3 HB:, 6 ROT, 1 RS.
- TYC 2747-436-1: eclipsing double-lined binary with a 12.14 c/d delta Scuti pulsation.

## Inferred
- Types from light-curve shape. Gaia eccentricities of the three stars with P < 1 d are untested.

## Confidence
Computed: period and phase tests per star. Judgment call: type labels.

## Left out
- 61 of the 159 vetted stars failed a test and are not listed.
- Version 3 (2026-12-08) moved 7 first classifications to "published" and 1 to "reclassified" after Gaia DR4 (released 2026-12-02) listed them.

## Open questions
- Later Skydex entries list some of these stars: nss-tess-eclipses (posted 2026-12-09) has TYC 1529-387-1 and TYC 603-432-1 (first classified here 2026-11-27) and TYC 2747-436-1, TYC 1274-1455-1 (reclassified here) and BD+41 3794 (Callahan et al. 2025); gaia-dr4-sb2-heartbeats (2026-12-11) lists HD 82126, classified here as a heartbeat candidate (HB:) on 2026-11-27.
- Paper: paper_v6.pdf in the Zenodo record; arXiv submission waits on an endorsement.

## Corrections
