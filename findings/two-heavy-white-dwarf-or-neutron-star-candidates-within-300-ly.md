---
id: two-heavy-white-dwarf-or-neutron-star-candidates-within-300-ly
name: Two new heavy-white-dwarf or neutron-star candidates within 300 light-years
batch_count: 2
short_description: Unseen partners of 1.2 and 1.3 Suns, 270 and 290 light-years away; white dwarfs or, less likely, neutron stars
subtitle: TYC 9275-2251-1 (83 pc, 6.8 yr) and HD 165506 (89 pc, 28 d) · Gaia DR4 raw epochs + RVS · one dark on three independent tests
claim: 'Gaia DR4 raw-epoch astrometry and RVS velocities reveal two new unseen companions within 300 light-years, each a massive white dwarf or, less likely, a neutron star: TYC 9275-2251-1 (83.0 pc) has a 1.21 [1.17, 1.25] solar-mass companion on a 6.8-yr, e = 0.81 orbit that is dark on three independent tests (a compact object of at least 1.08 solar masses at 3 sigma), and HD 165506 (88.7 pc) has a 1.28 [1.25, 1.31] solar-mass companion in a 28-day orbit that is consistent with dark. Neither exceeds the maximum white-dwarf mass at 3 sigma; P(NS) = 0.45 and 0.16, both prior-dominated.'
claim_type: new discovery (two dark-companion candidates)
kind: neutron-star-or-massive-white-dwarf-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: 254.53604642758012
  dec_deg: -68.51312762393242
  epoch_mjd: 57388.0
identifiers:
- TYC 9275-2251-1
- Gaia DR4 5814431415723089792
- HD 165506
- Gaia DR4 4579065711755810560
- doi:10.5281/zenodo.25104163
images:
  figure: findings/assets/two-heavy-white-dwarf-or-neutron-star-candidates-within-300-ly/figure.webp
  figure_caption: 'Unseen-companion mass against distance for 145 vetted Gaia DR4 orbits within 300 pc (grey), with the leads examined (68% intervals): the new candidates TYC 9275-2251-1 and HD 165506 (vermillion circles), published or posted candidates (green diamonds), HD 165353 (black star; Mathur 2026), the two systems shown to be hierarchical triples (blue crosses). Grey strip: maximum white-dwarf mass; dashed line: RX J1856.5-3754.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: TYC 9275-2251-1 companion
  value: 1.21 [1.17, 1.25] M☉
  dim: '3σ floor 1.08 M☉; P = 6.8 yr, e = 0.81; K dwarf at 83.0 pc (271 ly)'
- label: TYC 9275-2251-1 darkness
  value: K_dark/K_RVS = 0.998 ± 0.009
  dim: 84 RVS epochs; photocentre 42% larger than any luminous star or equal pair; no near-IR companion light
- label: HD 165506 companion
  value: 1.28 [1.25, 1.31] M☉
  dim: '3σ floor 1.18 M☉; P = 28.4 d, e = 0.013; F8 subgiant at 88.7 pc (289 ly)'
- label: HD 165506 darkness
  value: consistent with dark (photocentre margin 7%)
  dim: a ROSAT limit disfavours, but does not exclude, an inner pair of active K dwarfs
- label: P(neutron star)
  value: 0.45 (TYC 9275-2251-1) · 0.16 (HD 165506)
  dim: prior-dominated; a massive white dwarf is the likelier companion
- label: if a neutron star
  value: nearer than RX J1856.5-3754 (123 pc)
  dim: HD 165353 (77 pc) remains the nearest candidate above 1.25 M☉
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry, RVS epochs, non-single-star and eclipsing-binary tables (ESA Gaia archive); TESS; ROSAT; 2MASS; WISE. Full method and numbers: doi:10.5281/zenodo.25104163. Census fit table available from the author on request.'
credit:
  observed_by: ESA Gaia (DPAC); TESS; ROSAT; 2MASS; WISE
  measured_by: Varun Mathur (analysis with Claude via Claude Code and the Hyperspace agent platform)
  found_by: 'Orbits catalogued by Gaia DPAC (DR4); raw-epoch masses, darkness tests and classification by Varun Mathur. Neither star appears in any published paper or posted candidate list found (see known_check). Companion paper to HD 165353 (Mathur 2026, doi:10.5281/zenodo.25082242).'
