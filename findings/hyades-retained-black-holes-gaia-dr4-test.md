---
id: hyades-retained-black-holes-gaia-dr4-test
name: Gaia can't yet tell whether the nearest star cluster hides black holes, and the earlier hint fades
short_description: Gaia DR4 Hyades data fit equally well with or without black holes; two or more are mildly disfavoured
subtitle: Hyades (47 pc, 153 ly) · Gaia DR4 structure, kinematics and near tails vs 98 mock-observed N-body models with primordial binaries · 20 new paired runs
claim: 'Compared with 98 mock-observed PeTar N-body models with primordial binaries, the Gaia DR4 structure, kinematics and near tidal tails of the Hyades are equally consistent with no retained stellar-mass black hole and with one or more (ln K = +0.12 for at least one against none; seed bootstrap -0.35 to +0.75); 20 new paired runs that cross the cluster''s present mass remove an earlier lean toward black holes (ln K = +2.69), and two or more black holes, the best fit of earlier binary-free models, are mildly disfavoured (ln K(≥2:0) = -0.78 and -1.27).'
claim_type: independent test of a published prediction (inconclusive; earlier preference not confirmed)
kind: star-cluster-black-hole-test
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- doi:10.5281/zenodo.25104323
images:
  figure: findings/assets/hyades-retained-black-holes-gaia-dr4-test/figure.webp
  figure_caption: 'Bayes factor ln K(≥1 black hole : none) from the Gaia DR4 dynamical observables of the Hyades, for two model sets and for single analysis changes; positive values favour at least one retained black hole. Thick bars: bootstrap 16-84%; thin bars: leave-one-run-out range; open markers: the earlier fits before the 20 new runs. Shading: |ln K| < 2.3.'
summary_rows:
- label: ln K, at least one black hole vs none
  value: '+0.12'
  dim: seed bootstrap -0.35 to +0.75; +0.27 at the cluster's metallicity; single analysis changes -1.1 to +2.2
- label: earlier lean
  value: +2.69 before the 20 new paired runs
  dim: did not survive the new runs
- label: two or more black holes
  value: ln K(≥2:0) = -0.78 and -1.27
  dim: mildly disfavoured; negative across the seed bootstrap
- label: black-hole imprint (twin runs)
  value: heavy-star radius +0.53 pc, mass loss 50 Myr faster
  dim: 8 black-hole vs 8 null pairs, net of the null; Holm-corrected Welch p ≤ 0.05 each
- label: at the Hyades' mass
  value: radius shift +0.38 to +0.84 pc
  dim: matched by a black-hole-free null pair (+0.38 pc); exact class means would give only K ≈ 2.5-3.6
- label: models
  value: 98 PeTar runs with primordial binaries
  dim: mock-observed with the Gaia DR4 selection and errors
- label: bright stars
  value: black-hole companions disfavoured at P ≲ 100 yr
  dim: except HIP 22565 (unresolved) and HIP 20713 (1965 orbit implies ≳ 4 M☉ at face value; open)
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 astrometry, radial velocities and NSS solutions of Hyades members (ESA archive); Hipparcos-Gaia accelerations (HGCA); WDS and SB9 catalogues; PeTar N-body models with primordial binaries. Member list, model snapshot tables, likelihood outputs and scripts are available from the author on request. Full method and numbers: doi:10.5281/zenodo.25104323.'
credit:
  observed_by: ESA Gaia (DPAC); Hipparcos
  measured_by: Varun Mathur (analysis with Claude via Claude Code and the Hyperspace agent platform)
  found_by: 'The prediction tested, 2-3 retained black holes in the Hyades, is by Torniamenti et al. (2023). The N-body code is PeTar (Wang et al. 2020). The Gaia DR4 test, the 20 new paired runs and the bright-star companion check are by Varun Mathur.'
data:
  survey: Gaia DR4 + Hipparcos-Gaia accelerations
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Torniamenti et al. 2023, MNRAS, doi:10.1093/mnras/stad1925 (the prediction tested)
  - Evans & Oh 2022, MNRAS, doi:10.1093/mnras/stac707 (Hyades tidal tails)
  - Gaia DR4 content and properties (Gaia Collaboration 2026, arXiv:2612.06191)
  - Skydex findings (no entry concerns black holes in the Hyades or its bright members; entries within 15 degrees of the cluster centre lie at 164-303 pc, outside the cluster)
  result: 'This is, to our knowledge, the first Gaia DR4 test of the Hyades black-hole prediction. It does not confirm the earlier preference for retained black holes: the DR4 dynamics are neutral.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25104323 (2026-12-11).
---

## Evidence
- Every comparison is made on mock observations: each N-body snapshot is passed through the Gaia DR4 selection and error model before its structure, kinematics and near-tail statistics are compared with the observed members.
- Twin runs from identical initial conditions, black holes kept or kicked, measure the black-hole imprint directly, with null pairs as controls.
- Robustness: seed bootstrap, leave-one-run-out, and every single analysis change or dropped run (ln K from -1.1 to +2.2); a systematic floor of about ±1.5 in ln K is stated.
- Matching on true heavy-star mass reproduces an apparent K ≈ 3.8 preference in an analogue of earlier work; matching on Gaia-like luminous mass removes it (K ≈ 1).

## Measured
- ln K(≥1 black hole : none) = +0.12 for all models and +0.27 at the cluster's metallicity.
- ln K(≥2 : 0) = -0.78 and -1.27.

## Inferred
- Retained black holes puff up the heavy stars (+0.53 pc net of the null), flatten mass segregation, add near-tail stars and speed up mass loss (50 Myr); at the Hyades' mass the radius shift (+0.38 to +0.84 pc) is no larger than a black-hole-free null pair (+0.38 pc), so these observables cannot yet decide.

## Confidence
Computed Bayes factors with a stated systematic floor; the result is neutral, not a detection or an exclusion. AI agreement is not independent confirmation.

## Left out
- Black holes with a stellar companion are tested separately, by the bright-star astrometry, not by the cluster dynamics.
- HIP 20713 (1965 orbit implies a companion of about 4 solar masses or more at face value) and HIP 22565 remain open.

## Open questions
- Modern radial velocities of HIP 20713 (K1 ≈ 15 against ≲ 7 km/s would decide its 1965 orbit).
- A likelihood on the full heavy-star profile and tail maps; mocks that reproduce the near tail and the member-velocity distribution; Gaia DR5 for 300-3000 yr binaries.

## Skydex entries tested
None: no Skydex entry concerns black holes in the Hyades or its bright members (checked by name, Gaia source id and position).

## Reproduce
Full method and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104323.

## Corrections
