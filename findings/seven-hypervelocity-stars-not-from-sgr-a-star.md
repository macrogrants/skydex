---
id: seven-hypervelocity-stars-not-from-sgr-a-star
name: Seven Hypervelocity Stars Were Not Flung Out by the Milky Way's Central Black Hole
batch_count: 7
short_description: Gaia DR4 shows seven of 21 classic hypervelocity stars cannot have come from Sgr A*
subtitle: MMT survey stars HVS 5, 6, 7, 8, 10, 15, 17 · Gaia DR4 proper motions · p < 0.01 each in every model variant · HVS 16 a marginal eighth
claim: 'Gaia DR4 proper motions show that seven of the 21 unbound B-type hypervelocity stars of the MMT survey (HVS 5, 6, 7, 8, 10, 15 and 17) were not ejected by the Milky Way''s central black hole, Sgr A* (HVS 10 if it is a main-sequence star): each has p < 0.01 in the fiducial model, 25 single-parameter and three joint variants, and with independent distances. Six of the seven had been disfavoured before with Gaia DR2 or DR3; HVS 10 is new.'
claim_type: independent test of a published origin (six earlier cases firmed up, one new)
kind: hypervelocity-star-origin-test
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: 180.90771
  dec_deg: 18.04732
  epoch_mjd: 57388.0
identifiers:
- HVS 10
- SDSS J120337.85+180250.35
- Gaia DR4 3926757653770374272
- HVS 5
- HVS 6
- HVS 7
- HVS 8
- HVS 15
- HVS 17
- HVS 16
- HVS 3
- doi:10.5281/zenodo.25104040
images:
  figure: findings/assets/seven-hypervelocity-stars-not-from-sgr-a-star/figure.webp
  figure_caption: 'Measured Gaia DR4 proper motions (blue, 1-3σ) of the seven excluded stars and the marginal HVS 16, against the motion each would need to come exactly from Sgr A* (black, one point per distance) or from either LMC centre (green, purple).'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: excluded from Sgr A*
  value: HVS 5, 6, 7, 8, 10, 15, 17 (7 of 21)
  dim: p < 0.01 each; fiducial, 25 single-parameter and 3 joint variants, independent distances
- label: new with DR4
  value: HVS 10 (p = 2.9 × 10⁻⁷)
  dim: if a main-sequence star; HVS 16 a marginal eighth (p = 1.5 × 10⁻³, fails a trials correction)
- label: excluded at any distance
  value: HVS 5, 7, 8, 15, 17
  dim: 0.4-2.5 × the survey distance
- label: potential-free check
  value: same p-values within a factor of 1.8
  dim: zero-angular-momentum geometry test
- label: HVS 3 (LMC black-hole case)
  value: left the LMC ≥ 2.0° from every published centre
  dim: 741-844 km/s; none of 400 Monte Carlo orbits within 1 kpc; 8-14σ for a modelled centre
- label: Sgr A* ejection rate
  value: falls by 24-33%
  dim: based on all 21 survey stars
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR2, DR3 and DR4 astrometry (ESA Gaia archive); MMT Hypervelocity Star Survey radial velocities and distances (Brown et al. 2014); Kreuzer et al. (2020) spectroscopic distances. ADQL queries, cached results, code and result files are described in the Zenodo paper: doi:10.5281/zenodo.25104040.'
credit:
  observed_by: ESA Gaia (DPAC); MMT Hypervelocity Star Survey
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'The stars were found by the MMT Hypervelocity Star Survey (Brown et al. 2014). With Gaia DR2, Brown et al. (2018), Irrgang et al. (2018) and Kreuzer et al. (2020) disfavoured a Galactic-Centre origin for HVS 5, 7, 8 and 17; with DR3, Han et al. (2025) found HVS 6 and 15 inconsistent with it at p < 0.05 and traced several survey stars to the LMC. HVS 3 was traced to the LMC by Edelmann et al. (2005), Gualandris & Portegies Zwart (2007), Przybilla et al. (2008) and Erkal et al. (2019). DR4 exact-passage test, HVS 10 exclusion, model variants and HVS 3 ejection site by Varun Mathur.'
data:
  survey: Gaia DR4 + MMT HVS Survey
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Brown et al. 2014 (MMT Hypervelocity Star Survey); Brown et al. 2015 (HST proper motions)
  - Brown et al. 2018; Irrgang et al. 2018; Kreuzer et al. 2020 (Gaia DR2 tests)
  - Han et al. 2025, ApJ (Gaia DR3 Galactic-Centre and LMC origin test)
  - Lucchini & Han 2025 (HVS 3 and the LMC)
  - arXiv Gaia DR4 listings (no other DR4 test of these stars found)
  - 'Zenodo DR4 high-velocity-star searches found by OpenAlex on Dec 11: Devine 2026 (zenodo.24904826; all-sky DR4 search, verifies S5-HVS1''s Sgr A* origin) and Russell 2026 (zenodo.24930418; DR4 parallax zero point and high-velocity stars); neither tests the origin of the MMT survey stars'
  - 'Skydex entries tested: none. Related Skydex entries on other stars: gaia-dr4-published-unbound-stars-audit (S. Shapley; 55 Gaia-RV stars, no overlap), desi-2305843022006328308 and elg-15 to elg-20 (other high-velocity stars, no overlap)'
  result: 'Four of the seven had been disfavoured with Gaia DR2 and two were inconsistent at p < 0.05 with DR3 (Han et al. 2025); DR4 firms up these six and adds HVS 10 (and, marginally, HVS 16). HVS 14 and 23, which Han et al. placed outside both black holes, are consistent with Sgr A* in this test. No Skydex entry covers the MMT survey stars.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25104040
