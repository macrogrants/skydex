---
id: euclid-dr1-faint-infrared-faint-white-dwarf-candidates
name: 41 faint white dwarf candidates with strong near-infrared absorption in Euclid DR1
batch_count: 41
short_description: 41 faint, fast-moving stars that look like old white dwarfs with unusually dim infrared light
claim: 'Among 9,407 faint white dwarf candidates selected by Legacy Surveys DR10 proper motion and Euclid DR1 colours, 41 (r = 20.9 to 23.3) cannot be fitted without strong collision-induced H2 absorption (delta chi2 >= 16 over every model without strong absorption). For 34 the J and H deficit holds whatever the composition; 7 rest on pure-hydrogen models at 3100 to 3700 K. Candidates only: no spectra, no parallaxes.'
claim_type: archival candidate
kind: infrared-faint white dwarf candidates
uat:
- White dwarf stars
- Stellar atmospheres
- Proper motions
- Infrared photometry
moving: false
discoverer: Romain Simon (@romainsimon), independent researcher, with Claude (Anthropic)
discovered_date: '2026-11-25'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 30
  survey: legacy
  blink_surveys: []
  scale_label: 30 arcsec, centred on the candidate with the largest delta chi2 (r = 20.93)
coords:
  ra_deg: 84.975657
  dec_deg: -49.991169
  epoch_mjd: null
identifiers:
- Euclid DR1 MER object_id -849756573499911687
summary_rows:
- label: candidates
  value: 41 (34 firm, 7 weaker)
  dim: weaker = pure-hydrogen fits at 3100 to 3700 K
- label: parent sample
  value: 9,407 faint moving white dwarf candidates
  dim: Euclid DR1 x Legacy Surveys DR10 motions, median r = 22.3
- label: magnitude
  value: r = 20.9 to 23.3
  dim: model distances 120 to 407 pc (no parallax)
- label: noise control
  value: 0 in 5 full simulations
  dim: largest delta chi2 8.2 against a threshold of 16
- label: injection
  value: 80 % re-selected
  dim: sources drawn from the best models of the selected ones
- label: listed apart
  value: 22 clean sources that fit no model
  dim: not counted; same residual pattern as the known star J0416-1826 (test added 2026-12-20)
viewer_data:
  export_pill: Euclid DR1 + Legacy Surveys DR10 · 41 faint white dwarf candidates with strong near-infrared absorption
  plot:
    mode: scatter
    x_label: r (AB mag, Legacy Surveys DR10)
    y_label: H residual against the best ordinary-atmosphere fit (sigma)
    y_ref: 0
    series:
    - label: firm (34)
      style: points
      points:
      - - 20.93
        - -8.92
      - - 21.33
        - -7.29
      - - 21.83
        - -6.71
      - - 22.05
        - -4.7
      - - 22.53
        - -3.28
      - - 21.34
        - -4.61
      - - 22.68
        - -6.53
      - - 22.34
        - -6.6
      - - 22.39
        - -4.63
      - - 22.17
        - -5.15
      - - 21.22
        - -4.96
      - - 21.93
        - -4.8
      - - 22.18
        - -5.29
      - - 22.77
        - -5.23
      - - 21.68
        - -2.15
      - - 22.41
        - -1.66
      - - 21.63
        - -2.86
      - - 23.32
        - -1.35
      - - 21.16
        - -2.7
      - - 22.48
        - -1.54
      - - 22.78
        - -3.07
      - - 21.55
        - -1.48
      - - 22.39
        - -2.23
      - - 22.74
        - -2.87
      - - 22.96
        - -1.24
      - - 22.53
        - -0.49
      - - 22.48
        - -1.18
      - - 22.71
        - -1.9
      - - 22.91
        - -1.46
      - - 22.5
        - -1.65
      - - 22.98
        - -2.55
      - - 22.99
        - -1.11
      - - 21.18
        - -0.42
      - - 22.84
        - -4.16
    - label: weaker, pure hydrogen only (7)
      style: points
      points:
      - - 23.01
        - -3.63
      - - 22.07
        - -5.11
      - - 22.17
        - -4.77
      - - 23.32
        - -2.77
      - - 23.13
        - -4.24
      - - 22.47
        - -2.91
      - - 23.08
        - -3.16
    - label: fits no model, listed apart (22)
      style: points
      points:
      - - 22.47
        - -1.05
      - - 22.33
        - 0.5
      - - 21.35
        - -2.53
      - - 21.31
        - -6.22
      - - 22.17
        - -2.79
      - - 21.54
        - -4.76
      - - 22.12
        - -2.9
      - - 22.43
        - 0.88
      - - 21.95
        - -5.91
      - - 21.9
        - -3.19
      - - 20.89
        - -7.93
      - - 21.37
        - -3.95
      - - 22.09
        - -2.83
      - - 21.84
        - -6.72
      - - 22.87
        - -1.7
      - - 21.05
        - -7.24
      - - 22.09
        - 0.77
      - - 22.5
        - -3.64
      - - 22.22
        - 0.16
      - - 22.19
        - -7.0
      - - 22.03
        - -12.71
      - - 21.32
        - -2.27
