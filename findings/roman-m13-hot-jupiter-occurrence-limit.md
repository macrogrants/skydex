---
id: roman-m13-hot-jupiter-occurrence-limit
name: M13 hot-Jupiter limit from 34 hours of Roman time series
batch_count: 136685
short_description: No hot Jupiter transits among 136,685 M13 main-sequence stars in 34 h of Roman data; occurrence below 0.07 to 0.11 %
claim: Among 136,685 main-sequence stars of the globular cluster M13 searched in 34 hours of Roman F146 time series on two dates, no transit-shaped signal of a 0.8 to 2 Jupiter-radius companion with a period
  of 1 to 10 days was found other than one ambiguous grazing event. With the measured injection efficiency the fraction of stars with such a companion (periods uniform in log) is below 0.071 percent at
  95 percent confidence if that event is not a planet, and below 0.112 percent if it is counted; untested allowances for grazing orientations and metal-poor stellar radii could raise these to 0.11 and 0.18
  percent. The program 1092 stare and the foreground dwarfs of the LMC field are also null but not constraining (limits of 3.1 and 6.1 percent).
claim_type: null-result
status: candidate
kind: transiting-planet-occurrence-null-result
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-11'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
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
- M13 (NGC 6205), main-sequence stars with F146 of 18.6 to 24.5 within 14 arcmin of the centre
- Roman program 1055
- Roman program 1092 (secondary)
- Roman program 1018 (secondary)
summary_rows:
- label: searched
  value: 163,994 light curves, 136,685 stars
  dim: M13 main sequence; 720 + 728 exposures of 66 s; 17.5 h on 2026-10-02, 16.7 h on 2026-11-04/05
- label: survivors, main sequence
  value: '6: five eclipsing binaries, one ambiguous'
  dim: 'controls: single events 5 real / 1 inverted / 0 scrambled; periodic 1 / 0 / 1'
- label: efficiency
  value: 0.66 to 0.84
  dim: 0.7 to 1.4 Jupiter radii, periods 0.3 to 8 d, given a transit in the series; about 0 below 0.35 Jupiter radii
- label: limit, 1 to 10 d
  value: < 0.071 % (no detection)
  dim: < 0.112 % with the ambiguous event counted; 0.8 to 2 Jupiter radii; 95 percent confidence
- label: limit, 1 to 3 d / 3 to 10 d
  value: < 0.039 % / < 0.28 %
  dim: 0.061 % / 0.44 % with one detection
- label: limit, 0.4 to 1 d
  value: < 0.009 %
  dim: 0.014 % with the ambiguous event counted (its period most likely lies here)
- label: systematic allowance
  value: up to 1.6 times weaker
  dim: grazing orientations not injected (up to 1.37); metal-poor radii (about 1.18); neither tested
- label: secondary samples
  value: not constraining
  dim: M13 field dwarfs < 1.2 %; program 1092 stare < 3.1 %; LMC foreground dwarfs < 6.1 %
