---
id: hst-f814w-faders-infrared-219
name: Hubble red-light declines
short_description: Hubble caught the light returning at 35 of 110 places it could check after a large decline. Eight faded again.
claim: Of 219 infrared-flagged optical declines, 110 had usable Hubble F814W visits at least 120 days after a first low. At 35 all three flux estimates recovered above half the bright reference. Eight declined again.
claim_type: candidate catalog
kind: variable-star-catalog
uat:
- Variable stars
- Time domain astronomy
- Infrared astronomy
moving: false
discoverer: Will DePue (@0hq)
discovered_date: '2026-12-24'
status: candidate
viewer: figure
images:
  figure: findings/assets/hst-f814w-faders-infrared-219/again.webp
  figure_caption: The eight positions with another low after a return. Each row uses one brightness scale. These are different from the original eight sites selected on timing.
batch_count: 219
summary_rows:
- label: Selected sites
  value: '219'
- label: Testable after first low
  value: '110'
- label: Above half again
  value: 35 of 110
- label: Above original level
  value: 15 of 35
- label: Another low
  value: 8 with later coverage
reproduce:
  command: python3 findings/code/hst-f814w-faders-infrared-219/check.py && python3 findings/code/hst-f814w-faders-infrared-219/recovery.py && python3 findings/code/hst-f814w-faders-infrared-219/forecasts.py && python3 findings/code/hst-f814w-faders-infrared-219/comparisons.py && python3 findings/code/hst-f814w-faders-infrared-219/webb.py
  files:
  - path: findings/code/hst-f814w-faders-infrared-219/guide.md
    label: All eight investigations, conclusions and measurements
  - path: findings/code/hst-f814w-faders-infrared-219/webb.md
    label: What repeated Webb images show at 23 positions
  - path: findings/code/hst-f814w-faders-infrared-219/webb.py
    label: Check all 46 Webb comparisons with Python 3
  - path: findings/code/hst-f814w-faders-infrared-219/webb-visits.csv
    label: 378 Webb measurements, product IDs and registration checks
  - path: findings/code/hst-f814w-faders-infrared-219/webb-ratios.csv
    label: 46 pairs of profile and aperture ratios in repeated filters
  - path: findings/code/hst-f814w-faders-infrared-219/cadence.md
    label: Sampling, false positives and infrared model predictions
  - path: findings/code/hst-f814w-faders-infrared-219/cadence.py
    label: Refit Spitzer waves and cooling histories with NumPy
  - path: findings/code/hst-f814w-faders-infrared-219/spitzer-days.csv
    label: 3,176 paired measurements in two Spitzer channels
  - path: findings/code/hst-f814w-faders-infrared-219/spitzer-response.csv
    label: IRAC responses for 1,001 blackbody temperatures
  - path: findings/code/hst-f814w-faders-infrared-219/optical.md
    label: Three optical histories and two simple prediction tests
  - path: findings/code/hst-f814w-faders-infrared-219/optical.py
    label: Refit Hubble forecasts with NumPy and SciPy
  - path: findings/code/hst-f814w-faders-infrared-219/optical-errors.csv
    label: Hubble measurement uncertainties and flux ratios for 1,058 visits
  - path: findings/code/hst-f814w-faders-infrared-219/recovery.md
    label: Return criteria, nine cases outside M31 and ZTF sources
  - path: findings/code/hst-f814w-faders-infrared-219/forecasts.md
    label: Model assumptions, baselines and the two time origins
  - path: findings/code/hst-f814w-faders-infrared-219/comparisons.md
    label: Three cases outside the 219 and what their light curves can tell us
  - path: findings/code/hst-f814w-faders-infrared-219/recovery.py
    label: Recount Hubble returns and optionally refit ZTF
  - path: findings/code/hst-f814w-faders-infrared-219/recovery-census.csv
    label: All 219 positions and first-low outcomes
  - path: findings/code/hst-f814w-faders-infrared-219/recovery-visits.csv
    label: Hubble timing and fluxes for 1,058 visits
  - path: findings/code/hst-f814w-faders-infrared-219/recovery-tests.csv
    label: Seasonal ZTF scores for targets and offset controls
  - path: findings/code/hst-f814w-faders-infrared-219/recovery-periods.csv
    label: Checks at candidate periods from earlier observations
  - path: findings/code/hst-f814w-faders-infrared-219/recovery-dense.csv
    label: Monthly ZTF measurements at 26 returns and controls
  - path: findings/code/hst-f814w-faders-infrared-219/recovery-wide.csv
    label: Monthly ZTF measurements at all 110 M31 sites and controls
  - path: findings/code/hst-f814w-faders-infrared-219/recovery-images.csv
    label: ZTF archive exposure identifiers and image selection
  - path: findings/code/hst-f814w-faders-infrared-219/forecasts.py
    label: Reproduce the forecast comparisons from site scores
  - path: findings/code/hst-f814w-faders-infrared-219/forecasts.csv
    label: Optical and infrared forecast errors for 219 positions
  - path: findings/code/hst-f814w-faders-infrared-219/comparisons.py
    label: Refit the NGC 6946, NGC 4395 and M74 comparisons with Python 3
  - path: findings/code/hst-f814w-faders-infrared-219/colors4395.csv
    label: NGC 4395 blackbody flux density ratios to F555W by temperature
  - path: findings/code/hst-f814w-faders-infrared-219/tracks74.csv
    label: M74 single-event templates by omitted interval
  - path: findings/code/hst-f814w-faders-infrared-219/report.md
    label: Full illustrated analysis, caveats and observing tests
  - path: findings/code/hst-f814w-faders-infrared-219/check.py
    label: Replay key numbers from the tables with Python 3
  - path: findings/code/hst-f814w-faders-infrared-219/infrared-ranks.csv
    label: 1,344 optical and infrared timing comparisons
  - path: findings/code/hst-f814w-faders-infrared-219/survey-sites.csv
    label: 219 selected positions, reference fluxes and screening flags
  - path: findings/code/hst-f814w-faders-infrared-219/returns.md
    label: When stars return · illustrated review of all seven investigations
  - path: findings/code/hst-f814w-faders-infrared-219/m74-screen.csv
    label: All 3,824 M74 positions and optical classifications
  - path: findings/code/hst-f814w-faders-infrared-219/m74-bands.csv
    label: M74 positions and photometry from eight Webb bands
  - path: findings/code/hst-f814w-faders-infrared-219/color-groups.csv
    label: Longer wavelength comparisons by color and sampling
  - path: findings/code/hst-f814w-faders-infrared-219/m74-visits.csv
    label: M74 red light at individual Hubble visits
  - path: findings/code/hst-f814w-faders-infrared-219/optical-centers.csv
    label: M74 18966 · Hubble image registration and peak fits
  - path: findings/code/hst-f814w-faders-infrared-219/infrared-centers.csv
    label: M74 18966 · Webb flux and position changes
  - path: findings/code/hst-f814w-faders-infrared-219/choice.csv
    label: NGC 4258 · position and comparison selection before local optical measurements
  - path: findings/code/hst-f814w-faders-infrared-219/red-light.csv
    label: NGC 4258 · 19 optical visits and two local alignments
  - path: findings/code/hst-f814w-faders-infrared-219/red-detector.csv
    label: NGC 4258 · individual Hubble optical exposures
  - path: findings/code/hst-f814w-faders-infrared-219/infrared-light.csv
    label: NGC 4258 · Hubble infrared aperture measurements
  - path: findings/code/hst-f814w-faders-infrared-219/infrared-model.csv
    label: NGC 4258 · individual detector fits with neighbors
  - path: findings/code/hst-f814w-faders-infrared-219/webb-test.csv
    label: NGC 4258 · cross checks on the individual Webb exposures
  - path: findings/code/hst-f814w-faders-infrared-219/m33-webb.csv
    label: M33 · changes in Webb images with several aperture sizes
  - path: findings/code/hst-f814w-faders-infrared-219/m33-ground.csv
    label: M33 · ground photometry around the early Hubble visit
  - path: findings/code/hst-f814w-faders-infrared-219/context.csv
    label: Individual exposure contributions to combined low images
  - path: findings/code/hst-f814w-faders-infrared-219/red-return.csv
    label: HSC 87135081 · ground image comparisons
  - path: findings/code/hst-f814w-faders-infrared-219/scores.csv
    label: NGC 300 · forecast accuracy and controls
  - path: findings/code/hst-f814w-faders-infrared-219/forecast.csv
    label: NGC 300 · forecast directions for 221 sites in 2027
  - path: findings/code/hst-f814w-faders-infrared-219/observations.csv
    label: Archive exposure identifiers for the M74 and NGC 4258 position tests
  data_inputs: See observations.csv for Webb and Hubble exposure IDs at two comparison sites. MAST HST ACS/WFC and WFC3/UVIS F814W. Search by survey-sites.csv sky position and reference dates, then inspect individual detector images. Spitzer IRAC 3.6 and 4.5 µm from IRSA. Case studies also use public optical and JWST imaging. See recovery-visits.csv for 1,058 Hubble visits and recovery-images.csv for ZTF image keys.
