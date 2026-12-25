---
id: hst-f814w-faders-infrared-219
name: Hubble red-light declines
short_description: Some stars returned. Five apparent disappearances in M33 came from the way Hubble images were combined.
claim: A search of repeated Hubble F814W images identified 219 time-ordered optical declines with infrared flags, including two optical returns among eight sites passing stricter timing cuts.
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
  figure: findings/assets/hst-f814w-faders-infrared-219/failure.webp
  figure_caption: The same star is visible in three long exposures on the date it appears to vanish. Only the 15-second image contributed at its center.
batch_count: 219
summary_rows:
- label: Hubble positions
  value: 11,169 after grouping
- label: Optical declines
  value: 3,063 with bright visit first
- label: Infrared flags
  value: 219 of 3,063
- label: Repeat faint check
  value: 215 of 219
- label: Stricter timing
  value: 8 of 219
reproduce:
  command: python3 findings/code/hst-f814w-faders-infrared-219/check.py
  files:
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
  data_inputs: See observations.csv for Webb and Hubble exposure IDs at two comparison sites. MAST HST ACS/WFC and WFC3/UVIS F814W. Search by survey-sites.csv sky position and reference dates, then inspect individual detector images. Spitzer IRAC 3.6 and 4.5 µm from IRSA. Case studies also use public optical and JWST imaging.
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
  result: Includes previously reported variables and HSC 44261340. This is a selected list for follow-up. No claim that these are all new stars, members of their projected galaxies or permanent disappearances.
reported_to: not yet
---

## Plain-language summary

A star can look faint in two Hubble images taken fourteen years apart and still have brightened twice in between. We found just that in M83 by looking at what other telescopes saw during the gap.

**[What happened to the stars that faded?](https://github.com/macrogrants/skydex/blob/main/findings/code/hst-f814w-faders-infrared-219/returns.md)** Our illustrated review brings together all seven investigations. We found real declines and several returns. No case establishes that a star collapsed into a black hole.

In M33, five of the 27 most extreme apparent fades failed a simple test. We opened the individual exposures. The stars were still bright in the pictures used to make the combined image in which they looked faint.

## Introduction

[Craig Vander Galien’s NGC 3621 finding](https://skydex.org/ngc-3621-hsc-44261340-fade) prompted a wider search. How many apparent disappearances survive checks of individual exposures and observations between the Hubble visits?

## Methods

We measured about 10.13 million peaks in one time direction and 9.98 million in reverse. These overlap. We grouped the selected changes by location, checked the bright and faint exposures individually and looked for infrared changes in Spitzer data.

## Results

Of 11,169 positions checked in detail, 3,063 showed large optical changes with the bright visit first. Of those, 219 had infrared flags. At refined coordinates, 215 passed the repeated faint-exposure test. Eight of the 219 passed stricter timing requirements on the high and low states. Two of those eight brightened again in M31.

In a separate 1,297-position comparison, optically bright sources ranked 13.3 percentile points higher in their own infrared histories than optically faint ones. Spitzer measurements of HSC 69672763 in M83 predicted which seasons should be bright in withheld ground-based images. Both optical bands showed the predicted bright seasons in 2019 and 2021. The report also covers M74, NGC 6946, M33, M101, NGC 300, NGC 4258, IC 10 and rejected candidates.

In a separate search, we used Webb to find other stars like HSC 50340583 in M74, where the red light returned and faded again. Of 80 infrared risers with usable Hubble histories, 16 had large red changes, compared with 45 of 1,763 quiet positions. Matching the stars by longer-wavelength color can remove this difference. In NGC 4258, a single pair selected before our local Hubble measurements gave the expected result. The Webb variable had the larger swings in the older images.

[NGC 300 predictions for 2027](https://github.com/macrogrants/skydex/blob/main/findings/code/hst-f814w-faders-infrared-219/forecast.csv) cover 221 sites. A year-scale archival test correctly ranked some changes but did worse at guessing the direction than predicting a decline everywhere.

## Discussion

Crowding can put a real infrared change at the wrong star. Uneven coverage, foreground objects and the deliberate selection of large changes prevent a stellar death rate estimate. A single optical return can resolve a case, while another faint image can simply catch the next minimum.

[Full analysis and figures](https://github.com/macrogrants/skydex/blob/main/findings/code/hst-f814w-faders-infrared-219/report.md) · [Tables and numerical checks](https://github.com/macrogrants/skydex/tree/main/findings/code/hst-f814w-faders-infrared-219) · [219 positions (CSV)](https://raw.githubusercontent.com/macrogrants/skydex/main/findings/code/hst-f814w-faders-infrared-219/survey-sites.csv)

[NGC 3621 recovery test](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-recovery-and-infrared-astrometry) · [NGC 253 infrared decline](https://skydex.org/ngc-253-hsc-73317313-fade) · [NGC 4395 nova candidate](https://skydex.org/ngc-4395-hsc-23257348-nova) · [M83 and SPIRITS 14akj](https://skydex.org/m83-spirits-14akj-optical)

[NGC 6946 and the earlier low state](https://skydex.org/ngc-6946-hsc-21042694-fade) · [M74 and the blended infrared pair](https://skydex.org/m74-1293-infrared-pair)