viewer_data:
  export_pill: 'No hot Jupiters among 136,685 M13 stars: below 0.07 to 0.11 percent'
  plot:
    mode: scatter
    x_label: Orbital period (days)
    y_label: Fraction of injected transits recovered (transit inside the series)
    x_log: true
    y_ref: 0
    legend_pos: bottom-left
    series:
    - label: 0.35 to 0.5 Jupiter radii
      color: '#94a3b8'
      style: points
      points:
      - - 0.387
        - 0.0394
        - 0.0058
      - - 0.592
        - 0.0177
        - 0.0047
      - - 0.837
        - 0.0181
        - 0.0046
      - - 1.225
        - 0.0325
        - 0.0057
      - - 1.732
        - 0.0475
        - 0.0082
      - - 2.449
        - 0.0702
        - 0.0083
      - - 3.674
        - 0.0954
        - 0.0095
      - - 5.196
        - 0.0884
        - 0.0111
      - - 6.928
        - 0.1248
        - 0.013
      - - 8.944
        - 0.1242
        - 0.0148
    - label: 0.5 to 0.7 Jupiter radii
      color: '#60a5fa'
      style: points
      points:
      - - 0.387
        - 0.5257
        - 0.0153
      - - 0.592
        - 0.4265
        - 0.0178
      - - 0.837
        - 0.3652
        - 0.0174
      - - 1.225
        - 0.4153
        - 0.0171
      - - 1.732
        - 0.4463
        - 0.0192
      - - 2.449
        - 0.5035
        - 0.0171
      - - 3.674
        - 0.5195
        - 0.0164
      - - 5.196
        - 0.5513
        - 0.0198
      - - 6.928
        - 0.5456
        - 0.0203
      - - 8.944
        - 0.5095
        - 0.0244
    - label: 0.7 to 1 Jupiter radii
      color: '#2563eb'
      style: points
      points:
      - - 0.387
        - 0.8231
        - 0.0126
      - - 0.592
        - 0.8031
        - 0.0158
      - - 0.837
        - 0.7324
        - 0.0173
      - - 1.225
        - 0.7404
        - 0.0157
      - - 1.732
        - 0.7242
        - 0.0189
      - - 2.449
        - 0.7167
        - 0.0168
      - - 3.674
        - 0.7223
        - 0.0166
      - - 5.196
        - 0.7271
        - 0.0195
      - - 6.928
        - 0.6849
        - 0.0192
      - - 8.944
        - 0.6684
        - 0.0241
    - label: 1 to 1.4 Jupiter radii
      color: '#f97316'
      style: points
      points:
      - - 0.387
        - 0.8379
        - 0.0153
      - - 0.592
        - 0.8338
        - 0.019
      - - 0.837
        - 0.7809
        - 0.0208
      - - 1.225
        - 0.7404
        - 0.0208
      - - 1.732
        - 0.7406
        - 0.0245
      - - 2.449
        - 0.7398
        - 0.0203
      - - 3.674
        - 0.7198
        - 0.0208
      - - 5.196
        - 0.7021
        - 0.0248
      - - 6.928
        - 0.6637
        - 0.0255
      - - 8.944
        - 0.5688
        - 0.0302
    - label: 1.4 to 2 Jupiter radii
      color: '#dc2626'
      style: points
      points:
      - - 0.387
        - 0.8123
        - 0.0217
      - - 0.592
        - 0.8565
        - 0.0231
      - - 0.837
        - 0.7762
        - 0.0288
      - - 1.225
        - 0.7509
        - 0.0266
      - - 1.732
        - 0.6995
        - 0.0339
      - - 2.449
        - 0.6577
        - 0.0294
      - - 3.674
        - 0.6404
        - 0.0294
      - - 5.196
        - 0.6067
        - 0.0366
      - - 6.928
        - 0.5445
        - 0.036
      - - 8.944
        - 0.4891
        - 0.0427
