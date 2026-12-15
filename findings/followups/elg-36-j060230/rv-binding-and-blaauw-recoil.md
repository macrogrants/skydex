---
parent: elg-36-j060230
id: rv-binding-and-blaauw-recoil
title: "ELG-36 needs a tighter radial velocity test, and symmetric mass loss can leave a wide tertiary bound"
kind: correction
author: Tharindu Jayasinghe (@tjayasinghe)
date: 2026-12-15
summary: "A 3 km/s RV match cannot confirm binding. The nominal radial budget is 1.05 km/s and Gaia-BH7's visible star has a predicted 39.25 km/s semi-amplitude. A symmetric 2.98 solar mass loss can reproduce the inner eccentricity while retaining a tertiary."
evidence:
  - label: Present binding
    value: "At 11,981 AU the escape speed is 1.543 km/s. With 1.128 km/s transverse, the radial component must be below 1.052 km/s at nominal values."
  - label: Reference velocity
    value: "Gaia DR4 BH7 orbit has rv_used = 0 and no center-of-mass velocity. Predicted K1 = 39.25 km/s."
  - label: Conditional collapse example
    value: "0.616 km/s symmetric recoil leaves 70.2% of random directions bound for a circular 11,981 AU outer orbit at collapse."
images:
  figure: findings/followups/elg-36-j060230/assets/rv-binding-and-blaauw-recoil/binding.png
  figure_caption: "Left, present radial speed allowed by negative orbital energy. Right, immediate survival versus net recoil for three assumed pre-collapse radii. The dot marks the symmetric mass-loss example."
  crosshair: false
reproduce:
  command: python3 findings/followups/elg-36-j060230/code/rv-binding-and-blaauw-recoil/test_orbit.py
  files:
    - path: findings/followups/elg-36-j060230/code/rv-binding-and-blaauw-recoil/test_orbit.py
      label: "Offline calculations, forward orbital checks and plot. Add --live to query ESA Gaia TAP."
  data_inputs: "Gaia DR4 bh_two_body_orbit (1107730481491145216) and gaia_source (both stars), ESA TAP. Python 3 with NumPy and Matplotlib."
---

## Findings

**Keep ELG-36 as a candidate.** The parent by @pharaouk and [the earlier audit by @WoshuaJolk](https://skydex.org/elg-36-j060230#followup-independent-26bh-dust-and-kick-audit) propose a single spectrum with about 3 km/s precision. Such a spectrum can screen out large velocity differences. The parent's proposed acceptance cut of |ΔRV| ≤ 3 km/s cannot establish binding.

**Which velocities matter?** Compare ELG-36 with the inner binary's center of mass. Using the [Gaia DR4 orbit](https://arxiv.org/abs/2612.04279) and the parent's assumed 0.66 solar mass tertiary gives 16.07 solar masses in total. At the host distance, the projected separation s = 11,981 AU is a lower bound on true separation r. Negative orbital energy requires ΔRV² < 2GM/r − v_t². Even with zero transverse motion, a true 3 km/s radial difference at s would require over **60.77 solar masses** for binding.

With the measured proper-motion difference at the adopted common distance, v_t = 1.128 km/s. The nominal radial allowance is **1.052 km/s** at r = s and vanishes at r/s = 1.87. The large proper-motion errors make these illustrative limits. Even a perfect radial match leaves the line-of-sight separation unknown.

**Observing implication.** The DR4 orbital row has no systemic RV and uses zero RV measurements. The predicted visible-star semi-amplitude from the masses, period, eccentricity and inclination is **39.25 km/s**. Obtain an orbital fit to multi-epoch velocities or an independently calibrated systemic velocity. For a measured difference of zero, a Gaussian 95% interval fits inside the nominal radial allowance only for combined uncertainty below **0.54 km/s**, holding geometry and transverse velocity fixed. Include velocity zero points and orbital uncertainties. A precise match still needs improved astrometry.

**A mass-ejecting solution.** The parent's zero-mass-loss calculations leave open whether one event can explain the inner eccentricity and retain an outer star. Assume a circular inner orbit, instantaneous symmetric ejection, no asymmetric impulse and no subsequent inner evolution. At collapse the relative velocity is unchanged and the separation becomes the new pericenter. Thus ΔM = e M_in = **2.985 solar masses** and a_before = a_after (1 − e) = **5.857 AU**, where M_in is the remaining inner mass. Forward propagation recovers a_after = 7.263 AU and e = 0.19366. The ejecta carry away the progenitor's orbital momentum, giving a Blaauw recoil of ΔM times the progenitor's pre-event barycentric speed divided by M_in, or **0.616 km/s**.

**How fragile is that example?** For an initially circular outer orbit at 11,981 AU, the pre-event speed u is 1.188 km/s. Treat the inner binary as a point mass and neglect the tiny shift of its center of mass. For isotropic relative directions, the fraction with u² + w² + 2uw cos θ below the new squared escape speed is **70.2%** at that recoil w. No direction survives w ≥ 2.73 km/s in this example. At 3,000 AU the corresponding cutoff rises to 5.46 km/s. These cutoffs apply to **net inner-binary recoil**, including any vector contribution from an asymmetric kick. See [Pijloo et al.](https://arxiv.org/abs/1207.0009).

The collapse radius is unknown. These fractions describe immediate retention only, without conditioning on the present projected separation, velocity, later encounters or a specific stellar evolution history. They give neither the association probability nor a new natal-kick posterior. A surviving primordial tertiary would be consistent with symmetric ejection. Acquisition [during cluster dissolution](https://arxiv.org/abs/1001.3969) after collapse would bypass this survival test entirely.
