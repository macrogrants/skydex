---
id: roman-commissioning-pfac-galaxy-pair-search-limits
name: 'Roman PFAC (program 1084): photo-z-consistent galaxy pair search and its limits'
short_description: 'PFAC close-pair census with wave-3 photo-z: no excess over randomised-z controls; limits only'
claim: 'A statistical census of projected galaxy pairs in the PFAC field (program 1084) using the wave-3 colour photo-z values finds no excess of photo-z-consistent close pairs over randomised-redshift controls. In the validated bright tier (F158<=21, z_phot 0.06-0.49, non-outlier colours; 2,431 sources) the frozen primary definition (1.5-20 arcsec, projected separation <=100 kpc at the mean photo-z, |dz| <= 2x0.086x(1+z)) gives 395 pairs against 396.4+/-1.4 expected when photo-z values are permuted among the same positions (200 permutations), i.e. an excess of -1.4 pairs; displaced-position controls give ~199 because they also destroy ordinary galaxy clustering. The full frozen grid (separation x dz x z-mean, 45 cells) shows no cell reaching the pre-set 3.5-sigma trial threshold. Pixel checks of the 40 smallest-separation systems confirm two distinct galaxies in 38 cases (one saturated-star artefact, one ambiguous), but distinct projected galaxies with similar photo-z occur at exactly the randomised-z rate, so no individual system is claimed here as a physical pair and no spectroscopic confirmation exists for any of them.'
claim_type: null-result
status: candidate
kind: galaxy-pair-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutouts:
  - src: findings/assets/roman-commissioning-pfac-galaxy-pair-search-limits/montage40.webp
    label: 'L3 F158 (left) and F106 (right) stamps for the 40 smallest-separation pixel-checked systems (red crosses = catalogue positions, sid labels): 38 show two distinct galaxies, sys0 is centred on a saturated bright star, sys11 is offset/ambiguous; group systems use zoom panels for their closest pair in the full stamp set'
  - src: findings/assets/roman-commissioning-pfac-galaxy-pair-search-limits/sys01.webp
    label: 'Example pixel-verified distinct projected pair (sys1, sids 1665834/1665838, 2.23 arcsec, 10.3 kpc at z_phot~0.32): two galaxies with faint connecting light; listed as a projected pair only, at the chance photo-z-agreement rate'
  crosshair: false
  fov_arcsec: 30
  scale_label: 'Montage panels are per-system F158/F106 stamps of varying half-width (see attached verdicts)'
  figure: findings/assets/roman-commissioning-pfac-galaxy-pair-search-limits/fig_real_vs_C1.webp
  figure_caption: 'Real pair counts (blue) versus randomised-z control means (orange) by separation bin, P21 tier, dz<=2U: the randomised-z control (same positions, permuted photo-z) matches the real counts in every bin.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1084
- DESI DR1 (via wave-3 photo-z training)
summary_rows:
- label: Photo-z input (wave-3, reused read-only)
  value: '54,088 extended sources; held-out NMAD 0.086, slope 0.24 (z 0.06-0.49)'
  dim: 'kNN colour estimator trained/tested on DESI in PFAC; valid only inside the training range and, for pair matching, only in the bright tier below'
- label: Primary pair sample P21
  value: '2,431 sources'
  dim: 'z_phot in [0.06,0.49], m_F158<=21 (n=49 held-out test objects), ncol>=3, not a colour outlier; secondary tier m<=22: 7,722'
- label: Primary pairs, real vs randomised-z
  value: '395 real vs 396.4 +/- 1.4 randomised (excess -1.4)'
  dim: '1.5-20 arcsec, r_proj<=100 kpc, |dz|<=2x0.086x(1+z_mean); displaced-position control 198.6 +/- 12.0 also destroys clustering'
- label: Photo-z scatter sensitivity
  value: 'perturbed primary count 348 +/- 7 (sigma=0.086)'
  dim: 'adding Gaussian scatter of the held-out NMAD to each z_phot changes the count by ~12%; the excess bound is ~33 pairs (95%, approx.)'
