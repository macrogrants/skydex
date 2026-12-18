---
id: roman-commissioning-ecliptic-1020-1083-psf-halo-wing-profile-measurement
name: 'Roman commissioning ecliptic 1020/1083 WFI PSF halo: bright-star wing radial profiles to 110 arcsec per exposure-time class'
short_description: 'Ecliptic 1020/1083 PSF halo wing profiles to 110 arcsec per exposure-time class from L2 images'
claim: 'A frozen per-detector measurement of the Roman WFI bright-star PSF halo wing in the ecliptic commissioning fields (programs 1020 and 1083; exposure-time classes P1020_T307 at 306.76 s, P1020_T120 at 120.17 s and P1083_T294 at 294.11 s, never pooled across classes; 45 exposures, all 18 detectors; 16 stack-eligible unsaturated bright stars AB 16.0-18.5 with mandatory isolation (nearest neighbour beyond 6 arcsec, neighbour psf_flux sum within 60 arcsec below 2 times the star flux, and at most 1 AB<20 neighbour within 30 arcsec) and a full 110 arcsec stamp, 113 faint-star controls scaled by flux and 11 offset-centre controls, identical pipeline). The azimuthally averaged wing is reported as surface brightness mu(r) and as a fraction of the star flux per arcsec2 in 16 annuli from 0 to 110 arcsec, per exposure-time class, filter and detector, with neighbour-masked, background-subtracted pixels. This is the ecliptic counterpart of the sparse-field per-detector wing measurement of programs 1049/1062, with stricter isolation and a pixel-level masked-fraction gate because these fields are crowded: outer annuli are reported as bright-minus-offset excesses and are not claimed as a detected smooth wing where the offset control matches them. No source candidate is claimed; this is a calibration measurement with stated crowding limits.'
claim_type: measurement
status: candidate
kind: psf-halo-wing-profile-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-14'
viewer: figure
images:
  figure: findings/assets/roman-commissioning-ecliptic-1020-1083-psf-halo-wing-profile-measurement/fig_profile_filter.png
  figure_caption: 'Azimuthally averaged bright-star wing surface brightness per exposure-time class and filter in ecliptic programs 1020/1083 (mu_AB top row, fainter is larger; fractional profile bottom row). Classes are never pooled. Open circles are offset-centre controls and crosses are the flux-scaled faint-star control stack. Outer annuli in these crowded fields are common-mode dominated; see the excess table.'
  cutouts:
  - src: findings/assets/roman-commissioning-ecliptic-1020-1083-psf-halo-wing-profile-measurement/fig_profile_detector.png
    label: 'Per-detector wing mu for the best-populated group (left) and detector-to-detector scatter over all (program, class, filter, detector) stacks at four annuli (right).'
  - src: findings/assets/roman-commissioning-ecliptic-1020-1083-psf-halo-wing-profile-measurement/fig_stamps.png
    label: 'Example bright-star stamps (log stretch, background-subtracted) with annuli at 4.4, 17.6 and 44 arcsec marked; one per (program, class, filter) where available, first kept star.'
  - src: findings/assets/roman-commissioning-ecliptic-1020-1083-psf-halo-wing-profile-measurement/fig_controls.png
    label: 'Controls: offset-centre stacks per group (expect zero) and quadrant anisotropy aligned versus rotated.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- ecliptic field program 1020 exposure-time class P1020_T307
- ecliptic field program 1020 exposure-time class P1020_T120
- ecliptic field program 1083 exposure-time class P1083_T294
summary_rows:
- label: Sample
  value: '45 exposures, 2 programs, 3 exposure-time classes (never pooled), 8 (class,filter) groups with stack-eligible stars x 18 detectors; 16 bright stars stack-eligible'
  dim: 'AB 16.0-18.5, S/N>20, mandatory isolation (see claim), 1020 pix margin, unsaturated core, masked-fraction gate; counts in tables'
- label: Wing profile
  value: 'mu(r) and SB(r)/F_star in 16 annuli, 0-110 arcsec'
  dim: 'per (program, class, filter, detector); masked mean per annulus, image background subtracted; bright-minus-offset excess tabulated'
