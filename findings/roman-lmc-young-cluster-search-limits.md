---
id: roman-lmc-young-cluster-search-limits
name: 'Roman commissioning LMC field: young star-cluster density search and its limits'
short_description: 'Single-band density search for young LMC clusters in program 1018: no unmatched candidate passes pixel checks'
claim: 'A frozen single-band point-source density search (program 1018, F146 only: S/N >= 10, F146 <= 22.5, sharpness 0.35-1.10; radii 15/30/60 arcsec against a 1.5-3R annulus; bright channel F146 <= 20.5 in place of a colour) over 0.284 deg2 of the LMC field finds 60 merged above-threshold groups. 45 match a catalogued SIMBAD cluster within 120 arcsec (the strongest bright-channel peaks are the known NGC clusters); the 15 unmatched groups show no cluster-like total-density excess in L3 pixel cutouts (12 flat profiles, one cell-edge case, and two bright-star concentrations without the faint-member excess of known clusters, dispositioned individually below) and are mostly not reproduced above the frozen thresholds in the independent date-B catalogue. No unmatched young-cluster candidate is claimed. Injections show the search is sensitive only to compact bright-rich systems (80 injected bright sources within 15 arcsec recovered 20/20; 40 recovered 1/20; the all-source channel recovers at most 30% (6/20, at R = 60 arcsec with 15 injected sources; 5/20 at R = 15 arcsec with 120)), so poor or loose clusters are not excluded.'
claim_type: null-result
status: candidate
kind: young-cluster-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: figure
images:
  figure: findings/assets/roman-lmc-young-cluster-search-limits/search_summary.png
  figure_caption: 'Left: above-threshold peak counts, real (date-A catalogues) against control ranges (block-shuffle; plus magnitude-shuffle for channel B), per channel (A all point sources, B bright) and scale. Right: injection recovery fractions (bright channel at all scales; all-source channel at R = 15 arcsec only).'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018
summary_rows:
- label: Sample searched
  value: '1,452,904 point sources (date A linked catalogues, 18 detectors), 273,045 bright (F146 <= 20.5); covered area 0.284 deg2'
  dim: 'program 1018 is F146 only (865 exposures), so there is no colour lever; the bright channel is the single-band substitute'
- label: Above-threshold groups (merged)
  value: '60 groups; 45 match a SIMBAD cluster within 120 arcsec; 15 unmatched, none pixel-verified as a cluster'
  dim: 'thresholds frozen before counting: A: S >= 7 and excess >= 25; B: S >= 6 and excess >= 12, at R = 15/30/60 arcsec'
- label: Injection recovery (bright channel, R = 15 arcsec)
  value: '80 injected sources: 20/20; 40: 1/20; 20 and 10: 0/20. All-source channel at best 6/20 (R60, 15 sources; 5/20 at R15 with 120)'
  dim: 'Gaussian clusters (sigma = R/2) injected into a block-shuffled catalogue, 20 trials per (channel, R, richness)'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1018; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-cluster positions: SIMBAD (Harvard mirror TAP).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1018 (LMC field)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No unmatched young-cluster candidate in the 1018 field; scoped sensitivity limits stated
reproduce:
  command: 'See attached code bundle and run_all.sh; it rebuilds the samples (from the cached linked LMC reference catalogues described in the text), the density maps, controls, injections, catalogue matches and pixel cutouts from the public products.'
  data_inputs: 'Public Roman bucket program 1018 L4 linked reference catalogues (cached by the earlier LMC work) and L3 F146 sky-cell images (single-exposure resamples, the _coadd products verified from their ASN files; one sky cell at a time, deleted after use); SIMBAD Harvard TAP cone searches; Skydex index match.py'
---

## What was searched

Program 1018 (LMC field, centred near RA 80.5, Dec -69.5) contains 865 exposures, all in F146 (216 on 2026-11-17, "date A"; 648 on 2026-11-29/30, "date B"; one stray exposure outside the field excluded). Because the program is single-filter, there is no Roman colour information: a "blue" selection cannot be made from these data at all. The search therefore uses a single-band magnitude lever instead — an all-sources channel (A) and a bright-only channel (B, F146 <= 20.5), where a young cluster's upper main sequence should concentrate — and any young-cluster reading of a survivor would have to rest on pixel morphology and the known-cluster catalogues, not on a Roman colour. This limitation is part of the result.

The sample is the linked multi-exposure reference catalogues built by the earlier LMC work (18 detectors), read-only. The primary sample is date A only (1,851,040 pooled sources; 1,452,904 after frozen cuts: S/N >= 10, F146 <= 22.5, 0.35 <= sharpness <= 1.10; 273,045 bright). Date-B catalogues (1,418,933 cut sources) are used only as an independent confirmation density at surviving centres. Pooling both dates was tried first and abandoned by dated amendment before any candidate was inspected: in this crowded field the 0.5-arcsec dedup left a detector-dependent duplicate rate, which would corrupt a density statistic. Areas covered only on date B are not searched.

