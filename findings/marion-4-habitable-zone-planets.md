---
id: marion-4-habitable-zone-planets
name: Marion-4 c and b (EPIC 211904757)
short_description: Possible rocky planet with a 76-day year in the outer habitable zone of a red dwarf 259 light-years away
claim: The M dwarf EPIC 211904757 (79.4 pc) shows three transits of a planet candidate of 1.41 ± 0.07 Earth radii with a period of 75.66579 d, which gets 0.23 to 0.29 times the light that Earth gets, beside a second candidate of 1.29 Earth radii at 26.6714 d. Both are candidates, not confirmed planets.
claim_type: new discovery
status: candidate
kind: exoplanet-transit-candidates
uat:
- Exoplanets
- Transit photometry
- M dwarf stars
- Habitable zone
moving: false
discoverer: Jason Peyton (@ogiebo-survey), with Claude (Anthropic)
discovered_date: '2026-12-24'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 60
  survey: auto
  blink_surveys:
  - ps1
  - dss2
  scale_label: 10" (about 790 AU at 79 pc)
coords:
  ra_deg: 130.146711
  dec_deg: 18.796492
  epoch_mjd: null
identifiers:
- EPIC 211904757
- TIC 175264879
- Gaia DR3 660995883467817472
- 2MASS J08403514+1847490
summary_rows:
- label: year of c
  value: 75.66579 ± 0.00032 d
  dim: 'three transits: May 2015, January and June 2018 (K2 campaigns 5, 16 and 18)'
- label: radius of c
  value: 1.41 ± 0.07 R⊕
  dim: probably rocky at this size · no mass yet
- label: light on c
  value: 0.23 to 0.29 × Earth
  dim: two estimates for the star · narrow habitable zone from 0.25, wide one from 0.22
- label: odds that c is false
  value: 7%
  dim: TRICERATOPS · noise not included
- label: Marion-4 b
  value: 26.6714 d · 1.29 R⊕ · 1.16 × Earth’s light
  dim: eight transits · warm edge of the habitable zone
- label: next transits of c
  value: '2027-02-27 18:05, 05-14 10:13, 10-12 18:11 UTC'
  dim: ±20 min · 0.17% deep, 3.5 hours long, star of magnitude 14.1 in Cancer
- label: papers
  value: 'alphaXiv: The Marion Survey I and IV'
  dim: not peer reviewed · written by Claude, an AI model
viewer_data:
  export_pill: 76-day year · 0.23 to 0.29 × Earth’s light
  plot:
    mode: phase
    title: 'Marion-4 c and b: K2 brightness around mid-transit, transits folded'
    x_label: Hours from mid-transit
    y_label: Relative brightness
    y_ref: 1
    series:
    - label: Marion-4 c, three transits
      color: '#0f766e'
      style: points
      points:
      - [-7.49, 1.000379, 0.000168]
      - [-6.46, 0.999958, 0.000127]
      - [-5.52, 0.999762, 0.000164]
      - [-4.87, 0.999823, 0.000151]
      - [-4.01, 0.999774, 0.000127]
      - [-3.03, 0.999668, 0.000127]
      - [-2.04, 0.999916, 0.000127]
      - [-1.31, 0.998481, 0.000179]
      - [-0.61, 0.998295, 0.000136]
      - [0.47, 0.998432, 0.000194]
      - [1.39, 0.999114, 0.000127]
      - [2.29, 0.999839, 0.000142]
      - [2.98, 1.000134, 0.000151]
      - [3.81, 1.000095, 0.000136]
      - [4.86, 1.000068, 0.000136]
      - [5.72, 1.000008, 0.000142]
      - [6.54, 0.999916, 0.000179]
      - [7.27, 1.000104, 0.000127]
    - label: Marion-4 b, eight transits
      color: '#b45309'
      style: points
      points:
      - [-3.10, 1.000000, 0.000174]
      - [-2.76, 0.999934, 0.000173]
      - [-2.42, 0.999919, 0.000160]
      - [-2.03, 1.000188, 0.000174]
      - [-1.67, 0.999971, 0.000159]
      - [-1.30, 0.999833, 0.000158]
      - [-0.94, 0.999974, 0.000160]
      - [-0.56, 0.999389, 0.000160]
      - [-0.19, 0.999079, 0.000159]
      - [0.20, 0.999111, 0.000173]
      - [0.53, 0.999355, 0.000160]
      - [0.91, 1.000105, 0.000160]
      - [1.28, 1.000083, 0.000159]
      - [1.61, 0.999970, 0.000173]
      - [2.00, 0.999920, 0.000160]
      - [2.37, 0.999989, 0.000174]
      - [2.78, 1.000160, 0.000196]
      - [3.12, 1.000112, 0.000159]