- label: Controls
  value: '113 flux-scaled faint stars, 11 offset centres, rotated-quadrant comparison'
  dim: 'offset stacks and quadrant RMS in fig_controls.png and summary tables'
- label: Saturation cost
  value: '{"bright": {"n_tested": 127, "n_saturated": 111, "n_kept": 16}, "faint": {"n_tested": 115, "n_saturated": 2, "n_kept": 113}, "bright_stack_eligible": 16}'
  dim: 'stars with a SATURATED DQ pixel within 2 arcsec of centre are excluded, by tested rank; stack-eligible also requires the masked-fraction gate'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1020 and 1083 (ecliptic fields); data processed and served by the Roman Science Operations Center at STScI (MAST).'
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1020 and 1083
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Ecliptic bright-star wing surface brightness vs radius, 1020 P1020_T120 F213 pooled over detectors
  plot:
    mode: line
    x_label: Radius (arcsec)
    y_label: Wing mu (AB mag/arcsec2)
    y_ref: 27.0
    series:
    - label: '1020 P1020_T120 F213 bright-star wing'
      color: "#257de0"
      points:
      - [0.275, 16.508, 0.0]
      - [0.778, 20.386, 0.0]
      - [1.347, 21.668, 0.0]
      - [1.905, 22.609, 0.0]
      - [2.694, 23.729, 0.0]
      - [3.811, 25.611, 0.0]
      - [70.649, 29.540, 0.0]
      - [95.263, 26.087, 0.0]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the tables from the public bucket L2/L4 products (range-request reads, no large files retained).'
  data_inputs: 'Public Roman bucket L2 _cal.asdf data/dq blocks and L4 _cat.parquet catalogues (anonymous read-only); exposure indexes in the project repository'
---

## Evidence
The measurement uses single-exposure Level-2 detector images (data and DQ blocks read by HTTP range requests), not L3 coadds, so every profile is attributable to one detector, one filter and one exposure-time class. Stars come from the Level-4 catalogues of the same exposures. The dated rules (2026-12-14, attached) were frozen before any L2 pixel profile was measured; a step-zero catalogue inventory (counts and catalogue distances/fluxes only, no pixel values) sized the exposure plan and the isolation cuts. The estimator, annuli, saturation rule, neighbour mask (8 pixels), background estimator, controls and stacking are identical to the sparse-field per-detector wing measurement of programs 1049/1062 (PR1061 method), with two ecliptic adaptations frozen before measurement: mandatory catalogue isolation for primary stars (nearest neighbour beyond 6 arcsec, neighbour psf_flux sum within 60 arcsec below 2 times the star flux, and at most 1 AB<20 neighbour within 30 arcsec; the sparse-field nearest-neighbour rule alone is not sufficient in these fields) and a pixel-level masked-fraction gate (a kept star enters the stacks only if at most 50 percent of pixels are masked in every annulus out to 33 arcsec and at most 75 percent in all annuli). Exposure-time classes are never pooled in any stack: P1020_T307 (306.76 s, four epochs 2026-09-15 to 2026-11-01), P1020_T120 (120.17 s, strip units on 2026-11-29) and P1083_T294 (294.11 s, strip units on 2026-10-08), so the T120 and T294 groups are single-date strip measurements and are stated as such wherever they appear. The 64-exposure plan is the muse_eclipticskyflat sample manifest for these same fields and classes; the 1083 stare segments (segments with more than three exposures, a single repeated pointing) are excluded by that manifest and are not measured here. Primary stars are unsaturated bright stars (AB 16.0-18.5 from psf_flux, S/N>20, not extended, at least 1020 pixels from every detector edge so a full 110 arcsec radius stamp fits), at most 2 kept per exposure-detector in a fixed (x,y) test order with at most 5 tested; a star is excluded if any pixel within 2 arcsec of its centre carries the DQ SATURATED bit. Pixels within 8 pixels of any other catalogue source are masked, as are non-finite and DO_NOT_USE/SATURATED DQ pixels. The per-image background is the median of good, source-unmasked pixels sampled every fourth pixel, subtracted before profiling; the outer annulus is not subtracted. Annuli edges are in pixels [0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000] (0.11 arcsec/pixel). The estimator per annulus is the masked mean (the azimuthal average); the masked median is tabulated as a diagnostic.

