---
id: gaia-bh16-most-eccentric-black-hole-orbit-records-birth
name: 'The most eccentric Gaia black hole: its orbit, not its speed, records its birth'
short_description: 'Gaia BH16 moves at 117 km/s, but its e = 0.92 orbit, not that speed, is the strong evidence of a natal kick'
subtitle: Gaia BH16 = Gaia DR4 4235627310590648832 · ~0.8 kpc · independent analysis of the Gaia DR4 black hole
claim: 'Gaia BH16, a dormant black hole of about 8 Msun with a 1 Msun G0 companion on a 2.5-yr orbit, moves at 117 km/s relative to Galactic rotation and has the most eccentric orbit (e = 0.92) of the 26 Gaia DR4 black holes. The speed is not evidence for a kick: 0.26% of 6098 age- and chemistry-matched Gaia DR3 stars move as fast, and the Bayes factor of the 3-D velocity for a kick is about 1 (ln B = -0.2 to +0.5). The eccentricity is the real constraint: from a circular pre-supernova orbit with ≤2 Msun of ejecta it needs a kick of at least 23 km/s (about 100 km/s if that orbit was at 0.5-1 AU), unless the binary formed by exchange in a cluster, a Kozai-Lidov tertiary or a compact primordial eccentric orbit.'
claim_type: measurement (independent analysis of a published Gaia DR4 black hole)
kind: compact-object
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-15'
viewer: figure
coords:
  ra_deg: 298.17786
  dec_deg: -0.23204
identifiers:
- Gaia BH16
- Gaia DR4 4235627310590648832
- doi:10.5281/zenodo.25259356
images:
  figure: findings/assets/gaia-bh16-most-eccentric-black-hole-orbit-records-birth/figure.webp
  figure_caption: '(a) Peculiar velocity of Gaia BH16 (blue star; relative to circular rotation) against 6098 Gaia DR3 stars matched in spectroscopic temperature, gravity, metallicity and alpha abundance, with FLAME ages of 4–9 Gyr at 0.4–1.3 kpc (grey); dashed circles mark 50 and 100 km/s. BH16 is faster than 99.7% of them. (b) Evidence of kick-free formation channels relative to an isotropic natal kick (circular pre-supernova orbit, ≤2 Msun of ejecta), for two Galactic heating priors; bars to the left favour a kick.'
summary_rows:
- label: speed
  value: '117 km/s relative to Galactic rotation'
  dim: 'almost purely radial; 0.26% of 6098 age- and chemistry-matched DR3 stars move as fast'
- label: kick evidence from speed
  value: 'ln B = −0.2 to +0.5'
  dim: 'Bayes factor of the 3-D velocity for a kick ≈ 1; action-space analysis mild (ln B = +0.9)'
- label: kick floor from eccentricity
  value: '≥ 23 km/s (21–27 over 1σ)'
  dim: 'circular pre-supernova orbit, ≤ 2 Msun ejecta; ≈ 100 km/s if the orbit was at 0.5–1 AU'
- label: kick-free routes
  value: 'exchange in a cluster; Kozai–Lidov tertiary; compact primordial orbit'
  dim: 'exchange fits the orbit better than an isolated kick for every kick prior tried; encounter rates not modelled'
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 black-hole table and orbit; Gaia DR3 astrophysical parameters and kinematics; public FEROS spectra; isochrone ages. Method, numbers and code: doi:10.5281/zenodo.25259356.'
credit:
  observed_by: ESA Gaia (DPAC); ESO FEROS archive
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'The orbit, masses and the black-hole classification are Gaia DPAC results in DR4 (Gaia Collaboration 2026). The natal-kick question and the exchange origin are discussed in the literature cited in the paper. Kinematic, chemical and formation-channel tests by Varun Mathur.'
data:
  survey: Gaia DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-15'
  sources:
  - Gaia DR4 black-hole table and nss_two_body_orbit (DPAC)
  - Literature, arXiv, Zenodo and Skydex searches logged in the package SOURCES.md
  result: 'The Gaia DR4 orbit and the black-hole classification are published; the kick and formation-channel analysis here is independent. See the paper for the literature comparison.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25259356 (2026-12-15).
---

## Evidence
See the Zenodo paper (doi:10.5281/zenodo.25259356) for the full tests and numbers; the headline results are in the summary rows above.

## Measured
Quantities derived from Gaia DR4 data and public archives, with the code and inputs in the Zenodo code archive.

## Inferred
Interpretation of the measurements is stated with its assumptions in the paper.

## Confidence
These are measurements and model comparisons on published data; AI agreement is not independent confirmation.

## Left out
Tests that need new observations or unpublished data are not included.

## Open questions
See the final section of the paper.

## Reproduce
Full method, numbers and code list in the Zenodo record: https://doi.org/10.5281/zenodo.25259356.

## Corrections