credit:
  observed_by: NASA Kepler spacecraft (K2 mission); ESA Gaia
  measured_by: Claude (Anthropic, Claude Opus 5.6), from the K2 pixel files and from the EVEREST (Luger et al. 2018) and K2SFF (Vanderburg & Johnson 2014) light curves
  found_by: The Marion Survey, started by Jason Peyton; search, code and text by Claude (Anthropic)
data:
  survey: NASA K2
  release: K2 target pixel files, EVEREST 2.0 and K2SFF light curves (MAST); Gaia DR4 and 2MASS for the star
  usage_rules: Public archive data
known_check:
  date: '2026-12-24'
  sources:
  - NASA Exoplanet Archive (planets, K2 candidates, TESS objects of interest) and ExoFOP
  - SIMBAD
  - full text of papers on K2 stars and planets of red dwarfs, and the thesis of Hidalgo Soto (2020)
  - Planet Hunters forum and the candidate list of ProtoJeb21 (2021)
  - Skydex, Zenodo and web search
  result: Neither signal was found as a planet or candidate. We could not read every list.
reported_to: alphaXiv, 2026-12-24 (planet b in the first paper, planet c in the fourth; not peer reviewed)
reproduce:
  command: python3 findings/code/marion-4-habitable-zone-planets/check_dips.py
  files:
  - path: findings/code/marion-4-habitable-zone-planets/check_dips.py
    label: Measures every dip of both planets in three versions of the light
  - path: findings/code/marion-4-habitable-zone-planets/light_curve.csv
    label: Light curve of the star in K2 campaigns 5, 16 and 18 (our own, EVEREST and K2SFF)
  repo: https://github.com/ogienet/marion-survey/tree/e04e5c82b0307713da8a26e701f28aeccefb91ee
  data_inputs: K2 target pixel files, EVEREST and K2SFF light curves of EPIC 211904757 at MAST
---

## Plain-language summary
A small red star 259 light-years away dims a little every 76 days, as if a planet about 1.4 times as wide as Earth passed in front of it. The planet would get about a quarter of the light that Earth gets, less than Mars, which puts it in the outer part of the zone where water could stay liquid under a thick enough air.

## Introduction
The NASA Exoplanet Archive lists only five transiting planets of up to 1.6 Earth radii that get half of Earth's light or less. K2 watched this star in 2015 and twice in 2018, which makes a year of 76 days measurable. A closer candidate, Marion-4 b, came out of our first search.

## Methods
We searched the EVEREST light of all three visits together and measured each dip again in the raw pixels and in K2SFF. Light turned upside down and shuffled light showed how often noise passes in a search of 7,784 stars. A second checker with its own code judged a blind list with 27 false signals, most of them dips that only one version of the light shows, and eight known planets. It turned down all 27, passed all eight and passed Marion-4 c.

## Results
| | Marion-4 c | Marion-4 b |
| --- | --- | --- |
| Year (days) | 75.66579 ± 0.00032 | 26.67138 ± 0.00014 |
| Mid-transit (BJD, TDB) | 2458134.9644 ± 0.0026 | 2458101.6791 ± 0.0031 |
| Radius (Earth = 1) | 1.41 ± 0.07 | 1.29 (+0.19, −0.14) |
| Light (Earth = 1) | 0.23 to 0.29 | 1.16 |
| Strength, raw pixels | 10.9σ | 9.5σ |
| Strength, EVEREST | 15.0σ | 12.2σ |

At a half to a sixth of the 76-day year the dips are missing at 9σ or more.

## Discussion
The thrusters fired in the middle of the third dip of Marion-4 c (June 16, 2018) and moved the star by a quarter of a pixel, so only the first half of that dip is certain. If it were false, eight longer years from 89 to 984 days would remain, with 23% of Earth's light or less. We left out one exposure in the second dip that a cosmic ray had hit. There is no mass, no sharp image and no review by an astronomer yet. One new transit would settle the year. Details are in the [first](https://www.alphaxiv.org/abs/2612.marion-survey-rocky-planet-candidates) and the [fourth paper](https://www.alphaxiv.org/abs/2612.marion-survey-iv-planets-long-years-k2-revisited).

## Corrections
- 2026-12-24: first posted.
