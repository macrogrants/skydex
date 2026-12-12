---
id: roman-wide-cpm-pair-search-limits
name: 'Wide (10-200 arcsec) co-moving pairs in Roman proper-motion samples: search and limits'
batch_count: 9
short_description: '9 wide pairs pass frozen cuts in COSMOS/EDFS/Kepler vetted lists, 0 Gaia-confirmed; no excess over controls in Kepler'
claim: '9 pairs pass the frozen wide-pair cuts (10-200 arcsec; proper-motion difference at most max(3 sigma, 6 mas/yr)) in the vetted Roman proper-motion lists (COSMOS 76, EDFS 10 candidates, Kepler-tile second pass 772), but ZERO are confirmed as physical pairs: Gaia DR3 returns no usable parallax for any pair (8 pairs unchecked - no Gaia source within 2 arcsec of the propagated position for either component; 1 pair consistent only in the weak sense that one component has a two-parameter Gaia match with no parallax). Real counts do not establish an excess over position-scrambled controls in the Kepler sample (2 real vs 5.7 scrambled) and show only a marginal, Gaia-unsupported excess in COSMOS (7 real vs 3.5 scrambled, of which 5 involve unverified COSMOS rows). No wide co-moving binary population is claimed; the 4 primary-tier pairs are photometric candidates requiring independent distance confirmation.'
claim_type: null-result
status: candidate
kind: wide-binary-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1049 (COSMOS), 1062 (Euclid Deep Field South) and 1087 (Kepler tile), public products via STScI MAST; proper motions from the pm search products (COSMOS PR 532/533, EDFS PR 564, Kepler-tile second pass); Gaia DR3 and SIMBAD read-only checks'
reproduce:
  command: "sh findings/code/roman-wide-cpm-pair-search-limits/run_all.sh"
  files:
    - path: findings/code/roman-wide-cpm-pair-search-limits/run_all.sh
      label: "Gated pipeline: consolidate (01), pair matching and controls (02), Gaia checks (03), Skydex/SIMBAD checks (04/04b), figure (05), entry (06)"
    - path: findings/assets/roman-wide-cpm-pair-search-limits/tables_bundle.txt
      label: "All result tables: real vs control counts (vetted and bulk), the 9 passing pairs with Gaia tiers, per-component Gaia and SIMBAD results, Skydex matches, provenance and the frozen rules"
  data_inputs: "pm-search products read-only in the project work/pm tables (COSMOS final 76, EDFS candidates 15, Kepler-tile second-pass 772-list; bulk COSMOS pmstars 3812 and Kepler confirmed 8342 used as context only); frozen rules dated 2026-12-12 before pair matching (Amendments A1-A2 recorded in the bundle); Gaia DR3 TAP and SIMBAD Harvard TAP read-only queries; Skydex index cones."
discovered_date: '2026-12-12'
viewer: figure
images:
  cutouts: []
  figure: findings/assets/roman-wide-cpm-pair-search-limits/pair_counts.webp
  figure_caption: 'Pairs passing the frozen cuts (dark) vs position-scrambled controls x20 scrambled (grey, mean and sd) for COSMOS final, EDFS candidates and Kepler 772-list. EDFS has no geometric pair at 10-200 arcsec at all.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman programs 1049, 1062, 1087 (proper-motion inputs)
- Skydex PR 532, PR 533, PR 564 (individual movers already published; this entry claims only the pairing analysis, and claims no new pair)
summary_rows:
- label: headline result
  value: '9 pairs pass frozen cuts; 0 Gaia-confirmed'
  dim: '8 pairs unchecked by Gaia (no source within 2 arcsec propagated), 1 weakly consistent (two-parameter Gaia match, no parallax).'
- label: samples
  value: 'COSMOS 76 + EDFS 10 + Kepler second-pass 772 (vetted lists only)'
  dim: 'Bulk catalogues (3812 + 8342) run at the same cuts as context only: no excess over scrambled controls in either bulk sample.'
