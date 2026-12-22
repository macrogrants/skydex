---
id: brundibar-six-asteroid-association
name: Six closely linked orbits near (79354) Brundibar
short_description: Six asteroids stand apart from their neighbors. Which five line up best depends on how their orbits are modeled.
claim: Six known asteroids form an isolated candidate association near 2.311 au, and the best-fitting subset of five changes across dynamical models.
claim_type: candidate association
kind: Main-belt asteroid group
uat:
- Main belt asteroids
- Asteroid dynamics
- Orbital elements
moving: true
discoverer: Eric Zhong (@zhongeric)
discovered_date: '2026-12-21'
viewer: figure
images:
  figure: findings/assets/brundibar-six-asteroid-association/comparison.png
  figure_caption: Best alignment of all six orbits and each group of five. A lower spread means closer angular alignment.
identifiers:
- (79354) Brundibar
- 1997 BB
- 1997 CS1
- 1999 TQ193
- (194579)
- 2001 XX101
- (533837)
- 2014 OJ299
- (541175)
- 2011 AU83
- 2011 AQ32
- (642334)
- 2005 QF120
- (824553)
- 2017 BQ94
summary_rows:
- label: Six link at
  value: 4.73 / 4.42 m/s
- label: Next orbit
  value: 42.98 / 50.98 m/s
- label: Catalog order
  value: AstDyS / Proper24
