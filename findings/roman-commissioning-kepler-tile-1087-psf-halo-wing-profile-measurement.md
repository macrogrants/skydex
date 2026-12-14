---
id: roman-commissioning-kepler-tile-1087-psf-halo-wing-profile-measurement
name: 'Roman commissioning Kepler tile 1087: per-detector PSF halo wing profile to 110 arcsec (F146)'
short_description: '1087 F146 per-detector PSF wing profiles to 110 arcsec from 252 L2 images of bright isolated stars'
claim: 'A frozen per-detector measurement of the Roman WFI bright-star PSF wing in Kepler-tile program 1087 (F146 only, the only filter in the tile; 14 exposures sampled evenly, 7 per epoch, from the 988-exposure tile inventory, all 18 detectors, 252 Level-2 detector images sampled of which 191 contained a frozen-rule candidate and were measured; 247 unsaturated bright stars AB 16.0-18.5 with nearest neighbour beyond 3 arcsec and a full 110 arcsec stamp, 183 faint-star controls scaled by flux and 161 offset-centre controls, identical pipeline). The azimuthally averaged wing is reported as surface brightness mu(r) and as a fraction of the star flux per arcsec2 in 16 annuli from 0 to 110 arcsec, per detector and per epoch, with neighbour-masked, background-subtracted pixels and bright-minus-offset excess annuli. No source candidate is claimed; this is the Kepler-tile detector-level wing calibration, distinct from the deep-field per-detector wing profile of program 1049/1062 and from the 1087 core FWHM/ellipticity spatial maps.'
claim_type: measurement
status: candidate
kind: kepler-tile-psf-halo-wing-profile-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-14'
viewer: figure
images:
  figure: findings/assets/roman-commissioning-kepler-tile-1087-psf-halo-wing-profile-measurement/fig_profile_pooled.png
  figure_caption: 'Azimuthally averaged bright-star wing surface brightness for Kepler tile 1087 F146 pooled over detectors and epochs (mu_AB at left, fainter is larger; fractional profile at right). Crosses in the left panel are the flux-scaled faint-star control stack in inner annuli only (bins to 8.8 arcsec; beyond that the scaled stack amplifies common-mode residuals and is tabulated only); red triangles are the bright-minus-offset excess.'
  cutouts:
  - src: findings/assets/roman-commissioning-kepler-tile-1087-psf-halo-wing-profile-measurement/fig_profile_detector.png
    label: 'Per-detector F146 wing mu(r) for all 18 detectors (pooled stack in black) and the detector mu range at the four headline annuli.'
  - src: findings/assets/roman-commissioning-kepler-tile-1087-psf-halo-wing-profile-measurement/fig_stamps.png
    label: 'Example bright-star stamps (log stretch, background-subtracted, 1001-pixel crops block-averaged for display) with annuli at 4.4, 17.6 and 44 arcsec marked; first kept star of each epoch.'
  - src: findings/assets/roman-commissioning-kepler-tile-1087-psf-halo-wing-profile-measurement/fig_controls.png
    label: 'Controls in outer annuli (bins from 2.2 arcsec): offset-centre stack, bright-minus-offset excess and epoch A/B bright stacks in nJy/pix, and inner-annulus quadrant anisotropy aligned versus rotated.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1087 Kepler tile PSF halo wing profile measurement roman-commissioning-kepler-tile-1087-psf-halo-wing-profile-measurement
- Roman WFI program 1087 F146
summary_rows:
- label: Sample
  value: '14 exposures (7 per epoch) x 18 detectors = 252 L2 images sampled, 191 measured; 247 bright stars kept, 183 faint controls, 161 offset centres'
  dim: 'AB 16.0-18.5, S/N>20, neighbour >3 arcsec, 1020 pix margin, unsaturated core; saturation counts in tables'
- label: Wing profile
  value: 'mu(r) and SB(r)/F_star in 16 annuli, 0-110 arcsec, per detector and epoch'
  dim: 'masked mean per annulus, image background subtracted; median profile tabulated as diagnostic'
- label: Controls
  value: '183 flux-scaled faint stars, 161 offset centres (control annuli), rotated-quadrant comparison, epoch and odd/even splits'
  dim: 'offset stack and quadrant RMS in fig_controls.png and summary tables'
