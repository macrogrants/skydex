---
id: gaia-dr3-sb-tess-eleven-variables
name: "11 new variables among Gaia DR3 spectroscopic binaries"
batch_count: 11
short_description: "Eleven bright binaries whose TESS light curves vary exactly on their Gaia orbits"
claim: "Eleven bright (G < 12) Gaia DR3 spectroscopic binaries with 0.5 to 10 d orbits have no prior variable-star classification and vary in TESS at the Gaia period with minima at the Gaia-predicted conjunctions: 4 EA, 1 EB, 4 ELL, 1 RS CVn and 1 ROT."
claim_type: new discovery
kind: "variable stars (eclipsing, ellipsoidal, spotted) in spectroscopic binaries"
moving: false
discoverer: "Jack Wallner (@4Jackle4), with Claude (Anthropic)"
discovered_date: "2026-11-25"
viewer: data-plot
viewer_data:
  plot:
    mode: scatter
    x_label: "Gaia DR3 orbital period (d)"
    y_label: "TESS period minus Gaia period (min)"
    y_ref: 0
    series:
      - label: "new (10 with Gaia phase match, 1 without)"
        points: [[2.47974, 0.10224, 0.216032], [3.75341, -0.658512, 0.590479], [5.70012, 1.08173, 0.547217], [6.07492, -0.040752, 0.676893], [0.99379, 0.034992, 0.0145212], [1.5707, 0.083664, 0.0720324], [2.08456, 0.33696, 0.274568], [2.26621, -0.02736, 0.0656899], [0.75729, 0, 0.015034], [1.03429, -0.02592, 0.0293704], [3.06167, 0.481824, 0.230717]]
      - label: "previously listed (8)"
        points: [[3.40476, 0.42192, 0.283285], [6.43449, -2.10053, 2.03043], [7.00894, 0.91944, 1.06564], [1.35155, 0.07056, 0.1034], [1.67676, -2.5344, 1.4446], [2.26285, 0.045216, 0.0578459], [2.74841, 0.016992, 0.101037], [2.83733, 0.38304, 0.173524]]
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
  ra_deg: 82.67292
  dec_deg: -58.54019
  epoch_mjd: null
identifiers: ["Gaia DR3 6058502724870374272", "Gaia DR3 6073768649208908032", "Gaia DR3 4760187364544951296", "Gaia DR3 4759824839241770496", "Gaia DR3 5434303342313810944", "Gaia DR3 5790819987623331712", "Gaia DR3 4516815688416990080", "Gaia DR3 5802526281762325888", "Gaia DR3 2110512779973465984", "Gaia DR3 1018156430270755328", "Gaia DR3 5254162307856007552"]
summary_rows:
  - label: "sample"
    value: "164 Gaia DR3 SB orbits, G < 12, 0.5 < P < 10 d, no VSX entry"
  - label: "new classifications"
    value: "11 (4 EA, 1 EB, 4 ELL, 1 RS, 1 ROT)"
  - label: "previously listed"
    value: "8, credited in table.csv"
  - label: "phase test"
    value: "new stars within 0.014 cycles and 1.6 sigma of the Gaia conjunction"
reproduce:
  command: "Download code.zip from https://doi.org/10.5281/zenodo.24525645 and follow its README"
  files:
    - path: findings/code/gaia-dr3-sb-tess-eleven-variables/table.csv
      label: "All 19 stars: periods, epochs, types, phase offsets, centroids, prior reports"
  repo: "https://doi.org/10.5281/zenodo.24525645"
  data_inputs: "Gaia DR3 nss_two_body_orbit; TESS-SPOC and QLP FFI light curves and TESScut cutouts (MAST)"
credit:
  observed_by: "ESA Gaia; NASA TESS"
  measured_by: "Gaia DPAC (DR3 NSS orbits); TESS-SPOC and QLP (light curves)"
  found_by: "Jack Wallner, with Claude (Anthropic) and OpenAI models as analysis agents"
data:
  survey: "Gaia; TESS"
  release: "Gaia DR3; TESS sectors 1 to 90"
  usage_rules: "Public data; no proprietary pixels used"
known_check:
  date: "2026-11-25"
  sources: ["AAVSO VSX (live, 180 arcsec, any matching period)", "SIMBAD objects and bibliography", "Gaia DR3 variability tables", "2,909 VizieR variability, binarity and time-series catalogues (5 arcsec)", "NASA ADS full text", "ExoFOP-TESS", "Planet Hunters TESS and Eclipsing Binary Patrol Talk", "Skydex index (2026-12-11; later entries that list some of these stars are noted under Open questions)"]
  result: "The 11 have no earlier variable-star classification in these sources; 8 more stars were already listed and are credited in table.csv."
reported_to: "Zenodo dataset doi:10.5281/zenodo.24525645 (2026-11-25); research note submitted to Research Notes of the AAS"
---

## Evidence
- Each star varies in TESS at exactly the Gaia DR3 orbital period (or half of it), scored against 150 random trial periods; 54 of the 164 stars showed such a signal.
- Phase: TESS minima propagated to the Gaia epoch fall on the Gaia-predicted conjunction, in a Monte Carlo over the correlated Gaia errors. Every new star with a phase test lies within 0.014 cycles and 1.6 sigma. Three known eclipsing binaries with Gaia orbits (TV LMi, HD 120777, KELT KC22C18110) fall 0.007, 0.035 and 0.010 cycles from prediction.
- Pixels: TESS difference images put the signal on the target, not on any Gaia neighbour brighter than G_target + 5 within 60 arcsec.
- TYC 8530-520-1 (e = 0.35): primary 0.001 +/- 0.005 cycles from conjunction, secondary at phase 0.59 to 0.61 against Gaia's 0.608 +/- 0.010.

## Measured
- Per star in table.csv: P_Gaia, P_TESS (agree within 3 sigma for all), epoch of minimum, peak-to-peak amplitude in the TESS band, phase offset, centroid offset.
- HD 87520, TYC 9426-300-1 and CD-73 1285 are double-lined; CD-73 1285 is a near-twin pair (q = 1.03).

## Inferred
- Variable types in VSX notation from light-curve shape; the two spotted stars (RS, ROT) rest on the period match alone, since spots drift in phase.

## Confidence
Computed: period and phase agreement per star (table.csv). Judgment call: types from light-curve shape.

## Left out
- TYC 8726-2139-1: minima 0.10 cycles from the Gaia conjunctions, withheld.
- UCAC4 146-058416 is listed as a new EB without a Gaia match (primary 0.093 cycles off).
- Only 164 of about 17,800 eligible Gaia DR3 orbits were examined; the full search is skydex entry gaia-dr3-sb-tess-98-catalogue.

## Open questions
- Later Skydex entry nss-tess-eclipses (posted 2026-12-09) lists TYC 1336-1762-1 (Gaia DR3 3372452060766154880), which this record listed on 2026-11-25 as previously known (IJspeert et al. 2024).

## Corrections
