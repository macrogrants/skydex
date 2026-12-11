---
id: jwst-trappist-1-asteroids-independent-search
name: An independent search confirms most bright asteroids in JWST's TRAPPIST-1 images, including four under 30 m
short_description: Re-search of JWST's TRAPPIST-1 images recovers 13 of 15 bright reported asteroids; 30 of its 31 finds are theirs
subtitle: JWST MIRI F1500W · 7 visits, 25.8 h · 30 of 69 reported asteroids recovered · 4 under 30 m · 1 candidate new slow mover
claim: An independent shift-and-stack search of 7 JWST MIRI visits of TRAPPIST-1 (25.8 h) recovers 30 of the 69 uncatalogued asteroids that Burdanov et al. (2025) report in those visits, including 13 of the 15 brighter than 4 µJy within the search's velocity range and 4 that they size below 30 m; conversely, 30 of its 31 post-veto uncatalogued detections are theirs (≈1.3 chance pairs expected), and the exception is a candidate new slow, faint mover.
claim_type: independent confirmation of a published result
kind: main-belt-asteroid-confirmation
moving: true
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
batch_count: 31
coords:
  ra_deg: 346.6374
  dec_deg: -5.03716
  epoch_mjd: 59889.339
identifiers:
- Burdanov et al. 2025 TRAPPIST-1 asteroids
- JWST programme 1177
- JWST programme 2304
- (194793) 2001 YP90
- 2011 SG255
- doi:10.5281/zenodo.25104192
images:
  figure: findings/assets/jwst-trappist-1-asteroids-independent-search/figure.webp
  figure_caption: (a) Fraction of the Burdanov et al. (2025) asteroids inside the search's velocity range that this independent search recovers (filled; labels recovered/total) and that injections predict (open diamonds), against their F1500W flux. (b) Track flux here against theirs for the 30 recovered objects and the two catalogued asteroids; line 1:1.
  fov_arcsec: 60
summary_rows:
- label: recovered
  value: 30 of 69 reported asteroids
  dim: 23 at tier A; 7 of 10 tabulated visits searched
- label: bright objects
  value: 13 of 15 above 4 µJy
  dim: within the search's velocity range
- label: small objects
  value: 4 of 26 below 30 m
  dim: 11-29 m nominal (their sizes)
- label: purity of their list
  value: 30 of our 31 detections are theirs
  dim: ≈1.3 chance pairs; 95% lower limit 85% on their completeness for objects we detect
- label: null test
  value: 0 false alarms in 21 scrambled runs
  dim: blind to transient chains and slow drifts; 2 S/N > 50 false tracks caught by a later veto
- label: candidate new mover
  value: 1.0″/h, 1.0 µJy
  dim: whole-visit only; 3 of 4 one-hour windows; near threshold
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'JWST MIRI F1500W time series of TRAPPIST-1 from MAST (programmes 1177, PI T. Greene, and 2304, PI L. Kreidberg); JPL Horizons; IMCCE SkyBoT; Burdanov et al. (2025) Supplementary Table 1. Method and numbers: Zenodo doi:10.5281/zenodo.25104192; code and tables available from the author.'
credit:
  observed_by: JWST MIRI (NASA/ESA/CSA); programmes 1177 (PI T. Greene) and 2304 (PI L. Kreidberg); data via MAST
  measured_by: Varun Mathur (analysis with Claude via Claude Code and the Hyperspace agent platform)
  found_by: The asteroids were found first by Burdanov, de Wit et al. (2025, Nature 638, 74). This entry is an independent re-extraction of the same images by Varun Mathur; the candidate new mover is his own.
