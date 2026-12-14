---
id: roman-1007-psf-halo-wing-profile-measurement
name: 'Roman program 1007 WFI PSF halo: per-detector bright-star wing radial profiles to 110 arcsec'
short_description: 'Per-detector, per-filter PSF wing profiles to 110 arcsec from L2 images in program 1007'
claim: 'Frozen per-detector measurement of the Roman WFI bright-star PSF wing in commissioning program 1007 from single-exposure Level-2 detector images (32 exposures in the frozen subsample: 8 imaging filters F062/F087/F106/F129/F146/F158/F184/F213, visit indices 0/5/11/16 of 17 per filter, repeat 2, all 18 detectors; 1089 unsaturated bright stars AB 16.0-18.5 with nearest neighbour beyond 3 arcsec and a full 110 arcsec stamp, 563 faint-star controls scaled by flux and 514 offset-centre controls, identical pipeline). The azimuthally averaged wing is reported as surface brightness mu(r) and as a fraction of the star flux per arcsec2 in 16 annuli from 0 to 110 arcsec, per filter and detector, with neighbour-masked, background-subtracted pixels. No source candidate is claimed; this is the program-1007 counterpart, by the identical frozen method, to the per-detector L2 wing measurement on programs 1049/1062 (PR1061), and it does not re-measure those programs.'
claim_type: measurement
status: candidate
kind: psf-halo-wing-profile-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-14'
viewer: figure
images:
  figure: findings/assets/roman-1007-psf-halo-wing-profile-measurement/fig_profile_filter.png
  figure_caption: 'Azimuthally averaged bright-star wing surface brightness per filter (mu_AB at left, fainter is larger; fractional profile at right). Mean solid, median dotted, offset open circles, flux-scaled faint control crosses.'
  cutouts:
  - src: findings/assets/roman-1007-psf-halo-wing-profile-measurement/fig_profile_detector.png
    label: 'Per-detector wing mu for the frozen showcase filter F158 (left) and detector-to-detector scatter by filter at 4.4-6.6 arcsec (right).'
  - src: findings/assets/roman-1007-psf-halo-wing-profile-measurement/fig_stamps.png
    label: 'Example bright-star stamps (log stretch, background-subtracted, display-binned) with annuli at 4.4, 17.6 and 44 arcsec marked; one per filter, first kept star.'
  - src: findings/assets/roman-1007-psf-halo-wing-profile-measurement/fig_controls.png
    label: 'Controls: offset-centre stack per filter (expect zero after image background) and quadrant anisotropy aligned versus rotated in annuli 2.2-6.6 arcsec.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI commissioning program 1007 PSF halo wing profile measurement
summary_rows:
- label: Sample
  value: '32 exposures (frozen subsample), 8 filters x 18 detectors; 1089 bright stars kept'
  dim: 'AB 16.0-18.5, S/N>20, neighbour >3 arcsec, 1020 pix margin, unsaturated core; per-filter kept counts in Measured'
- label: Wing profile
  value: 'mu(r) and SB(r)/F_star in 16 annuli, 0-110 arcsec'
  dim: 'per filter and detector; masked mean per annulus, image background subtracted'
- label: Controls
  value: '563 flux-scaled faint stars, 514 offset centres, rotated-quadrant comparison'
  dim: 'offset stack and quadrant RMS in fig_controls.png and summary tables'
- label: Saturation cost
  value: '1007_F062: 139 kept of 360 tested (134 saturated-excluded); 1007_F087: 142 kept of 360 tested (82 saturated-excluded); 1007_F106: 143 kept of 360 tested (87 saturated-excluded); 1007_F129: 143 kept of 360 tested (89 saturated-excluded); 1007_F146: 92 kept of 360 tested (248 saturated-excluded); 1007_F158: 142 kept of 360 tested (77 saturated-excluded); 1007_F184: 144 kept of 360 tested (14 saturated-excluded); 1007_F213: 144 kept of 360 tested (11 saturated-excluded)'
  dim: 'stars with a SATURATED DQ pixel within 2 arcsec of centre are excluded, by tested rank'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1007; data processed and served by the Roman Science Operations Center at STScI (MAST).'
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1007
  release: First public commissioning release (anonymous public bucket)
