---
id: gaia-compact-companion-mass-ratios-overstated
name: 'Only 44 of 262 high-confidence Gaia compact-companion candidates keep that status after a formula fix'
short_description: Gaia's compact-companion mass ratios used magnitudes where fluxes belong, inflating hidden companions
subtitle: Gaia DR3/DR4 vari_compact_companion · 6,224 DR4 + 6,306 DR3 rows · median -23% (DR4) · plus five DR4 data pitfalls
claim: 'The Gaia DR3 and DR4 compact-companion minimum mass ratios (vari_compact_companion mod_min_mass_ratio) were computed with magnitude amplitudes in a relation written for relative-flux amplitudes; converted, only 44 of the 262 candidates that Gaia''s team rated high-confidence in DR3 (Gomel et al. 2023) keep a one-sigma mass ratio above 1 (all but 9 keep a central value above 1), and 1,623 of DR4''s 2,603 values above 1 remain.'
claim_type: correction
kind: catalogue-correction
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
identifiers:
- Gaia DR4 vari_compact_companion
- Gaia DR3 vari_compact_companion
- doi:10.5281/zenodo.25103977
images:
  figure: findings/assets/gaia-compact-companion-mass-ratios-overstated/figure.webp
  figure_caption: '(b) Minimum mass ratio recomputed from the relative-flux amplitude, over the Gaia DR4 catalogue value, for every DR4 row: a median 23% lower, up to 70%. (a) A second pitfall: DR4 jerk-solution periods against true periods for 312 binaries with known orbits.'
summary_rows:
- label: DR3 high-confidence candidates
  value: 262 → 44
  dim: one-sigma mass ratio above 1 (Gomel et al. 2023 list); all but 9 keep a central value above 1
- label: DR4 one-sigma values above 1
  value: 1,595 → 943
  dim: percentile columns recomputed with the documented recipe
- label: DR4 values above 1
  value: 1,623 of 2,603 remain
  dim: DR3 305 of 1,087
- label: shift
  value: median -23% (DR4), -22% (DR3)
  dim: up to -70% (DR4); roughly α2 = 1.41 instead of 1.30 (+1.1σ)
- label: entry cut
  value: 25% of DR4, 37% of DR3 rows
  dim: fall below q̂ > 0.5
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR3 and DR4 vari_compact_companion tables and G epoch photometry; DR4 EpochAstrometry, EpochPhotometry and NSS tables (ESA Gaia archive); ORB6; SB9. Full method and numbers: doi:10.5281/zenodo.25103977.'
credit:
  observed_by: ESA Gaia (DPAC)
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'Catalogue and high-confidence DR3 list by Gaia''s team (DPAC variability processing; Gomel et al. 2023), using the relation of Gomel, Faigler & Mazeh (2021). Amplitude-convention finding, recomputed percentiles and five further DR4 pitfalls by Varun Mathur.'
data:
  survey: Gaia DR3 + DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Gomel, Faigler & Mazeh 2021 (MNRAS 501, 2822)
  - Gomel et al. 2023 (A&A, Gaia DR3 ellipsoidal variables)
  - Gaia DR4 documentation, section 15.8
  - ADS full text; 38 of 46 papers citing Gomel et al. 2023 searched in full
  - Skydex existing findings
  - 'Skydex entries tested (1; verdict in the body): gaia-dr4-3401898906303342848'
  result: 'As far as I can find, the amplitude convention is unreported: neither Gomel et al. (2023) nor the DR4 documentation states a conversion, and DR4''s compact-companion paper is not yet public. One Skydex entry selects its sources from this catalogue (gaia-dr4-3401898906303342848); the corrected values for its two sources are given in the body. This is a correction of catalogue values, not a discovery of new objects.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25103977 (2026-12-11).
---

## Evidence
- Only the G magnitude second-harmonic amplitude reproduces the catalogued mod_min_mass_ratio (to better than 2e-6 in all 6,224 DR4 and 6,306 DR3 rows); the relation takes the relative-flux amplitude.
- Converting the catalogue's three-harmonic G light curve to flux lowers the mass ratio by a median 23% in DR4 (up to 70%, growing with the ratio) and 22% in DR3 (up to 43%).
- The documented percentile recipe reproduces the catalogue percentiles (to 3e-6); redone with the flux amplitude, one-sigma values above 1 drop from 1,595 to 943 (DR4) and from 262 to 44 in the high-confidence DR3 list.

## Measured
- 1,623 of the 2,603 DR4 values above 1 remain (305 of 1,087 in DR3); 1,548 of 6,224 DR4 rows (25%) and 2,331 of 6,306 DR3 rows (37%) fall below the q̂ > 0.5 entry cut.
- The shift is roughly equivalent to α2 = 1.41 instead of 1.30, +1.1 sigma of its stated uncertainty.

## Inferred
- Five further DR4 pitfalls create or hide dark-companion candidates: EpochAstrometry g_mag is the DR3 mean G in 87% of sources with a DR3 match; without RVs the self-lensing conjunction is ambiguous by 180 degrees; single transits can distort refits; partly resolved pairs mimic variability-induced movers (spurious_signal flags all 37 found); jerk periods scatter widely and manufacture companions above 1.4 solar masses.

## Confidence
Computed and exact for the catalogue reproduction. Whether DPAC intended a different convention is a question for DPAC; the courtesy note to the variability team is part of the release.

## Left out
Nothing.

## Open questions
- Confirmation of the amplitude convention by DPAC; corrected q̂ and percentiles in a future data release.

## Skydex entries tested
Applying the paper's correction (flux amplitude, f = 0.95, same relation) to catalogue rows that Skydex entries rely on:
- `gaia-dr4-3401898906303342848`: the catalogue mass ratios of its two vari_compact_companion sources are overstated: Gaia DR4 3401898906303342848 q̂ 0.95 → 0.73, and 4124872198717934720 q̂ 1.23 → 0.91 (below 1 after the correction). The entry's spectroscopic minimum mass (from the SB1 orbit) does not use q̂ and is not tested here.

## Reproduce
Full method and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25103977. Fix: convert the amplitude to flux and recompute the percentiles.

## Corrections