reproduce:
  command: python3 findings/code/brundibar-six-asteroid-association/check.py
  files:
  - path: findings/code/brundibar-six-asteroid-association/AstDyS.csv
    label: AstDyS.csv
  - path: findings/code/brundibar-six-asteroid-association/AstDyS_comparison.csv
    label: AstDyS_comparison.csv
  - path: findings/code/brundibar-six-asteroid-association/PDS.csv
    label: PDS.csv
  - path: findings/code/brundibar-six-asteroid-association/PDS_comparison.csv
    label: PDS_comparison.csv
  - path: findings/code/brundibar-six-asteroid-association/README.md
    label: Methods, sources and rerun instructions
  - path: findings/code/brundibar-six-asteroid-association/angles_base12.csv
    label: angles_base12.csv
  - path: findings/code/brundibar-six-asteroid-association/angles_cv10.csv
    label: angles_cv10.csv
  - path: findings/code/brundibar-six-asteroid-association/angles_cv12.csv
    label: angles_cv12.csv
  - path: findings/code/brundibar-six-asteroid-association/angles_cv8.csv
    label: angles_cv8.csv
  - path: findings/code/brundibar-six-asteroid-association/angles_hyb12.csv
    label: angles_hyb12.csv
  - path: findings/code/brundibar-six-asteroid-association/angles_rev12.csv
    label: angles_rev12.csv
  - path: findings/code/brundibar-six-asteroid-association/angles_step10.csv
    label: angles_step10.csv
  - path: findings/code/brundibar-six-asteroid-association/astdys_family_status.csv
    label: astdys_family_status.csv
  - path: findings/code/brundibar-six-asteroid-association/blocks.csv
    label: blocks.csv
  - path: findings/code/brundibar-six-asteroid-association/check.py
    label: Run the offline numerical checks
  - path: findings/code/brundibar-six-asteroid-association/combined.csv
    label: combined.csv
  - path: findings/code/brundibar-six-asteroid-association/combined.py
    label: combined.py
  - path: findings/code/brundibar-six-asteroid-association/combined_windows.csv
    label: combined_windows.csv
  - path: findings/code/brundibar-six-asteroid-association/fixed_window.csv
    label: fixed_window.csv
  - path: findings/code/brundibar-six-asteroid-association/fixed_window10.csv
    label: fixed_window10.csv
  - path: findings/code/brundibar-six-asteroid-association/inputs/controls.json
    label: inputs/controls.json
  - path: findings/code/brundibar-six-asteroid-association/inputs/cv.txt
    label: inputs/cv.txt
  - path: findings/code/brundibar-six-asteroid-association/inputs/datura.json
    label: inputs/datura.json
  - path: findings/code/brundibar-six-asteroid-association/inputs/extended_run.py
    label: inputs/extended_run.py
  - path: findings/code/brundibar-six-asteroid-association/inputs/launch.py
    label: inputs/launch.py
  - path: findings/code/brundibar-six-asteroid-association/inputs/sbdb194579.json
    label: inputs/sbdb194579.json
  - path: findings/code/brundibar-six-asteroid-association/inputs/sbdb533837.json
    label: inputs/sbdb533837.json
  - path: findings/code/brundibar-six-asteroid-association/inputs/sbdb541175.json
    label: inputs/sbdb541175.json
  - path: findings/code/brundibar-six-asteroid-association/inputs/sbdb642334.json
    label: inputs/sbdb642334.json
  - path: findings/code/brundibar-six-asteroid-association/inputs/sbdb79354.json
    label: inputs/sbdb79354.json
  - path: findings/code/brundibar-six-asteroid-association/inputs/sbdb824553.json
    label: inputs/sbdb824553.json
  - path: findings/code/brundibar-six-asteroid-association/joint.csv
    label: joint.csv
  - path: findings/code/brundibar-six-asteroid-association/joint10.csv
    label: joint10.csv
  - path: findings/code/brundibar-six-asteroid-association/make_lean.py
    label: make_lean.py
  - path: findings/code/brundibar-six-asteroid-association/measure.py
    label: Search all dates and omissions
  - path: findings/code/brundibar-six-asteroid-association/measure_combined.py
    label: measure_combined.py
  - path: findings/code/brundibar-six-asteroid-association/mix_cv10.csv
    label: mix_cv10.csv
  - path: findings/code/brundibar-six-asteroid-association/mix_spin12.csv
    label: mix_spin12.csv
  - path: findings/code/brundibar-six-asteroid-association/omissions.csv
    label: All six exclusions across models and metrics
  - path: findings/code/brundibar-six-asteroid-association/passages.c
    label: passages.c
  - path: findings/code/brundibar-six-asteroid-association/phase/README.md
    label: phase/README.md
  - path: findings/code/brundibar-six-asteroid-association/phase/check.py
    label: phase/check.py
  - path: findings/code/brundibar-six-asteroid-association/phase/gradients.csv
    label: phase/gradients.csv
  - path: findings/code/brundibar-six-asteroid-association/phase/inputs.csv
    label: phase/inputs.csv
  - path: findings/code/brundibar-six-asteroid-association/phase/links.csv
    label: phase/links.csv
  - path: findings/code/brundibar-six-asteroid-association/phase/screen_test.csv
    label: phase/screen_test.csv
  - path: findings/code/brundibar-six-asteroid-association/phase/screen_test.py
    label: phase/screen_test.py
  - path: findings/code/brundibar-six-asteroid-association/phase/summary.csv
    label: phase/summary.csv
  - path: findings/code/brundibar-six-asteroid-association/physics/thermal.csv
    label: physics/thermal.csv
  - path: findings/code/brundibar-six-asteroid-association/physics/thermal.md
    label: physics/thermal.md
  - path: findings/code/brundibar-six-asteroid-association/physics/thermal.py
    label: physics/thermal.py
  - path: findings/code/brundibar-six-asteroid-association/predecessors.py
    label: predecessors.py
  - path: findings/code/brundibar-six-asteroid-association/prior_pairs.csv
    label: Ten earlier AstDyS records
  - path: findings/code/brundibar-six-asteroid-association/rescan.py
    label: Rebuild the comparison sample from public archives
  - path: findings/code/brundibar-six-asteroid-association/run.py
    label: Simulate orbits and drift
  - path: findings/code/brundibar-six-asteroid-association/scorecard.py
    label: Regenerate the comparison figure
  - path: findings/code/brundibar-six-asteroid-association/second.py
    label: second.py
  - path: findings/code/brundibar-six-asteroid-association/six.csv
    label: Orbit identities and catalog crosswalk
  - path: findings/code/brundibar-six-asteroid-association/targeted.csv
    label: targeted.csv
  - path: findings/code/brundibar-six-asteroid-association/targeted10.csv
    label: targeted10.csv
  data_inputs: AstDyS all.syn and numb.near, PDS proper_catalog24.tab (doi:10.26033/5hyq-6k90), JPL SBDB and DE440s. See README.md for archive versions.