reproduce:
  command: sh findings/code/roman-m13-hot-jupiter-occurrence-limit/run_all.sh
  files:
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/PREREG_2026-12-11.md
    label: Search definition, cuts and threshold rule written before the survivors were read; dated thresholds, three amendments and a note on later checks
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/efficiency_radius_period.csv
    label: Recovered fraction against companion radius and period, with counts and errors (the plotted points)
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/limit_vs_period.csv
    label: Expected detections per unit occurrence and 95 percent limits by period range
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/shape_dependence.json
    label: Efficiency for box and limb-darkened injections and against impact parameter; share of grazing orientations
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/m13_yield.txt
    label: Star-weighted yields for M13 main sequence and field dwarfs
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/s1092_yield.txt
    label: The same for the program 1092 stare
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/lmc_yield.txt
    label: The same for the LMC foreground dwarfs
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/m13_efficiency.txt
    label: Injection-recovery tables, M13
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/s1092_efficiency.txt
    label: Injection-recovery tables, program 1092
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/lmc_efficiency.txt
    label: Injection-recovery tables, LMC foreground
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/m13_cutflow_se.csv
    label: 'M13 single events: real, inverted and scrambled counts at each cut'
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/m13_cutflow_bls.csv
    label: 'M13 periodic search: the same'
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/m13_controls_se.csv
    label: 'M13 single events: counts against threshold'
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/m13_controls_bls.csv
    label: 'M13 periodic search: counts against threshold'
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/s1092_cutflow_se.csv
    label: 'Program 1092 single events: cut flow'
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/s1092_cutflow_bls.csv
    label: 'Program 1092 periodic: cut flow'
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/s1092_controls_se.csv
    label: 'Program 1092 single events: counts against threshold'
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/s1092_controls_bls.csv
    label: 'Program 1092 periodic: counts against threshold'
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/lmc_cutflow_se.csv
    label: 'LMC foreground single events: cut flow'
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/lmc_cutflow_bls.csv
    label: 'LMC foreground periodic: cut flow'
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/lmc_controls_se.csv
    label: 'LMC foreground single events: counts against threshold'
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/lmc_controls_bls.csv
    label: 'LMC foreground periodic: counts against threshold'
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/m13_survivors_single.csv
    label: M13 single-event survivors with fitted depth, duration, shape and companion radius
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/m13_survivors_periodic.csv
    label: M13 periodic survivors
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/s1092_survivors_single.csv
    label: Program 1092 single-event survivors
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/s1092_survivors_periodic.csv
    label: Program 1092 periodic survivors
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/lmc_survivor.csv
    label: The one LMC foreground survivor
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/m13_select_noext.txt
    label: 'Post-hoc repeat of the M13 selection without the extended flag: control counts and cut flows'
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/m13_known.txt
    label: Recovery of catalogued M13 variables by type
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/s1092_known.txt
    label: Recovery of the published program 1092 candidates
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/lmc_known.txt
    label: Recovery of OGLE eclipsing binaries at predicted times
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/kepler1087_PREREG_2026-12-11.txt
    label: 'Kepler-field recovery test: rules written beforehand'
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/kepler1087_testA_summary.txt
    label: Kepler-field test A
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/kepler1087_testB_summary.txt
    label: Kepler-field test B and its controls
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/systematics_summary.csv
    label: Pointing and common-mode statistics per detector and date
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/LITERATURE.md
    label: Published results used for comparison and where each number was read
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/skydex_match.txt
    label: 'Skydex index: entries for the three programs and matches of every survivor'
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/arxiv_abstracts.txt
    label: The abstracts as returned by the arXiv API, and the title queries
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/run_all.sh
    label: Command sequence
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/run_sets.sh
    label: Runs the search sets with a fixed number of workers
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/make_entry.py
    label: Assembles this entry
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/tlib.py
    label: Detrending, box searches, injection and transit-model library
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/01_build_lc_1092.py
    label: Light curves of the program 1092 stare
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/02_gaia_fields.py
    label: Gaia DR3 boxes
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/03_known_planets.py
    label: Known planets in the footprints
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/04_targets.py
    label: Target populations and stellar radii
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/05_search.py
    label: Search, scrambled control and injections
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/06_select.py
    label: Cuts, control counts, thresholds, survivors
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/07_efficiency.py
    label: Injection efficiency
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/15_yield.py
    label: Star-weighted yield
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/20_limit_products.py
    label: Tables and plot series of this entry
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/09_systematics.py
    label: Per-exposure systematics
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/10_known.py
    label: Blind recovery of known variables
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/11_characterise.py
    label: Trapezoid fits and per-flux depths of survivors
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/12_catalogs.py
    label: Catalogue checks with controls
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/common.py
    label: Bucket and catalogue helpers of the M13 pipeline
  - path: findings/code/roman-m13-hot-jupiter-occurrence-limit/vizier.py
    label: Catalogue query helpers
  repo: null
  data_inputs: 'Roman WFI commissioning programs 1055 (M13: 720 F146 exposures of 2026-10-02 and 728 of 2026-11-04/05), 1092 (104 F184 exposures of 2026-11-12/13) and 1018 (LMC: 864 F146 exposures of 2026-11-17
    and 2026-11-29/30): L4 per-exposure catalogues in the public bucket s3://stpubdata/roman/public/ (anonymous HTTPS, range requests); Gaia DR3 and NASA Exoplanet Archive through their public TAP services'
credit:
  observed_by: 'NASA Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1055 ''CAR-912 Time series of a second crowded field'' (PI Thomas Barclay), 1092 ''CAR-218: Parallels
    to CGI Limited HOWFSC Test'' (PI James Rhoads) and 1018 ''CAR 166: Crowded Field Time Series'' (PI Thomas Barclay); data processed and served by the Roman Science Operations Center at STScI (MAST).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1055 (M13), 1092 and 1018
  release: First public commissioning release; bucket contents as of 2026-12-11
  usage_rules: Public, non-proprietary data served from the STScI public bucket.
