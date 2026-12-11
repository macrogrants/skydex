---
id: gaia-dr4-rvs-black-hole-orbits-refuted-by-astrometry
name: Gaia astrometry refutes 94% of the black-hole-mass orbits it can judge in DR4 velocities
short_description: 1,404 black-hole-like orbits in Gaia's velocities; Gaia's own positions refute 790 of the 840 they can judge
subtitle: All-sky search of 0.70 billion Gaia DR4 RVS velocities · 790 of 840 judged orbits refuted · no secure black hole · BH1-3 pass the same test
claim: 'In the first all-sky search (to our knowledge) of the Gaia DR4 RVS epoch velocities for orbits DR4 did not publish, 1,404 orbits imply companion masses above 3 solar masses; DR4 epoch astrometry reaches a verdict on 840 and refutes 790 of them (94 +- 0.8%): the photocentre moves less than half as far as a dark companion requires, at a median predicted wobble of 48 sigma. No orbit remains a secure black-hole candidate, while Gaia BH1, BH2, BH3, J0553-1349 and three high-confidence DR4 black holes give kappa near 1.'
claim_type: null result (all-sky search; black-hole-mass orbits refuted by Gaia astrometry)
kind: black-hole-search
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
identifiers:
- doi:10.5281/zenodo.25103940
images:
  figure: findings/assets/gaia-dr4-rvs-black-hole-orbits-refuted-by-astrometry/figure.webp
  figure_caption: 'kappa = observed photocentre orbit / the orbit a dark companion requires (97.5th percentile) for the 966 testable black-hole-mass RV orbits; 790 lie below 0.5, where astrometry rules out a dark companion. Known black holes and neutron-star candidates (orange, 2.5th percentile) sit near kappa = 1.'
summary_rows:
- label: search
  value: 0.70 billion RVS velocities of 29.9 million stars
  dim: stars without a DR4 orbit; first such all-sky search, to our knowledge
- label: black-hole-mass orbits
  value: 1,404
  dim: M2 > 3 M☉ from the velocities alone
- label: refuted by astrometry
  value: 790 of 840 judged (94 ± 0.8%)
  dim: kappa < 0.5 at 97.5%; median predicted wobble 48σ
- label: controls
  value: kappa ≈ 1
  dim: Gaia BH1, BH2, BH3, J0553-1349, three high-confidence DR4 black holes, injected dark companions
- label: not excluded
  value: 26 of 966 testable (2.7%)
  dim: companion light found in 3 of the 9 dark-consistent ones; no secure black hole
- label: compact-companion candidates
  value: 3 neutron-star or massive-white-dwarf candidates + 1
  dim: among 69 dark-consistent orbits at 1.04-2.44 M☉
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 RVS epoch velocities and per-transit epoch astrometry (ESA Gaia archive; Flatiron Institute mirror). Full method, tables and numbers: doi:10.5281/zenodo.25103940.'
credit:
  observed_by: ESA Gaia (DPAC)
  measured_by: Varun Mathur (analysis with Claude via Claude Code and the Hyperspace agent platform)
  found_by: 'All-sky search, joint astrometry + velocity fits and verdicts by Varun Mathur. Joint fits of DR4 astrometry and velocities were also made by Rush (2026, Zenodo; same darkness ratio as kappa) and are supported by Price-Whelan''s harv sampler (2026); DPAC''s DR4 single-lined binary pipeline (Damerdji et al. 2026) searched the same velocities and did not publish these orbits.'
