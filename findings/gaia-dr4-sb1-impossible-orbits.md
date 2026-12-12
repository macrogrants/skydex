---
id: gaia-dr4-sb1-impossible-orbits
name: 1 in 11 short-period Gaia DR4 single-lined orbits is impossible
batch_count: 14054
short_description: 14,054 Gaia DR4 binary orbits put the star inside an orbit too small to hold it
subtitle: Gaia DR4 nss_two_body_orbit · SB1 family, P < 20 d · FLAME radius vs the largest Roche lobe any companion allows
claim: '14,054 of the 154,532 Gaia DR4 SB1-family orbits with P < 20 d (9.1%) are physically impossible: at its 2-sigma-smallest FLAME radius the star is larger than 0.8167 a, the largest Roche lobe any companion could give it at its 2-sigma-largest mass. Population tests show most are not orbits at the catalogue period (most stars are velocity-variable: pulsation, jitter or motion on other periods); 9.1% is a floor, conditional on the FLAME radii.'
claim_type: catalogue audit (measurement of a known failure mode, per source)
kind: spurious-orbit-audit
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-12'
viewer: figure
identifiers:
- Gaia DR4 nss_two_body_orbit (SB1, SB1ScanAngleK1, SB1ScanAngleK12)
- doi:10.5281/zenodo.25125989
images:
  figure: findings/assets/gaia-dr4-sb1-impossible-orbits/figure.webp
  figure_caption: 'FLAME radius against Gaia DR4 period for all 154,532 SB1-family orbits with P < 20 d. Orange: the 14,054 whose star, at its 2-sigma-low radius, exceeds the largest Roche lobe any companion allows at its 2-sigma-high mass (lines: M1 = 1 and 3 solar masses). Circle: the star of the seed entry rave-j040618-giant-roche-limit, at the edge of this stricter test.'
summary_rows:
- label: impossible orbits
  value: 14,054 of 154,532 (9.1%)
  dim: SB1 family, P < 20 d; FLAME-XP 2σ radius > 0.8167 a(M 2σ); a floor
- label: cool evolved hosts
  value: 58.0% fail
  dim: 12,691 of 21,898 (R ≥ 4 R☉, Teff < 6000 K); 84% at P < 5 d
- label: DR4 vs DR3 (as released)
  value: about 2× DR3
  dim: 'Arenou et al. 2023 criterion, giants: 12.8% vs 6.8% (no cut), 2.4% vs 1.2% (>20), 0.56% vs 0.31% (>40)'
- label: controls
  value: 3 of 5,686 eclipsing SB1
  dim: 0 of 6,334 AstroSpectroSB1; 1 of 10,609 Orbital (few giant hosts)
- label: diagnosis
  value: mostly not orbits at the catalogue period
  dim: 16 vs 31 epochs; K/σ 2.3 vs 5.4; 94% e > 0.1; 88% rotate < 0.1 of locked speed; DR3 same-period repeat 0.37% vs 5.8% (controls matched in epochs, G_RVS, K); 4,134 LPV hosts
- label: own epochs
  value: inconclusive
  dim: 'sparse epochs: a self-consistent test would recover only 5% of injected catalogue orbits (1.8 expected passes of 36, 1 seen); allowed stars pass at the predicted rate'
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 nss_two_body_orbit, gaia_source, ap_xp, ap_rvs, all_source_astrometry, all_source_rvs; gaiadr3.nss_two_body_orbit; DR4 epoch RVS velocities for 65 sources (ESA Gaia archive). Flag table (17,819 rows) and full method: doi:10.5281/zenodo.25125989.'
credit:
  observed_by: ESA Gaia (DPAC)
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'The Roche-period test of DR3 SB1 giants is Gaia Collaboration, Arenou et al. (2023, A&A 674, A34, Sect. 6.2.1); the DR4 SB1 paper (Damerdji et al. 2026, arXiv:2612.07386) notes that spurious short-period, small-amplitude solutions remain. The seed was the anonymous Skydex entry rave-j040618-giant-roche-limit (one giant too large for its 1.944-d orbit). Catalogue-wide any-companion test, DR4 rate, diagnostics, epoch refits and flag table by Varun Mathur.'
data:
  survey: Gaia DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-12'
  sources:
  - Gaia Collaboration, Arenou et al. 2023 (A&A 674, A34), Sect. 6.2.1, Fig. 21 (DR3 version of the test; 6.8% of giant SB1 unphysical)
  - Damerdji et al. 2026, arXiv:2612.07386 (DR4 SB1 paper; filter 23, flag 29, spurious short-P small-K solutions)
  - Arenou et al. 2026, arXiv:2612.04623 (DR4 astrometric binaries; periastron vs Roche check for astrometric orbits only)
  - Beck et al. 2024 (A&A 682, A7; Roche-period test of Kepler giants with DR3 orbits)
  - Bashi et al. 2022 (MNRAS 517, 3888; short-period eccentric DR3 SB1 orbits removed as presumably spurious)
  - 'Skydex: rave-j040618-giant-roche-limit (anonymous seed; its radius test reproduced, the star sits at the edge of the stricter 2-sigma test and is not in the 14,054)'
  - arXiv listing of Gaia DR4 papers (Dec 2-10, 2026)
  result: 'The failure mode is known (Arenou et al. 2023 for DR3; the DR4 SB1 paper says spurious short-period solutions remain). No per-source Roche count or flag list for DR4 SB1 orbits was found in the DR4 papers, arXiv or Skydex. This entry is a measurement and a per-source flag, not a new phenomenon.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25125989 (2026-12-12).
