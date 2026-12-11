---
id: white-dwarf-black-hole-close-companion-rate-gaia-dr4
name: About 1 in 100,000 young white dwarfs has a black-hole partner on a close orbit
short_description: First rate estimate, to our knowledge, of close black-hole companions to young white dwarfs, from Gaia BH21
subtitle: Gaia DR4 · one detection (the candidate Gaia BH21) at periods of 30-1500 d · DR4 orbit selection emulated on 290,699 young white dwarfs
claim: 'Gaia DR4 holds one detached white dwarf + black-hole binary at periods of 30-1500 d, the astrometric candidate Gaia BH21; emulating the DR4 orbit selection on 290,699 young white dwarfs gives, to our knowledge, the first estimate of this occurrence rate, 1.3 x 10^-5 per young white dwarf (field-like hosts, log-flat periods; within a factor of 12 across alternatives), conditional on BH21 being a genuine white dwarf + black hole, and below 5.0 x 10^-5 (90%) under these assumptions whether or not BH21 is real.'
claim_type: first occurrence-rate estimate (population measurement, conditional on the candidate Gaia BH21)
kind: white-dwarf-black-hole-binary-rate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- doi:10.5281/zenodo.25104018
images:
  figure: findings/assets/white-dwarf-black-hole-close-companion-rate-gaia-dr4/figure.webp
  figure_caption: '(a) Companion mass against period for all 650 Gaia DR4 orbits of white-dwarf-locus sources at 30-1500 d: only Gaia BH21 (star) lies above 2.3 solar masses. (b) The occurrence rate per young white dwarf: best value and 90% interval for field-like hosts and log-flat periods, and the range across host populations, period distributions and a pessimistic completeness (grey).'
summary_rows:
- label: occurrence rate
  value: 1.3 x 10^-5 per young white dwarf
  dim: 90% interval 6.5 x 10^-7 to 6.0 x 10^-5; within a factor of 12 across alternatives
- label: upper limit
  value: < 5.0 x 10^-5 (90%)
  dim: whether or not BH21 is real, under the same assumptions
- label: orbit window
  value: P = 30-1500 d (one month to four years)
  dim: wider pairs such as the black hole Gaia BH27 (16-yr orbit) are not counted
- label: detection
  value: Gaia BH21, 0.37 M☉ white dwarf + 10.2 M☉ dark companion
  dim: astrometric candidate, P = 172.8 d; the only companion above 2.3 M☉ among 949 DR4 white-dwarf-locus orbits
- label: SeBa forecast test
  value: 65 within 200 pc (Nelemans et al. 2026) exceeds the data
  dim: unless the emulator overstates detection volumes 4.5-8.7x (1.7-4.8x within 200 pc)
- label: natal kicks
  value: full kicks disfavoured by the count, P(N ≥ 1) = 0.021
  dim: delayed engine, if BH21 formed in isolation; BH21-like systems themselves are nearly insensitive to kick strength
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 nss_two_body_orbit and bh_two_body_orbit, epoch astrometry and gaia_source (ESA archive); Montreal white-dwarf cooling tables (Bedard et al. 2020); COSMIC population synthesis. Full method, reproduction appendix and numbers: doi:10.5281/zenodo.25104018.'
credit:
  observed_by: ESA Gaia (DPAC)
  measured_by: Varun Mathur (analysis with Claude via Claude Code and the Hyperspace agent platform)
  found_by: 'Rate estimate by Varun Mathur. Gaia BH21 was found by Gaia DPAC and listed in the DR4 catalogue of dormant black-hole candidates (Gaia Collaboration, Mazeh et al. 2026); its formation in isolation was modelled by Santos-Garcia et al. (2026); the SeBa forecast tested here is by Nelemans et al. (2026).'
