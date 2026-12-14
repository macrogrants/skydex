---
id: roman-1061-psf-halo-wing-profile-measurement
name: 'Roman program 1061 WFI PSF halo: per-detector bright-star wing radial profiles to 110 arcsec'
short_description: 'Program 1061 per-filter, per-detector PSF wing profiles to 110 arcsec from L2 bright-star images'
claim: 'A frozen per-detector measurement of the Roman WFI bright-star PSF wing from single-exposure Level-2 detector images (program 1061 imaging filters F062/F106/F146/F158/F213; 16 exposures, all 18 detectors; 203 unsaturated bright stars AB 16.0-18.5 with nearest neighbour beyond 3 arcsec and a full 110 arcsec stamp, 277 faint-star controls scaled by flux and 129 offset-centre controls, identical pipeline). The azimuthally averaged wing is reported as surface brightness mu(r) and as a fraction of the star flux per arcsec2 in 16 annuli from 0 to 110 arcsec, per filter and detector, with neighbour-masked, background-subtracted pixels. No source candidate is claimed; this is the program-1061 detector-level wing calibration, applying the frozen PR1061 per-detector method (programs 1049/1062) to program 1061 only.'
claim_type: measurement
status: candidate
kind: psf-halo-wing-profile-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-14'
viewer: figure
images:
  figure: findings/assets/roman-1061-psf-halo-wing-profile-measurement/fig_profile_filter.png
  figure_caption: 'Azimuthally averaged bright-star wing surface brightness per filter (mu_AB at left, fainter is larger; fractional profile at right). Crosses in the left panel are the flux-scaled faint-star control stack.'
  cutouts:
  - src: findings/assets/roman-1061-psf-halo-wing-profile-measurement/fig_profile_detector.png
    label: 'Per-detector wing mu for 1061 F158 (left) and detector-to-detector scatter in every filter group at 4.4-6.6 arcsec (right).'
  - src: findings/assets/roman-1061-psf-halo-wing-profile-measurement/fig_stamps.png
    label: 'Example bright-star stamps (log stretch, background-subtracted) with annuli at 4.4, 17.6 and 44 arcsec marked; one per filter, first kept star.'
  - src: findings/assets/roman-1061-psf-halo-wing-profile-measurement/fig_controls.png
    label: 'Controls: offset-centre stack and quadrant anisotropy aligned versus rotated in the inner annuli.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1061 PSF halo wing profile
summary_rows:
- label: Sample
  value: '16 exposures, 5 filter groups with kept stars x 18 detectors; 203 bright stars kept'
  dim: 'AB 16.0-18.5, S/N>20, neighbour >3 arcsec, 1020 pix margin, unsaturated core; saturation counts in tables'
- label: Wing profile
  value: 'mu(r) and SB(r)/F_star in 16 annuli, 0-110 arcsec'
  dim: 'per filter and detector; masked mean per annulus, image background subtracted'
- label: Controls
  value: '277 flux-scaled faint stars, 129 offset centres, rotated-quadrant comparison'
  dim: 'offset stack and quadrant RMS in fig_controls.png and summary tables'
- label: Saturation cost
  value: 'bright tested 925, saturated 678, kept 203; faint tested 284, saturated 7, kept 277'
  dim: 'stars with a SATURATED DQ pixel within 2 arcsec of centre are excluded, by tested rank'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1061; data processed and served by the Roman Science Operations Center at STScI (MAST).'
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1061
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Bright-star wing surface brightness vs radius, 1061 F158 pooled over detectors
  plot:
    mode: line
    x_label: Radius (arcsec)
    y_label: Wing mu (AB mag/arcsec2)
    y_ref: 27.0
    series:
    - label: '1061 F158 bright-star wing'
      color: "#257de0"
      points:
      - [0.275, 18.090, 0.0]
      - [0.778, 22.032, 0.0]
      - [1.347, 23.340, 0.0]
      - [1.905, 24.286, 0.0]
      - [2.694, 25.635, 0.0]
      - [3.811, 28.094, 0.0]
      - [5.389, 29.664, 0.0]
      - [7.621, 30.574, 0.0]
      - [10.778, 28.851, 0.0]
      - [20.638, 30.107, 0.0]
      - [28.260, 28.870, 0.0]
      - [38.105, 27.823, 0.0]
      - [51.595, 26.815, 0.0]
      - [70.649, 26.100, 0.0]
      - [95.263, 25.866, 0.0]
