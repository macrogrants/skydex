---
id: roman-1026-psf-halo-wing-profile-measurement
name: 'Roman program 1026 WFI PSF halo: single-exposure F146 bright-star wing radial profile to 110 arcsec'
short_description: 'Program 1026 F146 single-exposure PSF wing profile to 110 arcsec from L2 bright-star images'
claim: 'A frozen per-detector measurement of the Roman WFI bright-star PSF wing from single-exposure Level-2 detector images (program 1026, F146 only; 1 exposure, all 18 detectors; 7 unsaturated bright stars AB 16.0-18.5 with nearest neighbour beyond 3 arcsec and a full 110 arcsec stamp, 18 faint-star controls scaled by flux and 5 offset-centre controls, identical pipeline). The azimuthally averaged wing is reported as surface brightness mu(r) and as a fraction of the star flux per arcsec2 in 16 annuli from 0 to 110 arcsec, pooled over detectors and per detector, with neighbour-masked, background-subtracted pixels. Program 1026 has exactly one imaging exposure, so this is a cross-sectional stack within that exposure: epoch-to-epoch reproducibility is not feasible and is not claimed. No source candidate is claimed; this is the program-1026 single-exposure wing calibration, applying the frozen PR1061 per-detector method (programs 1049/1062) to program 1026 only.'
claim_type: measurement
status: candidate
kind: psf-halo-wing-profile-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-14'
viewer: figure
images:
  figure: findings/assets/roman-1026-psf-halo-wing-profile-measurement/fig_profile_filter.png
  figure_caption: 'Azimuthally averaged bright-star wing surface brightness for 1026 F146 pooled over detectors (mu_AB at left, fainter is larger; fractional profile at right). Crosses in the left panel are the flux-scaled faint-star control stack; annuli with a non-positive stack are absent from the mu and fractional panels and are tabulated as such.'
  cutouts:
  - src: findings/assets/roman-1026-psf-halo-wing-profile-measurement/fig_profile_detector.png
    label: 'Per-detector wing mu for 1026 F146 (left) and detector-to-detector scatter at 4.4-6.6 arcsec (right).'
  - src: findings/assets/roman-1026-psf-halo-wing-profile-measurement/fig_stamps.png
    label: 'Example bright-star stamp (log stretch, background-subtracted) with annuli at 4.4, 17.6 and 44 arcsec marked; first kept star (detector 3, AB 18.5), the only kept-star example stamp saved by the frozen measurement.'
  - src: findings/assets/roman-1026-psf-halo-wing-profile-measurement/fig_controls.png
    label: 'Controls: offset-centre stack (expect zero) and quadrant anisotropy aligned versus rotated in the inner annuli.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1026 F146 PSF halo wing profile (single exposure)
summary_rows:
- label: Sample
  value: '1 exposure (F146), 18 detectors; 7 bright stars kept in the pooled cross-sectional stack'
  dim: 'AB 16.0-18.5, S/N>20, neighbour >3 arcsec, 1020 pix margin, unsaturated core; at most 2 kept per detector in this one exposure; saturation counts in tables'
- label: Wing profile
  value: 'mu(r) and SB(r)/F_star in 16 annuli, 0-110 arcsec'
  dim: 'F146 pooled over detectors (headline) and per detector with n stated; masked mean per annulus, image background subtracted'
- label: Controls
  value: '18 flux-scaled faint stars, 5 offset centres, rotated-quadrant comparison'
  dim: 'offset stack and quadrant RMS in fig_controls.png; star-split (not epoch) in summary tables; epoch reproducibility not feasible with one exposure'
- label: Saturation cost
  value: 'bright tested 90, saturated 83, kept 7; faint tested 18, saturated 0, kept 18'
  dim: 'stars with a SATURATED DQ pixel within 2 arcsec of centre are excluded, by tested rank'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1026; data processed and served by the Roman Science Operations Center at STScI (MAST).'
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1026
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Bright-star wing surface brightness vs radius, 1026 F146 pooled over detectors
  plot:
    mode: line
    x_label: Radius (arcsec)
    y_label: Wing mu (AB mag/arcsec2)
    y_ref: 27.0
    series:
    - label: '1026 F146 bright-star wing'
      color: "#257de0"
      points:
      - [0.275, 18.355, 0.0]
      - [0.778, 22.357, 0.0]
      - [1.347, 23.781, 0.0]
      - [1.905, 24.748, 0.0]
      - [2.694, 26.335, 0.0]
      - [15.242, 28.065, 0.0]
      - [20.638, 27.233, 0.0]
      - [28.260, 27.066, 0.0]
      - [38.105, 25.753, 0.0]
      - [51.595, 25.622, 0.0]
      - [70.649, 26.310, 0.0]
      - [95.263, 25.563, 0.0]
