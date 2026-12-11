---
id: gaia-dr4-white-dwarf-black-hole-sweep-31509
name: 'Blind search of 31,509 white-dwarf candidates: no new black hole, Gaia BH21 recovered on its own'
short_description: Gaia DR4 raw astrometry of 31,509 white-dwarf candidates holds no new black hole; the sweep re-finds Gaia BH21
subtitle: Gaia DR4 epoch astrometry · 1,657 sources fitted, 765 within the noise gate · all 26 heavier companions already DR4 orbits
claim: 'A blind screen of the Gaia DR4 epoch astrometry of 31,509 white-dwarf candidates with excess astrometric noise or DR4 orbits finds no new black hole: of the 1,657 sources with enough clean transits to fit, 765 fit within the noise gate, and their only black-hole-mass orbit is the DR4 catalogue candidate Gaia BH21, recovered blind from the raw epochs; all 26 orbits implying 1-1.78 solar-mass companions are known DR4 orbital solutions.'
claim_type: null result (blind search; recovers the known candidate Gaia BH21)
kind: white-dwarf-black-hole-search
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- doi:10.5281/zenodo.25104153
images:
  figure: findings/assets/gaia-dr4-white-dwarf-black-hole-sweep-31509/figure.webp
  figure_caption: '(a) Best-fit period and companion mass (from the screen''s mass function, for a 0.6 solar-mass white dwarf) of the significant orbits among the 1,657 fitted sources: blue, the 26 orbits with M2 of 1 solar mass or more, all known DR4 orbital solutions; filled star, Gaia BH21; open star, the black hole Gaia BH27 from the earlier pilot screen; crosses, rejected high-mass-function fits. (b) Recovery of 3-30 solar-mass companions injected into the real epoch geometry of 14 white dwarfs.'
summary_rows:
- label: screened
  value: 31,509 white-dwarf candidates
  dim: 99.84% of a 31,561-source queue; RUWE > 2 or a DR4 orbit
- label: fitted
  value: 1,657 with ≥ 50 clean transits
  dim: 765 within the noise gate (χ²/ν < 5)
- label: black-hole-mass orbits
  value: only Gaia BH21
  dim: the DR4 catalogue candidate, recovered blind
- label: heavier companions
  value: 26 at 1-1.78 M☉, all DR4 orbital solutions
  dim: median period difference 0.3%
- label: earlier pilot
  value: 619 sources; passed only the black hole Gaia BH27
  dim: not re-screened in this sweep
- label: injections
  value: 98% recovered below 8 yr; 13% at 16-40 yr
  dim: 3-30 M☉ companions, real DR4 epoch geometry
- label: long-period limit
  value: < 4.3 x 10^-4 white dwarf + black hole per white dwarf
  dim: 8-110 yr, 90%; < 2.5 x 10^-4 if BH27 is not counted; unchanged by the sweep
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry (DZA mirror of the ESA DR4 epoch data) and gaia_source; Gaia DR4 nss_two_body_orbit and bh_two_body_orbit (ESA archive). The screen is that of doi:10.5281/zenodo.25084091. Fits, alerts, vetting tables and code are available from the author on request. Method and numbers: doi:10.5281/zenodo.25104153.'
credit:
  observed_by: ESA Gaia (DPAC)
  measured_by: Varun Mathur (analysis with Claude via Claude Code and the Hyperspace agent platform)
  found_by: 'Sweep by Varun Mathur. Gaia BH21 was found by Gaia DPAC (DR4 catalogue of dormant black-hole candidates, Gaia Collaboration, Mazeh et al. 2026); all 26 heavier companions are Gaia DR4 orbital solutions; the black hole Gaia BH27 was reported by Kareem El-Badry (2026; preprint withdrawn) and confirmed independently by Varun Mathur (2026; doi:10.5281/zenodo.25084091).'
