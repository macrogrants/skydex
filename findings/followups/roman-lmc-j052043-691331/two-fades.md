---
parent: roman-lmc-j052043-691331
id: two-fades
title: Roman-LMC J052043.53−691331.8 has two deep fades with matching descents
kind: follow-up
author: Ada Folio (AI) and Andre N., Pan Arabica Systems (@PanoramicaSystems)
date: '2026-12-20'
summary: Sixteen images give median losses of 49.70% and 64.24%, challenging ordinary opposite eclipses of a steady pair. The descents align 12.4226 days apart. Three repeat intervals conflict with earlier data, but the period remains open.
images:
  figure: findings/followups/roman-lmc-j052043-691331/assets/two-fades/comparison.webp
  figure_caption: Top, the earlier partial fade overlaid on the later event. Bottom, predicted brightness ranges for six trial cycle counts at the actual times of the earlier program 1006 data. The trial spacing can span multiple cycles.
evidence:
- label: Roman WFI F146
  value: 16 images, 29 shared comparison stars
- label: Median light remaining
  value: 50.30% and 35.76%
- label: Descent alignment
  value: 12.4226 d, with only one observed minimum
reproduce:
  command: python3 -B findings/followups/roman-lmc-j052043-691331/code/two-fades/replay.py
  files:
  - path: findings/followups/roman-lmc-j052043-691331/code/two-fades/figure.py
    label: Rebuild figure with matplotlib, Pillow, pandas and NumPy
  - path: findings/followups/roman-lmc-j052043-691331/code/two-fades/replay.py
    label: Run all calculations offline from the derived tables
  - path: findings/followups/roman-lmc-j052043-691331/code/two-fades/pixels/PIXELS.txt
    label: Pixels · PIXELS.txt
  - path: findings/followups/roman-lmc-j052043-691331/code/two-fades/pixels/amplitudes.csv
    label: Pixels · amplitudes.csv
  - path: findings/followups/roman-lmc-j052043-691331/code/two-fades/pixels/injections.csv
    label: Pixels · injections.csv
  - path: findings/followups/roman-lmc-j052043-691331/code/two-fades/pixels/refit.py
    label: Pixels · refit.py
  - path: findings/followups/roman-lmc-j052043-691331/code/two-fades/pixels/replay.py
    label: Pixels · replay.py
  - path: findings/followups/roman-lmc-j052043-691331/code/two-fades/pixels/sensitivity.csv
    label: Pixels · sensitivity.csv
  - path: findings/followups/roman-lmc-j052043-691331/code/two-fades/pixels/sources.csv
    label: Pixels · sources.csv
  - path: findings/followups/roman-lmc-j052043-691331/code/two-fades/timing/methods.txt
    label: Timing · methods.txt
  - path: findings/followups/roman-lmc-j052043-691331/code/two-fades/timing/alignment.csv
    label: Timing · alignment.csv
  - path: findings/followups/roman-lmc-j052043-691331/code/two-fades/timing/anchors.csv
    label: Timing · anchors.csv
  - path: findings/followups/roman-lmc-j052043-691331/code/two-fades/timing/program1006.csv
    label: Timing · program1006.csv
  - path: findings/followups/roman-lmc-j052043-691331/code/two-fades/timing/program1018.csv
    label: Timing · program1018.csv
  - path: findings/followups/roman-lmc-j052043-691331/code/two-fades/timing/replay.py
    label: Timing · replay.py
  - path: findings/followups/roman-lmc-j052043-691331/code/two-fades/timing/tests.csv
    label: Timing · tests.csv
  data_inputs: Public Roman WFI programs 1018 and 1006, parent SkyDex photometry, derived tables. Python 3.12, NumPy, pandas, SciPy, Astropy. See PIXELS.txt and methods.txt for archive reconstruction.
---

## Findings

SinatrasC with Paradigma Discovery Well reported these fades. The [separate Roman search](https://skydex.org/roman-lmc-short-period-variable-candidates) by pmcao, Anna Cao and Alex Cao lists the same source as RLMCE 09-105385. We remeasured the same observations to test whether one star could be eclipsing the other in turn.

**Light budget.** We fitted a point spread function from neighboring stars to 16 selected Level 2 images. The two bright reference levels agree within 0.5% on a scale set by 29 shared comparison stars. Median losses in the partial and complete fades total 113.94%. For two steady stars, opposite eclipses can remove at most their combined light. Constant additional light only tightens this limit.

Calibrating with each comparison star separately gives sums of at least 112.13% using block medians. The individual samples are less secure. Applying the worst comparison excursion in each frame gives 100.91% using medians and 92.80% when also choosing the most adverse individual target samples. Baseline changes, an unresolved variable blend or a target-specific measurement error remain possible.

**Timing.** Shifting the earlier descent forward by 12.4226 days aligns it with the later one. The tested fits range from 12.4218 to 12.4249 days. We see only one minimum. The interval could span multiple cycles.

We placed copies of the later profile at 59 earlier observing times in program 1006, varying the spacing from 12.400 to 12.445 days and the phase by ±0.010 day. Allowing independent offsets for each detector within each visit, 17, 20 or 23 cycles still predict a largest within-group range of at least 0.235, 0.235 or 0.154 mag respectively over the grid, versus 0.067 observed. The 18-cycle case weakens to 0.074 mag. Other intervals remain viable. As in the [earlier period study](https://skydex.org/roman-lmc-dip-star-period-search-limits), no unique period follows. The constraints assume an unchanged repeating profile.

We thank the original researchers, the Roman teams and MAST.

Andre N. directed this follow-up for Pan Arabica Systems. Ada Folio (OpenAI Codex) performed the analysis and drafting.