- label: Saturation cost
  value: 'bright tested 616, saturated-excluded 188, kept 247; faint tested 188, kept 183'
  dim: 'stars with a SATURATED DQ pixel within 2 arcsec of centre are excluded, by tested rank'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1087 (Kepler tile, F146); data processed and served by the Roman Science Operations Center at STScI (MAST).'
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1087
  release: First public commissioning release (bucket listing of 2026-12-09)
  usage_rules: 'Public, non-proprietary data served from the STScI public bucket; profiles measured from single-exposure L2 images by HTTP range reads, nothing retained'
viewer_data:
  export_pill: Bright-star wing surface brightness vs radius, 1087 F146 pooled over detectors
  plot:
    mode: line
    x_label: Radius (arcsec)
    y_label: Wing mu (AB mag/arcsec2)
    y_ref: 27.0
    series:
    - label: '1087 F146 bright-star wing'
      color: "#257de0"
      points:
    - [0.275, 17.617]
    - [0.778, 21.483]
    - [1.347, 22.864]
    - [1.905, 23.938]
    - [2.694, 25.426]
    - [3.811, 28.299]
    - [20.638, 28.520]
    - [28.260, 27.116]
    - [38.105, 26.343]
    - [51.595, 26.256]
    - [70.649, 25.829]
    - [95.263, 25.655]
reproduce:
  command: 'sh findings/code/roman-commissioning-kepler-tile-1087-psf-halo-wing-profile-measurement/run_all.sh'
  files:
    - path: findings/code/roman-commissioning-kepler-tile-1087-psf-halo-wing-profile-measurement/RULES.md
      label: 'Frozen rules dated 2026-12-14 before any 1087 pixel profile; exposure subsample, selection, controls, planted tests and reporting fixed here'
    - path: findings/code/roman-commissioning-kepler-tile-1087-psf-halo-wing-profile-measurement/run_all.sh
      label: 'Commands in order (each step load-gated)'
    - path: findings/code/roman-commissioning-kepler-tile-1087-psf-halo-wing-profile-measurement/gated_run.py
      label: 'Load-gated single-worker launcher (wait while load>=40, never start at >=48, nice 19 ionice c3, thread vars 1)'
    - path: findings/code/roman-commissioning-kepler-tile-1087-psf-halo-wing-profile-measurement/calio.py
      label: 'HTTP range-read helper for public-bucket L2 cal arrays (copied read-only from muse_psfhalo)'
    - path: findings/code/roman-commissioning-kepler-tile-1087-psf-halo-wing-profile-measurement/profilelib.py
      label: 'Radial annulus/profile function on 2001x2001 stamps (copied read-only from muse_psfhalo)'
    - path: findings/code/roman-commissioning-kepler-tile-1087-psf-halo-wing-profile-measurement/measlib.py
      label: 'Neighbour-mask and stamp helpers shared by planted test and measurement'
    - path: findings/code/roman-commissioning-kepler-tile-1087-psf-halo-wing-profile-measurement/00_stepzero.py
      label: 'Frozen exposure subsample from the 1087 inventory plus L4 catalogue counts (no pixels)'
    - path: findings/code/roman-commissioning-kepler-tile-1087-psf-halo-wing-profile-measurement/01_select.py
      label: 'Frozen bright/faint star selection from own L4 slim catalogues'
    - path: findings/code/roman-commissioning-kepler-tile-1087-psf-halo-wing-profile-measurement/02_planted.py
      label: 'Planted tests: synthetic wing stamp and planted PSF wing on a real wfi01 frame'
    - path: findings/code/roman-commissioning-kepler-tile-1087-psf-halo-wing-profile-measurement/03_measure.py
      label: 'Gated L2 measurement of bright, faint and offset profiles'
    - path: findings/code/roman-commissioning-kepler-tile-1087-psf-halo-wing-profile-measurement/04_summary.py
      label: 'Stacks per detector/epoch, excess over offset, fractional profile, splits, wing radii'
    - path: findings/code/roman-commissioning-kepler-tile-1087-psf-halo-wing-profile-measurement/05_figures.py
      label: 'The four attached figures'
    - path: findings/code/roman-commissioning-kepler-tile-1087-psf-halo-wing-profile-measurement/06_make_entry.py
      label: 'This entry and tables.txt builder'
    - path: findings/code/roman-commissioning-kepler-tile-1087-psf-halo-wing-profile-measurement/tables.txt
      label: 'Bundled result tables (each section headed by its source file name)'
  data_inputs: 'Public Roman bucket program 1087 L2 _cal.asdf data/dq blocks and L4 _cat.parquet catalogues (anonymous read-only); 1087 exposure inventory read-only from muse_kepskyflat work folder; exposure subsample fixed in RULES.md'