reproduce:
  command: "sh findings/code/roman-1026-psf-halo-wing-profile-measurement/run_all.sh"
  files:
  - path: findings/code/roman-1026-psf-halo-wing-profile-measurement/run_all.sh
    label: "Gated pipeline in order (load gate wait at 40, never start at 48, one worker, step-zero through entry build)"
  - path: findings/code/roman-1026-psf-halo-wing-profile-measurement/gated_run.py
    label: "Load-gated launcher (wait while 1-min load >= 40, never start at >= 48, one worker)"
  - path: findings/code/roman-1026-psf-halo-wing-profile-measurement/00_stepzero.py
    label: "Frozen exposure plan and catalogue-count inventory only (no pixel profiles)"
  - path: findings/code/roman-1026-psf-halo-wing-profile-measurement/01_select.py
    label: "Frozen bright-star test list and faint controls from own L4 slim catalogues"
  - path: findings/code/roman-1026-psf-halo-wing-profile-measurement/02_planted.py
    label: "Planted synthetic wing and ring stamp through the identical profile function"
  - path: findings/code/roman-1026-psf-halo-wing-profile-measurement/03_measure.py
    label: "Frozen gated L2 measurement (range reads, saturation exclusion, offset controls)"
  - path: findings/code/roman-1026-psf-halo-wing-profile-measurement/04_summary.py
    label: "Pooled and per-detector stacks, fractional profile, cross-sectional star split (not epoch), saturation counts"
  - path: findings/code/roman-1026-psf-halo-wing-profile-measurement/04b_excess.py
    label: "Bright-minus-offset excess, inner-annulus quadrant RMS, inner-only wing radii"
  - path: findings/code/roman-1026-psf-halo-wing-profile-measurement/05_figures.py
    label: "Initial profile, detector, stamp and control figures"
  - path: findings/code/roman-1026-psf-halo-wing-profile-measurement/05b_figfix.py
    label: "Regenerated profile and controls figures (mean, median, offset, scaled faint)"
  - path: findings/code/roman-1026-psf-halo-wing-profile-measurement/05c_figstamps.py
    label: "Example bright-star stamp figure, downsampled for the image size limit"
  - path: findings/code/roman-1026-psf-halo-wing-profile-measurement/05d_figdet.py
    label: "Regenerated per-detector figure (positive stacks only)"
  - path: findings/code/roman-1026-psf-halo-wing-profile-measurement/06_make_entry.py
    label: "This entry and the concatenated tables bundle, numbers read from measured tables"
  - path: findings/code/roman-1026-psf-halo-wing-profile-measurement/calio.py
    label: "HTTP range reader for L2 data and DQ blocks from the public bucket"
  - path: findings/code/roman-1026-psf-halo-wing-profile-measurement/profilelib.py
    label: "Frozen radial profile function (annuli, masked mean and median, quadrants)"
  - path: findings/assets/roman-1026-psf-halo-wing-profile-measurement/fig_profile_filter.png
    label: "Bright-star wing surface brightness and fractional profile for 1026 F146 pooled, with scaled faint control"
  - path: findings/assets/roman-1026-psf-halo-wing-profile-measurement/fig_profile_detector.png
    label: "Per-detector wing mu for 1026 F146 and detector scatter at 4.4-6.6 arcsec"
  - path: findings/assets/roman-1026-psf-halo-wing-profile-measurement/fig_stamps.png
    label: "Example bright-star stamps with annuli marked"
  - path: findings/assets/roman-1026-psf-halo-wing-profile-measurement/fig_controls.png
    label: "Offset-centre control stack and quadrant anisotropy aligned versus rotated"
  - path: findings/code/roman-1026-psf-halo-wing-profile-measurement/tables.txt
    label: "Pooled and per-detector profiles, excess over offset, detector scatter, split halves, planted proof and summaries"
  - path: findings/code/roman-1026-psf-halo-wing-profile-measurement/RULES.md
    label: "Frozen dated rules for program 1026 (2026-12-14), written before any 1026 pixel statistic; epoch controls stated not feasible for the single exposure"
  data_inputs: 'Public Roman bucket L2 _cal.asdf data/dq blocks and L4 _cat.parquet catalogues for program 1026 (anonymous read-only, range reads); exposure index in the project repository. Frozen rules dated 2026-12-14 in the bundle, written before any 1026 pixel statistic; estimator, annuli and controls identical to the frozen PR1061 per-detector method.'
---

