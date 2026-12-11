---
id: first-census-black-hole-binaries-within-490-light-years
name: 'First census within 490 light-years: only Gaia BH27 needs a black-hole partner'
short_description: Black-hole partner ruled out for 21,058 stars within 490 light-years; only the black hole BH27 needs one
subtitle: Gaia DR4 + archival astrometry · 150 pc (490 ly) · fewer than 2.6 black-hole binaries at 0.3-5 yr (90%) · 661 injections, none excluded
claim: 'The first volume-limited census of dormant black-hole binaries near the Sun rules out a black-hole companion of 3 solar masses or more for 21,058 stars within 150 pc (490 light-years) and finds that no star there other than the black hole Gaia BH27 requires one; this sets the first limit on such systems nearby, fewer than 2.6 with periods of 0.3-5 yr and companions brighter than G = 19 (90 per cent). Lone black holes and very wide pairs are beyond this test.'
claim_type: census and upper limit (null result beyond the known black hole Gaia BH27)
kind: black-hole-binary-census
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- doi:10.5281/zenodo.25103987
images:
  figure: findings/assets/first-census-black-hole-binaries-within-490-light-years/figure.webp
  figure_caption: 'Number of dormant black-hole binaries closer than distance d. Blue: Gaia DR4 high-confidence sample (dotted: d^3 extrapolation from its count within 500 pc). Star: Gaia BH27. Orange: this census, 90% upper limit within 150 pc for periods of 0.3-30 yr. Green: expectation within 150 pc for 10^5 Galactic black-hole + star binaries.'
summary_rows:
- label: limit, 0.3-5 yr
  value: < 2.6 black-hole binaries within 150 pc
  dim: 90%; 3.1 with conservative efficiencies; density < 185 kpc^-3; companions G ≤ 19
- label: limit, 0.3-30 yr
  value: < 4.7 systems, counting BH27
  dim: up to 5.7 under conservative assumptions
- label: stars cleared
  value: 21,058
  dim: black-hole companion (≥ 3 M☉) excluded
- label: DR4 orbits
  value: 18,879 of 18,880 rule out a black hole
  dim: well-measured orbits, stars with G < 13.2
- label: injections
  value: 661 black holes, none excluded
  dim: at least 88% recovered below 5 yr
- label: resolved alarms
  value: LSPM J0841+5809 0.61 M☉ · HD 90542 0.72 M☉
  dim: ordinary companions, not black holes
- label: models
  value: 0.29-1.1 expected within 150 pc
  dim: 10^5 Galactic black-hole + star binaries; consistent with the census
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 nss_two_body_orbit, nss_acceleration_astro, gaia_source and bh_two_body_orbit (ESA archive); DR4 epoch astrometry, RVS epoch velocities and residual images; Gaia DR3 counts; Hipparcos intermediate data; Tycho-2, AC 2000.2, 2MASS, UCAC5, URAT1, SDSS DR16, HGCA (VizieR); Pan-STARRS1 detections (MAST); DSS plate scans (STScI). Full method and numbers: doi:10.5281/zenodo.25103987.'
credit:
  observed_by: ESA Gaia (DPAC); Hipparcos; Tycho-2; AC 2000.2; 2MASS; UCAC5; URAT1; SDSS; Pan-STARRS1; Digitized Sky Surveys
  measured_by: Varun Mathur (analysis with Claude via Claude Code and the Hyperspace agent platform)
  found_by: 'Census and limit by Varun Mathur. Its one detection, the black hole Gaia BH27, was reported by Kareem El-Badry (2026; preprint withdrawn) and confirmed independently from public data by Varun Mathur (2026; doi:10.5281/zenodo.25084091; Skydex gaia-bh27-nearest-black-hole-independent-confirmation). The Gaia DR4 black-hole catalogue is by the Gaia Collaboration (Mazeh et al. 2026).'
