---
id: tic-339809752-gaia-dr4-eclipse-timing
name: "TIC 339809752: eclipse timing over 2014 to 2024 follows a four-year Gaia DR4 orbit"
short_description: "A 1.3-day eclipsing pair whose eclipses shift early and late on a four-year Gaia DR4 orbit in TESS and Gaia data"
claim: "The primary eclipses of the 1.305-day eclipsing binary TIC 339809752, measured in TESS (2021 to 2024) and in Gaia DR4 epoch photometry (2014 to 2020), follow the light-time curve of its 1,488-day Gaia DR4 radial-velocity orbit, whose phase was not fitted; a steadily changing period is ruled out, so the pair is probably the inner pair of a triple star."
claim_type: link
uat:
  - Trinary stars
  - Eclipsing binary stars
  - Eclipsing binary minima timing method
  - Radial velocity
kind: "hierarchical triple star candidate (eclipse timing)"
moving: false
discoverer: "Dimitrios Kapsoulis (@jimkaps), with Claude (Anthropic)"
discovered_date: "2026-12-19"
viewer: data-plot
viewer_data:
  plot:
    mode: scatter
    x_label: "Time (BTJD = BJD - 2457000)"
    y_label: "Eclipse late by (minutes)"
    series:
      - label: "TESS primary eclipses (2021-2024)"
        points: [[2391.59, -3.79], [2392.89, -2.05], [2394.2, -3.47], [2395.5, -2.01], [2396.81, -2.56], [2398.11, -3.7], [2399.42, -4.25], [2400.72, -3.95], [2402.03, -3.06], [2403.33, -0.16], [2407.25, -3.85], [2408.55, -4.12], [2409.86, -2.66], [2411.16, -6.09], [2412.47, -2.91], [2413.77, -4.33], [2415.08, -3.44], [2416.38, -3.14], [2417.69, -3.41], [2745.22, -6.61], [2746.53, -4.86], [2747.83, -6.57], [2750.44, -7.4], [2751.74, -7.38], [2753.05, -5.92], [2754.35, -5.61], [2755.66, -6.46], [2758.27, -10.74], [2759.57, -5.53], [2760.88, -4.36], [2763.49, -4.61], [2764.79, -6.61], [2766.1, -6.59], [2767.4, -6.86], [2768.71, -6.55], [2771.32, -5.94], [2772.62, -4.19], [2773.93, -6.47], [2775.23, -6.74], [2776.54, -6.15], [2777.84, -7.57], [2779.15, -6.97], [2780.45, -6.95], [2781.76, -6.36], [2784.37, -5.74], [2785.67, -5.43], [2786.98, -5.42], [2788.28, -5.68], [2789.59, -3.65], [2790.89, -6.8], [2792.2, -4.76], [2793.5, -5.89], [2794.81, -6.16], [3481.21, 7.46], [3482.51, 7.77], [3483.82, 7.5], [3490.34, 7.88], [3491.65, 7.04], [3492.95, 9.65], [3494.26, 7.65], [3495.56, 7.39], [3496.87, 7.69], [3498.17, 7.42], [3499.48, 8.02], [3500.78, 7.75], [3502.09, 8.06], [3503.39, 8.37], [3504.7, 7.52], [3506.0, 7.54]]
      - label: "Gaia DR4 photometry, four stretches (2014-2020, not used in the fit)"
        points: [[282.7, 3.74], [728.9, -11.52], [1149.6, -7.78], [1530.2, 6.34]]
      - label: "Gaia DR4 orbit (phase from Gaia, size fitted to TESS)"
        points: [[-200.0, -6.06], [-171.2, -5.3], [-142.4, -4.4], [-113.7, -3.41], [-84.9, -2.33], [-56.1, -1.19], [-27.3, -0.03], [1.4, 1.14], [30.2, 2.28], [59.0, 3.37], [87.8, 4.4], [116.5, 5.35], [145.3, 6.21], [174.1, 6.97], [202.9, 7.62], [231.7, 8.16], [260.4, 8.59], [289.2, 8.91], [318.0, 9.12], [346.8, 9.23], [375.5, 9.22], [404.3, 9.12], [433.1, 8.92], [461.9, 8.62], [490.6, 8.24], [519.4, 7.78], [548.2, 7.24], [577.0, 6.63], [605.8, 5.96], [634.5, 5.23], [663.3, 4.45], [692.1, 3.63], [720.9, 2.77], [749.6, 1.88], [778.4, 0.98], [807.2, 0.06], [836.0, -0.86], [864.7, -1.76], [893.5, -2.65], [922.3, -3.51], [951.1, -4.32], [979.9, -5.07], [1008.6, -5.75], [1037.4, -6.35], [1066.2, -6.84], [1095.0, -7.23], [1123.7, -7.48], [1152.5, -7.6], [1181.3, -7.57], [1210.1, -7.38], [1238.8, -7.03], [1267.6, -6.52], [1296.4, -5.86], [1325.2, -5.06], [1354.0, -4.13], [1382.7, -3.11], [1411.5, -2.01], [1440.3, -0.86], [1469.1, 0.3], [1497.8, 1.46], [1526.6, 2.59], [1555.4, 3.67], [1584.2, 4.68], [1612.9, 5.6], [1641.7, 6.43], [1670.5, 7.16], [1699.3, 7.78], [1728.1, 8.3], [1756.8, 8.7], [1785.6, 8.98], [1814.4, 9.16], [1843.2, 9.24], [1871.9, 9.2], [1900.7, 9.07], [1929.5, 8.84], [1958.3, 8.53], [1987.1, 8.12], [2015.8, 7.64], [2044.6, 7.08], [2073.4, 6.45], [2102.2, 5.76], [2130.9, 5.02], [2159.7, 4.22], [2188.5, 3.39], [2217.3, 2.52], [2246.0, 1.63], [2274.8, 0.72], [2303.6, -0.2], [2332.4, -1.11], [2361.2, -2.02], [2389.9, -2.9], [2418.7, -3.74], [2447.5, -4.53], [2476.3, -5.27], [2505.0, -5.93], [2533.8, -6.5], [2562.6, -6.96], [2591.4, -7.31], [2620.1, -7.53], [2648.9, -7.61], [2677.7, -7.53], [2706.5, -7.3], [2735.3, -6.9], [2764.0, -6.35], [2792.8, -5.65], [2821.6, -4.81], [2850.4, -3.85], [2879.1, -2.81], [2907.9, -1.69], [2936.7, -0.54], [2965.5, 0.63], [2994.2, 1.78], [3023.0, 2.9], [3051.8, 3.96], [3080.6, 4.95], [3109.4, 5.85], [3138.1, 6.65], [3166.9, 7.35], [3195.7, 7.94], [3224.5, 8.42], [3253.2, 8.79], [3282.0, 9.05], [3310.8, 9.2], [3339.6, 9.24], [3368.3, 9.18], [3397.1, 9.02], [3425.9, 8.76], [3454.7, 8.42], [3483.5, 7.99], [3512.2, 7.49], [3541.0, 6.91], [3569.8, 6.26], [3598.6, 5.56], [3627.3, 4.8], [3656.1, 3.99], [3684.9, 3.15], [3713.7, 2.27], [3742.4, 1.37], [3771.2, 0.46], [3800.0, -0.46]]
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
  ra_deg: 284.17300
  dec_deg: 15.85209
  epoch_mjd: null
