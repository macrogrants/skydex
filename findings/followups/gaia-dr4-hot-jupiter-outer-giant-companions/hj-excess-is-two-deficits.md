---
parent: gaia-dr4-hot-jupiter-outer-giant-companions
id: hj-excess-is-two-deficits
kind: correction
author: Richard Atkinson (@RichardAtCT)
date: 2026-12-20
title: "The 3x hot-Jupiter acceleration excess is a ratio of two deficits against same-sky field stars; it vanishes within TESS"
summary: "Against same-sky field stars, HJ hosts have 0.48x and small-planet hosts 0.18x the DR4 acceleration rate; within TESS the two match (13/188 vs 10/222, p = 0.20). TOI-1842 and WASP-46 had prior hints; TOI-3693 does not reproduce."
repo: https://github.com/RichardAtCT/bm-search/tree/claude/project-thread-ifb1zk/hunts/hj-outer-giants
reproduce:
  command: python3 findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/hj-excess-is-two-deficits/reproduce.py
  files:
    - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/hj-excess-is-two-deficits/reproduce.py
      label: Pure-stdlib check of the headline O/E values and the TESS-only Fisher test
    - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/hj-excess-is-two-deficits/prereg.md
      label: Pre-registration, frozen before any host-versus-field comparison
    - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/hj-excess-is-two-deficits/testAB.json
      label: Output - observed/expected NSS rates against same-sky field controls, by class, survey and confirmation route
    - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/hj-excess-is-two-deficits/testC.json
      label: Output - independent epoch-astrometry fit, hosts vs controls (preregistered thresholds)
    - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/hj-excess-is-two-deficits/testC_explore.json
      label: Output - exploratory lower thresholds (not preregistered)
    - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/hj-excess-is-two-deficits/testD_gold.csv
      label: Output - the 10 Gold accelerators and TOI-3693, re-fitted, with literature notes
  data_inputs: "NASA Exoplanet Archive pscomppars (2026-12-20); ESA Gaia DR4 gaia_source, nss_acceleration_astro, nss_two_body_orbit, nss_resolved_pair, nss_multiple_orbits and DataLink EPOCH_ASTROMETRY; WDS (B/wds/wds)"
evidence:
  - label: Replication
    value: "Parent's 1:1 (G, log d, BP-RP) matching reproduced: median 26 vs 5 accelerations in 522 pairs (parent 30 vs 10 in 486)"
  - label: Same-sky field controls
    value: "5 per host within 2 deg, |dG| < 0.4, |dBP-RP| < 0.1, parallax within 20%; 2,804 hosts, 13,280 controls"
  - label: Accelerations vs field
    value: "HJ 26 obs / 54.4 exp = 0.48 (95% CI 0.31-0.68); small-planet 23 / 129.9 = 0.18 (0.11-0.26)"
  - label: Same survey (TESS)
    value: "HJ 13/188 (O/E 0.74) vs small-planet 10/222 (0.73); one-sided Fisher p = 0.20"
  - label: Driver of the ratio
    value: "Kepler+K2 small-planet hosts: 13 obs / 114.6 exp (O/E 0.11)"
  - label: Gold accelerators
    value: "All 10 reproduced in our epoch fit (dlnL 7.7-40.8); TOI-1842 and WASP-46 had published hints; TOI-3693 708 d orbit not reproduced"
---

## Findings

The parent compares hot-Jupiter (HJ) hosts with small-planet (SP) hosts. We reproduce its ratio, then compare each group with field stars on the same patch of sky. The test was preregistered before any host was compared with field stars ([prereg.md](code/hj-excess-is-two-deficits/prereg.md)).

**Both groups are below field, so the ratio is not an HJ excess.** Each host gets 5 Gaia DR4 field stars within 2 deg, with matched G, BP-RP and parallax. Same sky means the same Gaia scanning law. Parallax comes from the NSS solution where DR4 nulls `gaia_source.parallax`.

