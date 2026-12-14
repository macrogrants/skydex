---
id: roman-lmc-three-visits
name: Roman J051831.28-693041.5
batch_count: 3
short_description: Three patches of changing starlight. In one, alternate dips may be deeper.
claim: Three candidate variable sources toward the Large Magellanic Cloud recur in Roman observations, with possible cycles near 222, 201 and 219 minutes.
  One lies west of the original search position.
claim_type: new discovery
status: candidate
kind: variable-star-candidate
moving: false
discoverer: Dude Ops Astronomical Research (@palvimaki)
discovered_date: '2026-12-14'
viewer: data-plot
images:
  cutout: findings/assets/roman-lmc-three-visits/field.webp
  cutout_label: 31080, Roman F146, Nov 17 · 216 images · N up, E left
  fov_arcsec: 1.8
  scale_label: 1.8 arcsec across
  crosshair: true
coords:
  ra_deg: 79.6303340437
  dec_deg: -69.5115365991
identifiers: []
summary_rows:
- label: Candidate regions
  value: '3'
- label: Visits in November
  value: '3'
- label: 31080 dip spacing
  value: About 222 min
viewer_data:
  plot:
    mode: phase
    x_label: Phase over two dips (444.93 min)
    y_label: Relative brightness (%)
    y_ref: 0
    series:
    - label: Nov 17
      style: points
      color: '#2870c8'
      points:
      - - 0.01229
        - 6.57561
      - - 0.03618
        - 7.09067
      - - 0.06229
        - 5.61605
      - - 0.08848
        - 2.65447
      - - 0.11239
        - 0.8102
      - - 0.13604
        - -1.29923
      - - 0.16173
        - -6.70095
      - - 0.18779
        - -11.2605
      - - 0.21162
        - -12.69065
      - - 0.23761
        - -13.73688
      - - 0.26121
        - -11.89739
      - - 0.28718
        - -13.67957
      - - 0.31303
        - -9.75884
      - - 0.33877
        - -7.79376
      - - 0.36224
        - -1.9955
      - - 0.386
        - -1.05721
      - - 0.41196
        - 3.3485
      - - 0.43809
        - 3.68273
      - - 0.46415
        - 7.57222
      - - 0.48781
        - 6.08666
      - - 0.51196
        - 6.86861
      - - 0.53816
        - 7.57172
      - - 0.5641
        - 5.49587
      - - 0.58785
        - 3.38431
      - - 0.60107
        - 5.28175
      - - 0.67278
        - -4.21003
      - - 0.68776
        - -6.35614
      - - 0.71352
        - -6.98922
      - - 0.73923
        - -10.88173
      - - 0.76278
        - -7.73597
      - - 0.78638
        - -9.52534
      - - 0.81226
        - -7.69555
      - - 0.83801
        - -4.1182
      - - 0.86367
        - 0.54607
      - - 0.88733
        - 1.76213
      - - 0.91098
        - 3.66306
      - - 0.93667
        - 5.55795
      - - 0.96259
        - 9.87166
      - - 0.98858
        - 7.70197
    - label: Nov 29-30
      style: points
      color: '#d67028'
      points:
      - - 0.01258
        - 7.35206
      - - 0.03748
        - 7.08762
      - - 0.06224
        - 4.51109
      - - 0.08737
        - 2.98855
      - - 0.11164
        - 1.63537
      - - 0.137
        - -1.16579
      - - 0.16281
        - -6.25591
      - - 0.18798
        - -9.40184
      - - 0.21216
        - -11.31343
      - - 0.23674
        - -11.66562
      - - 0.26192
        - -10.77147
      - - 0.2875
        - -11.71662
      - - 0.31237
        - -8.69544
      - - 0.33616
        - -5.05281
      - - 0.36376
        - -0.89282
      - - 0.38852
        - 1.96329
      - - 0.41272
        - 3.99249
      - - 0.43801
        - 4.64163
      - - 0.46205
        - 6.64908
      - - 0.4872
        - 7.16186
      - - 0.51301
        - 7.01781
      - - 0.53717
        - 6.8024
      - - 0.56236
        - 5.91277
      - - 0.58814
        - 4.74646
      - - 0.6124
        - 3.08891
      - - 0.63768
        - 0.12688
      - - 0.66264
        - -2.62109
      - - 0.68702
        - -5.72863
      - - 0.71279
        - -6.47146
      - - 0.73777
        - -6.926
      - - 0.76241
        - -6.82523
      - - 0.78729
        - -6.75071
      - - 0.81234
        - -5.79392
      - - 0.83712
        - -1.9254
      - - 0.86202
        - 0.65261
      - - 0.88651
        - 3.56021
      - - 0.9118
        - 5.07257
      - - 0.93747
        - 6.48808
      - - 0.96256
        - 6.51991
      - - 0.98758
        - 8.17317
