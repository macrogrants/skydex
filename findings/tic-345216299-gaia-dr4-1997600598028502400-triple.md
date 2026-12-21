---
id: tic-345216299-gaia-dr4-1997600598028502400-triple
name: V0361 Cas / TIC 345216299 (Gaia DR4 1997600598028502400)
short_description: 2.458 d eclipsing binary with lockstep TESS eclipse timing along a 1701.1 d Gaia DR4 outer orbit
claim: "Uncataloged 1701.07-day hierarchical triple around the eclipsing binary V0361 Cas (TIC 345216299, Gaia DR4 1997600598028502400, P_in = 2.457953 d): across 5 clean NASA TESS sectors (86 eclipses over 5.05 yr; S17, S24 (TESS-SPOC) + S57, S77, S84 (QLP; buggy QLP S85 excluded)), both primary and secondary eclipses shift in lockstep along the ESA Gaia DR4 outer orbit (independent Codex timing check: primary K = 268 s, secondary K = 267 s, joint K = 267 s, raw SAP K = 268 s vs Gaia light-centre scale 294 s, r = 1.00, Delta chi2 = 36,355 over two separate linear ephemerides, Gaia phase recovering 100.0% of best phase improvement). Min CROWDSAP = 0.916, max in-eclipse centroid shift = 0.0329 px, Gaia gof = 3.57, sig35 = 3.20. Zero prior triple listings found across VizieR (11 triple/MSC/WDS/NSS catalogs), arXiv, NASA ADS/SciX, and live SkyDex. An ordinary luminous third star (~0.59 Msun nominal) or faint twin pair fits the light budget; NO dark compact remnant is claimed."
claim_type: measurement
kind: trinary-star
moving: false
uat:
- Eclipsing binary minima timing method
- Eclipsing binary stars
- Astrometric binary stars
- Trinary stars
discoverer: Project Aletheia (@0100001001101111)
discovered_date: '2026-12-20'
viewer: data-plot
images:
  cutout: findings/assets/tic-345216299-gaia-dr4-1997600598028502400-triple/cutout.webp
  cutout_label: DSS2 color (108" FOV, N up, E left) centered on V0361 Cas / TIC 345216299 (G = 12.11)
  fov_arcsec: 108
  survey: dss2
  blink_surveys:
  - dss2
  - ps1
  - unwise
  scale_label: 108" (~136,987 AU at 1268.4 pc)
  figure: findings/assets/tic-345216299-gaia-dr4-1997600598028502400-triple/figure.webp
  figure_caption: Independent two-AI NASA TESS eclipse timing curve (left) and Gaia DR4 outer-orbit phase fold (right) across 5 sectors (86 eclipses).
coords:
  ra_deg: 355.43444563
  dec_deg: 56.16458620
  epoch_mjd: 57936.375
identifiers:
- Gaia DR4 1997600598028502400
- TIC 345216299
- Gaia DR3 1997600598028502400
- V0361 Cas
- V361 Cas
- 2MASS J23414426+5609525
- TYC 4004-00633-1
summary_rows:
- label: Inner binary period
  value: 2.457953 d
  dim: Depths 35.08% / 34.28%; 86 eclipses across 5 TESS sectors
- label: Outer orbit (Gaia DR4)
  value: 1701.07 +/- 73.02 d
  dim: e = 0.481, i = 57.9 deg, sig = 23.5, gof = 3.57
- label: Lockstep TESS timing
  value: K = 267 s (P 268 / S 267 s)
  dim: Raw SAP K = 268 s; r = 1.00; Delta chi2 = 36,355
- label: Gaia light-centre scale
  value: 294 s
  dim: Gaia phase recovers 100.0% of best phase improvement
- label: Contamination & centroid
  value: CROWDSAP >= 0.916
  dim: Max in-eclipse shift 0.0329 px; sig35 = 3.20
- label: Physical nature
  value: Luminous 3rd star viable
  dim: Nominal ~0.59 Msun companion; NO dark compact object claimed
viewer_data:
  plot:
    mode: timeseries
    title: 'V0361 Cas (TIC 345216299): 5-Sector TESS Eclipse Clock (1701.1 d Orbit)'
    x_label: Time (BTJD, days)
    y_label: Detrended Eclipse Shift O-C (s)
    series:
    - label: Gaia DR4 1701.1 d orbit (K = 267 s)
      color: '#38bdf8'
      style: line
      points:
      - - 1725.2
        - 275.94
      - - 1746.07
        - 286.83
      - - 1766.93
        - 297.14
      - - 1789.41
        - 307.59
      - - 1810.28
        - 316.68
      - - 1832.75
        - 325.79
      - - 1853.62
        - 333.61
      - - 1876.09
        - 341.35
      - - 1896.96
        - 347.88
      - - 1919.43
        - 354.19
      - - 1940.3
        - 359.39
      - - 1962.77
        - 364.24
      - - 1983.64
        - 368.06
      - - 2006.12
        - 371.4
      - - 2026.98
        - 373.79
      - - 2049.46
        - 375.58
      - - 2070.33
        - 376.48
      - - 2092.8
        - 376.64
      - - 2113.67
        - 376.0
      - - 2134.54
        - 374.6
      - - 2157.01
        - 372.2
      - - 2177.88
        - 369.15
      - - 2200.35
        - 364.93
      - - 2221.22
        - 360.13
      - - 2243.69
        - 353.98
      - - 2264.56
        - 347.33
      - - 2287.03
        - 339.14
      - - 2307.9
        - 330.54
      - - 2330.38
        - 320.16
      - - 2351.24
        - 309.47
      - - 2373.72
        - 296.76
      - - 2394.59
        - 283.82
      - - 2417.06
        - 268.62
      - - 2437.93
        - 253.27
      - - 2460.4
        - 235.38
      - - 2481.27
        - 217.46
      - - 2502.14
        - 198.23
      - - 2524.61
        - 176.05
      - - 2545.48
        - 154.05
      - - 2567.95
        - 128.84
      - - 2588.82
        - 104.07
      - - 2611.29
        - 76.01
      - - 2632.16
        - 48.82
      - - 2654.64
        - 18.65
      - - 2675.5
        - -9.77
      - - 2697.98
        - -40.06
      - - 2718.85
        - -66.95
      - - 2741.32
        - -93.27
      - - 2762.19
        - -113.95
      - - 2784.66
        - -130.88
      - - 2805.53
        - -140.93
      - - 2828.0
        - -145.52
      - - 2848.87
        - -144.42
      - - 2871.35
        - -138.32
      - - 2892.21
        - -128.96
      - - 2913.08
        - -116.83
      - - 2935.56
        - -101.45
      - - 2956.42
        - -85.59
      - - 2978.9
        - -67.31
      - - 2999.77
        - -49.59
      - - 3022.24
        - -30.0
      - - 3043.11
        - -11.55
      - - 3065.58
        - 8.4
      - - 3086.45
        - 26.88
      - - 3108.92
        - 46.62
      - - 3129.79
        - 64.71
      - - 3152.26
        - 83.87
      - - 3173.13
        - 101.31
      - - 3195.61
        - 119.66
      - - 3216.47
        - 136.28
      - - 3238.95
        - 153.67
      - - 3259.82
        - 169.35
      - - 3280.68
        - 184.54
      - - 3303.16
        - 200.33
      - - 3324.03
        - 214.47
      - - 3346.5
        - 229.11
      - - 3367.37
        - 242.14
      - - 3389.84
        - 255.56
      - - 3410.71
        - 267.44
      - - 3433.18
        - 279.61
      - - 3454.05
        - 290.31
      - - 3476.52
        - 301.18
      - - 3497.39
        - 310.67
      - - 3519.87
        - 320.22
      - - 3540.73
        - 328.45
      - - 3563.21
        - 336.63
      - - 3584.08
        - 343.58
      - - 3606.55
        - 350.36
      - - 3627.42
        - 355.99
      - - 3649.89
        - 361.32
    - label: Primary eclipses (K = 268 s)
      color: '#4df0c8'
      style: scatter
      points:
      - - 1765.2
        - 307.26
      - - 1767.66
        - 295.2
      - - 1770.11
        - 289.91
      - - 1772.57
        - 300.17
      - - 1779.94
        - 313.6
      - - 1782.4
        - 305.97
      - - 1784.86
        - 305.1
      - - 1787.32
        - 315.32
      - - 1959.38
        - 354.7
      - - 1961.83
        - 372.71
      - - 1964.29
        - 351.12
      - - 1966.75
        - 364.14
      - - 1971.67
        - 362.81
      - - 1974.12
        - 364.95
      - - 1976.58
        - 369.51
      - - 1979.04
        - 367.09
      - - 1981.5
        - 359.29
      - - 2854.07
        - -153.29
      - - 2856.53
        - -142.22
      - - 2861.44
        - -144.23
      - - 2868.82
        - -132.94
      - - 2871.28
        - -149.65
      - - 2873.73
        - -145.53
      - - 2876.19
        - -131.87
      - - 2878.65
        - -129.03
      - - 2881.11
        - -132.04
      - - 3397.28
        - 256.29
      - - 3399.74
        - 297.85
      - - 3402.19
        - 291.72
      - - 3404.65
        - 243.15
      - - 3419.4
        - 272.9
      - - 3421.86
        - 271.62
      - - 3586.54
        - 334.61
      - - 3589.0
        - 339.41
      - - 3591.46
        - 356.97
      - - 3593.91
        - 349.25
      - - 3598.83
        - 338.94
      - - 3601.29
        - 357.83
      - - 3603.75
        - 350.25
      - - 3606.2
        - 344.51
      - - 3608.66
        - 345.4
    - label: Secondary eclipses (K = 267 s)
      color: '#fbbf24'
      style: scatter
      points:
      - - 1766.43
        - 309.62
      - - 1768.88
        - 302.1
      - - 1771.34
        - 301.07
      - - 1778.72
        - 302.68
      - - 1781.17
        - 300.6
      - - 1783.63
        - 301.94
      - - 1786.09
        - 319.01
      - - 1958.15
        - 367.72
      - - 1960.6
        - 359.25
      - - 1963.06
        - 360.91
      - - 1965.52
        - 370.6
      - - 1967.98
        - 355.3
      - - 1972.89
        - 372.56
      - - 1975.35
        - 363.74
      - - 1977.81
        - 363.85
      - - 1980.27
        - 364.22
      - - 2855.3
        - -150.22
      - - 2857.76
        - -147.17
      - - 2860.22
        - -140.72
      - - 2862.67
        - -145.5
      - - 2867.59
        - -77.36
      - - 2870.05
        - -129.47
      - - 2872.51
        - -144.0
      - - 2874.96
        - -126.67
      - - 2877.42
        - -129.6
      - - 2879.88
        - -138.74
      - - 3396.05
        - 255.32
      - - 3398.51
        - 271.47
      - - 3400.96
        - 253.38
      - - 3403.42
        - 261.43
      - - 3405.88
        - 263.4
      - - 3418.17
        - 270.87
      - - 3420.63
        - 262.28
      - - 3423.09
        - 278.25
      - - 3585.31
        - 358.74
      - - 3587.77
        - 342.21
      - - 3590.23
        - 336.54
      - - 3592.69
        - 343.31
      - - 3595.14
        - 350.65
      - - 3597.6
        - 523.38
      - - 3600.06
        - 346.87
      - - 3602.52
        - 346.93
      - - 3604.97
        - 345.75
      - - 3607.43
        - 346.52
      - - 3609.89
        - 345.69
---

## Summary

**V0361 Cas** (`TIC 345216299`, `Gaia DR4 1997600598028502400`, `G = 12.11`, distance `1268.4 pc`) is a `2.457953`-day eclipsing binary whose primary and secondary eclipse arrival times shift in lockstep along ESA Gaia DR4's `1701.07`-day astrometric `Orbital` solution (`e = 0.481`, `i = 57.9 deg`, `significance = 23.50`, `gof = 3.57`).

## Independent Two-AI Verification

- **Independent eclipse timing replay (`STARCLOCK-WAVE2-CODEX-AUDIT-01`):** Fitting `86` primary and secondary eclipses across `5` clean NASA TESS sectors (`S17, S24 (TESS-SPOC) + S57, S77, S84 (QLP; buggy QLP S85 excluded)`, excluding known MIT QLP clock-corrupted sectors) yields primary `K = 268 s`, secondary `K = 267 s`, joint `K = 267 s` (raw SAP `K = 268 s`), primary-vs-secondary correlation `r = 1.00`, and `Delta chi2 = 36,355` (`chi2/dof = 111 / 81`) relative to two independent linear ephemerides.
- **Phase & scale alignment:** Fixing the Gaia DR4 outer orbital period, eccentricity, argument of periastron, and epoch J2017.5 (`BTJD 936.875`), the Gaia phase recovers `100.0%` of the best phase-scan improvement, compared against the nominal Gaia light-centre scale of `294 s`.
- **Contamination & centroid checks:** Minimum TESS `CROWDSAP = 0.916`, maximum in-eclipse centroid shift `0.0329 px`, zero Gaia `ipd_frac_multi_peak`, and no resolved neighbor within 30 arcsec bright enough to produce the primary eclipse depth.

## Novelty Check & Honest Caveats

- **Archival subtraction:** Checked against live SkyDex `origin/main` (including all attached `findings/code/**/*.csv` catalogs), 11 VizieR multi-star/triple/WDS/Gaia-DR3-NSS catalogs (`J/A+A/670/A75`, `J/ApJS/235/6`, `J/ApJS/276/17`, `J/ApJS/259/66`, `J/MNRAS/513/4341`, `J/MNRAS/455/4136`, `J/AJ/163/126`, `J/A+A/664/A96`, `J/A+A/675/A113`, `I/357`, `B/wds`), arXiv, and NASA ADS/SciX full text. No prior publication or catalog entry attributes this outer orbital timing cycle.
- **Caveats & physical ceiling:** Measured across 5 NASA TESS sectors (86 eclipses; 2 SPOC + 3 QLP, buggy QLP S85 excluded). Gaia astro_scanangle_sig35 = 3.20 (borderline near 3.0) and historical Kreiner/IBVS minima exist without an attributed 1,701 d outer cycle; resolved spectroscopy and full archival O-C compilation are still needed to separate component masses. An ordinary luminous ~0.6 Msun third star (or dim twin pair) fits the light budget; NO dark compact object is claimed.

## Reproducibility

Run `python3 findings/code/tic-345216299-gaia-dr4-1997600598028502400-triple/reproduce_metrics.py` against `timings_345216299.csv` to verify the weighted linear-plus-orbit fit, primary/secondary lockstep amplitude, and `Delta chi2` directly from the archived Codex eclipse-timing table.