data:
  survey: Gaia DR4 + archival astrometry
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - arXiv full text and the Gaia DR4 literature to 2026-12-10 (the paper's prior-art search)
  - Gaia DR4 dormant black-hole catalogue (Gaia Collaboration, Mazeh et al. 2026, arXiv:2612.04279)
  - El-Badry 2026, arXiv:2612.05617 (Gaia BH27; preprint withdrawn)
  - Skydex gaia-bh27-nearest-black-hole-independent-confirmation (Varun Mathur; this census counts BH27 as its one detection and makes no new claim about it)
  - 'Skydex entries tested (the census tests only the black-hole question, a dark companion of 3 solar masses or more):'
  - 'gaia-dr4-30-accelerating-wd-binaries-250pc (N. Andrews): consistent; its lead source, Gaia DR4 4557629495620225792, is the black hole Gaia BH27, the census''s one detection'
  - 'gaia-dr4-hr-9107 (N. Andrews): no black hole; the census''s DR4-orbit Monte Carlo gives 1.24 solar masses (3 sigma 0.84-1.78) for a main-sequence host mass, so 3 solar masses or more is excluded; the entry''s neutron-star-range claim is not tested here'
  - '2mass-j10302767-3124042 (R. Bhatt): consistent; the census''s all-magnitude orbit channel gives 1.28 solar masses (95% 1.20-1.37), no black hole'
  - 'gaia-dr4-wd-dark-companions (N. Andrews), member Gaia DR4 3893966162580541184 (113 pc): consistent; 0.83 solar masses (95% 0.69-0.98), no black hole'
  - 'wd-1917-386 (R. Martin): undecided; with the 2018 refocus step modelled the best-fit dark companion is 0.05 solar masses, but 3 solar masses or more on an eccentric long-period orbit cannot be excluded (it stays among the stars that still allow a black hole)'
  - Skydex dark-companion and black-hole entries checked by Gaia source id against every census sample; none other claims a companion of 3 solar masses or more within 150 pc
  result: 'No previous volume-limited census of dormant black holes was found: earlier work searched the DR4 orbital solutions at all distances (the DR4 black-hole catalogue, whose nearest high-confidence member, Gaia BH21, lies at 202 pc) or re-examined individual candidates. Gaia BH27 is the census''s one detection; it already has its own Skydex entry, and this entry is about the census and the limit, not about BH27.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25103987 (2026-12-11).
---

## Evidence
- Every Gaia DR4 astrometric channel within 150 pc is tested: all DR4 orbital solutions (28,873 orbits of stars with G < 13.2, and fainter hosts through a mass-function cut), refits of 1,940 stars with poorly determined orbits, and epoch-astrometry refits of 865 noisy or accelerating stars.
- Stars that Gaia alone cannot decide are fitted again with 20-120 yr of archival positions (Hipparcos, Tycho-2, AC 2000.2, 2MASS, UCAC5, URAT1, SDSS, Pan-STARRS1, photographic plates) and Gaia RVS epoch velocities, with and without an eccentricity cap.
- Completeness comes from injection: 661 black holes injected into the real transit times, scan angles and errors of real and emulated hosts; none was falsely excluded, and at least 88 per cent below 5 yr were recovered, including entry into the samples.
- Exclusion rule: a companion of 3 solar masses or more is excluded when the scaled profile likelihood gives D(M2 ≥ 3) = Δχ²/s ≥ 9 at every period from 20 d to 100 yr (Gaia alone) or to 500 yr (with Hipparcos-Gaia accelerations, archival positions or the RVS trend).
- False exclusions: none of the 661 injected black holes was excluded.
- Controls: Gaia BH27 is recovered and flagged by the unchanged refit pipeline; the DR4 residual images recover PZ Tel b.

## Measured
- Black-hole companion (≥ 3 solar masses) excluded for 21,058 stars within 150 pc; DR4 rules one out in 18,879 of its 18,880 well-measured orbits of stars brighter than G = 13.2.
- Two apparent nearby black holes resolved: LSPM J0841+5809 has a 0.61 ± 0.03 solar-mass companion on a 15.1-yr orbit (most likely a cool white dwarf), and HD 90542 a 0.72 solar-mass companion (its alarm came from a Tycho-2 epoch error).

## Inferred
- Fewer than 2.6 black-hole binaries with P = 0.3-5 yr and companions brighter than G = 19 lie within 150 pc (90 per cent; 3.1 with conservative efficiencies), a density below 185 kpc^-3; for 0.3-30 yr, counting BH27, fewer than 4.7 (up to 5.7 under conservative assumptions).
- Galactic models with about 10^5 black-hole + star binaries predict 0.29-1.1 within 150 pc, consistent with the census; the volume is just large enough to reach the predicted abundance, not to test it.

## Confidence
The limits are computed (classical Poisson limits divided by injection-measured efficiencies). Limits above 15 yr are weaker for 3-5 solar-mass black holes. AI agreement is not independent confirmation.

## Left out
- Hosts fainter than G = 19, lone black holes and very wide pairs are outside the census.
- HIP 20713 (46 pc), a Hyades F star whose 1965 single-lined orbit implies a companion of about 4 solar masses or more at face value, is outside the census channels: it has no DR4 non-single-star solution and lies 1.3 mag above the main sequence, so it fails the sequence cut of the epoch refits. A companion study of the Hyades leaves this case open.
- Some stars still allow, but do not require, a black hole, mostly on long-period arcs: 43 from the high-RUWE and acceleration channels after the archival baselines, plus faint white-dwarf accelerators, unconstrained stars at 130-150 pc and stars with poorly determined DR4 orbits.

## Open questions
- One radial velocity per remaining allowed star (for the 43 stars of the decisive table, the best allowed black-hole orbit changes the velocity by a median 7 km/s between 2017.5 and 2027.5) and Gaia DR5 will settle most of the rest.

## Skydex entries tested
The census tests one question for each star: is there a dark companion of 3 solar masses or more? Entries matched by Gaia source id:
- **gaia-dr4-30-accelerating-wd-binaries-250pc** (N. Andrews): consistent. Its lead source, Gaia DR4 4557629495620225792, is the black hole Gaia BH27, the census's one detection.
- **gaia-dr4-hr-9107** (N. Andrews): no black hole. The DR4-orbit Monte Carlo gives 1.24 solar masses (3σ 0.84-1.78) for a main-sequence host mass. The entry's neutron-star-range claim (≥ 1.63 solar masses for a subgiant host) is not tested here.
- **2mass-j10302767-3124042** (R. Bhatt): consistent. The all-magnitude orbit channel gives 1.28 solar masses (95% 1.20-1.37); no black hole.
- **gaia-dr4-wd-dark-companions** (N. Andrews), member Gaia DR4 3893966162580541184 at 113 pc: consistent. 0.83 solar masses (95% 0.69-0.98); no black hole.
- **wd-1917-386** (R. Martin): undecided. With the 2018 refocus step modelled, the best-fit dark companion is 0.05 solar masses, but a companion of 3 solar masses or more on an eccentric long-period orbit cannot be excluded; the star stays among those that still allow a black hole.

## Reproduce
Full method, query recipes and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25103987.

## Corrections
