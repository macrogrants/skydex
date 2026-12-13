---
id: roman-commissioning-galaxy-size-outlier-search-limits
name: 'Roman commissioning fields: galaxy size-outlier search and its limits'
short_description: 'Size outliers in Roman 1049/1062/1084: no excess over controls in either tail; pixel limits stated'
claim: 'A frozen search for galaxies with extreme apparent size for their magnitude (both tails of the F158 size-magnitude locus residual) in Roman commissioning fields 1049 (COSMOS), 1062 (EDFS) and 1084 (PFAC) finds no excess over controls in either tail in any field: large-tail counts are 19, 3 and 479 against size-shuffled control means of 19.3, 3.3 and 478.3, and compact-tail counts are 289, 290 and 108 against 358, 331 and 132.7. Pixel verification (L3 F158 coadds, aperture growth/extent and second moments against same-cell stars) of every frozen ranked passer (59, 43 and 80 targets) leaves zero large-tail passers in any field (all blends, bright-star spikes or unresolved cores) and 48 quantitative compact-tail passers, of which 2 are rejected visually (centred diffraction spikes) and 22 are known galaxies or Skydex/compactgal overlaps. The remaining 24 compact tail members pass every individual frozen check except that the population they are drawn from shows no excess, so they are reported as normal size-scatter tail members, not as a new population, and no individual source is claimed. No distance, physical size or surface-brightness class is claimed for any source.'
claim_type: null-result
status: candidate
kind: galaxy-size-outlier-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: figure
images:
  figure: findings/assets/roman-commissioning-galaxy-size-outlier-search-limits/locus_combined.png
  figure_caption: 'Galaxy size-magnitude loci (black lines, per-bin medians of r50_f158) with large-tail (red circles) and compact-tail (blue squares) passers, per field. Passer counts match shuffled controls in both tails.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Searched (Q-passing sources; galaxy locus sample)
  value: '1049: 55,571 (46,413); 1062: 43,513 (36,602); 1084: 61,423 (45,976)'
  dim: 'masters linked across visits/filters per sky cell, deduplicated within 1.5 arcsec; S/N at least 8, m158 19.0-24.5, repeated detections, cell-edge inset (frozen RULES)'
- label: Large tail, real against K1 magnitude-shuffle / K2 size-shuffle control means
  value: '1049: 19 against 18.7 / 19.3; 1062: 3 against 5.0 / 3.3; 1084: 479 against 491 / 478.3'
  dim: 'logres at least +0.30 dex and z at least +5, r50 at least 1.0 arcsec, ext at least 0.50; 3 permutations each, seed 20261212'
- label: Compact tail, real against K1 / K2 means
  value: '1049: 289 against 1159 / 358; 1062: 290 against 986 / 331; 1084: 108 against 636 / 132.7'
  dim: 'Amendment A1 v2 compact definition (the frozen v1 z at least 5 cut is unreachable for resolved sources); star-reservoir K3 counts are 569, 695 and 1009'
- label: Pixel-verified ranked subset
  value: '182 targets checked (59 + 43 + 80); 0 large-tail passers; 48 quantitative compact passers, 46 visual pass, 24 with no known match'
  dim: 'top 40 per field and tail by |z| frozen in advance; visual inspection of all quantitative passers plus the frozen 10 percent failure spot-checks'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard mirror TAP), NED (TAP), Skydex index, and the muse_compactgal candidate tables (read only).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No size-outlier excess in either tail; scoped limits stated
  plot:
    mode: line
    x_label: Field (1049, 1062, 1084)
    y_label: Real tail count minus size-shuffled (K2) control mean
    y_ref: 0.0
    series:
    - label: "Large tail"
      color: "#d62728"
      points:
      - [0, -0.3, 0.0]
      - [1, -0.3, 0.0]
      - [2, 0.7, 0.0]
    - label: "Compact tail"
      color: "#1f77b4"
      points:
      - [0, -69.0, 0.0]
      - [1, -41.0, 0.0]
      - [2, -24.7, 0.0]
reproduce:
  command: 'See attached scripts and run_all.sh in the attached code bundle; they rebuild every table in the bundle from the cached master catalogues and range-read L3 coadds as described in the text.'
  data_inputs: 'Public Roman bucket L3 sky-cell catalogues via cached masters (work/highz/master for 1062/1084, muse_compactgal master for 1049, read only) and L3 F158 coadd images read by HTTP range requests (anonymous, read-only); SIMBAD Harvard and NED TAP cone searches; Skydex index match.py'