known_check:
  date: '2026-12-12'
  sources:
  - 'arXiv listing API, title queries for a transit search of M13 ("M13" or "NGC 6205" with "transit"; "M13" with "planet" and "globular"): no result. A title search only, not a literature review'
  - Abstracts, through the arXiv API, of Gilliland et al. 2000 and Weldrake et al. 2005 (47 Tucanae transit nulls) and of Wright et al. 2012, Zhou et al. 2019, Gan et al. 2023 and Bryant et al. 2023 (field
    hot-Jupiter rates); the papers themselves were not read
  - 'Skydex index (commit 1be0beb0 of 2026-12-12 00:06 UTC, 463 findings): one program-1055 entry (roman-m13-v55-period-correction, a variable-star period); one program-1092 entry (roman-1092-stare-variables,
    whose ten candidates were used here as positive controls); four program-1018 entries (variable stars and one brightening); no transit-search or occurrence-limit entry for these programs. Of the 34 survivors,
    8 positions match rows of roman-1092-stare-variables and none matches anything else'
  - Survivors checked against AAVSO VSX (live API), SIMBAD (CfA mirror), Gaia DR3 variability, NASA Exoplanet Archive planets and TESS objects of interest, each query path confirmed on a known object
  - 'NASA Exoplanet Archive box queries of every footprint for known planets and candidates: one in the M13 field (TOI-4076.01, saturated), none usable as a control'
  - 'NOT CHECKED: Masuda and Winn 2017, Nascimbeni et al. 2012 and Wallace et al. 2020 (queries returned nothing); SIMBAD at CDS (HTTP 404) and VizieR (timeouts) on 2026-12-11; metal-poor isochrones (MIST
    and PARSEC servers did not answer)'
  result: No earlier transit search of M13 was found by title. The null results in 47 Tucanae are the closest published work; this entry adds a limit for a second cluster, on lower-mass stars and shorter
    periods.
reported_to: not yet
---

## Evidence

This is a null result with stated sensitivity. One event from the same search is ambiguous and has its own entry (`roman-j164117-363601-transit-like-eclipses`); the limits below are given with and without it.

**What was searched.** Roman program 1055 stared at the globular cluster M13 in F146 on two dates: 720 exposures of 66 s over 17.5 h on 2026-10-02 and 728 over 16.7 h on 2026-11-04/05, 34.2 h in all, one exposure every 82 s. The planet sample is the cluster main sequence: stars within 14 arcmin of the centre, within 3 robust sigma of the cluster ridge in colour and magnitude, F146 of 18.6 to 24.5, not Gaia proper-motion non-members, with at least 85 percent valid exposures and not flagged extended in the reference catalogue. That is 163,994 light curves of 136,685 different stars (27,309 on both dates). Median stellar radius 0.42 solar radii (0.24 to 0.76 for the central 80 percent).

| F146 (AB) | Light curves | Scatter per exposure | Depth of a 1 Jupiter-radius companion |
|---|---|---|---|
| 18.6 to 20 | 18,695 | 0.73 to 0.74 % | 1.1 to 1.6 % |
| 20 to 21 | 26,345 | 0.76 % | 2.5 % |
| 21 to 22 | 29,317 | 0.88 % | 3.9 % |
| 22 to 23 | 39,194 | 1.42 % | 7.3 % |
| 23 to 24 | 38,359 | 2.46 % | 13.5 % |
| 24 to 24.5 | 11,472 | 4.13 % | 27.5 % |

**Two searches.** A single-event box search (durations 0.5 to 4 h, depth against a local baseline on both sides) and a periodic box search (periods 3 h to the length of the series). Detrending: common mode in magnitude and position cells, position decorrelation, six principal components, per-exposure noise scaling.

**When the rules were fixed** (all 2026-12-11 UTC, in `PREREG_2026-12-11.md`):

| Time | What |
|---|---|
| 21:10 | Search, cuts, threshold rule and target populations written, before any real search output was opened |
| 21:25 | Amendment 1 (one cut redefined), before any real output was read; checked on injections only |
| 22:04, 23:08, 23:42 | Thresholds frozen from the controls alone for the program 1092 stare, M13 and the LMC foreground sample, each before that data set's real dips were shown |
| 23:35 | Amendment 2, post hoc: the "extended" flag turned out to remove 71 percent of the main-sequence light curves of the second date. The registered result is kept; a repeat without the flag is reported separately below |
| 23:52 | Amendment 3, post hoc: an error in how injected periodic signals were evaluated (injected stars counted each other as an instrumental cluster). Fixing it changed the periodic efficiency from 0.05 to 0.77; the lists of real survivors are identical before and after |