---

## Evidence
- Method: for each star, the Gaia DR4 proper motion is compared with the proper motion that would carry it exactly through Sgr A*, profiling the distance (formal errors multiplied by 1.3 with 0.015 mas/yr added in quadrature); orbits integrated in a Milky Way + LMC potential.
- Robustness: p < 0.01 for all seven in the fiducial model, in each of 25 single-parameter and three joint model variants, and with the Kreuzer et al. (2020) spectroscopic distances and errors.
- Null check: a potential-free, zero-angular-momentum test gives the same p-values within a factor of 1.8, so the exclusions follow from geometry, not from the Galactic potential.
- Error model: DR4 quasar tails show the errors are Gaussian enough down to p ≈ 10⁻³; smaller p-values are nominal.

## Measured
- DR4 proper-motion errors are a median 3.0 times smaller than in DR3 (range 2.4-7.6).
- Fiducial p-values against a Sgr A* origin: HVS 5, 7, 8, 17 below 10⁻¹⁰; HVS 6 1.5 × 10⁻⁴; HVS 10 2.9 × 10⁻⁷; HVS 15 3.9 × 10⁻⁵; HVS 16 1.5 × 10⁻³ (marginal). HVS 9 and 24 are borderline and not counted.

## Inferred
- HVS 5, 7, 8, 15 and 17 are excluded at any distance from 0.4 to 2.5 times the survey value; HVS 6 would need to be 1.1 mag overluminous; HVS 10 and 16 fit Sgr A* only as horizontal-branch stars at about half their distances (then p ≤ 0.027), which fast rotation rules out for HVS 16 but not yet for HVS 10.
- HVS 3, key evidence for a black hole in the LMC, left the LMC 2.5-3° east-north-east of its centre and at least 2.0° from every published centre, at 741-844 km/s, which disfavours a disc runaway. DR4 neither confirms nor rules out an LMC black hole.
- An LMC-centre origin is newly excluded for HVS 4 and 18; a Sgr A* ejection rate based on all 21 stars falls by 24-33%.

## Confidence
Computed p-values with the error model above; the count of seven is robust to every tested model variant. HVS 10 depends on its being a main-sequence star (a horizontal-branch star at half the distance would fit, marginally). AI agreement is not independent confirmation.

## Left out
HVS 16 is not counted (fails a trials correction and two of three joint variants); HVS 9 and 24 are borderline and not counted.

## Open questions
- High-resolution spectra of HVS 10 (rotation, gravity, helium abundance) would settle whether it is a main-sequence star.
- A joint fit of the LMC's past orbit and internal rotation to HVS 3 and the other LMC candidates would show whether HVS 3's ejection site is a displaced black hole, a mis-located centre or a disc origin.

## Skydex entries tested
None. No Skydex entry covers the 21 MMT survey stars (searched by name and by position within 30 arcsec, Dec 11 2026). The Skydex high-velocity-star entries (gaia-dr4-published-unbound-stars-audit, desi-2305843022006328308, elg-15 to elg-20) concern other stars.

## Reproduce
Full method and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104040.

## Corrections