- label: frozen cuts
  value: '10-200 arcsec; dmu at most max(3 sigma_vec, 6 mas/yr)'
  dim: 'Fixed in a dated rules file before any pair matching; magnitude/colour deliberately not a cut (recorded as diagnostics).'
---

# 9 pairs pass the frozen wide-pair cuts (10-200 arcsec; proper-motion difference at most max(3 sigma, 6 mas/yr)) in the vetted Roman proper-motion lists (COSMOS 76, EDFS 10 candidates, Kepler-tile second pass 772), but ZERO are confirmed as physical pairs: Gaia DR3 returns no usable parallax for any pair (8 pairs unchecked - no Gaia source within 2 arcsec of the propagated position for either component; 1 pair consistent only in the weak sense that one component has a two-parameter Gaia match with no parallax). Real counts do not establish an excess over position-scrambled controls in the Kepler sample (2 real vs 5.7 scrambled) and show only a marginal, Gaia-unsupported excess in COSMOS (7 real vs 3.5 scrambled, of which 5 involve unverified COSMOS rows). No wide co-moving binary population is claimed; the 4 primary-tier pairs are photometric candidates requiring independent distance confirmation.

## Evidence

The starting lists are the pm search's vetted proper-motion tables, read
read-only: COSMOS final candidates (76 rows; Roman program 1049),
Euclid Deep Field South candidates with status "candidate" (10 of 15
rows; program 1062; the 2 "outside the pre-registered list" rows were
run as a flagged secondary pool and produced no pair), and the
Kepler-tile second-pass list (772 rows, 234 of 314 cones = 91.7% of the
tile; program 1087). The full COSMOS matched catalogue (3,812 rows) and
the Kepler confirmed list (8,342 rows) were run at the identical cuts
as bulk context only and never supply draft candidates, following the
wave-1 lesson that bulk-sample tails are class/distance-driven. Cuts
were frozen in a dated rules file before any pair was matched:
separation 10–200 arcsec and proper-motion vector difference at most
max(3·sigma_vec, 6 mas/yr), with sigma_vec from the pm per-axis errors.
Two dated amendments, both before any Gaia result was used, fixed the
shifted-position control (a uniform shift is a rigid translation and
tests nothing; per-star displacements and pm-style displaced-companion
trials replaced it) and corrected a Gaia must-return control that
required a <100 pc star in a field that has none. Individual component
stars in the COSMOS pairs were already published as movers in PR 533
(index cones at 0.0 arcsec); this entry claims only the pairing
analysis. No prior wide-pair entry covering these pairs exists in the
Skydex index (text search for pair/binary findings returns only
unrelated entries).

## Measured

- Geometric pairs at 10–200 arcsec: COSMOS 44 of 76 stars, EDFS 0 of
  10, Kepler 33 of 772. Passing the motion cut: COSMOS 7, EDFS 0,
  Kepler 2 (9 total, listed below).
- Controls, same cuts: position-scrambled catalogues (×20, motions
  attached to stars, positions permuted) give COSMOS 3.50 ± 1.76 and
  Kepler 5.70 ± 1.72 passing pairs, EDFS 0. Per-star 300–600 arcsec
  jitter trials (×10) give COSMOS 2.10 and Kepler 3.50; displaced-
  companion cross trials (±300/±600 arcsec in declination) give
  COSMOS 6/6/3/3 and Kepler 5/5/6/6 raw (cross counting carries about
  twice the unordered expectation). So Kepler shows no excess (2 real
  vs 5.7 scrambled) and COSMOS a marginal one (7 vs 3.5 ± 1.8), of
  which 5 of the 7 real pairs involve COSMOS rows flagged
  "unverified" in the pm final table (down-tier here).
- Bulk diagnostic at the same cuts: COSMOS pmstars 29,367 real vs
  29,389 ± 108 scrambled (×5); Kepler confirmed 1,320 vs 1,339 ± 30.
  No bulk excess: at bulk density the 6 mas/yr floor passes tens of
  thousands of chance alignments among small-motion field stars, which
  is why bulk pairs are never candidates here.