data:
  survey: Gaia DR4 + multiwavelength archives
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Zenodo metadata and attachments (including 124 PDFs), ADS full text per identifier, El-Badry et al. 2026 tables, SIMBAD
  - Prior art for the other leads in the paper - El-Badry et al. 2026 (BD-09 2310); Czavalinga et al. 2023, Prsa et al. 2022 and Russell 2026 (HD 67518); Devine 2026 and Srivastava 2026 (HD 5714, HD 83874); Kumar 2026 quality-sample rows
  - Skydex hd165353-nearest-neutron-star-candidate (Mathur 2026; our own companion paper)
  - Skydex existing findings (latest main checked; no entry for either star)
  result: Neither TYC 9275-2251-1 nor HD 165506 is in any published paper or posted candidate list found. Of the 13 census entries within 300 pc marked new with P(NS) > 0.3, 3 were already published and 3 listed by others. No Skydex entry covers either star, and the paper tests no other Skydex entry.
reported_to: Zenodo preprint doi:10.5281/zenodo.25104163 (2026-12-11).
---

## Evidence
- TYC 9275-2251-1 is dark on three independent counts: 84 Gaia RVS velocities match the amplitude a dark companion must produce (K_dark/K_RVS = 0.998 +- 0.009), its photocentre orbit is 42% larger than any luminous star or equal pair could make, and its near-infrared colours show no companion light.
- HD 165506's companion is consistent with dark (photocentre margin 7%); a ROSAT limit and dynamical stability disfavour, but do not exclude, an inner pair of active K dwarfs.
- The same tests unmask impostors in the census: BD-09 2310, a published compact-object candidate (El-Badry et al. 2026), is almost certainly an eclipsing hierarchical triple (0.68-d eclipses in Gaia DR4 and TESS), as is HD 67518 (0.39-d pair).

## Measured
- TYC 9275-2251-1: K dwarf, 83.0 pc; P = 2476.3 d (6.8 yr), e = 0.81; M2 = 1.21 [1.17, 1.25] Msun; 3-sigma floor 1.08 Msun.
- HD 165506: F8 subgiant, 88.7 pc; P = 28.43 d, e = 0.013; M2 = 1.28 [1.25, 1.31] Msun for an isochrone host of 1.03 Msun; 3-sigma floor 1.18 Msun.

## Inferred
- Each companion is a massive white dwarf or, less likely, a neutron star: P(NS) = 0.45 (TYC 9275-2251-1) and 0.16 (HD 165506), both prior-dominated, after orbit-reality and host-mass corrections to the census prior.
- If either is a neutron star, it is nearer than RX J1856.5-3754, the nearest neutron star with a measured parallax. HD 165353, at 77 pc (250 light-years), remains the nearest candidate above 1.25 Msun.

## Confidence
Masses and the darkness tests are measured; the white-dwarf vs neutron-star classification is probabilistic and prior-dependent. Neither 3-sigma floor exceeds the maximum white-dwarf mass. Candidates, not confirmations. Agreement between AI systems used in the analysis is not independent confirmation.

## Skydex entries tested
None besides our own companion entry hd165353-nearest-neutron-star-candidate, which the census includes as a published comparison (not re-tested).

## Left out
A third new lead, HD 145486 (120 pc), probably hides a luminous close pair and is not claimed. The census fit table is available from the author on request.

## Open questions
- High-resolution host spectra of HD 165506 and TYC 9275-2251-1 (and its co-moving companion) fix the host masses and hence M2.
- Far-UV imaging tests a young white dwarf; RVS-residual and undetrended TESS periodograms test HD 165506's inner-pair branch.

## Reproduce
Full method and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104163. All inputs are public.

## Corrections
