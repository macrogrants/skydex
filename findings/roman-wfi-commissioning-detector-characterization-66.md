---
id: roman-wfi-commissioning-detector-characterization-66
name: 'Roman WFI Commissioning: 66 Detector Calibration & Instrument Performance Measurements Across 14
  Programs'
batch_count: 66
short_description: 66 Roman WFI detector calibration measurements across 14 commissioning programs and
  10 test suites
claim: 'We consolidate 66 program-level Nancy Grace Roman Space Telescope Wide Field Instrument (WFI)
  detector characterization measurements across 14 commissioning programs (1006, 1007, 1018, 1020, 1026,
  1043, 1049, 1054, 1055, 1061, 1062, 1083, 1084, 1087) into a single structured synthesis covering 10
  instrument tests: bright-star saturated flux recovery (9), PSF spatial variation (9), static hot/warm
  pixel defects (9), brighter-fatter effect (9), detector pixel/read noise and lag-1 correlation (8),
  persistence/latent brackets (8), large-scale sky-flat residuals (6), cosmic-ray sharp-pixel rates (4),
  unsaturated nonlinearity curvature (3), and saturated-star crosstalk ghost coefficients (1). This replaces
  66 fragmented per-program cards while preserving all per-program summaries and claims in a machine-readable
  CSV.'
claim_type: measurement
status: candidate
kind: instrument-calibration
uat:
- Astronomical detectors
- Calibration
- Astronomical instrumentation
- Infrared astronomy
moving: false
discoverer: Phuong M. Cao (@pmcao), Anna Cao, Alex Cao
discovered_date: '2026-12-13'
viewer: data-plot
reproduce:
  files:
  - path: findings/code/roman-wfi-commissioning-detector-characterization-66/detector_characterization_66.csv
    label: All 66 Roman WFI commissioning detector measurements (slugs, programs, summaries, claims)
  data_inputs: Public Nancy Grace Roman Space Telescope WFI Level-2 commissioning exposures (programs
    1006-1087) and Gaia DR4 reference catalogs.
viewer_data:
  plot:
    title: 'Roman WFI Commissioning Characterization: Studies per Instrument Test (10 Test Families, N=66)'
    x_label: Test Family Index (1=Brighter-Fatter .. 10=Crosstalk; see table)
    y_label: Program-Level Measurements (count)
    series:
    - label: Program-level studies (total N=66)
      mode: markers
      color: '#2563eb'
      points:
      - - 1
        - 9
      - - 2
        - 9
      - - 3
        - 9
      - - 4
        - 9
      - - 5
        - 8
      - - 6
        - 8
      - - 7
        - 6
      - - 8
        - 4
      - - 9
        - 3
      - - 10
        - 1
---

## Summary

This synthesis consolidates **66 program-level Roman Space Telescope WFI detector-characterization measurements** originally submitted across PRs `#2390`–`#2406` (`Batch null-01`..`15`). Rather than publishing one top-level card per `(test, program)` pair, all 66 measurements across **14 public commissioning programs** (`1006, 1007, 1018, 1020, 1026, 1043, 1049, 1054, 1055, 1061, 1062, 1083, 1084, 1087`) are unified into one `batch_count: 66` catalog spanning 10 instrument characterization suites.

## Test-Family Overview

| # | Instrument Characterization Test | Studies | Roman Commissioning Programs |
| ---: | --- | ---: | --- |
| 1 | **Bright-Star Saturated Flux Recovery** | 9 | `1006, 1007, 1018, 1020, 1043, 1049, 1054, 1055, 1061, 1062, 1083, 1084, 1087` |
| 2 | **Brighter-Fatter Effect** | 9 | `1006, 1018, 1020, 1026, 1043, 1049, 1054, 1055, 1061, 1062, 1083, 1084, 1087` |
| 3 | **PSF Spatial Variation** | 9 | `1007, 1018, 1020, 1026, 1043, 1049, 1054, 1055, 1061, 1062, 1083, 1087` |
| 4 | **Static Defective-Pixel Census** | 9 | `1006, 1007, 1018, 1020, 1043, 1054, 1055, 1061, 1062, 1083, 1087` |
| 5 | **Detector Pixel / Read Noise** | 8 | `1007, 1020, 1026, 1043, 1054, 1055, 1061, 1083, 1087` |
| 6 | **WFI Persistence / Latents** | 8 | `1006, 1007, 1018, 1020, 1043, 1055, 1061, 1062, 1083, 1087` |
| 7 | **Large-Scale Sky-Flat Residuals** | 6 | `1007, 1043, 1049, 1054, 1055, 1062, 1084, 1087` |
| 8 | **Cosmic-Ray Sharp-Pixel Rate** | 4 | `1026, 1043, 1055, 1087` |
| 9 | **Unsaturated Nonlinearity** | 3 | `1020, 1049, 1062, 1083, 1084, 1087` |
| 10 | **Saturated-Star Crosstalk** | 1 | `1087` |

## Methodology & Scope

- **Data inputs:** Public Roman WFI Level-2 calibrated exposures and source catalogs across deep fields (COSMOS `1049`, EDFS `1062`, PFAC `1084`), Galactic bulge (`1054`), LMC (`1006`, `1018`), M13 stare (`1055`), Kepler-field tiles (`1007`, `1087`), ecliptic fields (`1020`, `1083`), Abell 3128 (`1061`), and commissioning testbeds (`1026`, `1043`), cross-matched against Gaia DR4 where photometric/astrometric references were required.
- **Validation discipline:** Measurements track detector-level systematics (18 WFI SCAs), per-filter and per-exposure-time stratification (avoiding pooling across mismatched exposure classes), and comparison against pipeline DQ masks (`HOT`/`WARM`) and shifted/randomized controls.

## Caveats & Data Access

- **Commissioning data:** All results reflect early Roman WFI commissioning pipeline reductions and may shift as official reference files (flats, nonlinearity, persistence, IPC/crosstalk, and PSF models) are updated by STScI.
- **Machine-readable archive:** The full per-study quantitative claims and metadata for all 66 measurements are preserved in `findings/code/roman-wfi-commissioning-detector-characterization-66/detector_characterization_66.csv`.
