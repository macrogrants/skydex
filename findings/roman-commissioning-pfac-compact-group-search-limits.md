---
id: roman-commissioning-pfac-compact-group-search-limits
name: 'Roman PFAC (program 1084): Hickson-style compact galaxy group (N>=4) search and its limits'
short_description: 'PFAC compact-group census (N>=4, photo-z): no excess over randomised-z controls; limits only'
claim: 'A statistical census of Hickson-style compact galaxy groups (at least four members) in the PFAC field (program 1084) using the wave-3 colour photo-z values finds no excess of photo-z-consistent compact groups over randomised-redshift controls. In the validated bright tier (F158<=21, z_phot 0.06-0.49, non-outlier colours; 2431 raw sources, 2267 after collapsing <0.5 arcsec duplicates) the frozen primary definition (a connected component of primary-pair edges with 4-9 members, diameter <=40 arcsec, minimum pairwise separation >=1.5 arcsec, magnitude range <=3 mag, and surface density at least 20 times the tier field density) gives 10 groups against 11.0+/-0.2 expected when photo-z values are permuted among the same positions (200 permutations): an excess of -1.0 groups. The randomised-z control preserves spatial clustering exactly, so chance groups assembled from clustered pairs are the background it measures. All 10 primary groups were pixel-checked (the frozen cap was 40): 8 show at least four distinct galaxies at the catalogue positions, 2 are ambiguous on a frozen 3-pixel offset criterion, and none is claimed here as a physical group, because distinct projected groups with similar photo-z occur at the randomised-z rate and no spectroscopic confirmation exists. A secondary angular-only census in COSMOS and the Euclid Deep Field South (no photo-z, catalogue-only) likewise shows no excess over magnitude-shuffled controls.'
claim_type: null-result
status: candidate
kind: galaxy-compact-group-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutouts:
  - src: findings/assets/roman-commissioning-pfac-compact-group-search-limits/montage10.webp
    label: 'L3 F158 (left) and F106 (right) stamps for all pixel-checked PFAC primary compact groups ranked by diameter (red crosses = catalogue positions, sid labels); panel-truncated and cross-cell members are quant-checked in their own cell and in zooms'
  - src: findings/assets/roman-commissioning-pfac-compact-group-search-limits/zoom_edge.webp
    label: 'Own-cell 71px zoom stamps for panel-truncated, edge and cross-cell members (red cross = catalogue position): centred galaxies confirm the truncated members except the two offset-fail members in the AMBIGUOUS groups'
  crosshair: false
  fov_arcsec: 30
  scale_label: 'Montage panels are per-group F158/F106 stamps of varying half-width (see attached verdicts)'
  figure: findings/assets/roman-commissioning-pfac-compact-group-search-limits/fig_real_vs_controls.webp
  figure_caption: 'Real compact-group counts (first bar in each set) versus control means: PFAC randomised-z (200 permutations, same positions) matches the real count; displaced controls sit lower because they also destroy ordinary clustering. Secondary angular-only counts match magnitude-shuffled controls.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1084
- Roman WFI programs 1049 and 1062 (secondary angular-only census)
- DESI DR1 (via wave-3 photo-z training)
summary_rows:
- label: Photo-z input (wave-3, reused read-only)
  value: '54,088 extended sources; held-out NMAD 0.086, slope 0.24 (z 0.06-0.49)'
  dim: 'kNN colour estimator trained/tested on DESI in PFAC; valid only inside the training range and, for group matching, only in the bright tiers below'
- label: Primary group sample P21 (deduplicated)
  value: '2431 raw -> 2267 deduplicated sources'
  dim: 'z_phot [0.06,0.49], m_F158<=21, ncol>=3, not a colour outlier; <0.5 arcsec duplicates collapsed; secondary tier m<=22: 7722 raw -> 7223 deduplicated'
- label: Primary groups, real vs randomised-z
  value: '10 real vs 11.0 +/- 0.2 randomised (excess -1.0)'
  dim: '4-9 members, diameter <=40 arcsec, magnitude range <=3 mag, surface density >=20x field; displaced control 1.3 +/- 1.0 also destroys clustering; isolated 3 real vs 4.0 randomised'
- label: Photo-z scatter sensitivity
  value: 'perturbed primary count 9.7 +/- 1.2 (sigma=0.086)'
  dim: 'adding Gaussian scatter of the held-out NMAD to each z_phot; approximate 95% upper bound on excess over randomised-z ~5 groups'
- label: Pixel-checked groups (all of them, cap 40)
  value: '10 groups: 8 PASS-GROUP, 0 FAIL-ARTEFACT, 0 FAIL-SPLIT, 2 AMBIGUOUS'
  dim: 'PASS means distinct projected galaxies at the crosses, not a common redshift; the randomised-z result shows such groups arise at the chance rate'
