---
id: roman-commissioning-lmc-shell-search-limits
name: 'Roman commissioning program 1018 fields: large shell (supernova-remnant candidate) search and its limits'
short_description: 'LMC shell search in Roman program 1018: no new remnant shell survives pixel checks; limits stated'
claim: 'A ring matched-filter search for large low-surface-brightness shells (radii 12, 18, 27, 40 and 60 arcsec) in the Roman program 1018 F146 sky-cell coadds (262 cells, 0.896 sq deg of valid binned coverage; centre-searched area 0.614 sq deg at 12 arcsec falling to 0.019 sq deg at 60 arcsec) finds 204 peaks at the frozen threshold (z >= 10 and ring excess >= 0.020 nJy/pixel), against 29 on inverted maps and 63 on block-shuffled maps; the 180-degree rotation control returns exactly 204. Every one of the 142 deduplicated peaks fails the pre-set pixel tests for a limb-brightened shell (only 3 reach a 3-sigma ring-over-exterior excess, and none jointly passes completeness, interior and masked-survival tests), so no new supernova-remnant shell is claimed. Synthetic rings injected into the binned maps are recovered 0 of 2520 times at peak surface brightnesses of 0.02-0.10 nJy/pixel: in these crowded fields the frozen threshold corresponds to a median ring excess of about 1.39 nJy/pixel at 18 arcsec (0.93 at 27 arcsec), so the search constrains only bright rings, not faint shells. Of 23 SIMBAD supernova remnants in an expanded footprint box, only 2 fall in valid tile coverage and 1 in the 27-arcsec centre-searched area; neither is recovered.'
claim_type: null-result
status: candidate
kind: lmc-shell-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-lmc-shell-search-limits/bright_filled_complex.webp
    label: 'Strongest frozen peak (cell 135m68x34y31, 12 arcsec ring, z=60): a filled bright glow whose ring is below its interior (ring-minus-interior significance -2.3), so it fails the shell tests; binned L3 coadd cutout, ring and centre marked'
  - src: findings/assets/roman-commissioning-lmc-shell-search-limits/cluster_cell_peak.webp
    label: '18 arcsec peak in cell 082m68x64y34: cluster glow with a SIMBAD cluster clump 33-49 arcsec away; ring-minus-interior significance -1.4'
  - src: findings/assets/roman-commissioning-lmc-shell-search-limits/hii_cluster_peak.webp
    label: '12 arcsec peak in cell 082m68x27y40 matching DEM L147 (HII region) and NGC 1938/1939 clusters within 4-35 arcsec in SIMBAD; white crosses are masked bright stars'
  crosshair: false
  fov_arcsec: 240
  survey: auto
  blink_surveys: []
  scale_label: cutouts are 1.10 arcsec bins from the L3 coadds; ring radii as labelled
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018
summary_rows:
- label: Searched
  value: 262 sky cells, F146 only; 0.896 sq deg valid binned coverage
  dim: centre-searched area 0.614 (12as), 0.503 (18as), 0.346 (27as), 0.172 (40as), 0.019 (60as) sq deg; one coadd per cell (126 single-exposure, 92 two-member, 37 three-member, 7 four-member associations)
- label: Candidates at the frozen threshold
  value: 'real 204 (12as: 182, 18as: 18, 27as: 4, 40as: 0, 60as: 0)'
  dim: 'inverted 29, block-shuffled 63, rotated-180 204, rolled 176'
- label: Pixel verification
  value: '142 deduplicated peaks checked; 0 pass the shell tests'
  dim: 'completeness >=9/12 for 61; ring-over-exterior >=3 sigma for 3; ring-over-interior >=3 sigma for 2; mask-survival 127'
- label: Injection recovery
  value: '0 of 2520 injected rings (peak 0.02-0.10 nJy/pixel, R=18/40as)'
  dim: 'median z=10 threshold corresponds to ring excess 1.39 nJy/pixel at 18as and 0.93 at 27as in these crowded tiles'
