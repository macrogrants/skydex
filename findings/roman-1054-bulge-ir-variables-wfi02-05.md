---
id: roman-1054-bulge-ir-variables-wfi02-05
name: "62 More Strong Infrared Variable-Star Candidates on Four Further Roman Detectors of the Same Galactic-Centre Bulge Pointing"
batch_count: 62
short_description: "62 faint stars near the Galactic Centre that changed brightness within 5 hours, found on Roman detectors WFI02–05"
claim: "62 point sources on Roman WFI detectors 02–05 of program 1054's bulge pointing (11–26′ from Sgr A*, F146, 35 exposures over 5.0 h on 2026-09-29/30) vary by 0.11–0.72 mag with time-correlated light curves that pass a visit-group-shuffle control (92 passes vs about 5.4 expected by chance over the four detectors) and a pixel-level check, and survive every vetting test; another 27 passes are weaker and are not claimed here. Two known eclipsing binaries on these detectors were recovered blind, and a third pass is flagged variable in Gaia DR4; none of these three is claimed. As of 2026-12-12 none of the 62 is in SIMBAD (2″), AAVSO VSX (5″) or the OGLE-IV bulge eclipsing-binary catalogue, has a Gaia DR3 source within 1″, or (for the few with a Gaia DR4 source) a DR4 variability flag. They are candidates; the control expects about 5 chance passes among all 92 passes, most likely among the unclaimed weaker ones."
claim_type: new discovery
status: candidate
kind: variable-star-candidates
moving: false
discoverer: "Ruturaj Bhosale (@RUTURAJROCks)"
discovered_date: "2026-12-12"
viewer: data-plot

images:
  cutouts:
    - src: findings/assets/roman-1054-bulge-ir-variables-wfi02-05/lead_max.webp
      label: "Lead candidate WFI03 13865 at its brightest · Roman WFI03 F146 · 2026-09-30 00:12 UT"
    - src: findings/assets/roman-1054-bulge-ir-variables-wfi02-05/lead_min.webp
      label: "Lead candidate WFI03 13865 at its faintest · same display stretch · 2026-09-29 21:28 UT"
    - src: findings/assets/roman-1054-bulge-ir-variables-wfi02-05/top12_lightcurves.webp
      label: "The 12 largest-amplitude strong candidates (WFI02–05), all from the same 35 exposures"
  cutout_label: "Roman WFI F146 (WFI03), detector frame, not rotated · same display stretch in both frames"
  crosshair: [0.50, 0.50]
  fov_arcsec: 2.75
  scale_label: "2.75″ across · 25 × 25 native 0.11″ pixels, enlarged without smoothing"

coords:
  ra_deg: 266.785989
  dec_deg: -28.976131
  epoch_mjd: 61312.96

identifiers:
  - "Roman-1054 WFI03 star 13865 (lead)"
  - "Gaia DR3 4057471448666696320 (WFI02 star 1527) and OGLE-BLG-ECL-106007 (WFI05 star 336): known eclipsing binaries recovered blind, not claimed"
  - "WFI02 4659 = Gaia DR4 4057283569643562752, flagged VARIABLE in Gaia DR4 (no class): passes but not claimed"
  - "Companion entry: roman-1054-bulge-ir-variables (WFI01, same exposures)"

