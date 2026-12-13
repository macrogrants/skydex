---
id: roman-lmc-smoothed-diffuse-dwarf-search-limits
name: 'Roman program 1018 LMC field: smoothed low-surface-brightness dwarf search and its limits'
short_description: 'Smoothed F146 search for diffuse dwarfs in the Roman LMC field (1018): 0 candidate(s) pass all frozen cuts'
claim: 'A smoothed-pixel search for diffuse low-surface-brightness dwarfs in the Roman program 1018 LMC field (F146 only; 167 sky cells in sector 082m68; 0.192 sq deg usable after masking, of 0.973 sq deg gross) finds 11801 deduped peaks at S/N>=6 in the real maps against 15 on inverted maps and 11804 on 180-degree-rotated maps. Of these, 853 are classified diffuse-dwarf-like on the binned tiles (A artefact 9108, H halo wing 577, G core 2, U unclear 1261); every one of the 853 diffuse finalists was then checked at native resolution and against catalogues, and none passes all frozen cuts, so no diffuse dwarf candidate is claimed. Injections of exponential dwarfs into the tiles are recovered only 13 of 133 times at S/N>=5: the search is confusion-limited by the crowded LMC stellar background, and the limits below are correspondingly weak. Single filter F146 only: no colour separates a dwarf from cluster glow or nebulosity, and no distance or LMC membership beyond position is claimed.'
claim_type: null-result
status: candidate
kind: lmc-smoothed-diffuse-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-lmc-smoothed-diffuse-dwarf-search-limits/example_strongest_tier2profile.webp
    label: 'Strongest survivor passing the native-resolution profile test (082m68x58y36__x182_y183)'
  crosshair: false
  fov_arcsec: 120
  survey: auto
  blink_surveys: []
  scale_label: native-resolution stamps binned to about 0.44 arcsec; cross at the survivor peak
  figure: findings/assets/roman-lmc-smoothed-diffuse-dwarf-search-limits/counts_real_vs_control.webp
  figure_caption: 'Deduped peak counts at frozen thresholds in the real maps against the inverted-map (primary null) and 180-degree-rotated controls, pooled over the 167 included tiles'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018
summary_rows:
- label: Searched
  value: '167 sky cells (sector 082m68), F146 only; 0.192 sq deg usable of 0.973 sq deg gross'
  dim: 'one retained 1.099-arcsec-binned L3 coadd per cell from the program 1018 shell search; usable area after SNR-valid and catalogue masking (mean catalogue-masked fraction of SNR-valid bins 0.55)'
- label: Survivors at S/N>=6 (deduped)
  value: 'real 11801; inverted 15; rot180 11804'
  dim: 'Tier-1 classes: A 9108, H 577, G 2, D 853, U 1261'
- label: Diffuse finalists through all checks
  value: '22 Tier-2 pass of 853 Tier-1 diffuse; 0 candidate(s)'
  dim: 'native profile pass 131; second-exposure pass 79; SIMBAD control pass true'
- label: Injection recovery (S/N>=5, exponential dwarfs)
  value: '13 of 133 injected (Re 2-16 arcsec, mu_e 24-28)'
  dim: 'grid (recovered/tested): Re2 mu_e=24 2/8; Re2 mu_e=25 0/6; Re2 mu_e=26 0/6; Re2 mu_e=27 0/7; Re2 mu_e=28 0/6; Re4 mu_e=24 0/6; Re4 mu_e=25 0/7; Re4 mu_e=26 1/5; Re4 mu_e=27 0/6; Re4 mu_e=28 0/7; Re8 mu_e=24 3/8; Re8 mu_e=25 2/7; Re8 mu_e=26 1/6; Re8 mu_e=27 0/6; Re8 mu_e=28 0/6; Re16 mu_e=24 0/6; Re16 mu_e=25 2/8; Re16 mu_e=26 1/9; Re16 mu_e=27 1/6; Re16 mu_e=28 0/7'
- label: Known-cluster positive control
  value: '96 of 139 SIMBAD clusters in the footprint have a survivor within 60 arcsec'
  dim: 'known clusters and nebulae are flagged per finalist by 60-arcsec SIMBAD cones (control on N132D passed: true)'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1018 (LMC crowded-field time series, F146 only); data processed and served by the Roman Science Operations Center at STScI (MAST). Catalogue sources: program 1018 L4-derived sample (read-only reuse). Known-object positions: SIMBAD (Harvard mirror TAP, checked 2026-12-13).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1018
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: '0 diffuse candidate(s); confusion-limited in the crowded LMC field (injection recovery 13/133)'
  plot:
    mode: line
    x_label: Deduped S/N threshold
    y_label: Peak count (all tiles)
    y_ref: 0.5
    series:
    - label: "Real maps"
      color: "#257de0"
      points:
      - [4, 16365, 0.0]
      - [5, 13864, 0.0]
      - [6, 11801, 0.0]
      - [7, 10149, 0.0]
      - [8, 8824, 0.0]
      - [10, 6730, 0.0]
    - label: "Inverted maps"
      color: "#e03a31"
      points:
      - [4, 17, 0.0]
      - [5, 17, 0.0]
      - [6, 15, 0.0]
      - [7, 15, 0.0]
      - [8, 15, 0.0]
      - [10, 12, 0.0]
    - label: "Rotated-180 maps"
      color: "#2aa56b"
      points:
      - [4, 16369, 0.0]
      - [5, 13866, 0.0]
      - [6, 11804, 0.0]
      - [7, 10150, 0.0]
      - [8, 8824, 0.0]
      - [10, 6731, 0.0]