- label: Secondary angular-only census (catalogue-only)
  value: 'COSMOS 13 vs magnitude-shuffle 12.1; EDFS 11 vs 10.9'
  dim: 'sample2 catalogues, m_F158<=21, no photo-z and no extendedness (stars retained), no pixel verification; displaced controls 6.0 and 4.4'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1084 (PFAC deep field), 1049 (COSMOS) and 1062 (Euclid Deep Field South demo field); data processed by the Roman Science Operations Center at STScI (MAST). DESI DR1 (NOIRLab Data Lab) supplied the wave-3 training redshifts.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1084 (wave-3 photo-z table reused read-only), 1049 and 1062 (PR 700 sample2 catalogues reused read-only)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No photo-z-consistent compact-group excess over randomised-z controls in PFAC (10 vs 11.0 expected)
  plot:
    mode: scatter
    x_label: Diameter bin lower edge (arcsec)
    y_label: Primary groups (P21, all grid cells summed)
    series: [{"label":"real","points":[[0,1],[20,9]]},{"label":"randomised-z mean","points":[[0,1.0],[20,10.0]]}]
reproduce:
  command: 'See attach/ scripts and run_all.sh in the attached code bundle; step 01 verifies the wave-3 photo-z table and the secondary catalogues read-only and the remaining steps rebuild every table in the bundle.'
  files:
  - path: findings/code/roman-commissioning-pfac-compact-group-search-limits/01_verify.py
    label: attached file 01_verify.py
  - path: findings/code/roman-commissioning-pfac-compact-group-search-limits/02_groups.py
    label: attached file 02_groups.py
  - path: findings/code/roman-commissioning-pfac-compact-group-search-limits/02b_secondary.py
    label: attached file 02b_secondary.py
  - path: findings/code/roman-commissioning-pfac-compact-group-search-limits/03_pixel.py
    label: attached file 03_pixel.py
  - path: findings/code/roman-commissioning-pfac-compact-group-search-limits/03b_zoom.py
    label: attached file 03b_zoom.py
  - path: findings/code/roman-commissioning-pfac-compact-group-search-limits/03c_verdicts.py
    label: attached file 03c_verdicts.py
  - path: findings/code/roman-commissioning-pfac-compact-group-search-limits/04_summary.py
    label: attached file 04_summary.py
  - path: findings/code/roman-commissioning-pfac-compact-group-search-limits/05_checks.py
    label: attached file 05_checks.py
  - path: findings/code/roman-commissioning-pfac-compact-group-search-limits/06_draft.py
    label: attached file 06_draft.py
  - path: findings/code/roman-commissioning-pfac-compact-group-search-limits/07_figs.py
    label: attached file 07_figs.py
  - path: findings/code/roman-commissioning-pfac-compact-group-search-limits/30_stage.py
    label: attached file 30_stage.py
  - path: findings/code/roman-commissioning-pfac-compact-group-search-limits/RULES.md
    label: attached file RULES.md
  - path: findings/code/roman-commissioning-pfac-compact-group-search-limits/grid_real_P21.csv
    label: attached file grid_real_P21.csv
  - path: findings/code/roman-commissioning-pfac-compact-group-search-limits/grid_real_P22.csv
    label: attached file grid_real_P22.csv
  - path: findings/code/roman-commissioning-pfac-compact-group-search-limits/grid_vs_C1.csv
    label: attached file grid_vs_C1.csv
  - path: findings/code/roman-commissioning-pfac-compact-group-search-limits/group_summary.json
    label: attached file group_summary.json
  - path: findings/code/roman-commissioning-pfac-compact-group-search-limits/minor_tables.txt
    label: attached file minor_tables.txt
  - path: findings/code/roman-commissioning-pfac-compact-group-search-limits/photlib.py
    label: attached file photlib.py
  - path: findings/code/roman-commissioning-pfac-compact-group-search-limits/pixel_verdicts_checked.csv
    label: attached file pixel_verdicts_checked.csv
  - path: findings/code/roman-commissioning-pfac-compact-group-search-limits/run_all.sh
    label: attached file run_all.sh
  - path: findings/code/roman-commissioning-pfac-compact-group-search-limits/secondary_summary.json
    label: attached file secondary_summary.json
  - path: findings/code/roman-commissioning-pfac-compact-group-search-limits/simbad_log.txt
    label: attached file simbad_log.txt
  - path: findings/code/roman-commissioning-pfac-compact-group-search-limits/summary.txt
    label: attached file summary.txt
  - path: findings/code/roman-commissioning-pfac-compact-group-search-limits/system_verdicts_checked.csv
    label: attached file system_verdicts_checked.csv
  - path: findings/code/roman-commissioning-pfac-compact-group-search-limits/verify.csv
    label: attached file verify.csv
---

## What was searched