- Gaia DR3 (read-only TAP; must-return control: 0.1° COSMOS cone with
  parallax > 2 returns 5 rows; propagated-position method validated
  on the known COSMOS pmstar J095952.90+021157.9, whose Gaia source is
  recovered at its 2016.0 propagated position): of 16 unique pair
  components, 1 matches a Gaia source within 2 arcsec (Kepler
  Roman J191834.84+411757.6, G = 21.0, two-parameter solution, no
  parallax) and 15 have no Gaia source at all. Tiers: 0 confirmed,
  1 weakly consistent (match present, no parallax, no contradiction),
  0 refuted, 8 pairs unchecked.
- SIMBAD (Harvard TAP; control cone on 2MASS J19224321+4454542
  returns it): Kepler components have no SIMBAD row within 15 arcsec;
  COSMOS components show only COSMOS2015/2020 galaxy-catalogue
  neighbours within 15 arcsec, no stellar counterpart with a motion.
- Skydex index (10 arcsec cones on every component and midpoint): the
  COSMOS components match their already-published PR 533 table rows
  at 0.0 arcsec; no pair entry exists. Kepler components match
  nothing (the Kepler pm batch is unpublished).
- Pixel check: not triggered. No component carries an ambiguous or
  extended/galaxy flag in the pm tables; all are vetted multi-epoch
  point-source movers. The latent-image (persistence) test is not
  applicable: every source here is multi-epoch by construction (the pm
  lists require detections years apart with third-epoch/band tests),
  and no claim rests on a single date or visit.

## The 9 pairs passing the frozen cuts

- J100212.02+020326.3 + J100205.00+020217.5 (COSMOS_final, primary): sep 125.67 arcsec, dmu 5.54 mas/yr (threshold 6.95, sigma_vec 2.32), mu_mean 16.8 mas/yr, Gaia tier unchecked (no Gaia match for either component within 2 arcsec propagated), pm photometric distances 1048.479636 / 1463.752864 pc (diagnostic only).
- J100205.00+020217.5 + J100154.43+020021.5 (COSMOS_final, downtier): sep 196.43 arcsec, dmu 6.94 mas/yr (threshold 7.37, sigma_vec 2.46), mu_mean 13.7 mas/yr, Gaia tier unchecked (no Gaia match for either component within 2 arcsec propagated), pm photometric distances 1463.752864 / 1341.132231 pc (diagnostic only).
- J100043.19+015325.9 + J100052.39+015115.8 (COSMOS_final, primary): sep 189.63 arcsec, dmu 5.33 mas/yr (threshold 6.69, sigma_vec 2.23), mu_mean 15.9 mas/yr, Gaia tier unchecked (no Gaia match for either component within 2 arcsec propagated), pm photometric distances 1259.517824 / 1036.234101 pc (diagnostic only).
- J100054.01+020658.4 + J100045.04+020512.4 (COSMOS_final, downtier): sep 171.24 arcsec, dmu 4.84 mas/yr (threshold 6.0, sigma_vec 1.44), mu_mean 8.4 mas/yr, Gaia tier unchecked (no Gaia match for either component within 2 arcsec propagated), pm photometric distances 1210.199165 / 437.274347 pc (diagnostic only).
- J095959.62+020809.6 + J095949.56+021010.4 (COSMOS_final, downtier): sep 193.21 arcsec, dmu 5.65 mas/yr (threshold 6.0, sigma_vec 1.82), mu_mean 9.4 mas/yr, Gaia tier unchecked (no Gaia match for either component within 2 arcsec propagated), pm photometric distances 799.685571 / 1701.712204 pc (diagnostic only).
- J100007.85+021036.8 + J095959.62+020809.6 (COSMOS_final, downtier): sep 192.09 arcsec, dmu 1.0 mas/yr (threshold 6.0, sigma_vec 1.65), mu_mean 11.2 mas/yr, Gaia tier unchecked (no Gaia match for either component within 2 arcsec propagated), pm photometric distances 1066.180512 / 799.685571 pc (diagnostic only).
- J100021.58+023822.0 + J100027.59+024049.0 (COSMOS_final, downtier): sep 172.48 arcsec, dmu 2.98 mas/yr (threshold 6.0, sigma_vec 1.52), mu_mean 6.5 mas/yr, Gaia tier unchecked (no Gaia match for either component within 2 arcsec propagated), pm photometric distances 746.913588 / 944.036187 pc (diagnostic only).
- Roman J191827.62+411631.9 + Roman J191834.84+411757.6 (Kepler772, primary): sep 118.09 arcsec, dmu 12.74 mas/yr (threshold 13.25, sigma_vec 4.42), mu_mean 35.6 mas/yr, Gaia tier gaia_consistent (Gaia match(es) present but no parallax SNR>=3 (snr_a=nan snr_b=nan); no contradiction), pm photometric distances 2611.666 / 6963.96 pc (diagnostic only).
- Roman J195137.31+495717.9 + Roman J195136.66+495702.9 (Kepler772, primary): sep 16.26 arcsec, dmu 3.44 mas/yr (threshold 37.91, sigma_vec 12.64), mu_mean 61.2 mas/yr, Gaia tier unchecked (no Gaia match for either component within 2 arcsec propagated), pm photometric distances 235.359 / 55.299 pc (diagnostic only).

