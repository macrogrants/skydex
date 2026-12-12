---
id: roman-lmc-old-cluster-search-limits
name: "Roman commissioning LMC field: old/red star-cluster density search and its limits"
short_description: "Faint/mid point-source density search for old LMC clusters in 1018: no unmatched candidate passes frozen checks"
claim: "A frozen single-band point-source density search (program 1018, F146 only: S/N >= 10, F146 <= 22.5, sharpness 0.35-1.10; radii 15/30/60 arcsec against a 1.5-3R annulus) with channels disjoint from the wave-5 young-cluster search (F: 20.5 < F146 <= 22.5, the faint old-population channel; M: 18.5 < F146 <= 20.5, the mid-brightness RGB channel; thresholds F: S >= 7 and excess >= 40, M: S >= 6 and excess >= 12, frozen 2026-12-12 before any density maxima) over 0.284 deg2 of the LMC field finds 57 merged above-threshold groups. 42 match a catalogued SIMBAD cluster within 120 arcsec; the 15 unmatched groups fail date-B confirmation (9), pixel concentration / edge checks, or both, and no unmatched old-cluster candidate is claimed. The faint channel shows no excess over block-shuffle or magnitude-shuffle controls at any scale (real 3/12/39 against block-shuffle ranges 15-20/31-34/35-40 at R = 15/30/60 arcsec), so it is gradient-dominated in this crowded bar field. The mid channel does recover known clusters (real 15/13/14 against block-shuffle 2-3/3-5/6-14 and magnitude-shuffle 1-5/1-3/1-4; the three strongest peaks are NGC 1939, NGC 1916 and NGC 1928, and all three named old globulars inside the footprint are recovered at every scale in the M channel), which is the positive control. Injections show sensitivity only to rich compact systems (F: 160 injected sources within 15 arcsec recovered 20/20, 80 recovered 2/20; M: 80 within 15 arcsec 20/20, 40 recovered 6/20), so poor or loose old clusters are not excluded."
claim_type: null-result
status: candidate
kind: old-cluster-search-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: figure
images:
  figure: findings/assets/roman-lmc-old-cluster-search-limits/search_summary.png
  figure_caption: "Left: above-threshold peak counts, real (date-A catalogues) against block-shuffle and magnitude-shuffle control ranges, per channel (F faint-old 20.5-22.5, M RGB 18.5-20.5) and scale. Centre: injection recovery fractions. Right: positive control for named old globulars inside the footprint."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018
summary_rows:
- label: Sample searched
  value: "1,452,904 point sources (date A linked catalogues, 18 detectors); F channel (20.5 < mag <= 22.5) 1,179,859, M channel (18.5 < mag <= 20.5) 207,870; covered area 0.284 deg2"
  dim: "program 1018 is F146 only (865 exposures), so there is no colour lever; the disjoint magnitude channels are the single-band old-population substitute, stated as a limitation"
- label: Above-threshold groups (merged)
  value: "57 groups; 42 match a SIMBAD cluster within 120 arcsec; 15 unmatched, none passes date-B confirmation plus pixel concentration"
  dim: "thresholds frozen 2026-12-12 before counting: F S >= 7 and excess >= 40; M S >= 6 and excess >= 12, at R = 15/30/60 arcsec"
- label: Positive control (named old globulars in footprint)
  value: "NGC 1916, NGC 1928, NGC 1939 all recovered in M at R = 15/30/60 arcsec; 68 of 126 SIMBAD clusters in the footprint bbox above frozen threshold at some scale/channel (KDTree annulus statistic)"
  dim: "NGC 1783, 1978, 2173, 2210, 2257 are outside the SIMBAD cone/footprint and NGC 2005 (RA 82.54) is outside the date-A footprint; not tested"
- label: Injection recovery
  value: "F R15: 160 sources 20/20, 80: 2/20. M R15: 80: 20/20, 40: 6/20. At R30/60 recovery is at most 12/20 (F, 320 sources, R30) and 6/20 (M, 80, R30)"
  dim: "Gaussian clusters (sigma = R/2) injected into a block-shuffled catalogue, 20 trials per (channel, R, richness)"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1018; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-cluster positions: SIMBAD (Harvard mirror TAP)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1018 (LMC field)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No unmatched old-cluster candidate in the 1018 field; scoped sensitivity limits stated
reproduce:
  command: "See attached code bundle and run_all.sh; it rebuilds the samples (from the cached linked LMC reference catalogues described in the text), the density maps, controls, injections, catalogue matches, pixel cutouts and classification from the public products."
  data_inputs: "Public Roman bucket program 1018 L4 linked reference catalogues (cached by the earlier LMC work) and L3 F146 coadds (one sky cell at a time, deleted after use); SIMBAD Harvard TAP cone searches; Skydex index match.py"
---

## What was searched