---

## What was searched

Galaxies whose apparent size is extreme for their apparent magnitude, in both tails, in three Roman commissioning deep fields: 1049 COSMOS (F062+F158 masters), 1062 EDFS and 1084 PFAC (multi-filter masters). The primary size is r50_f158, the inverse-variance weighted mean of the per-detection flux-fraction-50 radius over visit coadds; the primary magnitude is m158_ap = 31.4 - 2.5 log10(aper02 flux). No colour or environment cut is applied in selection, which separates this search from the published red compact-source search (PR 745): that search required red resolved-but-compact sources and cluster association, whereas here the compact tail is defined by residuals from the galaxy size-magnitude locus in a colour-blind sample, and the large tail has no counterpart there. Any passer within 2 arcsec of a compactgal A3-pass position is flagged as an overlap and never re-claimed; overlaps with the larger compactgal v2 field population are flagged for information in the attached tables.

Parent samples are the cached per-cell linked masters (353,742 raw rows in 1049, 1,338,573 in 1062, 3,285,788 in 1084), deduplicated within 1.5 arcsec brightest-first (272,955, 695,515 and 1,827,104 retained). Frozen quality cuts (written in the attached dated rules file before any locus was built) require S/N at least 8 in F158, 19.0 <= m158_ap <= 24.5, a repeated detection (at least 2 S/N>=5 detections, or at least 2 detections spanning more than 1 day), and a 200-pixel cell-edge inset, leaving 55,571, 43,513 and 61,423 sources. Galaxy loci (ext_f158 >= 0.50; 46,413, 36,602 and 45,976 sources) are per-field 0.5-mag-bin medians of log10(r50) with MAD sigmas of 0.16-0.24 dex; star loci (ext < 0.10) sit at r50 about 0.13 arcsec in all fields. The frozen large tail requires logres >= +0.30 dex, z >= +5, r50 >= 1.0 arcsec and ext >= 0.50. The first frozen compact definition (z <= -5) proved unreachable for any resolved source (Amendment A1, written after seeing only aggregate locus statistics and the v1 count of zero: at sigma about 0.2 dex it would require r50 below the star locus), so the compact tail was amended before any individual candidate was examined to logres <= -0.30 dex, z <= -1.5, r50 <= 0.30 arcsec, ext >= 0.50, and r50 above the star median + 3 sigma in its magnitude bin. Catalogue artefact exclusions (a catalogue neighbour within 1 arcsec at >=10 percent of the candidate flux, or a source brighter than m158 17.5 within 5 arcsec) remove 0, 3 and 6 further passers in the three fields. If a field-tail sample exceeds 40, the frozen ranked subset for pixel work is the top 40 by |z|; truncation is stated in every count below.

## Real against controls

Large tail, real against the two permutation controls (three permutations each; K1 permutes magnitudes, K2 permutes sizes within 1-mag bins): 1049 has 19 real against K1 mean 18.7 (21, 17, 18) and K2 mean 19.3 (20, 19, 19); 1062 has 3 against 5.0 (4, 5, 6) and 3.3 (3, 4, 3); 1084 has 479 against 491 (493, 483, 497) and 478.3 (478, 479, 478). Compact tail: 1049 has 289 real against K1 mean 1159 and K2 mean 358 (358, 364, 352); 1062 has 290 against 986 and 331 (329, 342, 322); 1084 has 108 against 636 and 132.7 (125, 132, 141). In no field and no tail does the real count exceed either control; in the compact tail the real count is below the size-shuffled control in all three fields (by 69, 41 and 25). The K1 (magnitude-shuffled) compact controls are far higher because shuffling magnitudes assigns many large faint galaxies to bright bins where a small-for-that-bin residual is easier to reach; K2, which preserves the magnitude-size relation within 1-mag bins, is the relevant comparison and it shows no excess. A third control, the star reservoir that would enter the compact residual box if the ext >= 0.50 requirement were dropped (K3), contains 569, 695 and 1009 sources in the three fields, showing the point-source population alone fills a larger box than the galaxy compact tail. Ranked subsets pixel-checked were 19 large + 40 compact (1049), 3 + 40 (1062) and 40 + 40 (1084): 182 targets in total, every one of them checked.