reproduce:
  command: python3 findings/code/roman-lmc-three-visits/check_all.py
  files:
  - path: findings/code/roman-lmc-three-visits/README.md
    label: Reproduction guide and table definitions
  - path: findings/code/roman-lmc-three-visits/catalog.csv
    label: Three candidate regions, including the western follow-up
  - path: findings/code/roman-lmc-three-visits/check_all.py
    label: Reproduce timing, sky positions and plotted curves
  - path: findings/code/roman-lmc-three-visits/check.py
    label: Rate, phase, amplitude, block and location checks
  - path: findings/code/roman-lmc-three-visits/31080/light.csv
    label: 31080 measured series and missing readings
  - path: findings/code/roman-lmc-three-visits/11637/light.csv
    label: 11637 measured series and missing readings
  - path: findings/code/roman-lmc-three-visits/12491/light.csv
    label: 12491 original blend and missing readings
  - path: findings/code/roman-lmc-three-visits/measure.csv
    label: Measurements from the images
  - path: findings/code/roman-lmc-three-visits/location.csv
    label: Positions of the changing light
  - path: findings/code/roman-lmc-three-visits/31080/alternation.csv
    label: Differences between alternate dips in the images
  - path: findings/code/roman-lmc-three-visits/31080/prediction.csv
    label: Apply the last waveform to earlier measurements
  - path: findings/code/roman-lmc-three-visits/31080/components.csv
    label: Competing components in 120 models per date
  - path: findings/code/roman-lmc-three-visits/extra/verify.py
    label: Check the prediction in additional exposures
  - path: findings/code/roman-lmc-three-visits/extra/locations.csv
    label: Independent test of the western position
  - path: findings/code/roman-lmc-three-visits/earlier/fit57.csv
    label: Diagnostic measurements on earlier dates
  data_inputs: Roman WFI public commissioning data from MAST. Use the complete directory, including subdirectories. The check works offline with NumPy,
    pandas and SciPy. Optional image extraction uses the exact keys in the frame tables.
credit:
  observed_by: NASA Nancy Grace Roman Space Telescope, WFI commissioning teams, STScI and MAST
  measured_by: Dude Ops Astronomical Research, with Codex and Gemini analysis agents
  found_by: Dude Ops Astronomical Research (@palvimaki)
data:
  survey: Roman WFI commissioning, programs 1006 and 1018. Earlier programs 1028 and 1035 examined separately.
  release: Public December 2026 products, L4 source catalogs and L2 calibrated images
  usage_rules: Public Roman observations. Derived measurements CC BY 4.0, code MIT. Data providers retain their rights.
known_check:
  date: '2026-12-14'
  sources:
  - Cao et al. Roman candidates and accompanying lists
  - Skydex entries and relevant pending contributions
  - OGLE-IV LMC variable collections
  - SIMBAD
  - VizieR including VSX
  - Gaia DR3 and DR4
  - ExoFOP
  - OpenAlex
  - Zenodo
  - arXiv
  result: No prior report of these changes identified at the positions in the searches below. Incomplete coverage and crowded fields limit this check.
reported_to: not yet
---

## Evidence

In three Roman visits toward the Large Magellanic Cloud we found regular changes that repeat several times a day. The clearest clue to their cause is in the source shown above. Its light dips about every 222 minutes. On the longest visit **every other dip looks deeper**. The graph folds the actual measurements over two dips to show this possible pattern. A pair of eclipsing stars could do that. The evidence supports variability more strongly than any particular physical interpretation.

The labels below are local search numbers. Our claim is about previously unreported changes in the light near these positions. Roman already imaged the stars.