reproduce:
  command: 'See attach/ scripts and run_all.sh in the attached code bundle; they rebuild every table in the bundle from the retained program 1018 binned tiles and the public bucket L3 coadds (Tier-2 cells only, deleted after use).'
  data_inputs: 'Retained muse_snr 1.099-arcsec-binned F146 tiles for program 1018 (read-only); program 1018 L4-derived source sample (read-only); public bucket L3 F146 coadds for Tier-2 finalist cells; SIMBAD Harvard TAP cones; Skydex index cones'
---

## What was searched

Program 1018 is the Roman crowded-field time series toward the LMC; in this release its L3 sky-cell coadds exist in F146 only, so this search has ONE filter and no colour at all. The footprint is the 167 retained binned tiles in sky sector 082m68 (RA 79.33-81.26 deg, Dec -70.03 to -69.14 deg), one L3 F146 coadd per cell binned to 1.099 arcsec (visits v01003001001109, v02001001001214, v02001001002106), reused read-only from the earlier program 1018 shell search. The other 95 tiles of that search belong to a single stray 19-second exposure at RA about 138 deg (visit v01004001001001, sectors 135m68/135m72/142m68), which is not the LMC field and is excluded here. Gross area is 0.973 sq deg; after the retained bright-pixel mask and the catalogue mask below, 0.192 sq deg is usable. "In the LMC field" is positional only: no distance and no membership claim is made for any survivor, and with F146 alone a diffuse dwarf cannot be colour-separated from a star cluster's glow or a nebula.

Masking follows the PFAC smoothed-dwarf precedent (icl A4 grown radii) truncated for this crowded field: applied at full A4 radii, the roughly 204,000 catalogue sources brighter than mag 20 in the field would cover more than eight times the field area. The frozen adaptation masks bins within 0.25xA4 radius (capped at 3.3 arcsec) plus one bin around sources with F146 mag<20 (effective radii 4.4/4.1/3.1/2.35 arcsec for mag<17/<18/<19/<20), on top of the retained bright-pixel mask; the mean catalogue-masked fraction of still-valid bins is 0.55. Sources fainter than mag 20 are left in the measured background. Detection is the smoothpfsc statistic adapted to 1.099 arcsec bins: per-tile block-median background (4.4 arcsec blocks, 66 arcsec median filter), normalised Gaussian smoothing at sigma 1.5, 3 and 6 arcsec, S/N against the per-tile MAD sigma (medians 120, 104 and 78 nJy/arcsec2), peaks deduped within 10 arcsec. Rules were frozen on 2026-12-13 before any survivor list existed; the only later amendment (same date, after the real/control counts were printed but before any Tier-2 or catalogue result) documented a parts-aggregation bug fix, the per-cell grouping of Tier-2 fetches, and the second-exposure excess definition. No threshold changed.

## Real against controls

At deduped S/N>=6 the real maps give 11801 survivors, the inverted maps 15, and the 180-degree-rotated maps 11804 (rotation preserves the same structures, as expected; inversion is the primary null). The large real excess is the crowded LMC sky itself: unresolved faint stars, clusters and nebulae are positive everywhere, so a MAD-based S/N>=6 in this field selects ordinary glow far more often than in the sparse PFAC fields. That is why every survivor was classified (below) and why the inverted count is not by itself a dwarf detection rate. Counts at every threshold and kernel are in the attached tables.

## Pixel classification of every survivor

All 11801 deduped S/N>=6 survivors were classified on the binned tiles with pre-set operational classes (A artefact/edge/coverage, H halo wing toward a bright catalogue source, G compact core on a catalogue source, D diffuse: candidate-level S/N cuts in at least two kernels, declining ring profile, connected S/N>=3 radius at least 2 arcsec, and none of A/H/G; otherwise U). The tally is A 9108, H 577, G 2, D 853, U 1261. Every Tier-1 D finalist (853 objects in 82 cells) was then re-measured on the native-resolution L3 coadd of its cell (fetched once per cell, deleted after use; 60 arcsec stamps attached in the working tables): 131 pass the native profile tests (declining 1-3 arcsec to 6-12 arcsec rings, no compact-core or bright-star-wing signature) and 79 are visible at at least 2.5 sigma in an independent second-visit coadd of the same cell (22 pass both; objects with no second token cannot be candidates under the frozen rules). Latent-image note: the classic persistence test targets pixel-scale fakes from a saturated star in the preceding exposure on the same detector pixel; a diffuse profile of effective radius at least 2 arcsec cannot be produced by individual-pixel latents, and the second-exposure visibility requirement above is the artefact exclusion applied to every finalist here — no object in this entry rests on a single exposure alone.