data:
  survey: Gaia DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - arXiv API and web search, Zenodo and the DR4 literature, 2026-12-10 (the paper's prior-art search)
  - Gaia DR4 dormant black-hole catalogue (Gaia Collaboration, Mazeh et al. 2026, arXiv:2612.04279)
  - Nelemans et al. 2026, arXiv:2611.36976 (SeBa forecast of white dwarf + black hole binaries)
  - Santos-Garcia et al. 2026, arXiv:2612.11420 (formation of Gaia BH21)
  - El-Badry 2026, arXiv:2612.05617 (the black hole Gaia BH27; preprint withdrawn) and Mathur 2026, doi:10.5281/zenodo.25084091 (independent confirmation)
  - Skydex findings (no entry for Gaia BH21; gaia-bh27-nearest-black-hole-independent-confirmation lies outside the period window; no entry claims a white dwarf + black hole from a DR4 orbit)
  - 'Skydex entry tested: gaia-dr4-wd-dark-companions (N. Andrews): consistent, no black hole; in the census of DR4 white-dwarf-locus orbits its three companions have median masses of 0.83 (Gaia DR4 6421088124566374912), 0.82 (3893966162580541184) and 0.018 (2813020961166816512) solar masses, with P(M2 > 2.3 solar masses) = 0 for each, using photometric white-dwarf host masses'
  result: 'No earlier estimate of the white dwarf + black-hole occurrence rate from Gaia DR4 was found, to our knowledge. Gaia BH21 itself was found by Gaia DPAC; this entry claims the rate, not the object. Every result that uses the detection is conditional on BH21 being a genuine detached white dwarf + black hole.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25104018 (2026-12-11).
---

## Evidence
- Among all 949 Gaia DR4 orbits of white-dwarf-locus sources, BH21 is the only dark companion above 2.3 solar masses by median mass; with or without clean cuts the count at 30-1500 d is the same.
- The DR4 orbit selection is emulated on the real transit times, scan angles and errors of white-dwarf hosts and applied to 290,699 young white dwarfs; injections give the completeness.
- The rate is reported with its 90% interval and with the spread across host populations, period distributions and a pessimistic completeness (a factor of 12); a zero-detection upper limit is given in case BH21 is not real.
- BH21 is catalogued only because DR4 dropped the DR3 parallax cut, which 54% of the 913 well-constrained white-dwarf orbits fail.

## Measured
- One detection (BH21: 0.37 ± 0.03 solar-mass white dwarf, 10.2 (+0.8/-0.7) solar-mass dark companion, P = 172.8 d, about 200 pc).

## Inferred
- Rate 1.3 x 10^-5 per young white dwarf for field-like hosts and log-flat periods at 30-1500 d (90% interval 6.5 x 10^-7 to 6.0 x 10^-5), within a factor of 12 across host populations, period distributions and completeness; below 5.0 x 10^-5 (90%) whether or not BH21 is real.
- The SeBa estimate of Nelemans et al. (2026), 65 such binaries within 200 pc, exceeds the data unless the emulator overstates detection volumes 4.5-8.7x (1.7-4.8x within 200 pc, inside the emulator's possible 2-4x excess over gaiamock). Under their DR3-like cuts, DR4 holds no white dwarf + black hole within 200 pc at any period, against at least 2.5-5 expected (P = 0.007-0.08).
- If BH21 formed in isolation, the count disfavours full natal kicks under the delayed engine (P(N ≥ 1) = 0.021; likelihood ratio about 9 against fallback-scaled kicks); with its helium-core host included, full and fallback-scaled kicks fit equally well, and black holes from 20-40 solar-mass progenitors without kicks are modestly preferred.

## Confidence
Computed, but conditional: on BH21 being a genuine detached white dwarf + black hole (it is an astrometric candidate with no spectroscopic orbit yet), and on a Fisher-forecast emulator of the DR4 selection. AI agreement is not independent confirmation.

## Left out
Orbits outside 30-1500 d, including the 16-yr black hole Gaia BH27.

## Open questions
- A spectroscopic orbit of BH21 (K about 28 km/s; 6-8 medium-resolution spectra over one 173-d orbit on an 8-m telescope).
- An orbit-fitting emulator of the DR4 selection (simulated DR4 epoch astrometry passed through the actual non-single-star cascade).

## Skydex entries tested
- **gaia-dr4-wd-dark-companions** (N. Andrews): consistent, no black hole. In this paper's census of Gaia DR4 white-dwarf-locus orbits (photometric host masses), the three companions have median masses of 0.83 (Gaia DR4 6421088124566374912), 0.82 (3893966162580541184) and 0.018 (2813020961166816512) solar masses, with zero probability above 2.3 solar masses.
- No Skydex entry claims a white dwarf + black hole from a DR4 orbit; Gaia BH21 has no Skydex entry.

## Reproduce
Full method, reproduction appendix and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104018.

## Corrections