reproduce:
  command: "sh findings/code/roman-1061-psf-halo-wing-profile-measurement/run_all.sh"
  files:
  - path: findings/code/roman-1061-psf-halo-wing-profile-measurement/run_all.sh
    label: "Gated pipeline in order (load gate wait at 40, never start at 48, one worker, step-zero through entry build)"
  - path: findings/code/roman-1061-psf-halo-wing-profile-measurement/gated_run.py
    label: "Load-gated launcher (wait while 1-min load >= 40, never start at >= 48, one worker)"
  - path: findings/code/roman-1061-psf-halo-wing-profile-measurement/00_stepzero.py
    label: "Frozen exposure plan and catalogue-count inventory only (no pixel profiles)"
  - path: findings/code/roman-1061-psf-halo-wing-profile-measurement/01_select.py
    label: "Frozen bright-star test list and faint controls from own L4 slim catalogues"
  - path: findings/code/roman-1061-psf-halo-wing-profile-measurement/02_planted.py
    label: "Planted synthetic wing and ring stamp through the identical profile function"
  - path: findings/code/roman-1061-psf-halo-wing-profile-measurement/03_measure.py
    label: "Frozen gated L2 measurement (range reads, saturation exclusion, offset controls)"
  - path: findings/code/roman-1061-psf-halo-wing-profile-measurement/04_summary.py
    label: "Per-filter and per-detector stacks, fractional profile, split halves, saturation counts"
  - path: findings/code/roman-1061-psf-halo-wing-profile-measurement/04b_excess.py
    label: "Bright-minus-offset excess, inner-annulus quadrant RMS, inner-only wing radii"
  - path: findings/code/roman-1061-psf-halo-wing-profile-measurement/05_figures.py
    label: "Initial profile, detector, stamp and control figures"
  - path: findings/code/roman-1061-psf-halo-wing-profile-measurement/05b_figfix.py
    label: "Regenerated profile and controls figures (mean, median, offset, scaled faint)"
  - path: findings/code/roman-1061-psf-halo-wing-profile-measurement/05c_figstamps.py
    label: "Example bright-star stamp figure, downsampled for the image size limit"
  - path: findings/code/roman-1061-psf-halo-wing-profile-measurement/05d_figdet.py
    label: "Regenerated per-detector figure (positive stacks only)"
  - path: findings/code/roman-1061-psf-halo-wing-profile-measurement/06_make_entry.py
    label: "This entry and the concatenated tables bundle, numbers read from measured tables"
  - path: findings/code/roman-1061-psf-halo-wing-profile-measurement/calio.py
    label: "HTTP range reader for L2 data and DQ blocks from the public bucket"
  - path: findings/code/roman-1061-psf-halo-wing-profile-measurement/profilelib.py
    label: "Frozen radial profile function (annuli, masked mean and median, quadrants)"
  - path: findings/assets/roman-1061-psf-halo-wing-profile-measurement/fig_profile_filter.png
    label: "Bright-star wing surface brightness and fractional profile per filter, with scaled faint control"
  - path: findings/assets/roman-1061-psf-halo-wing-profile-measurement/fig_profile_detector.png
    label: "Per-detector wing mu for the showcase filter and detector scatter at 4.4-6.6 arcsec"
  - path: findings/assets/roman-1061-psf-halo-wing-profile-measurement/fig_stamps.png
    label: "Example bright-star stamps with annuli marked, one per filter"
  - path: findings/assets/roman-1061-psf-halo-wing-profile-measurement/fig_controls.png
    label: "Offset-centre control stack and quadrant anisotropy aligned versus rotated"
  - path: findings/code/roman-1061-psf-halo-wing-profile-measurement/tables.txt
    label: "Pooled and per-detector profiles, excess over offset, detector scatter, split halves, planted proof and summaries"
  - path: findings/code/roman-1061-psf-halo-wing-profile-measurement/RULES.md
    label: "Frozen dated rules for program 1061 (2026-12-14), written before any 1061 pixel statistic"
  data_inputs: 'Public Roman bucket L2 _cal.asdf data/dq blocks and L4 _cat.parquet catalogues for program 1061 (anonymous read-only, range reads); exposure index in the project repository. Frozen rules dated 2026-12-14 in the bundle, written before any 1061 pixel statistic; estimator, annuli and controls identical to the frozen PR1061 per-detector method.'
---