viewer_data:
  export_pill: Bright-star wing surface brightness vs radius, 1007 F158 pooled over detectors
  plot:
    mode: line
    x_label: Radius (arcsec)
    y_label: Wing mu (AB mag/arcsec2)
    y_ref: 27.0
    series:
    - label: '1007 F158 bright-star wing'
      color: "#257de0"
      points:
      - [0.275, 17.686, 0.0]
      - [0.778, 21.619, 0.0]
      - [1.347, 22.957, 0.0]
      - [1.905, 23.887, 0.0]
      - [2.694, 25.116, 0.0]
      - [3.811, 27.324, 0.0]
      - [5.389, 27.611, 0.0]
      - [10.778, 28.233, 0.0]
      - [15.242, 27.121, 0.0]
      - [20.638, 26.247, 0.0]
      - [28.260, 25.938, 0.0]
      - [38.105, 25.848, 0.0]
      - [51.595, 25.318, 0.0]
      - [70.649, 25.096, 0.0]
      - [95.263, 24.891, 0.0]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the tables from the public bucket L2/L4 products (range-request reads, no large files retained).'
  files:
    - path: findings/code/roman-1007-psf-halo-wing-profile-measurement/RULES.md
      label: 'Frozen rules dated 2026-12-14 before any program-1007 L2 pixel profile including the frozen subsample, estimator, gates and controls'
    - path: findings/code/roman-1007-psf-halo-wing-profile-measurement/run_all.sh
      label: 'Pipeline commands in order, each step through the gated launcher'
    - path: findings/code/roman-1007-psf-halo-wing-profile-measurement/gated_run.py
      label: 'Load-gated launcher, starts only while 1-min load is below 40 and never at 48 or above, 1 worker, nice 19 ionice 3, thread vars 1'
    - path: findings/code/roman-1007-psf-halo-wing-profile-measurement/00_stepzero.py
      label: 'Step-zero inventory, frozen subsample selection from the read-only persistence inventory and L4 slim fetch with catalogue counts only'
    - path: findings/code/roman-1007-psf-halo-wing-profile-measurement/01_select.py
      label: 'Frozen bright and faint target selection from slim catalogues, no pixels'
    - path: findings/code/roman-1007-psf-halo-wing-profile-measurement/02_planted.py
      label: 'Planted synthetic wing and ring stamp through the identical profile function'
    - path: findings/code/roman-1007-psf-halo-wing-profile-measurement/03_measure.py
      label: 'Gated L2 range-read measurement per star with saturation exclusion, neighbour masks, faint and offset controls'
    - path: findings/code/roman-1007-psf-halo-wing-profile-measurement/04_summary.py
      label: 'Per-filter and per-detector stacks, fractional profile, detector scatter and odd-even split'
    - path: findings/code/roman-1007-psf-halo-wing-profile-measurement/04b_excess.py
      label: 'Bright-minus-offset excess, inner-annulus quadrant comparison and inner wing-crossing radii'
    - path: findings/code/roman-1007-psf-halo-wing-profile-measurement/05_figures.py
      label: 'Figures, first versions of profile, detector, stamp and control panels'
    - path: findings/code/roman-1007-psf-halo-wing-profile-measurement/05b_figfix.py
      label: 'Regenerated profile and controls figures with mean median offset and scaled-faint overlays'
    - path: findings/code/roman-1007-psf-halo-wing-profile-measurement/05c_figstamps.py
      label: 'Regenerated example-stamp figure, display-binned and quantized under 150 KB'
    - path: findings/code/roman-1007-psf-halo-wing-profile-measurement/05d_figdet.py
      label: 'Regenerated per-detector figure for the frozen showcase filter F158'
    - path: findings/code/roman-1007-psf-halo-wing-profile-measurement/06_make_entry.py
      label: 'This entry generator, all numbers read from pipeline outputs'
    - path: findings/code/roman-1007-psf-halo-wing-profile-measurement/calio.py
      label: 'HTTP range-read helper for public-bucket L2 cal ASDF blocks, copied read-only from the PR1061 pipeline'
    - path: findings/code/roman-1007-psf-halo-wing-profile-measurement/profilelib.py
      label: 'Annular profile function, copied read-only from the PR1061 pipeline'
    - path: findings/code/roman-1007-psf-halo-wing-profile-measurement/tables.txt
      label: 'Concatenated output tables for every number in this entry'
    - path: findings/assets/roman-1007-psf-halo-wing-profile-measurement/fig_profile_filter.png
      label: 'Bright-star wing surface brightness and fractional profile per filter with controls'
    - path: findings/assets/roman-1007-psf-halo-wing-profile-measurement/fig_profile_detector.png
      label: 'Per-detector wing mu for F158 and detector scatter by filter'
    - path: findings/assets/roman-1007-psf-halo-wing-profile-measurement/fig_stamps.png
      label: 'Example bright-star stamps with annuli marked, one per filter'
    - path: findings/assets/roman-1007-psf-halo-wing-profile-measurement/fig_controls.png
      label: 'Offset-centre control stacks and quadrant anisotropy aligned versus rotated'
  data_inputs: 'Public Roman bucket program 1007 L2 _cal.asdf data/dq blocks and L4 _cat.parquet catalogues (anonymous read-only); the metadata-only exposure inventory work/muse_1007persistence/exposures_1007_full.csv (544 exposures) read read-only for the frozen subsample selection; no pixel values from that inventory are reused'