This is a compact-group census: it asks whether at least four galaxies that form a compact system on the sky (diameter at most 40 arcsec) also have agreeing wave-3 photometric redshifts, a magnitude range within 3 mag, and a surface density at least 20 times the tier field density, more often than chance. It is the N>=4 extension of the PR 819 pair census and the PR 854 triplet census (exactly 3 galaxies), and it is distinct from the wave-1 cluster search PR 700 (red-sequence overdensities in a 90 arcsec aperture with at least 15 slice sources, no photo-z pair edges and no diameter requirement). Components with 10 or more members, or diameter above 40 arcsec, are reported as excluded-large systems and are not counted as compact groups here. The input is the wave-3 photo-z table for PFAC (54,088 extended sources), reused read-only after verification (attached verify.csv). The wave-3 estimator is a kNN in colour space trained on DESI galaxies and tested on held-out DESI galaxies at z=0.06-0.49: bias +0.033, NMAD 0.086, correlation 0.50, slope 0.24, permuted-redshift control NMAD 0.094, a weak prior valid only inside the training range.

## Sample and group definition (frozen before counting)

Frozen rules were written on 2026-12-13 before any group was counted (attached RULES.md). Because the kNN estimator can only emit z_phot inside its training range (full table 0.067-0.463), group counting uses tier P21: z_phot in [0.06,0.49], F158<=21, at least 3 colours, not a colour outlier, 2431 raw sources, collapsed to 2267 after removing <0.5 arcsec duplicate detections (following PR 854). A primary compact group is a connected component of the PR 819 primary-pair graph (every edge 1.5-20 arcsec, projected separation <=100 kpc at the pair mean photo-z, |dz| <= 2x0.086x(1+z)) with 4-9 members, diameter (maximum pairwise separation) <=40 arcsec, minimum pairwise separation >=1.5 arcsec, magnitude range <=3.0 mag (the Hickson within-3-mag rule), and member surface density N/(pi R_G^2) at least 20 times the tier field density, where R_G is the maximum centroid-to-member distance and the mean surface brightness mu_G is reported per group (the classic Hickson mu_G<=26 criterion is a low-redshift photographic criterion and is not used as a gate at z~0.25, where these groups have mu_G 25.2-26.7 by construction; see attached verdicts). The Hickson isolation idea is reported as a sub-flag: no other tier member within 3 R_G of the centroid with magnitude <= brightest+3. The complete frozen grid (member count [4,5,6-9] x diameter [<20,20-40] arcsec x isolation x z-mean [0.06,0.20,0.35,0.49], 36 cells) was counted in full for P21 and for the secondary m<=22 tier (7223 deduplicated; labelled magnitude-extrapolated).

## Real against controls (the headline result)

In deduplicated P21 there are 1131 spatial pairs within 40 arcsec and 14 primary-graph components with at least 4 members. Of those, 1 have >=10 members and 4 have diameter >40 arcsec (overlapping diagnostics; see summary.txt), leaving 10 primary compact groups (3 isolated). The randomised-z control (200 permutations of z_phot among the fixed deduplicated positions, preserving clustering, magnitudes, geometry and the z_phot distribution exactly, the relevant null because chance groups assembled from clustered pairs are the background) gives 11.0 +/- 0.2 primary groups (maximum 12): excess -1.0 groups. Displaced-position controls (per-source 300 arcsec displacements, 20 realisations: 1.3 +/- 1.0) sit far below, but they destroy galaxy clustering below 300 arcsec as well, so they measure clustering, not groups specifically. No P21 grid cell reaches the frozen 3.5-sigma trial threshold (largest: 0.07 sigma (real 1, Nbin 4, Dmax <20, isolated True, z 0.20-0.35); see attached grid_vs_C1.csv). Perturbing each z_phot by Gaussian scatter 0.086 (200 realisations) moves the primary count to 9.7 +/- 1.2. The approximate 95% upper bound on a true excess over the randomised-z rate is ~5 groups in P21. The secondary m<=22 tier: 64 real vs 64.0 +/- 0.7 randomised-z (displaced 25.9 +/- 5.5; isolated 22 vs 22.0). In short, with NMAD 0.086 and slope 0.24 this photo-z cannot identify physical compact groups statistically in PFAC; individual projected groups exist (below) but at the chance assembly rate.

## Secondary angular-only census (COSMOS and EDFS, catalogue-only)

