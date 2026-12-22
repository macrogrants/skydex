---
id: gaia-083726-001811-candidate-triple
name: Candidate co-moving third star near 2MASS J08372671+0018119 (A = Gaia DR4 3078230858072354432)
short_description: A known binary may actually be a triple star system
claim: Gaia DR4 3078230862366830848 (B) is a candidate co-moving companion to 3078230858072354432 (A) and possible third member of the published pair with 3078230931087078016 (C).
claim_type: link
kind: candidate co-moving companion
moving: false
discoverer: Jonathan Win (@jonathanwin4)
discovered_date: '2026-12-20'
coords:
  ra_deg: 129.3613350721
  dec_deg: 0.3031529033
identifiers:
- Gaia DR4 3078230858072354432
- Gaia DR4 3078230862366830848
- Gaia DR4 3078230931087078016
- 2MASS J08372671+0018119
- 2MASS J08372496+0018059
- WISEA J083726.71+001811.6
viewer: data-plot
images:
  survey: legacy
  fov_arcsec: 70
  cutout: https://skydex.org/api/cutout?ra=129.3613350721&dec=0.3031529033&fov=70&survey=legacy&v=2
  cutout_label: Centered on A+B (2MASS J08372671+0018119). C (2MASS J08372496+0018059) is the bright star at lower right. Legacy Survey DR10, north up, east left.
  crosshair: true
summary_rows:
- label: Estimated distance
  value: ~980 light-years
- label: A–B angular separation
  value: 0.784 arcsec
- label: A–B projected separation
  value: ~236 AU
- label: AB–C projected separation
  value: ~8,000 AU
viewer_data:
  plot:
    mode: scatter
    x_label: Gaia scan in time order
    y_label: Absolute prediction error (mas)
    series:
    - label: Zero proper motion for B
      points:
      - - 1
        - 36.427
      - - 2
        - 70.925
      - - 3
        - 83.052
      - - 4
        - 18.818
      - - 5
        - 26.632
      - - 6
        - 31.429
      - - 7
        - 56.102
      - - 8
        - 53.347
      - - 9
        - 54.432
      - - 10
        - 26.529
      - - 11
        - 24.449
      - - 12
        - 37.193
      - - 13
        - 33.916
      - - 14
        - 38.132
      - - 15
        - 38.191
      - - 16
        - 7.567
      - - 17
        - 6.432
      - - 18
        - 7.931
      - - 19
        - 8.443
      - - 20
        - 6.308
      - - 21
        - 32.813
      - - 22
        - 8.543
      - - 23
        - 11.602
      - - 24
        - 0.071
      - - 25
        - 3.051
      - - 26
        - 9.976
      - - 27
        - 6.404
      - - 28
        - 15.503
      - - 29
        - 9.83
      - - 30
        - 10.629
      - - 31
        - 16.217
      - - 32
        - 20.589
      - - 33
        - 6.462
      - - 34
        - 8.058
      - - 35
        - 23.386
      - - 36
        - 13.465
      - - 37
        - 19.903
      - - 38
        - 23.29
      - - 39
        - 2.273
      - - 40
        - 21.179
      - - 41
        - 26.429
      - - 42
        - 14.784
      - - 43
        - 15.551
      - - 44
        - 54.989
      - - 45
        - 29.187
      - - 46
        - 32.078
      - - 47
        - 85.919
      - - 48
        - 80.461
      - - 49
        - 84.52
      - - 50
        - 18.387
      - - 51
        - 99.78
    - label: Shared motion
      points:
      - - 1
        - 0.301
      - - 2
        - 0.944
      - - 3
        - 8.0
      - - 4
        - 0.595
      - - 5
        - 2.648
      - - 6
        - 1.93
      - - 7
        - 0.493
      - - 8
        - 3.28
      - - 9
        - 2.268
      - - 10
        - 1.28
      - - 11
        - 3.381
      - - 12
        - 1.647
      - - 13
        - 1.318
      - - 14
        - 3.654
      - - 15
        - 4.038
      - - 16
        - 1.054
      - - 17
        - 0.098
      - - 18
        - 1.348
      - - 19
        - 1.832
      - - 20
        - 0.384
      - - 21
        - 0.255
      - - 22
        - 1.427
      - - 23
        - 4.458
      - - 24
        - 2.989
      - - 25
        - 0.186
      - - 26
        - 3.827
      - - 27
        - 0.776
      - - 28
        - 3.756
      - - 29
        - 2.019
      - - 30
        - 0.872
      - - 31
        - 1.023
      - - 32
        - 3.066
      - - 33
        - 2.505
      - - 34
        - 0.84
      - - 35
        - 1.739
      - - 36
        - 8.005
      - - 37
        - 5.349
      - - 38
        - 1.247
      - - 39
        - 1.687
      - - 40
        - 0.765
      - - 41
        - 2.608
      - - 42
        - 0.638
      - - 43
        - 2.458
      - - 44
        - 0.403
      - - 45
        - 4.41
      - - 46
        - 1.614
      - - 47
        - 3.695
      - - 48
        - 1.607
      - - 49
        - 0.612
      - - 50
        - 1.356
      - - 51
        - 1.272
