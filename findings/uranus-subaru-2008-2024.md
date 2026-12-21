---
id: uranus-subaru-2008-2024
name: 4 candidate moons of Uranus
batch_count: 4
short_description: Subaru images taken 16 years apart link four faint moving sources to possible moons of Uranus.
claim: Four proposed linkages connect September 2008 Subaru sources to the December 2024 tracklets u24112b, u24116a,
  u24112c and u24108b.
claim_type: link
status: candidate
kind: Uranian irregular satellite candidates
uat:
- Uranian satellites
- Irregular satellites
- Orbit determination
- Astrometry
moving: true
discoverer: James Mifflin (@JM12344321)
discovered_date: '2026-12-16'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/uranus-subaru-2008-2024/u24112b-2007-10-16.png
    label: u24112b · 2007-10-16 · Subaru response
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/uranus-subaru-2008-2024/u24112b-2007-10-17.png
    label: u24112b · 2007-10-17 · Subaru response
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/uranus-subaru-2008-2024/u24116a-2007-10-16.png
    label: u24116a · 2007-10-16 · Subaru response
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/uranus-subaru-2008-2024/u24116a-2007-10-17.png
    label: u24116a · 2007-10-17 · Subaru response
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/uranus-subaru-2008-2024/u24112c-2007-10-17.png
    label: u24112c · 2007-10-17 · Subaru response (trial)
    crosshair:
    - 0.5
    - 0.5
  - src: findings/assets/uranus-subaru-2008-2024/u24108b-2008-09-01.png
    label: u24108b · 2008-09-01 · Subaru response
    crosshair:
    - 0.5
    - 0.5
  fov_arcsec: 5.4
  crosshair:
  - 0.5
  - 0.5
coords:
  ra_deg: 352.0488745855347
  dec_deg: -4.434681791751115
  epoch_mjd: 54710.438650358796
identifiers:
- u24112b
- u24116a
- u24112c
- u24108b
summary_rows:
- label: u24112b · R3
  value: 0.128″ RMS
- label: u24116a · R2
  value: 0.094″ RMS
- label: u24112c · D102
  value: 0.199″ RMS
- label: u24108b · D101
  value: 0.093″ RMS
viewer_data:
  plot:
    mode: scatter
    x_label: East residual (arcsec)
    y_label: North residual (arcsec)
    series:
    - label: u24112b
      points:
      - - -0.064109
        - 0.020813
      - - -0.050833
        - -0.041312
      - - 0.185715
        - -0.099916
      - - 0.047228
        - 0.077006
      - - 0.006419
        - 0.019069
      - - -0.008837
        - -0.021903
      - - -0.080314
        - -0.181135
      - - -0.029184
        - 0.081828
      - - -0.022471
        - -0.077058
      - - 0.133133
        - 0.17602
      color: '#49c8ee'
    - label: u24116a
      points:
      - - 0.007424
        - -0.117685
      - - -0.000803
        - 0.068755
      - - 0.043897
        - -0.022508
      - - -0.045755
        - 0.057908
      - - 0.017868
        - -0.031506
      - - -0.019919
        - 0.025897
      - - -0.06622
        - -0.117076
      - - -0.038829
        - -0.097434
      - - 0.016234
        - 0.096629
      - - 0.088718
        - 0.117586
      color: '#ffad5a'
    - label: u24112c
      points:
      - - -0.111364
        - -0.020539
      - - 0.185612
        - 0.104126
      - - -0.03236
        - 0.105943
      - - -0.048068
        - -0.190247
      - - -0.015138
        - -0.323051
      - - 0.021693
        - 0.324227
      - - 0.187549
        - 0.012004
      - - -0.137928
        - -0.05244
      - - 0.064675
        - 0.048706
      - - -0.114154
        - -0.00826
      color: '#bc95ff'
    - label: u24108b (D101)
      points:
      - - -0.050961
        - 0.011949
      - - 0.14121
        - -0.014051
      - - 0.094319
        - 0.018777
      - - 0.009366
        - -0.077852
      - - -0.043077
        - 0.04422
      - - -0.019042
        - -0.073515
      - - -0.047241
        - 0.060366
      - - 0.049194
        - -0.059592
      - - -0.119702
        - -0.006317
      - - 0.021734
        - -0.112928
      color: '#72d59c'