---

## Evidence
The measurement uses single-exposure Level-2 detector images (data and DQ blocks read by HTTP range requests), not L3 coadds, so every profile is attributable to one detector and one filter. Stars come from the Level-4 catalogues of the same exposures. The dated rules (2026-12-14, attached) were frozen before any L2 pixel profile was measured for this task; a step-zero catalogue inventory (counts only) sized the sample. The frozen subsample is deterministic: from the metadata-only program-1007 exposure inventory (544 exposures, 17 visits per filter, 4 repeats per visit, single night 2026-11-14/15), per filter the visits in chronological order at indices 0, 5, 11, 16, repeat 2 only: 32 exposures (8 filters F062/F087/F106/F129/F146/F158/F184/F213) by 18 detectors = 576 detector images. This is a subset of the exposure selection frozen for the program-1007 sky-flat measurement (same four visit indices, which also used repeat 3); no exposure was dropped after seeing pixel results. Primary stars are unsaturated bright stars (AB 16.0-18.5 from psf_flux, S/N>20, not extended, nearest catalogue neighbour beyond 3 arcsec, at least 1020 pixels from every detector edge so a full 110 arcsec radius stamp fits), at most 2 kept per exposure-detector in a fixed (x,y) test order with at most 5 tested; a star is excluded if any pixel within 2 arcsec of its centre carries the DQ SATURATED bit. Pixels within 8 pixels of any other catalogue source are masked, as are non-finite and DO_NOT_USE/SATURATED DQ pixels. The per-image background is the median of good, source-unmasked pixels sampled every fourth pixel, subtracted before profiling; the outer annulus is not subtracted. Annuli are in pixels [0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000] (0.11 arcsec/pixel). The estimator per annulus is the masked mean (the azimuthal average); the masked median is tabulated as a diagnostic. The estimator, gates and controls are identical to the frozen PR1061 method, with the bright-minus-offset excess and inner-annulus quadrant comparison frozen here as headline reporting before any program-1007 pixel result (the lessons of PR1061, not a post hoc change).