Sensitivity is catalogue-level only, as frozen: per magnitude bin the locus sigma (0.16-0.24 dex) and the star-locus r50 sigma set the smallest resolvable deviation, and the attached locus tables give the full selection function per bin. Pixel-level injection through L4 extraction was not done and is not claimed.

## Pixel verification

Each ranked target was measured on the F158 L3 visit coadd of its cell (HTTP range reads via the attached l3io helper; no whole images retained): aperture fluxes at r = 0.2, 0.4, 1.0 and 2.0 arcsec, growth g = f(0.4)/f(0.2), extent e = f(1.0)/f(0.4), and second moments in a +-1.65 arcsec box, compared with at least 5 (in practice up to 40) same-cell bright stars (ext < 0.10, S/N >= 20). A dated implementation correction (Amendment A2) is disclosed here because it changed the quantitative outcome: the first pixel run used a +-110 px moments box in which the star medians were 40-60 px and the candidate moment was frequently NaN (43 of 43 in 1062), so no target could pass the moment criteria as frozen. The rerun with the frozen +-30 px box and NaN-safe weights is the run reported here; first-run tables are preserved in the working directory but are not used. Second-filter consistency uses the catalogue r50 ratio (F062 in 1049, F106 in 1062/1084) within a factor 2.5 (large) or 2 (compact).

Large tail: zero of the 62 ranked large targets pass in any field. Their pixel classes are artefact/blend (15 in 1049, 2 in 1062, 36 in 1084), star-like/unresolved cores (4, 1, 3) and inconsistent second filter (0, 0, 1). The stamps show why: most sit on bright-star diffraction spikes, within 1 arcsec of a comparable catalogue neighbour, or on a saturated neighbour pair (for example the 1084 large passers at r50 15-22 arcsec are spike-crossing positions, not galaxies). Compact tail: 48 of 120 ranked compact targets pass the quantitative criteria (21 in 1049, 20 in 1062, 7 in 1084), with aperture growth 1.4-2.3 against same-cell star medians of about 1.35, moment major axes 0.33-0.52 arcsec, no catalogue neighbour within 1.0 arcsec, and second-filter r50 ratios 0.6-1.0. All 48 quantitative passers were inspected visually on stamps, plus the frozen 10 percent random spot-checks of quantitative failures per field and tail (13 stamps). Two 1084 passers (263.9359, +73.0013 and 261.8605, +73.2260) are rejected visually: diffraction spikes radiate from the catalogue centre, a star-like pattern that overrides the quantitative pass. The remaining 46 are single centred compact profiles with no visual override; 1049 and 1062 passers look like ordinary small elliptical galaxies, and one 1084 passer (264.0684, +72.8917) has a bright-star spike band just south of its halo but a separate centred core. Spot-checked failures are confirmed as close-pair blends, bright stars, spike crossings or blank coverage positions; none overrides to a pass.

Latent-image (persistence) statement: the ranked subsets rest on per-visit L3 coadds with the frozen repeated-detection requirement, i.e. multi-visit sources, so the single-date predecessor-exposure test is not applicable to them as a class, and the detection count and date span of every ranked target are in the attached tables. One pixel-pass tail member in 1084 (264.030169, +73.508156) rests on 2 detections spanning 0.08 d; the latent predecessor test would be required before any candidate claim for that source, it was not run, and no claim is made for it here. No other pixel-pass source spans less than 12 days (1049 passers span 18.6 d with 2 detections; 1062 passers span 12.6-12.8 d with 2-4 detections; the other two 1084 passers span 57 and 61 d).

## Known-object checks

Checks were run on all 182 ranked targets on 2026-12-12: Skydex index match.py at 5 arcsec (index commit bc40040bc20dd6038abe8e65b5ea01042d4f53dc, 2026-12-12T20:31:28Z; 16 matches in 7 findings), dedupe against muse_compactgal A3-pass and v2 positions at 2 arcsec, and SIMBAD (Harvard TAP, 5 and 30 arcsec cones) and NED TAP (5 arcsec) cones. Both TAP query paths passed their must-return controls before any result was trusted (SIMBAD cone on Abell 3128 returns rows; NED cone on NGC 1316 returns NGC 1316); no path is recorded as not checked. A separation-aware rerun for the 46 visual passers gives the closest SIMBAD and NED counterpart and its separation for every target (attached tables).

