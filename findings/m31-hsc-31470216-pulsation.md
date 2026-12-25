---
id: m31-hsc-31470216-pulsation
name: The Andromeda star that kept coming back
short_description: Two Hubble images a decade apart caught the same star faint. In between, its red light rose almost tenfold.
claim: HSC 31470216 is a likely counterpart of POINT-AGAPE 38613. Its Hubble returns, ground-based timing and narrow-band colors favor a pulsating cool giant with a roughly 320-day cycle.
claim_type: link
kind: variable-star
uat:
- Long period variable stars
- Pulsating variable stars
- Asymptotic giant branch stars
moving: false
discoverer: Will DePue (@0hq)
discovered_date: '2026-12-25'
status: candidate
viewer: figure
images:
  figure: findings/assets/m31-hsc-31470216-pulsation/hubble.webp
  figure_caption: Hubble ACS F814W on a common scale. The circle marks HSC 31470216. Percentages give the median of three flux ratios to October 28, 2003.
  survey: auto
  fov_arcsec: 1.55
  crosshair: false
coords:
  ra_deg: 11.216437285
  dec_deg: 41.546820498
identifiers:
- HSC 31470216
- POINT-AGAPE 38613 (candidate association)
summary_rows:
- label: June to December 2012
  value: 19% to 180% of reference
- label: February 2022
  value: 20% of reference
- label: Pan-STARRS alone
  value: About 326 days
- label: ZTF alone
  value: About 316 days
reproduce:
  command: python3 findings/code/m31-hsc-31470216-pulsation/clock.py && python3 findings/code/m31-hsc-31470216-pulsation/atmosphere.py
  files:
  - path: findings/code/m31-hsc-31470216-pulsation/report.md
    label: Why the same star kept going dark · illustrated review
  - path: findings/code/m31-hsc-31470216-pulsation/timing.md
    label: Predicting the bright months and testing the annual cycle
  - path: findings/code/m31-hsc-31470216-pulsation/atmosphere.md
    label: Colors, source identification and alternatives to pulsation
  - path: findings/code/m31-hsc-31470216-pulsation/clock.py
    label: Check the timing with Python 3 or refit with NumPy
  - path: findings/code/m31-hsc-31470216-pulsation/atmosphere.py
    label: Check measured colors and model scores with Python 3
  - path: findings/code/m31-hsc-31470216-pulsation/hubble.csv
    label: Hubble observation IDs, profile fluxes and three flux ratios
  - path: findings/code/m31-hsc-31470216-pulsation/panstarrs.csv
    label: Pan-STARRS warp identifiers and residuals including the rejected fit
  - path: findings/code/m31-hsc-31470216-pulsation/ztf.csv
    label: 167 ZTF i exposures and measured differences
  - path: findings/code/m31-hsc-31470216-pulsation/positions.csv
    label: POINT-AGAPE position checks at 110 survey locations
  - path: findings/code/m31-hsc-31470216-pulsation/pairs.csv
    label: Pan-STARRS image differences with neighbors
  - path: findings/code/m31-hsc-31470216-pulsation/timing.csv
    label: Independent fits, competing peaks and annual controls
  - path: findings/code/m31-hsc-31470216-pulsation/atm-optical.csv
    label: Hubble color and position differences
  - path: findings/code/m31-hsc-31470216-pulsation/atm-zeropoints.csv
    label: Near-infrared aperture corrections
  - path: findings/code/m31-hsc-31470216-pulsation/atm-cn.csv
    label: Molecule-sensitive colors of comparison stars
  - path: findings/code/m31-hsc-31470216-pulsation/atm-rises.csv
    label: Sensitivity to aperture and reference choices
  - path: findings/code/m31-hsc-31470216-pulsation/atm-ztf.csv
    label: Hubble-registered ZTF difference fits
  - path: findings/code/m31-hsc-31470216-pulsation/atm-irac.csv
    label: Spitzer positions and changes
  - path: findings/code/m31-hsc-31470216-pulsation/atm-models.csv
    label: Passband predictions and diagnostic scores
  - path: findings/code/m31-hsc-31470216-pulsation/atm-patches.csv
    label: Partial dust coverage and possible blending
  data_inputs: HST ACS F814W programs 9767, 12111 and 16730 at MAST. Pan-STARRS1 i z y warps in skycell 2159.033. ZTF i science images and Spitzer IRAC from IRSA. CFHT MegaCam CN and TiO from CADC. See the tables and notes for image IDs, sampling and model assumptions.