Program 1018 (LMC field, centred near RA 80.5, Dec -69.5) contains 865 exposures, all in F146. Because the program is single-filter, there is no Roman colour information: a "red" selection cannot be measured from these data at all. The wave-5 young-cluster search (muse_lmcclusters) therefore used a bright channel (F146 <= 20.5) as its lever. This old-cluster search is the complement: two disjoint magnitude channels that exclude that bright lever - a faint channel F (20.5 < F146 <= 22.5, where an old turn-off/subgiant/lower-RGB population concentrates) and a mid channel M (18.5 < F146 <= 20.5, the RGB range) - with thresholds frozen in a dated rules file on 2026-12-12 before any density map or peak list was computed for this search. Any survivor would have been a density candidate only; an "old cluster" reading would have had to rest on pixel morphology, the absence of a wave-5-type bright excess, and the known-cluster catalogues, never on a Roman colour. This limitation is part of the result, and a colour-shuffle control is not applicable.

The sample is the linked multi-exposure reference catalogues built by the earlier LMC work (18 detectors), read-only and rebuilt by the attached sample script: date A primary (1,851,040 pooled sources; 1,452,904 after frozen cuts S/N >= 10, F146 <= 22.5, 0.35 <= sharpness <= 1.10; F 1,179,859, M 207,870), date B (1,418,933 cut sources) used only as independent confirmation density at candidate centres. Pooling both dates was abandoned in wave 5 by dated amendment (detector-dependent duplicate rates at 0.5 arcsec dedup in this crowded field); areas covered only on date B are not searched.

The statistic counts point sources within R = 15, 30, 60 arcsec of each 2-arcsec grid point and compares with a 1.5R-3R annulus, scaled by covered area (coverage from a dilated occupancy mask; usable positions need >= 85% inner-disk and >= 70% annulus coverage; covered area 0.284 deg2). Field-gradient handling: the annulus estimates the local field at each position rather than a global mean, covered-area ratios correct for footprint holes, and the primary control randomises positions only within 240-arcsec blocks, preserving the large-scale bar gradient and coverage while destroying sub-240-arcsec clustering. The known limitation - a steep gradient across the annulus itself - is exactly what those controls measure. Peaks are merged across scales/channels within 60 arcsec. This search is distinct from the wave-5 young-cluster search (disjoint channels; 47 of the 57 merged groups overlap a wave-5 group within 60 arcsec, recorded per object), from the external-galaxy globular-cluster search, and from the deep-field resolved-clump search.

## Real against controls, and positive control

Raw above-threshold peak counts (real date-A): F 3/12/39 and M 15/13/14 at R = 15/30/60 arcsec. Block-shuffle controls (4 seeds) give F 15-20/31-34/35-40 and M 2-3/3-5/6-14; magnitude-shuffle controls (3 seeds) give F 11/12-15/34-36 and M 1-5/1-3/1-4. The faint channel therefore has no excess over either control at any scale: in the bar field its annulus statistic is dominated by the large-scale gradient and mosaic structure, the same failure mode documented for the wave-5 all-source channel. The mid channel does show a real excess over both controls at 15-30 arcsec, as expected from the known clusters it recovers.

The merged above-threshold list has 57 groups. The three strongest M peaks are NGC 1939 (S = 27.1), NGC 1916 (23.2) and NGC 1928 (21.4). As a positive control, annulus densities at catalogue positions (KDTree statistic, no mask correction) recover all three named old globulars inside the footprint - NGC 1916, NGC 1928, NGC 1939 - above the frozen threshold in M at every scale (M S = 11.9-26.3), while their F densities at R = 15 arcsec are near zero or negative (NGC 1916 F S = -7.8): in crowded cores the faint catalogue population is depleted by blending, so an old cluster need not show a faint-channel excess at all. Of the nine frozen named old/intermediate-age systems, NGC 1783, 1978, 2173, 2210 and 2257 do not appear in the 0.9-degree SIMBAD cone and NGC 2005 (RA 82.54) lies outside the date-A footprint; only the three above were tested. Across all 126 SIMBAD clusters inside the footprint bounding box, 68 are above the frozen threshold in F or M at at least one scale. In total 42 of the 57 merged groups match a SIMBAD cluster (Harvard TAP cone, 0.9 deg, object types Cl*/ClG/ass; control cone returns OGLE-CL LMC 370; 459 clusters) within the frozen 120-arcsec radius. The Skydex index (commit 1c822697b48f, 639 findings; match.py, 120 arcsec) at the 15 unmatched positions returns only individual variable-star/eclipsing/flare table rows (4,476 matches in 10 findings, overwhelmingly the published LMC variable-star tables, as expected anywhere in this dense field); no Skydex cluster entry matches.

## Pixel verification and the 15 unmatched groups

