---
id: gaia-bhoi-027-invalid-velocities
name: 'Invalid Velocities Created Gaia-BHOI-027''s Black Hole'
short_description: 'The 3.65 solar-mass companion in Gaia''s catalogue rests on velocities flagged invalid; valid data give 0.49'
subtitle: 'Re-analysis of a catalogue black-hole candidate · Gaia DR4 epoch astrometry + RVS transit velocities · LAMOST velocities of Qi et al. 2026'
claim: 'The 3.65 Msun dark companion that Gaia DR4 lists for the black-hole candidate Gaia-BHOI-027 rests on radial velocities that Gaia''s own epoch table flags as invalid. The catalogue orbit (e = 0.99, K = 260 km/s) was fitted to 22 RVS transit velocities, 18 of them flagged invalid. One of these, +301 km/s at an expected signal-to-noise ratio of 1.06, falls 3.1 hours from the catalogue periastron; the other transit of the same visit, 107 minutes away, measured +659 km/s. Removing that one transit lowers the preference of the reconstructed catalogue fit for its eccentricity over e = 0.7 from Delta chi2 = 116 to 2.0. Qi et al. (2026) first showed, with LAMOST velocities, that the orbit has a low amplitude and a companion of 0.50 +- 0.06 Msun. Our fit of the same data with independent code reproduces it: P = 420.1 +- 1.4 d, e = 0.73 +- 0.08, K = 15.8 km/s and M2 = 0.49 +- 0.09 Msun, if the companion is dark and the host has the catalogue mass. The catalogue mass is excluded at Delta chi2 = 112. The companion is compatible with a white dwarf or a low-mass star, not a black hole. Velocities through the next periastron (2027 June-July) test this directly. Paper and code: doi:10.5281/zenodo.25157463.'
claim_type: 'refutation of a catalogue black-hole candidate (confirms Qi et al. 2026; identifies the cause)'
kind: dark-companion-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 231.11496
  dec_deg: 35.19355
identifiers:
- 'Gaia-BHOI-027 = Gaia DR4 1375023957225438976'
- doi:10.5281/zenodo.25157463
images:
  figure: findings/assets/gaia-bhoi-027-invalid-velocities/figure.webp
  figure_caption: 'What the catalogue says and what the data show. Left: the 22 Gaia RVS transit velocities that the DR4 solution of Gaia-BHOI-027 used, against time from the catalogue periastron, with the catalogue orbit (grey). Open orange circles are flagged invalid in the DR4 epoch table (18); blue squares are valid (4). Only one transit, an invalid one, lies near periastron (3.1 h from it). Right: the LAMOST velocities of Qi et al. 2026 (blue circles) and the 6 valid Gaia velocities (grey squares, not fitted) folded on the orbit adopted here from the DR4 transit astrometry and LAMOST (blue line). Grey diamonds are the catalogue orbit''s predictions at the LAMOST dates.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: 'Catalogue velocities'
  value: '22 RVS transit velocities used, 18 flagged invalid in the DR4 epoch table'
  dim: 'catalogue orbit: e = 0.99, K = 260 km/s, 3.65 Msun dark companion'
- label: 'The one transit near periastron'
  value: '+301 km/s at expected S/N 1.06, flagged invalid, 3.1 h from the catalogue periastron'
  dim: 'the other transit of the visit, 107 min away, measured +659 km/s; every other velocity used lies at least 27.6 d from periastron'
- label: 'Leverage of that transit'
  value: 'preference for the catalogue eccentricity over e = 0.7 falls from Delta chi2 = 116 to 2.0 when it is removed'
  dim: 'removing any other single velocity leaves 53-122; it acts only together with the other invalid velocities (with the astrometry alone: -3.0)'
- label: 'Orbit from valid data'
  value: 'P = 420.1 +- 1.4 d, e = 0.73 +- 0.08, K = 15.8 km/s'
  dim: 'DR4 transit astrometry + the LAMOST velocities of Qi et al. 2026; the astrometry, nearly edge-on, fixes only the projected size of the orbit'
- label: 'Companion'
  value: 'M2 = 0.49 +- 0.09 Msun (0.47-0.54 when one LAMOST epoch is left out)'
  dim: 'if the companion is dark and the host has the catalogue mass; catalogue mass excluded at Delta chi2 = 112; reproduces Qi et al. 2026 (0.50 +- 0.06 Msun)'
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 per-transit astrometry and RVS velocities of source 1375023957225438976 (public, ESA Gaia archive); LAMOST velocities from Qi et al. 2026. Code, inputs and results: bhoi027_invalid_velocities_code.zip at doi:10.5281/zenodo.25157463.'
credit:
  observed_by: 'ESA Gaia (DPAC); LAMOST (velocities as published by Qi et al. 2026)'
  measured_by: Varun Mathur (with Claude via Claude Code)
  found_by: 'Black-hole candidate list and catalogue orbit: Gaia DR4 (Gaia Collaboration 2026). That the orbit has a low amplitude and a 0.50 +- 0.06 Msun companion: Qi et al. 2026 (first). Invalid-velocity cause of the catalogue solution and independent refit: Varun Mathur.'
data:
  survey: 'Gaia DR4'
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - 'Gaia DR4 non-single-star catalogue orbit and epoch RVS validity flags'
  - 'Qi et al. 2026 (LAMOST velocities; low-amplitude orbit and 0.50 +- 0.06 Msun companion, credited as first)'
  result: 'Not a new object and not the first refutation: Qi et al. 2026 showed the low-mass companion first. This entry reproduces their result with independent code and traces the catalogue black hole to velocities flagged invalid.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25157463 (2026-12-13)
---