## Catalogue checks and candidates

SIMBAD was queried through the Harvard TAP mirror with the must-return control cone on the remnant N132D run first (passed: true; checked 2026-12-13, generic client, read-only). Per finalist, a 60 arcsec cone returns cluster/nebula/remnant types; any such match flags the object as known. Skydex index cones (existing index via match.py, 60 arcsec) and dedupe against the two LMC point-source density searches (60 finalists from the young-cluster search, 57 from the old-cluster search; read-only tables) were computed per finalist. Positive control: of the SIMBAD clusters from the earlier LMC cluster cone list that fall in this footprint, 96 of 139 have a search survivor within 60 arcsec, recovered here as (mostly) classified glow that the catalogue flags above.

No object passes all frozen cuts (Tier-1 diffuse, Tier-2 native profile plus second exposure, no SIMBAD cluster/nebula within 60 arcsec, no Skydex match within 10 arcsec, and no duplicate within 60 arcsec of either LMC point-source density search), so no diffuse dwarf candidate is claimed. The per-finalist verdicts and reasons are in the attached tables.

## Sensitivity (injections)

Circular exponential dwarfs (n=1, Re 2/4/8/16 arcsec, mu_e 24-28 mag/arcsec2 at Re) were injected one at a time into the residual maps of every 13th tile (133 usable injections of 260 attempted; the rest had no usable interior position). Recovery at S/N>=5 is 13 of 133 (grid: Re2 mu_e=24 2/8; Re2 mu_e=25 0/6; Re2 mu_e=26 0/6; Re2 mu_e=27 0/7; Re2 mu_e=28 0/6; Re4 mu_e=24 0/6; Re4 mu_e=25 0/7; Re4 mu_e=26 1/5; Re4 mu_e=27 0/6; Re4 mu_e=28 0/7; Re8 mu_e=24 3/8; Re8 mu_e=25 2/7; Re8 mu_e=26 1/6; Re8 mu_e=27 0/6; Re8 mu_e=28 0/6; Re16 mu_e=24 0/6; Re16 mu_e=25 2/8; Re16 mu_e=26 1/9; Re16 mu_e=27 1/6; Re16 mu_e=28 0/7). The limit is stellar confusion, not photon noise: the MAD sigma of the smoothed residual in these tiles is of order 100 nJy/arcsec2 even at sigma=6 arcsec, so only the brightest, largest injected dwarfs stand out, and mostly not at all. This search therefore constrains only unusually bright diffuse objects over the 0.192 sq deg usable area; it does not constrain normal dwarf galaxies in the LMC field. Deeper statements would need multi-visit stacking (available in principle: each cell has many visit tokens, but each chosen coadd here is a single exposure resampled to the sky cell) or a fainter-source mask built from a deeper catalogue than the mag<=22.5 sample available here.

## What was not checked

- Colour or a second filter: program 1018 L3 is F146 only in this release.
- Sources fainter than the mag<=22.5 read-only catalogue sample in the catalogue mask and nearest-source tests, and any cell area outside the retained tiles or in the excluded non-LMC sector.
- Catalogue coverage gaps: the epoch-0 detector sample does not cover the full sky-cell footprint (24 of 167 tile centres lie outside even its bounding box). Positions with no sample source within 30 arcsec (2,049 of 11,801 survivors; 611 of 853 diffuse finalists) have void catalogue-mask and wing/core tests there; under a dated amendment such coverage-absent positions cannot be candidates, and the usable-area figure must be read with that caveat (in the gaps the catalogue mask is absent, so the quoted usable area is an upper bound on the catalogue-tested area).
- Native-pixel injections (injections are at binned-tile level, masking and background not rerun on injected light); elliptical dwarfs (circular grid only); Re above 16 arcsec profiles directly (the 6 arcsec kernel still responds to them as extended glow).
- VizieR-hosted LMC cluster/nebula lists beyond what SIMBAD aggregates (SIMBAD is the catalogue of record here; its control passed).
- Distances, luminosities and LMC membership for every survivor (positional field membership only, by design).

## Reproduce

The attached code bundle contains the frozen dated rules (with the dated amendment), the inventory of the reused tiles, the detection with both controls, the injection grid, the Tier-2 native verification (coadds fetched one cell at a time from the public bucket and deleted), the catalogue checks (Skydex match.py, SIMBAD cones with control, point-source-search dedupe), this summary/entry generator and `run_all.sh`, plus the output tables (per-tile statistics and counts, all 11801 survivors with Tier-1 classes, injections, per-finalist Tier-2 and catalogue verdicts, positive controls). L3 coadd images are not bundled.