- label: Known-remnant positive control
  value: '2 of 23 SIMBAD SNRs in the expanded box fall in valid tiles; 1 in the 27as centre area; 0 recovered'
  dim: NGC 1918 is the one in the centre-searched area (nearest real peak 764 arcsec away)
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1018 (LMC crowded-field time series, F146); data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard mirror TAP, checked 2026-12-12).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1018
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No new shell survives; sensitivity is bright rings only (median ring excess ~1.4 nJy/pixel at 18 arcsec)
  plot:
    mode: line
    x_label: Ring radius (arcsec)
    y_label: Peaks at the frozen threshold
    y_ref: 0.5
    series:
    - label: "Real maps"
      color: "#257de0"
      points:
      - [12, 182, 0.0]
      - [18, 18, 0.0]
      - [27, 4, 0.0]
      - [40, 0, 0.0]
      - [60, 0, 0.0]
    - label: "Inverted maps"
      color: "#e03a31"
      points:
      - [12, 20, 0.0]
      - [18, 7, 0.0]
      - [27, 2, 0.0]
      - [40, 0, 0.0]
      - [60, 0, 0.0]
    - label: "Block-shuffled maps"
      color: "#2aa56b"
      points:
      - [12, 59, 0.0]
      - [18, 3, 0.0]
      - [27, 1, 0.0]
      - [40, 0, 0.0]
      - [60, 0, 0.0]
reproduce:
  command: 'See attach/ scripts and run_all.sh in the attached code bundle; they rebuild every table in the bundle from the public bucket L3 coadds.'
  data_inputs: 'Public Roman bucket program 1018 L3 F146 sky-cell coadds (anonymous read-only, one per sky cell, deleted after binning); SIMBAD Harvard TAP cones; Skydex index cones'
---

## What was searched

Program 1018 (crowded-field time series toward the LMC) has L3 sky-cell coadds in F146 only in this release: 85,775 coadd files in 856 visit-group tokens covering 262 sky cells. Each association contains 1-4 member exposures (126 of the chosen cells are single-exposure). One coadd per sky cell was used (the median visit-group token containing that cell, named in the attached inventory), masked for bright pixels (>50 nJy/pixel, dilated), binned 20x20 native pixels to 1.10 arcsec bins, median-subtracted and winsorized. The frozen primary method (rules dated 2026-12-12, before any survivor list existed) is a ring/annulus matched filter: ring width max(3, 0.30R) arcsec at R = 12, 18, 27, 40, 60 arcsec, background annulus 1.35R-1.85R, requiring >=85% valid pixels in both annuli and centres at least 1.95R from cell edges. A peak needs z >= 10 (robust MAD sigma of the filtered map) and ring excess >= 0.020 nJy/pixel. Valid binned coverage totals 0.896 sq deg, but the centre-searched area shrinks with radius (0.614 sq deg at 12 arcsec to 0.019 sq deg at 60 arcsec): large shells centred near cell edges or in the inter-cell gaps are outside the searched area, which is the main geometric limitation.

## Real against controls

At the frozen threshold the real maps give 204 peaks (182 at 12 arcsec, 18 at 18, 4 at 27, none at 40 or 60). Inverted maps give 29 and block-shuffled maps (27.5-arcsec blocks permuted within each cell) give 63, so there is a real excess of ring-like structures over those nulls - as expected in the LMC, where bright HII complexes and star clusters produce ring-like contrasts. The 180-degree rotation control returns exactly 204 (implementation sanity: rotation preserves structures) and a rolled-by-(120,170)-bin control returns 176. The excess over the inverted/block-shuffled nulls is therefore not by itself evidence of supernova remnants; every peak was pixel-verified individually (below).

## Pixel verification of every deduplicated peak

The 204 peaks deduplicate to 142 positions. Each was tested on the retained binned tile from its search coadd against the pre-set shell criteria: ring mean above both interior (<0.7R) and exterior (1.35-1.85R) means at >=3 sigma (sector scatter), azimuthal completeness >=9/12 sectors, radial-profile peak within a factor 1.5 of the filter radius, and survival (>=70% amplitude) after dilating the bright-star mask by a further 5.5 arcsec. No candidate passes jointly (0 passes): 61 reach completeness >=9/12, only 3 reach ring-over-exterior >=3 sigma and only 2 ring-over-interior >=3 sigma; the three ring-over-exterior passers are filled bright glows whose rings lie below their interiors and which collapse under the extra mask dilation. The attached cutouts show the three failure classes: a filled bright complex (the strongest peak in the search, z=60, ring-minus-interior significance -2.3), cluster glow (SIMBAD cluster clump 33-49 arcsec away), and an HII/cluster peak matching DEM L147 and NGC 1938/1939 within 4-35 arcsec. Classification of all 142: artefact or known-nebula glow in every case; zero new shell candidates reach the cross-exposure confirmation stage, so no second-exposure download was triggered and no single-exposure claim is made (the latent-image test is therefore not applicable to any claim here; had a candidate passed, the pre-set rule required it to also appear in an independent second-exposure coadd of the same cell).