Every merged group has an L3 F146 preview cutout from its sky cell (57 cutouts, pixels_preview/). Full coadd cutouts (each file GWCS, one cell at a time, deleted after use) were made for the groups that pass the catalogue and date-B checks plus the top three known positive controls: the centre-to-annulus mean-flux ratio (r <= 15 arcsec against 30-60 arcsec) is 4.94 for NGC 1939 and 7.18 for NGC 1916, confirming a concentrated cluster at the centre, and 1.28 for NGC 1928 (19 arcsec from its cell edge). For the six unmatched groups that pass date-B confirmation the ratios are 1.77, 0.70, 0.91, 0.93, 0.67 and 0.69, and four of the six centres lie within 30 arcsec of a sky-cell edge (margins 7, 17, 24 and 25 arcsec; the other two are at 40 and 106 arcsec with ratios below 1). The one high ratio (1.77, at RA 79.9047, Dec -69.3926, F channel R = 60 arcsec) sits 17 arcsec from a cell edge where the cutout truncates, so it is classified as a cell/coverage-edge artefact, not a cluster. The remaining two date-B-passing unmatched groups (RA 80.1743, Dec -69.8676 and RA 79.6921, Dec -69.5665) show no central pixel concentration (ratios 0.70 and 0.93) and are classified as chance field fluctuations. The other nine unmatched groups fail the frozen date-B confirmation outright. In total: 42 known clusters, 9 chance/not confirmed on date B, 4 cell/coverage-edge artefacts, and 2 chance field fluctuations; no group is classified as an old-cluster candidate.

Independent date-B catalogue densities at the same centres (same annulus method, no mask correction) confirm the pixel reading for most groups: of the 15 unmatched groups, 6 pass the frozen date-B confirmation (own channel, own R: d1 S >= 3 and excess > 0) and 9 do not. Details per object are in the attached classification table, which also records the wave-5 overlap for each group.

Latent-image (persistence) applicability: the pixel checks rest on L3 coadds of hundreds of exposures across two dates, not on single-date or single-visit detections, so the predecessor-exposure latent test does not apply to these cluster-scale overdensities; no individual faint source is claimed.

## Sensitivity, limits, and what is not excluded

Catalogue-level injections (Gaussian clusters, sigma = R/2 truncated at 3 sigma, into a block-shuffled catalogue; 20 trials per configuration) recover in F at R = 15 arcsec: 160 injected sources 20/20, 80 sources 2/20, 40 sources 0/20; at R = 30 arcsec at most 12/20 (320 sources) and at R = 60 arcsec at most 5/20 (40 sources, a gradient artefact of the statistic rather than sensitivity). In M at R = 15 arcsec: 80 sources 20/20, 40 sources 6/20; at R = 30/60 arcsec at most 6/20 and 1/20.

The scoped limit is therefore narrow and is stated as such: within the date-A coverage (0.284 deg2), there is no unmatched old-population cluster of the kind these channels can see - roughly, no system with of order 160 or more faint (20.5-22.5) point sources concentrated within ~15 arcsec above the local field, and no unmatched system with of order 80 mid-brightness (18.5-20.5) sources within ~15 arcsec, that also survives date-B confirmation and pixel concentration. Poor clusters, loose systems, clusters whose old population is already catalogued as a known SIMBAD system, faint clusters below the injection thresholds, and any cluster in the date-B-only footprint are not excluded. The positive control bounds the interpretation: the same M statistic that finds NGC 1916/1928/1939 would have listed a comparably rich unmatched system, and the pixel check would have had to reject it individually.

## What was not checked

- VizieR Bica et al. (2008) LMC cluster catalogue directly: the direct file paths returned 404 and the TAP route was not completed on 2026-12-12; recorded as not checked by that route (see known_querylog.txt in the bundle). The SIMBAD aggregate actually queried indexes the same literature systems (OGLE-CL, BSDL, H88, BRHT and others; 459 clusters in the field cone).
- Any colour information: program 1018 is F146 only, so no red-selection or colour-shuffle test exists in these data.
- Ages of the 459 SIMBAD cone clusters: SIMBAD object types were queried, not ages; "old" for the positive-control systems is their literature classification for the named systems only.
- Date-B-only sky area; the date-B catalogues were used only as a confirmation density.
- Pixel-level injections: recovery is measured at catalogue level only.
- Per-source latent-image tests (no single-date source is claimed; see above).

## Reproduce

The attached code bundle contains the dated frozen rules, the sample builder, the density/controls/injections analysis, the SIMBAD matching script, the positive-control and date-B confirmation script, the sky-cell assignment and L3 preview script, the full-coadd pixel script (coadds downloaded one cell at a time and deleted; cutout PNGs are not bundled), the classification, figure and table scripts, plus the concatenated output tables. run_all.sh lists the commands in order; each step is single-threaded and gated on machine load. The sample builder reads the cached linked reference catalogues under the project work/lmc/lc (built from the public bucket by the earlier LMC work); if absent they must be rebuilt from the bucket first.