reproduce:
  command: python3 findings/code/uranus-subaru-2008-2024/check.py
  files:
  - path: findings/code/uranus-subaru-2008-2024/catalog.csv
    label: Four candidate orbits and review references
  - path: findings/code/uranus-subaru-2008-2024/astrometry.csv
    label: 40 fitted positions and 4 external checks
  - path: findings/code/uranus-subaru-2008-2024/exposures.csv
    label: 2008 Subaru frame and detector identifiers
  - path: findings/code/uranus-subaru-2008-2024/satellites.csv
    label: Topocentric screen against 29 Uranian moons
  - path: findings/code/uranus-subaru-2008-2024/d101_covariance.csv
    label: D101 and u24108b covariance matrix
  - path: findings/code/uranus-subaru-2008-2024/comparison.csv
    label: D101 and D31 under 15 weighting choices
  - path: findings/code/uranus-subaru-2008-2024/withheld_dates.csv
    label: D101 and D31 date omissions
  - path: findings/code/uranus-subaru-2008-2024/stack_tests.csv
    label: 2008 exposure splits and reversed motion
  - path: findings/code/uranus-subaru-2008-2024/response_grids.csv
    label: Subaru motion and reversed-motion response maps
  - path: findings/code/uranus-subaru-2008-2024/check.py
    label: Recalculate residual statistics and satellite distances
  repo: https://github.com/JM12344321/ObjectStorage/tree/52dbaded9e9de8badd140265c974fad95f74c30bba1229105b900c6edbbae836
  data_inputs: Subaru Suprime-Cam o08317, MPC T09 tracklets from 2–3 December 2024, archival CFHT and Gemini checks.
    The exposure list gives Subaru product IDs and HDUs.
credit:
  observed_by: Subaru Telescope, NAOJ. D. Jewitt and R. Stevenson (2008), S. S. Sheppard and collaborators (2024). CFHT
    and Gemini North archival teams.
  measured_by: James Mifflin (archival stacks) and the original T09 observers (2024 astrometry).
  found_by: James Mifflin (archival linkages, with AI assistance). K. Ly drew attention to the 2024 tracklets.
data:
  survey: Subaru Suprime-Cam and Hyper Suprime-Cam, MPC, CFHT MegaCam, Gemini North
  release: Public archive and MPC tracklet records
  usage_rules: Derived measurements and response maps. Credit the original observing teams, Subaru Telescope, SMOKA,
    CFHT, Gemini and the Minor Planet Center.
known_check:
  date: '2026-12-20'
  sources:
  - JPL DE440s and URA117, URA182, URA184
  - MPC WAMO
  - Skydex
  - MPML
  result: No match to the nominal positions of 29 Uranian satellites. The nearest was Setebos at 33.17 arcsec. The four
    tracklets were previously reported. The proposed associations were discussed on MPML.
reported_to: MPC helpdesk review requests TNONSHLP-300, TNONSHLP-297, TNONSHLP-298 and TNONSHLP-301, respectively.
---

## Plain-language summary

I searched Subaru images from 2008 for four possible moons of Uranus that Scott Sheppard and colleagues observed in 2024. Two of the proposed matches, **u24112b** and **u24116a**, also predict where to look in images taken with other telescopes.

## Introduction

The hard part is telling which moving source belongs to which tracklet over a 16-year gap. I [discussed these four identifications on MPML](https://groups.io/g/mpml/topic/evaluate_four_candidate_moons/122785537) and tested how often a plausible orbit arises by chance.

## Methods

I shifted and stacked Subaru Suprime-Cam exposures from September 1, 2 and 29, 2008. Each orbit below uses six positions from those three nights and four Subaru positions from December 2–3, 2024. The plot shows observed minus computed positions in the tangent plane.

At Gioele Cerati’s suggestion I tested 8,397 archival paths against all seven 2024 tracklets. Of 956 groups sharing the first two nights, 403 linked to at least one tracklet. Displacing the tracklets by two arcminutes in opposite directions gave 403 and 425 matches. That makes predictions on other dates especially valuable.

## Results

| Tracklet | 2008 source | Frames | Period in reference fit | Radial RMS |
| --- | --- | ---: | ---: | ---: |
| u24112b | R3 | 165 | 681 d | 0.128″ |
| u24116a | R2 | 191 | 2,247 d | 0.094″ |
| u24112c | D102 | 193 | 1,138 d | 0.199″ |
| u24108b | D101 | 195 | 664 d | 0.093″ |

**u24112b.** The orbit predicts the two provisional September 2004 CFHT positions to 0.160″ and 0.360″. **u24116a.** The January 2025 Gemini positions lie 0.258″ and 0.154″ from prediction. All four positions were withheld from the fits. The searches were retrospective.

**u24112c.** Remeasuring the same ten positions gives nearly identical fits at 1,138 and 947 days (0.117″ and 0.120″). In a separate test using 172 earlier exposures, the 947-day family ranked first each time I left out one of three observing periods. Six of 1,024 displaced searches matched or exceeded the full score.

**u24108b.** D101 and D31 are distinct sources in the same 2008 images. Fitting a common orbit with u24108b increases χ² less for D101 than for D31 under all 15 weighting choices. D31 gives 0.162″ RMS in the primary comparison. With September 29 withheld, D101 misses that night by 1.479″ and D31 by 1.230″. The identification remains open.

## Discussion

The most useful next test is another season where the competing orbits predict widely separated positions. The Subaru panels show measured filter responses, including the tentative October 17 signal for u24112c. Blue marks masked pixels. The attached grids include reversed-motion controls.

The [reproduction repository](https://github.com/JM12344321/ObjectStorage/tree/52dbaded9e9de8badd140265c974fad95f74c30bba1229105b900c6edbbae836) contains the first three fits and the period comparison. The attached tables add the correlated D101 fit, date omissions and D31 comparison. State vectors use J2000 equatorial axes relative to the Uranus system barycenter. The four MPC references are requests for review.