## Evidence
The measurement uses single-exposure Level-2 detector images (data and DQ blocks read by HTTP range requests), not L3 coadds, so every profile is attributable to one detector and one filter. Stars come from the Level-4 catalogues of the same exposures. The dated rules (2026-12-14, attached) were frozen before any 1026 catalogue statistic or L2 pixel profile was measured; a step-zero catalogue inventory (counts only) confirmed the exposure plan. Program 1026 has exactly one imaging exposure in the index, so the exposure plan is that exposure on all 18 detectors and no exposure subsampling or epoch pairing is possible. Primary stars are unsaturated bright stars (AB 16.0-18.5 from psf_flux, S/N>20, not extended, nearest catalogue neighbour beyond 3 arcsec, at least 1020 pixels from every detector edge so a full 110 arcsec radius stamp fits), at most 2 kept per exposure-detector in a fixed (x,y) test order with at most 5 tested; a star is excluded if any pixel within 2 arcsec of its centre carries the DQ SATURATED bit. Pixels within 8 pixels of any other catalogue source are masked, as are non-finite and DO_NOT_USE/SATURATED DQ pixels. The per-image background is the median of good, source-unmasked pixels sampled every fourth pixel, subtracted before profiling; the outer annulus is not subtracted. Because there is only one exposure, the stack is cross-sectional (the kept stars and the detectors with kept stars within that one exposure: 7 kept bright stars in 6 of the 18 detectors), not a time-averaged or epoch-replicated measurement. Annuli are in pixels [0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000] (0.11 arcsec/pixel). The estimator per annulus is the masked mean (the azimuthal average); the masked median is tabulated as a diagnostic.

