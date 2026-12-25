---
id: m74-1293-infrared-pair
name: M74 · Two fading infrared sources
short_description: Webb separated two fading points of light where an older telescope saw one.
claim: Two candidate variables dominate the losses at 2.00 and 4.44 µm between Webb visits in 2022 and 2023. The difference peaks are 0.128″ apart. A later mid-infrared rise favors the redder position.
claim_type: link
kind: variable-star-candidate
uat:
- Variable stars
- Infrared astronomy
- Light curves
moving: false
discoverer: Will DePue (@0hq)
discovered_date: '2026-12-25'
status: candidate
viewer: figure
images:
  figure: findings/assets/m74-1293-infrared-pair/webb.webp
  figure_caption: Read the last column first. The strongest loss shifts from B to A with wavelength. Spitzer measured their combined light.
  survey: auto
  fov_arcsec: 28
coords:
  ra_deg: 24.1864
  dec_deg: 15.758013
summary_rows:
- label: Fading interval
  value: Jul 29, 2022 to Jan 22, 2023
- label: Peak separation
  value: 0.128 arcseconds
- label: 5.6 µm rise
  value: 5.03 to 11.91 µJy in 2023–25
- label: Possible cycle
  value: About four years, unresolved
reproduce:
  command: python3 findings/code/m74-1293-infrared-pair/check.py
  files:
  - path: findings/code/m74-1293-infrared-pair/report.md
    label: Illustrated investigation, methods and archive guide
  - path: findings/code/m74-1293-infrared-pair/check.py
    label: Recalculate the key results with Python 3
  - path: findings/code/m74-1293-infrared-pair/webb.csv
    label: Positions of the light lost between July 2022 and January 2023
  - path: findings/code/m74-1293-infrared-pair/return.csv
    label: Webb mid infrared measurements by exposure
  - path: findings/code/m74-1293-infrared-pair/spitzer.csv
    label: Unresolved Spitzer light at 4.5 microns
  - path: findings/code/m74-1293-infrared-pair/holdouts.csv
    label: Prediction errors with one observing interval hidden
  - path: findings/code/m74-1293-infrared-pair/periods.csv
    label: Alternative periods in five search ranges
  - path: findings/code/m74-1293-infrared-pair/subsets.csv
    label: Period fits with different reductions and years omitted
  - path: findings/code/m74-1293-infrared-pair/forecasts.csv
    label: Prediction errors with the final observing years hidden
  - path: findings/code/m74-1293-infrared-pair/wise.csv
    label: WISE visit measurements in two bands
  - path: findings/code/m74-1293-infrared-pair/omissions.csv
    label: Sensitivity of the WISE fit to individual visits
  - path: findings/code/m74-1293-infrared-pair/locations.csv
    label: Free daily brightness fits with one time interval omitted, higher scores fit better
  - path: findings/code/m74-1293-infrared-pair/alignments.csv
    label: Spitzer residual sums at six positions for alternative field alignments, lower scores fit better
  - path: findings/code/m74-1293-infrared-pair/profiles.csv
    label: Six positions fitted together using local Webb star profiles
  - path: findings/code/m74-1293-infrared-pair/spitzer_models.csv
    label: Fits to individual 4.5 micron images with nearby sources allowed to change
  - path: findings/code/m74-1293-infrared-pair/third.csv
    label: The third 3.35 micron visit and 216 fits to the same three images
  - path: findings/code/m74-1293-infrared-pair/early_miri.csv
    label: Individual early Webb mid-infrared measurements
  - path: findings/code/m74-1293-infrared-pair/spectrum.csv
    label: Predicted minimum 10 micron light for one or several temperatures
  data_inputs: MAST JWST NIRCam 1783 observations 004 and 904, 2107 observation 040. MIRI programs 1783, 2107, 2666 and 8564. Spitzer IRAC 4.5 µm on the dates in spitzer.csv. IRSA WISE and NEOWISE W1 and W2, 2010–24.
credit:
  observed_by: Webb, Hubble, Spitzer, WISE and NEOWISE observing and archive teams
  measured_by: Will DePue with OpenAI Codex, using public archival data
  found_by: Will DePue with OpenAI Codex (present analysis)