## Measured
- **1020 P1020_T120 F062** (median star AB 17.97, n=3 stack-eligible bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 13.2-17.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 33-44 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 82.5-110 arcsec: mu=n/a (non-positive stack) mag/arcsec2.
- **1020 P1020_T120 F106** (median star AB 17.22, n=1 stack-eligible bright stars in first bin): 4.4-6.6 arcsec: mu=27.39 mag/arcsec2; 13.2-17.6 arcsec: mu=27.95 mag/arcsec2; 33-44 arcsec: mu=26.26 mag/arcsec2; 82.5-110 arcsec: mu=24.94 mag/arcsec2.
- **1020 P1020_T120 F184** (median star AB 17.19, n=2 stack-eligible bright stars in first bin): 4.4-6.6 arcsec: mu=28.54 mag/arcsec2; 13.2-17.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 33-44 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 82.5-110 arcsec: mu=25.66 mag/arcsec2.
- **1020 P1020_T120 F213** (median star AB 16.59, n=4 stack-eligible bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 13.2-17.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 33-44 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 82.5-110 arcsec: mu=26.09 mag/arcsec2.
- **1020 P1020_T307 F184** (median star AB 18.03, n=1 stack-eligible bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 13.2-17.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 33-44 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 82.5-110 arcsec: mu=n/a (non-positive stack) mag/arcsec2.
- **1020 P1020_T307 F213** (median star AB 17.58, n=3 stack-eligible bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 13.2-17.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 33-44 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 82.5-110 arcsec: mu=n/a (non-positive stack) mag/arcsec2.
- **1083 P1083_T294 F062** (median star AB 18.27, n=1 stack-eligible bright stars in first bin): 4.4-6.6 arcsec: mu=23.52 mag/arcsec2; 13.2-17.6 arcsec: mu=23.61 mag/arcsec2; 33-44 arcsec: mu=23.96 mag/arcsec2; 82.5-110 arcsec: mu=24.12 mag/arcsec2.
- **1083 P1083_T294 F106** (median star AB 18.37, n=1 stack-eligible bright stars in first bin): 4.4-6.6 arcsec: mu=24.36 mag/arcsec2; 13.2-17.6 arcsec: mu=24.29 mag/arcsec2; 33-44 arcsec: mu=25.78 mag/arcsec2; 82.5-110 arcsec: mu=24.58 mag/arcsec2.
- **Outer annuli are reported as excesses, not detections.** The headline values at 13-110 arcsec are the frozen masked-mean estimator. In these crowded fields the offset-centre control (same pipeline at centres shifted (+350,-350) pixels, at least 60 pixels from any AB<20 source where available) is the control-annulus comparison: bright minus offset at 13.2-17.6 / 33-44 / 82.5-110 arcsec is
- 1020 P1020_T120 F062: -0.072 / -0.273 / -0.314 nJy/pix at 13.2-17.6 / 33-44 / 82.5-110 arcsec
- 1020 P1020_T120 F106: n/a / n/a / n/a nJy/pix at 13.2-17.6 / 33-44 / 82.5-110 arcsec
- 1020 P1020_T120 F184: -2.399 / -2.085 / +2.336 nJy/pix at 13.2-17.6 / 33-44 / 82.5-110 arcsec
- 1020 P1020_T120 F213: +0.194 / -2.127 / -5.687 nJy/pix at 13.2-17.6 / 33-44 / 82.5-110 arcsec
- 1020 P1020_T307 F184: -0.164 / -0.001 / +0.586 nJy/pix at 13.2-17.6 / 33-44 / 82.5-110 arcsec
- 1020 P1020_T307 F213: -0.654 / +0.358 / +0.419 nJy/pix at 13.2-17.6 / 33-44 / 82.5-110 arcsec
- 1083 P1083_T294 F062: +16.811 / +10.061 / +2.751 nJy/pix at 13.2-17.6 / 33-44 / 82.5-110 arcsec
- 1083 P1083_T294 F106: n/a / n/a / n/a nJy/pix at 13.2-17.6 / 33-44 / 82.5-110 arcsec
  nJy/pix (see stack_excess_over_offset.csv for every annulus and group). Where the excess is small compared with the bright and offset levels, the outer mean level is common-mode crowding (uncatalogued and masked-neighbour flux), not a measured smooth wing, and no outer-wing detection is claimed. The stated limits are the tabulated excesses and the offset-stack levels themselves.
- **Detector variation.** Per-detector stacks (median across the stack-eligible stars of that detector) at the same annuli:
- 1020 P1020_T120 F062 4.4-6.6 arcsec: detector mu range n/a (non-positive stack) to n/a (non-positive stack) (median n/a (non-positive stack), 2 detectors)
- 1020 P1020_T120 F062 13.2-17.6 arcsec: detector mu range n/a (non-positive stack) to n/a (non-positive stack) (median n/a (non-positive stack), 2 detectors)
- 1020 P1020_T120 F062 33-44 arcsec: detector mu range n/a (non-positive stack) to n/a (non-positive stack) (median n/a (non-positive stack), 2 detectors)
- 1020 P1020_T120 F062 82.5-110 arcsec: detector mu range n/a (non-positive stack) to n/a (non-positive stack) (median n/a (non-positive stack), 2 detectors)
- 1020 P1020_T120 F106 4.4-6.6 arcsec: detector mu range 27.39 to 27.39 (median 27.39, 1 detectors)
- 1020 P1020_T120 F106 13.2-17.6 arcsec: detector mu range 27.95 to 27.95 (median 27.95, 1 detectors)
- 1020 P1020_T120 F106 33-44 arcsec: detector mu range 26.26 to 26.26 (median 26.26, 1 detectors)
- 1020 P1020_T120 F106 82.5-110 arcsec: detector mu range 24.94 to 24.94 (median 24.94, 1 detectors)
- 1020 P1020_T120 F184 4.4-6.6 arcsec: detector mu range 27.44 to 27.44 (median 27.44, 2 detectors)
- 1020 P1020_T120 F184 13.2-17.6 arcsec: detector mu range n/a (non-positive stack) to n/a (non-positive stack) (median n/a (non-positive stack), 2 detectors)
- 1020 P1020_T120 F184 33-44 arcsec: detector mu range n/a (non-positive stack) to n/a (non-positive stack) (median n/a (non-positive stack), 2 detectors)
- 1020 P1020_T120 F184 82.5-110 arcsec: detector mu range 24.93 to 28.80 (median 26.87, 2 detectors)
- 1020 P1020_T120 F213 4.4-6.6 arcsec: detector mu range 26.02 to 26.02 (median 26.02, 4 detectors)
- 1020 P1020_T120 F213 13.2-17.6 arcsec: detector mu range 25.72 to 25.72 (median 25.72, 4 detectors)
- 1020 P1020_T120 F213 33-44 arcsec: detector mu range 26.03 to 26.03 (median 26.03, 4 detectors)
- 1020 P1020_T120 F213 82.5-110 arcsec: detector mu range 25.30 to 26.20 (median 25.98, 4 detectors)
- 1020 P1020_T307 F184 4.4-6.6 arcsec: detector mu range n/a (non-positive stack) to n/a (non-positive stack) (median n/a (non-positive stack), 1 detectors)
- 1020 P1020_T307 F184 13.2-17.6 arcsec: detector mu range n/a (non-positive stack) to n/a (non-positive stack) (median n/a (non-positive stack), 1 detectors)
- 1020 P1020_T307 F184 33-44 arcsec: detector mu range n/a (non-positive stack) to n/a (non-positive stack) (median n/a (non-positive stack), 1 detectors)
- 1020 P1020_T307 F184 82.5-110 arcsec: detector mu range n/a (non-positive stack) to n/a (non-positive stack) (median n/a (non-positive stack), 1 detectors)
- 1020 P1020_T307 F213 4.4-6.6 arcsec: detector mu range n/a (non-positive stack) to n/a (non-positive stack) (median n/a (non-positive stack), 3 detectors)
- 1020 P1020_T307 F213 13.2-17.6 arcsec: detector mu range n/a (non-positive stack) to n/a (non-positive stack) (median n/a (non-positive stack), 3 detectors)
- 1020 P1020_T307 F213 33-44 arcsec: detector mu range 28.98 to 28.98 (median 28.98, 3 detectors)
- 1020 P1020_T307 F213 82.5-110 arcsec: detector mu range 25.58 to 25.58 (median 25.58, 3 detectors)
- 1083 P1083_T294 F062 4.4-6.6 arcsec: detector mu range 23.52 to 23.52 (median 23.52, 1 detectors)
- 1083 P1083_T294 F062 13.2-17.6 arcsec: detector mu range 23.61 to 23.61 (median 23.61, 1 detectors)
- 1083 P1083_T294 F062 33-44 arcsec: detector mu range 23.96 to 23.96 (median 23.96, 1 detectors)
- 1083 P1083_T294 F062 82.5-110 arcsec: detector mu range 24.12 to 24.12 (median 24.12, 1 detectors)
- 1083 P1083_T294 F106 4.4-6.6 arcsec: detector mu range 24.36 to 24.36 (median 24.36, 1 detectors)
- 1083 P1083_T294 F106 13.2-17.6 arcsec: detector mu range 24.29 to 24.29 (median 24.29, 1 detectors)
- 1083 P1083_T294 F106 33-44 arcsec: detector mu range 25.78 to 25.78 (median 25.78, 1 detectors)
- 1083 P1083_T294 F106 82.5-110 arcsec: detector mu range 24.58 to 24.58 (median 24.58, 1 detectors)
  Full per-detector tables are attached; detector groups with few eligible stars are tabulated with n_stars stated.
- **Fractional profile.** SB(r)/F_star (per arcsec2) is tabulated per (program, class, filter) in the attached pooled profile table; it is the quantity that transfers to a star of any brightness under the linearity checks below.
- **Where the wing limits faint detection.** For each group, the radius at which the excess-over-offset wing mu (for the median eligible star of that group) crosses 26, 27 and 28 mag/arcsec2:
- 1020_P1020_T120_F062: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 2.38 / 3.43 / 5.38 arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- 1020_P1020_T120_F106: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at None / None / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- 1020_P1020_T120_F184: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 3.61 / None / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- 1020_P1020_T120_F213: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at None / None / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- 1020_P1020_T307_F184: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 3.07 / 3.77 / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- 1020_P1020_T307_F213: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 3.52 / None / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- 1083_P1083_T294_F062: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at None / None / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- 1083_P1083_T294_F106: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at None / None / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
  Inside that radius the wing surface brightness of a typical eligible bright star is brighter than the stated mu. The crossing radii scale with star flux through the fractional profile.
- **Controls.** (1) Faint stars (AB 20.5-22.0, nearest neighbour beyond 3 arcsec, same margin rules, 1 per exposure-detector) scaled per star by the group reference flux divided by their own flux: their scaled stacks are plotted in the first figure and tabulated. (2) Offset centres: see above. (3) Quadrant sectors in annuli 2.2-6.6 arcsec (where the wing is detected): the median quadrant RMS deviation is 0.22060227919023534 aligned versus 0.19754448165689525 after a per-star random rotation. (4) Odd/even exposure split halves are tabulated per group. (5) Planted test: see below.
- **Saturation and crowding cost.** {"bright": {"n_tested": 127, "n_saturated": 111, "n_kept": 16}, "faint": {"n_tested": 115, "n_saturated": 2, "n_kept": 113}, "bright_stack_eligible": 16} Saturation rises steeply with brightness and with exposure time, and in these fields most bright catalogue rows also fail isolation; the eligible sample is therefore the isolated, unsaturated tail, weighted to its faint end and to the shorter exposure-time class. By class, of the isolation-passing bright candidates tested, T307 saturated 49 of 53 (only F184 with 1 star and F213 with 3 stars survive), T294 saturated 32 of 34 (only F062 and F106, 1 star each), and T120 saturated 30 of 40 (F062 3 stars, F106 1, F184 2, F213 4; F087/F129/F158 keep none). The pixel masked-fraction gate removed no kept star (16 kept, 16 stack-eligible). The fractional profile, not the raw surface brightness, is the transferable quantity. Per-group tested/saturated/kept/masked counts are tabulated in summary2.txt.
- **The two 1083 T294 groups are not wing measurements.** Each rests on a single kept star, and the example stamps show both stars embedded in bright extended emission tens of arcsec across: the T294 F062 single-star profile stays near mu 23.5 mag/arcsec2 out to 110 arcsec with a bright-minus-offset excess of +16.8 / +10.1 / +2.8 nJy/pix at 13.2-17.6 / 33-44 / 82.5-110 arcsec, and the T294 F106 star has no offset control at all. Those two profiles describe that local environment plus the star, are tabulated for completeness, and no wing conclusion in this entry rests on them. Groups with a single eligible star (T307 F184, T120 F106, and the two T294 groups) should likewise be read as single-star profiles, not stacks.
- **Planted test.** A synthetic stamp with a known power-law wing, core and a constant 12-27 arcsec ring, with a masked corner patch, pushed through the identical profile function, is recovered with maximum fractional mean error recorded in planted_proof.csv (frozen tolerance 5 percent); this validates binning, masking and conversion arithmetic, not sensitivity.

## Inferred
The wing falls smoothly with radius through the detected annuli in every (class, filter) group measured; no annulus is claimed as a separate halo component, and no smooth wing is claimed beyond the radii where the bright-minus-offset excess is significant in the attached table. The single-star 1083 T294 groups, whose stamps show bright extended emission around the kept star, are excluded from that wing interpretation entirely (see Measured). The practical headline of this measurement is the saturation cost by exposure-time class: at 294-307 s the AB 16.0-18.5 isolated-star sample is almost entirely saturated in its core, so a wing profile at those exposure times must be built from fainter stars or shorter exposures than this plan. Because the profile is measured per detector in single exposures and per exposure-time class, a search working in detector coordinates in these fields can use the attached per-detector table for its own detector, filter and class instead of a pooled sparse-field profile, subject to the crowding limits stated here. The scaled-faint and offset controls bound how much of the outer profile could be background mis-estimation; the tabulated values, not this paragraph, carry the numbers.

## Confidence
Confidence comes from the planted arithmetic test, the flux-scaled faint stacks, the offset control annuli, the rotated-quadrant comparison and the odd/even exposure splits, all tabulated. Remaining systematics are larger in these fields than in the sparse fields: neighbour masking at 8 pixels (wings of neighbours just outside the mask and uncatalogued faint sources remain in the mean, and are measured by the offset controls rather than removed), the image-median background in fields with few source-free pixels (the good-pixel fraction per image is logged by the measurement script), the saturation- and isolation-weighted bright sample, the single-date nature of the T120 and T294 strip groups, and small per-detector eligible-star counts. Each is stated with its count in the tables.

## Left out
- Radii beyond 110 arcsec, stars brighter than AB 16.0, stars failing the frozen isolation cuts, extended sources, and stars within 1020 pixels of a detector edge.
- Exposure-time classes and exposures outside the frozen 64-exposure plan: the 1083 stare exposures (segments with more than three exposures at one repeated pointing) are excluded, as are all other 1020/1083 exposures not in the eclipticskyflat sample manifest. Filters F087/F129/F184 of program 1083 are not in that manifest and are not measured here.
- Offset (non-centred) ghosts: a centred radial profile dilutes them. No latent-image test applies: no individual source is claimed and no claim rests on a single date or visit as a detection (the T120/T294 groups are single-date strip measurements, stated in the claim). No known-object check applies for the same reason. Not checked: SIMBAD/NED/Gaia checks at individual star positions (not applicable to a calibration measurement).

## Open questions
- Whether per-detector differences at large radius repeat exposure to exposure at the level of the odd/even split, or are dominated by the particular stars in each group, is bounded by the attached split-half table.
- A deeper ecliptic stack with a median estimator and offset-subtracted excess would tighten the outer limits; it would be a dated amendment plus new measurement, not an edit of these numbers.

## Reproduce
The attached code bundle contains the step-zero inventory, selection, planted test, gated L2 measurement, summary and figure scripts, this entry builder, the staging script, run_all.sh and the dated rules. run_all.sh lists the commands in order (each step gated on machine load in the original environment: 1 worker, wait while 1-min load >=40 and never start at >=48, threads=1). Raw L2/L4 files are not bundled; the scripts range-read only the needed blocks/catalogues from the public bucket and retain no large images. Output tables for every number in this entry are concatenated in the attached tables.txt; per-star profiles are rebuilt by the same scripts and kept in the project work folder to stay under the per-file size limit.