credit:
  observed_by: HST ACS and WFC3 teams including PHAT, Pan-STARRS1, ZTF, CFHT MegaCam and Spitzer IRAC
  measured_by: Will DePue with OpenAI Codex, using public archival data
  found_by: POINT-AGAPE (prior variable). Will DePue with OpenAI Codex (proposed Hubble association and timing tests).
data:
  survey: Hubble, Pan-STARRS1, ZTF, CFHT and Spitzer
  release: Public archival data accessed by 25 December 2026
  usage_rules: Derived measurements and figures. Original observations remain subject to each archive’s terms.
known_check:
  date: '2026-12-25'
  sources:
  - Hubble Source Catalog
  - POINT-AGAPE
  - Goldman et al. PHAT catalog
  - Skydex
  - arXiv
  - OpenAlex
  - Zenodo
  - NED
  - VSX via Skydex
  - ALeRCE
  result: Likely association with POINT-AGAPE 38613 (published in 2004). NED lists SSTSL2 J004451.95+413248.3 at 0.2″. An ALeRCE alert 8.2″ away is separate. The automated VSX search found no match within 20″. Direct VSX, TNS, SIMBAD and Gaia DR3 queries failed or were unavailable. ExoFOP yielded no usable ID. Literature searches by identifier and rounded coordinates are incomplete. No new-star claim.
reported_to: not yet
---

## Plain-language summary

In June 2012, Hubble saw a star in Andromeda down to a fifth of its old red light. Ten years later it looked just as faint. Two snapshots could easily suggest the star had faded for good. **In December 2012 the same spot was nearly ten times as bright as it had been in June.**

We think Hubble caught a giant star near the bottom of two different cycles. We could even use the older pictures to predict which months it would look bright years later.

## Introduction

We picked this position from a [search for large optical declines](https://skydex.org/hst-f814w-faders-infrared-219). A [2004 survey of Andromeda](https://arxiv.org/abs/astro-ph/0401374) had already recorded a variable with a roughly 328-day cycle nearby. Correcting a systematic offset using surrounding stars brings [POINT-AGAPE 38613](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J%2FMNRAS%2F351%2F1071%2Ftable23&Seq=38613) from 1.78″ to 0.25″ away.

## Methods

We fitted the timing using Hubble and 40 Pan-STARRS images through 2014. We carried it forward without adjusting the cycle length or timing of maximum light. We then compared it with 167 usable Zwicky Transient Facility images in 41 months from July 2018 through December 2024. This was a retrospective test. We already knew about the Hubble return.

## Results

The early fit favored 324 days. It placed the February 2022 Hubble visit near minimum. The median ground measurement was higher by 8.7 microjanskys in the predicted bright months than in the predicted faint months. Only 14 of 5,040 ways to rearrange seven observing seasons matched or beat the original correlation. A one-year cycle predicted poorly. Removing the Pan-STARRS i band also spoiled the prediction.

ZTF alone favored 316 days. The combined optical fit gave 322 days. A separate measurement of the change favored the Hubble star over its nearest competing infrared source, 0.79″ away.

## Discussion

A pulsating red giant is the best explanation we have. As its atmosphere cools, molecules can absorb much of the visible light. The colors measured through two molecule-sensitive filters resemble those of oxygen-rich giants. A patch of dust could contribute, and nearby stars complicate the infrared evidence. Spectra at high and low light could test for atmospheric motion and changes in absorption.

[Illustrated investigation](https://github.com/macrogrants/skydex/blob/main/findings/code/m31-hsc-31470216-pulsation/report.md) · [Timing and control tests](https://github.com/macrogrants/skydex/blob/main/findings/code/m31-hsc-31470216-pulsation/timing.md) · [Which star changed and could dust explain it?](https://github.com/macrogrants/skydex/blob/main/findings/code/m31-hsc-31470216-pulsation/atmosphere.md)