**Real against control, M13, every cut applied** (thresholds 7.5 single, 9.5 periodic; the inverted control is the same search for brightenings, the scrambled control the same search with the exposure order shuffled):

| Sample | Real dips | Inverted | Scrambled dips | Scrambled brightenings |
|---|---|---|---|---|
| Main sequence, single events | 5 | 1 | 0 | 1 |
| Main sequence, periodic | 1 | 0 | 1 | 0 |
| Field dwarfs in the same images (9,126 light curves), single events | 4 | 0 | 0 | 0 |
| Field dwarfs, periodic | 0 | 1 | 0 | 0 |

Cut by cut for main-sequence single events: real dips 31, 31, 16, 15, 8, 8, 7, 7, 7, 5; inverted 27, 27, 16, 16, 7, 5, 5, 3, 3, 1.

**What the six main-sequence survivors are.**

| Star (detector, date, catalogue number) | Signal | Reading |
|---|---|---|
| WFI12, first date, 1850 | 8.5 % for 0.9 h, seen again 33.24 d later | ambiguous: grazing M-dwarf binary most likely, companion of at least 1.24 Jupiter radii not excluded (separate entry) |
| WFI02, first date, 87725 | one dip, 20.6 ± 0.5 % for 1.3 h, V-shaped | eclipsing binary candidate; companion at least 1.9 ± 0.3 Jupiter radii, and a V shape means larger |
| WFI11, first date, 1370 | 11 % on one date, 24 % on the other | eclipsing binary, unequal eclipses |
| WFI10, first date, 848 | three dips in one night, alternately 8 and 13 % | eclipsing binary, orbital period about 10.1 h |
| WFI11, first date, 427 | 33 % | known Gaia DR3 eclipsing binary (turn-off star) |
| WFI15, second date, 14108 (periodic) | 35 % every 1.65 or 3.3 h | eclipsing binary |

So one event is compatible with a companion of 0.8 to 2 Jupiter radii, and it is ambiguous. The 21 percent dip sits at the top of that range only as a lower limit and is counted as a binary; if a reader prefers to count it too, the two-detection limit is given below.

**Injection.** 71,642 synthetic transits were injected into the raw fluxes of main-sequence stars and run through detrending, both searches and every cut. Periods uniform in the logarithm from 0.12 to 12 d; depths uniform in the logarithm from 0.1 to 12 percent; half box-shaped at full depth, half limb-darkened discs with impact parameter 0 to 0.9; a mid-transit always inside the series. Fraction recovered, given a transit in the series:

| Companion radius (Jupiter radii) | 0.3 to 0.5 d | 0.5 to 0.7 | 0.7 to 1 | 1 to 1.5 | 1.5 to 2 | 2 to 3 | 3 to 4.5 | 4.5 to 6 | 6 to 8 | 8 to 10 d |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.35 to 0.5 | 0.04 | 0.02 | 0.02 | 0.03 | 0.05 | 0.07 | 0.10 | 0.09 | 0.12 | 0.12 |
| 0.5 to 0.7 | 0.53 | 0.43 | 0.37 | 0.42 | 0.45 | 0.50 | 0.52 | 0.55 | 0.55 | 0.51 |
| 0.7 to 1.0 | 0.82 | 0.80 | 0.73 | 0.74 | 0.72 | 0.72 | 0.72 | 0.73 | 0.68 | 0.67 |
| 1.0 to 1.4 | 0.84 | 0.83 | 0.78 | 0.74 | 0.74 | 0.74 | 0.72 | 0.70 | 0.66 | 0.57 |
| 1.4 to 2.0 | 0.81 | 0.86 | 0.78 | 0.75 | 0.70 | 0.66 | 0.64 | 0.61 | 0.54 | 0.49 |

Each cell holds 137 to 1,143 injections (`efficiency_radius_period.csv`). Below 0.35 Jupiter radii nothing is recovered. The pipeline returns 91 to 95 percent of an injected depth. Box and limb-darkened shapes are recovered at 0.66 and 0.74; within the limb-darkened set the rate does not fall with impact parameter up to 0.9 (0.71 to 0.79).

**Positive controls, and how imperfect they are.**

