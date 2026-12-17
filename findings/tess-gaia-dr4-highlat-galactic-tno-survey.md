---
id: tess-gaia-dr4-highlat-galactic-tno-survey
name: TESS + Gaia DR4 High-Latitude and Galactic-Plane TNO Survey
batch_count: 665
short_description: No new TNOs in 131.2 deg² single-sector + 16.1 deg² two-sector
  TESS + Gaia DR4 blind sweeps
claim: A blind shift-and-stack search of 476 single-sector TESS FFI tiles (131.20
  deg²) and 189 two-sector WCS-reprojected tiles (16.08 deg² interior) using Gaia
  DR4 star subtraction yields zero confirmed trans-Neptunian object discoveries after
  vetting all 42 single-sector threshold crossings, while achieving 97.0% (96/99)
  single-track recovery at T=20.0 and 76.8% (76/99) at T=20.5 in the 57.2-day S106+S107
  South Galactic Pole sweep.
claim_type: null-result
kind: solar-system-survey-null-result
moving: false
discoverer: David Wilson (@thedavidwilson)
github:
- thedavidwilson
discovered_date: '2026-12-17'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- (136472) Makemake
- (136199) Eris
- 2026 ED138
summary_rows:
- label: Single-sector coverage
  value: 476/484 tiles (131.20 deg²)
  dim: 330 high-lat (90.96 deg²) + 146 Galactic-plane (40.24 deg²)
- label: 2-sector deep coverage
  value: 189/222 tiles (16.08 deg²)
  dim: 175 high-lat (S49+S50, S76+S77, S106+S107) + 14 midplane (S44+S45)
- label: S106+S107 SGP (0.1 pix/d)
  value: 99/114 tiles (8.42 deg²)
  dim: 57.2 d; Null med/max 1.54/2.88; 97.0% at T=20.0, 76.8% at T=20.5
- label: Vetted crossings / discoveries
  value: 42 vetted / 0 confirmed
  dim: 2.144e8 single-sector + 4.86e7 two-sector physical trajectories
- label: Live benchmarks
  value: Makemake 35.74, Eris 31.22
  dim: 0/34 null exceedances (FPR <= 0.084); 2026 ED138 SNR +0.84 (< 0.98)