reproduce:
  command: python3 findings/code/gaia-083726-001811-candidate-triple/analyze.py
  files:
  - path: findings/code/gaia-083726-001811-candidate-triple/analyze.py
    label: Astrometry and two-source fit
  - path: findings/code/gaia-083726-001811-candidate-triple/stars.csv
    label: Gaia measurements of A, B and C
  - path: findings/code/gaia-083726-001811-candidate-triple/field.csv
    label: Gaia comparison field
  - path: findings/code/gaia-083726-001811-candidate-triple/fits.csv
    label: Subaru target and control fits
  - path: findings/code/gaia-083726-001811-candidate-triple/inputs.json
    label: Queries, image URL and original checksums
  - path: findings/code/gaia-083726-001811-candidate-triple/motion.py
    label: Motion and projection tests
  - path: findings/code/gaia-083726-001811-candidate-triple/vis.csv
    label: Visit means
  - path: findings/code/gaia-083726-001811-candidate-triple/ccd.csv
    label: Derived along-scan positions
  - path: findings/code/gaia-083726-001811-candidate-triple/cov.csv
    label: Catalogue covariance blocks
  - path: findings/code/gaia-083726-001811-candidate-triple/paired.csv
    label: Matched A and B scans
  - path: findings/code/gaia-083726-001811-candidate-triple/controls.csv
    label: Field control sums
  - path: findings/code/gaia-083726-001811-candidate-triple/notes.txt
    label: Methods, limitations and reproduction
  data_inputs: Gaia DR4 source and epoch data, Subaru HSC PDR3 via Legacy Surveys
credit:
  observed_by: ESA Gaia / DPAC, Subaru HSC-SSP via Legacy Surveys, Pan-STARRS and DESI
  measured_by: Survey teams and Jonathan Win with OpenAI Codex assistance (GPT-6.3 Astra)
  found_by: Jonathan Win (@jonathanwin4)
data:
  survey: Gaia and Subaru HSC-SSP
  release: Gaia DR4 and HSC PDR3
  usage_rules: Gaia/DPAC and HSC-SSP. Subaru g and r data via Legacy Surveys. Legacy Survey DR10 image via SkyDex.
known_check:
  date: '2026-12-20'
  sources:
  - SkyDex
  - SIMBAD
  - WDS
  - MSC
  - El-Badry et al.
  - Shariat et al.
  - Gaia DR4 NSS
  - ExoFOP
  - VSX
  - OpenAlex
  - arXiv
  - Zenodo
  - NED
  result: All three sources and A-C are known. No prior explicit A-B association or triple found in the records checked. Priority unresolved.
reported_to: not yet
uat:
- Trinary stars
- Wide binary stars
- Proper motions
- Space astrometry
---

## Plain-language summary

Nearly 1,000 light-years from Earth, a known wide binary may have a third star. Subaru images distinguish two close sources, and five years of Gaia measurements suggest they move together.

## Introduction

[El-Badry et al. (2021, MNRAS)](https://academic.oup.com/mnras/article/506/2/2269/6131876) list C and A as Source1 and Source2 in [VizieR catalogue J/MNRAS/506/2269, row 413048](https://vizier.cfa.harvard.edu/viz-bin/VizieR-4?-source=J%2FMNRAS%2F506%2F2269%2Fcatalog&recno=413048&-out=Source1,Source2). [Shariat et al.](https://zenodo.org/records/17957444) also link A and C. The proposed addition is B, blended with A in 2MASS.

Gaia DR4 positions in ICRS at epoch J2017.5, in decimal degrees.

| Star | Gaia DR4 source ID | RA (°) | Dec (°) |
|---|---|---|---|
| A | 3078230858072354432 | 129.3613350721 | +0.3031529033 |
| B | 3078230862366830848 | 129.3612660299 | +0.3029463415 |
| C | 3078230931087078016 | 129.3540448954 | +0.3014824286 |

## Methods

We fitted two sources to [Subaru images](https://www.legacysurvey.org/viewer?ra=129.361335&dec=0.303153&layer=hsc-dr3&zoom=18) using five nearby stars as alternative image profiles. We used 51 Gaia scans to compare two predictions for B. It could move with A or have zero proper motion while A moves past it. We allowed for annual parallax in both models and held out groups of scans to test the predictions.

## Results

Subaru gives 0.7775–0.7856 arcsec across g and r templates, consistent with Gaia’s 0.784 arcsec. B moves relative to A by +0.38 ± 0.54 east and +0.06 ± 0.37 north in mas per year (jackknife errors). The root-mean-square prediction error for the relative positions was about 14 times larger for the stationary background model (37.95 mas) than for shared motion (2.75 mas).

## Discussion

Blending could bias B’s motion, and C’s positions vary with scan angle. The inferred outer speed depends on the fit, so gravitational binding remains uncertain. Resolved velocities and independent imaging over time could test binding and distinguish a moving interloper.