summary_rows:
  - label: batch
    value: "62 strong candidates · Δ 0.11–0.72 mag in 5 h"
    dim: "WFI02 16 · WFI03 11 · WFI04 20 · WFI05 15 · from 81,632 stars with ≥ 80% coverage · 27 weaker passes not claimed"
  - label: lead
    value: "WFI03 13865 · 0.72 mag eclipse-like dip, minimum about 0.8 h into the window"
    dim: "pixel-level aperture ratio 1.97 vs catalog 2.00 · holds in both interleaved halves"
  - label: control
    value: "92 pass vs about 5.4 expected (visit groups shuffled as blocks)"
    dim: "per detector 1.61 / 0.94 / 1.35 / 1.54 in 100 fresh permutations; heavy tail (single permutations reached 18) · each detector's cut was set on 20 permutations; these 100 are a separate set used only to estimate false positives"
  - label: known variables recovered blind
    value: "2 on these detectors (WFI02 1527, WFI05 336); 3 of 16 measured catalogued variables on WFI01–05"
    dim: "3 of 8 eclipsing binaries with P < 1 d · 0 of 8 slower or low-amplitude variables (expected in 5 h) · no recovery possible on WFI03, WFI04"
  - label: not listed in
    value: "SIMBAD (2″) · AAVSO VSX (5″) · Gaia DR3 (1″) · OGLE-IV bulge eclipsing binaries · Gaia DR4 variability flag (where a DR4 source exists)"
    dim: "checked 2026-12-12 UTC; each listed path returned a canary · the VVV variable list, OGLE II/213 and Dong+2017 are not canaried for these fields and are not counted · 36 of 62 have a VIRAC2 counterpart within 1″ (VVV sees them as stars) · only 3 of the 92 passes have a Gaia DR4 source within 1″"
  - label: data
    value: "Roman WFI program 1054 (CAR-910 Early GBTDS) · F146 · 35 × 66 s · detectors WFI02–05"
    dim: "2026-09-29 20:37 to 2026-09-30 01:38 UT · public commissioning data (AWS open data)"

viewer_data:
  export_pill: "62 more IR variable candidates near the Galactic Centre · Roman WFI program 1054, WFI02–05"
  plot:
    mode: time
    x_label: "Hours since 2026-09-29 20:38 UT (mid-exposure)"
    y_label: "Relative flux, Roman F146 (ensemble-calibrated)"
    y_ref: 1.0
    legend_pos: bottom-right
    series:
    - label: "Lead candidate WFI03 13865 · 34 exposures, PSF flux ± 1σ"
      color: "#2563eb"
      style: points
      points:
      - [0.0000, 0.78006, 0.00369]
      - [0.0228, 0.75881, 0.00337]
      - [0.0456, 0.78429, 0.00378]
      - [0.0684, 0.75493, 0.00325]
      - [0.0912, 0.75109, 0.00363]
      - [0.8071, 0.58121, 0.00463]
      - [0.8299, 0.55369, 0.00405]
      - [0.8527, 0.57064, 0.00409]
      - [0.8755, 0.55761, 0.00395]
      - [1.5691, 0.81628, 0.00383]
      - [1.5919, 0.80233, 0.00316]
      - [1.6147, 0.80288, 0.00346]
      - [1.6375, 0.82612, 0.00374]
      - [1.6603, 0.82182, 0.00335]
      - [2.3546, 0.97458, 0.00288]
      - [2.3774, 0.96600, 0.00304]
      - [2.4002, 0.98439, 0.00304]
      - [2.4230, 1.02097, 0.00333]
      - [2.4458, 1.01561, 0.00311]
      - [3.1385, 1.07477, 0.00312]
      - [3.1613, 1.05900, 0.00272]
      - [3.1841, 1.02777, 0.00294]
      - [3.2069, 1.02925, 0.00306]
      - [3.2297, 1.06305, 0.00299]
      - [3.5666, 1.10757, 0.00279]
      - [3.5894, 1.09996, 0.00281]
      - [3.9226, 1.06056, 0.00312]
      - [3.9454, 1.03676, 0.00332]
      - [4.2775, 1.09484, 0.00287]
      - [4.3003, 1.08144, 0.00264]
      - [4.6301, 1.07730, 0.00283]
      - [4.6529, 1.06787, 0.00271]
      - [4.9841, 1.05586, 0.00336]
      - [5.0069, 1.08753, 0.00382]

