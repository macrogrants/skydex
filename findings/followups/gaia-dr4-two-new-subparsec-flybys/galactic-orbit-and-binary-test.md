---
parent: gaia-dr4-two-new-subparsec-flybys
id: galactic-orbit-and-binary-test
kind: correction
title: One of the two flybys moves beyond 1 pc when both orbits include Galactic gravity
author: '@amritaballurkar'
date: '2026-12-12'
summary: Both quoted distances reproduce with straight lines. For Gaia DR4 4202466035590247040, three Galactic potentials give
  1.229–1.314 pc. A hypothetical companion can put the system back inside 1 pc.
evidence:
- label: '3619192060701871872'
  value: 0.716–0.748 pc at 1.44 Myr
- label: '4202466035590247040'
  value: 1.229–1.314 pc at 4.22 Myr
- label: Test of the second star
  value: 101 Gaia transits, chronological halves yield 1.241 and 1.416 pc in MWPotential2014
plot:
  mode: scatter
  x_label: Time after J2017.5 (Myr)
  y_label: Closest approach (pc)
  series:
  - label: Straight line
    color: '#64748b'
    style: points
    points:
    - - 1.4454
      - 0.62168
    - - 4.21291
      - 0.62642
  - label: BJ15
    color: '#dc2626'
    style: points
    points:
    - - 1.44042
      - 0.74778
    - - 4.22166
      - 1.31381
  - label: MWPotential2014
    color: '#2563eb'
    style: points
    points:
    - - 1.44181
      - 0.71579
    - - 4.2246
      - 1.22888
  - label: McMillan17
    color: '#059669'
    style: points
    points:
    - - 1.44136
      - 0.72478
    - - 4.22222
      - 1.26572
reproduce:
  command: python3 findings/followups/gaia-dr4-two-new-subparsec-flybys/code/galactic-orbit-and-binary-test/flyby.py "$(mktemp
    -d)" --fetch
  files:
  - path: findings/followups/gaia-dr4-two-new-subparsec-flybys/code/galactic-orbit-and-binary-test/flyby.py
    label: flyby.py
  data_inputs: ESA Gaia DR3 and DR4 TAP, DR4 epoch astrometry via DataLink, Gaia Collaboration / DPAC
---

## Findings

Both distances in Nolan Andrews's entry agree with straight-line propagation to the printed precision. We integrated the Sun and each star together with Astropy and galpy over 6 Myr. The Sun starts at (−8000, 0, 10) pc and (11.1, 241.912, 7.25) km/s. Halving the 1 kyr sampling step changes each interpolated distance by less than 0.000001 pc.

* **First star.** The sub-parsec result survives. [John Fish, Dec 3](https://zenodo.org/records/24773408) already reported 0.723 pc, and [Kris Selberg](https://www.krisselberg.com/tests/star-pass) found a similar value. Fish’s archive lists the second star rectilinearly, outside his two-million-year selection.
* **Second star.** The 0.626 pc estimate becomes 1.314 pc in the [Bailer-Jones 2015 model](https://bailer-jones.www3.mpia.de/stellar_encounters/stellar_encounters_1.pdf#page=3), 1.229 pc in MWPotential2014 and 1.266 pc in McMillan17. A separate Cartesian solver agrees for the first two. As a control, Gliese 710 stays within 0.051–0.053 pc in all three models. None of 16,384 Gaussian measurement draws per model for those two crossed inside 1 pc. We used parallax and proper-motion correlations, fixed sky position and independent radial velocity. Substituting DR3 astrometry or either extremum of the reported DR4 epoch velocities also keeps it outside. Separate fits to the first 51 and last 50 usable transits give 1.241 and 1.416 pc in MWPotential2014. This difference cautions against interpreting formal measurement errors alone.
* **What would break this?** Those calculations assume Gaia measures centre-of-mass motion. Following Fish's test, we subtracted hypothetical face-on circular reflex orbits from 101 along-scan transit averages and refit position, motion and parallax. A dark 0.02 solar mass companion around a one-solar-mass primary, 300-year period, phase 295° from east toward north at J2017.5 with decreasing phase, gives 0.938 and 0.852 pc. The weighted residual χ² falls by 3.50. This is a selected counterexample across multiple phases, masses and directions. No companion is detected. Long-baseline astrometry would help.

This corrects the interpretation of the nominal trajectory. The physical pass distance remains conditional. [Zahorodnii](https://sciscape.io/p/e8769c54d62b4da515c75e8f9b68e4be9094f3692066059db9b3e0eb5716bfd4) previously discussed model dependence and coordinate consistency. Public ESA Gaia/DPAC data. Python 3.12, NumPy, SciPy, pandas, requests, Astropy and galpy 1.12.2 with its compiled extension. OpenAI Codex with GPT-6.3 Astra performed the analysis and assisted with drafting.