- label: Pixel-checked systems
  value: '40 smallest-separation systems: 38 PASS-DISTINCT, 1 FAIL-ARTEFACT, 1 AMBIGUOUS'
  dim: 'PASS means two distinct galaxies at the crosses, not a common redshift; the randomised-z result shows such pairs arise at the chance rate'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1084 (PFAC deep field); data processed by the Roman Science Operations Center at STScI (MAST). Spectroscopic redshifts for the wave-3 training: DESI DR1 (NOIRLab Data Lab).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1084 (wave-3 photo-z table reused read-only)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No photo-z-consistent pair excess over randomised-z controls in PFAC (395 vs 396.4 expected)
  plot:
    mode: scatter
    x_label: Separation bin lower edge (arcsec)
    y_label: Pairs (P21, dz<=2U)
    series: [{"label":"real","points":[[1.5,6],[3,16],[5,92],[10,281],[20,927]]},{"label":"randomised-z mean","points":[[1.5,6.0],[3,16.0],[5,91.7],[10,282.9],[20,930.4]]}]
reproduce:
  command: 'See attach/ scripts and run_all.sh in the attached code bundle; step 01 verifies the wave-3 photo-z table read-only and the remaining steps rebuild every table in the bundle.'
  files:
  - path: findings/code/roman-commissioning-pfac-galaxy-pair-search-limits/01_verify.py
    label: attached file 01_verify.py
  - path: findings/code/roman-commissioning-pfac-galaxy-pair-search-limits/02_pairs.py
    label: attached file 02_pairs.py
  - path: findings/code/roman-commissioning-pfac-galaxy-pair-search-limits/03_pixel.py
    label: attached file 03_pixel.py
  - path: findings/code/roman-commissioning-pfac-galaxy-pair-search-limits/03b_zoom.py
    label: attached file 03b_zoom.py
  - path: findings/code/roman-commissioning-pfac-galaxy-pair-search-limits/03c_verdicts.py
    label: attached file 03c_verdicts.py
  - path: findings/code/roman-commissioning-pfac-galaxy-pair-search-limits/04_summary.py
    label: attached file 04_summary.py
  - path: findings/code/roman-commissioning-pfac-galaxy-pair-search-limits/05_checks.py
    label: attached file 05_checks.py
  - path: findings/code/roman-commissioning-pfac-galaxy-pair-search-limits/06_draft.py
    label: attached file 06_draft.py
  - path: findings/code/roman-commissioning-pfac-galaxy-pair-search-limits/07_figs.py
    label: attached file 07_figs.py
  - path: findings/code/roman-commissioning-pfac-galaxy-pair-search-limits/30_stage.py
    label: attached file 30_stage.py
  - path: findings/code/roman-commissioning-pfac-galaxy-pair-search-limits/RULES.md
    label: attached file RULES.md
  - path: findings/code/roman-commissioning-pfac-galaxy-pair-search-limits/grid_real.csv
    label: attached file grid_real.csv
  - path: findings/code/roman-commissioning-pfac-galaxy-pair-search-limits/grid_vs_C1.csv
    label: attached file grid_vs_C1.csv
  - path: findings/code/roman-commissioning-pfac-galaxy-pair-search-limits/minor_tables.txt
    label: attached file minor_tables.txt
  - path: findings/code/roman-commissioning-pfac-galaxy-pair-search-limits/photlib.py
    label: attached file photlib.py
  - path: findings/code/roman-commissioning-pfac-galaxy-pair-search-limits/pixel_verdicts_checked.csv
    label: attached file pixel_verdicts_checked.csv
  - path: findings/code/roman-commissioning-pfac-galaxy-pair-search-limits/run_all.sh
    label: attached file run_all.sh
  - path: findings/code/roman-commissioning-pfac-galaxy-pair-search-limits/simbad_log.txt
    label: attached file simbad_log.txt
  - path: findings/code/roman-commissioning-pfac-galaxy-pair-search-limits/summary.txt
    label: attached file summary.txt
  - path: findings/code/roman-commissioning-pfac-galaxy-pair-search-limits/system_verdicts.csv
    label: attached file system_verdicts.csv
  - path: findings/code/roman-commissioning-pfac-galaxy-pair-search-limits/verify.csv
    label: attached file verify.csv