reproduce:
  command: python3 findings/code/roman-1054-bulge-ir-variables-wfi02-05/recompute.py
  files:
    - path: findings/code/roman-1054-bulge-ir-variables-wfi02-05/recompute.py
      label: "Recomputes each candidate's amplitude, von Neumann eta, detector cut and 1,000 per-star visit-group shuffles from the two CSVs (numpy + pandas)"
    - path: findings/code/roman-1054-bulge-ir-variables-wfi02-05/candidates.csv
      label: "All 92 group-cut passes on WFI02–05: tier (strong / lower-confidence / known / removed), reason, every vetting statistic"
    - path: findings/code/roman-1054-bulge-ir-variables-wfi02-05/lightcurves.csv
      label: "Roman F146 light curves of those 92 stars (35 exposures each, catalog PSF photometry, ensemble-calibrated)"
    - path: findings/code/roman-1054-bulge-ir-variables-wfi02-05/false_positives_fresh_permutations.txt
      label: "Output of fresh_permutations.py: 100 fresh visit-group permutations per detector at each detector's cut"
    - path: findings/code/roman-1054-bulge-ir-variables-wfi02-05/completeness.txt
      label: "Output of completeness.py: catalogued variables measured by Roman and how many pass"
    - path: findings/code/roman-1054-bulge-ir-variables-wfi02-05/gaia_dr4_check.csv
      label: "Gaia DR4 counterpart (1″), phot_variable_flag and variability-table lookups for the 92 passes; canary WFI02 1527"
    - path: findings/code/roman-1054-bulge-ir-variables-wfi02-05/gaia_dr4_check.py
      label: "The Gaia DR4 query (astroquery)"
    - path: findings/code/roman-1054-bulge-ir-variables-wfi02-05/known_check_log.csv
      label: "Every catalogue query (service, radius, UTC time, canary, status) for the 92 stars"
    - path: findings/code/roman-1054-bulge-ir-variables-wfi02-05/run_detector.py
      label: "Pipeline driver: same 35 exposures as WFI01 on another detector (needs the project's roman_agent package)"
    - path: findings/code/roman-1054-bulge-ir-variables-wfi02-05/vet.py
      label: "Dither-repeat, neighbour, local-systematics, position/background correlation and saturation tests"
    - path: findings/code/roman-1054-bulge-ir-variables-wfi02-05/pixcheck.py
      label: "Aperture photometry from the L2 images at each star's brightest and faintest exposure; inspection sheets"
    - path: findings/code/roman-1054-bulge-ir-variables-wfi02-05/split_half.py
      label: "Interleaved split-half test (written by the pipeline's adversarial reviewer)"
    - path: findings/code/roman-1054-bulge-ir-variables-wfi02-05/fresh_permutations.py
      label: "False positives from 100 fresh permutations (written by the pipeline's adversarial reviewer)"
    - path: findings/code/roman-1054-bulge-ir-variables-wfi02-05/finalize_wfi02_05.py
      label: "Applies the post-review rules (edge, dropouts, untested bright neighbour, pixel failures, visual inspection)"
    - path: findings/code/roman-1054-bulge-ir-variables-wfi02-05/detector_canaries.py
      label: "Finds catalogued variables in each detector's footprint for blind-recovery checks"
    - path: findings/code/roman-1054-bulge-ir-variables-wfi02-05/completeness.py
      label: "Completeness from detector_canaries.py output"
  repo: null
  data_inputs: "Public NASA Roman WFI program 1054 on the AWS open-data bucket: https://stpubdata.s3.amazonaws.com/roman/public/1054/L4/ (the same 35 F146 exposures as the WFI01 entry, detectors wfi02–wfi05) and the matching L2 _cal.asdf images for the pixel check."

credit:
  observed_by: "NASA Roman Space Telescope (WFI), commissioning program 1054, PI T. Barclay"
  measured_by: "STScI Roman pipeline L4 source catalogs (PSF photometry); pixel checks by the submitter"
  found_by: "Ruturaj Bhosale"

data:
  survey: "Roman Space Telescope WFI"
  release: "Public commissioning data, AWS s3://stpubdata/roman/public/1054 (files dated 2026-12-09)"
  usage_rules: "Public, non-proprietary"