viewer_data:
  export_pill: No new TNOs in 665 TESS+DR4 tiles
  plot:
    mode: scatter
    title: 2-Sector High-Latitude Injection SNR vs. Inverted-Reflex Null Ceiling
    x_label: Tile inverted-reflex null max clipped SNR
    y_label: Synthetic on-grid injection clipped SNR (d = 60 AU)
    series:
    - label: S106+S107 T=20.0 (99 tiles)
      points:
      - - 2.09
        - 5.62
      - - 1.83
        - 5.47
      - - 2.96
        - 6.75
      - - 2.41
        - 6.03
      - - 3.89
        - 4.05
      - - 3.14
        - 5.5
      - - 3.11
        - 7.02
      - - 4.02
        - 8.41
      - - 2.89
        - 7.12
      - - 3.48
        - 5.43
      - - 4.1
        - 5.98
      - - 4.73
        - 3.8
      - - 5.95
        - 9.07
      - - 2.91
        - 5.25
      - - 2.33
        - 5.97
      - - 3.53
        - 5.17
      - - 2.68
        - 6.8
      - - 4.55
        - 6.1
      - - 2.88
        - 5.5
      - - 3.21
        - 5.18
      - - 3.5
        - 7.43
      - - 4.37
        - 5.0
      - - 5.06
        - 6.02
      - - 2.02
        - 5.68
      - - 2.56
        - 5.7
      - - 4.96
        - 4.27
      - - 2.23
        - 6.49
      - - 3.18
        - 6.09
      - - 2.56
        - 7.46
      - - 3.37
        - 6.22
      - - 3.13
        - 5.73
      - - 2.69
        - 5.04
      - - 3.11
        - 6.83
      - - 3.42
        - 6.53
      - - 2.19
        - 4.78
      - - 2.81
        - 7.01
      - - 2.93
        - 5.44
      - - 2.1
        - 5.9
      - - 2.74
        - 6.42
      - - 3.34
        - 6.81
      - - 4.78
        - 6.75
      - - 3.25
        - 6.31
      - - 3.64
        - 6.63
      - - 4.02
        - 7.85
      - - 3.38
        - 5.85
      - - 2.43
        - 6.47
      - - 3.31
        - 6.68
      - - 2.53
        - 6.52
      - - 2.82
        - 6.74
      - - 3.64
        - 5.98
      - - 5.78
        - 3.77
      - - 4.0
        - 5.7
      - - 4.26
        - 5.95
      - - 3.62
        - 5.3
      - - 3.76
        - 6.21
      - - 3.37
        - 5.68
      - - 2.37
        - 5.74
      - - 1.92
        - 6.47
      - - 2.35
        - 7.23
      - - 2.09
        - 5.7
      - - 2.76
        - 4.67
      - - 2.79
        - 7.01
      - - 2.25
        - 6.02
      - - 3.52
        - 6.28
      - - 3.52
        - 5.74
      - - 3.62
        - 6.06
      - - 2.34
        - 5.4
      - - 2.82
        - 4.74
      - - 1.84
        - 6.56
      - - 2.21
        - 5.84
      - - 2.43
        - 4.25
      - - 2.6
        - 7.2
      - - 3.26
        - 4.29
      - - 2.0
        - 6.89
      - - 2.23
        - 6.2
      - - 3.34
        - 6.41
      - - 5.86
        - 7.99
      - - 1.84
        - 5.57
      - - 2.75
        - 6.02
      - - 2.04
        - 6.0
      - - 2.25
        - 6.34
      - - 2.64
        - 3.33
      - - 2.61
        - 5.58
      - - 2.01
        - 5.7
      - - 2.58
        - 6.11
      - - 2.71
        - 7.04
      - - 2.75
        - 5.74
      - - 4.01
        - 5.45
      - - 2.14
        - 5.12
      - - 3.75
        - 5.23
      - - 2.82
        - 7.02
      - - 2.64
        - 8.13
      - - 2.73
        - 5.54
      - - 3.56
        - 5.97
      - - 3.34
        - 6.17
      - - 3.44
        - 5.75
      - - 2.66
        - 7.22
      - - 2.73
        - 4.95
      - - 2.85
        - 7.06
    - label: S106+S107 T=20.5 (99 tiles)
      points:
      - - 2.09
        - 3.31
      - - 1.83
        - 3.26
      - - 2.96
        - 4.29
      - - 2.41
        - 3.54
      - - 3.89
        - 2.31
      - - 3.14
        - 3.25
      - - 3.11
        - 4.55
      - - 4.02
        - 5.2
      - - 2.89
        - 4.58
      - - 3.48
        - 3.46
      - - 4.1
        - 4.07
      - - 4.73
        - 2.15
      - - 5.95
        - 5.25
      - - 2.91
        - 3.28
      - - 2.33
        - 3.66
      - - 3.53
        - 3.11
      - - 2.68
        - 4.29
      - - 4.55
        - 3.81
      - - 2.88
        - 3.24
      - - 3.21
        - 3.21
      - - 3.5
        - 4.76
      - - 4.37
        - 3.0
      - - 5.06
        - 3.77
      - - 2.02
        - 3.72
      - - 2.56
        - 3.57
      - - 4.96
        - 2.65
      - - 2.23
        - 4.22
      - - 3.18
        - 3.85
      - - 2.56
        - 4.85
      - - 3.37
        - 3.96
      - - 3.13
        - 3.34
      - - 2.69
        - 2.85
      - - 3.11
        - 4.49
      - - 3.42
        - 3.85
      - - 2.19
        - 2.93
      - - 2.81
        - 4.68
      - - 2.93
        - 3.4
      - - 2.1
        - 3.58
      - - 2.74
        - 4.1
      - - 3.34
        - 4.24
      - - 4.78
        - 4.14
      - - 3.25
        - 3.97
      - - 3.64
        - 4.39
      - - 4.02
        - 5.05
      - - 3.38
        - 3.58
      - - 2.43
        - 3.86
      - - 3.31
        - 4.2
      - - 2.53
        - 4.09
      - - 2.82
        - 4.25
      - - 3.64
        - 3.74
      - - 5.78
        - 2.26
      - - 4.0
        - 3.46
      - - 4.26
        - 3.89
      - - 3.62
        - 3.33
      - - 3.76
        - 3.91
      - - 3.37
        - 3.66
      - - 2.37
        - 3.62
      - - 1.92
        - 4.11
      - - 2.35
        - 4.53
      - - 2.09
        - 3.51
      - - 2.76
        - 2.76
      - - 2.79
        - 4.42
      - - 2.25
        - 3.81
      - - 3.52
        - 3.77
      - - 3.52
        - 3.57
      - - 3.62
        - 3.87
      - - 2.34
        - 3.35
      - - 2.82
        - 2.75
      - - 1.84
        - 4.21
      - - 2.21
        - 3.54
      - - 2.43
        - 2.5
      - - 2.6
        - 4.76
      - - 3.26
        - 2.57
      - - 2.0
        - 4.38
      - - 2.23
        - 3.96
      - - 3.34
        - 3.87
      - - 5.86
        - 4.92
      - - 1.84
        - 3.66
      - - 2.75
        - 3.79
      - - 2.04
        - 3.76
      - - 2.25
        - 3.9
      - - 2.64
        - 1.85
      - - 2.61
        - 3.35
      - - 2.01
        - 3.58
      - - 2.58
        - 3.65
      - - 2.71
        - 4.63
      - - 2.75
        - 3.37
      - - 4.01
        - 3.3
      - - 2.14
        - 3.02
      - - 3.75
        - 3.21
      - - 2.82
        - 4.5
      - - 2.64
        - 5.12
      - - 2.73
        - 3.41
      - - 3.56
        - 3.66
      - - 3.34
        - 3.9
      - - 3.44
        - 3.58
      - - 2.66
        - 4.58
      - - 2.73
        - 2.98
      - - 2.85
        - 4.49
    - label: S49+S50 T=20.0 (49 tiles)
      points:
      - - 3.98
        - 7.11
      - - 4.78
        - 6.6
      - - 3.03
        - 8.32
      - - 2.53
        - 5.57
      - - 3.11
        - 5.62
      - - 3.47
        - 6.06
      - - 3.37
        - 4.83
      - - 3.86
        - 6.7
      - - 2.86
        - 5.5
      - - 2.91
        - 5.64
      - - 3.24
        - 6.16
      - - 2.05
        - 4.69
      - - 2.83
        - 5.85
      - - 3.83
        - 7.33
      - - 3.11
        - 5.47
      - - 3.99
        - 4.95
      - - 2.02
        - 5.79
      - - 4.84
        - 8.51
      - - 2.98
        - 5.59
      - - 6.34
        - 4.14
      - - 4.52
        - 3.11
      - - 3.93
        - 6.5
      - - 2.57
        - 4.74
      - - 3.03
        - 6.29
      - - 3.42
        - 5.62
      - - 3.34
        - 6.35
      - - 2.69
        - 7.1
      - - 2.82
        - 5.29
      - - 3.19
        - 6.19
      - - 3.01
        - 5.27
      - - 2.96
        - 5.73
      - - 3.24
        - 4.69
      - - 4.46
        - 4.58
      - - 3.32
        - 6.92
      - - 2.6
        - 4.53
      - - 4.25
        - 5.42
      - - 3.74
        - 4.79
      - - 2.95
        - 5.24
      - - 1.86
        - 6.04
      - - 2.5
        - 6.11
      - - 2.81
        - 6.91
      - - 3.42
        - 5.19
      - - 1.99
        - 4.73
      - - 2.29
        - 5.8
      - - 3.73
        - 5.58
      - - 3.06
        - 4.78
      - - 3.23
        - 5.78
      - - 2.7
        - 5.09
      - - 2.67
        - 5.71
    - label: S76+S77 T=20.0 (27 tiles)
      points:
      - - 5.06
        - 8.58
      - - 7.04
        - 6.27
      - - 7.71
        - 0.92
      - - 6.03
        - 1.95
      - - 7.86
        - 5.2
      - - 7.35
        - 5.34
      - - 6.86
        - 7.33
      - - 11.82
        - 4.01
      - - 7.88
        - 5.93
      - - 6.17
        - 4.59
      - - 5.37
        - 5.04
      - - 9.9
        - 3.98
      - - 5.02
        - 4.66
      - - 7.73
        - 4.81
      - - 7.76
        - 6.06
      - - 10.39
        - 4.47
      - - 8.05
        - 2.9
      - - 8.04
        - 6.0
      - - 8.17
        - 5.33
      - - 8.38
        - 5.11
      - - 6.21
        - 5.9
      - - 6.09
        - 6.39
      - - 7.54
        - 5.44
      - - 7.84
        - 4.62
      - - 6.4
        - 4.62
      - - 8.36
        - 4.67
      - - 7.11
        - 2.93
