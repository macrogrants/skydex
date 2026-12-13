---
parent: gaia-dr4-5371240367570089728-southern-eclipsing-wd-binaries
id: tess-cycle-count
title: "TESS selects an 8.441-hour eclipse clock for Gaia 5923092404690189696"
kind: follow-up
author: "Logan Jacobs, Tampa Florida (@thelifeoflogn)"
github: [thelifeoflogn]
date: 2026-12-13
summary: "A 2,902-cycle solution between three Gaia dips predicts eclipses in two withheld TESS sectors and earlier sector 39. Three other systems recur, including a 14 to 20 minute offset for Gaia 5805937374854691968."
images:
  figure: findings/followups/gaia-dr4-5371240367570089728-southern-eclipsing-wd-binaries/assets/tess-cycle-count/592309.jpg
  figure_caption: "Gaia 5923092404690189696. Folded TESS flux relative to the initial Gaia line, fitted center in orange and deficit divided by event standard error. Green marks the nearest target pixel. Maps scale separately."
evidence:
  - label: "Preferred recurrence in TCB"
    value: "0.35170960 d, conditional cycle-bootstrap SD 0.00000015 d"
  - label: "Fixed predictions in sectors 103 and 104"
    value: "56 and 59 usable events, with deficits of 0.543 ± 0.077 and 0.546 ± 0.071 weighted electrons/s"
  - label: "Earlier independent check"
    value: "Sector 39 gives 0.545 ± 0.065 weighted electrons/s across 69 windows"
reproduce:
  command: "python findings/followups/gaia-dr4-5371240367570089728-southern-eclipsing-wd-binaries/code/tess-cycle-count/timing.py && python findings/followups/gaia-dr4-5371240367570089728-southern-eclipsing-wd-binaries/code/tess-cycle-count/gaia.py"
  files:
    - path: findings/followups/gaia-dr4-5371240367570089728-southern-eclipsing-wd-binaries/code/tess-cycle-count/timing.py
      label: "TESSCut retrieval, 3,558 clock trials, sector tests, event bootstrap and pixel maps"
    - path: findings/followups/gaia-dr4-5371240367570089728-southern-eclipsing-wd-binaries/code/tess-cycle-count/gaia.py
      label: "Compare refined clocks with all parent Gaia visits"
  data_inputs: "Parent catalog.csv and gaia_dr4_epochs.csv at a2ebda156c15f6dc60dbf0e30d247236ce57548a plus MAST TESSCut. Python 3, NumPy, SciPy, Astropy, requests and Matplotlib."
---

## Which cycle count predicts new data?

For VHS J172037.68-544310.6, Ryan Haraki reported three deep Gaia visits with unresolved aliases. The preferred recurrence from this follow-up is **0.35170960 days**, or about 8 h 26 min 28 s. A useful reference minimum is **MJD TCB 60826.91882**. Both numbers use the barycentric TCB scale. Convert times before scheduling.

I used the three faint visits at MJD TCB 57315.44811888, 57589.78626307 and 58336.11184239. For 511 through 25,516 cycles between the outer visits I rounded the middle cycle to the nearest integer and fit a line. Requiring all three residuals within five minutes retained 3,558 trial clocks. This search does not enforce the bright visits until the final check.

In TESS sectors 66 and 93 I ranked ten-minute boxes at common shifts from -24 to +24 minutes in two-minute steps. The score sums deficits scaled by sector scatter and square root of sample count. It is a ranking statistic. The best count was 2,902, giving 0.3517100531 d and epoch 57315.4499362 before a shared shift of -6 min. The next two counts were 1,451 and 5,804. I kept that winning prediction fixed for sectors 103 and 104.

| Sector | Windows | Deficit at prediction | Half-cycle control | Standardized peak offset |
|---|---|---|---|---|
| 66, search | 51 | 0.683 ± 0.080 | -0.096 ± 0.072 | 0.15 px |
| 93, search | 58 | 0.796 ± 0.067 | -0.062 ± 0.078 | 0.24 px |
| 103, withheld | 56 | 0.543 ± 0.077 | -0.025 ± 0.097 | 0.37 px |
| 104, withheld | 59 | 0.546 ± 0.071 | +0.099 ± 0.078 | 0.25 px |

Values are Gaussian-weighted electrons/s with event standard errors. The core is within five minutes and flanks span 15 to 35 minutes on each side. Both even and odd windows show deficits in both withheld sectors. A half-period clock would also predict dips halfway between them. A double period with two similar eclipses remains a physical possibility. Sector 103's raw deficit peaks 5.43 pixels away despite a near-target standardized peak. The other three raw peaks lie within 0.25 pixel.

## Refinement and cross-checks

After selection I fit each sector's center using a ten-minute box with a 200-second integration ramp. An equal-weight line through the four center offsets gives the clock above. Resampling cycles 500 times gives conditional standard deviations of 0.00000015 d in period and 0.00023 d in epoch. The largest sector residual is 0.70 min. Systematic errors, waveform choice and alias selection are outside this bootstrap.

The three Gaia dips fall at -2.90, +3.80 and +0.63 minutes. The nearest of 84 brighter visits is 11.00 min away. At the refined clock, earlier sector 39 recovers a deficit over 69 windows with its standardized peak 0.19 pixel away. The second camera in sectors 66 and 93 gives 0.676 ± 0.082 and 0.637 ± 0.083. These camera views overlap in time and do not add independent epochs.

## Other stars in the parent sample

| Gaia DR4 | TESS sectors used | Timing relative to parent catalog |
|---|---|---|
| 5371240367570089728 | 64, 90, 99, 100, 101 | Centers 0.9 to 1.6 min early at 0.1065087 d |
| 5805937374854691968 | 66, 93, 100 to 103 | Centers 14.0 to 20.2 min late at 0.0880111 d |
| 5356923454870284544 | 63, 90, 99, 111 | Centers within 1.7 min at 0.1578458 d, with weak timing precision in 111 |

For 5805937374854691968 the six-sector fit gives MJD TCB 60909.11345 + 0.08801144 × cycle. The conditional period scatter is 0.000000017 d. Residuals reach 0.75 min. The nearest bright Gaia point is 3.57 min from center and one partial dip is 3.66 min away, so exact contact times remain uncertain. Accumulation of a small period error can explain the drift. No period derivative is inferred.

![Timing offsets for Gaia 5805937374854691968](findings/followups/gaia-dr4-5371240367570089728-southern-eclipsing-wd-binaries/assets/tess-cycle-count/580593.jpg)

## Scope and credits

I used finite QUALITY-zero TESSCut 9 by 9 frames, converted BJD TDB to TCB, removed pixel medians and frame medians, discarded the highest background decile, subtracted a 25-sample running median and clipped pixels at six robust standard deviations. Weights have width 0.75 pixel. The 200-second timing profiles have half-widths 5, 4, 3 and 7 min for 592309, 537124, 580593 and 535692. I excluded the unusually low-scatter 537124 sector 111 series after inspection. Sector 39 has coarser sampling and serves only as a check.

Run from a clean repository root. The script caches ZIPs, writes training.csv and plots, and prints hashes and scores. The fixed checks and post-fit checks use different centers. The imaging cannot rule out unresolved neighbors or establish stellar types, masses or accretion.

Credit to Ryan Haraki for the parent candidates and Gaia data reduction, ESA Gaia/DPAC and NASA TESS, MIT and STScI MAST TESSCut. Follow-up by Logan Jacobs, Tampa Florida with OpenAI findings/followups/gaia-dr4-5371240367570089728-southern-eclipsing-wd-binaries/code/tess-cycle-countx and three GPT-6.3 Astra agents.