## Measured
- **1007 F062** (median star AB 17.93, n=139 bright stars in bin 0): 4.4-6.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 13.2-17.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 33-44 arcsec: mu=29.00 mag/arcsec2; 82.5-110 arcsec: mu=26.14 mag/arcsec2.
- **1007 F087** (median star AB 17.75, n=142 bright stars in bin 0): 4.4-6.6 arcsec: mu=29.86 mag/arcsec2; 13.2-17.6 arcsec: mu=29.10 mag/arcsec2; 33-44 arcsec: mu=26.72 mag/arcsec2; 82.5-110 arcsec: mu=25.50 mag/arcsec2.
- **1007 F106** (median star AB 17.79, n=143 bright stars in bin 0): 4.4-6.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 13.2-17.6 arcsec: mu=28.09 mag/arcsec2; 33-44 arcsec: mu=26.59 mag/arcsec2; 82.5-110 arcsec: mu=25.12 mag/arcsec2.
- **1007 F129** (median star AB 17.82, n=143 bright stars in bin 0): 4.4-6.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 13.2-17.6 arcsec: mu=27.91 mag/arcsec2; 33-44 arcsec: mu=26.13 mag/arcsec2; 82.5-110 arcsec: mu=24.99 mag/arcsec2.
- **1007 F146** (median star AB 18.19, n=92 bright stars in bin 0): 4.4-6.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 13.2-17.6 arcsec: mu=26.70 mag/arcsec2; 33-44 arcsec: mu=25.21 mag/arcsec2; 82.5-110 arcsec: mu=24.60 mag/arcsec2.
- **1007 F158** (median star AB 17.77, n=142 bright stars in bin 0): 4.4-6.6 arcsec: mu=27.61 mag/arcsec2; 13.2-17.6 arcsec: mu=27.12 mag/arcsec2; 33-44 arcsec: mu=25.85 mag/arcsec2; 82.5-110 arcsec: mu=24.89 mag/arcsec2.
- **1007 F184** (median star AB 17.59, n=144 bright stars in bin 0): 4.4-6.6 arcsec: mu=28.36 mag/arcsec2; 13.2-17.6 arcsec: mu=26.79 mag/arcsec2; 33-44 arcsec: mu=26.21 mag/arcsec2; 82.5-110 arcsec: mu=25.00 mag/arcsec2.
- **1007 F213** (median star AB 17.70, n=144 bright stars in bin 0): 4.4-6.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 13.2-17.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 33-44 arcsec: mu=26.53 mag/arcsec2; 82.5-110 arcsec: mu=25.27 mag/arcsec2.
- **Outer annuli are common-mode unless the excess over offset says otherwise.** The headline values at 13-110 arcsec are the frozen masked-mean estimator. For the frozen showcase filter F158 the bright-minus-offset excess over offset is: 13.2-17.6 arcsec: bright +0.623, offset -0.050, bright-minus-offset +0.673 nJy/pix; 33-44 arcsec: bright +2.011, offset +1.470, bright-minus-offset +0.541 nJy/pix; 82.5-110 arcsec: bright +4.857, offset +4.926, bright-minus-offset -0.069 nJy/pix (stack_excess_over_offset.csv, all filters). Where the offset stack matches the bright stack at large radius, the outer mean level is the mean of uncatalogued faint sources and other common-mode residuals in the annuli, not a measured smooth wing; only the excess over offset is quoted as a wing excess, and the bright median profile is tabulated alongside the mean for every annulus. Per-filter kept/tested/saturated counts: 1007_F062: 139 kept of 360 tested (134 saturated-excluded); 1007_F087: 142 kept of 360 tested (82 saturated-excluded); 1007_F106: 143 kept of 360 tested (87 saturated-excluded); 1007_F129: 143 kept of 360 tested (89 saturated-excluded); 1007_F146: 92 kept of 360 tested (248 saturated-excluded); 1007_F158: 142 kept of 360 tested (77 saturated-excluded); 1007_F184: 144 kept of 360 tested (14 saturated-excluded); 1007_F213: 144 kept of 360 tested (11 saturated-excluded).
- **Detector variation.** Per-detector stacks (median across the kept stars of that detector) at the same annuli:
- 1007 F062 4.4-6.6 arcsec: detector mu range 27.09 to 28.18 (median 27.27, 18 detectors)
- 1007 F062 13.2-17.6 arcsec: detector mu range 26.80 to 28.77 (median 27.07, 18 detectors)
- 1007 F062 33-44 arcsec: detector mu range 25.45 to 31.70 (median 27.54, 18 detectors)
- 1007 F062 82.5-110 arcsec: detector mu range 24.96 to 27.85 (median 25.99, 18 detectors)
- 1007 F087 4.4-6.6 arcsec: detector mu range 25.94 to 30.87 (median 27.51, 18 detectors)
- 1007 F087 13.2-17.6 arcsec: detector mu range 25.96 to 29.15 (median 27.26, 18 detectors)
- 1007 F087 33-44 arcsec: detector mu range 25.11 to 28.14 (median 26.94, 18 detectors)
- 1007 F087 82.5-110 arcsec: detector mu range 23.17 to 27.38 (median 25.59, 18 detectors)
- 1007 F106 4.4-6.6 arcsec: detector mu range 26.06 to 28.84 (median 27.59, 18 detectors)
- 1007 F106 13.2-17.6 arcsec: detector mu range 25.35 to 28.33 (median 26.79, 18 detectors)
- 1007 F106 33-44 arcsec: detector mu range 24.10 to 30.15 (median 26.68, 18 detectors)
- 1007 F106 82.5-110 arcsec: detector mu range 23.58 to 25.89 (median 25.23, 18 detectors)
- 1007 F129 4.4-6.6 arcsec: detector mu range 25.20 to 27.71 (median 26.41, 18 detectors)
- 1007 F129 13.2-17.6 arcsec: detector mu range 24.43 to 29.62 (median 25.80, 18 detectors)
- 1007 F129 33-44 arcsec: detector mu range 24.25 to 29.64 (median 26.18, 18 detectors)
- 1007 F129 82.5-110 arcsec: detector mu range 23.53 to 26.00 (median 25.05, 18 detectors)
- 1007 F146 4.4-6.6 arcsec: detector mu range 26.72 to 29.04 (median 27.25, 18 detectors)
- 1007 F146 13.2-17.6 arcsec: detector mu range 24.27 to 28.42 (median 26.57, 18 detectors)
- 1007 F146 33-44 arcsec: detector mu range 24.37 to 26.91 (median 25.18, 18 detectors)
- 1007 F146 82.5-110 arcsec: detector mu range 23.30 to 26.21 (median 24.62, 18 detectors)
- 1007 F158 4.4-6.6 arcsec: detector mu range 24.94 to 32.15 (median 25.77, 18 detectors)
- 1007 F158 13.2-17.6 arcsec: detector mu range 24.96 to 28.43 (median 25.84, 18 detectors)
- 1007 F158 33-44 arcsec: detector mu range 24.16 to 27.82 (median 25.85, 18 detectors)
- 1007 F158 82.5-110 arcsec: detector mu range 23.75 to 25.92 (median 24.97, 18 detectors)
- 1007 F184 4.4-6.6 arcsec: detector mu range 25.93 to 28.38 (median 26.77, 18 detectors)
- 1007 F184 13.2-17.6 arcsec: detector mu range 24.40 to 27.50 (median 25.85, 18 detectors)
- 1007 F184 33-44 arcsec: detector mu range 23.84 to 28.18 (median 25.95, 18 detectors)
- 1007 F184 82.5-110 arcsec: detector mu range 23.90 to 26.05 (median 25.17, 18 detectors)
- 1007 F213 4.4-6.6 arcsec: detector mu range 24.99 to 26.21 (median 25.55, 18 detectors)
- 1007 F213 13.2-17.6 arcsec: detector mu range 24.18 to 29.51 (median 25.67, 18 detectors)
- 1007 F213 33-44 arcsec: detector mu range 23.63 to 27.18 (median 25.97, 18 detectors)
- 1007 F213 82.5-110 arcsec: detector mu range 24.36 to 26.40 (median 25.13, 18 detectors)
  Full per-detector tables are attached; detector groups with few kept stars are tabulated with n_stars stated.