---

## What was searched

This is a statistical pair census in program 1084 (PFAC), distinct from the wave-2 morphology-ranked merger search (PR 741, no photo-z cut): it asks whether galaxies that are close on the sky also have agreeing wave-3 photometric redshifts more often than chance. The input is the wave-3 photo-z table for PFAC (54,088 extended sources; work/muse_photoz sample_photoz.parquet, built from the highz master catalogues and DESI training redshifts in the same field), reused read-only after verification (row counts, sid set, z range and held-out metrics all reproduce; see attached verify.csv). The wave-3 estimator is a kNN in colour space trained on 61 DESI galaxies and tested on 61 held-out DESI galaxies at z=0.06-0.49: bias +0.033, NMAD 0.086, correlation 0.50, slope 0.24, with a permuted-redshift control NMAD of 0.094 — a weak prior, valid only inside the training range.

## Sample and pair definition (frozen before counting)

Because the kNN estimator can only emit z_phot inside its training range (the full table spans 0.067-0.463 by construction), a z_phot in range does not prove a true redshift in range for faint sources. Pair counting therefore uses tier P21: z_phot in [0.06,0.49], F158 magnitude <=21 (the tier with 49 held-out test objects, NMAD 0.093), at least 3 colours, and not a wave-3 colour outlier (d1>0.923) — 2,431 sources. A secondary tier at m<=22 (7,722 sources, magnitude-extrapolated) and the full 54,088 were counted for completeness and are labelled as such. The primary pair definition, frozen in the attached rules before any pair was counted, is: projected separation 1.5-20 arcsec, projected physical separation <=100 kpc at the mean photo-z (flat LambdaCDM, H0=70, Om0=0.3), and |z1-z2| <= 2U with U=0.086x(1+z_mean) — about 1.8 sigma of the difference of two photo-z estimates with the held-out scatter. The complete frozen grid (separation [1.5,3,5,10,20,40) arcsec x dz/U [0,1,2,4) x z_mean [0.06,0.20,0.35,0.49], 45 cells, plus r_proj bins and a 0.5-1.5 arcsec diagnostic bin) was counted in full; the attached grid tables give every cell.

## Real against controls (the headline result)

In P21 there are 1,500 spatial pairs within 40 arcsec and 395 primary-definition pairs. The randomised-z control (200 permutations of z_phot among the fixed positions, which preserves the spatial clustering and the z_phot distribution exactly) gives 396.4 +/- 1.4 primary pairs: excess -1.4 pairs (-1.0 sigma). Displaced-position controls (per-source 300-arcsec random-direction displacements, 20 realisations: 198.6 +/- 12.0; cross-shift catalogues/2: 189-212) are far below the real count, but they destroy galaxy clustering at all scales below 300 arcsec as well as any physical pairing, so they measure clustering, not pairs specifically; the randomised-z control is the relevant null for a photo-z pair excess and it matches the data in every separation bin (attached figure). No single grid cell reaches the frozen 3.5-sigma trial-adjusted threshold (largest: 3.2 sigma for a cell with 1 real pair against 0.09 expected). Perturbing each z_phot by Gaussian scatter of 0.086 (200 realisations) moves the primary count to 348 +/- 7, showing the count is dominated by the stated scatter and the concentrated z_phot distribution (most P21 photo-z values lie at 0.2-0.35, so chance agreement within 2U is common). The approximate 95% upper bound on a true excess over the randomised-z rate is ~33 pairs in P21. The secondary m<=22 tier agrees (3,121 real vs 3,119.4 +/- 4.3 randomised-z). In short: with NMAD 0.086 and slope 0.24, this photo-z cannot identify physical pairs statistically in PFAC; individual close projected pairs exist (below) but at the chance agreement rate.

## Pixel verification