data:
  survey: Gaia DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Gaia DR4 non-single-star tables (stars with a published DR4 orbit excluded); DR4 rvs_two_body_orbit (Bashi et al. 2026) and nss_two_body_orbit_supp cross-match
  - Damerdji et al. 2026, arXiv:2612.07386 (DR4 single-lined binary pipeline)
  - Rush 2026, doi:10.5281/zenodo.24752647; Price-Whelan 2026, arXiv:2611.35085 (harv)
  - Chance 2026 ("paired 2" RV-scatter p-values, Zenodo 25020642); Zhao et al. 2026, arXiv:2612.09075; An et al. 2026, arXiv:2612.09953
  - Audit of 48 community DR4 deposits and index entries (488 named sources) and arXiv listings to 2026-12-11; SIMBAD, VSX and eclipsing-binary cross-matches of the survivors
  - Skydex existing findings (latest main checked by Gaia ID and 10-arcsec position against all 1,411 tested sources and controls; none of them has a Skydex entry)
  result: 'To our knowledge this is the first all-sky search for Keplerian orbits in the DR4 RVS epoch velocities that DPAC did not publish. None of the survivors or alerts appears among the 488 sources named in 48 community DR4 deposits and index entries. Joint astrometry + velocity fits of DR4 data are not new (Rush 2026; Price-Whelan 2026); the refutation of black-hole-mass RV orbits extends to DR4 epoch velocities what DR3 follow-up found for catalogue SB1 solutions.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25103940 (2026-12-11).
---

## Evidence
- For every black-hole-mass RV orbit, a joint fit of the DR4 per-transit astrometry and the RVS epochs measures kappa, the observed photocentre orbit divided by the orbit a dark companion must produce.
- Positive controls: Gaia BH1, BH2, BH3, J0553-1349 and three high-confidence DR4 black holes give kappa near 1, as do all testable injected dark companions.
- Negative controls: none of 4 testable DR4-refuted black-hole candidates is dark-consistent, while 39% of the testable neutron-star-mass orbits from the same pipeline are. Where the test is decisive (predicted wobble S/N above 20), 610 of 618 black-hole-mass orbits are refuted against 8 of 28 neutron-star-mass orbits.

- Search completeness and false-positive rate from injections through the whole pipeline: 73% of in-scope black-hole companions and 28% of neutron-star-mass companions are recovered end to end, and about 1.4% of ordinary binaries leak into the black-hole-mass selection (uncertain by a factor of about two).

## Measured
- 1,404 RV orbits imply M2 > 3 Msun from the velocities alone; DR4 astrometry reaches a verdict on 840, and for 790 of them (94 +- 0.8%) kappa < 0.5 at 97.5% confidence, at a median predicted wobble of 48 sigma.
- Of the 966 testable black-hole-mass orbits, 26 (2.7%) are not excluded; follow-up of the 9 dark-consistent ones finds companion light in 3 (one marginal).
- 69 orbits are dark-consistent at 1.04-2.44 Msun, 29 of them too faint for a single main-sequence companion.

## Inferred
- RV-only black-hole-mass orbits in the DR4 RVS epochs, where Gaia's astrometry can judge them, are almost never orbits around a dark companion. No orbit remains a secure black-hole candidate.
- Three of the dark-consistent orbits are neutron-star or massive-white-dwarf candidates; a fourth has a DR4 RVS orbit that the Gaia epochs reject.

## Confidence
The refutations are statements about the fitted RV orbits; kappa intervals of untestable orbits under-cover, and at low signal-to-noise the test does not separate a dark companion from one supplying about a quarter of the light. Agreement between AI systems used in the analysis is not independent confirmation.

## Skydex entries tested
None: no Skydex entry covers any of the 1,411 orbits and controls this search tested (checked by Gaia ID and position). Skydex entries on stars with a published DR4 orbit lie outside this search, which excludes them by design.

## Left out
Of the 1,404 orbits, 5 have no downloadable epoch data; of the 1,399 fitted, 123 are partial orbits longer than the DR4 span and 310 are untestable (predicted wobble too small), so they are not judged.

## Open questions
- Two or three high-resolution spectra of each of the four compact-companion candidates near their predicted velocity extremes (2027) fix K and search for a second star.
- Gaia DR5 astrometry will close the long-period orbits.

## Reproduce
Full method, tables, ephemerides and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25103940. All inputs are public.

## Corrections
