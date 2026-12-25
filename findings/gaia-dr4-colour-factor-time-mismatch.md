---
id: gaia-dr4-colour-factor-time-mismatch
name: "Candidate time-dependent mismatch in the Gaia DR4 colour factor"
short_description: "Gaia DR4's colour correction for single observations is off by different amounts at different times"
claim: "The Gaia DR4 column colour_factor_al follows the changes with time measured with 1445 RR Lyrae stars in outline, but its size is off by different amounts at different times, and no single scale factor repairs it (χ² = 456 and 477 for 18 degrees of freedom in the two fields of view). In a test planned beforehand, 1214 Cepheids in the Magellanic Clouds show a similar mismatch. Candidate: not peer reviewed and not yet checked independently."
claim_type: characterization
status: candidate
kind: astrometric-systematics
uat:
  - Astrometry
  - RR Lyrae variable stars
  - Cepheid variable stars
moving: false
discoverer: "Nirbhay Saxena (@nirbhaysax)"
discovered_date: "2026-12-22"
viewer: data-plot
viewer_data:
  plot:
    mode: timeseries
    x_label: Year
    y_label: "Colour factor minus its mean (mas µm)"
    x_min: 2014.4
    x_max: 2020.2
    series:
      - label: "DR4 column, following field of view"
        style: line
        points:
          - [2014.55, 0.9903]
          - [2014.826, 0.9903]
          - [2014.826, 0.8404]
          - [2015.102, 0.8404]
          - [2015.102, -1.9598]
          - [2015.378, -1.9598]
          - [2015.378, 0.8602]
          - [2015.654, 0.8602]
          - [2015.654, 0.7638]
          - [2015.93, 0.7638]
          - [2015.93, -0.1178]
          - [2016.206, -0.1178]
          - [2016.206, -0.5284]
          - [2016.482, -0.5284]
          - [2016.482, -0.3559]
          - [2016.758, -0.3559]
          - [2016.758, 1.2563]
          - [2017.034, 1.2563]
          - [2017.034, 1.0192]
          - [2017.31, 1.0192]
          - [2017.31, 0.3634]
          - [2017.586, 0.3634]
          - [2017.586, 0.9093]
          - [2017.862, 0.9093]
          - [2017.862, 0.2761]
          - [2018.138, 0.2761]
          - [2018.138, -0.7022]
          - [2018.414, -0.7022]
          - [2018.414, -0.9645]
          - [2018.69, -0.9645]
          - [2018.69, -1.3006]
          - [2018.966, -1.3006]
          - [2018.966, -0.1904]
          - [2019.242, -0.1904]
          - [2019.242, -0.1201]
          - [2019.518, -0.1201]
          - [2019.518, -0.1167]
          - [2019.794, -0.1167]
          - [2019.794, -0.0958]
          - [2020.07, -0.0958]
      - label: "Measured with 1445 RR Lyrae stars"
        points:
          - [2014.688, 0.7058, 0.2435]
          - [2014.964, 0.0422, 0.0874]
          - [2015.24, -2.6819, 0.0928]
          - [2015.516, 0.4428, 0.1356]
          - [2015.792, 0.4689, 0.0683]
          - [2016.068, -0.2364, 0.0714]
          - [2016.344, -0.3139, 0.0791]
          - [2016.62, -0.058, 0.0896]
          - [2016.896, 1.0014, 0.0881]
          - [2017.172, 0.7364, 0.0674]
          - [2017.448, 0.0067, 0.0897]
          - [2017.724, 0.2972, 0.0564]
          - [2018.0, -0.0142, 0.0675]
          - [2018.276, -0.4391, 0.0638]
          - [2018.552, -0.3139, 0.0644]
          - [2018.828, -0.5296, 0.0642]
          - [2019.104, 0.055, 0.0641]
          - [2019.38, 0.2819, 0.0685]
          - [2019.656, 0.2724, 0.0666]
          - [2019.932, 0.4182, 0.0681]
