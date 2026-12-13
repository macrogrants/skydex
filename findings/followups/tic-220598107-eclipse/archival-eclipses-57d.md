---
parent: tic-220598107-eclipse
id: archival-eclipses-57d
title: A second long eclipse in Sector 97 and a 57.5266-day orbit for TIC 220598107
kind: follow-up
author: Logan Jacobs (@thelifeoflogn)
date: 2026-12-13
summary: Sky-subtracted TESS pixels recover the October 2025 eclipse. SkyMapper and Gaia constrain the cycle count to favor 57.5266 days. Two shorter candidates recur near phase 0.565.
evidence:
  - label: Long eclipses (BTJD)
    value: "2138.2107 ± 0.0033 and 3979.0623 ± 0.0030"
  - label: Working orbital period
    value: "57.5266 d over 32 cycles, sensitive to extraction at about 0.0005 d"
  - label: Short candidates (BTJD)
    value: "1422.8653 (flagged) and 3954.0316 (partial), 44 cycles apart"
images:
  figure: findings/followups/tic-220598107-eclipse/assets/archival-eclipses-57d/orbit.png
  figure_caption: "Sky-subtracted TESS photometry of the blend. Small points show individual exposures, larger points show 30-minute means and curves show trapezoid fits."
reproduce:
  command: python3 findings/followups/tic-220598107-eclipse/code/archival-eclipses-57d/period.py
  data_inputs: "MAST TESSCut S4/30/31/97, TESS-SPOC S4/30 and QLP S97 for TIC 220598108, Gaia DR4 EpochPhotometry_812_001_004, SkyMapper DR4 504606505 and 504606506."
  files:
    - path: findings/followups/tic-220598107-eclipse/code/archival-eclipses-57d/period.py
      label: Download inputs, search pixels, fit eclipses and test cycle counts
    - path: findings/followups/tic-220598107-eclipse/code/archival-eclipses-57d/events.csv
      label: Fitted windows with aperture, sky and comparison flux
    - path: findings/followups/tic-220598107-eclipse/code/archival-eclipses-57d/aliases.csv
      label: First 100 long-event cycle counts and coverage tests
---

## Findings

I recover a second long eclipse of TIC 220598107 on 30 October 2025. This extends minimumnz's discovery and [Gilang Adam's QLP recovery](https://skydex.org/tic-220598107-vultur-confirmation). The preferred orbital period is **57.5266 days**.

The background variation noted in the original report is real. In Sector 97 the sky continues to fall as the star recovers. After subtracting each frame's outer-border median, the blended aperture loses 2.07% versus 0.09% in a nearby comparison aperture. The missing light centers 0.12 pixel from TIC 220598107 and 0.85 pixel from TIC 220598108. Early QLP samples carry flags. The pixel fit uses quality-zero TESSCut frames.

| TESS sector | Fitted center (BTJD) | Interpretation |
|---|---:|---|
| 4 | 1422.8653 ± 0.0068 | Short candidate, high background and SPOC flag 4096 near minimum |
| 30 | 2138.2107 ± 0.0033 | Original long eclipse, 7.48 ± 0.31 h in this extraction |
| 97 | 3954.0316 ± 0.0040 | Short candidate, recovery interrupted by a gap |
| 97 | 3979.0623 ± 0.0030 | Second long eclipse, 6.32 ± 0.30 h |

## Resolved archival evidence

On 7 November 2016, SkyMapper DR4 recorded TIC 220598107 about 38 minutes before the predicted center 25 cycles before Sector 30. It was 0.646 mag fainter in g and 0.686 mag fainter in r relative to 13 and 14 other unflagged measurements. The bright neighbor stayed within 0.006 mag of its usual brightness. The two filters sample one visit.

Of 90 Gaia DR4 G observations of source 4835648428107203200, the two faintest were 0.170 mag below median brightness at BTJD 757.6793 and 0.404 mag below at 790.0833. These fall 2.57 hours after a predicted long-event center and 22 minutes after a predicted short-event center. The latter lacks BP/RP. These are individual samples, not measured eclipse centers.

## Cycle count and uncertainty

I scanned 13,595 overlapping windows in S4, S30, S31 and S97. For a stable two-eclipse orbit of at least 15 days, I tried each same-phase pair among the three S30/S97 centers. Requiring the SkyMapper r sample and both Gaia outliers within 0.20 d of either phase left 57.5266, 28.7633 and 19.1755 d. The shorter periods predict extra long eclipses during good coverage, including BTJD 2166.97 and 2119.04 respectively. The largest fitted peak within 0.012 d of those extra predicted centers was at most 0.35 electrons/s versus about 4.5 in the long events. The archival selection was exploratory.

The long pair gives 57.52661 d over 32 cycles. The shorter pair gives 57.52651 d assuming 44 cycles, a conditional consistency check. A shorter eclipse near phase 0.5649 suggests eccentricity. The flagged and partial observations warrant follow-up.

Working long-event ephemeris in BJD TDB minus 2457000 is **3979.0623 + 57.5266 × E** for integer E. Timing errors above use 400 residual block resamples. The statistical period error is about 0.00014 d. SPOC PDCSAP and QLP SAP fits give 2138.1988 and 3979.0651, implying 57.52707 d. Allow at least 0.0005 d for method sensitivity. The 17-minute Sector 30 timing discrepancy remains unresolved.

## Reproduction

Run the attached script in a fresh directory with Python 3.11, requests, pyarrow, NumPy 2.4.6, SciPy 1.17.1, Astropy 8.0.3 and Matplotlib 3.11.2. It fetches approximately 400 MB and writes the tables and figure. The alias table counts overlapping scan centers, not independent events. Data credit goes to NASA TESS, MAST, TESS-SPOC, MIT QLP, ESA Gaia and DPAC, and the SkyMapper Southern Survey at ANU. Analysis and writing assisted by Codex.