The table gives the search coordinates in degrees for the first two regions and the revised position tested for 12491 W. Decimal places identify the extraction centers. They do not measure astrometric accuracy.

| Region | Right ascension | Declination | Interpretation |
| --- | ---: | ---: | --- |
| 31080 | 79.6303340 | -69.5115366 | Main southern peak, possible unequal minima |
| 11637 | 80.0573692 | -69.2688596 | Light varies south of the catalog peak |
| 12491 W | 79.8563065 | -69.7101395 | Western location tested separately |

### Selection and checks against false signals

We used [program 1006](https://roman-docs.stsci.edu/roman-news-hub/roman-commissioning-datasets/photometric-and-astrometric-performance-datasets) on November 9 and 10, 2026 for selection. A grid based on archive footprints gave four additional patches after excluding previous search centers. We searched 15,932 positions, screening against the [Cao team’s public tables](https://skydex.org/roman-lmc-short-period-variable-candidates) and other Skydex positions. We looked from 6 to 96 cycles/day. A peak had to persist in each half, in a second brightness measurement and with the most used detector removed.

Nine predictions were fixed before testing their [program 1018](https://roman-docs.stsci.edu/roman-news-hub/roman-commissioning-datasets/high-cadence-time-series-datasets) light curves. Other work has used this field and these dates. Our separation is by visit for these targets. On November 17 four failed and two had too few readings. Three passed and all three passed again on November 29 to 30. Each beat all 1,000 comparison stars on each later visit when tested at 21 rates near the prediction. **Two of nine** also passed the original image location rule on both detectors. The third failed. We kept that failure and tested a new western location in exposures left out of the first measurement.

For each of those three catalog signals, no sign reversal trial matched the best final-visit score in a million repetitions at each of two block lengths. We kept each group of 12 or 24 exposures together to preserve short correlations, and repeated the rate search. At the time, we counted 67 predictions including 58 from earlier searches. With 16 more from the final search, we conservatively count 83 across 98,327 positions in 27 patches. The one-sided 99% simulation upper bound for each of the three here, scaled by 332 tests instead of the original 268, is below 0.00153. This is conditional on independent, sign-symmetric blocks. It does not cover long camera trends, blends, target relocation or the later study of unequal dips. It is not the chance a discovery is wrong.

In separate first-visit tests, 0 of 1,200 scrambled controls passed. Of 1,200 artificial waves at each strength, 25 were recovered at 1%, 1,031 at 3% and 1,185 at 6% half amplitude within 0.5 cycle/day of the injected rate. Only 8 of 58 known variables passed with the expected rate. Our search can miss many genuine signals. These counts cannot estimate the population.

## Measured

Frequencies below minimize the worst phase difference against November 17, among grid points retaining at least half the best local power in every visit. Many other rates work. The intervals describe the middle 95% of 2,000 resamples of 12-exposure groups on the final visit at the chosen frequency. Amplitudes are heights above the average of a fitted sinusoid as a percentage of the measured light. Blending can dilute them.

The count columns are November 9 to 10, November 17 and November 29 to 30. The final row measures the **original blend**, before moving west. Its fitted fraction cannot be assigned to the western star alone.

| Region | Readings | Cycles/day | Minutes | Last visit | Other possible rates per day |
| --- | --- | ---: | ---: | --- | --- |
| 31080 | 223, 214, 646 | 6.4730 | 222.46 | 8.72% (8.16 to 9.31) | 6.2290, 6.7170 |
| 11637 | 234, 204, 454 | 7.1815 | 200.52 | 11.76% (10.74 to 12.67) | 6.9395, 7.4245 |
| 12491 blend | 191, 215, 641 | 6.5725 | 219.09 | 6.22% (5.87 to 6.62) | 6.3275, 6.8180 |

For the image test we remeasured light at fixed sky positions in all 216 pictures on November 17 and a prespecified sample of 216 of the 648 later pictures per field. We compared a smooth weight with a circular aperture, accounted for where each star fell within a pixel and masked unreliable pixels. These are new measurements of the same observations. Differences in pointing and detector help test whether a bad pixel could mimic a sky source.

| Search center | Date | Detector | Readings | Height | East, north (arcsec) | Radius (pixels) | Controls |
| --- | --- | ---: | ---: | ---: | --- | ---: | ---: |
| 31080 | Nov 17 | 03 | 216 | 10.22% | -0.0086, -0.0232 | 0.229 | 64 |
| 31080 | Nov 29 to 30 | 12 | 216 | 9.20% | -0.0127, -0.0259 | 0.267 | 63 |
| 11637 | Nov 17 | 09 | 208 | 10.58% | -0.0006, -0.0682 | 0.633 | 64 |
| 11637 | Nov 29 to 30 | 06 | 216 | 11.33% | -0.0024, -0.0661 | 0.618 | 63 |
| 12491 | Nov 17 | 15 | 216 | 5.36% | -0.1671, +0.0072 | 1.602 | 64 |
| 12491 | Nov 29 to 30 | 14 | 216 | 5.39% | -0.1662, +0.0046 | 1.583 | 64 |

Offsets give the **changing** light relative to the original search coordinates, east and north in arcseconds. The image amplitudes use smooth weights. The circular measurements also pass and none of the usable nearby controls reaches the target score. We also checked positions with a common pointing correction and with all flagged pixels removed. See the attached tables for the different masks, alternate fits and scatter from resampling. Systematic position errors are possible in these crowded fields.

### 31080 and the unequal dips

Folding at 444.93 minutes, the first predicted low point on the last visit is 4.64 percentage points fainter than the next one in a fitted waveform. The corresponding resampling range is 3.91 to 5.58 points with groups of 24. Aperture photometry gives 4.05 points. A separate extraction from the pictures gives about 5 to 6 points. The last visit covers only 2.86 of these longer cycles. November 17 covers less than one. Its free fit cannot establish the contrast.

As an exploratory test we took the part of the last visit's waveform that changes on alternate cycles and applied it unchanged to the two earlier visits. It reduced the squared residuals in fitted brightness by 11.6% and 5.0%, and in aperture brightness by 13.4% and 10.7%. The two nearby cycle counts at 6.229 and 6.717 cycles/day predict the wrong order. The main frequency and phase already used all three visits. This check is not an independent discovery test.

A second bright peak lies about 0.17 arcsec north and slightly east. We fitted both peaks together with different profile widths, shifts, clipping and positions. In all 120 variants per visit the main change was over four times larger in the southern component and the alternating term over three times larger. The profiles fit imperfectly, so the component fluxes are uncertain. A brighter Gaia neighbor about one arcsecond away does not account for the main change. Adding its measured light does weaken the alternating prediction in one earlier test, where a group omission can eliminate the gain.

### 11637 and missing measurements

The changing light sits about 0.067 arcsec south of the catalog position in both visits, within one Roman pixel but larger than the scatter in the resampled maps. We report the variable region. A fainter star blended into the catalog source could be responsible. Of the 216 final pictures selected, 78 have no usable catalog brightness for the target. Those pictures alone give a fitted 12.52% change with peak phase 0.402, close to the 0.401 prediction. Selective catalog detection cannot by itself explain the variation.

### The failed position at 12491

At (79.8564400, -69.7101411) the changing light is **1.60 and 1.58 pixels away** on two different detectors. This fails the original one-pixel rule. The offsets point west in sky coordinates. In simultaneous image fits at several widths, most of the variation is west of the brighter source. A simple model fits the crowded images poorly, so we cannot isolate a precise amplitude.

We chose a new position from those two maps, then fixed it, the frequency, phase and rejection rules before measuring unused program 1006 images. This is a new hypothesis. These are different exposures from the same November 9 to 10 observing sequence, not a fourth night. We compared exposure identifiers across detectors to exclude any reused exposure.

Of 144 extra exposures for this region, 70 supplied usable measurements on the detector with the most timing information. At the western position the signed change was 10.08% (nominal error 1.30 points) and 9.07% (1.41 points) for the two methods, beating all 63 local controls in each. All eight filters gave the predicted sign. The change at the original position was much weaker (3.63% and 4.40%). The independent change map put the peak 0.030 arcsec from the western prediction and 0.194 arcsec from the original position. Both location tests still passed when omitting any one filter or masking all flagged pixels. All six simultaneous fits to these extra data favored the western component.

The signs in the eight filters may be correlated. Reversing the signs of matched groups across filters yielded one result at least as large in 512 combinations, including the observed one. This check assumes independent symmetric groups. It does not account for every possible way of selecting a new position. We report only a candidate in the western region.

### Additional observations

In [program 1035](https://www.stsci.edu/roman-program-info/program/?program=1035), 11 usable F158 measurements from October 8 and 12 give a signed 8.95% change at the November timing of 11637, nominal error 0.93 percentage points. Neither method found any equally strong comparison star. Two groups are too few to trust that error or resolve the cycle count. In [program 1028](https://www.stsci.edu/roman-program-info/program/?program=1028) the corresponding F146 tests are inconclusive for both 11637 and 31080. The older data cannot establish unequal dips.

For 11637 we ran the same fixed-timing check in separate November 9 to 10 exposures. The 88 usable readings on the primary detector give signed changes of 12.94% and 12.88%. All eight filters agree in sign. The different pointing sequence available for 31080 has inadequate timing coverage for this test.

## Inferred

We have high confidence in recurring changes in these small regions and lower confidence in the individual stars involved. We cannot count every cycle across the gaps. A pattern lasting two cycles in 31080 could arise from eclipses, spots or more complex variation. We do not infer a bound pair, a pulsation class, a distance or membership in the Large Magellanic Cloud.

## Confidence

### Prior work checked on December 14, 2026

No report of the same changes was identified in the sources checked. This is a limited search. In particular we compared the [Roman short-period catalog and accompanying tables](https://github.com/macrogrants/skydex/tree/54c09c6c960dca094f4c9db10d2fbf0d9ad433aa/findings/code/roman-lmc-short-period-variable-candidates), including eclipses, slow sources and rejections, and checked Skydex and relevant pending contributions. The nearest matches in our Roman comparison tables are 6.93 arcsec from 31080 and 2.92 arcsec from 11637. We measured neighboring light explicitly. We found no matching report of variability within 0.3 arcsec in those tables.

We checked seven [OGLE collections](https://www.astrouw.edu.pl/ogle/ogle4/OCVS/lmc/), including [eclipsing systems](https://ogle.astrouw.edu.pl/cont/4_main/var/ogleiv/ecl_ms/), SIMBAD, VSX, other VizieR tables and Gaia source lists. Nearby known Cepheids served as positive checks. Gaia DR4 4658172476772252032, flagged as possibly variable, lies 0.99 arcsec from 31080. The nearest Gaia entry found for 11637 is 1.65 arcsec away. The nearest source we found in the Roman comparison tables lies 5.61 arcsec from 12491 W. Gaia DR4 4658166017161531392 is flagged as possibly variable, 0.88 arcsec away. These separations exceed the measured offsets and neither flagged Gaia position coincides with the changing light.

We also searched by position and available nearby identifiers in arXiv, Zenodo, OpenAlex and ExoFOP. These are imperfect text or target searches. NED, broad VizieR requests and some Gaia variability requests failed. We recovered selected VizieR tables separately. We cannot exclude an unindexed report, an unresolved known source or concurrent work. Priority is provisional.

## Left out

The tests use published image products available at the time of this analysis. Failed positions and missing readings are not filled. Other pointings with inadequate phase coverage are excluded. We did not combine different filters as if their brightness scales agreed. We checked an approximate correction for the spacecraft's motion using header positions, including some predicted values. The effect on fitted phase at the selected rates was under 0.001 turn. We use observed midpoints throughout.

## Open questions

An observation on a new night spanning several pairs of dips could discriminate among cycle counts and test the order of the dips at 31080. Independent, sharper images at predicted bright and faint times could separate neighboring stars. Variation fixed on the detector, a matching prior record or an origin on a different star would change the interpretation.

## Reproduce

See the [guide and column definitions](https://github.com/macrogrants/skydex/blob/main/findings/code/roman-lmc-three-visits/README.md). The attached code recomputes timing, positions and the plotted measurements offline. It includes the full [three-region catalog](https://github.com/macrogrants/skydex/blob/main/findings/code/roman-lmc-three-visits/catalog.csv). It includes a separate, optional procedure to repeat extraction from public images. The search population and full archive queries are outside this compact release.

## Corrections

Initial report, December 14, 2026.