reproduce:
  command: pytest -v && python scripts/check_results_sync.py
  files:
  - path: findings/code/tess-gaia-dr4-highlat-galactic-tno-survey/survey_runs_summary.json
    label: Run-by-run single-sector and 2-sector survey summary
  repo: https://github.com/thedavidwilson/tess-gaia-dr4-tno/tree/abc97de
  data_inputs: NASA MAST TESS FFIs (Tesscut) + ESA Gaia DR4 (gaiadr4.gaia_source,
    gaiadr4.vari_summary) + JPL Horizons (500@0, 500@-95)
credit:
  observed_by: NASA TESS Mission; ESA Gaia Collaboration
  measured_by: David Wilson (@thedavidwilson)
  found_by: David Wilson (@thedavidwilson)
data:
  survey: TESS Full-Frame Images + Gaia DR4
  release: TESS Sectors 23-107 (MAST) + Gaia DR4
  usage_rules: Public NASA/MAST and ESA Gaia archive data
known_check:
  date: '2026-12-17'
  sources:
  - IMCCE SkyBoT
  - Gaia DR4
  - NASA/IPAC NED
  - JPL Horizons
  - Independent TESS multi-sector precovery
  result: All 42 single-sector threshold crossings ruled out (0 confirmed discoveries);
    Makemake and Eris recovered at SNR > 31