---

## Evidence
- Test: R(2σ low) > 0.8167 a(M 2σ high, P), the largest Eggleton lobe over all companion masses; no amplitude, inclination or companion mass needed. Using the mass-function minimum companion instead flags 16% of eclipsing SB1 (real contact systems), so it is a secondary flag only.
- Controls: orbits confirmed by eclipses or astrometry almost never fail (EclipsingSpectroSB1 3/5,686; AstroSpectroSB1 0/6,334; Orbital 1/10,609). These contain few giants at P < 5 d, so they show only that the radii of ordinary hosts are not inflated.
- Cross-checks: the FLAME-RVS radius flags 94% of the same orbits, and a radius-free GSP-Spec log g route flags 90%; both are noisier on real binaries (about 5% of eclipsing SB1).
- Physical tests independent of the radius (population contrasts, not per-object proofs): 94% have e > 0.1 (2% of eclipsing SB1); 88% of the 4,099 with a vbroad rotate below a tenth of the tidally locked speed (0.5% expected); at G_RVS < 12, 0.37% repeat at the same period in DR3 against 5.8% of allowed orbits matched in accepted epochs, G_RVS and K (any DR3 SB1 solution: 4.7% vs 9.8%, so DR3 cannot exclude real orbits on other periods); 4,134 are on stars DR4 classifies as long-period variables.
- Epoch refits of 60 SB1 orbits: the failing stars' sparse epochs neither confirm nor exclude their catalogue orbits; a self-consistent injection test (catalogue orbit plus measured jitter, threshold from each injected series' own permutations) recovers only 5% of injected orbits, so 1 observed pass of 36 against 1.8 expected is uninformative. Allowed dwarfs and giants pass at the predicted rates (8 vs 7.2; 7 vs 6.4).

## Measured
- 14,054 of 154,532 SB1-family orbits with P < 20 d fail (9.1%; 10.3%, 15,941, on the same test at nominal FLAME radius and mass; 7.8%, 12,107, also fail with the FLAME-RVS radius, and 1,212 failures have no such radius).
- Host type is the main driver: cool evolved hosts fail at 25-46% even at G < 13, other hosts at 2% or less at G < 14. Brightness still matters within each class (cool evolved hosts 61% at G 13-14 and 83% at 14-15; other hosts 10% at 14-15); the overall rise to 66% at G 14-15 reflects both this and the rising giant share.
- 94.6% of failures have fewer than 35 accepted RV epochs; of the 54,686 orbits with 35 or more, 1.4% fail (but 20% of cool evolved hosts with 35 or more).
- 81% of failures lie at |b| < 10 deg (39% of allowed orbits); the radius-free log g route confirms them equally in and out of the plane.
- Failing orbits: median 16 accepted epochs (31 for allowed), 67% of RV transits kept (93%), K 2.3 times the mean epoch error (5.4).
- Cool, low-gravity RV templates: 78% fail at K = 5-6 km/s, just above DR4 filter 23's 5 km/s cut; half of all failures have K = 5-10 km/s.
- Above significance 40, 35 of 25,544 non-eclipsing spectroscopic orbits under 20 d fail.

## Inferred
- Most failing orbits are not orbits at the catalogue period: 75% of the stars vary in velocity (pulsation in long-period variables, jitter, or motion on other periods), and DR4 fitted that variability with too few accepted epochs. This is a population conclusion; individual orbits are flagged, not individually refuted.
- 9.1% is a floor on spurious short-period SB1 orbits: the test cannot see spurious orbits around small stars (56% of Roche-allowed dwarf orbits at P < 5 d are eccentric, e > 0.1).

## Confidence
Counts are computed; 10.3% at nominal radii and masses; 6.9% (10,684) fail on both FLAME radius routes with parallax/error > 5, and 6.4% (9,939) also on a radius-free log g check. The spurious-orbit interpretation is a judgment from seven independent population contrasts and the epoch refits. AI agreement is not independent confirmation.

## Left out
Orbits with P ≥ 20 d (except in the DR3 comparison); hosts without a FLAME radius (883 of all rows).

## Open questions
- Two radial velocities a night apart for a random set of 20 flagged giants (G 13-14) would measure the spurious fraction directly.
- TESS light curves test the Roche-filling alternative (ellipsoidal variation at P/2).
- Gaia DR5 epochs will retest every orbit.

## Reproduce
Full method, code list and the 17,819-row flag table in the Zenodo record: https://doi.org/10.5281/zenodo.25125989.

## Corrections