reproduce:
  command: python3 findings/code/euclid-dr1-faint-infrared-faint-white-dwarf-candidates/build.py <euclid-oddities v1.2 checkout> <control dir> .
  files:
  - path: findings/code/euclid-dr1-faint-infrared-faint-white-dwarf-candidates/catalog.csv
    label: 41 candidates (tier firm or weaker) and 22 sources that fit no model, listed apart
  - path: findings/code/euclid-dr1-faint-infrared-faint-white-dwarf-candidates/bench_m.py
    label: 'Known-object test: Bergeron et al. 2022 stars in Euclid DR1'
  - path: findings/code/euclid-dr1-faint-infrared-faint-white-dwarf-candidates/m_bench.json
    label: Output of the known-object test
  - path: findings/code/euclid-dr1-faint-infrared-faint-white-dwarf-candidates/build.py
    label: Builds the catalogue and the plot from the v1.2 tables
  repo: https://github.com/romainsimon/euclid-oddities/tree/v1.2
  data_inputs: 'Euclid DR1 MER catalogue and mosaics (ESA TAP and SAS cutouts), Legacy Surveys DR10 Tractor and proper motions. Rules: track-m-moving-faint/PREREG_M.md and PREREG_M2.md of the repo, frozen before the main runs; Zenodo DOI 10.5281/zenodo.24304792'
credit:
  observed_by: ESA Euclid (DR1), DESI Legacy Imaging Surveys (DR10)
  measured_by: 'Romain Simon with Claude Fable 5.2 and Claude Opus 5.5 (Anthropic) in Claude Code: measurements and fits by pre-registered scripts; Claude Fable 5.2 looked at the cutouts of the 47 selected faint sources and removed none'
  found_by: Romain Simon (@romainsimon), independent researcher, with Claude (Anthropic)
data:
  survey: Euclid DR1 wide survey, Legacy Surveys DR10
  release: Euclid DR1; LS DR10
  usage_rules: 'Catalogue values only; no Euclid pixels are attached. Euclid DR1: CC BY-NC 3.0 IGO, Data from ESA Euclid/Euclid Consortium/NASA/DR1-2026, DOI 10.57780/esa-d079c51. Gaia DR3/DR4, Legacy Surveys DR10, VISTA VHS DR5, RACS, GLEAM, VLASS and SIMBAD are public archival datasets.'
known_check:
  date: '2026-12-20'
  sources:
  - SIMBAD within 10 arcsec of all 41 (2026-11-25)
  - NOIRLab Source Catalog DR2 motions (2026-11-25)
  - skydex.org findings and attached catalogues, 20 arcsec (2026-12-20)
  - Literature on infrared-faint white dwarfs (Bergeron et al. 2022; arXiv 2611.36036)
  result: No SIMBAD object within 10 arcsec of any of the 41; none on Skydex; no published list of faint infrared-faint white dwarfs at these magnitudes found.
reported_to: not yet; first published 2026-11-25 in Euclid Oddities v1.2 (Zenodo DOI 10.5281/zenodo.24531470)
---

## Plain-language summary
The oldest white dwarfs are cold enough for hydrogen molecules to form and absorb their infrared light. We found 41 faint, fast-moving stars whose Euclid infrared colours suggest this rare condition, more than a third as many as the best-studied sample of such stars.

## Introduction
About 105 infrared-faint white dwarfs have been analysed in detail, all within about 100 pc (Bergeron et al. 2022). Euclid DR1 reaches Y, J and H for white dwarfs about two magnitudes fainter.

## Methods
Euclid DR1 point sources moving against their Legacy Surveys DR10 positions, inside a reduced-proper-motion white dwarf box, gave 9,407 candidates (the same motion cuts on 20 million galaxies predict at most 23 false movers in the box); we fitted g, r, i, z and calibrated Euclid Y, J, H with public grids (pure H, pure He, He/H = 1e2, 1e5, 1e8), with rules frozen before any candidate fit was read. A candidate needs an acceptable strong-absorption fit beating every model without strong absorption by delta chi2 >= 16, two flux measurements and clean pixels; Claude looked at the cutouts of the 47 that passed and removed none. Controls: noise-only simulations of the whole sample select none in five draws (largest delta chi2 8.2); injected sources are re-selected in 80 % of draws. Known-object test, added on 2026-12-20 after publication: the one Bergeron et al. star that entered our calibration sample, J0416-1826, was rejected because no model fits it, with residuals (g low, r and i high, Y, J, H low) like those of 22 clean faint sources we list apart, uncounted.

## Results
41 candidates: 21 best fitted by mixed H/He with strong absorption, 17 where every acceptable model is below 4000 K, and 3 with a best model below 4000 K. For 34 the J and H deficit exceeds 3 sigma against plain optical fits of both pure compositions (median deficit 0.79 mag); 7 depend on pure-hydrogen models. Model distances are 120 to 407 pc, and none has a SIMBAD entry within 10 arcsec.

## Discussion
There are no spectra or parallaxes, and the share of halo and thick-disc stars in the selection box at r = 22 to 23 is unknown, so the false-positive rate from contaminants is not measured (from noise alone it is near zero). Our grids are simpler than published ones and miss the most extreme cases, as the known-object test shows. The decisive test is near-infrared spectroscopy or deep K-band photometry of the brightest few on an 8 m telescope.