- The Gaia DR3 eclipsing binary 1328105390891312896 (0.558 d) was returned blind on both dates, and the contact binary V57 by the periodic search at the right period.
- Of the 693 objects in a compilation of M13 variables, 246 have a searched light curve. Catalogued eclipsing binaries are flagged in only 7 to 11 percent of their light curves (4 to 7 of 55 to 64 per catalogue label), because most have no eclipse inside a 17-hour window or are saturated; among those with periods of 0.5 to 1 d, 6 of 20 light curves are flagged.
- No known transiting planet could be used. The only planet candidate in the field, TOI-4076.01, is saturated.
- In the Kepler field (Roman program 1087) a recovery test of known eclipses and transits was registered and did not pass its own control: nearly all Kepler stars saturate in 28 s, the stacked ratio of measured to predicted dimming is 0.87 ± 0.04 for 8 star-events, but the same analysis with shifted ephemerides also gives about 1. No known planet transit could be tested there (`kepler1087_testB_summary.txt`).
- In the program 1092 stare all 7 detached eclipsing-binary candidates of the Skydex entry `roman-1092-stare-variables` reach the single-event threshold and 5 pass every cut; 1 of its 3 contact binaries passes the periodic threshold.
- In the LMC field 47 percent of 1,062 eclipses predicted from OGLE ephemerides are found at the predicted time (51 percent on the 21-hour date, 16 percent on the 7-hour date).

## Measured

**Expected detections and limits, M13 main sequence, companions of 0.8 to 2 Jupiter radii.** Each injection is weighted by the chance that a transit falls in the series and by the geometric transit probability, and the injections are weighted so that every magnitude bin and date carries its number of light curves. Y is the number of detections expected if every star had one such companion. The 95 percent upper limit on the fraction of stars with one is 3.00 / Y for no detection, 4.74 / Y for one, 6.30 / Y for two.

| Period range (uniform in log period inside it) | Recovered given a transit | Transit in the series | Geometric probability | Y | Limit, no detection | Limit, one detection |
|---|---|---|---|---|---|---|
| 1 to 10 d | 0.70 | 0.28 | 0.10 | 4,230 ± 84 | 0.071 % | 0.112 % |
| 1 to 3 d | 0.74 | 0.44 | 0.14 | 7,774 ± 135 | 0.039 % | 0.061 % |
| 3 to 10 d | 0.67 | 0.14 | 0.067 | 1,078 ± 19 | 0.28 % | 0.44 % |
| 0.4 to 1 d | 0.81 | 0.95 | 0.28 | 34,018 ± 432 | 0.009 % | 0.014 % |
| 1 to 1.5 d | 0.75 | 0.60 | 0.18 | 12,421 | 0.024 % | 0.038 % |
| 1.5 to 2 d | 0.73 | 0.42 | 0.14 | 6,752 | 0.044 % | 0.070 % |
| 2 to 3 d | 0.73 | 0.30 | 0.11 | 3,748 | 0.080 % | 0.127 % |
| 3 to 4.5 d | 0.71 | 0.20 | 0.086 | 1,898 | 0.16 % | 0.25 % |
| 4.5 to 6 d | 0.69 | 0.14 | 0.068 | 1,059 | 0.28 % | 0.45 % |
| 6 to 8 d | 0.64 | 0.10 | 0.055 | 562 | 0.53 % | 0.84 % |
| 8 to 10 d | 0.59 | 0.081 | 0.048 | 350 | 0.86 % | 1.35 % |

Which value applies: if the ambiguous event is a binary, the no-detection column. If it is counted as a companion in this radius range, the one-detection column applies in the period range that contains its period. That period is not known (33.2388 d / N); for a circular orbit it is most likely 0.40 to 1.07 d. So in the 0.4 to 1 d row the one-detection value, 0.014 percent, is the one to use when the event is counted. In the 1 to 10 d rows the no-detection value, 0.071 percent, is the natural reading and 0.112 percent the conservative one. If the 21 percent dip is counted as well, the 1 to 10 d limit is 0.149 percent.

For 0.5 to 0.8 Jupiter radii at 1 to 10 d, Y is 2,311 ± 56: limits 0.13 and 0.21 percent.

**Secondary samples, not constraining.**

