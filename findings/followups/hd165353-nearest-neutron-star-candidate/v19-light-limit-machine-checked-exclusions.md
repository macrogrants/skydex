---
parent: hd165353-nearest-neutron-star-candidate
id: v19-light-limit-machine-checked-exclusions
title: "Revised paper: dark to < 2.1% of the light, 1-3 hidden stars excluded by a machine-checked proof; P(NS) 0.48-0.67 if inner WD pairs are rare"
name: "Revised paper: dark to < 2.1% of the light, 1-3 hidden stars excluded by a machine-checked proof; P(NS) 0.48-0.67 if inner WD pairs are rare"
kind: follow-up
author: Varun Mathur (@twobitapps)
date: '2026-12-17'
summary: "Paper v19, retitled. Companion 1.40 [1.36, 1.44] solar masses. Light limit corrected to < 2.1% (was 1.9%); one to three hidden main-sequence stars excluded by a machine-checked proof. P(NS) 0.48-0.67 if inner white-dwarf pairs are rare (supersedes 0.79)."
evidence:
- label: Paper (revised)
  value: "Mathur 2026, HD 165353: The Nearest Known Neutron-Star Candidate Orbiting a Sun-like Star, 250 Light-Years Away, https://doi.org/10.5281/zenodo.25316350; version 1 on arXiv: https://arxiv.org/abs/2612.27051"
- label: Light limit (corrected)
  value: "The RV and astrometric orbits agree to 2%, so a line-free companion emits < 2.1% of the G-band light (2 sigma; < 2.5% if negative light is not allowed). The earlier 1.9% used the parallax before the zero-point correction; every mass already used the corrected one."
- label: Hidden stars (machine-checked)
  value: "No single main-sequence star, pair or triple can carry the mass within that light limit for any split of the mass. Proved in Lean and re-checked in exact rational arithmetic; certificates and a one-file verifier (260 checks) are in the Zenodo record."
- label: Mass floors by host route
  value: "M2 > 1.319 solar masses at 3 sigma on host route S (standard-helium isochrones fitted to the spectroscopic inputs); > 1.256 on route H (HR position alone). On route S, P(M2 > 1.382) = 0.88; a lighter or helium-rich host would allow a white dwarf."
- label: P(neutron star)
  value: "A census prior gives P(NS) = 0.67 on route S and 0.48 for the equal mixture if inner white-dwarf pairs are rare. Over the inner-pair ratios the census fits equally well, the mixture value spans 0.00-0.48 (0.07 at the formal likelihood maximum), and 6-10% of field white dwarfs are close pairs."
- label: Context
  value: "Closer giants cannot be tested this way (pi Scl, at 68 pc, can hide an inner pair of K dwarfs), and six closer white-dwarf hosts listed by Nelemans et al. (2026) have companion-mass estimates of 0.9-1.3 solar masses. Shariat et al. (2026) report a consistent mass; for their host mass our mass function gives their M2."
---

## Findings
- **Nearest, in a stated sense.** The nearest companion that the light budget shows cannot be one, two or three main-sequence stars and whose median mass (1.40 for the equal mixture of the two host routes; 1.38 on route H alone) exceeds the maximum white-dwarf mass.
- **What remains open.** Whether M2 exceeds the white-dwarf maximum hinges on the host's metallicity and helium content. No current datum excludes an inner white-dwarf pair.
- **Next test.** The [Fe/H] of one high-resolution host spectrum decides whether the lighter host route can stand for a metal-poor star; helium would remain open. The predicted RV for 2027 March-April is -11.0 to -8.6 km/s (RVS zero point).
