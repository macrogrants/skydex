---
id: roman-commissioning-psf-halo-wing-profile-measurement
name: 'Roman commissioning WFI PSF halo: per-detector bright-star wing radial profiles to 110 arcsec'
short_description: 'Per-detector, per-filter PSF wing surface-brightness profiles to 110 arcsec from L2 images of isolated bright stars'
claim: 'A frozen per-detector measurement of the Roman WFI bright-star PSF wing from single-exposure Level-2 detector images (programs 1049 COSMOS F062/F158 and 1062 F062/F087/F106/F129/F158/F184; 14 exposures, all 18 detectors; 254 unsaturated bright stars AB 16.0-18.5 with nearest neighbour beyond 3 arcsec and a full 110 arcsec stamp, 239 faint-star controls scaled by flux and 178 offset-centre controls, identical pipeline). The azimuthally averaged wing is reported as surface brightness mu(r) and as a fraction of the star flux per arcsec2 in 16 annuli from 0 to 110 arcsec, per program, filter and detector, with neighbour-masked, background-subtracted pixels. No source candidate is claimed; this is the detector-level wing calibration that the pooled L3-coadd halo of the ghost census and the catalogue ellipticity census do not provide.'
claim_type: measurement
status: candidate
kind: psf-halo-wing-profile-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-13'
viewer: figure
images:
  figure: findings/assets/roman-commissioning-psf-halo-wing-profile-measurement/fig_profile_filter.png
  figure_caption: 'Azimuthally averaged bright-star wing surface brightness per program and filter (mu_AB at left, fainter is larger; fractional profile at right). Crosses in the left panel are the flux-scaled faint-star control stack.'
  cutouts:
  - src: findings/assets/roman-commissioning-psf-halo-wing-profile-measurement/fig_profile_detector.png
    label: 'Per-detector wing mu for 1049 F158 (left) and detector-to-detector scatter in every program-filter group at four annuli (right).'
  - src: findings/assets/roman-commissioning-psf-halo-wing-profile-measurement/fig_stamps.png
    label: 'Example bright-star stamps (log stretch, background-subtracted) with annuli at 4.4, 17.6 and 44 arcsec marked; one per program-filter, first kept star.'
  - src: findings/assets/roman-commissioning-psf-halo-wing-profile-measurement/fig_controls.png
    label: 'Controls: offset-centre stack (expect zero) and quadrant anisotropy aligned versus rotated.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
summary_rows:
- label: Sample
  value: '14 exposures, 2 programs, 7 program-filter groups with kept stars x 18 detectors; 254 bright stars kept (1062 F062: 0 kept)'
  dim: 'AB 16.0-18.5, S/N>20, neighbour >3 arcsec, 1020 pix margin, unsaturated core; saturation counts in tables'
- label: Wing profile
  value: 'mu(r) and SB(r)/F_star in 16 annuli, 0-110 arcsec'
  dim: 'per program, filter and detector; masked mean per annulus, image background subtracted'
- label: Controls
  value: '239 flux-scaled faint stars, 178 offset centres, rotated-quadrant comparison'
  dim: 'offset stack and quadrant RMS in fig_controls.png and summary tables'
- label: Saturation cost
  value: '{"bright": {"n_tested": 762, "n_saturated": 413, "n_kept": 254}, "faint": {"n_tested": 251, "n_saturated": 12, "n_kept": 239}}'
  dim: 'stars with a SATURATED DQ pixel within 2 arcsec of centre are excluded, by tested rank'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049 and 1062; data processed and served by the Roman Science Operations Center at STScI (MAST).'
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Bright-star wing surface brightness vs radius, 1049 F158 pooled over detectors
  plot:
    mode: line
    x_label: Radius (arcsec)
    y_label: Wing mu (AB mag/arcsec2)
    y_ref: 27.0
    series:
    - label: '1049 F158 bright-star wing'
      color: "#257de0"
      points:

reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the tables from the public bucket L2/L4 products (range-request reads, no large files retained).'
  data_inputs: 'Public Roman bucket L2 _cal.asdf data/dq blocks and L4 _cat.parquet catalogues (anonymous read-only); exposure indexes in the project repository'
---

## Evidence
The measurement uses single-exposure Level-2 detector images (data and DQ blocks read by HTTP range requests), not L3 coadds, so every profile is attributable to one detector and one filter. Stars come from the Level-4 catalogues of the same exposures. The dated rules (2026-12-13, attached) were frozen before any L2 pixel profile was measured; a step-zero catalogue inventory (counts only) sized the exposure plan. Primary stars are unsaturated bright stars (AB 16.0-18.5 from psf_flux, S/N>20, not extended, nearest catalogue neighbour beyond 3 arcsec, at least 1020 pixels from every detector edge so a full 110 arcsec radius stamp fits), at most 2 kept per exposure-detector in a fixed (x,y) test order with at most 5 tested; a star is excluded if any pixel within 2 arcsec of its centre carries the DQ SATURATED bit. Pixels within 8 pixels of any other catalogue source are masked, as are non-finite and DO_NOT_USE/SATURATED DQ pixels. The per-image background is the median of good, source-unmasked pixels sampled every fourth pixel, subtracted before profiling; the outer annulus is not subtracted. Annuli are in pixels [0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000] (0.11 arcsec/pixel). The estimator per annulus is the masked mean (the azimuthal average); the masked median is tabulated as a diagnostic.