credit:
  observed_by: Asteroid survey teams and other observers contributing astrometry to the Minor Planet Center, including Spacewatch at Kitt Peak for 2017 BQ94
  measured_by: AstDyS, JPL Solar System Dynamics and Nesvorný et al. via NASA PDS
  found_by: Eric Zhong (@zhongeric), with Codex assistance for analysis, simulations and writing. AstDyS previously listed the ten pairs discussed here.
data:
  survey: AstDyS, NASA PDS Small Bodies Node and JPL
  release: AstDyS June 2024 synthetic elements, July 2025 numbered pairs, June 2026 family flags, PDS v2.0 and JD 2461200.5 orbits
  usage_rules: Original analysis and figures under CC BY 4.0, contributed code under MIT. Source data retain their respective terms. Cite the surveys, catalogs and orbit solutions listed in README.md.
known_check:
  date: '2026-12-22'
  sources:
  - AstDyS numb.near, all.famrec
  - PDS v2.0 membership tables
  - Nesvorný et al. young-family and pre-Rubin studies
  - Skydex index, selected entries and GitHub pull requests
  result: AstDyS lists every pair among five. No assignment for the six was located in the checked records. Original Proper25 files unavailable. No novelty asserted.
reported_to: not yet
---

## Plain-language summary

Six known asteroids near (79354) Brundibar follow unusually similar paths around the Sun. Different groups of five fit best when we change how we model gravity and the small push from heat escaping an asteroid.

## Introduction

Fragments of a recent breakup should have had similar orbital orientations when they separated. [AstDyS](https://newton.spacedys.com/~astdys2/propsynth/numb.near) already listed every pair among the first five below in July 2025. Its [numbered inputs](https://newton.spacedys.com/~astdys2/propsynth/numb.prta) did not cover [(824553) 2017 BQ94](https://minorplanetcenter.net/iau/lists/NumberedMPs820001.html).

## Methods

We connected orbits by size, shape and tilt in [AstDyS](https://newton.spacedys.com/~astdys2/propsynth/all.syn) and [NASA PDS Proper24](https://doi.org/10.26033/5hyq-6k90). Using JPL starting orbits, we simulated five million years backward and compared all six with every possible five using the angular spread of the ascending nodes and perihelion longitudes. We minimized the 20,000-year running median of the root mean square of pairwise angle differences, then tested thermal drift for 533837 at dates selected by the other five.

## Results

The ratio of the nearest outside distance to the distance needed to link all six is 9.1 in AstDyS and 11.5 in Proper24. Each catalog joins a pair to a quartet without ever isolating five.

| Asteroid | Designation | Part before final link |
| --- | --- | --- |
| 79354 Brundibar | 1997 BB | Pair |
| 194579 | 2001 XX101 | Pair |
| 533837 | 2014 OJ299 | Quartet |
| 541175 | 2011 AU83 | Quartet |
| 642334 | 2005 QF120 | Quartet |
| 824553 | 2017 BQ94 | Quartet |

A gravity-only simulation with 12-day steps and finer steps during close passes gave 4.88° for all six and 1.82° for the five without 533837 at their respective best dates. At the date chosen by the five, adding 533837 raised the spread to 5.55°. With Ceres and Vesta in fixed-step models, changing the step from 12 to 10 to 8 days favored excluding 194579, 642334 and 533837, respectively.

## Discussion

A trial inward drift of 0.00010 au per million years reduced the mismatch of 533837 against the other five from 4.63° to 3.26° in a separate hybrid simulation with 12-day steps. With 10-day steps the mismatch grew from 2.03° to 2.46°. At zero drift, those runs with extra test particles and coordinate updates favored excluding 642334 and 824553, respectively. The observed angles motivated the trial rate. The actual drift is unknown.

The catalogs share observations. Picking the best five also improved fits in three known comparison groups. We found no family assignment in the lists checked. We could not verify the original [Proper25](https://doi.org/10.3847/1538-4365/ae4bd4) membership files. We retain six candidates pending comparison with the [original search](https://arxiv.org/abs/2508.00753) and independent constraints on the spin and surface properties of 533837. We cannot establish a shared breakup, age or discovery priority.