| Sample | Light curves | Real dips against inverted, scrambled dips, scrambled brightenings | Survivors | Y (0.8 to 2 Jupiter radii, 1 to 10 d) | Limit, no detection |
|---|---|---|---|---|---|
| Field dwarfs in the M13 images | 9,126 | single 4 / 0, 0, 0; periodic 0 / 1, 0, 0 | 4 dips of 3 to 41 %, eclipsing binaries or blends | 245 ± 12 | 1.2 % |
| Program 1092 stare (F184, 104 exposures of 307 s over 15.6 h on 2026-11-12/13, dense only in the last 8 h) | 35,751 | single 8 / 1, 0, 0; periodic 10 / 1, 1, 0 | 15 different stars, all V-shaped eclipses of 8 to 38 %; companions of 1.9 to 4.7 Jupiter radii where the star has a radius | 98 ± 9 | 3.1 % |
| Foreground dwarfs in the LMC field (program 1018, F146, 6.9 h on 2026-11-17 and 21.2 h on 2026-11-29/30) | 1,913 | single 1 / 0, 0, 0; periodic 0 / 0, 0, 0 | one 3 % dip present in aperture fluxes and absent in PSF flux, not repeated on the 21-hour date: read as an artefact | 49 ± 3 | 6.1 % |

Only 54 percent of the 1092 light curves have a stellar radius (the rest are too faint for Gaia), and its efficiency for single transits is at most 0.7 inside the dense 8 hours and near zero outside them. LMC members themselves were not searched: a Jupiter-size companion gives a single-transit signal-to-noise of 3.7 at best.

## Inferred

**What "per unit occurrence" assumes.**

- Every companion is on a circular orbit with a random orientation; the transit probability is (stellar radius + companion radius) / orbital distance, with the distance from the period and the star's density.
- Periods are spread uniformly in the logarithm inside each range. Field hot Jupiters are not: they are concentrated near 3 to 5 d, where this search is four to seven times less sensitive than at 1 to 3 d. The per-bin rows above let a reader apply another distribution.
- Radii between 0.8 and 2 Jupiter radii are spread as injected, uniformly in the logarithm of depth.
- A star observed on both dates counts twice, because each date is a separate chance to catch a transit. The limits are per star.
- Orientations with impact parameter above 0.9 were never injected, yet they are 27 percent of the transiting orientations counted in the geometric probability for these radius ratios. If none of them were detectable, every limit would be 1.37 times weaker (0.097 and 0.153 percent for 1 to 10 d). Some are detectable, since a Jupiter-size companion covers 7 percent of a typical star here; the true factor lies between 1 and 1.37 and was not measured.
- Injections multiply the star's measured flux. For a star blended with a neighbour the real transit would be shallower than the injected one, so the efficiency is optimistic in the crowded core. Not quantified.

**Stellar radii: which way the bias goes.** Radii come from the absolute K magnitude through the Mann et al. (2015) relation, calibrated near solar metallicity, with 15 percent adopted uncertainty. M13 is metal-poor, and metal-poor dwarfs of a given K magnitude are smaller; my expectation, from memory and not checked against isochrones (the model servers did not answer), is about 14 percent smaller at the median star. If so:

- every radius quoted here is too large by that factor: the range called 0.8 to 2 Jupiter radii is really about 0.7 to 1.7, and the candidate's lower limit of 1.24 becomes about 1.07;
- the stars are denser, orbits are wider in units of the stellar radius by about 18 percent, and the geometric transit probability is lower by about 15 percent, so the limits are weaker by about 18 percent (0.084 and 0.132 percent for 1 to 10 d);
- transits last about 15 percent less, which lowers the signal-to-noise slightly; efficiency for true 0.8 to 2 Jupiter-radius companions is on its plateau and changes little.

Taking the grazing and metallicity allowances together at their worst, the 1 to 10 d limits are 0.11 percent (no detection) and 0.18 percent (one).

**Comparison with published work** (numbers read from the abstracts on the arXiv API; see `LITERATURE.md` for what was and was not read):

| | Stars | Time base | Expected at the field rate | Found |
|---|---|---|---|---|
| Gilliland et al. 2000, 47 Tucanae core, Hubble | about 34,000 | 8.3 d | about 17 | 0 |
| Weldrake et al. 2005, 47 Tucanae outer field, ground | 21,920 | 30.4 nights | 7 | 0 |
| This work, M13, Roman | 136,685 | 34 h on two dates | see below | 0, or 1 ambiguous |

Expected detections here for published field rates, Y × rate, first with periods uniform in the logarithm over 1 to 10 d (Y = 4,230) and then with all companions at 3 to 10 d (Y = 1,078):