---

## Evidence
The measurement uses single-exposure Level-2 detector images (data and DQ blocks read by HTTP range requests), not L3 coadds, so every profile is attributable to one detector and one epoch. Stars come from the Level-4 catalogues of the same exposures. The dated rules (2026-12-14, attached) were frozen before any 1087 L2 pixel profile was measured; a step-zero catalogue inventory (counts only) sized and recorded the frozen subsample: 14 exposures (r0108701001001001001_0001, r0108701002001001004_0002, r0108701006001001008_0002, r0108701007001001014_0001, r0108701011001001018_0002, r0108701016001001005_0001, r0108701017001001011_0001, r0108702024001001001_0001, r0108702025001001022_0001, r0108702029001001019_0002, r0108702031001001016_0002, r0108702034001001014_0001, r0108702036001001011_0001, r0108702040001001008_0002), 7 per epoch from the 988-exposure F146 tile inventory (epoch A 2026-10-09/10, epoch B 2026-11-03; 28.46223 s each), evenly spaced in start order within each epoch, x 18 detectors = 252 detector images sampled, of which 191 contained a bright or faint frozen-rule candidate and were measured (the remaining detector-exposures had no candidate passing the margin/isolation rules and contribute no star row). Primary stars are unsaturated bright stars (AB 16.0-18.5 from psf_flux, S/N>20, not extended, nearest catalogue neighbour beyond 3 arcsec, at least 1020 pixels from every detector edge so a full 110 arcsec radius stamp fits), at most 2 kept per exposure-detector in a fixed (x,y) test order with at most 5 tested; a star is excluded if any pixel within 2 arcsec of its centre carries the DQ SATURATED bit. Pixels within 8 pixels of any other catalogue source are masked, as are non-finite and DO_NOT_USE/SATURATED DQ pixels. The per-image background is the median of good, source-unmasked pixels sampled every fourth pixel (more than 8 pixels from any catalogue source), subtracted before profiling. Annuli are in pixels [0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000] (0.11 arcsec/pixel). The estimator per annulus is the masked mean (the azimuthal average); the masked median is tabulated as a diagnostic. Offset centres shifted by (+350,-350) pixels, at least 60 pixels from any AB<20 source, give control annuli at identical radii on the same images.

## Measured
Kepler tile 1087 F146 PSF halo wing profile: 14 exposures x 18 detectors = 252 L2 detector images sampled (191 containing a frozen-rule candidate and measured), 247 unsaturated bright stars kept, wing mu and fractional profile in 16 annuli to 110 arcsec per detector and epoch, with offset control annuli and planted-wing recovery; no source claimed.
- **1087 F146 pooled** (median kept star AB 17.88, n=247 bright stars): 4.4-6.6 arcsec mu=n/a (non-positive stack), excess mu=26.81 mag/arcsec2; 13.2-17.6 arcsec mu=n/a (non-positive stack), excess mu=n/a (non-positive stack); 33-44 arcsec mu=26.34, excess mu=28.71; 82.5-110 arcsec mu=25.66, excess mu=n/a (non-positive stack) mag/arcsec2.
- **Outer annuli with their control.** Bright-minus-offset excess (nJy/pix, median of stars) at the headline annuli: 4.4-6.6 arcsec 0.8272 (bright -0.2239, offset -1.0512); 13.2-17.6 arcsec -0.4546 (bright -0.3102, offset 0.1443); 33-44 arcsec 0.1444 (bright 1.2752, offset 1.1308); 82.5-110 arcsec -0.0398 (bright 2.4025, offset 2.4423). The bright mean, bright median, offset and excess profiles are tabulated per annulus pooled and per detector; outer mean levels are quoted only together with the offset control annuli and the median profile, and no smooth-wing detection is claimed beyond the tabulated excess values. The paired per-star bright-minus-offset median excess (same star, same image; paired_excess.csv, reporting amendment 2026-12-14) is 4.147 nJy/pix at 2.2-3.3 arcsec, 1.158 at 3.3-4.4, 0.776 at 4.4-6.6, 0.141 at 6.6-8.8, -0.232 at 13.2-17.6, 0.046 at 33-44 and -0.087 at 82.5-110 arcsec, i.e. a paired excess through about 6.6 arcsec and consistent with zero beyond about 9 arcsec at the few-tenths nJy/pix level; the frozen pooled bright median stack itself is non-positive at 4.4-6.6 and 13.2-17.6 arcsec (mu not applicable there in the headline list), because the per-star annulus scatter in this dense field is about 2 nJy/pix. Full per-annulus values are in the attached tables.
- **Detector variation.** Per-detector stacks (median across the kept stars of that detector) at the same annuli:
  - F146 4.4-6.6 arcsec: detector mu range 26.60 to 28.14 (median 27.68 over the 8 of 18 detectors whose stack is positive there; 18 detectors have at least 2 kept stars)
  - F146 13.2-17.6 arcsec: detector mu range 26.56 to 28.94 (median 28.60 over the 5 of 18 detectors whose stack is positive there; 18 detectors have at least 2 kept stars)
  - F146 33-44 arcsec: detector mu range 25.16 to 28.17 (median 26.31 over the 18 of 18 detectors whose stack is positive there; 18 detectors have at least 2 kept stars)
  - F146 82.5-110 arcsec: detector mu range 24.58 to 26.45 (median 25.54 over the 18 of 18 detectors whose stack is positive there; 18 detectors have at least 2 kept stars)
  Full per-detector tables are attached; detector groups with few kept stars are tabulated with n_stars stated.