identifiers: ["TIC 339809752", "Gaia DR4 4507965517483993856", "Gaia DR3 4507965517483993856", "ASASSN-V J185641.53+155107.9"]
summary_rows:
  - label: "Eclipsing pair"
    value: "1.30494 d, G = 13.0, about 670 pc"
  - label: "Gaia DR4 outer orbit"
    value: "1,488 +/- 20 d (velocities); 1,441 +/- 22 d (astrometry)"
  - label: "Timing fit, 2014-2024"
    value: "chi2 81 (Gaia orbit) vs 415 (steady period change), 70 dof"
reproduce:
  command: python3 findings/code/tic-339809752-gaia-dr4-eclipse-timing/check.py
  files:
    - path: findings/code/tic-339809752-gaia-dr4-eclipse-timing/check.py
      label: "All tests: TESS alone, Gaia photometry alone, and both together, with phase tests and figures"
    - path: findings/code/tic-339809752-gaia-dr4-eclipse-timing/gaia_orbits.csv
      label: "Gaia DR4 orbit values used (velocity and astrometric orbits)"
    - path: findings/code/tic-339809752-gaia-dr4-eclipse-timing/tess_eclipse_times.csv
      label: "Measured TESS primary-eclipse times"
    - path: findings/code/tic-339809752-gaia-dr4-eclipse-timing/gaia_epoch_photometry.csv
      label: "Gaia DR4 G-band epoch photometry"
  repo: "https://doi.org/10.5281/zenodo.25419566"
  data_inputs: "Gaia DR4 rvs_two_body_orbit, nss_two_body_orbit and epoch photometry (ESA Gaia Archive and bulk files); TESS-SPOC and QLP light curves (MAST)"
credit:
  observed_by: "ESA Gaia; NASA TESS"
  measured_by: "Gaia DPAC (orbits, periods and photometry); eclipse times measured by Claude (Anthropic) for Dimitrios Kapsoulis"
  found_by: "Dimitrios Kapsoulis, with Claude (Anthropic). The eclipses and both Gaia orbits were published before; see Known check."
data:
  survey: "Gaia; TESS"
  release: "Gaia DR4; TESS-SPOC and QLP light curves"
  usage_rules: "Public data; no proprietary pixels used"