The 40 smallest-separation deduplicated systems (duplicated detections of the same source in overlapping cell families, 168 pairs within 0.5 arcsec in P21, were collapsed for system definition; pair counts are unaffected because controls use the same spatial list) were checked in L3 F158/F106 coadd stamps (range-read, deleted after rendering; zoom panels for multi-member groups, whose closest pair is the verdict subject). Verdicts: 38 PASS-DISTINCT (two distinct extended galaxies at the catalogue crosses, each aperture S/N>=5, no split; one, sys1, shows faint connecting light), 1 FAIL-ARTEFACT (sys0: both crosses lie in the halo/spikes of a saturated star identified in SIMBAD as TYC 4427-1695-1), 1 AMBIGUOUS (sys11: distinct galaxies present but a 3.6 px peak offset exceeds the frozen 3 px criterion). No closest pair has dissimilar colours (|Delta colour|>0.5 mag flag: 0 of 40), as expected since the photo-z comes from the colours. PASS-DISTINCT confirms the catalogue pairs are real projected galaxies, not segmentation splits — but given the randomised-z result it is not evidence that any of them share a redshift, and none is claimed here as a physical/interacting pair. Per-system evidence (separation, r_proj, dz/U, members, verdict, colour differences) is in the attached system_verdicts.csv; members are multi-visit linked catalogue sources, with the latent-image test NOT_APPLICABLE for ncov_F158>=2 members and NOT_CHECKED for the 53 single-visit members among the 115 checked (stated per row; no claim rests on a single visit).

## Catalogue checks

SIMBAD cones (Harvard TAP, 10 arcsec, control NGC 6543 returned) for all 115 checked members return counterparts for 11: the sys0 saturated star (TYC 4427-1695-1, confirming the artefact), sys6 members inside the known cluster [SPD2011] 15168, sys7 members in the known compact group SDSSCGB 26207, sys18 toward the radio source NVSS J174428+730758, and sys37 inside NSC J174711+730643 — i.e. several pixel-checked systems sit in known groups/clusters, consistent with chance projected pairs in structures. Skydex index cones (10 arcsec, existing index) return only incidental table rows (wave-1 grism candidate tables, wave-3 photo-z validation rows including a DESI train galaxy in sys21, and one mover-table row). Against the wave-2 muse_mergers 1084 draft positions (classifications.csv and clear.csv, 10 arcsec) there are no overlaps (nearest >53 arcsec), so nothing here re-claims or duplicates a mergers candidate.

## What was not checked / limits

- Photo-z extrapolation is the limiting factor and is not cured by the bright tier: the estimator regresses strongly to the mean (slope 0.24) and its permuted-z NMAD (0.094) is barely worse than the real one (0.086), so z agreement within 2U~0.21 is weak evidence for a common redshift for any individual pair.
- Pixel verification covers only the 40 smallest-separation systems (theta<=7.3 arcsec) of 235 deduplicated primary systems; the remaining systems were not individually imaged. Multi-member groups and cross-cell systems are verified for their closest pair only.
- No injection test was run: the census is a deterministic count against permuted/displaced controls, and the scatter-perturbation control (C3) replaces an efficiency curve; a physical-pair injection would need true redshifts this field does not have for these sources.
- SIMBAD coverage is incomplete at these magnitudes (104 of 115 members have no counterpart within 10 arcsec); absence of a match is not evidence of novelty.
- The master catalogue contains duplicate detections in overlapping cell families (see above); counts here use the catalogue as published in wave-3 and controls share the same list, but absolute pair counts are inflated by up to ~2x relative to a deduplicated catalogue.
- Latent-image test: stated per member in the attached table (NOT_APPLICABLE multi-visit / NOT_CHECKED single-visit); no candidate claim rests on any single visit, and the multi-visit sources here are stacked catalogue fluxes.

## Reproduce

The attached bundle contains the frozen rules (with dated amendments A1-A2), the verification, pair-counting/control, pixel, summary, catalogue-check, figure and draft scripts, plus reduced tables (grid counts real and vs controls, per-system and per-member pixel verdicts with catalogue checks, summary, verification, SIMBAD log). The full pair lists (pairs_P21/P22/S.parquet in the working folder) are not bundled; run_all.sh rebuilds them, starting from the wave-3 photo-z table verified read-only in step 01. L3 coadd images are not bundled; the pixel scripts range-read only the needed sky cells and delete them after rendering stamps.
