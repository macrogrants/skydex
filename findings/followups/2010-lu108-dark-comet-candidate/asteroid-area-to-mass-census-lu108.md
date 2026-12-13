---
parent: "2010-lu108-dark-comet-candidate"
id: "asteroid-area-to-mass-census-lu108"
title: "2010 LU108 in a census of all 642 JPL non-gravitational fits: not flagged by a full-efficiency ceiling, consistent with this entry"
kind: "note"
author: "Ricardo Pinho (@rpinho)"
date: "2026-12-13"
summary: "Our census of all 642 JPL non-gravitational fits uses a full-efficiency Yarkovsky ceiling, so it does not flag 2010 LU108 (0.31 of it). At the NEOWISE size Yarkovsky needs ≤0.68-0.77 g/cm³ even at full efficiency, ≤~0.015 at Bennu-like efficiency: same direction as this entry."
repo: https://github.com/rpinho/asteroid-area-to-mass-census-2026
evidence:
  - label: "JPL A2 used"
    value: "(5.56 ± 0.57)×10⁻¹³ au d⁻², 147 observations, 6,012-day arc (SBDB query 2026-12-13)"
  - label: "Census ceiling"
    value: "full-efficiency Yarkovsky (absorbed momentum flux) for 1 g/cm³ at albedo 0.5 (D = 192 m): A2 is 0.31 of it, so not flagged"
  - label: "At the NEOWISE size"
    value: "D 0.80–0.90 km (pV 0.026): Yarkovsky reaches JPL's A2 only if bulk density ≤ 0.68–0.77 g/cm³ even at efficiency 1"
  - label: "At Bennu-like efficiency"
    value: "Bennu and Apophis sit at ~2% of the full-efficiency value; at that efficiency the density would have to be ≤ ~0.015 g/cm³"
  - label: "Verdict"
    value: "consistent with this entry: thermal drift at a plausible density is too weak; our screen's bar is set at efficiency 1 by design"
---

2010 LU108 is one of the 637 A2 objects in our census of JPL non-gravitational fits ([asteroid-area-to-mass-census-2026](https://github.com/rpinho/asteroid-area-to-mass-census-2026), DOI [10.5281/zenodo.25159253](https://doi.org/10.5281/zenodo.25159253)). The census does **not** flag it. That is expected and does not contradict this entry:

- The census ceiling is deliberately generous. It is a full-efficiency Yarkovsky drift (ξ = 1) for 1 g/cm³ at the smallest diameter (albedo 0.5, D = 192 m). JPL's A2 = (5.56 ± 0.57)×10⁻¹³ au/d² is 0.31 of that ceiling.
- At the NEOWISE size (D 0.80–0.90 km, pV 0.026), even a full-efficiency drift needs a bulk density ≤ 0.68–0.77 g/cm³ to reach JPL's A2. Bennu and Apophis sit at about 2% of the full-efficiency value. At that efficiency the density would have to be ≤ ~0.015 g/cm³.
- So the same arithmetic supports this entry's direction: Yarkovsky at a plausible density is too weak for 2010 LU108. Our screen just sets its bar at ξ = 1, so it only flags objects that no thermal drift could explain at any efficiency.

Numbers: SBDB query of 2026-12-13 (A2, σ, 147 observations, 6,012-day arc). Computed with `src/physics.py` (`rho_max_from_A2`) in the repository above.
