---
id: mpc-itf-28-main-belt-identifications
name: New identifications link unassigned asteroid observations across multiple nights
batch_count: 28
short_description: '28 main-belt asteroids assembled from separate unassigned MPC ITF tracklets over 4-7 nights each'
subtitle: MPC Isolated Tracklet File · 371 observations, 9 stations · rms 0.05-0.40 arcsec · 16 links sent to the MPC on 2026-12-12
claim: 'We identify 28 asteroids whose observations lie, in separate pieces, among the unassigned tracklets of the Minor Planet Center''s Isolated Tracklet File (ITF). Each identification joins 2-9 separately reported tracklets, spread over 4-7 nights, into one orbit: 371 observations from 9 survey stations (Pan-STARRS 1 and 2, Mt. Lemmon, WFST, Rubin, DECam, Kitt Peak-Bok, Altay and Hakos). Our own orbit fitter fits every link with rms 0.05-0.40 arcsec (median 0.15) and gives bound main-belt orbits (a = 1.96-3.99 au, H = 16.7-20.9). Every night, and every tracklet removed whole, is predicted by the rest of its link within 4 sigma, with an error model about 2.0 times too generous. The expected number of unrelated tracklets that would pass the same test is 2.4e-4 for all 28 links together; at the same per-night rate, all 2,662 candidate links tested would yield 0.02 chance acceptances. No catalogued asteroid or comet in JPL''s database is the object of any link. On 2026 December 12 the 16 links that join four or more tracklets were sent to the MPC, which acknowledged receipt; the other 12 are not yet sent. By December 13 the MPC had designated the first three nights of two sent links (2026 WZ8 and 2026 WV8) and left the later nights we attach in the ITF; an orbit fitted to the designated nights predicts those nights, up to 7.3 days later, within 2.5 arcsec. The MPC has not yet published any of our identifications, and the public record does not show whether the two designations followed from our submission. Paper and code: doi:10.5281/zenodo.25166572.'
claim_type: orbit determination / tracklet identification (linkage of unassigned survey observations)
kind: main-belt-asteroid-identifications
moving: true
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 80.59495
  dec_deg: 21.74424
  epoch_mjd: 61362.54504
identifiers:
- L03645 (F51 P12sBuS + G96 CF451D2 + F52 P22t6VK + G96 CF5QLC2 + N94 XAcy6XA) = 2026 WZ8 (first three nights designated by the MPC)
- L03651 = 2026 WV8 (first three nights designated by the MPC)
- Links L03655, L03602, L03693, L01202, L03696, L01449, L03297, L03699, L03686, L03681, L03688, L03692, L03700, L02546 (sent to the MPC)
- Links L03407, L03404, L03608, L03059, L03426, L03604, L03416, L03060, L02894, L03427, L03061, L03166 (not yet sent)
- doi:10.5281/zenodo.25166572
images:
  figure: findings/assets/mpc-itf-28-main-belt-identifications/figure.webp
  figure_caption: '(a) Each of the 123 nights removed in turn and predicted from the other nights of its link: offset of the observed night from the prediction against the prediction''s 1-sigma major axis; every night falls inside the 4-sigma region (median offset 0.23 arcsec). Stars: the 3 nights attached to 2026 WZ8 and 2026 WV8, predicted from an orbit fitted to the MPC-designated nights alone. (b) Expected number of unrelated ITF tracklets that would fall inside each link''s acceptance regions by chance, from the tracklets actually in the ITF around each night; blue: the 16 links sent to the MPC, orange: the 13 not sent, including the single Rubin tracklet L02866 (not counted as an identification).'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Identifications
  value: 28 links, 371 observations, 4-7 nights each, arcs 3.0-20.3 d
  dim: each joins 2-9 separately reported tracklets; stations F51, F52, G96, O18, X05, W84, V00, N94, M58
- label: Orbit fits
  value: rms 0.05-0.40 arcsec (median 0.15); a = 1.96-3.99 au, H = 16.7-20.9
  dim: own fitter (two-body plus eight planets); all bound main-belt orbits