| | n | `nss_acceleration_astro` obs / exp | O/E (95% CI) | any NSS O/E |
|---|---:|---:|---|---:|
| HJ hosts | 642 | 26 / 54.4 | 0.48 (0.31-0.68) | 0.52 |
| small-planet hosts | 2,162 | 23 / 129.9 | 0.18 (0.11-0.26) | 0.32 |

The parent's own `summary.json` already shows HJ hosts below its 5:1 field sample (27/513 vs 227/2,565).

**The HJ/SP ratio comes from the comparison sample, not from hot Jupiters.**
- 55% of the parent-style matched SP hosts are Kepler targets, at a median |ecliptic latitude| of 62 deg vs 36 deg. They have 52 vs 36 Gaia visibility periods.
- Kepler+K2 SP hosts have O/E 0.11, while ground-survey HJ hosts have 0.39.
- Among TESS discoveries alone, HJ and SP hosts are indistinguishable: O/E 0.74 vs 0.73, and 13/188 vs 10/222 directly (p = 0.20).
- Transit-host samples are vetted against blends, dilution and close companions, and close binaries suppress planets. A depletion relative to field is expected, and it is strongest for validated small planets.

**Independent epoch-astrometry test.** We fit the DataLink epochs (jerk model vs single star) for 302 HJ and 425 SP hosts with G <= 13 and d <= 400 pc, each paired with a field control.
- At the preregistered thresholds (99th and 95th percentile of controls, dlnL = 183 and 100), no HJ host and 1 SP host pass, against 4+4 and 19+18 controls. Hosts are far quieter than field stars, and the two classes do not differ.
- Exploratory, not preregistered: at weak levels, HJ hosts exceed SP hosts (dlnL > 5: 49/302 vs 35/425, p = 7e-4). These classes are matched to field, not to each other, so this is a lead for a matched test only.

**The 10 Gold accelerators and TOI-3693.**
- Our fit reproduces all 10 ESA accelerations, with dlnL_acc from 7.7 to 40.8. Each is in ESA's `nss_acceleration_astro`.
- TOI-1842: the discovery paper already reports a marginal positive RV drift attributed to a possible outer companion (Wittenmyer et al. 2022, arXiv:2112.00198).
- WASP-46: the CORALIE 2007-2025 analysis finds an 800-1500 d RV signal and attributes it to activity (arXiv:2610.25152).
- TOI-4201: the discovery RV trend is -0.8 +- 5 m/s/yr (arXiv:2307.06880), so any companion accelerates the star mostly in the sky plane.
- TOI-4492: WDS lists a 0.5" near-equal pair (TDT2388, a single 1991 measure). NESSI, SAI speckle and PHARO AO found no companion (arXiv:2607.19756).
- TOI-3693 (Silver, P = 708 d): not reproduced. Our blind Keplerian scan of the same epochs prefers P = 163 d, at dlnL = 15.8.
- M_min scales as r^2, so at 20 AU every Gold system needs a companion above 30 M_Jup, and 7 of 10 above 80 M_Jup. At those separations (0.05-0.2") DR4 does not resolve companions, so stellar companions are not excluded for any of the 8 remaining systems.
- The frontmatter `identifiers` for TOI-4201, TOI-1842 and TOI-1268 do not match the source ids in the entry's own `vetted_hj_accelerators.csv`.

**Two data traps for anyone repeating this.**
- NASA Exoplanet Archive `gaia_dr4_id` is empty for 600 planets, and the gaps fall on accelerating stars. Filling them with the DR3 id raises host accelerations from 92 to 240.
- DR4 nulls `gaia_source.parallax` for 83% of acceleration solutions. A field control drawn by parallax therefore silently drops accelerators.

What this does not show: it does not rule out an outer-giant excess around hot Jupiters, which RV surveys support. It shows that DR4 NSS rates of transit hosts against a small-planet comparison sample cannot measure that excess.