data:
  survey: Webb, Hubble, Spitzer, WISE and NEOWISE observing and archive teams
  release: Public archival products accessed by December 25, 2026
  usage_rules: Derived measurements and figures with archive attribution. Original data are subject to their respective archive terms.
known_check:
  date: '2026-12-25'
  sources:
  - Hubble Source Catalog
  - SIMBAD
  - NED
  - Gaia DR3
  - AAVSO VSX
  - ALeRCE/ZTF
  - Skydex
  result: 1293 is a search index. The nearest Hubble Source Catalog position, HSC 86524320, is 0.33″ from A at a different peak. NED and SIMBAD return objects at least 3″ away. No Gaia DR3 source within 15″ or VSX variable within 20″ was returned. ZTF25abwymky lies 14.5″ away. We claim the measured variability and separation only. SIMBAD checked independently through the IDIA mirror.
reported_to: not yet
---

## Plain-language summary

To the Spitzer telescope, this patch of the spiral galaxy M74 looked like one changing point of light. Webb shows that two places inside that blur got dimmer between the same two visits. Which one you notice depends on the color of light you look at.

## Introduction

We found this patch while looking for sources that brightened again in later Webb pictures. It lies 17.4 arcseconds northeast of our earlier M74 target, HSC 50340583. The number 1293 labels a row in our search, and the letters A and B mark the two positions in the figure.

## Methods

We aligned the July 2022 and January 2023 Webb images using the surrounding field. We then subtracted the later pictures from the earlier ones. The bright spots in the rightmost column show where light went missing. We repeated the comparison nine ways and also fitted six nearby sources together in the original images.

## Results

At a wavelength of 2 microns, most of the lost light came from B. At 4.44 microns it came from A, just **0.13 arcseconds** away. Webb took these two colors together, so timing alone cannot explain the shift.

The field brightened again between July 2023 and December 2025. At 5.6 microns its measured light more than doubled. The increase favors A, the redder source, although these longer wavelengths blur the two positions together.

### What the additional images tell us

A second Webb pointing confirms a large decline in this same patch at 11.3 microns from July 2022 to July 2023. The combined images favor A. Taken separately, one early exposure favors A and the other favors a third nearby point, F. In the older Spitzer images A and F are almost indistinguishable.

An extra Webb image on July 17, 2022 tests the timing. A barely changed at 3.35 microns over the next twelve days, then lost about **41%** of its fitted central light by January. That is difficult to reproduce with a simple 165-day wave. The roughly four-year pattern in Spitzer survives allowing four other nearby sources to vary, but its exact timing and amplitude do not explain all the Webb colors. A low sometime around late 2027 or early 2028 remains a prediction to test.

## Discussion

The two sources could be unrelated. A fits the older Spitzer changes better than B overall, but the 2006 brightening alone could belong to either. We cannot assign the apparent four-year rhythm to a single star. Using only data through 2017, we would have picked a much longer cycle and forecast 2018 poorly.

Repeat the same two Webb colors within a month to distinguish faster changes from a slow decline. Later images could show which source changes around the predicted low.

We withheld 16 intervals of Spitzer data one at a time. A repeating wave predicted the blended light better than a single drop in 15 of them. It also beat [three models with thinning dust](https://github.com/macrogrants/skydex/blob/main/findings/code/hst-f814w-faders-infrared-219/comparisons.md) in 13 or 14 intervals. Webb resolves two changing sources, so neither star has a secure period.

[Full investigation and figures](https://github.com/macrogrants/skydex/blob/main/findings/code/m74-1293-infrared-pair/report.md) · [Measurements and checks](https://github.com/macrogrants/skydex/tree/main/findings/code/m74-1293-infrared-pair) · [Companion · NGC 6946 and the 2001 image](https://skydex.org/ngc-6946-hsc-21042694-fade) · [Earlier search](https://skydex.org/hst-f814w-faders-infrared-219)

## Corrections

2026-12-25 · Compared predictions for 16 omitted intervals under a single decline, a recurring wave and three dust models.
