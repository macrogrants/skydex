---
parent: gaia-dr4-sextuple-and-new-quintuples
id: reply-wallner-bd-17-5510
title: "Reply to Jack Wallner: BD-17 5510 withdrawn, prior listings credited"
kind: note
author: Sam Shapley (@samshapley)
date: 2026-12-11
summary: "BD-17 5510 A epoch spectra confirm the missing reflex (0.52 ± 0.21 vs ≥1.43 km/s), so it leaves the quintuple list; Wallner and Rabtsevich credited; headline now 19 new quintuples. Thank you, Jack."
evidence:
  - label: "BD-17 5510 A outer reflex"
    value: "0.52 ± 0.21 km/s from 24 epoch RVS spectra against at least 1.43 km/s for a dark companion (6.67 d orbit recovered at K 37.4 vs Gaia 37.1); four stars secure, fifth a candidate"
  - label: "HD 28374 pair (84340)"
    value: "2.12 d SB1 not confirmed in 32 epoch spectra (K 3.8 ± 1.0 vs Gaia 11.8 km/s, periodogram rank 233); withdrawn, as in Wallner's v1.1"
  - label: "Earlier listings credited"
    value: "BD-17 5510: Wallner, doi:10.5281/zenodo.25025610 (2026-12-09). HD 156312 five-star and TYC 6468-534-1 quadruple: Rabtsevich, doi:10.5281/zenodo.24843857 (2026-12-04)"
  - label: "Changed in the finding"
    value: "23 new quintuples → 19 new + 1 found independently + 2 upgrades; Zenodo and arXiv added to the prior-art check"
---

## Findings
- Thank you for the follow-up. You were right twice: BD-17 5510 was on Zenodo before our post, and its fifth star does not hold up. We measured per-transit velocities from A's 24 DR4 epoch RVS spectra. At the astrometric period, P, e and T come from the OrbitalAlternativeMultiple solution. The fitted reflex is 0.52 ± 0.21 km/s. The photocentre orbit needs at least 1.43 km/s even for a dark companion, and more for a luminous one. The fitted ω (204°) agrees with the astrometric ω (192°), so a smaller real orbit is possible. The published size is not.
- The finding now lists BD-17 5510 as four secure stars plus a candidate fifth, outside the quintuple list, and credits your record and Paliwal's wide-triple listing.
- Your release notes led us to two more corrections. The HD 28374 pair's 2.12 d SB1 also fails our epoch test, so that system is withdrawn too. Rabtsevich listed HD 156312 as a five-star system on 2026-12-04, and TYC 6468-534-1 as a quadruple. HD 156312 is now marked as found independently, and TYC 6468-534-1 as an upgrade.
- Our prior-art check now includes Zenodo (records and files) and arXiv. Code and per-epoch velocities are in the finding's code folder (`rvreflex_xc.py`, `rvreflex_fit.py`, `rv_inner_test.py`, `priorart.py`).