The statistic (frozen in a dated rules file before any density map was computed) counts point sources within R = 15, 30, 60 arcsec of each 2-arcsec grid point and compares with a 1.5R-3R annulus, scaled by covered area (coverage from a dilated occupancy mask; usable positions need >= 85% inner-disk and >= 70% annulus coverage; covered area 0.284 deg2). Thresholds, frozen in advance: channel A significance >= 7 and excess >= 25 sources; channel B >= 6 and >= 12. Peaks are merged across scales/channels within 60 arcsec. This search is distinct from the globular-cluster search around external galaxies and from the deep-field resolved-clump search.

## Real against controls

Raw above-threshold peak counts (real date-A): channel A 13/21/44 and channel B 15/17/18 at R = 15/30/60 arcsec. Block-shuffle controls (positions randomised within 240-arcsec blocks, magnitudes travelling with sources; 4 seeds), which destroy small-scale clustering while preserving the large-scale bar gradient, give A 25-27/30-36/41-45 and B 2-3/5-7/15-19: the all-source channel has no excess over its controls at any scale (its annulus statistic is dominated by the steep field gradient and detector-mosaic structure). Magnitude-shuffle controls (3 seeds, channel B) give 3-6/2-4/2-7, against real B 15/17/18: bright sources do cluster more than the overall point-source distribution at 15-30 arcsec, as expected from the known clusters. Whole-catalogue shifts were dropped as a control by the same dated amendment: they preserve real clusters merely moved, and across the bar gradient they produced more peaks than the real data. A colour-shuffle control is not applicable (single filter).

The merged above-threshold list has 60 groups. The strongest bright-channel peaks are known clusters — NGC 1939 (S = 29.7), NGC 1928 (25.9), NGC 1916 (25.8), NGC 1926 (18.0) — a positive control showing the statistic works where it should. In total 45 of the 60 groups match a SIMBAD cluster (Harvard TAP cone, 0.9 deg, object types Cl*/ClG/ass; control cone returns OGLE-CL LMC 370; 459 clusters) within the frozen 120-arcsec match radius. The Skydex index (match.py, 120 arcsec; rerun 2026-12-12 in the audit, index of 2026-12-12, 639 findings) at the 15 unmatched positions returns 4,615 matches in 8 findings, all individual-star rows (published LMC variable-star and brightening-event tables and similar single-star tables within 120 arcsec, as expected anywhere in this dense field); no Skydex cluster entry matches.

## Pixel verification and the 15 unmatched groups

