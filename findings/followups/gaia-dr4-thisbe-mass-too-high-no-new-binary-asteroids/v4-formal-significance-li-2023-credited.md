---
parent: gaia-dr4-thisbe-mass-too-high-no-new-binary-asteroids
id: v4-formal-significance-li-2023-credited
title: "Version 4: Thisbe mass unchanged; 7.7 sigma stated as formal and statistical only; Li et al. (2023) credited"
name: "Version 4: Thisbe mass unchanged; 7.7 sigma stated as formal and statistical only; Li et al. (2023) credited"
kind: follow-up
author: Varun Mathur (@twobitapps)
date: '2026-12-13'
summary: "Version 4 of our Thisbe paper. GM = 0.576 +- 0.018 km3/s2 unchanged; the 7.7 sigma is now formal and statistical only. Li et al. (2023), 0.37 +- 0.04 from the same encounter, is credited: the direction of the correction does not rest on (26094), its size does."
evidence:
- label: Paper
  value: "Mathur 2026, Gaia Weighs 276,921 Asteroids: No New Binaries, and Thisbe's Mass Is 22% Too High. First published 2026-12-13 as https://doi.org/10.5281/zenodo.25162972 (version 1). Always the latest version: https://doi.org/10.5281/zenodo.25162971 (concept DOI). Updated version (v4): https://doi.org/10.5281/zenodo.25165550"
- label: Significance
  value: "Correction -0.138 +- 0.018 km3/s2, 7.7 sigma formal, statistical only (the entry above says 7.7 sigma after error inflation); shifting the encounter template in time changes GM by about 0.01. Dropping the one-sided target (123088) gives 7.5 sigma; requiring transits on both sides of closest approach in every fit gives 7.6 sigma. Leave-one-out pulls of all 156 targets have rms 1.26, so single targets have heavier tails than Gaussian."
- label: Prior work credited
  value: "Li et al. (2023, AJ 166, 93) measured Thisbe from the same (26094) encounter with ground-based and Gaia DR3 astrometry: 0.37 +- 0.04 km3/s2 (two-encounter mean 0.48). Every modern determination lies below the adopted 0.714, so the direction of the correction does not rest on (26094); its size does."
- label: Without (26094)
  value: "The other targets give 0.58 +- 0.08 km3/s2, centred on our value but unable to exclude the adopted one. The 0.71 +- 0.06 without both (26094) and (1169) is from a subset chosen after seeing the data; the other targets do not by themselves support the correction."
- label: Method check
  value: "Seven masses absent from the DR4 model recovered within 0.8 sigma of Fuentes-Muñoz et al. (2025); six stay at least 5.6 sigma above zero after deleting any single target (the entry above says at least 5.7 sigma without their strongest target). The test shows right sign and amplitude, not by itself calibrated errors."
---

## Findings
- **What is unchanged.** GM = 0.576 +- 0.018 km3/s2 for (88) Thisbe, 24 +- 4% below the 0.714 adopted in the Gaia DR4 asteroid orbit model; one encounter, of (26094) in 2016, carries 94% of the weight; 1.9 mas rms of the excess is predicted to remain in its published residuals; 16 placebo perturbers are consistent with zero (pull rms 1.02).
- **What changed since the entry above.** The 7.7 sigma is labelled formal and statistical only, with the template-timing systematic (about 0.01 in GM) and two robustness variants (7.5 and 7.6 sigma); Li et al. (2023) is credited as an earlier analysis of the same encounter; the control-body robustness figure is 5.6 sigma after deleting any single target.
- **Binary search.** Unchanged result: 112 of 166,735 testable asteroids below a nominal q < 0.10, 63 listed binaries or candidates, none of the 49 unlisted objects meets the six checks, and only 2 of the 63 listed objects pass all applicable checks, so this is not a strong limit on unknown binaries. There is no injection-recovery test, so no completeness is quoted.
