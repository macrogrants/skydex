---
id: tic-178938417-eclipse-spacing
name: Changing eclipse spacing in TIC 178938417
short_description: Two eclipses in the same orbit occurred about 24 minutes farther apart in 2026 than in 2020
claim: The median broad-to-narrow eclipse separation in TIC 178938417 increased by 23.66 min between TESS sector 32 and sectors 106–109. The timing change is a candidate for independent follow-up.
claim_type: candidate
kind: eclipse timing variation
uat:
- Eclipsing binary stars
- Eclipsing binary minima timing method
- Orbital motion
moving: false
hunt: self-lensing-bh-tess
discoverer: Wentao Li (@VictorLiwentao)
github:
- VictorLiwentao
discovered_date: '2026-12-22'
viewer: figure
images:
  cutout: null
  figure: findings/assets/tic-178938417-eclipse-spacing/figure.png
  figure_caption: Individual eclipse separations and coverage-only medians above. Below, the observed changes exceed shifts in fixed-gap controls.
coords:
  ra_deg: 68.27588128
  dec_deg: -24.01330655
  epoch_mjd: null
identifiers:
- TIC 178938417
- Gaia DR3 4894801780022148608
- ASAS 043306-2400.8
viewer_data: {}
reproduce:
  command: cd findings/code/tic-178938417-eclipse-spacing && python3 replay.py && python3 figure.py
  files:
  - path: findings/code/tic-178938417-eclipse-spacing/README.md
    label: README.md
  - path: findings/code/tic-178938417-eclipse-spacing/replay.py
    label: replay.py
  - path: findings/code/tic-178938417-eclipse-spacing/checks.csv
    label: checks.csv
  - path: findings/code/tic-178938417-eclipse-spacing/coverage.py
    label: coverage.py
  - path: findings/code/tic-178938417-eclipse-spacing/fetch.py
    label: fetch.py
  - path: findings/code/tic-178938417-eclipse-spacing/figure.py
    label: figure.py
  - path: findings/code/tic-178938417-eclipse-spacing/independent_plan.md
    label: independent_plan.md
  - path: findings/code/tic-178938417-eclipse-spacing/ircheck.py
    label: ircheck.py
  - path: findings/code/tic-178938417-eclipse-spacing/orbit.py
    label: orbit.py
  - path: findings/code/tic-178938417-eclipse-spacing/requirements.txt
    label: requirements.txt
  - path: findings/code/tic-178938417-eclipse-spacing/results/coverage.csv
    label: coverage.csv
  - path: findings/code/tic-178938417-eclipse-spacing/results/events.csv
    label: events.csv
  - path: findings/code/tic-178938417-eclipse-spacing/results/external.csv
    label: external.csv
  - path: findings/code/tic-178938417-eclipse-spacing/results/folds.csv
    label: folds.csv
  - path: findings/code/tic-178938417-eclipse-spacing/results/injections.csv
    label: injections.csv
  - path: findings/code/tic-178938417-eclipse-spacing/results/pairs.csv
    label: pairs.csv
  - path: findings/code/tic-178938417-eclipse-spacing/results/pixels.csv
    label: pixels.csv
  - path: findings/code/tic-178938417-eclipse-spacing/results/raw.csv
    label: raw.csv
  - path: findings/code/tic-178938417-eclipse-spacing/results/survey.csv
    label: survey.csv
  - path: findings/code/tic-178938417-eclipse-spacing/results/tests.csv
    label: tests.csv
  - path: findings/code/tic-178938417-eclipse-spacing/results/windows.csv
    label: windows.csv
  - path: findings/code/tic-178938417-eclipse-spacing/second.py
    label: second.py
  - path: findings/code/tic-178938417-eclipse-spacing/sources.csv
    label: sources.csv
  - path: findings/code/tic-178938417-eclipse-spacing/spacing.py
    label: spacing.py
credit:
  observed_by: NASA TESS, ESA Gaia, ASAS and NASA NEOWISE
  measured_by: TESS SPOC light curves and target pixels. Eclipse timing and control analysis by Wentao Li with AI assistance.
  found_by: Wentao Li (@VictorLiwentao), with AI assistance from GPT-Astra 6.3.
