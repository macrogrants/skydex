---
id: gaia-dr4-black-holes-disfavour-pulsar-velocity-natal-kicks
name: "Gaia's dormant black holes disfavour a universal pulsar-velocity natal-kick law"
short_description: 'The eccentricities of the 26 Gaia DR4 black holes rule against all black holes being born with pulsar-like kick speeds'
subtitle: Gaia DR4 · 26 dormant black holes + the candidate Gaia-BHOI-059 · kick laws carried into GWTC-6 merger spins
claim: 'A pulsar-like natal-kick law for every black hole fails the orbital eccentricities of the 26 Gaia DR4 black holes by Delta lnL = -31.8 for pre-collapse separations of 0.01-50 AU (about -12 above 1 AU), also with the DR4 eccentricity selection measured with our own emulator; no single Maxwellian of sigma >= 80 km/s is allowed in any of 19 analysis variants. The one loophole found, wide (>= 2 AU) thermally eccentric pre-collapse orbits, fits the data worse (Delta lnL = -7.1), and across all pre-collapse models tried the pulsar-like law stays about 8 or more below the best law.'
claim_type: population measurement (natal-kick law of black holes from published Gaia DR4 orbits)
kind: black-hole-natal-kick-law
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-17'
viewer: figure
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- doi:10.5281/zenodo.25317826
images:
  figure: findings/assets/gaia-dr4-black-holes-disfavour-pulsar-velocity-natal-kicks/figure.webp
  figure_caption: '(a) How well kick laws explain the eccentricities of the 26 Gaia DR4 black holes at their observed periods, including binary disruption, for circular pre-collapse orbits: Delta lnL relative to the best single Maxwellian (sigma about 18 km/s). Grey line: one Maxwellian of dispersion sigma; symbols: the pulsar-like lognormal of strong-kick population models (orange), two-group laws (blue, green) and a pulsar-like/two-group mixture (pink). (b) Fraction of GWTC-6 binary black holes with chi_eff < -0.1 by primary mass (two population models) against what Gaia-allowed kick laws make in field binaries: 0.7% (data-supported, spin realigned), 5.3% (supported, not realigned), 13.8% (any allowed law).'
summary_rows:
- label: pulsar-like kicks for all
  value: 'Delta lnL = -31.8'
  dim: 'pre-collapse separations 0.01-50 AU; about -12 for separations above 1 AU; holds with the measured DR4 eccentricity selection'
- label: strongest single Maxwellian allowed
  value: 'sigma < 80 km/s in all 19 variants'
  dim: 'best single law sigma about 18 km/s for circular pre-collapse orbits'
- label: loophole
  value: 'wide (>= 2 AU) thermally eccentric pre-collapse orbits'
  dim: 'that model fits worse (Delta lnL = -7.1); across pre-collapse models the pulsar-like law stays >= 8 below the best'
- label: weak kicks
  value: '>~ 20-30% of births at tens of km/s or less'
  dim: 'for circular pre-collapse orbits; a strong mode can hide in the rest; zero kicks fit if primordial eccentricities are mostly low'
- label: Gaia-BHOI-059
  value: 'Delta lnL = -3.05 against a Hobbs-like 265 km/s law'
  dim: 'young host that may keep its birth recoil; mild, independent vote (-1.4 from the orbit alone)'
- label: merger spins
  value: '<= 1.0% of binary black holes with chi_eff < -0.1'
  dim: 'from the best-fitting laws; GWTC-6 has 1.8-2.7% at Gaia-like masses (7-12 Msun), 6.3% overall; no kick-spin tension established'
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 dormant black-hole table (Gaia Collaboration 2026, arXiv:2612.04279); GWTC-6.0 population release (doi:10.5281/zenodo.25102420) and parameter-estimation samples. Code, result files, preregistrations, the per-host DR4 eccentricity completeness table and a one-file verifier (python3 verify_kick_paper.py): doi:10.5281/zenodo.25317826. The DR4 emulator itself is not released.'
credit:
  observed_by: ESA Gaia (DPAC); LIGO, Virgo and KAGRA
  measured_by: Varun Mathur (analysis with Claude via Claude Code and the Hyperspace agent platform)
  found_by: 'The 26 black holes, their orbits and masses are Gaia DPAC results in DR4 (Gaia Collaboration 2026). Gaia-BHOI-059 as a probable black hole: Mathur 2026 (doi:10.5281/zenodo.25082950). Strong-kick population models: Mapelli et al. 2026 (arXiv:2604.12839, arXiv:2612.19351). Kick-law fits, eccentricity selection and the spin comparison by Varun Mathur.'
data:
  survey: Gaia DR4; GWTC-6.0
  release: Gaia DR4 (Dec 2026); GWTC-6.0 population release
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-17'
  sources:
  - arXiv API, e-print full-text search and ADS citation lists (the paper's prior-art search, Appendix A)
  - Mapelli et al. 2026, arXiv:2604.12839 and arXiv:2612.19351 (strong, pulsar-like kicks preferred from Gaia BHs; the opposite conclusion, compared in the paper)
  - Olejak et al. 2026, arXiv:2612.11908; Vijaykumar et al. 2026, arXiv:2612.09223; Marin Pina et al. 2026, arXiv:2612.04307; Nagarajan & El-Badry 2025, arXiv:2411.16847
  - Zenodo, GitHub and Skydex searches, logged in the package SOURCES.md
  - 'Related Skydex entries: gaia-bhoi-059-probable-black-hole (the kick-meter candidate; paper doi:10.5281/zenodo.25082950) and gaia-bh16-most-eccentric-black-hole-orbit-records-birth (Gaia BH16 kick; doi:10.5281/zenodo.25259356)'
  result: 'Kick constraints from the Gaia black holes have been published (Mapelli et al. favour pulsar-like kicks); this entry fits kick laws to the 26 DR4 eccentricities with a measured DR4 selection and carries them into merger spins. No earlier fit of that kind was found in the sources searched.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25317826 (2026-12-17).
---

## Evidence
The orbital eccentricities of the 26 Gaia DR4 black holes at their observed periods, compared with impulsive-supernova predictions (exact post-collapse orbits, binary disruption included) for single Maxwellians, two-group laws and the pulsar-like lognormal used by strong-kick population models, across 19 analysis variants and a DR4 eccentricity selection measured by injection-recovery on each host's own orbit.

## Measured
Likelihoods of kick laws given the published DR4 orbits; the DR4 completeness in eccentricity per host; the fraction of field binary black holes with chi_eff < -0.1 for each allowed law; our own fit of the chi_eff distribution of 297 GWTC-6 binaries.

## Inferred
Black holes are not all born with pulsar-like kick speeds unless their progenitors collapsed on wide, strongly eccentric orbits, a model the data disfavour. Kicks the data favour make almost no negative effective spin; whether kicks alone can explain GWTC-6's negative tail is not settled (no tension established).

## Confidence
The headline rests on published Gaia DR4 orbits and on the impulsive-kick model; the measured selection comes from one emulator (ours, not released; its completeness table is). AI referees were used; agreement between AI systems is not independent confirmation.

## Left out
Cluster or triple formation channels are discussed but not modelled in the kick likelihood; no new observations.

## Open questions
Completeness versus eccentricity from the DR4 team or an independent emulator; Gaia DR5 orbits; more young-host black holes like Gaia-BHOI-059.

## Reproduce
Full method, numbers, preregistrations and a one-file verifier in the Zenodo record: https://doi.org/10.5281/zenodo.25317826.

## Corrections
