---
id: euclid-dr1-gaia-white-dwarfs-strong-h2-absorption
name: LEHPM 1050 and four other Gaia white dwarfs with a strong near-infrared deficit in Euclid DR1
batch_count: 5
short_description: 'Five nearby white dwarfs much dimmer in the infrared than normal ones: candidates for rare cool atmospheres'
claim: 'Five known Gaia white dwarfs (G = 19.1 to 20.3; 69 to 116 pc from Gaia DR4 parallaxes) are candidates for strong collision-induced H2 absorption: their Euclid DR1 J or H flux lies 3.7 to 15.2 sigma below the best ordinary-atmosphere fit without strong absorption, and mixed H/He models at 3200 to 5150 K fit them. They are absent from the infrared-faint sample of Bergeron et al. 2022; no spectrum yet.'
claim_type: characterization (candidate)
kind: infrared-faint white dwarf candidates
uat:
- White dwarf stars
- Stellar atmospheres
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
  scale_label: 30 arcsec, centred on LEHPM 1050 (Gaia DR3 4922114228674321792)
coords:
  ra_deg: 13.11731
  dec_deg: -52.611167
  epoch_mjd: 57388.0
identifiers:
- Gaia DR3 4922114228674321792
- Gaia DR3 4729108809392699392
- Gaia DR3 6487573599829346176
- Gaia DR3 4768450851559548672
- Gaia DR3 4727802456435996544
- LEHPM 1050
- WDJ005227.80-523639.51
summary_rows:
- label: stars
  value: 5 known Gaia white dwarfs
  dim: G = 19.1 to 20.3; Gentile Fusillo et al. 2021, Pwd >= 0.996
- label: distance
  value: 69 to 116 pc
  dim: Gaia DR4 parallaxes 8.60 to 14.57 mas (errors 0.13 to 0.34, RUWE 0.98 to 1.01); model distances agree within 2 to 22 %
- label: deficit
  value: J or H 3.7 to 15.2 sigma low
  dim: against the best fit without strong absorption (pure H, pure He or weakly absorbed mixed models)
- label: second instrument
  value: VISTA VHS J for 4 of 5
  dim: lies between Euclid Y and J as expected; H rests on Euclid alone
- label: known-object test
  value: J0416-1826 missed
  dim: 'added 2026-12-20: 1 of 3 Bergeron et al. 2022 stars in DR1 was in our sample; strong absorption preferred, but no model fits it'
viewer_data:
  export_pill: Euclid DR1 + Legacy Surveys DR10 + Gaia DR4 · 5 Gaia white dwarfs with a strong near-infrared deficit
  plot:
    mode: spectrum
    x_label: 'Wavelength (micron): Legacy Surveys g r i z, Euclid Y J H'
    y_label: Observed magnitude (AB); Euclid template-fit, calibrated
    invert_y: true
    series:
    - label: Gaia DR3 4922114228674321792 (G = 19.09)
      style: line
      points:
      - - 0.48
        - 19.574
      - - 0.62
        - 18.968
      - - 0.78
        - 18.808
      - - 0.91
        - 18.799
      - - 1.08
        - 18.991
        - 0.007
      - - 1.37
        - 19.542
        - 0.009
      - - 1.77
        - 20.517
        - 0.014
    - label: Gaia DR3 4729108809392699392 (G = 19.23)
      style: line
      points:
      - - 0.48
        - 19.709
      - - 0.62
        - 19.131
      - - 0.78
        - 18.951
      - - 0.91
        - 18.962
      - - 1.08
        - 19.12
        - 0.006
      - - 1.37
        - 19.614
        - 0.006
      - - 1.77
        - 20.341
        - 0.009
    - label: Gaia DR3 6487573599829346176 (G = 19.78)
      style: line
      points:
      - - 0.48
        - 20.201
      - - 0.62
        - 19.68
      - - 0.78
        - 19.54
      - - 0.91
        - 19.573
      - - 1.08
        - 19.723
        - 0.009
      - - 1.37
        - 20.264
        - 0.011
      - - 1.77
        - 20.853
        - 0.014
    - label: Gaia DR3 4768450851559548672 (G = 20.30)
      style: line
      points:
      - - 0.48
        - 20.705
      - - 0.62
        - 20.015
      - - 0.78
        - 20.359
      - - 0.91
        - 20.865
      - - 1.08
        - 21.545
        - 0.039
      - - 1.37
        - 22.325
        - 0.052
      - - 1.77
        - 23.438
        - 0.083
    - label: Gaia DR3 4727802456435996544 (G = 20.34)
      style: line
      points:
      - - 0.48
        - 20.852
      - - 0.62
        - 20.231
      - - 0.78
        - 20.054
      - - 0.91
        - 20.077
      - - 1.08
        - 20.355
        - 0.012
      - - 1.37
        - 21.11
        - 0.015
      - - 1.77
        - 22.196
        - 0.03
reproduce:
  command: python3 findings/code/euclid-dr1-gaia-white-dwarfs-strong-h2-absorption/build.py <euclid-oddities v1.2 checkout> <control dir> .
  files:
  - path: findings/code/euclid-dr1-gaia-white-dwarfs-strong-h2-absorption/gaia_white_dwarfs.csv
    label: 'The five stars: Gaia, Legacy Surveys, Euclid, VISTA photometry, DR3 and DR4 parallaxes, fits'
  - path: findings/code/euclid-dr1-gaia-white-dwarfs-strong-h2-absorption/build.py
    label: Builds this table and the plot from the v1.2 tables
  repo: https://github.com/romainsimon/euclid-oddities/tree/v1.2
  data_inputs: 'Euclid DR1 MER catalogue (ESA TAP), Legacy Surveys DR10 Tractor, Gentile Fusillo et al. 2021 (VizieR J/MNRAS/508/3877), VISTA VHS DR5 (NOIRLab Data Lab), Gaia DR4 (ESA TAP). Pipeline: track-m-moving-faint/stage2 of the repo; Zenodo DOI 10.5281/zenodo.24304792'