## Measured
- **1026 F146** (median star AB 18.46, n=7 bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 13.2-17.6 arcsec: mu=28.07 mag/arcsec2; 33-44 arcsec: mu=25.75 mag/arcsec2; 82.5-110 arcsec: mu=25.56 mag/arcsec2.
- **Outer annuli: read the excess over offset, not the raw mean level.** The headline values at 13-110 arcsec are the frozen masked-mean estimator. Bright-minus-offset excess (nJy/pix, median-of-stars stacks):
  1026 F146 bright-minus-offset excess (nJy/pix): 13.2-17.6 arcsec: -0.095; 33-44 arcsec: -0.566; 82.5-110 arcsec: +1.580.
  The largest absolute excess at 13.2-110 arcsec across filters is 1.580 nJy/pix, and the bright median stack at annuli from 8.8 arcsec outward is at or below zero in 6 of 8 filter-annuli (tabulated in stack_pooled_median.csv). Outer mean level shared with the offset control is therefore not claimed here as a smooth wing; only the tabulated excess over offset supports a wing statement at large radius, and the wing-crossing radii below are searched only in annuli up to 6.6 arcsec. Per-group saturation and kept counts:
- 1026_F146: tested 90, saturated-excluded 83, kept 7.
- **Detector variation.** Per-detector stacks (median across the kept stars of that detector) at the same annuli:
- 1026 F146 4.4-6.6 arcsec: detector mu range 24.31 to 28.51 (median 27.17, 6 detectors)
- 1026 F146 13.2-17.6 arcsec: detector mu range 25.10 to 26.57 (median 26.46, 6 detectors)
- 1026 F146 33-44 arcsec: detector mu range 24.09 to 26.81 (median 24.97, 6 detectors)
- 1026 F146 82.5-110 arcsec: detector mu range 24.16 to 26.52 (median 25.67, 6 detectors)
  Full per-detector tables are attached; detector groups with few kept stars are tabulated with n_stars stated, and the 12 detectors with no kept bright star contribute no per-detector stack (only 6 detectors appear in the detector-scatter table).
- **Fractional profile.** SB(r)/F_star (per arcsec2) is tabulated per filter in the attached pooled profile table; it is the quantity that transfers to a star of any brightness under the linearity checks below.
- **Where the wing limits faint detection.** For each filter, the radius at which the pooled excess-over-offset wing mu (for the median kept star of that group) crosses 26, 27 and 28 mag/arcsec2:
- 1026_F146: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 2.69 / 3.56 / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
  Inside that radius the wing surface brightness of a typical kept bright star is brighter than the stated mu, so a faint source there must be detected against the wing as background; outside it the wing is fainter than that mu. The crossing radii scale with star flux through the fractional profile.
- **Controls.** (1) Faint stars (AB 20.5-22.0, same isolation/margin rules, 1 per exposure-detector) scaled per star by the group reference flux divided by their own flux: their scaled stack is plotted in the first figure and tabulated. (2) Offset centres shifting (+350,-350) pixels from each kept bright star, at least 60 pixels from any AB<20 source: the offset stack is shown in the controls figure and tabulated per annulus, and control annuli at 13.2-17.6, 33-44 and 82.5-110 arcsec are reported as the excess table above. (3) Quadrant sectors in the frozen inner annuli 2.2-6.6 arcsec: the median quadrant RMS deviation is 0.6076949453600187 aligned versus 0.5459497113136663 after a per-star random rotation, so no detector-frame quadrant concentration is seen beyond the rotated frame; the all-annuli version in summary.json is noise-dominated at large radius and is not used. (4) Split halves: an odd/even EXPOSURE split is NOT FEASIBLE for program 1026 (exactly one exposure, one filter, one date), and no epoch reproducibility is claimed or implied anywhere in this entry. The frozen substitute is a cross-sectional star split: kept bright stars of the pooled F146 stack, in profile order, are divided by order parity into two halves whose median profiles are tabulated per annulus (split_half.csv). That tests whether the stack is driven by a subset of stars; it does not test epoch-to-epoch stability, which remains unmeasured and unbounded by this dataset.
- **Saturation cost.** bright tested 90, saturated 83, kept 7; faint tested 18, saturated 0, kept 18. Saturation rises steeply with brightness in these exposures, so the kept bright sample is weighted to its faint end; the fractional profile, not the raw surface brightness, is the transferable quantity.
- **Planted test.** A synthetic stamp with a known power-law wing, core and a constant 12-27 arcsec ring, with a masked corner patch, pushed through the identical profile function, is recovered with maximum fractional mean error 1.073e-08 over the 16 annuli (planted_proof.csv); this validates binning, masking and conversion arithmetic, not sensitivity.

## Inferred
The wing is reported only through the measured annuli and the excess-over-offset table; no annulus is claimed as a separate halo component. Because the profile is measured per detector in single exposures, a search working in detector coordinates for program 1026 F146 can use the attached per-detector table for its own detector, while remembering that each per-detector stack here rests on at most 2 kept stars from the single exposure. The scaled-faint and offset controls bound how much of the outer profile could be background mis-estimation; the tabulated values, not this paragraph, carry the numbers.

## Confidence
Confidence comes from the planted arithmetic test, the flux-scaled faint stack, the offset stack, the rotated-quadrant comparison and the cross-sectional star split, all tabulated. Epoch-to-epoch reproducibility is explicitly not among the checks: with one exposure it cannot be run, and the star split must not be read as a substitute for it. Remaining systematics are neighbour masking at 8 pixels (faint uncatalogued sources remain in the mean), the image-median background (a very extended wing component common to the whole detector would be partly absorbed), and the saturation-weighted bright sample.

## Left out
- Radii beyond 110 arcsec, stars brighter than AB 16.0 (mostly saturated and excluded by the frozen rule), stars with a neighbour within 3 arcsec, extended sources, and stars within 1020 pixels of a detector edge.
- Every other program and every other filter: program 1026 contributes exactly one imaging exposure (F146) to this measurement, and no other program exposure is pooled in as a second epoch. PR1061 measured programs 1049 and 1062 with the identical method, and the wave-40 per-program adaptations measure their own programs; those numbers are not reused or re-measured here.
- Offset (non-centred) ghosts: a centred radial profile dilutes them; the L3-coadd ghost census addresses ring-like bumps and is a pooled sanity reference only. No latent-image (predecessor-exposure) test can be run inside program 1026, because there is no preceding 1026 exposure on these detectors; no individual source is claimed, so no source rests on that test, and a latent left by an earlier exposure of another program on the same detector remains an unexcluded limit on the single-exposure stack, stated here rather than recorded as a pass. No known-object check applies to a calibration measurement with no source claimed. Not checked: SIMBAD/NED/Gaia checks at individual star positions (not applicable to a calibration measurement; star identities are catalogue rows of the stated exposures).

## Open questions
- Whether per-detector differences at large radius repeat exposure to exposure cannot be tested with one exposure; within this exposure they are bounded only by the per-detector n values and the cross-sectional star-split table, and a second 1026 epoch (which does not exist in this release) would be needed for any epoch statement.
- A fitted-model decomposition of the fractional profile per detector could compress the tables for pipeline use; the measured annuli are given here without a fitted model, by design.

## Reproduce
The attached code bundle contains the step-zero inventory, selection, planted test, gated L2 measurement, summary and figure scripts, this entry builder, the staging script, run_all.sh and the dated rules. run_all.sh lists the commands in order (each step gated on machine load in the original environment: 1 worker, wait while load >= 40 and never start at >= 48, threads=1). Raw L2/L4 files are not bundled; the scripts range-read only the needed blocks/catalogues from the public bucket and retain no large images. Output tables for every number in this entry are concatenated in the attached tables.txt; per-star profiles are rebuilt by the same scripts and kept in the project work folder to stay under the per-file size limit.