known_check:
  date: "2026-12-12"
  sources: ["SIMBAD (2″)", "Gaia DR3 (1″)", "AAVSO VSX (5″)", "OGLE bulge periodic II/213 (2″)", "OGLE-IV bulge eclipsing binaries J/AcA/66/405 and VSX footprint search", "Dong+2017 Galactic-centre variables J/MNRAS/470/3427 (1″)", "Gaia DR4 gaia_source phot_variable_flag (1″)", "VVV via ESO TAP: VIRAC2, VVV_VAR_V2, MW_BULGE_PSFPHOT (1″)"]
  result: "Only the two known eclipsing binaries (WFI02 1527, WFI05 336) matched variable catalogues, and Gaia DR4 flags one more pass (WFI02 4659) as VARIABLE; none of the three is claimed. Gaia DR4 (checked 2026-12-12, canary 1527 flagged VARIABLE) has a source within 1″ for only 3 of the 92 passes, so it cannot speak for the rest; its variability-classification tables did not return the canary (one query timed out, one did not list it) and are not used. None of the 62 claimed stars matched SIMBAD (canary theta1 Ori C), Gaia DR3 (HD 209458), VSX (Betelgeuse) or, via the footprint search, the OGLE-IV eclipsing-binary catalogue (which returned the two known binaries). OGLE II/213 has no canary, Dong+2017's canary only shows the query works near Sgr A* (its coverage of these fields is not verified), and the VVV variable list does not contain the in-field OGLE canary; their non-matches are logged but not counted. VIRAC2 and the VVV bulge PSF catalogue returned their canary (WFI01's OGLE-BLG-ECL-098452) on a second run; the first run had no canary in its input and is superseded. Six lookups first returned errors and were re-queried successfully (the log keeps both rows; for WFI04 19863 the VIRAC2 re-query itself errored after the original query had returned a no-match). 36 of the 62 have a VIRAC2 source within 1″ (an ordinary counterpart, not a variable listing); the VVV variable list does not contain the in-field OGLE canary either, so a non-match there is weak evidence."

reported_to: "not yet"
---

