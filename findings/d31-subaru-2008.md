---
id: d31-subaru-2008
discoverer: James Mifflin (@JM12344321)
moving: true
name: D31 in the September 2008 Subaru images of Uranus
short_description: Three nights of Subaru imaging show a moving source distinct from D101. Its orbit remains open.
claim: I trace D31 on three nights in September 2008 on a different detector from D101 and with different motion
  relative to Uranus.
claim_type: link
status: candidate
kind: Unassigned moving object in the Uranus field
uat:
- Astrometry
- Orbit determination
- Small Solar System bodies
- Uranian satellites
discovered_date: '2026-12-16'
coords:
  ra_deg: 352.162968248394
  dec_deg: -4.231265659766
  epoch_mjd: 54710.4470614924
identifiers:
- D31
viewer: data-plot
viewer_data:
  plot:
    mode: scatter
    x_label: East residual (arcsec)
    y_label: North residual (arcsec)
    series:
    - label: Compact orbit
      color: '#76ceff'
      points:
      - - -0.05555566653065432
        - 0.03850158498048687
      - - 0.14891279754990236
        - -0.0682665691738779
      - - -0.01177259015170498
        - 0.04994892848356868
      - - 0.021643771133581756
        - -0.06934482884031083
      - - -0.03724225553038614
        - 0.04974266140852779
      - - 0.09655736580590682
        - -0.11457965122280717
    - label: Passing object
      color: '#ffbe57'
      points:
      - - -0.045953761441676
        - 0.02371862841342223
      - - 0.1554418501341407
        - -0.07964827952480637
      - - -0.022025450784838616
        - 0.06416789644835481
      - - 0.010028754201947418
        - -0.05135388632687306
      - - -0.03341673133381239
        - 0.05099016666987384
      - - 0.08798707335829242
        - -0.12231807234445032
summary_rows:
- label: Dates
  value: Sep 1, 2, 29 UT
- label: Subaru exposures
  value: '196'
- label: Gap from D101
  value: 11.8–13.2 arcmin
- label: Identity
  value: Unassigned
reproduce:
  data_inputs: Subaru Suprime-Cam W-J-VR images from the CADC Suprime-Cam Legacy Archive. Individual mosaic identifiers
    and links appear in frames.csv. The signed maps and six correlated positions are included.
  files:
  - path: findings/code/d31-subaru-2008/positions.csv
    label: D31 positions derived from three nightly fits
  - path: findings/code/d31-subaru-2008/covariance.csv
    label: 12 by 12 covariance matrix, east and north in square arcseconds
  - path: findings/code/d31-subaru-2008/frames.csv
    label: 196 Subaru exposures, archive links, detectors and model predictions
  - path: findings/code/d31-subaru-2008/nightly.csv
    label: Nightly motion and artificial-source checks
  - path: findings/code/d31-subaru-2008/stacks.csv
    label: Motion and reversed-motion contrasts
  - path: findings/code/d31-subaru-2008/splits.csv
    label: Alternating exposures, both directions and both signs
  - path: findings/code/d31-subaru-2008/held-date.csv
    label: September 2 test using September 1 and 29
  - path: findings/code/d31-subaru-2008/orbits.csv
    label: Five example trajectories using the 2008 data alone
  - path: findings/code/d31-subaru-2008/residuals.csv
    label: Signed offsets per trajectory and position
  - path: findings/code/d31-subaru-2008/moons.csv
    label: Comparison with 29 nominal satellite paths
  - path: findings/code/d31-subaru-2008/maps.csv
    label: Measured Subaru response grids
  - path: findings/code/d31-subaru-2008/controls.json
    label: Control results, D101 comparison, weighting and omission tests
  - path: findings/code/d31-subaru-2008/check.py
    label: Recalculate residuals, separations and split tests
  command: python3 findings/code/d31-subaru-2008/check.py
credit:
  observed_by: D. Jewitt and R. Stevenson, Subaru Telescope, September 2008.
  measured_by: James Mifflin (archival image analysis and astrometry).
  found_by: James Mifflin (AI-assisted moving-source search and comparison with D101).
data:
  survey: Subaru Suprime-Cam
  release: CADC Suprime-Cam Legacy Archive, September 2008
  usage_rules: Based on Subaru Telescope observations retrieved from STARS, operated by Subaru and ADC at NAOJ.
    The CADC Suprime-Cam Legacy Archive processed the data in cooperation with Subaru and ADC/NAOJ (Gwyn 2020).
known_check:
  date: '2026-12-20'
  sources:
  - Skydex
  - 29 archived satellite ephemerides
  - Nominal distant-object orbit screen
  - MPC isolated tracklets in the local comparison
  result: I previously mentioned D31 in my u24108b comparison. No match in the three-night satellite check or the
    main screen of 9,537 distant-object orbits. The nearest of 600 isolated-tracklet positions was about 285 arcsec
    away.
reported_to: D31 was discussed in my earlier Skydex Uranus report. The present analysis leaves it unassigned.
images:
  cutouts:
  - src: findings/assets/d31-subaru-2008/two-tracks.webp
    label: Subaru · D101 above, D31 below · September 1, 2 and 29 UT
  - src: findings/assets/d31-subaru-2008/same-ccd.webp
    label: Subaru · D31 and known satellites on CCD 2 · 23 shared exposures each night
---

## Plain-language summary

Two faint objects move through the same Subaru images of Uranus. I previously discussed D31 as an alternative to D101 for a proposed match to a 2024 tracklet. Here I follow **D31 on its own**, using only September 2008 to measure its path.

## Introduction

In the [earlier comparison](https://skydex.org/uranus-subaru-2008-2024), D101 fit u24108b better under all 15 weighting choices. That left a separate question. Can we trace D31 from September 1 to 29 without assuming any 2024 identification?

## Methods

I used 196 exposures from the [Suprime-Cam Legacy Archive](https://www2.cadc.hia.nrc.gc.ca/en/scla/). D101 shares 195 of them. D31 appears on CCD 2 and D101 on CCD 9. They drift in opposite directions relative to Uranus.

I fitted D31's position and motion on alternating exposures and tested the result on the remaining exposures, then exchanged the sets. The six tabulated positions come from three nightly fits. Each pair shares a fitted rate, so I included the full covariance.

## Results

| September 2008 UT | D31 exposures | Split contrasts | Median gap from D101 |
| --- | ---: | ---: | ---: |
| 1 | 69 | 5.08 and 6.36 | 11.79′ |
| 2 | 68 | 8.62 and 5.74 | 11.84′ |
| 29 | 59 | 4.93 and 5.04 | 13.20′ |

Using September 1 and 29 to predict September 2, the two test stacks gave contrasts of **9.16 and 3.65** without recentering. These retrospective scores measure contrast against nearby tracks. The second figure shows D31 alongside Stephano and Trinculo in the same detector images.

## Discussion

A compact Uranian orbit gives 0.105″ radial RMS. An object passing Uranus gives 0.106″. Their predicted positions differ by at most 0.024″ over the 195 shared exposures. The plot shows observed minus computed offsets for both examples.

The images distinguish D31 from D101. To tell whether D31 orbits Uranus, I would look for another season where the two trajectories separate.
