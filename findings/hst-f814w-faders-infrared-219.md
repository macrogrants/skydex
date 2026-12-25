---
id: hst-f814w-faders-infrared-219
name: Hubble red-light declines
short_description: We flagged 219 fading sites for infrared follow-up. Some stars brightened between two faint Hubble visits.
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
  figure: findings/assets/hst-f814w-faders-infrared-219/f01.webp
  figure_caption: HSC 69672763 in M83 brightened twice between two faint Hubble visits. DECam measured the changes in two filters.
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
  data_inputs: MAST HST ACS/WFC and WFC3/UVIS F814W. Search by survey-sites.csv sky position and reference dates, then inspect individual detector images. Spitzer IRAC 3.6 and 4.5 µm from IRSA. Case studies also use public optical and JWST imaging.
credit:
  observed_by: HST, Spitzer, JWST, DECam, ZTF and Pan-STARRS teams
  measured_by: Will DePue with OpenAI Codex, using public archival data
  found_by: Will DePue with OpenAI Codex (present analysis). Prior identifications credited below.
data:
  survey: HST, Spitzer, JWST, DECam, ZTF and Pan-STARRS teams
  release: Public archive products through 24 December 2026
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

## Introduction

[Craig Vander Galien’s NGC 3621 finding](https://skydex.org/ngc-3621-hsc-44261340-fade) prompted a wider search. How many apparent disappearances survive checks of individual exposures and observations between the Hubble visits?

## Methods

We measured about 10.13 million peaks in one time direction and 9.98 million in reverse. These overlap. We grouped the selected changes by location, checked the bright and faint exposures individually and looked for infrared changes in Spitzer data.

## Results

Of 11,169 positions checked in detail, 3,063 showed large optical changes with the bright visit first. Of those, 219 had infrared flags. At refined coordinates, 215 passed the repeated faint-exposure test. Eight of the 219 passed stricter timing requirements on the high and low states. Two of those eight brightened again in M31.

In a separate 1,297-position comparison, optically bright sources ranked 13.3 percentile points higher in their own infrared histories than optically faint ones. Spitzer measurements of HSC 69672763 in M83 predicted which seasons should be bright in withheld ground-based images. Both optical bands showed the predicted bright seasons in 2019 and 2021. The report also covers M74, NGC 6946, M33, M101, NGC 300, NGC 4258, IC 10 and rejected candidates.

## Discussion

Crowding can put a real infrared change at the wrong star. Uneven coverage, foreground objects and the deliberate selection of large changes prevent a stellar death rate estimate. A single optical return can resolve a case, while another faint image can simply catch the next minimum.

[Full analysis and figures](https://github.com/macrogrants/skydex/blob/main/findings/code/hst-f814w-faders-infrared-219/report.md) · [Tables and numerical checks](https://github.com/macrogrants/skydex/tree/main/findings/code/hst-f814w-faders-infrared-219) · [219 positions (CSV)](https://raw.githubusercontent.com/macrogrants/skydex/main/findings/code/hst-f814w-faders-infrared-219/survey-sites.csv)

[NGC 3621 recovery test](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-recovery-and-infrared-astrometry) · [NGC 253 infrared decline](https://skydex.org/ngc-253-hsc-73317313-fade) · [NGC 4395 nova candidate](https://skydex.org/ngc-4395-hsc-23257348-nova) · [M83 and SPIRITS 14akj](https://skydex.org/m83-spirits-14akj-optical)