reported_to: not yet
---

## Plain-language summary
We searched 131.20 deg² of single-sector TESS sky and 16.08 deg² of deeper two-sector overlapping sky—focusing on high ecliptic latitudes ($|\beta| > 25^\circ$) and the crowded Galactic plane ($|b| < 10^\circ$)—using *Gaia* DR4 star subtraction and JAX-accelerated shift-and-stacking along bound outer Solar System orbits. Every candidate crossing our inverted-reflex control ceiling was ruled out upon vetting, setting calibrated injection-recovery benchmarks down to $T = 20.5$ in the South Galactic Pole (`S106+S107`) while demonstrating that $21''\text{ pix}^{-1}$ Galactic-midplane stacks remain confusion-limited.

## Introduction
Most trans-Neptunian object (TNO) surveys concentrate near the ecliptic and avoid the Milky Way, leaving high-inclination dwarf planets (like (136199) Eris) and Galactic-plane sightlines under-explored. Following Han et al. (2026), who used TESS Full-Frame Images with *Gaia* DR3 subtraction near the ecliptic, we extend the blind shift-and-stack technique to high ecliptic latitudes and dense Galactic-plane fields using *Gaia* DR4 photometry and proper motions ($G \leq 23$).

## Methods
Each $90 \times 90$-pixel ($0.2756\text{ deg}^2$) TESS cutout is binned to 1-hour cadences, subtracted per frame with `tglc` using *Gaia* DR4 positions and proper motions, filtered for perigee Earth-shine ramps and CCD metal-strap stripes, and evaluated on a correlated bound-orbit grid ($d \in [35, 110]\text{ AU}$, `Horizons.vectors(refplane="earth")`) using a 10%-per-tail alpha-trimmed clipped SNR. Every physical trajectory is paired with an inverted-reflex null control (`-r_TESS`), and two-sector extensions (`S49+S50`, `S44+S45`, `S76+S77`, `S106+S107`) coherently reproject Sector B onto Sector A's WCS grid (`50.4`–`57.2 d` baselines).

## Results
Live benchmarks recover (136472) Makemake (clipped SNR `35.74`) and (136199) Eris (clipped SNR `31.22`) with `0/34` null exceedances ($\text{FPR} \leq 0.084$) and $0.0016$–$0.0026\text{ pix}$ RMS residuals against direct JPL Horizons `500@-95` ephemerides, while Galactic-plane TNO 2026 ED138 ($V = 19.63$, $b = -11.31^\circ$) sits below the blind ceiling (`+0.84` vs. `0.98`). Across 476 single-sector tiles ($2.144 \times 10^8$ physical trajectories), 42 raw crossings were all rejected by *Gaia* DR4, SkyBoT, NED, light-curve, or multi-sector precovery checks; in the 99-tile `S106+S107` South Galactic Pole `0.1 pix/day` sweep ($8.42\text{ deg}^2$ interior, `Null med/max = 1.54/2.88`), single-track on-grid recovery reaches **97.0% (96/99)** at $T = 20.0$ and **76.8% (76/99)** at $T = 20.5$ with zero false positives.

## Discussion
Because our synthetic benchmarks injected a single on-grid track per tile at $(T, d = 60\text{ AU})$ rather than a randomized multi-$(x, y, d, v)$ end-to-end population, we report them strictly as injection-recovery benchmarks rather than population surface-density limits. Extending wide-area two-sector `0.1 pix/day` stacking across additional quiet TESS overlap zones can push high-latitude sensitivity beyond $T \approx 20.5$, whereas deeper Galactic-midplane searches require higher-angular-resolution surveys such as the Vera C. Rubin Observatory.