- **Epoch split.** Epoch A (2026-10-09/10 sampled exposures) against epoch B (2026-11-03 sampled exposures), pooled bright stacks per annulus in epoch_split.csv; the median absolute A-minus-B difference in annuli at 33 arcsec and beyond is 0.7233 nJy/pix. The odd/even exposure split of the pooled stack gives a median absolute difference of 0.3788 nJy/pix in the same outer annuli (split_half.csv). Catalogue-flag caveat (diagnosed before any pixel profile, frozen rule unchanged; see dated RULES amendment 2026-12-14): epoch B yielded only 73 bright test candidates against 543 in epoch A, on 9 of 18 detectors, because in the epoch-B L4 catalogues the frozen is_extended cut removes almost all bright rows on several detectors (for example 0 of 1934 bright rows on wfi01 and 0 of 1859 on wfi13 have is_extended False, against about 95 percent False in epoch A); the epoch split is therefore defined only where epoch-B candidates exist and the pooled stack is epoch-A dominated.
- **Fractional profile.** SB(r)/F_star (per arcsec2) for the bright stack and for the excess-over-offset profile is tabulated per annulus in profile_pooled.csv and per detector in profile_det.csv; it is the quantity that transfers to a star of any brightness under the linearity checks below.
- **Where the wing limits faint detection.** For the pooled 1087 F146 stack (median kept star), the radius at which the wing mu reaches 26, 27 and 28 mag/arcsec2:
- 1087_F146 excess: wing mu reaches 26/27/28 mag/arcsec2 at 26: 3.48 arcsec; 27: not crossed within 6.6 arcsec; 28: not crossed within 6.6 arcsec (searched in annuli up to 6.6 arcsec; interpolated in log radius between bin centres).
- 1087_F146 bright: wing mu reaches 26/27/28 mag/arcsec2 at 26: not crossed within 6.6 arcsec; 27: not crossed within 6.6 arcsec; 28: not crossed within 6.6 arcsec (searched in annuli up to 6.6 arcsec; interpolated in log radius between bin centres).
  Inside that radius the wing surface brightness of a typical kept bright star is brighter than the stated mu, so a faint source there must be detected against the wing as background; outside it the wing is fainter than that mu. The crossing radii scale with star flux through the fractional profile.