## Measured
- **1049 F062** (median star AB 17.76, n=83 bright stars in first bin): 4.4-6.6 arcsec: mu=28.04 mag/arcsec2; 13.2-17.6 arcsec: mu=28.20 mag/arcsec2; 33-44 arcsec: mu=27.60 mag/arcsec2; 82.5-110 arcsec: mu=27.28 mag/arcsec2.
- **1049 F158** (median star AB 17.70, n=133 bright stars in first bin): 4.4-6.6 arcsec: mu=27.74 mag/arcsec2; 13.2-17.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 33-44 arcsec: mu=28.46 mag/arcsec2; 82.5-110 arcsec: mu=27.28 mag/arcsec2.
- **1062 F087** (median star AB 18.41, n=3 bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 13.2-17.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 33-44 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 82.5-110 arcsec: mu=n/a (non-positive stack) mag/arcsec2.
- **1062 F106** (median star AB 18.31, n=5 bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 13.2-17.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 33-44 arcsec: mu=29.18 mag/arcsec2; 82.5-110 arcsec: mu=29.57 mag/arcsec2.
- **1062 F129** (median star AB 18.41, n=4 bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 13.2-17.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 33-44 arcsec: mu=32.70 mag/arcsec2; 82.5-110 arcsec: mu=27.42 mag/arcsec2.
- **1062 F158** (median star AB 18.14, n=4 bright stars in first bin): 4.4-6.6 arcsec: mu=28.70 mag/arcsec2; 13.2-17.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 33-44 arcsec: mu=28.19 mag/arcsec2; 82.5-110 arcsec: mu=26.79 mag/arcsec2.
- **1062 F184** (median star AB 18.17, n=22 bright stars in first bin): 4.4-6.6 arcsec: mu=29.83 mag/arcsec2; 13.2-17.6 arcsec: mu=29.40 mag/arcsec2; 33-44 arcsec: mu=27.73 mag/arcsec2; 82.5-110 arcsec: mu=27.00 mag/arcsec2.
- **Outer annuli are common-mode, not a smooth-wing detection.** The headline values at 13-110 arcsec are the frozen masked-mean estimator. The offset-centre control stack has the same order of mean level there (for 1049 F158: bright minus offset = -0.025 nJy/pix at 13.2-17.6 arcsec, +0.086 at 33-44 and -0.122 at 82.5-110; see stack_excess_over_offset.csv), and the bright median profile is at or below zero beyond about 7 arcsec. The outer mean level (about 0.2-0.6 nJy/pix) is therefore the mean of uncatalogued faint sources and other common-mode residuals in the annuli, not a measured smooth wing. The wing is detected in the mean and median profiles through about 6.6 arcsec; beyond about 30 arcsec the excess over offset is consistent with zero at the 0.1 nJy/pix level for the median kept star. The 1062 groups have only 3-22 kept stars each (1062 F062: 0 of 25 tested, all saturated) because their 307 s exposures saturate the bright sample; their per-detector stacks are tabulated with n_stars stated and are far weaker than the 1049 groups (83 and 133 kept stars).
- **Detector variation.** Per-detector stacks (median across the kept stars of that detector) at the same annuli:
- 1049 F158 4.4-6.6 arcsec: detector mu range 26.36 to 30.23 (median 27.27, 18 detectors)
- 1049 F158 13.2-17.6 arcsec: detector mu range 26.73 to 28.95 (median 27.45, 18 detectors)
- 1049 F158 33-44 arcsec: detector mu range 25.69 to 29.50 (median 27.34, 18 detectors)
- 1049 F158 82.5-110 arcsec: detector mu range 25.87 to 28.56 (median 27.18, 18 detectors)
- 1062 F158 4.4-6.6 arcsec: detector mu range 28.50 to 28.78 (median 28.62, 4 detectors)
- 1062 F158 13.2-17.6 arcsec: detector mu range n/a (non-positive stack) to n/a (non-positive stack) (median n/a (non-positive stack), 4 detectors)
- 1062 F158 33-44 arcsec: detector mu range 26.10 to 29.12 (median 27.69, 4 detectors)
- 1062 F158 82.5-110 arcsec: detector mu range 24.76 to 28.09 (median 26.80, 4 detectors)
- 1049 F062 4.4-6.6 arcsec: detector mu range 25.91 to 36.37 (median 26.45, 18 detectors)
- 1049 F062 13.2-17.6 arcsec: detector mu range 26.11 to 28.09 (median 27.13, 18 detectors)
- 1049 F062 33-44 arcsec: detector mu range 26.08 to 29.35 (median 27.17, 18 detectors)
- 1049 F062 82.5-110 arcsec: detector mu range 24.75 to 28.97 (median 26.81, 18 detectors)
  Full per-detector tables are attached; detector groups with few kept stars are tabulated with n_stars stated.
- **Fractional profile.** SB(r)/F_star (per arcsec2) is tabulated per program-filter in the attached pooled profile table; it is the quantity that transfers to a star of any brightness under the linearity checks below.
- **Where the wing limits faint detection.** For each program-filter, the radius at which the pooled wing mu (for the median kept star of that group) crosses 26, 27 and 28 mag/arcsec2:
- 1049_F062: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 2.68 / 3.36 / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- 1049_F158: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 3.32 / 4.57 / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- 1062_F087: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 2.16 / 2.59 / 4.90 arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- 1062_F106: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 2.38 / 3.62 / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- 1062_F129: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 2.50 / 3.08 / 3.74 arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- 1062_F158: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 2.94 / 3.62 / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- 1062_F184: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 3.01 / 3.73 / 4.91 arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
  Inside that radius the wing surface brightness of a typical kept bright star is brighter than the stated mu, so a faint source there must be detected against the wing as background; outside it the wing is fainter than that mu. The crossing radii scale with star flux through the fractional profile.
- **Controls.** (1) Faint stars (AB 20.5-22.0, same isolation/margin rules, 1 per exposure-detector) scaled per star by the group reference flux divided by their own flux: their scaled stack is plotted in the first figure and tabulated. (2) Offset centres shifting (+350,-350) pixels from each kept bright star, at least 60 pixels from any AB<20 source: the offset stack is shown in the controls figure and tabulated per annulus. (3) Quadrant sectors in annuli 2.2-6.6 arcsec (where the wing is detected): the median quadrant RMS deviation is 0.5194013419177474 aligned versus 0.5398489781495948 after a per-star random rotation, so no detector-frame quadrant concentration is seen beyond the rotated frame; the all-annuli version in summary.json is noise-dominated at large radius and is not used. (4) Odd/even exposure split halves are tabulated.
- **Saturation cost.** {"bright": {"n_tested": 762, "n_saturated": 413, "n_kept": 254}, "faint": {"n_tested": 251, "n_saturated": 12, "n_kept": 239}} Saturation rises steeply with brightness in these exposures, so the kept bright sample is weighted to its faint end; the fractional profile, not the raw surface brightness, is the transferable quantity.
- **Planted test.** A synthetic stamp with a known power-law wing, core and a constant 12-27 arcsec ring, with a masked corner patch, pushed through the identical profile function, is recovered with maximum fractional mean error 1.1e-08 over the 16 annuli (planted_proof.csv); this validates binning, masking and conversion arithmetic, not sensitivity. A median-column bug in an early version of the profile library was caught by this test and fixed before any real profile was measured (dated amendment in RULES.md).

## Inferred
The wing falls smoothly with radius through the detected annuli (to about 6.6 arcsec) in every program-filter group measured; no annulus is claimed as a separate halo component. Because the profile is measured per detector in single exposures, a search working in detector coordinates can use the attached per-detector table for its own detector and filter instead of a pooled coadd profile. The scaled-faint and offset controls bound how much of the outer profile could be background mis-estimation; the tabulated values, not this paragraph, carry the numbers.

## Confidence
Confidence comes from the planted arithmetic test, the flux-scaled faint stack, the offset stack, the rotated-quadrant comparison and the odd/even exposure split, all tabulated. Remaining systematics are neighbour masking at 8 pixels (faint uncatalogued sources remain in the mean), the image-median background (a very extended wing component common to the whole detector would be partly absorbed), and the saturation-weighted bright sample.

## Left out
- Radii beyond 110 arcsec, stars brighter than AB 16.0 (mostly saturated and excluded by the frozen rule), stars with a neighbour within 3 arcsec, extended sources, and stars within 1020 pixels of a detector edge.
- Programs and filters outside 1049 F062/F158 and 1062 F062/F087/F106/F129/F158/F184; dense bulge/LMC time series are not measured here.
- Offset (non-centred) ghosts: a centred radial profile dilutes them; the L3-coadd ghost census addresses ring-like bumps and is a pooled sanity reference only. No latent-image test applies: no individual source is claimed and no claim rests on a single date or visit. No known-object check applies for the same reason. Not checked: SIMBAD/NED/Gaia checks at individual star positions (not applicable to a calibration measurement; star identities are catalogue rows of the stated exposures).

## Open questions
- Whether per-detector differences at large radius repeat exposure to exposure at the level of the odd/even split, or are dominated by the particular stars in each group, is bounded by the attached split-half table.
- A fitted-model decomposition of the fractional profile per detector could compress the tables for pipeline use; the measured annuli are given here without a fitted model, by design.

## Reproduce
The attached code bundle contains the step-zero inventory, selection, planted test, gated L2 measurement, summary and figure scripts, this entry builder, the staging script, run_all.sh and the dated rules with its amendment. run_all.sh lists the commands in order (each step gated on machine load in the original environment: 1 worker, load<27 to start, threads=1). Raw L2/L4 files are not bundled; the scripts range-read only the needed blocks/catalogues from the public bucket and retain no large images. Output tables for every number in this entry are concatenated in the attached tables.txt; per-star profiles are rebuilt by the same scripts and kept in the project work folder to stay under the per-file size limit.
