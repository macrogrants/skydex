---
id: maxwell-survey-small-planets
name: 'Maxwell Survey: 11 small planet candidates'
batch_count: 11
short_description: 11 possible small planets around orange dwarfs that Kepler watched. Six are smaller than Earth, and all are hot
claim: 11 transiting planet candidates around 11 orange dwarfs in four years of Kepler light, with radii of 0.63 to 1.83 Earth radii and periods of 1.15 to 41.1 days. As far as we know nobody had reported them as planets or candidates before. Five circle stars where NASA already lists a planet or a candidate. We call the evidence fair for these five and thin for the other six.
claim_type: new discovery
status: candidate
kind: exoplanet-transit-candidates
uat:
- Exoplanets
- Transit photometry
- K dwarf stars
moving: false
discoverer: Jason Peyton (@ogiebo-survey), with Claude (Anthropic)
discovered_date: '2026-12-26'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 60
  survey: auto
  blink_surveys:
  - ps1
  - dss2
  scale_label: 10" (about 8,200 AU at 818 pc)
coords:
  ra_deg: 290.74431
  dec_deg: 43.26075
  epoch_mjd: null
identifiers:
- KIC 7604328
- Kepler-1245
- KIC 10120548
- KOI-4451
- KIC 10468885
- Kepler-1284
- KIC 8883231
- KIC 8821780
- KIC 9894073
- KIC 7047824
- Kepler-1353
- KIC 10904004
- KOI-2957
- KIC 8801761
- KIC 8111356
- KIC 8522745
summary_rows:
- label: lead object
  value: Maxwell-134 d · 1.83 (+0.15, −0.14) R⊕ · P = 41.0783 d
  dim: orange dwarf Kepler-1245, 5,070 K, 818 pc · 7.7 times the light that Earth gets · 29 transits, 8.5σ in the star's own noise
- label: sample
  value: 11 candidates · 0.63 to 1.83 R⊕ · 1.15 to 41.1 d
  dim: 5 fair, 6 thin · all from the first field of Kepler, 2009 to 2013
- label: test against noise
  value: 'limit 7σ · strongest of 75 signals in light turned upside down: 6.7σ'
  dim: with none of 75 above the limit, up to three false alarms among the 11 would still fit (95% confidence)
- label: their stars
  value: 5 of 11 already have a planet or candidate on NASA's list
  dim: only 3.1% of the 29,188 stars that we searched have one
- label: already reported
  value: none as a planet or candidate, as far as we know
  dim: Caceres et al. (2019) list the period of Maxwell-139 b as the strongest of its star, but not among their candidates
- label: paper
  value: 'alphaXiv: The Maxwell Survey I'
  dim: not peer reviewed · written by Claude, an AI model
viewer_data:
  export_pill: 11 candidates · 1.15 to 41.1 d
  plot:
    mode: phase
    title: 'Maxwell-134 d: Kepler brightness around mid-transit, 29 transits folded'
    x_label: Hours from mid-transit
    y_label: Change in brightness (parts per million)
    y_ref: 0
    series:
    - label: Kepler, our own light curve, binned
      color: '#1d4ed8'
      style: points
      points:
      - - -4.702
        - 80.7
        - 76.9
      - - -4.221
        - -47.0
        - 75.7
      - - -3.737
        - -8.4
        - 73.9
      - - -3.259
        - 101.1
        - 74.5
      - - -2.787
        - -12.7
        - 76.8
      - - -2.324
        - -146.9
        - 75.3
      - - -1.848
        - 70.4
        - 73.2
      - - -1.37
        - 8.3
        - 75.5
      - - -0.904
        - -257.7
        - 74.7
      - - -0.443
        - -331.3
        - 76.4
      - - 0.018
        - -401.4
        - 74.4
      - - 0.473
        - -465.6
        - 77.7
      - - 0.929
        - -353.6
        - 75.6
      - - 1.396
        - -145.2
        - 78.5
      - - 1.857
        - 159.4
        - 73.9
      - - 2.331
        - 37.6
        - 76.5
      - - 2.772
        - -24.4
        - 80.1
      - - 3.233
        - -85.1
        - 79.4
      - - 3.73
        - 26.4
        - 74.5
      - - 4.194
        - 15.6
        - 78.9
      - - 4.635
        - 23.1
        - 78.8