- **Fractional profile.** SB(r)/F_star (per arcsec2) is tabulated per filter in the attached pooled profile table; it is the quantity that transfers to a star of any brightness under the linearity checks below.
- **Where the wing limits faint detection.** For each filter, the radius at which the excess-over-offset wing mu (for the median kept star of that group) crosses 26, 27 and 28 mag/arcsec2:
- 1007_F062: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 2.46 / 3.90 / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- 1007_F087: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 3.02 / None / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- 1007_F106: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 3.05 / 4.82 / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- 1007_F129: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 3.35 / None / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- 1007_F146: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 3.05 / None / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- 1007_F158: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 5.12 / None / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- 1007_F184: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at None / None / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- 1007_F213: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 5.31 / None / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
  Inside that radius the wing surface brightness of a typical kept bright star is brighter than the stated mu, so a faint source there must be detected against the wing as background; outside it the wing is fainter than that mu. The crossing radii scale with star flux through the fractional profile.
- **Controls.** (1) Faint stars (AB 20.5-22.0, same isolation/margin rules, 1 per exposure-detector) scaled per star by the group reference flux divided by their own flux: their scaled stack is plotted in the first figure and tabulated. (2) Offset centres shifting (+350,-350) pixels from each kept bright star, at least 60 pixels from any AB<20 source: the offset stack is shown in the controls figure and tabulated per annulus. (3) Quadrant sectors in annuli 2.2-6.6 arcsec (where the wing is detected): the median quadrant RMS deviation is 0.9748854919078056 aligned versus 0.9705163980092595 after a per-star random rotation (seed 20261214), so no detector-frame quadrant concentration is seen beyond the rotated frame; the all-annuli version in summary.json is noise-dominated at large radius and is not used. (4) Odd/even exposure split halves are tabulated.
- **Saturation cost.** {"bright": {"n_tested": 2880, "n_saturated": 742, "n_kept": 1089}, "faint": {"n_tested": 576, "n_saturated": 13, "n_kept": 563}} Saturation rises steeply with brightness, so the kept bright sample is weighted to its faint end; the fractional profile, not the raw surface brightness, is the transferable quantity. Per-filter counts are in tables.txt.
- **Planted test.** A synthetic stamp with a known power-law wing, core and a constant 12-27 arcsec ring, with a masked corner patch, pushed through the identical profile function, is recovered with maximum fractional mean error 1.073e-08 over the 16 annuli (planted_proof.csv); this validates binning, masking and conversion arithmetic, not sensitivity.