summary_rows:
  - label: stars
    value: "1445 RR Lyrae, 1214 Cepheids"
  - label: best single scale factor
    value: "χ² = 456 and 477"
    dim: "18 degrees of freedom"
  - label: variance explained by the column
    value: "62% to 85%"
reproduce:
  command: python verify_paper.py
  files: []
  repo: https://doi.org/10.5281/zenodo.25604043
  data_inputs: "Gaia DR4 epoch astrometry and epoch photometry from the Gaia archive. The download scripts are in the data record."
credit:
  observed_by: "ESA/Gaia/DPAC"
  measured_by: "Nirbhay Saxena, with Claude (Anthropic)"
  found_by: "Nirbhay Saxena"
data:
  survey: Gaia
  release: Gaia DR4
  usage_rules: "Public Gaia archive data, used with the credit ESA/Gaia/DPAC"
known_check:
  date: "2026-12-24"
  sources: ["arXiv", "Zenodo", "Skydex", "web search", "ESA list of known DR4 issues"]
  result: "No time-resolved test of the column with stars that change colour was found. Closest: Jiménez Alba (2026, 52 Cepheids) and Decin et al. (2026, arXiv:2612.08306, Appendix H, 598 AGB stars), both without time resolution, and Ghavami (2026, 10.5281/zenodo.25138178, red dwarfs, three time spans)."
reported_to: "Preprint on Zenodo (10.5281/zenodo.25604704), 2026-12-24. Gaia helpdesk: not yet."
---

## Plain-language summary
Gaia records a star at a slightly different position depending on its colour. Its fourth data release includes a column that lets users correct this for stars that change colour. I tested the column with 1445 pulsating stars. It has roughly the right pattern over the years, but its size is off by different amounts at different times.

## Introduction
DR4 corrects every star with one fixed colour, so stars that change colour keep part of the shift in their single observations. The column `colour_factor_al` gives this shift per unit of colour. [Jiménez Alba](https://skydex.org/gaia-dr4-hst-cepheid-ccd-chromaticity) tested it with 52 Cepheids, and [Decin et al.](https://arxiv.org/abs/2612.08306) used it to fit a colour term for 598 AGB stars. [Ghavami](https://doi.org/10.5281/zenodo.25138178) corrected red dwarfs, whose colours do not change, with a coefficient that differs between three time spans. I found no time-resolved test with stars that change colour.

## Methods
I selected RR Lyrae stars with large amplitudes between G = 12 and 19 and fitted the positions of all stars together, with one shared colour factor for each field of view and each of 20 time blocks. The DR4 column went through the same fit. The colour of each visit came from the smooth relation between the colour and the brightness of the star. In simulations with a known colour factor, the fit recovered 0.96 and 0.95 of its changes with time in the two fields of view. A second test with 1214 Cepheids in the Magellanic Clouds was planned before their epoch data were downloaded.

## Results
The measured factor follows the column in outline (correlation 0.86 and 0.84), but the sizes do not agree (χ² = 579 and 711 for 19 degrees of freedom). The best single scale factor does not repair this (χ² = 456 and 477 for 18 degrees of freedom). The Cepheids show a similar mismatch, 0.79 ± 0.12 and 0.75 ± 0.13 times its size in the RR Lyrae stars. The column still explains 62% to 85% of the variance of the changes with time. The graph shows the following field of view.

## Discussion
Colour explains the mismatch better than brightness does, but a smaller brightness effect is possible. The cause is unknown. The test is insensitive to the mean level of the column and does not cover red stars, and the RR Lyrae result is exploratory. Constant stars that DR4 processed with a wrong colour could show whether the image model is involved. Until then, the column should be used with a smooth colour, as single-visit colours make the positions of most RR Lyrae stars fainter than G = 17 worse.

Paper: [10.5281/zenodo.25604704](https://doi.org/10.5281/zenodo.25604704). Data and code: [10.5281/zenodo.25604043](https://doi.org/10.5281/zenodo.25604043).

AI use: Claude (Anthropic) did most of the analysis and coding and drafted this entry. Gemini (Google) reviewed the plans, analysis and text of the paper. I approved the tests and this entry, and take full responsibility.
