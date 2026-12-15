---
id: gaia-bh5-metal-poor-label-wrong-distance
name: 'Black hole Gaia BH5''s ''metal-poor'' star was measured at the wrong distance'
short_description: 'The Gaia DR4 metallicity [M/H] = −1.26 of Gaia BH5''s companion comes from a distance its orbit rejects'
subtitle: Gaia BH5 = Gaia DR4 269409795101728128 · orbital distance 1421 pc · independent analysis of the Gaia DR4 black hole
claim: 'The Gaia DR4 metallicity of the star orbiting the black hole Gaia BH5, [M/H] = −1.26, used to treat the system as old and metal-poor, comes from a GSP-Phot fit at 558 pc, the distance of the DR4 single-star parallax (1.750 ± 0.124 mas). The epoch astrometry rejects that distance: with the orbit refitted, forcing it costs Δχ² ≈ 270, and the orbital parallax is 0.704 ± 0.067 mas (1421 pc). That the wrong distance caused the low value is not shown (DR3 GSP-Phot reached −1.11 at 670 pc). Re-conditioned on the orbital parallax the XP posterior gives [Fe/H] = −0.24 ± 0.25 (formal; SEGUE-calibrated, plausibly −0.8 to 0), so the star is not demonstrably metal-poor and the positional prior favours the thin disc (80–87%). About 12% of DR4 orbits with a1 > 1.5 au show the same GSP-Phot tracking of a discrepant single-star distance.'
claim_type: measurement (independent analysis of a published Gaia DR4 black hole)
kind: compact-object
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-15'
viewer: figure
coords:
  ra_deg: 83.29966
  dec_deg: 57.20568
identifiers:
- Gaia BH5
- Gaia DR4 269409795101728128
- doi:10.5281/zenodo.25259572
images:
  figure: findings/assets/gaia-bh5-metal-poor-label-wrong-distance/figure.webp
  figure_caption: 'Gaia BH5: what the DR4 catalogue says and what the data show. (a) Bias-corrected parallaxes: implied by the GSP-Phot distance; the DR4 single-star solution; our single-star fit to the epoch astrometry; DR3; our orbit refit; and the DR4 orbital solution (band: ±1σ). (b) The XP [Fe/H] posterior as published with the DR3 parallax (dotted), re-conditioned on the DR4 orbital parallax (vermilion) and, as an extrapolated illustration, on the single-star parallax (light dashed blue); dotted vertical: DR4 GSP-Phot [M/H].'
summary_rows:
- label: catalogue metallicity
  value: '[M/H] −1.26 at 558 pc'
  dim: 'DR4 GSP-Phot fit at the DR4 single-star parallax distance (1.750 ± 0.124 mas)'
- label: orbital parallax
  value: '0.704 ± 0.067 mas (1421 pc)'
  dim: 'forcing the single-star distance with the orbit refitted costs Δχ² ≈ 270'
- label: re-conditioned XP metallicity
  value: '[Fe/H] −0.24 ± 0.25 (formal)'
  dim: 'SEGUE-calibrated: plausibly −0.8 ≲ [Fe/H] ≲ 0; not demonstrably metal-poor'
- label: how often
  value: '≈ 12% of DR4 orbits with a1 > 1.5 au'
  dim: 'GSP-Phot within 10% of a single-star distance > 20% from the orbital one; 4.8% in BH5''s too-near direction'
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 black-hole table, NSS two-body orbits and epoch astrometry; Gaia DR4 and DR3 GSP-Phot; XP-based metallicity posteriors (Zhang & Green); SEGUE control stars. Method, numbers and code: doi:10.5281/zenodo.25259572.'
credit:
  observed_by: ESA Gaia (DPAC)
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'The black-hole orbit, mass and the GSP-Phot metallicity are Gaia DPAC results in DR4 (Gaia Collaboration 2026); Chattopadhyay et al. (arXiv:2612.21259) use the catalogue metallicity in a population analysis. The distance test, XP re-conditioning and tracking statistics are by Varun Mathur.'
data:
  survey: Gaia DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-15'
  sources:
  - Gaia DR4 black-hole table and nss_two_body_orbit (DPAC)
  - Literature, arXiv, Zenodo and Skydex searches logged in the package SOURCES.md
  result: 'The catalogue metallicity and orbit are in Gaia DR4 and other works name Gaia BH5. No work was found that tests the GSP-Phot distance against the orbital parallax for BH5. This entry is an independent analysis of a published Gaia DR4 black hole.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25259572 (2026-12-15).
---

## Evidence
See the Zenodo paper (doi:10.5281/zenodo.25259572) for the full tests and numbers; the headline results are in the summary rows above.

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
Full method, numbers and code list in the Zenodo record: https://doi.org/10.5281/zenodo.25259572.

## Corrections