## Inferred
The wing falls smoothly with radius through the detected inner annuli in every filter group measured; no annulus is claimed as a separate halo component, and no outer annulus is claimed as a smooth wing where the offset control matches it. Because the profile is measured per detector in single exposures, a search working in detector coordinates can use the attached per-detector table for its own detector and filter instead of a pooled profile. The scaled-faint and offset controls bound how much of the outer profile could be background mis-estimation; the tabulated values, not this paragraph, carry the numbers. Program 1007 is a single night (2026-11-14/15) with a small roll range, so this is a within-night measurement for this program only; no cross-epoch stability claim is made.

## Confidence
Confidence comes from the planted arithmetic test, the flux-scaled faint stack, the offset stack, the rotated-quadrant comparison and the odd/even exposure split, all tabulated. Remaining systematics are neighbour masking at 8 pixels (faint uncatalogued sources remain in the mean), the image-median background (a very extended wing component common to the whole detector would be partly absorbed), and the saturation-weighted bright sample.

## Left out
- Radii beyond 110 arcsec, stars brighter than AB 16.0 (mostly saturated and excluded by the frozen rule), stars with a neighbour within 3 arcsec, extended sources, and stars within 1020 pixels of a detector edge.
- The remaining program-1007 exposures outside the frozen subsample (visit indices other than 0/5/11/16 and repeats other than 2), and all other programs; the 1049/1062 wing profiles of PR1061 are quoted as the method source, not re-measured.
- Offset (non-centred) ghosts: a centred radial profile dilutes them; the L3-coadd ghost census addresses ring-like bumps and is a pooled sanity reference only. No latent-image test applies: no individual source is claimed and no claim rests on a single date or visit. No known-object check applies for the same reason. Not checked: SIMBAD/NED/Gaia checks at individual star positions (not applicable to a calibration measurement; star identities are catalogue rows of the stated exposures).

## Open questions
- Whether per-detector differences at large radius repeat exposure to exposure at the level of the odd/even split, or are dominated by the particular stars in each group, is bounded by the attached split-half table.
- A fitted-model decomposition of the fractional profile per detector could compress the tables for pipeline use; the measured annuli are given here without a fitted model, by design.

## Reproduce
The attached code bundle contains the step-zero inventory, selection, planted test, gated L2 measurement, summary, excess, figure and entry scripts, calio/profilelib libraries, the staging script (run_all.sh lists the pipeline steps in order; the stage script is skydex stage_muse_1007halo.sh in the project folder and is not bundled), and the dated rules. Each pipeline step runs under the gated launcher (1 worker, start only while the 1-min load is below 40 and never at 48 or above, threads=1). Raw L2/L4 files are not bundled; the scripts range-read only the needed blocks/catalogues from the public bucket and retain no large images. Output tables for every number in this entry are concatenated in the attached tables.txt; per-star profiles are rebuilt by the same scripts and kept in the project work folder to stay under the per-file size limit.
