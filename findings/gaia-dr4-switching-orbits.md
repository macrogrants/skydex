---
id: gaia-dr4-switching-orbits
name: Stable switching orbits across Gaia DR4 binaries (hypothetical test particles)
batch_count: 198
short_description: Hypothetical planets that take turns orbiting two suns; stable orbits found for 198 Gaia DR4 binaries
subtitle: Planar elliptic restricted three-body problem · Gaia DR4 masses and orbits · idea by Shane Ross · model orbits, no planet claimed
claim: 'In the planar elliptic restricted three-body problem, 151 stable switching orbit nodes (a massless test particle loops around each star of a binary in turn; linearly stable in and out of the plane, four perturbed copies survive 10,000 binary periods) exist at binary eccentricity up to 0.10 among the roots found. Recomputed at the Gaia DR4 binaries'' own nominal masses and eccentricities, 224 orbits in 198 binaries stay stable and clear of both stars; 142 of these binaries have a Gaia-fitted eccentricity consistent with 0.02 or less within one standard error (20 within 100 pc). In HD 18195, Dr. Shane Ross''s (Virginia Tech) (3,4), 203-day cycler (2:1 binary period ratio) is confirmed linearly stable (4/4 perturbed copies survive 10,000 binary periods; full Earth-mass 3-body survives 50 loops / 10,136 d) inside a ~0.0006-wide stable band next to an eccentricity fold, explaining why our coarse grid earlier converged to 38 nearby unstable roots. Hypothetical orbits only; no planet is claimed.'
claim_type: measurement
kind: three-body-periodic-orbit-catalogue
moving: false
discoverer: Ricardo Pinho (@rpinho)
discovered_date: '2026-12-13'
viewer: figure
identifiers:
- doi:10.5281/zenodo.25211103
- doi:10.5281/zenodo.25146482
- HD 18195 = Gaia DR4 5079466201014220160 (control)
- Gaia DR4 6609340148918886144 (closest headline binary, 34 pc)
- Gaia DR4 3882523343207286144 (brightest headline binary, G 6.4)
- Gaia DR4 65074286452776448 (most loops, (10,10))
- Gaia DR4 156986384725473152 (most time in the model habitable zone, 61%)
- Gaia DR4 903119407739469696 (highest fitted eccentricity, 0.108)
images:
  figure: findings/assets/gaia-dr4-switching-orbits/figure.webp
  figure_caption: 'Switching periodic orbits found (fundamental period up to 4 binary periods) against Gaia DR4 binaries with masses (grey, log density), in mass ratio mu = M2/(M1+M2) and binary eccentricity. Red: 151 STABLE switching nodes; blue: 59 LONG-LIVED nodes (median survival at least 1,000 binary periods). Points overlap. The roots found reach e = 0.10; this describes the seeds used, not a proven limit.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Stable orbit nodes
  value: 151 (139 at e <= 0.02, max e 0.10)
  dim: linearly stable in and out of the plane; 4 perturbed copies survive 10,000 binary periods; most common (5,5) and (4,5), most exotic (10,10) and (11,12)
- label: DR4 binaries next to a node
  value: 11,726
  dim: in mass ratio and eccentricity; 498 rows within 200 pc or robust to the grid were recomputed at the binary's own values
- label: Verified
  value: 224 orbits in 198 binaries
  dim: stable and clear of both stars at the binary's own nominal elements
- label: Headline group
  value: 142 binaries (20 within 100 pc; nearest 34 pc)
  dim: Gaia-fitted e consistent with <= 0.02 within 1 sigma; 131 stay stable from both symmetric starting points; 36 more are circular by assumption (DR4 Circular subtype), listed apart
- label: Model habitable zone
  value: 110 of 142 enter it; 10 for at least half the period (max 61%)
  dim: flux 0.36-1.11 Earth flux under a conditional mass-luminosity prescription; none stays in it the whole time; no climate calculation
- label: HD 18195 control
  value: (3,4) cycler confirmed linearly stable (Dr. Shane Ross, Virginia Tech)
  dim: closure = 8.19e-12, k1 = 1.8714, k2 = 0.6881, tr Z = -1.8025; 4/4 perturbed copies survive 10,000 binary periods; full Earth-mass 3-body survives 50 loops / 10,136 d; stable band is ~0.0006 wide next to an eccentricity fold (explaining why our coarse grid converged to 38 nearby unstable roots)
reproduce:
  command: null
  files: []
  repo: https://github.com/rpinho/gaia-dr4-switching-orbits/tree/3b2e517d4b68d7ae8f9e1cbd6e9c98745ad78d84
  data_inputs: 'ESA Gaia DR4 (nss_two_body_orbit, nss_masses, gaia_source via the Gaia TAP service). Code, tables, animations, pre-registration (FREEZE.md), amendments and three referee reports with responses in the repository; archived with the cleaned DR4 catalogue at doi:10.5281/zenodo.25211103 (v1.0.2, tag v1.0.2 / commit 3b2e517; concept DOI 10.5281/zenodo.25146482).'
credit:
  found_by: 'Idea: Shane Ross (@RossDynamicsLab), X post on HD 18195. Prior art: Ross and Roberts-Tsoukkas, Phys. Rev. E 114, L052201 (2026), stable prograde cyclers in the circular restricted problem; earlier switching and cycler orbits are listed in PRIOR_ART.md.'
  measured_by: 'Ricardo Pinho (directed the work; analysis by AI agents, Claude via Claude Code; blind AI referee rounds with Codex)'
  observed_by: ESA Gaia (DR4 orbital solutions and masses)
data:
  survey: Gaia DR4
  release: Gaia DR4 non-single-star catalogue
  usage_rules: Public data
