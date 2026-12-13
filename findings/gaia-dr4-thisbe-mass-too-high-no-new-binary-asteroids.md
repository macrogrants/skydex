---
id: gaia-dr4-thisbe-mass-too-high-no-new-binary-asteroids
name: Gaia DR4's mass for (88) Thisbe is 24% higher than its own data require
short_description: 'Twenty asteroids that flew past Thisbe say its mass in Gaia DR4''s orbit model is about a fifth too high'
subtitle: Gaia DR4 along-scan residuals · 20 close passes · GM 0.576 ± 0.018 vs 0.714 adopted · 276,921 asteroids searched for satellite wobble, no new binaries
claim: 'Fitting the public Gaia DR4 along-scan residuals of 20 asteroids that passed close to (88) Thisbe, each with its orbit free, gives GM = 0.576 ± 0.018 km³ s⁻², so the 0.714 km³ s⁻² adopted in the DR4 asteroid orbit model is 24 ± 4% too high (22% above Fuentes-Muñoz et al. 2025; 7.7σ after error inflation). The correction rests on one encounter, of (26094) in 2016, which carries 94% of the weight; the other targets without the discrepant (1169) give 0.71 ± 0.06. A wobble search of all 276,921 DR4 asteroids finds no new binary that meets six checks.'
claim_type: correction (measured mass correction to a value adopted in a published orbit model) and null result (binary search)
kind: asteroid-mass
moving: true
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
identifiers:
- '(88) Thisbe'
- '(26094) (decisive target)'
- Gaia DR4 sso_source / sso_observation
- doi:10.5281/zenodo.25164500
images:
  figure: findings/assets/gaia-dr4-thisbe-mass-too-high-no-new-binary-asteroids/figure.webp
  figure_caption: 'Asteroid masses from close encounters in the public Gaia DR4 along-scan residuals (blue; this work, 11-24 targets per body), against Fuentes-Muñoz et al. (2025) (open squares) and the DR4 global fit (grey diamonds). Error bars 1σ. Red cross: the Thisbe mass adopted in the DR4 orbit computation; the other seven bodies are absent from that model, so their full mass is fitted.'
summary_rows:
- label: Thisbe mass
  value: GM = 0.576 ± 0.018 km³ s⁻²
  dim: 0.714 adopted in DR4 is 24 ± 4% higher; 22% above Fuentes-Muñoz et al. 2025; 7.7σ after inflation
- label: main limitation
  value: one encounter carries 94%
  dim: (26094) in 2016; other targets without (1169) give 0.71 ± 0.06
- label: excess left in residuals
  value: 1.9 mas rms
  dim: model prediction for (26094) after its orbit absorbs what it can
- label: method check
  value: seven masses within 0.8σ
  dim: of Fuentes-Muñoz et al. 2025; 16 placebo perturbers consistent with zero (pull rms 1.02)
- label: binary search
  value: 0 new binaries
  dim: 276,921 asteroids (166,735 testable); 112 at nominal q < 0.10, 63 listed; none of 49 unlisted meets six checks; not a strong limit
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 sso_observation (bulk files) and sso_source (ESA Gaia archive); DE440s; REBOUND/IAS15. Code, inputs and result summaries: Zenodo doi:10.5281/zenodo.25164500.'
credit:
  observed_by: 'ESA Gaia (DPAC Solar System processing: orbits and along-scan residuals)'
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'Reference masses from Fuentes-Muñoz et al. (2025); the Gaia DR4 global mass fit (Gaia Collaboration, Tanga et al. 2026) gives a Thisbe mass that the adopted value also exceeds (by 21%). Binary lists from Johnston (archive), Liberato et al. (2024, 2026) and Liu et al. (2024). Our earlier Skydex entry sylvia-gravity-missing-from-gaia-dr4-asteroid-orbits (Mathur 2026) first tested the DR4 perturber masses; this entry measures Thisbe''s mass with independently written code.'
data:
  survey: Gaia DR4 Solar System objects
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - Fuentes-Muñoz et al. 2025, doi:10.3847/1538-3881/ae0cc9 (reference masses)
  - Gaia Collaboration, Tanga et al. 2026, arXiv:2612.04628 (DR4 small bodies; global mass fit)
  - Mathur 2026, Skydex sylvia-gravity-missing-from-gaia-dr4-asteroid-orbits (Sylvia's pull missing in DR4 orbits)
  - Johnston asteroid binary archive; Liberato et al. 2024, 2026; Liu et al. 2024 (binary candidates)
  - arXiv, ADS and Skydex searches for Thisbe mass corrections from DR4
  result: 'Fuentes-Muñoz et al. (2025) and the DR4 global fit already give Thisbe masses below the adopted value from overlapping Gaia data; this entry measures the excess directly in the published DR4 residuals and shows the published orbits carry it.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25164500 (2026-12-13).
---

## Evidence
- A linearised encounter model (6 initial conditions + perturber GM per target, REBOUND IAS15 partials with DE440s planets) fitted to the public DR4 along-scan residuals of 20 Thisbe targets gives GM = 0.576 ± 0.018 km³ s⁻², a correction of −0.138 ± 0.018 to the adopted 0.714.
- The decisive target (26094) alone gives −0.138 ± 0.013 (11σ); a shifted-template timing scan prefers the true encounter epoch within −105 to +15 d (Δχ² ≤ 4), moving GM by only 0.556-0.578.
- The same method recovers seven masses absent from the DR4 model within 0.8σ of Fuentes-Muñoz et al. (2025); six of seven stay ≥ 5.7σ without their strongest target. 16 placebo perturbers (phase-shifted copies) are consistent with zero.

## Measured
- (88) Thisbe GM = 0.576 ± 0.018 km³ s⁻² (DR4 adopted 0.714; ratio 1.24 ± 0.04).
- Without (26094): 0.58 ± 0.08. Without (26094) and (1169): 0.71 ± 0.06.

## Inferred
- The DR4 orbits of asteroids that passed close to Thisbe were computed with a Thisbe mass about a fifth too high; for (26094) about 1.9 mas rms of the excess remains in the published residuals.

## Confidence
Moderate-high for the (26094) signal; the population-level correction rests on that one encounter. False-discovery q-values in the binary search are nominal. Agreement between AI systems used in the analysis is not independent confirmation.

## Left out
Targets failing the χ²ν and clipping cuts; the full per-target table is in the paper's appendix.

## Open questions
- Further close encounters of Thisbe in later Gaia data or ground astrometry would test the correction independently of (26094).
- (18362) 1990 VX6 shows a 92 h periodicity worth follow-up (not claimed as a binary).

## Reproduce
Code, inputs and result summaries are deposited with the Zenodo paper: https://doi.org/10.5281/zenodo.25164500. All inputs are public.

## Skydex entries tested
sylvia-gravity-missing-from-gaia-dr4-asteroid-orbits (our earlier entry; same DR4 residuals, different perturber).

## Corrections