## Evidence
The measurement uses single-exposure Level-2 detector images (data and DQ blocks read by HTTP range requests), not L3 coadds, so every profile is attributable to one detector and one filter. Stars come from the Level-4 catalogues of the same exposures. The dated rules (2026-12-14, attached) were frozen before any 1061 catalogue statistic or L2 pixel profile was measured; a step-zero catalogue inventory (counts only) sized the exposure plan. Primary stars are unsaturated bright stars (AB 16.0-18.5 from psf_flux, S/N>20, not extended, nearest catalogue neighbour beyond 3 arcsec, at least 1020 pixels from every detector edge so a full 110 arcsec radius stamp fits), at most 2 kept per exposure-detector in a fixed (x,y) test order with at most 5 tested; a star is excluded if any pixel within 2 arcsec of its centre carries the DQ SATURATED bit. Pixels within 8 pixels of any other catalogue source are masked, as are non-finite and DO_NOT_USE/SATURATED DQ pixels. The per-image background is the median of good, source-unmasked pixels sampled every fourth pixel, subtracted before profiling; the outer annulus is not subtracted. Annuli are in pixels [0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000] (0.11 arcsec/pixel). The estimator per annulus is the masked mean (the azimuthal average); the masked median is tabulated as a diagnostic.

## Measured
- **1061 F062** (median star AB 18.40, n=7 bright stars in first bin): 4.4-6.6 arcsec: mu=29.04 mag/arcsec2; 13.2-17.6 arcsec: mu=28.24 mag/arcsec2; 33-44 arcsec: mu=27.62 mag/arcsec2; 82.5-110 arcsec: mu=27.72 mag/arcsec2.
- **1061 F106** (median star AB 18.17, n=48 bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 13.2-17.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 33-44 arcsec: mu=29.32 mag/arcsec2; 82.5-110 arcsec: mu=25.92 mag/arcsec2.
- **1061 F146** (median star AB 18.24, n=1 bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 13.2-17.6 arcsec: mu=26.99 mag/arcsec2; 33-44 arcsec: mu=32.00 mag/arcsec2; 82.5-110 arcsec: mu=26.62 mag/arcsec2.
- **1061 F158** (median star AB 18.19, n=52 bright stars in first bin): 4.4-6.6 arcsec: mu=29.66 mag/arcsec2; 13.2-17.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 33-44 arcsec: mu=27.82 mag/arcsec2; 82.5-110 arcsec: mu=25.87 mag/arcsec2.
- **1061 F213** (median star AB 17.94, n=95 bright stars in first bin): 4.4-6.6 arcsec: mu=30.85 mag/arcsec2; 13.2-17.6 arcsec: mu=27.67 mag/arcsec2; 33-44 arcsec: mu=26.89 mag/arcsec2; 82.5-110 arcsec: mu=26.48 mag/arcsec2.
- **Outer annuli: read the excess over offset, not the raw mean level.** The headline values at 13-110 arcsec are the frozen masked-mean estimator. Bright-minus-offset excess (nJy/pix, median-of-stars stacks):
  1061 F062 bright-minus-offset excess (nJy/pix): 13.2-17.6 arcsec: -0.246; 33-44 arcsec: +0.133; 82.5-110 arcsec: -0.084.
  1061 F106 bright-minus-offset excess (nJy/pix): 13.2-17.6 arcsec: +0.236; 33-44 arcsec: -0.317; 82.5-110 arcsec: +0.769.
  1061 F146 bright-minus-offset excess (nJy/pix): 13.2-17.6 arcsec: +0.136; 33-44 arcsec: -0.786; 82.5-110 arcsec: +0.568.
  1061 F158 bright-minus-offset excess (nJy/pix): 13.2-17.6 arcsec: +0.027; 33-44 arcsec: -0.564; 82.5-110 arcsec: -0.608.
  1061 F213 bright-minus-offset excess (nJy/pix): 13.2-17.6 arcsec: +0.895; 33-44 arcsec: +0.401; 82.5-110 arcsec: +0.071.
  The largest absolute excess at 13.2-110 arcsec across filters is 0.895 nJy/pix, the offset stack itself at 13.2-110 arcsec ranges from -0.519 to 2.587 nJy/pix across filters (tabulated in stack_offset.csv), and the bright median stack at annuli from 8.8 arcsec outward is at or below zero in 31 of 40 filter-annuli (tabulated in stack_pooled_median.csv). Saturation dominates the blue groups: F062 kept 7 of 129 tested stars and F146 kept 1 of 202, so those two pooled profiles (and every F146 per-detector row, which rests on a single detector) are single-sample limits, not detector censuses; F106 (48 kept), F158 (52) and F213 (95) carry the per-detector comparison. Outer mean level shared with the offset control is therefore not claimed here as a smooth wing; only the tabulated excess over offset supports a wing statement at large radius, and the wing-crossing radii below are searched only in annuli up to 6.6 arcsec. Per-group saturation and kept counts:
- 1061_F062: tested 129, saturated-excluded 122, kept 7.
- 1061_F106: tested 188, saturated-excluded 139, kept 48.
- 1061_F146: tested 202, saturated-excluded 201, kept 1.
- 1061_F158: tested 203, saturated-excluded 149, kept 52.
- 1061_F213: tested 203, saturated-excluded 67, kept 95.
- **Detector variation.** Per-detector stacks (median across the kept stars of that detector) at the same annuli:
- 1061 F062 4.4-6.6 arcsec: detector mu range 26.65 to 29.04 (median 27.76, 7 detectors)
- 1061 F062 13.2-17.6 arcsec: detector mu range 25.46 to 28.24 (median 27.44, 7 detectors)
- 1061 F062 33-44 arcsec: detector mu range 22.95 to 28.68 (median 26.90, 7 detectors)
- 1061 F062 82.5-110 arcsec: detector mu range 25.38 to 28.10 (median 27.55, 7 detectors)
- 1061 F106 4.4-6.6 arcsec: detector mu range 26.84 to 30.84 (median 28.52, 18 detectors)
- 1061 F106 13.2-17.6 arcsec: detector mu range 23.91 to 30.31 (median 28.34, 18 detectors)
- 1061 F106 33-44 arcsec: detector mu range 24.53 to 30.53 (median 28.00, 18 detectors)
- 1061 F106 82.5-110 arcsec: detector mu range 23.61 to 29.17 (median 25.89, 18 detectors)
- 1061 F146 4.4-6.6 arcsec: detector mu range n/a (non-positive stack) to n/a (non-positive stack) (median n/a (non-positive stack), 1 detectors)
- 1061 F146 13.2-17.6 arcsec: detector mu range 26.99 to 26.99 (median 26.99, 1 detectors)
- 1061 F146 33-44 arcsec: detector mu range 32.00 to 32.00 (median 32.00, 1 detectors)
- 1061 F146 82.5-110 arcsec: detector mu range 26.62 to 26.62 (median 26.62, 1 detectors)
- 1061 F158 4.4-6.6 arcsec: detector mu range 24.92 to 29.43 (median 27.35, 18 detectors)
- 1061 F158 13.2-17.6 arcsec: detector mu range 23.29 to 30.42 (median 27.37, 18 detectors)
- 1061 F158 33-44 arcsec: detector mu range 24.96 to 29.42 (median 27.22, 18 detectors)
- 1061 F158 82.5-110 arcsec: detector mu range 23.91 to 28.49 (median 25.49, 18 detectors)
- 1061 F213 4.4-6.6 arcsec: detector mu range 25.04 to 29.97 (median 26.58, 18 detectors)
- 1061 F213 13.2-17.6 arcsec: detector mu range 24.03 to 28.62 (median 26.15, 18 detectors)
- 1061 F213 33-44 arcsec: detector mu range 24.57 to 27.85 (median 26.29, 18 detectors)
- 1061 F213 82.5-110 arcsec: detector mu range 24.44 to 28.52 (median 26.13, 18 detectors)
  Full per-detector tables are attached; detector groups with few kept stars are tabulated with n_stars stated.
- **Fractional profile.** SB(r)/F_star (per arcsec2) is tabulated per filter in the attached pooled profile table; it is the quantity that transfers to a star of any brightness, checked against the scaled-faint control in the Controls bullet below.
- **Where the wing limits faint detection.** For each filter, the radius at which the pooled excess-over-offset wing mu (for the median kept star of that group) crosses 26, 27 and 28 mag/arcsec2:
- 1061_F062: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 1.96 / 2.47 / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- 1061_F106: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 2.33 / 2.90 / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- 1061_F146: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 2.43 / 2.81 / 3.03 arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- 1061_F158: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 2.98 / 3.65 / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- 1061_F213: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 3.71 / None / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
  Inside that radius the wing surface brightness of a typical kept bright star is brighter than the stated mu, so a faint source there must be detected against the wing as background; outside it the wing is fainter than that mu. The crossing radii scale with star flux through the fractional profile.
- **Controls.** (1) Faint stars (AB 20.5-22.0, same isolation/margin rules, 1 per exposure-detector) scaled per star by the group reference flux divided by their own flux: their scaled stack is plotted in the first figure and tabulated. (2) Offset centres shifting (+350,-350) pixels from each kept bright star, at least 60 pixels from any AB<20 source: the offset stack is shown in the controls figure and tabulated per annulus, and control annuli at 13.2-17.6, 33-44 and 82.5-110 arcsec are reported as the excess table above. (3) Quadrant sectors in annuli 2.2-6.6 arcsec (where the wing is detected): the median quadrant RMS deviation is 0.4702217570508954 aligned versus 0.4855374889436875 after a per-star random rotation, so no detector-frame quadrant concentration is seen beyond the rotated frame; the all-annuli version in summary.json is noise-dominated at large radius and is not used. (4) Odd/even exposure split halves are tabulated.
- **Saturation cost.** bright tested 925, saturated 678, kept 203; faint tested 284, saturated 7, kept 277. Saturation rises steeply with brightness in these exposures, so the kept bright sample is weighted to its faint end; the fractional profile, not the raw surface brightness, is the transferable quantity.
- **Planted test.** A synthetic stamp with a known power-law wing, core and a constant 12-27 arcsec ring, with a masked corner patch, pushed through the identical profile function, is recovered with maximum fractional mean error 1.073e-08 over the 16 annuli (planted_proof.csv); this validates binning, masking and conversion arithmetic, not sensitivity.

## Inferred
The wing is reported only through the measured annuli and the excess-over-offset table; no annulus is claimed as a separate halo component. Because the profile is measured per detector in single exposures, a search working in detector coordinates for program 1061 can use the attached per-detector table for its own detector and filter instead of a pooled coadd profile. The scaled-faint and offset controls bound how much of the outer profile could be background mis-estimation; the tabulated values, not this paragraph, carry the numbers.

## Confidence
Confidence comes from the planted arithmetic test, the flux-scaled faint stack, the offset stack, the rotated-quadrant comparison and the odd/even exposure split, all tabulated. Remaining systematics are neighbour masking at 8 pixels (faint uncatalogued sources remain in the mean), the image-median background (a very extended wing component common to the whole detector would be partly absorbed), and the saturation-weighted bright sample.

## Left out
- Radii beyond 110 arcsec, stars brighter than AB 16.0 (mostly saturated and excluded by the frozen rule), stars with a neighbour within 3 arcsec, extended sources, and stars within 1020 pixels of a detector edge.
- Programs and filters outside program 1061 imaging filters F062/F106/F146/F158/F213. The GRISM exposures of program 1061 are not imaging data and are not measured here. PR1061 measured programs 1049 and 1062 with the identical method; those numbers are not reused or re-measured here.
- Offset (non-centred) ghosts: a centred radial profile dilutes them; the L3-coadd ghost census addresses ring-like bumps and is a pooled sanity reference only. No latent-image test applies: no individual source is claimed and no claim rests on a single date or visit; program 1061 imaging is a single visit, stated here, and the measurement pools exposures within that visit. No known-object check applies for the same reason. Not checked: SIMBAD/NED/Gaia checks at individual star positions (not applicable to a calibration measurement; star identities are catalogue rows of the stated exposures).

## Open questions
- Whether per-detector differences at large radius repeat exposure to exposure at the level of the odd/even split, or are dominated by the particular stars in each group, is bounded by the attached split-half table.
- A fitted-model decomposition of the fractional profile per detector could compress the tables for pipeline use; the measured annuli are given here without a fitted model, by design.

## Reproduce
The attached code bundle contains the step-zero inventory, selection, planted test, gated L2 measurement, summary and figure scripts, this entry builder, the staging script, run_all.sh and the dated rules. run_all.sh lists the commands in order (each step gated on machine load in the original environment: 1 worker, wait while load >= 40 and never start at >= 48, threads=1). Raw L2/L4 files are not bundled; the scripts range-read only the needed blocks/catalogues from the public bucket and retain no large images. Output tables for every number in this entry are concatenated in the attached tables.txt; per-star profiles are rebuilt by the same scripts and kept in the project work folder to stay under the per-file size limit.