credit:
  observed_by: HST, Spitzer, JWST, DECam, ZTF and Pan-STARRS teams
  measured_by: Will DePue with OpenAI Codex, using public archival data
  found_by: Will DePue with OpenAI Codex (present analysis). Prior identifications credited below.
data:
  survey: HST, Spitzer, JWST, DECam, ZTF and Pan-STARRS teams
  release: Public archive products through 25 December 2026
  usage_rules: Derived measurements and figures with archive attribution. The original data remain subject to their respective archive terms.
known_check:
  date: '2026-12-25'
  sources:
  - Hubble Source Catalog
  - SPIRITS long-period variables
  - SIMBAD for IC 10
  - Skydex
  - POINT-AGAPE
  - Goldman et al. (2022)
  - Konchady et al. (2024)
  result: Includes previously reported variables and HSC 44261340. This is a selected list for follow-up. No claim that these are all new stars, members of their projected galaxies or permanent disappearances.
reported_to: not yet
---

## Plain-language summary

Of 219 places where the red light faded and the infrared light also changed, Hubble looked again late enough to test 110. At **35, the red light came back above half its old level**. Fifteen even exceeded the original brightness. Eight went faint again.

[In Andromeda](https://skydex.org/m31-hsc-31470216-pulsation), a star looked faint twice almost ten years apart. In between, Hubble saw its red light rise nearly tenfold. Older images even predicted which months it would look bright years later. A pulsating red giant is the leading explanation.

[What still looks strange?](https://github.com/macrogrants/skydex/blob/main/findings/code/m31-hsc-31470216-pulsation/report.md) The [Sculptor source](https://skydex.org/ngc-253-hsc-73317313-fade) lost an unusual amount of infrared light. A surviving star behind a patch of dust could explain it. We have no confirmed stellar collapse.

[Read the full story, starting in NGC 253](https://github.com/macrogrants/skydex/blob/main/findings/code/hst-f814w-faders-infrared-219/guide.md) · [Find a position in the census](https://github.com/macrogrants/skydex/blob/main/findings/code/hst-f814w-faders-infrared-219/recovery-census.csv)

## Introduction

[Craig Vander Galien’s finding in NGC 3621](https://skydex.org/ngc-3621-hsc-44261340-fade) prompted a wider search. How often does a star that seems to disappear come back?

## Methods

We measured 10.13 million Hubble peaks in one time direction and 9.98 million in reverse. These overlap. Of 11,169 positions checked in detail, 3,063 showed a large decline with the bright visit first. Spitzer flagged 219 in the infrared. At 215 the faint state held up in individual optical exposures. Four were inconclusive.

We went back through 1,058 visits. Starting at the first usable low after the bright reference, we required three brightness estimates to agree on a drop below half, then a return above half at least 120 days later.

## Results

Of the 215, **105 lacked an eligible later visit**. At 75 the light failed the return test on the dates checked. Of the 35 returns, 26 were in Andromeda. Six of those 26 showed cycles that predicted withheld observing seasons better than a constant and a yearly wave. Three of 312 nearby control positions also passed. Stricter treatment of annual sampling reduced the six to three.

Only eight returns had another qualifying visit. All eight faded again. Our selection can favor that pattern. A separate original test picked eight well-ordered declines. Those are different positions.

[All 219 outcomes](https://github.com/macrogrants/skydex/blob/main/findings/code/hst-f814w-faders-infrared-219/recovery-census.csv) · [Dates, controls and nine returns outside Andromeda](https://github.com/macrogrants/skydex/blob/main/findings/code/hst-f814w-faders-infrared-219/recovery.md) · [Predictions from competing models](https://github.com/macrogrants/skydex/blob/main/findings/code/hst-f814w-faders-infrared-219/forecasts.md)

### Could we predict which stars would brighten again?

Using the originally selected faint dates gave us 45 positions where we could test a prediction in red light. [Three models of a single fading event](https://github.com/macrogrants/skydex/blob/main/findings/code/hst-f814w-faders-infrared-219/optical.md) all made larger errors on average than simply guessing half the original brightness. We added that simple comparison after seeing the errors.

We also tested [3,176 pairs of Spitzer measurements](https://github.com/macrogrants/skydex/blob/main/findings/code/hst-f814w-faders-infrared-219/cadence.md). At 29 of 69 positions with enough dates, a repeating wave predicted later light better than either a constant or a straight line in both infrared bands. When we restricted the test to observations after the selected faint date, six of 21 passed that comparison.

[Webb observed 23 positions](https://github.com/macrogrants/skydex/blob/main/findings/code/hst-f814w-faders-infrared-219/webb.md) in the same filter at least 150 days apart after the selected faint date. In NGC 300, two positions that faded in the same Hubble images changed in opposite directions in Webb’s 1.5 micron images. One grew about 2.7 times as bright. The other lost more than four fifths of its light.

## Discussion

Two images can catch different lows in a cycle. Nearby stars can supply the infrared light. Even combining exposures can make a bright star look faint, as happened in five extreme M33 cases. The 75 without observed returns could include ordinary variables. This search cannot measure the rate of stellar death.

[Earlier illustrated review of seven investigations](https://github.com/macrogrants/skydex/blob/main/findings/code/hst-f814w-faders-infrared-219/returns.md) · [Original survey](https://github.com/macrogrants/skydex/blob/main/findings/code/hst-f814w-faders-infrared-219/report.md) · [NGC 300 predictions for 2027](https://github.com/macrogrants/skydex/blob/main/findings/code/hst-f814w-faders-infrared-219/forecast.csv)

[NGC 3621 recovery test](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-recovery-and-infrared-astrometry) · [NGC 4395 nova candidate](https://skydex.org/ngc-4395-hsc-23257348-nova) · [M83 and SPIRITS 14akj](https://skydex.org/m83-spirits-14akj-optical) · [NGC 6946](https://skydex.org/ngc-6946-hsc-21042694-fade) · [M74](https://skydex.org/m74-1293-infrared-pair) · [Comparing three light curves](https://github.com/macrogrants/skydex/blob/main/findings/code/hst-f814w-faders-infrared-219/comparisons.md)

## Corrections

2026-12-25 · Added the first-low census, held-out predictions, control tests and individual cases. The earlier counts used the originally selected faint dates or different timing rules.

2026-12-25 · Added the illustrated guide to all eight investigations, the Spitzer and Webb measurements, and code to repeat the optical and infrared fits. The 219 outcomes are unchanged.