data:
  survey: TESS, Gaia, ASAS-3, NEOWISE-R
  release: SPOC two-minute sectors 5, 32, 98, 106–109, pixels in 5, 32 and 98, Gaia DR3 and ASAS-3
  usage_rules: Public archival observations. Attached tables are derived measurements. See README.md for survey acknowledgements.
known_check:
  date: '2026-12-22'
  sources:
  - Villanova TESS Eclipsing Binary Catalog, SPOC TCE 00178938417-02
  - Gaia DR3, AAVSO VSX via CfA VizieR, ASAS-3 and NEOWISE
  - Published GitHub analyses by colindm, bytes06runner, kevinlizarazo and doddo15
  - Skydex index and repository, OpenAlex and DataCite
  - Battley, Pollacco and Armstrong 2020, Figure 10. Chakraborty, Wheeler and Kipping 2020, Table 1.
  - Whiting et al. 2023, Table 2. ExoFOP, NED, arXiv and Zenodo. Direct SIMBAD access failed.
  result: The binary, the shorter period, the catalog discrepancy and an outer-orbit candidate are prior records. This analysis measures differential eclipse spacing. In the sources reviewed, we found no earlier report of the change in eclipse spacing between 2020 and 2026.
reported_to: not yet
---

## Plain-language summary

In the light from TIC 178938417, the wait between a broad eclipse and the next narrow eclipse grew by about 24 minutes between 2020 and 2026. The shift survived several ways of measuring the eclipses, but its physical cause remains open.

## Introduction

A search for gravitational brightening in 659 TESS targets flagged this known eclipsing system because dips lowered the comparison flux. The [Villanova catalog](https://tessebs.villanova.edu/178938417) lists 6.265319 days, while [SPOC detections](https://github.com/colindm/exofinder/blob/00738c08dff8a69048141cd7470238c765db26d8/checked/178938417-tce-5975.json) and a [previous comparison](https://github.com/bytes06runner/exo_gargantua/blob/bd1bd45a10dbf84adcd837abfd2cc7092bcdc417/results/b6_per_target.csv) already show a period near 5.975 days. [Battley et al.](https://doi.org/10.1093/mnras/staa1626) showed the unequal eclipses of HD 28982 in 2020, and [Chakraborty et al.](https://doi.org/10.1093/mnras/staa2928) reported a period of 5.9747 days. We tested whether the interval between eclipses changed.

## Methods

We located dips in 116,284 corrected two-minute measurements from seven TESS sectors and fitted symmetric profiles with free widths to raw aperture flux. We measured 17 complete pairs, compared five timing methods and repeated the selection using observation coverage alone. We recovered 565 artificial pairs at fixed separation in nearby parts of the original light curves and checked difference images in three sectors.

## Results

The mean primary period fitted to these data, 5.975349 days, places a dip deeper than 2,000 parts per million in all 28 covered primary windows, versus one of 25 for the listed catalog timing. The median gap increased by **23.66 minutes** from sector 32 to sectors 106–109. Deleting one pair from each group gives 21.76–25.55 minutes, and selection by coverage gives 22.90 minutes.

| TESS sectors | Complete pairs | Median gap in days |
|---|---:|---:|
| 5 | 4 | 2.525719 |
| 32 | 4 | 2.520248 |
| 98 | 3 | 2.531396 |
| 106–109 | 6 | 2.536675 |

Across 32 usable injection offsets, the largest absolute change in the control medians was 3.65 minutes.

## Discussion

If the 5.4 km/s velocity amplitude in a [provisional Gaia outer-orbit fit](https://github.com/doddo15/gaia-tess-eb-atlas/blob/8cfe66af6f2e4dcf49b221735c8b0e39df26dbcf/vetting/tebc/joint_new_dom.csv) applies to the eclipsing pair, light travel time alone can change this gap by at most eight seconds. Evolving eclipse shapes, spots, blending and orbital dynamics remain possible. The comparison was exploratory, and Gaia, ASAS-3 and NEOWISE did not independently resolve the timing change. Simultaneous multicolor eclipse timing and radial velocities could test the orbital explanation.

## Corrections

2026-12-22 — Corrected the attribution to Chakraborty, Wheeler and Kipping and added the earlier eclipse observations. The measurements are unchanged.