credit:
  observed_by: ESA Euclid (DR1), ESA Gaia (DR3, DR4), DESI Legacy Imaging Surveys (DR10), ESO VISTA (VHS DR5)
  measured_by: 'Romain Simon with Claude Fable 5.2 and Claude Opus 5.5 (Anthropic) in Claude Code: measurements and fits by pre-registered scripts; Claude Fable 5.2 looked at the cutouts of the 47 selected faint sources and removed none'
  found_by: Romain Simon (@romainsimon), independent researcher, with Claude (Anthropic)
data:
  survey: Euclid DR1 wide survey, Gaia, Legacy Surveys DR10, VISTA VHS
  release: Euclid DR1; Gaia DR3 and DR4; LS DR10; VHS DR5
  usage_rules: 'Catalogue values only; no Euclid pixels are attached. Euclid DR1: CC BY-NC 3.0 IGO, Data from ESA Euclid/Euclid Consortium/NASA/DR1-2026, DOI 10.57780/esa-d079c51. Gaia DR3/DR4, Legacy Surveys DR10, VISTA VHS DR5, RACS, GLEAM, VLASS and SIMBAD are public archival datasets.'
known_check:
  date: '2026-12-20'
  sources:
  - SIMBAD and VizieR by position within 4 to 10 arcsec (2026-11-25)
  - Bergeron et al. 2022, VizieR J/ApJ/934/36, object by object (2026-11-25)
  - OpenAlex and Zenodo by Gaia DR3 id and by name (2026-12-20; query path recovers Gaia BH1)
  - 'arXiv API by Gaia id (2026-12-20; not a valid test: it does not recover Gaia BH1 either)'
  - 'arXiv 2611.36036 (Euclid DR1 white dwarfs, posted 2026-11-26): its catalogue is not yet at the CDS or on Zenodo (2026-12-20)'
  - skydex.org findings and attached catalogues, 20 arcsec (2026-12-20)
  result: Known white dwarfs, listed only in catalogue and automatic-classification papers. No paper on an infrared deficit for any of the five found. arXiv 2611.36036, posted a day after our release, reports 62 Gaia white dwarfs with an apparent near-infrared deficit in Euclid DR1 without listing them; at least three of the five are probably among them.
reported_to: not yet; first published 2026-11-25 in Euclid Oddities v1.2 (Zenodo DOI 10.5281/zenodo.24531470)
---

## Plain-language summary
Old, cold white dwarfs can form hydrogen molecules that absorb infrared light. We found five nearby white dwarfs that look much dimmer in Euclid's infrared images than ordinary white dwarfs of the same colour, which makes them candidates for this rare kind of atmosphere.

## Introduction
About 105 such infrared-faint white dwarfs have been analysed in detail (Bergeron et al. 2022). Euclid DR1 adds deep Y, J and H photometry for thousands of Gaia white dwarfs.

## Methods
We matched Gaia white dwarfs (Gentile Fusillo et al. 2021, Pwd > 0.75, Dec < -15) to Euclid DR1 point sources and fitted Legacy Surveys g, r, i, z plus calibrated Euclid Y, J, H with public model grids (pure H, pure He, He/H = 1e2, 1e5, 1e8). The rule (a strong-absorption model beats every ordinary model by delta chi2 >= 16, with an acceptable fit) was frozen before any candidate was read. Controls, run on the faint sample: noise alone reaches at most delta chi2 = 8.2 among 8,186 sources, and injected absorbed sources are recovered in 80 % of draws. Known-object test, added on 2026-12-20 after publication: of the 105 Bergeron et al. stars, 3 lie in DR1; one (J0416-1826) entered our sample, and the rule prefers strong absorption for it (delta chi2 = 258) but rejects it because no model fits (p = 2e-16).

## Results
Five of the 3,123 Gaia white dwarfs that pass the quality cuts are selected. Gaia DR4 confirms their parallaxes, and VISTA VHS J independently confirms the near-infrared level for four.

| Gaia DR3 | G | d (pc, DR4) | d (pc, model) | best model | J / H residual (sigma) |
|---|---|---|---|---|---|
| 4922114228674321792 | 19.09 | 69 | 67 | He/H = 1e2, 4850 K | -3.3 / -9.3 |
| 4729108809392699392 | 19.23 | 79 | 78 | He/H = 1e2, 5100 K | -2.5 / -3.7 |
| 6487573599829346176 | 19.78 | 115 | 103 | He/H = 1e2, 5150 K | -4.1 / -2.9 |
| 4768450851559548672 | 20.30 | 92 | 72 | He/H = 1e5, 3200 K | -9.1 / -10.9 |
| 4727802456435996544 | 20.34 | 116 | 106 | He/H = 1e2, 4500 K | -7.1 / -15.2 |

## Discussion
These stars come from the calibration sample, so they are not a blind result, and our grids are simpler than the models of Bergeron et al.; temperatures below 4000 K should not be read literally. The H band rests on Euclid alone. arXiv 2611.36036, posted a day after our release, uses the same Gaia catalogue and Euclid DR1 and reads its 62 apparent deficits as noise and systematics; at least three of our five are probably among them, but those three lie 9 to 15 sigma low, far beyond a 3 sigma noise tail. The decisive test is a near-infrared spectrum or ground-based H and K photometry, feasible on a 4 m telescope; the Gaia DR4 low-resolution spectra stop near 1 micron, short of the main absorption.