## Catalogue checks

SIMBAD (Harvard TAP mirror; control cone on the LMC remnant MCSNR J0525-6938 returns that object, so the query path is confirmed; checked 2026-12-12): cones of radius max(R, 60 arcsec) around all 204 real peaks return nebula/cluster matches only for the DEM L147 / NGC 1938-1939 group and one cluster clump in cell 082m68x64y34 (23 match rows in total); no peak matches a known supernova remnant or planetary nebula. Skydex index cones (index commit aa97817, 2026-12-12) at 60 arcsec match 17 of 204 peaks, all to point-source variable-star findings in the dense LMC fields; no shell or remnant finding exists in the index for program 1018. VizieR was not checked: the CDS VizieR/TAP services did not answer on 2026-12-12 (catalogue page unavailable, TAP host no response), so the LMC remnant catalogue available through SIMBAD (MCSNR entries) is the catalogue of record here and that gap is stated plainly. Positive control: of 23 SIMBAD supernova remnants in an expanded footprint box, only 2 fall inside valid tile coverage (1 inside the 27-arcsec centre-searched area: NGC 1918, whose nearest real peak is 764 arcsec away); the sparse sky-cell tiling means most known LMC remnants lie between cells, so the positive-control recovery rate is 0 of 1 in-area and the search cannot be validated on known remnants in this footprint.

## Sensitivity (injections)

Synthetic Gaussian-annulus rings (radial sigma 0.15R, peak amplitudes 0.02, 0.05 and 0.10 nJy/pixel) injected into retained binned maps (every 13th tile; R=18 and 40 arcsec; 420 trials per configuration, 2520 total) are recovered 0 times at the frozen threshold. The reason is stellar confusion, not photon noise: the robust sigma of the ring-filtered maps has median 0.139 nJy/pixel at 18 arcsec and 0.093 at 27 arcsec across tiles, so z >= 10 needs a ring excess of roughly 1.39 nJy/pixel (0.39 at the 10th-percentile tile) - about 460 nJy/arcsec^2, or a 24.9 mag/arcsec^2 excess over the local background at the median tile. A diagnostic injection at peak 1.0 nJy/pixel is recovered in a sparse tile (z=11.5) but not in a dense LMC-core tile (z=4.0), confirming that the limit is confusion-driven. The scoped conclusion is therefore narrow: this search excludes bright rings (the kind detected, all of which fail the shell tests as filled nebula/cluster glow) over the stated centre-searched areas; it does not constrain faint supernova-remnant shells at surface brightnesses of 0.02-0.10 nJy/pixel, which are below the confusion floor of single-exposure F146 tiles in these fields. Stacking the many available visit tokens per cell, or searching in a line-emission-sensitive band, would be a different method.

## What was not checked

- VizieR catalogues (services unreachable on 2026-12-12; see Catalogue checks).
- Shells centred outside the per-radius centre-searched areas (cell edges and inter-cell gaps), and radii above 60 arcsec.
- F087 or any second filter: program 1018 L3 exists in F146 only in this release.
- Multi-visit stacks per sky cell (each chosen coadd has 1-4 member exposures); injections are into binned maps, not native pixels.
- Second-exposure confirmation downloads: pre-set to run only for candidates passing the retained-tile shell tests; none did.

## Reproduce

The attached code bundle contains the inventory, tile builder (one coadd at a time, deleted after binning), the frozen ring search with all five control variants, the injection script, the SIMBAD/Skydex checks, the pixel verification, the sensitivity/positive-control script and this entry generator, plus the dated rules file and the output tables (candidate lists per variant, verification of all 142 deduplicated peaks, injections, per-tile filter sigma, positive-control table). `run_all.sh` lists the commands in order. L3 coadd images are not bundled; the scripts download only the chosen coadd per cell from the public bucket.
