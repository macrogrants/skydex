---
id: rv-surveys-gaia-dr4-black-hole-search-bg-gem
name: '62,000 stars with shifting velocities searched for black holes: only BG Gem passes, found blind'
short_description: Blind black-hole search of 61,992 velocity-variable stars recovers only BG Gem, a known candidate
subtitle: APOGEE + LAMOST + GALAH velocities fitted with Gaia DR4 epoch RVs · 1,222 joint fits · no new candidate · completeness ≤ 23%
claim: 'A blind search of 61,992 radial-velocity-variable stars from APOGEE, LAMOST and GALAH, fitted jointly with Gaia DR4 epoch velocities, finds one companion whose 3-sigma minimum mass exceeds 2.5 solar masses for any host: BG Gem, a published black-hole candidate (Benson et al. 2000; Kenyon et al. 2002) whose nature is still open, recovered without being told where to look. No new candidate passes, in a search that detects at most 23 ± 3% of Gaia BH1-like binaries.'
claim_type: null result (blind search) with independent recovery of a published candidate
kind: black-hole-search
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: 90.87837
  dec_deg: 27.69739
  epoch_mjd: 57388.0
identifiers:
- BG Gem
- Gaia DR4 3430457002856349952
- doi:10.5281/zenodo.25104130
images:
  figure: findings/assets/rv-surveys-gaia-dr4-black-hole-search-bg-gem/figure.webp
  figure_caption: '(a) Period and 3σ lower bound on the mass function for the 1,103 converged joint fits of ground-survey and Gaia DR4 epoch RVs: blue passes every quality test, grey fails at least one; dashed line 2.5 M☉. (b) BG Gem recovered blind: Gaia DR4 RVS (23 epochs) and LAMOST MRS (6 nights).'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: sample
  value: 61,992 RV-variable stars
  dim: 29,509 APOGEE, 32,479 LAMOST, 1,046 GALAH; 1,222 fitted jointly with Gaia DR4 epoch RVs
- label: BG Gem (blind)
  value: P = 91.58 ± 0.03 d · f(M) = 4.2 M☉
  dim: K = 76.2 ± 1.5 km/s; 3σ floor ≥ 3.0 M☉ for any host; 6 LAMOST nights + 23 RVS epochs
- label: new candidates
  value: none
  dim: 403 formally massive fits all fail quality tests or lack data (40 untested)
- label: completeness
  value: ≤ 23 ± 3% of Gaia BH1-like binaries
  dim: 17% after real-data χ² failures; 45% of 60-d, 13% of 800-d orbits
- label: limit
  value: fewer than ~20 further BH1-like binaries
  dim: among 16,730 LAMOST RV-variable stars with G < 14.5 (95%)
- label: neutron-star candidates
  value: 4 published ones recovered
  dim: including J0008+0128, without DR4 orbits; minimum masses 1.2-1.5 M☉
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'APOGEE (SDSS DR20), LAMOST MRS DR12 and GALAH DR4 radial velocities; Gaia DR4 epoch RVs and orbit tables (ESA Gaia archive). Candidate and failed-fit tables deposited with the paper: doi:10.5281/zenodo.25104130.'
credit:
  observed_by: SDSS/APOGEE; LAMOST; GALAH; ESA Gaia (DPAC)
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'BG Gem: published black-hole candidate (Benson et al. 2000; Kenyon et al. 2002); joint Gaia DR4 astrometry + RV constraint by Wen & Liao (2026, arXiv:2612.06390). The four neutron-star candidates are published (including J0008+0128; Zhao et al.). Blind search, joint fits, injections and the failure catalogue by Varun Mathur.'
data:
  survey: APOGEE + LAMOST + GALAH + Gaia DR4
  release: SDSS DR20, LAMOST MRS DR12, GALAH DR4, Gaia DR4
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Benson et al. 2000 (AJ; BG Gem eclipsing binary, 91.645-d period)
  - Kenyon et al. 2002 (ApJ; black hole or disk-shrouded B star)
  - Wen & Liao 2026, arXiv:2612.06390 (BG Gem in Gaia DR4; f(M) 3.90 +0.40/-0.36 M☉)
  - Zhao et al. 2026, arXiv:2612.09075 (DR4 neutron-star candidates)
  - SIMBAD and NED (V* BG Gem); ALeRCE/ZTF alert objects ZTF17aacpchm and ZTF17aaaslob (BG Gem's known variability); OpenAlex (Skydex checker)
  - 'Skydex entries tested: none (no Skydex identifier matches any of the 449 candidate or failed massive fits)'
  result: 'BG Gem is a published black-hole candidate (Benson et al. 2000; Kenyon et al. 2002) whose nature remains open; Wen & Liao (2026) constrained it with Gaia DR4. This entry is a blind recovery and a null result for new systems, not a discovery claim. No Skydex entry covers BG Gem or any of the failed massive fits.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25104130 (2026-12-11).
---

## Evidence
- Method: 61,992 RV-variable stars from APOGEE, LAMOST MRS and GALAH were screened for large implied companions; the 1,222 with the largest were fitted jointly with Gaia DR4 epoch RVs (no DR4 orbital solutions used), then quality-tested (χ², Gaia epoch-velocity consistency, line width and temperature, pulsation, double lines, survey offsets, moonlit nights).
- BG Gem is recovered blind: P = 91.58 ± 0.03 d, 2.2σ (0.07%) from its 91.645-d eclipsing period, with f(M) agreeing with Wen & Liao's joint Gaia DR4 fit.
- Positive controls: Gaia RVs alone recover Gaia BH2 and BH3; the pipeline recovers four published neutron-star candidates without DR4 orbits.

## Measured
- BG Gem: K = 76.2 ± 1.5 km/s, f(M) = 4.2 M☉, 3σ floor ≥ 3.0 M☉ for any host mass (6 LAMOST nights + 23 RVS epochs).
- 403 fits that formally imply a companion above 2.5 M☉ all fail quality tests or lack data; Gaia epoch velocities contradict 143 of them; 40 fail only for lack of data or on χ² alone and remain untested. 17 binaries exceed 2.5 M☉ only at uncertain 2.6-7.1 M☉ Gaia host masses, where a luminous companion is not excluded.

## Inferred
- End-to-end injections on real LAMOST and Gaia cadences: the search detects at most 23 ± 3% of Gaia BH1-like binaries (17% after real-data χ² failures), 45% of 60-d and 13% of 800-d orbits of similar mass function, so fewer than about 20 further BH1-like binaries are present among the 16,730 arm-consistent LAMOST RV-variable stars with G < 14.5 (95% confidence).

## Confidence
The BG Gem recovery and the null result are computed; the completeness uses Gaussian noise with a χ²-failure adjustment, a stated limitation. Whether BG Gem's companion is a black hole or a disk-shrouded B star remains open. AI agreement is not independent confirmation.

## Skydex entries tested
None: no existing Skydex entry covers BG Gem, the four neutron-star candidates or any of the 449 candidate and failed massive fits (cross-match by Gaia source id and name, 2026-12-11).

## Left out
40 formally massive fits that fail only for lack of data or on χ² alone are untested and are listed in the deposited table.

## Open questions
- Spectroscopy that separates a black hole from a disk-shrouded B star in BG Gem.
- A residual-bootstrap noise model in place of the χ²-failure adjustment; injections for the APOGEE arm.

## Reproduce
Full method, the candidate table and the failed-fit catalogue are deposited with the Zenodo paper: https://doi.org/10.5281/zenodo.25104130.

## Corrections