known_check:
  date: "2026-12-19"
  sources: ["Zenodo: files of 2,209 records from 1-19 December 2026, including zip and gzip contents and PDF text", "Skydex repository and open pull requests, by identifier", "Czavalinga et al. 2023", "Kostov et al. 2025, by TIC", "VizieR catalogues of variable stars, by position", "GitHub code search", "OpenAlex and arXiv"]
  result: "No earlier report of a third body or of eclipse timing changes found. The star is an eclipsing binary in Gaia DR3 (Mowlavi et al. 2023), VSX (ASASSN-V J185641.53+155107.9, EA, 1.3049 d) and the ATLAS variables; Gaia DR4 published its eclipse period, a 1,488 d velocity orbit, a 1,441 d astrometric orbit and an SB1 solution at the eclipse period. It appears in input lists of Roberts 2026 (Zenodo 25149326) but not among that work's tested systems or candidates, and in a Gaia DR4 table of astrometric inclinations (Zenodo 25208722). SIMBAD was unavailable on the day of the check. Zenodo files over 150 MB were not read."
reported_to: "Zenodo doi:10.5281/zenodo.25419566 (2026-12-19, not peer reviewed); predicted eclipse times 2027-2028: Zenodo doi:10.5281/zenodo.25445862 (2026-12-20)"
---

## Evidence
- Light-time curve from Gaia DR4's radial-velocity orbit (P = 1,488.3 +/- 19.6 d, e = 0.153 +/- 0.019, omega = 141 +/- 9 deg, periastron fixed from Gaia). Only the eclipse period, reference time and the curve's size were fitted, because Gaia's velocities are a blend of the pair and the third star, so the size and sign are not predicted.
- TESS alone (69 primary eclipses, 0.75 of the outer orbit): chi2 598 for a constant period, 61 for a steady period change and 59 for Gaia's orbit; 4% of shifted orbit phases fit as well. TESS alone cannot tell the last two apart.
- Gaia DR4 epoch photometry alone (133 points, 2014 to 2020): the timing change has size -1.1 (-1.3 to -0.9) in the same units, matching TESS (-1.15); no timing change is worse by chi2 25.
- Fitted to TESS only, the steady period change misses the four Gaia eclipse times by 140, 106, 65 and 24 minutes; Gaia's orbit misses them by 5, 14, 0 and 4 minutes (uncertainties 2 to 4 minutes).
- TESS and Gaia together (73 eclipse times, 2014 to 2024): chi2 81 for Gaia's orbit, 415 for a steady period change, 212 for a cubic ephemeris, 866 for a constant period (70 degrees of freedom for Gaia's orbit). The best phase is 22 days from Gaia's published phase (uncertainty 41 days), and 3% of shifted phases fit as well.
- Gaia DR4's separate astrometric orbit has a period of 1,441 +/- 22 days and e = 0.16 +/- 0.03, in agreement.

## Measured
- 69 TESS primary-eclipse times and four eclipse times from Gaia DR4 photometry.
- Mass function of Gaia's velocity orbit: 0.042 solar masses.

## Inferred
- Third star on Gaia's orbit, inferred from the eclipse timing following it over 2014 to 2024.
- The timing runs opposite to Gaia's velocity curve, so the measured velocities are dominated by the third star; Gaia's SB1 solution at the eclipse period shows that the pair contributes to them too.

## Confidence
Judgment call: a good candidate.
Computed: see Evidence. The star was selected from 40 whose TESS timing matched Gaia's orbit; the Gaia photometry is the independent part. The second Gaia eclipse time is 14 minutes from the curve, and Gaia's velocity amplitude is only 3.2 sigma.

## Left out
- TIC 207959642 also has a strong timing change in TESS and Gaia, but in the combined data its best phase is 299 days from Gaia's (uncertainty 37 days); it is not claimed.

## Open questions
- Predicted eclipse times, published before the data (Zenodo doi:10.5281/zenodo.25445862, 2026-12-20): every primary eclipse of 2027-2028, from the third-star model fitted to the TESS and Gaia eclipse times, with uncertainties checked by a hold-out test and multiplied by 1.5. In TESS sectors 119 (mid-2027) and 132 (mid-2028) the third-star and constant-period predictions differ by only 7.4 and 6.3 min (0.9 and 0.8 sigma), so no decisive TESS test comes before 2029; ground observers can use the full list (G 13.0, eclipses 0.27 mag deep in Gaia G).
- No spectra separate the stars yet. Spectra showing the eclipsing pair moving against a third star with a four-year period would confirm it.
- No professional astronomer has checked this. The search, analysis and text were produced by Claude (Anthropic) at the author's direction.

## Reproduce
`python3 findings/code/tic-339809752-gaia-dr4-eclipse-timing/check.py` (needs numpy, scipy and matplotlib; a few minutes) recomputes every number above from the attached files. A script that re-downloads the Gaia rows from the bulk files is in the Zenodo record.