Every one of the 60 groups was cut out of its L3 F146 sky-cell image (pixel positions from each file's own GWCS via SkyCoord; one sky cell downloaded at a time and deleted after use; these _coadd products are single-exposure resamples, verified from their ASN files, so the stamps are one date-A exposure per cell, while the detection catalogues are the linked multi-exposure catalogues). The 45 SIMBAD-matched groups are known catalogued clusters (nearest SIMBAD cluster, separation and the frozen 120-arcsec flag are listed per group in the tables bundle). For the 15 unmatched groups (14 in the all-source channel, mostly at R = 60 arcsec, and one bright-channel R = 15 group) the audit measured science-pixel radial surface-brightness profiles from the same sky-cell images (15 unmatched plus 5 known-cluster controls; profiles and per-group dispositions are in the tables bundle, scripts 09/10). The known compact controls are strongly concentrated (mean surface brightness at 90-180 arcsec divided by that at 0-15 arcsec: NGC 1939 0.21, NGC 1916 0.22, NGC 1928 and NGC 1926 0.29; the loose known control KMK88 45 at R = 60 arcsec is flat at 1.22). Twelve unmatched groups are likewise flat (ratios 0.81-1.43) and one more (idx 5) is a cell-edge case (ratio 0.67, only 79% of the inner disk on the cell, margin 7.8 arcsec); none of these thirteen shows a concentrated cluster. The remaining two are bright-star concentrations without a cluster-like total-density excess: idx 13 (ratio 0.20; bright-source density inside 7.5 arcsec about 175 per 1000 arcsec2 on date A and 130 on date B against 59-64 in the 90-180 arcsec annulus, but total-source density inside 15 arcsec only about 1.5 times the annulus, versus 2.3-3.6 times for the compact controls) and idx 54, the sole bright-channel unmatched peak (ratio 0.16; date-A bright density 153 against 50 in the annulus, total density inside 15 arcsec about 1.4 times the annulus). Both are classified as bright-star groupings and are not claimed (see the date-B paragraph for why neither passes an independent confirmation).

Independent date-B catalogue densities at the same centres (same annulus method, no mask correction) confirm this for the thirteen flat/edge groups: 11 of the 15 unmatched groups are below the frozen own-channel threshold on date B (6 of them at or below zero significance), and the four that remain formally above the frozen all-source threshold on date B without mask correction (idx 17, 18, 46, 50, all R = 60 arcsec; date-B S = 8.2-30.8) show no concentrated cluster in their pixels (ratios 0.89-1.43, see the audit pixel profiles in the tables bundle), consistent with unmasked footprint/gradient effects in the date-B confirmation statistic, which has no coverage-mask correction. They are not claimed. The bright density of idx 13 is elevated in both date catalogues but it fails the frozen date-B thresholds (all-source R = 60 arcsec S = -9.3; bright-channel R = 15 arcsec S about 4.5 by the same annulus method), so it remains a bright-star grouping. Idx 54 cannot be tested on date B at all: its centre falls in a date-B footprint gap (no date-B catalogue sources within 15 arcsec, and the date-B density at 15-30 arcsec is about a third of the field value), so neither the date-B catalogue nor date-B pixels confirm or refute it; with only a modest total-source excess it is dispositioned as a bright-star grouping and not claimed, and it is the one group the date-B data cannot test.

Latent-image (persistence) applicability: the density detection rests on linked multi-exposure catalogues (216 date-A exposures for the primary sample), not on a single date or visit, so the predecessor-exposure latent test does not apply to these cluster-scale overdensities. The pixel stamps are single-exposure resamples, so a latent in that one exposure could mimic bright pixels in a stamp; it cannot create catalogue peaks of hundreds of linked sources, and no individual faint source is claimed from the stamps.

## Sensitivity, limits, and what is not excluded

Catalogue-level injections (Gaussian clusters, sigma = R/2 truncated at 3R in the injection code (6 sigma, so the truncation is negligible), magnitudes resampled from the field channel distribution, into a block-shuffled catalogue; 20 trials per configuration) recover, in the bright channel at R = 15 arcsec: 80 injected sources 20/20, 40 sources 1/20, 20 and 10 sources 0/20. At R = 30 and 60 arcsec bright recovery is at most 2/20 (80 sources). In the all-source channel recovery is at most 6/20 (R = 60 arcsec, 15 sources; next best 5/20 at R = 15, 120 sources) and 0-3/20 in ten of the twelve configurations, because the LMC field background inside even a 15-arcsec aperture is several hundred sources and a young cluster's excess is a small perturbation on it.

The scoped limit is therefore narrow and is stated as such: within the date-A coverage (0.284 deg2), there is no unmatched compact, bright-rich cluster of the kind the bright R = 15 arcsec channel can see (roughly, of order 80 or more point sources brighter than F146 = 20.5 concentrated within ~15 arcsec above the local field; the two bright-star groupings above have bright excesses of roughly 30-45 sources inside 15 arcsec and only modest total-source excesses, below the known compact controls). Idx 54 additionally cannot be tested on date B (footprint gap at its centre). Poor clusters, loose associations, clusters whose bright stars fall below the channel-B cut, and any cluster in the date-B-only footprint are not excluded by this search. The known-cluster recovery (45 of 60 groups SIMBAD-matched, including the four strongest bright peaks) bounds the catalogue-completeness side of the statement: had a comparably rich unmatched cluster been present in the covered area, the same statistic that finds NGC 1928 and NGC 1916 would have listed it, and the pixel check would have had to reject it individually.

## What was not checked

- VizieR Bica et al. (2008) LMC cluster catalogue directly: the TAP endpoint timed out at connect and the direct file paths returned 404 on 2026-12-12; recorded as not checked by that route. The SIMBAD aggregate actually queried indexes the same literature systems (OGLE-CL, BSDL, H88, BRHT and others; 459 clusters in the field cone).
- Any colour information: program 1018 is F146 only, so no blue-selection or colour-shuffle test exists in these data.
- Date-B-only sky area (several detector footprints shift between dates); the date-B catalogues were used only as a confirmation density.
- Pixel-level injections: recovery is measured at catalogue level only.
- Clusters younger than the catalogue point-source completeness in their own cores (crowded-core blends are flagged extended in 31% of the sample and were retained, but cores denser than the catalogue resolves would be missed).
- Per-source latent-image tests (no single-date source is claimed; see above).
- Date-B confirmation of idx54: its centre has no date-B catalogue sources within 15 arcsec (footprint gap), so no date-B catalogue or pixel test exists for that one bright-concentrated group; it is dispositioned, not claimed, on its modest total-source excess.

## Reproduce

The attached code bundle contains the dated frozen rules (with the dated sample/control amendment), the sample builder, the density/controls/injections analysis, the SIMBAD matching script, the L3 pixel cutout script (single-exposure sky-cell resamples downloaded one cell at a time and deleted; cutout PNGs are not bundled), the date-B confirmation script, the figure and tables scripts, the audit pixel-profile script (09_pixel_profiles.py: science-pixel radial surface-brightness profiles from the same L3 sky-cell products for the 15 unmatched groups and 5 known-cluster controls, cells deleted after use) and the audit classification script (10_classify.py), plus the concatenated output tables (control counts, injections, catalogue matches, date-B confirmation, the per-group disposition of all 60 groups, the pixel profiles and the cell-assignment intermediate candidates_cells.csv, which the pixel scripts read). `run_all.sh` lists the commands in order; each step is single-threaded. The sample builder reads the cached linked reference catalogues under the project `work/lmc/lc` (built from the public bucket by the earlier LMC work); if absent they must be rebuilt from the bucket first.