- label: Leave-one-out tests
  value: all 123 nights and all 94 testable pieces pass within 4 sigma
  dim: error model about 2.0 times too generous; L03427's join rests on the night-by-night test alone
- label: Chance coincidences
  value: 2.4e-4 expected for all 28 links; 0.02 for all 2,662 candidates tested
  dim: from the real ITF tracklets around each night; an expected count, not a probability
- label: MPC status (2026-12-13)
  value: 16 sent and acknowledged, 12 not sent; first three nights of 2026 WZ8 and 2026 WV8 designated
  dim: our added nights predicted within 2.5 arcsec by the MPC-night orbit; we do not claim the two designations
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'MPC Isolated Tracklet File (2026-12-12 and 2026-12-13 downloads), MPC WAMO, get-obs and get-orb services, JPL Small-Body Identification service, JPL Horizons, JPL Small-Body Database. The 385 ITF lines, link definitions, MPC answers and all code: paper95_mpc_itf_identifications_code.zip at doi:10.5281/zenodo.25166572.'
credit:
  observed_by: Pan-STARRS 1 and 2 (F51, F52), Mt. Lemmon Survey (G96), Wide Field Survey Telescope at Lenghu (O18), Vera C. Rubin Observatory (X05), DECam at Cerro Tololo (W84), Bok telescope at Kitt Peak (V00), Altay Astronomical Observatory (N94), VdS Remote Observatory at Hakos (M58)
  measured_by: 'Astrometry and photometry: the reporting stations, as submitted to the MPC. Orbit fits and identification tests: Varun Mathur (analysis with Claude via Claude Code)'
  found_by: 'Identifications (joins between separately reported tracklets): Varun Mathur. Multi-night pieces already linked by WFST and Rubin under one tracklet identifier are those stations'' linkages; L02866 is a single Rubin piece and is not counted. The MPC designated the first three nights of 2026 WZ8 and 2026 WV8; who made those identifications is not recorded publicly. Discovery credit follows MPC rules.'
data:
  survey: MPC Isolated Tracklet File
  release: ITF snapshots 2026-12-12 and 2026-12-13
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - MPC WAMO (2026-12-12 12:15:50 UTC, all 385 lines in the ITF and undesignated; re-queried 2026-12-13 17:39:12 UTC)
  - JPL Small-Body Identification service for the first and last tracklet of every link (58 tracklets) and JPL Horizons for every flagged neighbour (35 link-object pairs; closest median offset 165 arcsec)
  - JPL Small-Body Database element-box search for L01202 (1225 objects; closest median offset 2425 arcsec)
  - Skydex findings list (2026-12-13), incl. five-hidden-near-earth-asteroids-itf (different links)
  result: 'No catalogued asteroid or comet is the object of any link. On 2026-12-13 the MPC had designated the first three nights of L03645 (2026 WZ8) and L03651 (2026 WV8), both among the 16 links sent; the later nights we attach were still in the ITF. Whether those designations followed from our submission is not recorded publicly, so we do not claim them.'
reported_to: MPC identifications service (16 ITF-to-ITF identifications, 2026-12-12 13:05:15 UTC, receipt acknowledged); Zenodo preprint doi:10.5281/zenodo.25166572 (2026-12-13)
---

## Evidence
- 385 ITF lines (128 tracklets, 123 nights, 106 tracklet identifiers) fitted with an orbit fitter written separately from the linking search; 12 restarts per link find no second solution of similar quality.
- Leave-one-night-out: median chi2 0.35, largest 4.3; leave-one-piece-out: all 94 testable pieces pass (smallest p = 0.11).
- External test: an orbit fitted to the MPC-designated nights of 2026 WZ8 and 2026 WV8 predicts our attached nights (5.8, 7.3 and 5.8 days later) within 1.4, 1.6 and 2.5 arcsec.

## Confidence
Computed: the chance-coincidence counts are conditional on the reported set and are expected counts, not probabilities. The MPC has not yet published any of the identifications.

## Reproduce
All inputs are public; the code archive at https://doi.org/10.5281/zenodo.25166572 rebuilds every number, the table and the figure.