## Inferred

With no Gaia parallax for any pair and no control-beating excess in
the Kepler sample, no physical wide-pair population is established in
these lists. The COSMOS excess (7 vs 3.5 scrambled) is within about
2 sd of the scramble distribution, is dominated by small-motion
white-dwarf-class rows whose pm vectors cluster within the 6 mas/yr
floor, and 5 of its 7 pairs are down-tier on unverified components.
The 4 primary-tier pairs (2 COSMOS, 2 Kepler) are photometric
candidates only: their pm photometric distances are class-dependent
diagnostics (the Kepler white-dwarf/ultracool `d_ms` values are
MS-locus upper bounds), not distance confirmations.

## Confidence

- High that zero pairs are Gaia-confirmed and none is refuted: the
  Gaia control and the propagated-position validation both pass, and
  15 of 16 components simply have no Gaia source (they are too faint,
  G ≳ 21, for DR3 astrometry).
- Moderate on the control comparisons: the ×20 scramble is the
  primary control and preserves footprint and density exactly; the
  jitter and displaced-companion trials are secondary sanity checks
  with the stated counting caveat.
- Low on any individual pair being physical: motion differences of
  the COSMOS pairs sit at the 6 mas/yr floor rather than well inside
  the formal errors, and the Kepler 118 arcsec pair passes only
  because its formal errors are large (dmu 12.7 vs threshold 13.2
  mas/yr).

## Left out

- Kepler full-tile final run: no finished candidate table exists;
  the 91.7%-area second pass is used as-is and the pipeline was not
  rerun. The Kepler search is blind to white dwarfs hotter than about
  10,000 K (pm magnitude window), so hot-white-dwarf wide pairs are
  outside this search entirely.
- Pairs where one component is in a bulk catalogue only (COSMOS
  pmstars or Kepler confirmed/Gaia companions): excluded from primary
  candidates by design (wave-1 vetted-list lesson). The pm search's
  own Kepler 2–20 arcsec CPM analysis on the confirmed+Gaia bulk
  sample (134 pairs vs 77.5 displaced) is a different sample and
  separation range and is not re-claimed here.
- Radial velocities, spectroscopic confirmation, and Gaia DR4-era
  parallaxes for the faint components: not available in these
  products. Roman cutouts were not downloaded because no component
  triggered the frozen pixel-check criterion.

## Open questions

- Do the 4 primary-tier pairs survive when Gaia (or a future release)
  supplies parallaxes at G ≳ 21, or when the Kepler full-tile list is
  finished? The tables bundle gives every number needed to re-tier
  them.
- Is the marginal COSMOS excess (7 vs 3.5 scrambled) a real wide-
  binary signal concentrated in white-dwarf-class rows, or the tail
  of the scramble distribution? A larger vetted COSMOS list (the
  full-tile Kepler batch when finished) would decide it.