| Field rate (as stated in the abstract) | Uniform in log period, 1 to 10 d | All at 3 to 10 d |
|---|---|---|
| Bryant et al. 2023, stars of 0.26 to 0.42 solar masses: 0.108 ± 0.083 % | 4.6 | 1.2 |
| Bryant et al. 2023, all low-mass stars: 0.194 ± 0.072 % | 8.2 | 2.1 |
| Gan et al. 2023, early M dwarfs: 0.27 ± 0.09 % | 11 | 2.9 |
| Zhou et al. 2019, A, F, G stars: 0.41 ± 0.10 % | 17 | 4.4 |
| Wright et al. 2012, F, G, K dwarfs: 1.2 ± 0.38 % | 51 | 13 |

Those surveys define radius and period ranges differently from this one and sample other stellar masses, so the rows are indicative. Read plainly: if hot Jupiters around M13 dwarfs had the short-period-heavy distribution assumed in the first column, the rates measured for field M dwarfs would have produced 5 to 11 detections and are excluded; with the companions at 3 to 10 d, where field hot Jupiters actually lie, 1 to 3 would be expected and finding none or one is not a significant deficit. This search therefore does not by itself show that M13 has fewer hot Jupiters than field M dwarfs. It does rule out a population of very short-period giant companions (0.4 to 1 d) above 0.9 stars in 10,000, or 1.4 in 10,000 with the ambiguous event counted.

## Confidence

The count of survivors and the control counts are measured. The efficiency is measured on injections through the full pipeline, with one error found and corrected after unblinding (Amendment 3). The limits are computed, but they rest on four assumptions that were not tested with data: stellar radii from a solar-metallicity relation, a circular-orbit transit probability that includes grazing orientations, a log-uniform period distribution, and injections that ignore blending. The first two can weaken the limits by up to a factor 1.6 together. The classification of five survivors as eclipsing binaries is a judgment from depth, shape and repeat depth, not from spectroscopy.

## Left out

- **The second date is thinly represented.** 37,893 of 132,124 otherwise valid main-sequence light curves of the staring date pass the "extended" flag. In the post-hoc repeat without that flag (282,686 light curves) the controls are worse: 8 real single dips on the main sequence against 4 inverted, 1 scrambled dip and 2 scrambled brightenings; 12 real periodic signals against 1 inverted and 4 scrambled dips. Its extra survivors are the second event of the ambiguous star, two eclipses of 23 and 32 percent, and eleven 12-minute periodic signals whose depth differs several-fold between flux measures (artefacts of blended stars). No limit is quoted from the repeat (`m13_select_noext.txt`).
- **Giants, subgiants and horizontal-branch stars** (F146 brighter than 18.6): a Jupiter-size companion dims them by less than 0.5 percent.
- **Periods below 0.3 d** are searched but the efficiency for periodic signals there is uneven; no limit is quoted.
- **Periods above 10 d:** the chance of a transit in a 17-hour series is below 7 percent.
- **Roman program 1096** has many exposures and was not searched.
- **Non-target stars** (stars off the ridge, without colours, or in blends) gave 2 real single dips against 4 inverted events; they are not part of any limit.
- **Catalogue services that failed on 2026-12-11:** SIMBAD at CDS (HTTP 404) and VizieR (timeouts); the CfA SIMBAD mirror and the AAVSO VSX interface were used for the survivors. The MIST and PARSEC isochrone servers did not answer.

## Open questions

- Radii from metal-poor isochrones would turn the two allowances above into corrections.
- Injecting grazing transits (impact parameter 0.9 to 1 + k) would measure the factor now only bounded between 1 and 1.37.
- A third Roman visit to M13 of similar length would raise the sensitivity at 3 to 10 d by half and would fix or refute the period of the ambiguous event.
- Were the 2017 reassessment of the 47 Tucanae null and later cluster searches to be read (they were not retrieved), how does this limit compare on equal definitions?

## Reproduce

Code and tables are in `findings/code/roman-m13-hot-jupiter-occurrence-limit/`; `run_all.sh` lists the steps in order (steps 1 to 5 are the search, controls, injections and efficiency; `15_yield.py` and `20_limit_products.py` make the limit tables and the plotted series). Inputs: Roman WFI L4 per-exposure catalogues of programs 1055, 1092 and 1018 from the public bucket (`stpubdata/roman/public/`), read with range requests; the M13 and LMC light-curve matrices were built by the project's M13 and LMC pipelines from the same catalogues and are not attached (too large). The steps were run one by one on 2026-12-11 and 12; the sequence has not been re-executed end to end from a clean copy.

## Corrections

None.