data:
  survey: JWST MIRI time series
  release: MAST public data (programmes 1177, 2304)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Burdanov et al. 2025, Nature 638, 74, doi:10.1038/s41586-024-08480-z (138 uncatalogued asteroids; Supplementary Table 1)
  - 'IMCCE SkyBoT and JPL Horizons predictions for the 7 visits (2 catalogued asteroids recovered: (194793) 2001 YP90, 2011 SG255)'
  - Skydex findings ledger (no entry on these asteroids; trappist-1-e-jwst, 56 arcsec away, concerns the exoplanet TRAPPIST-1 e, not this result)
  result: The asteroids are Burdanov et al.'s discovery; this entry confirms most of the bright ones independently from the same public images (shared photons, so it tests their extraction, not new sky). The candidate new mover is not in their table and no catalogued asteroid is predicted near it (the paper's SkyBoT/Horizons check). The Skydex checker's geocentric SkyBoT query lists (194793) 2001 YP90, one of the two catalogued asteroids recovered in this visit, 88 arcsec away; the paper places it 17 arcmin away moving parallel, and a difference of this size is expected because JWST views main-belt asteroids from L2, about 1.5 million km from Earth. The ZTF alert and WISE galaxy within 10 arcsec of that position are fixed background sources, irrelevant to a 2022 moving object. No Skydex entry covers these asteroids.
reported_to: Zenodo preprint doi:10.5281/zenodo.25104192 (2026-12-11); the candidate mover is a single-visit detection and has not been reported to the MPC.
---

## Evidence
- Method: shift-and-stack of median-subtracted, noise-normalised MIRI F1500W frames in 1 h windows and over whole visits, with selection rules (S/N, half-consistency, PSF width, distance from borders and bright tracks) applied identically to injected movers and to 21 frame-time permutations.
- Null test: the 21 permutations gave no tier-A or tier-B object (whole-visit rate < 0.43 per visit, 95%, for scrambled noise only). The permutations cannot see transient chains: two S/N 53 and 59 tracks passed every automatic test and were removed by a veto added after the comparison (before the veto, 30 of 33 uncatalogued detections were theirs).
- Matching by rate (≤ 6% or 0.5″/h) and direction (≤ 3°) within a visit, one to one: median offsets 0.7° and 2%; matching against other visits' lists predicts ≈1.3 chance pairs.
- Injections predict the recovery per flux bin (≈14, 13 and 4 with realistic flux scatter vs 13, 11 and 6 recovered), so the misses are consistent with the search's sensitivity.

## Measured
- 30 of 69 reported asteroids recovered in 7 of 10 tabulated visits (23 tier A; 27 below 100 m by their sizes); in the velocity range 13/15 above 4 µJy, 11/18 at 2-4 µJy, 6/25 below 2 µJy; 4 of the 26 below 30 m.
- Flux ratio (ours/theirs) below 20 µJy: median 1.16 (1.03 and 0.99 at 2-4 and 4-20 µJy); fluxes above 37 µJy saturate in these stacks, so no sizes are quoted.
- Candidate new mover: RA 346.63740, Dec -5.03716 (J2000) at MJD 59889.339, +0.85, +0.47″/h in RA, Dec, 1.0 µJy (flux uncertain by a factor 3-4), whole-visit tier A with counterparts in 3 of 4 one-hour windows (S/N 7.1, 6.8, 6.1).

## Inferred
- In these visits and this velocity range, 13 of Burdanov et al.'s 15 brighter detections are confirmed, and their list is at least 85% complete (one-sided 95%) for objects this pipeline detects (biased high, as the photons are shared).

## Confidence
High for the recoveries of bright objects (independent extraction, chance pairs ≈1.3). The candidate new mover is near threshold and whole-visit only: a candidate, not a discovery. Agreement between AI systems used in the analysis is not independent confirmation.

## Left out
Three of the 10 tabulated visits (69 further objects) were not or only partly processed; 8 whole-visit tracks through single-frame transients were vetoed; fluxes above 37 µJy are untrusted (saturation, cause untraced).

## Open questions
- Run the three remaining visits; check whole-visit synthetic-tracking detections in shorter windows and by PSF width, which scrambled nulls cannot test.
- The candidate mover needs an independent visit of the field to confirm or refute it.

## Skydex entries tested
None. No Skydex entry covers these asteroids (searched the full findings ledger on 2026-12-11).

## Reproduce
Method and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104192. All inputs are public (MAST); code and tables are available from the author.

## Corrections