Of the 46 visually passing compact targets, 22 are known: in 1049, 20 of 21 quantitative passers have a catalogued COSMOS galaxy (SIMBAD G/rG, NED G with a redshift in most cases) within 0.3 arcsec, several also match Skydex control-sample tables at <0.1 arcsec and one (150.261628, +2.766735) is a compactgal A3 passer at zero separation; the one 1049 exception (150.622233, +2.119104) matches a SIMBAD star-type COSMOS entry at 0.16 arcsec and a WISEA source with no type or redshift. In 1084, 264.364994 (+73.390519) is a Skydex grism emission-line candidate at 0.0 arcsec and 265.749174 (+72.943085) is both a compactgal A3 passer and a Skydex galaxy-pair table entry at 0.0 arcsec. The other three 1084 visual passers have no SIMBAD counterpart within 5 arcsec and at most a WISEA-only NED counterpart. In 1062, none of the 20 visual passers has a SIMBAD counterpart within 5 arcsec or a NED galaxy with a type/redshift within 2 arcsec; 15 have a WISEA-only NED counterpart within 2 arcsec (no type, no redshift) and 5 have no NED counterpart within 5 arcsec. For information, 27 of the 48 quantitative passers coincide with the compactgal v2 field population within 2 arcsec (that population is not a claiming branch, and the field has no compactgal A3 passers in 1062 at all). Ten ranked targets in total match earlier Skydex tables at <2 arcsec (11 matches, one target appearing in two findings: close-quasar-pair control sample, TDE search tables, grism candidates and galaxy-pair verdicts; one further target matches a dust-lane table entry at 2.25 arcsec, which exceeds the 2 arcsec claiming radius and is noted only).

## Limits and conclusion

The search finds no population of extreme-size galaxies in excess of the ordinary size scatter in any of the three fields or either tail, and the large tail contains no pixel-verified member at all: every ranked large target is a blend, a spike position or an unresolved core. The 24 compact targets that pass the pixel, visual and known-object checks (20 in 1062, 3 in 1084, 1 in 1049 with a SIMBAD star-type match noted above) are therefore reported as the expected tail of the normal r50 distribution at their magnitudes (r50 0.18-0.30 arcsec at m158 19.3-21.5, logres -0.38 to -0.55 dex), not as candidates for a new class: their parent counts are at or below the size-shuffled controls, most have AllWISE counterparts, and 27 of the 48 quantitative passers were already in the compactgal v2 field population. They are listed with full measurements in the attached tables so that a future search with redshifts can revisit them as individual compact galaxies; no source is claimed here, and no physical size, distance or UDG/UCD membership is stated or implied. The limits are scoped to the frozen selection: sources fainter than m158 24.5, brighter than 19.0, with r50 above 0.30 arcsec in the compact tail or below 1.0 arcsec in the large tail, single-visit sources, and sources failing the ext >= 0.50 galaxy-locus requirement are outside this search by design.

## What was not checked

- Pixel-level injection through L4 extraction (needs L2 reprocessing); sensitivity is the catalogue-level selection function in the attached locus tables.
- The latent predecessor-exposure test for the single-span (0.08 d) 1084 tail member named above (no claim is made for it); all other pixel-pass sources span more than 12 days.
- Second-filter pixel measurements: second-filter consistency uses catalogue r50 ratios only, as frozen as one of the two allowed options.
- Redshifts, distances and physical sizes for every source (none are available uniformly for these fields); the 24 unflagged tail members are apparent-size objects only.
- Sources outside the frozen magnitude, size, ext and repeated-detection cuts, including the 3 catalogue-artefact-excluded passers per field in 1062/1084 tails, which are tabulated in the working tables but not pixel-checked because the frozen rules exclude them before the ranked subset.
- Skydex entries published after the index timestamp above; the index was not rebuilt for this continuation.

## Reproduce

The attached code bundle contains the locus/selection script (with both permutation controls and the star reservoir), the pixel verification script with its range-read image helper, the contact-sheet builder, the known-object scripts (Skydex match, compactgal dedupe, SIMBAD/NED TAP with controls, and the separation-aware candidate rerun), the summary/verdict builder, the dated frozen rules file with Amendments A1-A2, and the concatenated output tables (selection summaries, loci, per-target verdicts for all 182 ranked targets, known-object matches with separations, Skydex matches and visual notes). run_all.sh lists the commands in order; every compute step is single-threaded, run under nice/ionice and gated on the machine load as described in the rules file. The master catalogues are read-only inputs from the earlier highz and compactgal work in this project; if they are absent they must be rebuilt with those searches first.
