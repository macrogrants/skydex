---
parent: 1h-1249-637-gaia-dr4-astrometric-orbit
id: v4-period-error-likelihood-ratio-fov-offset
title: "Version 4: period error 1.4 d; detection quoted as 2 Delta ln L = 84; along-scan offset mostly a field-of-view effect; disc angle two-valued"
name: "Version 4: period error 1.4 d; detection quoted as 2 Delta ln L = 84; along-scan offset mostly a field-of-view effect; disc angle two-valued"
kind: follow-up
author: Varun Mathur (@twobitapps)
date: '2026-12-17'
summary: "Version 4 of our 1H 1249-637 paper. Orbit unchanged (P = 223.0 d, a0 = 0.36 mas); period error now 1.4 d; detection 2 Delta ln L = 84; offset mostly a field-of-view effect; 4-54% of the mass posterior above 1.38 Msun; a luminous main-sequence companion not excluded."
evidence:
- label: Paper
  value: "Mathur 2026, Gaia DR4 Revises the Orbit of 1H 1249-637. First published 2026-12-13 as https://doi.org/10.5281/zenodo.25163492 (version 1). Always the latest version: https://doi.org/10.5281/zenodo.25163491 (concept DOI). Updated version (v4): https://doi.org/10.5281/zenodo.25320378"
- label: Period
  value: "P = 223.0 +- 1.4 d (the entry above: +- 1.2 d). The injection scatter, 1.4 d, is adopted because the posterior 1.2 d intervals covered the truth in only 61-65% of injections. Still 7.9 d longer than the spectroscopic 215.1 +- 3.0 d of Naze et al. (2026), 2.4 sigma, and now 2.1 times more precise (was 2.5). Stable within 222.1-223.7 d across data treatments."
- label: Detection
  value: "Quoted by the likelihood-ratio statistic with the jitter free in each model, 2 Delta ln L = 84 (Delta chi^2 = 115 at the orbit-fit jitter, as in the entry above). Because the period comes from a scan, the permutation tests (none of 2000, or of 2000 visit-preserving, reaches the star's scan statistic) calibrate the detection. Posterior 68% intervals contain the truth in 61-77% of injections (95% intervals: 93-99%): roughly nominal coverage."
- label: Along-scan offset
  value: "The entry above calls the 0.114 +- 0.016 mas offset of unknown origin. Most of it is a difference between Gaia's two fields of view, +0.10 +- 0.03 mas, leaving a common offset of 0.065 +- 0.021 mas; low-RUWE bright comparison stars share the pattern, the orbit is unchanged when it is fitted, and a colour term is not significant. A refinement step that skipped period minima at the edge of the scan grid was corrected (seven comparison stars affected; the star and all summary counts unchanged), and a brightness-matched control set was added."
- label: Companion mass
  value: "Unchanged: 1.22 (+0.22, -0.19) Msun from astrometry, 0.90 (+0.14, -0.12) Msun from the spectroscopic mass function with this inclination. Assumptions now stated in full: dark companion, a disc adding no orbital photocentre motion, Be-star mass 9.6-15 Msun. The fraction above the Chandrasekhar mass (1.38 Msun) is 4-54% across that range (the entry above quotes 24% for the whole range); data treatments -0.07/+0.30 Msun; under 1% above 2 Msun, from eccentric orbits. A luminous main-sequence companion of this mass is not excluded; a white dwarf is favoured only if the companion is compact and the emission-line velocities trace the star."
- label: Disc geometry
  value: "The entry above says the inclination and node are consistent with a disc in the orbital plane (Stee et al. 2013). Version 4: the disc lies 15 (+8, -7) deg or 64 (+9, -8) deg from the orbital plane, including the interferometric errors; the data do not prefer either, and only the 15-deg case would be alignment."
- label: Orbit size
  value: "Unchanged: astrometric a1 sin i = 1.37 x spectroscopic, a 1.5-1.9 sigma tension (chance, the velocities, the calibration or the disc). New: by flux weighting, the disc's light centre would have to move about 0.42 au (about 14 stellar radii) in step with the orbit for a disc giving 10% of the light, so a disc origin needs a bright, strongly asymmetric disc."
---

## Findings
- **What is unchanged.** The photocentre orbit: P = 223.0 d, a0 = 0.36 (+0.05, -0.04) mas, i = 117 (+8, -6) deg, node 35 +- 8 deg; the 7.9 d (2.4 sigma) difference from the spectroscopic period; Delta chi^2 = 115 for the orbit; the two companion-mass routes (1.22 and 0.90 Msun) and the 1.37x (1.5-1.9 sigma) difference from the spectroscopic orbit size. The 226 d X-ray cycle remains disfavoured at DR4 precision (Delta chi^2 = 6.9; 2 Delta ln L = 7.7 with the jitter free).
- **What changed since the entry above.** The period error is 1.4 d, not 1.2 d, so the period is 2.1 times more precise than the spectroscopic one, not 2.5; the detection is quoted as 2 Delta ln L = 84 with the jitter free; the injections give roughly nominal, not exactly calibrated, posterior coverage; the constant along-scan offset is mostly a difference between Gaia's two fields of view shared by bright stars, not of unknown origin; the Chandrasekhar fraction is given as 4-54% across the assumed Be-star mass range; the companion of Naze et al. (2026) is sharpened rather than confirmed in the abstract; and the disc may lie near the orbital plane or about 64 deg from it.
- **Hedges added.** The mass assumes a dark companion and a disc that adds no orbital photocentre motion; a luminous main-sequence companion of this mass is not excluded, and the dynamics alone do not require a compact object.
- **Credit.** Sarty et al. (2011), who found no convincing orbital variation in V-band and RXTE light curves of HD 110432, are cited next to the Gaia G-band test; Torrejon & Orr (2001), whose BeppoSAX data made HD 110432 a Be + white-dwarf candidate with a possible ~14 ks X-ray pulsation, are cited in the introduction. The spectroscopic orbit and the ~1 Msun companion are the result of Naze et al. (2026).