data:
  survey: Gaia DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Gaia DR4 dormant black-hole catalogue (Gaia Collaboration, Mazeh et al. 2026, arXiv:2612.04279) and DR4 orbital solutions
  - Nelemans et al. 2026, arXiv:2611.36976 (white dwarf + compact-object candidate list)
  - Russell 2026, Zenodo doi:10.5281/zenodo.25017614 (Gaia DR4 white-dwarf astrometric orbits)
  - Myung 2026, Zenodo record 24770894 (J1039+1739, the heaviest of the 26)
  - Skydex gaia-bh27-nearest-black-hole-independent-confirmation (Varun Mathur)
  - 'Skydex entry tested: gaia-dr4-wd-dark-companions (N. Andrews): consistent, no black hole required; all three DR4 orbits recovered blind (P = 929, 817 and 247 d); for a 0.6 solar-mass white dwarf the screen''s 3-sigma minimum companion masses are 1.10, 1.06 and 0.03 solar masses'
  - 'Skydex entry tested: gaia-dr4-30-accelerating-wd-binaries-250pc (N. Andrews): consistent, no black hole required for the two members in this sweep (3-sigma minimum companion masses 0.63 and 0.22 solar masses for 0.6 solar-mass white dwarfs); its lead source is the black hole Gaia BH27, passed by our earlier pilot'
  - 'Skydex entry tested: gaia-dr4-preregistered-predictions (J. Wallner): consistent; the orbit of Gaia DR3/DR4 2813020961166816512 is recovered blind at P = 247.4 d (entry: 247.7 d)'
  result: 'No new object is claimed. The sweep''s one black-hole-mass orbit is the known DR4 candidate Gaia BH21, and all 26 heavier companions it found are known DR4 orbital solutions (several are in published or posted white dwarf + compact-object lists). This entry reports the search and its null result.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25104153 (2026-12-11).
---

## Evidence
- Each source is screened with the unchanged two-stage code used to find Gaia BH27 in a 619-source pilot: blended and multi-peak transits removed, then a profile likelihood in period (30 d to 110 yr) with gates fixed before the sweep (≥ 50 transits, χ²/ν < 2 or relaxed < 5, Δχ² > 100).
- Blind recovery: the screen finds the DR4 catalogue candidate Gaia BH21 from the raw epochs, and recovers all 26 known DR4 orbits with 1-1.78 solar-mass companions with a median period difference of 0.3%.
- The other 104 high-mass-function alerts are grid-edge or aliased fits, or known orbits, judged by a plausibility rule written for the sweep's alert watcher.
- Null test: none of the noise-only injection trials passes the gates.

## Measured
- 31,509 screened; 1,657 with at least 50 clean transits; 765 within the noise gate.
- Injections into real DR4 epoch geometry recover 98% of 3-30 solar-mass companions below 8 yr, 82% at 8-16 yr and 13% at 16-40 yr; no noise-only trial passes.

## Inferred
- The sweep adds no well-measured white-dwarf host at long periods, so the earlier limit of fewer than 4.3 x 10^-4 white dwarf + black hole per white dwarf at 8-110 yr (2.5 x 10^-4 if BH27 is not counted; 90%) stands.

## Confidence
The null result is bounded by what the data can test: 29,852 sources have too few clean transits, and the injection recoveries are upper bounds (Gaussian noise at the formal errors). The sources are white-dwarf candidates on the white-dwarf locus, not confirmed white dwarfs. AI agreement is not independent confirmation.

## Left out
- 52 queued sources that could not be fetched from the DZA mirror.
- Sources already screened in the earlier pilot, including Gaia BH27.

## Open questions
- Gaia DR5's longer baseline, which would bring long-period orbits within reach.

## Skydex entries tested
Entries whose sources were screened in this sweep (matched by Gaia source id):
- **gaia-dr4-wd-dark-companions** (N. Andrews): consistent, no black hole required. All three DR4 orbits are recovered blind (P = 929, 817 and 247 d); for a 0.6 solar-mass white dwarf, the screen's 3σ minimum companion masses are 1.10 (Gaia DR4 6421088124566374912), 1.06 (3893966162580541184) and 0.03 (2813020961166816512) solar masses.
- **gaia-dr4-30-accelerating-wd-binaries-250pc** (N. Andrews): consistent, no black hole required for the two members screened here (Gaia DR4 1684128763493271040 and 6626657040444220928; 3σ minimum companion masses 0.63 and 0.22 solar masses for 0.6 solar-mass white dwarfs). Its lead source is the black hole Gaia BH27, passed by our earlier pilot.
- **gaia-dr4-preregistered-predictions** (J. Wallner): consistent. The orbit of 2813020961166816512 is recovered blind at P = 247.4 d (entry: 247.7 d).

## Reproduce
Method and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104153.

## Corrections