Using the PR 700 sample2 catalogues cut at F158<=21 (21093 sources in COSMOS program 1049, 19280 in EDFS program 1062; no photo-z, no cell positions, no extendedness, so stars are retained and no pixel verification was attempted, both stated limits), the same angular gates (4-9 members, diameter <=40 arcsec, magnitude range <=3 mag, surface density >=20x field, edges 1.5-20 arcsec) give 13 groups in COSMOS and 11 in EDFS. Magnitude-shuffled controls (200 permutations of F158 magnitudes among fixed positions, the available analogue of randomised-z; positions and clustering preserved) give 12.1 +/- 1.3 (COSMOS) and 10.9 +/- 1.3 (EDFS): no excess. Displaced controls (300 arcsec, 20 realisations) give 6.0 and 4.4, lower because they destroy clustering. No randomised-z control is possible without redshifts and none is pretended; no secondary system is claimed, and the ranked secondary lists are attached in minor_tables.txt as projected angular systems at the control rate.

## Pixel verification

All 10 P21 primary groups were pixel-checked (frozen cap 40, not reached, so no truncation). Per member, own-cell F158 stamp quant measures (peak offset <=3 px, r=5 px aperture S/N>=5) and F158/F106 panels were inspected, with own-cell zooms for panel-truncated and cross-cell members. Verdicts: 8 PASS-GROUP, 0 FAIL-ARTEFACT, 0 FAIL-SPLIT, 2 AMBIGUOUS. The two AMBIGUOUS groups each have one member whose peak offset is 3.6 px, above the frozen 3 px criterion (groups 4 and 8 in the attached verdicts). PASS confirms distinct projected galaxies, not a common redshift; given the randomised-z result none is claimed as a physical group. Per-group evidence (diameter, minimum separation, R_G, magnitude range, mu_G, surface-density ratio, dz range, isolation, members, verdict, colour differences, latent applicability) is in the attached system and pixel verdict tables; members are multi-visit linked catalogue sources, with the latent-image test NOT_APPLICABLE for ncov_F158>=2 members and NOT_CHECKED for single-visit members (stated per row; no claim rests on a single visit).

## Catalogue checks

SIMBAD matched 3 of 45 unique checked members within 10 arcsec; known-group-suspect groups (member or 60 arcsec centroid cone): [0, 4, 8, 9]. Matches within 10 arcsec: sid 1405590: [{'main_id': '[SPD2011] 15168', 'ra': '262.1568', 'dec': '72.8923', 'otype': 'ClG'}]; sid 1405608: [{'main_id': '[SPD2011] 15168', 'ra': '262.1568', 'dec': '72.8923', 'otype': 'ClG'}]; sid 1405654: [{'main_id': '[SPD2011] 15168', 'ra': '262.1568', 'dec': '72.8923', 'otype': 'ClG'}]. Centroid cones of 60 arcsec find SIMBAD ClG/CGG counterparts for groups [0, 4, 8, 9] (see attached log for the exact identifications); such groups are flagged KNOWN-GROUP-SUSPECT and are not claimed in any case. Skydex index cones (10 arcsec, existing index at the version recorded in RULES.md) are in the attached minor_tables.txt; PR 700 candidate overlaps (centroid within 90 arcsec of a candidates3_1084 position) and PR 854 member overlaps and muse_mergers 1084 overlaps are flagged per group/member in the attached checked verdict tables.

## What was not checked / limits

- Photo-z extrapolation is the limiting factor: slope 0.24, permuted-z NMAD 0.094 vs real 0.086, z_phot bounded in [0.067,0.463] by construction. No z>0.5 validation exists, and the m<=22 tier is labelled magnitude-extrapolated throughout.
- The secondary census is angular-only and catalogue-only: no photo-z, no extendedness (stars retained in sample2), no cell pixel verification (sample2 carries no cell or x,y), and its field-density denominator uses a bounding-rectangle footprint. It is a control-rate statement, not a candidate list.
- Pixel verification covers the P21 primary tier only (all 10 groups). P22 groups and excluded-large components were not individually imaged.
- No injection test: the census is a deterministic count against permuted/displaced/scattered controls; a physical-group injection would need true redshifts this field does not have for these sources.
- SIMBAD coverage is incomplete at these magnitudes; absence of a match is not evidence of novelty. NED was not checked (SIMBAD path worked; recorded as not checked in RULES.md). VizieR was not checked.
- Deduped counts are not directly comparable in absolute terms to PR 819 raw pair counts (duplicates collapsed here); the excess test principle is unchanged because controls share the same deduplicated list.

## Reproduce

The attached bundle contains the frozen rules, verification, PFAC group-counting and control, secondary angular census, pixel, summary, catalogue-check, figure and draft scripts (run_all.sh rebuilds every table), plus reduced tables (grid counts real and vs controls, per-group and per-member pixel verdicts with catalogue checks, secondary summary, summaries, verification, SIMBAD log). Full component lists are in the repository work tables but not bundled beyond the reduced tables named here; run_all.sh rebuilds them starting from the wave-3 photo-z table and the PR 700 sample2 catalogues verified read-only in step 01. L3 coadd images are not bundled; the pixel scripts range-read only the needed sky cells and delete them after rendering stamps.