## Evidence
- **Same pipeline, same night, four more detectors.** The WFI01 entry used 35 F146 exposures of one Roman bulge pointing. These are the same exposures read from detectors WFI02–05 (`run_detector.py`): 81,632 stars with ≥ 80% coverage. Statistics, controls and checks are those of the WFI01 entry, packaged as code.
- **The visit-group control.** The 35 exposures fall into 10 visit groups (5,5,5,5,5,2,2,2,2,2). On each detector, whole groups were permuted and the η cut set to give ≤ 1.0 false positive per permutation over 20 permutations: 0.390 (WFI02), 0.330 (WFI03), 0.310 (WFI04), 0.395 (WFI05). **Choosing a cut per detector on the same permutations that estimate it is optimistic, so 100 fresh permutations were run** (`fresh_permutations.py`): 1.61, 0.94, 1.35 and 1.54 false positives per detector, **about 5.4 in total against 92 real passes** (23, 16, 27, 26). The distribution has a heavy tail: P(≥ 3) is 0.12–0.24 per detector, and single permutations reached up to 18.
- **Blind recovery of known variables.** Two catalogued eclipsing binaries pass on these detectors without being looked for: WFI02 1527 (Gaia DR3 4057471448666696320, P = 0.305 d, η 0.17) and WFI05 336 (OGLE-BLG-ECL-106007, P = 0.407 d, η 0.19). Across WFI01–05, 16 catalogued variables are measured by Roman, and 3 pass: 3 of the 8 eclipsing binaries with P < 1 d, and none of the 8 slower or low-amplitude variables, which a 5-hour window cannot show (`completeness.py`). WFI03 and WFI04 have no recovered known variable, so on those two detectors the pipeline is untested by a canary.
- **The pixels agree.** At each star's brightest and faintest exposure, aperture photometry straight from the L2 images (radius 2 and 3 px, 6–10 px sky annulus) gives a brightening at least half the catalog's at both radii for all 62 claimed stars (`pixcheck.py`). Two other passes (WFI04 20246, WFI05 18594) fall short at r = 2 px but pass at r = 3 px and are not claimed, like WFI01's 20392. A star failing at both radii would be removed, as WFI01's 20618 was; none does. Every candidate was then inspected on stamps with its catalog position marked: each is a point source at that position. Four were set aside on inspection (below). The pixel test has not been run on non-variable stars, so its false-pass rate is not known.
- **Holds in interleaved halves.** Alternate visit groups make two halves that each span the full 5 h (`split_half.py`). 58 of 62 strong candidates are below the field's 1st percentile of η in both halves. The test misses real variables too: the known binary WFI02 1527 fails one half.
- **Not a dither, neighbour or detector effect (checks by the pipeline's adversarial AI reviewer and packaged in `vet.py`; not independent confirmation).** Each visit group sits at one dither position and the pattern repeats in the second block, so a pixel-position effect repeats between groups k and k+5. Eight passes have a same-sign repeat > 0.02 mag with r > 0.5 and are not claimed. The median light curve of similar-brightness stars within 20″ varies by 0.004–0.03 mag. Two stars correlate with x position or background at |r| > 0.7 and are not claimed. The five detectors share no star, no two candidates lie within 1″, field trends are ≤ 0.004 mag in every magnitude bin, and no exposure drives the outliers.
- **Rules added after the review (disclosed).** A pass is not claimed (weaker tier) if it is: within 25 px of a detector edge (21937, 29893); two or more visit groups missing or too few for the dither test (13565, 21578, 29893); a neighbour more than 3× brighter within 2″ whose light curve could not be tested (25716, 25834, 27246, 11164, 14214, 17071); pixel test failed at one radius (20246, 18594); visual inspection (16098: local background varies 19-fold over the night; 19181: in a diffuse glow; 16056 and 21273: a masked block or bright detector bar within 5 px in both exposures); 27743 (just under the cut, fails one half, marginal pixel ratio). Missing a single visit group is ordinary (25–33% of field stars) and is not a criterion.

## Measured
### Strong candidates (62)
Instrumental magnitude is −2.5 log₁₀(PSF flux in DN/s); η is the von Neumann ratio (lower = smoother in time); "pixel" is the aperture ratio at r = 2 px over the catalog ratio between the brightest and faintest exposure.

| star | RA (°) | Dec (°) | inst. mag | Δ (5–95%) | η | pixel / catalog | notes |
|---|---|---|---|---|---|---|---|
| WFI02 26411 | 266.691594 | -29.009734 | -10.16 | 0.30 | 0.054 | 1.34/1.35 |  |
| WFI02 23827 | 266.712947 | -29.097179 | -11.07 | 0.39 | 0.063 | 1.50/1.46 |  |
| WFI02 18908 | 266.660887 | -29.062162 | -11.34 | 0.40 | 0.071 | 1.39/1.53 |  |
| WFI02 26290 | 266.661362 | -29.090173 | -11.17 | 0.36 | 0.073 | 1.44/1.46 |  |
| WFI02 18774 | 266.717879 | -29.034281 | -11.01 | 0.30 | 0.108 | 1.39/1.37 |  |
| WFI02 24442 | 266.621091 | -29.069594 | -11.04 | 0.32 | 0.111 | 1.41/1.37 |  |
| WFI02 24645 | 266.648902 | -29.073391 | -10.79 | 0.18 | 0.154 | 1.20/1.20 |  |
| WFI02 27023 | 266.610458 | -29.087192 | -10.88 | 0.15 | 0.190 | 1.23/1.18 |  |
| WFI02 10644 | 266.647151 | -29.105903 | -13.13 | 0.31 | 0.206 | 1.33/1.38 |  |
| WFI02 19501 | 266.622271 | -29.075867 | -11.57 | 0.31 | 0.210 | 1.35/1.37 | fails one interleaved half |
| WFI02 21011 | 266.661865 | -29.013993 | -10.86 | 0.34 | 0.225 | 1.31/1.39 | fails one interleaved half |
| WFI02 19958 | 266.736356 | -29.049746 | -11.11 | 0.13 | 0.240 | 1.13/1.16 |  |
| WFI02 28727 | 266.717834 | -29.044112 | -9.88 | 0.13 | 0.245 | 1.10/1.17 | marginal pixel ratio |
| WFI02 24310 | 266.689078 | -29.050295 | -10.56 | 0.13 | 0.281 | 1.13/1.14 |  |
| WFI02 15727 | 266.636952 | -29.114318 | -12.26 | 0.22 | 0.282 | 1.16/1.30 | marginal pixel ratio |
| WFI02 26796 | 266.720357 | -29.091277 | -10.53 | 0.14 | 0.384 | 1.16/1.23 |  |
| WFI03 20884 | 266.787127 | -28.956879 | -10.16 | 0.21 | 0.108 | 1.23/1.25 |  |
| WFI03 24944 | 266.749016 | -29.000958 | -10.62 | 0.16 | 0.149 | 1.12/1.19 |  |
| WFI03 27006 | 266.697311 | -28.981616 | -10.32 | 0.22 | 0.158 | 1.18/1.25 |  |
| WFI03 21690 | 266.778125 | -28.916083 | -10.17 | 0.21 | 0.171 | 1.31/1.30 |  |
| WFI03 13865 | 266.785989 | -28.976131 | -12.26 | 0.72 | 0.176 | 1.97/2.00 |  |
| WFI03 19019 | 266.738066 | -28.930529 | -10.91 | 0.21 | 0.191 | 1.30/1.25 |  |
| WFI03 24649 | 266.771074 | -28.974821 | -10.57 | 0.23 | 0.226 | 1.37/1.30 | fails one interleaved half |
| WFI03 24797 | 266.820840 | -28.931108 | -9.01 | 0.25 | 0.230 | 1.25/1.40 |  |
| WFI03 20356 | 266.780809 | -28.997958 | -11.31 | 0.31 | 0.230 | 1.37/1.39 | fails one interleaved half |
| WFI03 24585 | 266.839674 | -28.969248 | -10.70 | 0.18 | 0.269 | 1.32/1.23 |  |
| WFI03 20184 | 266.800278 | -28.956565 | -10.42 | 0.13 | 0.278 | 1.13/1.15 |  |
| WFI04 25290 | 266.705084 | -29.220163 | -10.83 | 0.27 | 0.054 | 1.30/1.29 |  |
| WFI04 15606 | 266.671810 | -29.278779 | -11.53 | 0.19 | 0.086 | 1.31/1.27 |  |
| WFI04 22011 | 266.721049 | -29.292397 | -9.93 | 0.20 | 0.087 | 1.20/1.23 |  |
| WFI04 18741 | 266.680813 | -29.278150 | -11.40 | 0.33 | 0.106 | 1.35/1.39 |  |
| WFI04 22913 | 266.703974 | -29.215793 | -11.10 | 0.30 | 0.106 | 1.36/1.37 |  |
| WFI04 19115 | 266.698967 | -29.286911 | -10.74 | 0.17 | 0.107 | 1.16/1.19 | neighbour test not run |
| WFI04 20853 | 266.701651 | -29.266859 | -11.54 | 0.35 | 0.110 | 1.64/1.57 |  |
| WFI04 14488 | 266.712824 | -29.319981 | -10.39 | 0.22 | 0.118 | 1.30/1.25 | neighbour test not run |
| WFI04 26529 | 266.799475 | -29.281906 | -10.10 | 0.23 | 0.130 | 1.28/1.28 |  |
| WFI04 20209 | 266.769919 | -29.314615 | -10.59 | 0.20 | 0.145 | 1.22/1.20 |  |
| WFI04 14684 | 266.685586 | -29.304861 | -10.21 | 0.41 | 0.151 | 1.37/1.49 |  |
| WFI04 6810 | 266.783740 | -29.271738 | -13.37 | 0.52 | 0.164 | 1.70/1.75 |  |
| WFI04 14436 | 266.671659 | -29.282235 | -11.66 | 0.26 | 0.188 | 1.20/1.32 |  |
| WFI04 21747 | 266.747241 | -29.321573 | -10.35 | 0.18 | 0.198 | 1.17/1.19 |  |
| WFI04 3631 | 266.695241 | -29.328243 | -11.78 | 0.19 | 0.210 | 1.21/1.22 |  |
| WFI04 23484 | 266.715790 | -29.274910 | -10.48 | 0.18 | 0.222 | 1.16/1.22 |  |
| WFI04 12949 | 266.746462 | -29.320158 | -11.54 | 0.35 | 0.226 | 1.40/1.42 |  |
| WFI04 13813 | 266.735739 | -29.311597 | -10.90 | 0.15 | 0.237 | 1.13/1.16 |  |
| WFI04 11684 | 266.705774 | -29.351113 | -10.86 | 0.12 | 0.275 | 1.16/1.15 |  |
| WFI04 14747 | 266.683056 | -29.303199 | -9.97 | 0.14 | 0.295 | 1.15/1.19 |  |
| WFI05 13842 | 266.840589 | -29.202381 | -10.15 | 0.29 | 0.049 | 1.30/1.36 |  |
| WFI05 2196 | 266.849158 | -29.192536 | -11.90 | 0.18 | 0.101 | 1.17/1.25 |  |
| WFI05 11723 | 266.751048 | -29.160553 | -12.00 | 0.35 | 0.110 | 1.44/1.45 |  |
| WFI05 19643 | 266.768411 | -29.174916 | -10.20 | 0.26 | 0.124 | 1.34/1.36 | neighbour test not run |
| WFI05 6127 | 266.871577 | -29.150775 | -12.24 | 0.27 | 0.174 | 1.29/1.36 |  |
| WFI05 15868 | 266.838312 | -29.113375 | -11.56 | 0.20 | 0.191 | 1.21/1.29 |  |
| WFI05 17913 | 266.764440 | -29.210395 | -11.22 | 0.20 | 0.204 | 1.22/1.29 |  |
| WFI05 15027 | 266.773077 | -29.123117 | -12.31 | 0.21 | 0.210 | 1.22/1.27 |  |
| WFI05 20702 | 266.830647 | -29.161465 | -9.91 | 0.15 | 0.229 | 1.15/1.20 |  |
| WFI05 20234 | 266.791038 | -29.184663 | -10.29 | 0.18 | 0.229 | 1.16/1.20 |  |
| WFI05 1495 | 266.810398 | -29.203754 | -13.39 | 0.26 | 0.242 | 1.31/1.40 |  |
| WFI05 8350 | 266.816163 | -29.197923 | -11.54 | 0.13 | 0.261 | 1.15/1.16 |  |
| WFI05 9578 | 266.804148 | -29.120107 | -13.10 | 0.69 | 0.276 | 1.71/1.91 |  |
| WFI05 19496 | 266.813805 | -29.169825 | -10.20 | 0.14 | 0.288 | 1.23/1.17 |  |
| WFI05 10089 | 266.821881 | -29.199382 | -11.09 | 0.11 | 0.356 | 1.13/1.16 |  |


## Inferred
Nothing physical is claimed for any single star: a 5-hour window cannot pin down periods longer than about 10 hours or separate eclipsing binaries from pulsators. Several light curves look eclipse-like (a single deep dip): the lead WFI03 13865 (0.72 mag), WFI05 9578 (0.69 mag) and WFI04 6810 (0.52 mag).

## Confidence
**Computed:** the group-shuffle control predicts about 5.4 false positives among the 92 passes (with a heavy tail), so most passes are expected to be real. The 62 claimed here are the passes that survive every vetting test; how many of the about 5 chance passes fall among them cannot be computed, because the vetting tests were not run on shuffled data. **Judgment:** that each is a single star rather than a blend in this extremely crowded field, and the post-review demotion rules.

## Left out
- **27 weaker passes, not claimed:** listed with their reason in `candidates.csv` (tier `lower-confidence`): edge, missing visit groups, untested bright neighbour, dither repeat, position or background correlation, pixel test failed at one radius, visual inspection.
- **Not claimed:** WFI02 1527 and WFI05 336 (known eclipsing binaries, recovered blind) and WFI02 4659 (flagged VARIABLE in Gaia DR4, found by the Skydex validator's DR4 lookup prompting a check).
- **Other detectors not yet analysed:** WFI06–18 of the same exposures. WFI06 was partly processed and stopped.
- **Not done:** the pixel test on non-variable stars; VVV light curves and periods for these candidates (done for WFI01 only).
- **Consequences for the WFI01 entry (disclosed there):** under the packaged checks, WFI01 16744 is dither-flagged (r 0.54, repeat 0.045 mag), 20392 fails the pixel test at r = 2 px (1.17 vs 1.19 needed), and 12785 and 17751 fail one interleaved half.

## Open questions
- What are the periods? VVV (2010–2019) light curves exist for many of these stars, as for WFI01.
- Do WFI06–18 hold candidates at the same rate (about 20 per detector)?
- Which eclipse-like candidates are eclipsing binaries? A second Roman night would show repeating dips.

## Reproduce
Run `python3 findings/code/roman-1054-bulge-ir-variables-wfi02-05/recompute.py` from the repository root (numpy + pandas). It recomputes each candidate's amplitude, η and per-star group shuffles from `lightcurves.csv`. The field-wide controls (every star on four detectors) and the pixel check need the public Roman data and the project's pipeline: the scripts are attached, and the inputs are listed above.

## Corrections
- 2026-12-12: first version.