known_check:
  date: '2026-12-13'
  sources:
  - Skydex findings list (2026-12-13), searched for switching, cycler, restricted three-body and HD 18195
  - Ross and Roberts-Tsoukkas 2026 (PRE L052201) and the earlier literature in the repository's PRIOR_ART.md
  result: 'No earlier map of stable switching orbits onto Gaia DR4 binaries found, as far as we searched. Cyclers and switching orbits in the restricted three-body problem have a long literature; the new part is the DR4 mapping.'
reported_to: Zenodo doi:10.5281/zenodo.25211103 (v1.0.2, 2026-12-14; concept doi:10.5281/zenodo.25146482). Not peer-reviewed.
---

## Evidence
- **Method.** Symmetric periodic orbits of a massless test particle in the planar elliptic restricted three-body problem, fundamental period 1-4 binary periods, continued from circular-problem seeds at 11 mass ratios in mass ratio and binary eccentricity. A switching orbit makes at least one whole turn around each star within its visits to that star. Loop counts around the two stars are written in standard astrodynamics parentheses `(m,n)` — e.g. `(3,4)`, `(4,5)`, `(10,10)` — because colon notation `m:n` denotes an orbital period resonance (the `(3,4)` cycler has a `2:1` binary period ratio). Loop counts are also given in Ross and Roberts-Tsoukkas's section-crossing convention.
- **Stability.** Linear stability in the plane (Broucke indices) and out of it (vertical trace); four copies perturbed by 1e-6 must survive 10,000 binary periods for STABLE. Monodromy recomputed at tolerance 1e-14 for all 224 verified rows: all stay linearly stable.
- **Pre-registration.** Definitions frozen before the search (FREEZE.md). Every later change, including a post-hoc change to the loop-counting rule after results were seen, is recorded in AMENDMENTS.md with frozen and amended counts compared.
- **Control.** HD 18195 (Gaia DR4 AstroSpectroSB1, P = 101.363 d, e = 0.0892, mu = 0.1754) was run first. Dr. Shane Ross's (Virginia Tech) `(3,4)` cycler (203-day period, `2:1` binary period ratio) is confirmed linearly stable (`closure = 8.19e-12`, `k1 = 1.8714`, `k2 = 0.6881`, `tr Z = -1.8025`; 4/4 perturbed copies survive 10,000 binary periods; full Earth-mass 3-body survives 50 loops / 10,136 d). The stable band is `~0.0006` wide next to an eccentricity fold, explaining why our initial coarse grid converged to 38 nearby unstable roots.
- **Review.** A blind clean-room AI referee audited it over three rounds (reject; revise; revise with no fatal issue), with independent integrations. A later clean-room confirmation pass reproduced every headline number and found stale derived products, fixed in v1.0.1. The v1.0.2 amendment confirmed the linear stability of Dr. Shane Ross's HD 18195 `(3,4)` cycler and updated loop-count notation to `(m,n)`. Not peer-reviewed.

## Measured
- Atlas: 151 STABLE and 59 LONG-LIVED switching nodes.
- Catalogue: 14,887 binary x node rows over 11,726 DR4 binaries; 12,851 rows (10,581 binaries) clear both stars at node level.
- Exact recheck: 498 rows attempted (429 binaries); 466 continued to the binary's own elements; 230 STABLE, 11 LONG-LIVED, 225 UNSTABLE.
- Verified: 224 rows in 198 binaries. Headline group 142 binaries, circular by assumption 36, fitted e above 0.02 (beyond 1 sigma) 20.
- Model flux along verified orbits: 0.0004 to 13,000 Earth flux; every orbit leaves the 0.36-1.11 interval each period.

## Inferred
- HD 18195's `(3,4)` cycler (Dr. Shane Ross, Virginia Tech) is linearly stable inside a `~0.0006`-wide band next to an eccentricity fold, showing that coarse-grid continuation can miss narrow stability islands adjacent to folds and converge to nearby unstable roots instead.
- The habitable-zone numbers are flux statements under a conditional luminosity prescription, not habitability.

## Confidence
The orbits are model orbits for a massless particle: no planet is claimed, and real planets would also feel the stars' sizes, tides and non-planar forcing. Finite-time survival of linearly stable orbits depends on where the perturbation is applied: 14 verified rows lose copies when started from the nearer symmetric crossing. The roots found depend on the seeds; families not connected to them are missing. Single nominal DR4 elements are used, without propagating correlated uncertainties.

## Reproduce
Repository https://github.com/rpinho/gaia-dr4-switching-orbits (tag `v1.0.2`, commit `3b2e517`, pinned above), archived at https://doi.org/10.5281/zenodo.25211103 (concept DOI https://doi.org/10.5281/zenodo.25146482). REPORT.md lists the scripts in run order; animations of the picks are in out/anim/.

## Corrections
- 2026-12-13: first posted (release v1.0.1).
- 2026-12-14: v1.0.2 amendment — confirmed linear stability of Dr. Shane Ross's (Virginia Tech) HD 18195 `(3,4)` cycler (`closure = 8.19e-12`, `k1 = 1.8714`, `k2 = 0.6881`, `tr Z = -1.8025`; 4/4 perturbed copies survive 10,000 binary periods; full Earth-mass 3-body survives 50 loops / 10,136 d; `~0.0006`-wide stable band next to an eccentricity fold explaining the 38 coarse-grid unstable roots); updated cycler loop-count notation from `m:n` to standard astrodynamics parentheses `(m,n)` (noting `m:n` denotes an orbital period resonance, whereas the `(3,4)` cycler has a `2:1` binary period ratio); updated repository link to `v1.0.2` (`3b2e517`) and Zenodo DOI to `10.5281/zenodo.25211103` (concept DOI `10.5281/zenodo.25146482`).