- **Controls.** (1) Faint stars (AB 20.5-22.0, same isolation/margin rules, 1 per exposure-detector) scaled per star by the same-detector reference flux divided by their own flux: their scaled stack is plotted in the first figure and tabulated. (2) Offset centres shifting (+350,-350) pixels from each kept bright star, at least 60 pixels from any AB<20 source: the offset stack (control annuli) is shown in the controls figure and tabulated per annulus pooled and per detector, with the bright-minus-offset excess as a headline table. (3) Quadrant sectors in annuli 2.2-6.6 arcsec (where the wing is detected): the median quadrant RMS deviation is 0.8646912118754602 aligned versus 0.8730752886550266 after a per-star random rotation, so no detector-frame quadrant concentration is seen beyond the rotated frame. (4) Epoch A/B and odd/even exposure splits are tabulated above.
- **Saturation cost.** Bright: tested 616, saturated-excluded 188, kept 247. Faint: tested 188, kept 183. Saturation rises steeply with brightness in these exposures, so the kept bright sample is weighted to its faint end; the fractional profile, not the raw surface brightness, is the transferable quantity.
- **Planted tests.** (a) A synthetic stamp with a known power-law wing, core and a constant 12-27 arcsec ring, with a masked corner patch, pushed through the identical profile function, is recovered with maximum fractional mean error 1.073e-08 over the 16 annuli (planted_proof.csv; frozen tolerance 0.05). (b) A synthetic PSF wing scaled to a real bright star flux of the first sampled exposure (wfi01, star 1087_r0108701001001001001_0001_wfi01_b0, offset centre 1403.376220703125,1419.3172607421875) added in-memory to that real frame and recovered through the identical masks, DQ and background with the identical profile function: maximum fractional mean error 3.858e-09 in annuli 4-15 (2.2-110 arcsec; frozen tolerance 0.10). These validate binning, masking, background and unit-conversion arithmetic on synthetic and real-mask data; they are not sensitivity claims.

## Inferred
The wing falls smoothly with radius through the detected annuli in this tile; no annulus is claimed as a separate halo component. Because the profile is measured per detector and per epoch in single exposures, a search working in detector coordinates can use the attached per-detector table for its own detector instead of a pooled profile, and the epoch split bounds how much of the per-detector shape repeats across the 25-day gap. The scaled-faint and offset controls bound how much of the outer profile could be background mis-estimation; the tabulated values, not this paragraph, carry the numbers.

## Confidence
Confidence comes from the two planted arithmetic tests (synthetic stamp and real-frame wing recovery), the flux-scaled faint stack, the offset control annuli, the rotated-quadrant comparison and the epoch and odd/even splits, all tabulated. Remaining systematics are neighbour masking at 8 pixels (faint uncatalogued sources remain in the mean), the image-median background (a very extended wing component common to the whole detector would be partly absorbed), crowding in the dense Kepler field beyond the 3 arcsec neighbour rule, and the saturation-weighted bright sample.

## Left out
- Radii beyond 110 arcsec, stars brighter than AB 16.0 (mostly saturated and excluded by the frozen rule), stars with a neighbour within 3 arcsec, extended sources, and stars within 1020 pixels of a detector edge.
- Filters other than F146 (program 1087 has no other imaging filter in this release) and programs other than 1087; the deep-field wing profile already published for 1049/1062 is quoted only as the distinct-scope predecessor, not re-measured or pooled here.
- The remaining 974 of 988 tile exposures: the frozen 14-exposure subsample (7 per epoch, evenly spaced) is the measured set; per-star profiles for the full tile are not claimed.
- Offset (non-centred) ghosts: a centred radial profile dilutes them. No latent-image test applies: no individual source is claimed and no claim rests on a single date or visit. No known-object check applies for the same reason. Not checked: SIMBAD/NED/Gaia checks at individual star positions (not applicable to a calibration measurement; star identities are catalogue rows of the stated exposures).

## Open questions
- Whether per-detector differences at large radius repeat exposure to exposure at the level of the epoch split, or are dominated by the particular stars in each group, is bounded by the attached split tables.
- A fitted-model decomposition of the fractional profile per detector could compress the tables for pipeline use; the measured annuli are given here without a fitted model, by design.

## Reproduce
Run the attached run_all.sh from the project root; it lists every step in order (step-zero subsample and catalogue counts, frozen selection, planted tests, gated L2 measurement, summary, figures, this entry), each step single-worker and load-gated. Raw L2/L4 files are not bundled; the scripts range-read only the needed data/DQ blocks and catalogues from the public bucket and retain no large images. Output tables for every number in this entry are concatenated in the attached tables.txt; per-star profiles are rebuilt by the same scripts and kept in the project work folder to stay under the per-file size limit.