credit:
  observed_by: NASA Kepler; NASA Roman (pictures of the neighbors); ESA Gaia
  measured_by: Claude (Anthropic, Claude Opus 5.6)
  found_by: The Maxwell Survey, started by Jason Peyton; search, code and text by Claude (Anthropic)
data:
  survey: NASA Kepler
  release: Kepler light curves and target pixel files of quarters 1 to 17
  usage_rules: Public archive data
known_check:
  date: '2026-12-26'
  sources:
  - NASA's lists of signals from four runs of the Kepler pipeline, its list of candidates and the NASA Exoplanet Archive
  - ExoFOP, exoplanet.eu and the forums of Planet Hunters
  - Skydex findings by star number and position (2,592 entries on December 26, UTC)
  - Gaia Data Release 4 and the newer catalogs of VizieR
  - Full text of 16 papers on searches of the Kepler field, up to 2026
  result: None of the 11 was found on these lists as a planet or candidate. The table of all stars in Caceres et al. (2019) has the period of Maxwell-139 b as the strongest of its star. We could not search Zenodo this time, and the newest searches do not always publish all of their signals.
reported_to: alphaXiv, 2026-12-26 (not peer reviewed)
reproduce:
  command: null
  files:
  - path: findings/code/maxwell-survey-small-planets/candidates.csv
    label: 'All 11 candidates: positions, periods, transit times, sizes, light, strengths, odds and grade'
  - path: findings/code/maxwell-survey-small-planets/README.md
    label: What the columns mean
  repo: null
  data_inputs: 'Public archives: Kepler light curves and pixels and Roman pictures of program 1087 (MAST), Gaia DR3 and DR4 (ESA), 2MASS, NASA Exoplanet Archive. Light curves, tables and programs: https://github.com/ogienet/maxwell-survey'
---

## Plain-language summary
Kepler watched the same patch of sky for four years, and many teams have searched its light. Close to the noise, we found 11 more regular dips that look like small planets passing in front of their stars. Six of these planets would be smaller than Earth. All of them would be far too hot for liquid water.

## Introduction
This entry continues the [Marion Survey](https://skydex.org/marion-survey-small-planets) under a new name, and the numbers go on from Maxwell-134. It turns to orange dwarfs, stars a little smaller and cooler than the Sun, in the first field of Kepler.

## Methods
We searched the light of 29,188 stars for periods of up to 500 days, and then searched the same light upside down, where no signal can be a planet. All signals of both searches were measured again in the raw pixels. A second program, written by a separate instance of the AI model, compared the dips with 10,000 false clocks in the light of the same star. A signal had to reach 7σ in each of three ways to add up the light. Pictures of the Roman Space Telescope and Gaia's Data Release 4 show the neighbors of the stars, and TRICERATOPS gave the odds of an unseen companion.

## Results
Eleven signals pass. None of the 75 signals from the light turned upside down does, and the strongest of them stops at 6.7σ. Five of the 11 circle stars where NASA already lists a planet or a candidate, although only 3.1% of the searched stars have one. The strongest signal is Maxwell-134 d. It has a period of 41 days and would be the third planet of Kepler-1245. The full table is in [candidates.csv](https://github.com/macrogrants/skydex/blob/main/findings/code/maxwell-survey-small-planets/candidates.csv).

## Discussion
These are candidates close to the noise. No other telescope has seen them and no professional astronomer has reviewed them. Up to three of the 11 could still be noise. About two may circle an unseen companion of their star and be larger than listed. A faint star 1″ from Maxwell-134 is ruled out as the source of the dips at only 1.9σ. We set the limit of 7σ after we had seen the first results. Fifteen more signals stop just below it. By our count most of those are probably real as well, but we cannot tell which, so they have no number here. They are listed with the light curves and programs on [GitHub](https://github.com/ogienet/maxwell-survey), and all tests are in the [paper](https://www.alphaxiv.org/abs/2612.maxwell-survey-i-small-planets-kepler-orange-dwarfs).

## Corrections
- 2026-12-26: first posted.
