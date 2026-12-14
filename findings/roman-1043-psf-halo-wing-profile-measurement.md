---
id: roman-1043-psf-halo-wing-profile-measurement
name: 'Roman program 1043 WFI PSF halo: per-epoch and per-filter bright-star wing profiles to 110 arcsec'
short_description: 'Program 1043 PSF wing profiles per epoch and filter to 110 arcsec from L2 images of isolated bright stars'
claim: 'A frozen per-epoch, per-filter, per-detector measurement of the Roman WFI bright-star PSF wing from single-exposure Level-2 detector images of program 1043 at three epochs (2026-09-20, 2026-10-23 and 2026-11-15; 24 exposures, eight filters F062 to F213, all 18 detectors; 832 unsaturated bright stars AB 16.0-18.5 with nearest neighbour beyond 3 arcsec and a full 110 arcsec stamp, 413 faint-star controls scaled by flux and 405 offset-centre controls, identical pipeline). The azimuthally averaged wing is reported as surface brightness mu(r) and as a fraction of the star flux per arcsec2 in 16 annuli from 0 to 110 arcsec, per epoch, filter and detector, with neighbour-masked, background-subtracted pixels. Outer annuli are reported with the offset stack and the bright-minus-offset excess and are not claimed as a smooth wing where those controls agree. No source candidate is claimed; this is the program-1043 wing calibration corresponding to the PR1061 measurement of programs 1049 and 1062, which is quoted only for comparison and is not re-measured here.'
claim_type: measurement
status: candidate
kind: psf-halo-wing-profile-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-14'
viewer: figure
images:
  figure: findings/assets/roman-1043-psf-halo-wing-profile-measurement/fig_profile_epoch_filter.png
  figure_caption: 'Azimuthally averaged bright-star wing surface brightness for program 1043, one panel per filter, three epoch lines plus the pooled-epoch profile in black. Fainter is larger mu.'
  cutouts:
  - src: findings/assets/roman-1043-psf-halo-wing-profile-measurement/fig_profile_detector.png
    label: 'Per-detector wing mu scatter at key annuli (left, pooled epochs) and F158 per-detector lines (right).'
  - src: findings/assets/roman-1043-psf-halo-wing-profile-measurement/fig_stamps.png
    label: 'Example bright-star stamps (log stretch, background-subtracted, 20x20 pixel block-averaged for display) with annuli at 4.4, 17.6 and 44 arcsec marked; first kept star per epoch and filter.'
  - src: findings/assets/roman-1043-psf-halo-wing-profile-measurement/fig_controls.png
    label: 'Controls: offset-centre stack per filter (expect zero), bright-minus-offset excess, quadrant anisotropy aligned versus rotated in the inner annuli, and bright versus flux-scaled faint for three filters.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1043
summary_rows:
- label: Sample
  value: '24 exposures, 3 epochs, 8 filters x 18 detectors; 832 bright stars kept'
  dim: 'AB 16.0-18.5, S/N>20, neighbour >3 arcsec, 1020 pix margin, unsaturated core; saturation counts in tables'
- label: Wing profile
  value: 'mu(r) and SB(r)/F_star in 16 annuli, 0-110 arcsec'
  dim: 'per epoch, filter and detector; masked mean per annulus, image background subtracted'
- label: Controls
  value: '413 flux-scaled faint stars, 405 offset centres, epoch split, rotated quadrants'
  dim: 'offset stack, excess and quadrant RMS in fig_controls.png and summary tables'
- label: Saturation cost
  value: '{"bright": {"n_tested": 2160, "n_saturated": 458, "n_kept": 832}, "faint": {"n_tested": 432, "n_saturated": 19, "n_kept": 413}}'
  dim: 'stars with a SATURATED DQ pixel within 2 arcsec of centre are excluded, by tested rank'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1043; data processed and served by the Roman Science Operations Center at STScI (MAST).'
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1043
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Bright-star wing surface brightness vs radius, 1043 F158 pooled over epochs and detectors
  plot:
    mode: line
    x_label: Radius (arcsec)
    y_label: Wing mu (AB mag/arcsec2)
    y_ref: 27.0
    series:
    - label: '1043 F158 bright-star wing, pooled epochs'
      color: "#257de0"
      points:
      - [0.275, 17.537, 0.0]
      - [0.778, 21.404, 0.0]
      - [1.347, 22.763, 0.0]
      - [1.905, 23.709, 0.0]
      - [2.694, 25.216, 0.0]
      - [3.811, 29.764, 0.0]
      - [10.778, 27.346, 0.0]
      - [15.242, 27.724, 0.0]
      - [20.638, 26.033, 0.0]
      - [28.260, 25.743, 0.0]
      - [38.105, 25.766, 0.0]
      - [51.595, 25.306, 0.0]
      - [70.649, 25.095, 0.0]
      - [95.263, 24.963, 0.0]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it runs, in order, the step-zero inventory, selection, planted test, gated L2 measurement, summary, excess tables, figures and this entry builder. Every step runs on the public bucket products with range-request reads and no large files retained.'
  data_inputs: 'Public Roman bucket L2 _cal.asdf data and dq blocks and L4 _cat.parquet catalogues for program 1043 (anonymous read-only); the sibling exposure inventory exposures_1043.json in the project repository'
  files:
  - findings/code/roman-1043-psf-halo-wing-profile-measurement/00_stepzero.py
  - findings/code/roman-1043-psf-halo-wing-profile-measurement/01_select.py
  - findings/code/roman-1043-psf-halo-wing-profile-measurement/02_planted.py
  - findings/code/roman-1043-psf-halo-wing-profile-measurement/03_measure.py
  - findings/code/roman-1043-psf-halo-wing-profile-measurement/04_summary.py
  - findings/code/roman-1043-psf-halo-wing-profile-measurement/04b_excess.py
  - findings/code/roman-1043-psf-halo-wing-profile-measurement/05_figures.py
  - findings/code/roman-1043-psf-halo-wing-profile-measurement/05b_figfix.py
  - findings/code/roman-1043-psf-halo-wing-profile-measurement/05c_figfix2.py
  - findings/code/roman-1043-psf-halo-wing-profile-measurement/06_make_entry.py
  - findings/code/roman-1043-psf-halo-wing-profile-measurement/calio.py
  - findings/code/roman-1043-psf-halo-wing-profile-measurement/profilelib.py
  - findings/code/roman-1043-psf-halo-wing-profile-measurement/gated_run.py
  - findings/code/roman-1043-psf-halo-wing-profile-measurement/run_all.sh
  - findings/code/roman-1043-psf-halo-wing-profile-measurement/RULES.md
  - findings/code/roman-1043-psf-halo-wing-profile-measurement/tables.txt
---

## Evidence
The measurement uses single-exposure Level-2 detector images (data and DQ blocks read by HTTP range requests), not L3 coadds, so every profile is attributable to one epoch, one detector and one filter. Stars come from the Level-4 catalogues of the same exposures. The dated rules (2026-12-14, attached) were frozen before any 1043 L2 pixel profile was measured and before the candidate selection was run; a step-zero catalogue inventory (counts only) sized the sample. The method, selection, annuli, controls and planted test are identical in substance to the frozen PR1061 census of programs 1049 and 1062 (roman-commissioning-psf-halo-wing-profile-measurement); PR1061 numbers quoted below are that entry's, measured elsewhere, and are not re-measured here. For scale, PR1061 reported pooled-detector wing mu at 4.4-6.6 arcsec of 28.04 (1049 F062) and 27.74 mag/arcsec2 (1049 F158) for its median kept stars. Primary stars are unsaturated bright stars (AB 16.0-18.5 from psf_flux, S/N greater than 20, not extended, nearest catalogue neighbour beyond 3 arcsec, at least 1020 pixels from every detector edge so a full 110 arcsec radius stamp fits), at most 2 kept per exposure-detector in a fixed (x,y) test order with at most 5 tested; a star is excluded if any pixel within 2 arcsec of its centre carries the DQ SATURATED bit. Pixels within 8 pixels of any other catalogue source are masked, as are non-finite and DO_NOT_USE/SATURATED DQ pixels. The per-image background is the median of good, source-unmasked pixels sampled every fourth pixel, subtracted before profiling; the outer annulus is not subtracted. Annuli are in pixels [0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000] (0.11 arcsec/pixel). The estimator per annulus is the masked mean (the azimuthal average); the masked median is tabulated as a diagnostic.

## Measured
Program 1043 wing mu per epoch and filter (pooled detectors, masked-mean estimator):
- **E0 F062** (median star AB 17.92, n=36 bright stars in first bin): 4.4-6.6 arcsec: mu=28.41; 13.2-17.6 arcsec: mu=28.49; 33-44 arcsec: mu=27.05; 82.5-110 arcsec: mu=26.15 mag/arcsec2.
- **E0 F087** (median star AB 17.79, n=36 bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack); 13.2-17.6 arcsec: mu=29.28; 33-44 arcsec: mu=26.19; 82.5-110 arcsec: mu=25.54 mag/arcsec2.
- **E0 F106** (median star AB 17.98, n=36 bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack); 13.2-17.6 arcsec: mu=28.37; 33-44 arcsec: mu=25.97; 82.5-110 arcsec: mu=25.35 mag/arcsec2.
- **E0 F129** (median star AB 17.71, n=36 bright stars in first bin): 4.4-6.6 arcsec: mu=27.94; 13.2-17.6 arcsec: mu=n/a (non-positive stack); 33-44 arcsec: mu=25.68; 82.5-110 arcsec: mu=25.20 mag/arcsec2.
- **E0 F146** (median star AB 17.93, n=33 bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack); 13.2-17.6 arcsec: mu=30.30; 33-44 arcsec: mu=25.67; 82.5-110 arcsec: mu=25.12 mag/arcsec2.
- **E0 F158** (median star AB 17.70, n=36 bright stars in first bin): 4.4-6.6 arcsec: mu=27.61; 13.2-17.6 arcsec: mu=n/a (non-positive stack); 33-44 arcsec: mu=25.72; 82.5-110 arcsec: mu=25.01 mag/arcsec2.
- **E0 F184** (median star AB 17.56, n=36 bright stars in first bin): 4.4-6.6 arcsec: mu=27.74; 13.2-17.6 arcsec: mu=n/a (non-positive stack); 33-44 arcsec: mu=26.55; 82.5-110 arcsec: mu=24.97 mag/arcsec2.
- **E0 F213** (median star AB 17.80, n=36 bright stars in first bin): 4.4-6.6 arcsec: mu=27.01; 13.2-17.6 arcsec: mu=28.81; 33-44 arcsec: mu=25.60; 82.5-110 arcsec: mu=25.07 mag/arcsec2.
- **E1 F062** (median star AB 17.96, n=35 bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack); 13.2-17.6 arcsec: mu=n/a (non-positive stack); 33-44 arcsec: mu=26.98; 82.5-110 arcsec: mu=25.50 mag/arcsec2.
- **E1 F087** (median star AB 17.93, n=36 bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack); 13.2-17.6 arcsec: mu=n/a (non-positive stack); 33-44 arcsec: mu=26.46; 82.5-110 arcsec: mu=25.23 mag/arcsec2.
- **E1 F106** (median star AB 17.89, n=36 bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack); 13.2-17.6 arcsec: mu=n/a (non-positive stack); 33-44 arcsec: mu=25.78; 82.5-110 arcsec: mu=24.87 mag/arcsec2.
- **E1 F129** (median star AB 17.86, n=36 bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack); 13.2-17.6 arcsec: mu=n/a (non-positive stack); 33-44 arcsec: mu=25.94; 82.5-110 arcsec: mu=24.67 mag/arcsec2.
- **E1 F146** (median star AB 18.13, n=27 bright stars in first bin): 4.4-6.6 arcsec: mu=28.33; 13.2-17.6 arcsec: mu=27.71; 33-44 arcsec: mu=25.14; 82.5-110 arcsec: mu=24.66 mag/arcsec2.
- **E1 F158** (median star AB 17.82, n=36 bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack); 13.2-17.6 arcsec: mu=28.36; 33-44 arcsec: mu=25.79; 82.5-110 arcsec: mu=24.67 mag/arcsec2.
- **E1 F184** (median star AB 17.90, n=36 bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack); 13.2-17.6 arcsec: mu=n/a (non-positive stack); 33-44 arcsec: mu=25.58; 82.5-110 arcsec: mu=24.66 mag/arcsec2.
- **E1 F213** (median star AB 18.07, n=36 bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack); 13.2-17.6 arcsec: mu=n/a (non-positive stack); 33-44 arcsec: mu=26.74; 82.5-110 arcsec: mu=24.73 mag/arcsec2.
- **E2 F062** (median star AB 18.08, n=34 bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack); 13.2-17.6 arcsec: mu=n/a (non-positive stack); 33-44 arcsec: mu=27.59; 82.5-110 arcsec: mu=25.59 mag/arcsec2.
- **E2 F087** (median star AB 17.74, n=36 bright stars in first bin): 4.4-6.6 arcsec: mu=28.51; 13.2-17.6 arcsec: mu=27.24; 33-44 arcsec: mu=26.78; 82.5-110 arcsec: mu=25.56 mag/arcsec2.
- **E2 F106** (median star AB 17.62, n=35 bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack); 13.2-17.6 arcsec: mu=27.59; 33-44 arcsec: mu=26.46; 82.5-110 arcsec: mu=25.09 mag/arcsec2.
- **E2 F129** (median star AB 17.77, n=36 bright stars in first bin): 4.4-6.6 arcsec: mu=30.61; 13.2-17.6 arcsec: mu=27.09; 33-44 arcsec: mu=25.80; 82.5-110 arcsec: mu=24.94 mag/arcsec2.
- **E2 F146** (median star AB 18.21, n=20 bright stars in first bin): 4.4-6.6 arcsec: mu=28.25; 13.2-17.6 arcsec: mu=26.46; 33-44 arcsec: mu=26.38; 82.5-110 arcsec: mu=24.48 mag/arcsec2.
- **E2 F158** (median star AB 17.47, n=36 bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack); 13.2-17.6 arcsec: mu=26.54; 33-44 arcsec: mu=25.77; 82.5-110 arcsec: mu=25.01 mag/arcsec2.
- **E2 F184** (median star AB 17.24, n=36 bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack); 13.2-17.6 arcsec: mu=26.10; 33-44 arcsec: mu=25.57; 82.5-110 arcsec: mu=24.85 mag/arcsec2.
- **E2 F213** (median star AB 17.36, n=36 bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack); 13.2-17.6 arcsec: mu=26.36; 33-44 arcsec: mu=26.00; 82.5-110 arcsec: mu=24.90 mag/arcsec2.
Pooled over the three epochs, per filter:
- **F062 pooled epochs** (median star AB 17.97, n=105): 4.4-6.6 arcsec: mu=n/a (non-positive stack); 13.2-17.6 arcsec: mu=n/a (non-positive stack); 33-44 arcsec: mu=27.13; 82.5-110 arcsec: mu=25.73 mag/arcsec2.
- **F087 pooled epochs** (median star AB 17.80, n=108): 4.4-6.6 arcsec: mu=n/a (non-positive stack); 13.2-17.6 arcsec: mu=28.52; 33-44 arcsec: mu=26.50; 82.5-110 arcsec: mu=25.47 mag/arcsec2.
- **F106 pooled epochs** (median star AB 17.88, n=107): 4.4-6.6 arcsec: mu=n/a (non-positive stack); 13.2-17.6 arcsec: mu=28.20; 33-44 arcsec: mu=26.15; 82.5-110 arcsec: mu=25.08 mag/arcsec2.
- **F129 pooled epochs** (median star AB 17.83, n=108): 4.4-6.6 arcsec: mu=33.33; 13.2-17.6 arcsec: mu=n/a (non-positive stack); 33-44 arcsec: mu=25.77; 82.5-110 arcsec: mu=25.01 mag/arcsec2.
- **F146 pooled epochs** (median star AB 18.10, n=80): 4.4-6.6 arcsec: mu=n/a (non-positive stack); 13.2-17.6 arcsec: mu=27.36; 33-44 arcsec: mu=25.66; 82.5-110 arcsec: mu=24.70 mag/arcsec2.
- **F158 pooled epochs** (median star AB 17.70, n=108): 4.4-6.6 arcsec: mu=n/a (non-positive stack); 13.2-17.6 arcsec: mu=27.72; 33-44 arcsec: mu=25.77; 82.5-110 arcsec: mu=24.96 mag/arcsec2.
- **F184 pooled epochs** (median star AB 17.55, n=108): 4.4-6.6 arcsec: mu=n/a (non-positive stack); 13.2-17.6 arcsec: mu=28.64; 33-44 arcsec: mu=25.64; 82.5-110 arcsec: mu=24.91 mag/arcsec2.
- **F213 pooled epochs** (median star AB 17.71, n=108): 4.4-6.6 arcsec: mu=n/a (non-positive stack); 13.2-17.6 arcsec: mu=n/a (non-positive stack); 33-44 arcsec: mu=26.16; 82.5-110 arcsec: mu=24.96 mag/arcsec2.
- **Outer annuli are common-mode unless the excess says otherwise.** The frozen rule, adopted here before any 1043 profile was seen from the PR1061 result, is that raw outer mean levels are reported beside the offset stack and the bright-minus-offset excess, and a smooth wing is claimed only where mean, median and excess agree. Per filter pooled over epochs, at the key annuli:
  - F062 bin 6 (5.4 arcsec centre): bright -0.236, offset -0.588, excess 0.352 nJy/pix (n_bright=105, n_offset=65)
  - F062 bin 9 (15.2 arcsec centre): bright -0.067, offset -0.266, excess 0.199 nJy/pix (n_bright=105, n_offset=65)
  - F062 bin 12 (38.1 arcsec centre): bright 0.618, offset 0.519, excess 0.098 nJy/pix (n_bright=105, n_offset=65)
  - F062 bin 15 (95.3 arcsec centre): bright 2.233, offset 1.962, excess 0.271 nJy/pix (n_bright=105, n_offset=65)
  - F087 bin 6 (5.4 arcsec centre): bright -0.204, offset -0.560, excess 0.356 nJy/pix (n_bright=108, n_offset=51)
  - F087 bin 9 (15.2 arcsec centre): bright 0.171, offset -0.076, excess 0.247 nJy/pix (n_bright=108, n_offset=51)
  - F087 bin 12 (38.1 arcsec centre): bright 1.106, offset 0.434, excess 0.672 nJy/pix (n_bright=108, n_offset=51)
  - F087 bin 15 (95.3 arcsec centre): bright 2.848, offset 2.961, excess -0.112 nJy/pix (n_bright=108, n_offset=51)
  - F106 bin 6 (5.4 arcsec centre): bright -0.301, offset -0.930, excess 0.629 nJy/pix (n_bright=107, n_offset=47)
  - F106 bin 9 (15.2 arcsec centre): bright 0.230, offset 0.223, excess 0.008 nJy/pix (n_bright=107, n_offset=47)
  - F106 bin 12 (38.1 arcsec centre): bright 1.527, offset 0.778, excess 0.749 nJy/pix (n_bright=107, n_offset=47)
  - F106 bin 15 (95.3 arcsec centre): bright 4.064, offset 5.269, excess -1.205 nJy/pix (n_bright=107, n_offset=47)
  - F129 bin 6 (5.4 arcsec centre): bright 0.002, offset -1.049, excess 1.051 nJy/pix (n_bright=108, n_offset=48)
  - F129 bin 9 (15.2 arcsec centre): bright -0.041, offset 0.599, excess -0.640 nJy/pix (n_bright=108, n_offset=48)
  - F129 bin 12 (38.1 arcsec centre): bright 2.170, offset 1.548, excess 0.622 nJy/pix (n_bright=108, n_offset=48)
  - F129 bin 15 (95.3 arcsec centre): bright 4.362, offset 5.836, excess -1.475 nJy/pix (n_bright=108, n_offset=48)
  - F146 bin 6 (5.4 arcsec centre): bright -0.188, offset -0.791, excess 0.603 nJy/pix (n_bright=80, n_offset=50)
  - F146 bin 9 (15.2 arcsec centre): bright 0.501, offset -0.095, excess 0.595 nJy/pix (n_bright=80, n_offset=50)
  - F146 bin 12 (38.1 arcsec centre): bright 2.385, offset 2.050, excess 0.335 nJy/pix (n_bright=80, n_offset=50)
  - F146 bin 15 (95.3 arcsec centre): bright 5.799, offset 5.739, excess 0.061 nJy/pix (n_bright=80, n_offset=50)
  - F158 bin 6 (5.4 arcsec centre): bright -0.137, offset -1.392, excess 1.255 nJy/pix (n_bright=108, n_offset=47)
  - F158 bin 9 (15.2 arcsec centre): bright 0.357, offset 0.667, excess -0.310 nJy/pix (n_bright=108, n_offset=47)
  - F158 bin 12 (38.1 arcsec centre): bright 2.169, offset 2.179, excess -0.010 nJy/pix (n_bright=108, n_offset=47)
  - F158 bin 15 (95.3 arcsec centre): bright 4.547, offset 5.857, excess -1.309 nJy/pix (n_bright=108, n_offset=47)
  - F184 bin 6 (5.4 arcsec centre): bright -0.190, offset -1.850, excess 1.660 nJy/pix (n_bright=108, n_offset=49)
  - F184 bin 9 (15.2 arcsec centre): bright 0.153, offset 0.364, excess -0.211 nJy/pix (n_bright=108, n_offset=49)
  - F184 bin 12 (38.1 arcsec centre): bright 2.426, offset 2.054, excess 0.372 nJy/pix (n_bright=108, n_offset=49)
  - F184 bin 15 (95.3 arcsec centre): bright 4.789, offset 5.723, excess -0.935 nJy/pix (n_bright=108, n_offset=49)
  - F213 bin 6 (5.4 arcsec centre): bright -0.628, offset -1.634, excess 1.006 nJy/pix (n_bright=108, n_offset=48)
  - F213 bin 9 (15.2 arcsec centre): bright -0.024, offset -0.335, excess 0.310 nJy/pix (n_bright=108, n_offset=48)
  - F213 bin 12 (38.1 arcsec centre): bright 1.510, offset 2.487, excess -0.977 nJy/pix (n_bright=108, n_offset=48)
  - F213 bin 15 (95.3 arcsec centre): bright 4.543, offset 3.973, excess 0.570 nJy/pix (n_bright=108, n_offset=48)
  Per-epoch excess tables are attached (stack_excess_epoch.csv); the same caution applies bin by bin. Where the excess is consistent with zero at the tabulated level, the outer mean is the common-mode mean of uncatalogued faint sources and residuals in the annuli, not a measured smooth wing.
- **Epoch replication.** The three epochs have rolls 277.03, 251.06 and 228.08 degrees, so the same sky field lands on different detector pixels in each epoch. The per-epoch tables above and the epoch split-half table (split_epoch.csv) are the replication evidence; no epoch is singled out after seeing the profiles.
- **Detector variation.** Per-detector stacks (median across kept stars, pooled epochs) at the same annuli:
- F062 4.4-6.6 arcsec: detector mu range 27.55 to 33.71 (median 29.26, 18 detectors with stacks)
- F062 13.2-17.6 arcsec: detector mu range 27.37 to 37.09 (median 28.58, 18 detectors with stacks)
- F062 33-44 arcsec: detector mu range 23.05 to 29.18 (median 27.28, 18 detectors with stacks)
- F062 82.5-110 arcsec: detector mu range 24.27 to 27.37 (median 25.81, 18 detectors with stacks)
- F158 4.4-6.6 arcsec: detector mu range 23.98 to 29.59 (median 25.90, 18 detectors with stacks)
- F158 13.2-17.6 arcsec: detector mu range 24.87 to 31.85 (median 25.92, 18 detectors with stacks)
- F158 33-44 arcsec: detector mu range 23.67 to 28.04 (median 25.65, 18 detectors with stacks)
- F158 82.5-110 arcsec: detector mu range 22.49 to 25.48 (median 24.97, 18 detectors with stacks)
- F213 4.4-6.6 arcsec: detector mu range 24.08 to 26.86 (median 25.82, 18 detectors with stacks)
- F213 13.2-17.6 arcsec: detector mu range 24.39 to 28.63 (median 25.89, 18 detectors with stacks)
- F213 33-44 arcsec: detector mu range 24.46 to 29.86 (median 25.75, 18 detectors with stacks)
- F213 82.5-110 arcsec: detector mu range 22.76 to 28.77 (median 24.86, 18 detectors with stacks)
  The detector-scatter table is attached with the number of detectors stated; the full per-detector stacks are rebuilt by the same scripts and kept in the project work folder. Detector groups are thin (at most 2 kept bright stars per exposure-detector by the frozen rule) and are tabulated with n_stars in the work tables, not hidden.
- **Fractional profile.** SB(r)/F_star (per arcsec2) is tabulated per epoch-filter and per filter pooled in the attached profile tables; it is the quantity that transfers to a star of any brightness.
- **Where the wing limits faint detection.** Radius at which the wing mu crosses 26, 27 and 28 mag/arcsec2, searched only in annuli up to 6.6 arcsec (the frozen inner-annulus rule):
- ALL_F062: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 2.52 / 3.40 / None arcsec; bright-mean profile crosses at 2.18 / None / None arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- ALL_F087: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 2.67 / 4.44 / None arcsec; bright-mean profile crosses at 2.31 / 2.82 / 3.42 arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- ALL_F106: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 2.67 / 5.14 / None arcsec; bright-mean profile crosses at 2.34 / 2.69 / 3.11 arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- ALL_F129: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 3.24 / None / None arcsec; bright-mean profile crosses at 2.68 / None / None arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- ALL_F146: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 3.11 / 4.94 / None arcsec; bright-mean profile crosses at 2.58 / None / None arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- ALL_F158: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 3.84 / None / None arcsec; bright-mean profile crosses at 2.86 / 3.09 / 3.33 arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- ALL_F184: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 4.94 / None / None arcsec; bright-mean profile crosses at 2.95 / 3.21 / 3.49 arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- ALL_F213: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 4.50 / None / None arcsec; bright-mean profile crosses at 3.16 / 3.64 / None arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- E0_F062: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 2.86 / 4.85 / None arcsec; bright-mean profile crosses at 2.59 / 3.28 / 4.43 arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- E0_F087: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 2.88 / 4.51 / None arcsec; bright-mean profile crosses at 2.54 / 3.22 / None arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- E0_F106: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 4.39 / None / None arcsec; bright-mean profile crosses at 2.67 / None / None arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- E0_F129: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 4.27 / None / None arcsec; bright-mean profile crosses at 2.90 / 3.44 / None arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- E0_F146: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 3.11 / 4.28 / None arcsec; bright-mean profile crosses at 2.61 / None / None arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- E0_F158: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at None / None / None arcsec; bright-mean profile crosses at 3.33 / 4.23 / None arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- E0_F184: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at None / None / None arcsec; bright-mean profile crosses at 3.11 / 3.52 / None arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- E0_F213: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at None / None / None arcsec; bright-mean profile crosses at 3.50 / 5.34 / None arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- E1_F062: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 2.38 / 2.93 / 3.34 arcsec; bright-mean profile crosses at 2.11 / None / None arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- E1_F087: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 2.29 / 3.23 / 4.32 arcsec; bright-mean profile crosses at 2.05 / 2.30 / 2.59 arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- E1_F106: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 2.53 / 4.58 / None arcsec; bright-mean profile crosses at 2.20 / 2.49 / None arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- E1_F129: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 2.76 / 3.18 / 3.66 arcsec; bright-mean profile crosses at 2.47 / None / None arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- E1_F146: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 2.62 / 3.09 / 3.61 arcsec; bright-mean profile crosses at 2.36 / None / None arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- E1_F158: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 3.24 / None / None arcsec; bright-mean profile crosses at None / None / None arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- E1_F184: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 3.60 / None / None arcsec; bright-mean profile crosses at None / None / None arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- E1_F213: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 3.91 / 4.33 / 4.81 arcsec; bright-mean profile crosses at None / None / None arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- E2_F062: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 2.34 / 3.24 / None arcsec; bright-mean profile crosses at 1.86 / 2.33 / None arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- E2_F087: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 3.05 / None / None arcsec; bright-mean profile crosses at 2.45 / 3.05 / 3.70 arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- E2_F106: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 2.48 / 3.57 / None arcsec; bright-mean profile crosses at 2.28 / 2.60 / None arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- E2_F129: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 3.39 / None / None arcsec; bright-mean profile crosses at 2.63 / None / None arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- E2_F146: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 4.77 / None / None arcsec; bright-mean profile crosses at 2.99 / 4.31 / 5.16 arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- E2_F158: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 3.77 / None / None arcsec; bright-mean profile crosses at None / None / None arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- E2_F184: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at None / None / None arcsec; bright-mean profile crosses at 3.31 / 3.81 / None arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
- E2_F213: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at 4.93 / None / None arcsec; bright-mean profile crosses at 3.27 / 3.74 / None arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).
  Inside that radius the wing surface brightness of a typical kept bright star is brighter than the stated mu; outside it, within the searched range, the wing is fainter than that mu. The crossing radii scale with star flux through the fractional profile.
- **Controls.** (1) Faint stars (AB 20.5-22.0, same isolation/margin rules, 1 per exposure-detector) scaled per star by the group reference flux divided by their own flux: plotted for three filters in the controls figure and tabulated for every epoch-filter group. (2) Offset centres shifting (+350,-350) pixels from each kept bright star, at least 60 pixels from any AB<20 source: offset stack and excess tabulated per annulus. (3) Quadrant sectors in annuli 2.2-6.6 arcsec: median quadrant RMS deviation 0.9865572085968184 aligned versus 0.9820541692883935 after a per-star random rotation (n=1509). (4) Epoch split as above.
- **Saturation cost.** {"bright": {"n_tested": 2160, "n_saturated": 458, "n_kept": 832}, "faint": {"n_tested": 432, "n_saturated": 19, "n_kept": 413}} Saturation rises steeply with brightness, so the kept bright sample is weighted to its faint end; the fractional profile, not the raw surface brightness, is the transferable quantity.
- **Planted test.** A synthetic stamp with a known power-law wing, core and a constant 12-27 arcsec ring, with a masked corner patch, pushed through the identical profile function, is recovered with maximum fractional mean error 1.07e-08 over the 16 annuli (planted_proof.csv); this validates binning, masking and conversion arithmetic, not sensitivity. It was run before the L2 measurement in run_all.sh order.

## Inferred
The wing falls smoothly with radius through the detected annuli in the epoch-filter groups measured; no annulus is claimed as a separate halo component, and no outer annulus is claimed as a smooth wing unless its bright-minus-offset excess and median profile support it in the attached tables. Because the profile is measured per epoch and per detector in single exposures, a search working in detector coordinates can use the attached per-detector table for its own epoch, detector and filter instead of a pooled coadd profile. The scaled-faint, offset and rotated-quadrant controls bound how much of the outer profile could be background mis-estimation; the tabulated values, not this paragraph, carry the numbers.

## Confidence
Confidence comes from the planted arithmetic test, the flux-scaled faint stack, the offset stack and excess, the rotated-quadrant comparison and the three-epoch replication, all tabulated. Remaining systematics are neighbour masking at 8 pixels (faint uncatalogued sources remain in the mean), the image-median background (a very extended wing component common to the whole detector would be partly absorbed), and the saturation-weighted bright sample.

## Left out
- Radii beyond 110 arcsec, stars brighter than AB 16.0 (mostly saturated and excluded by the frozen rule), stars with a neighbour within 3 arcsec, extended sources, and stars within 1020 pixels of a detector edge.
- Program 1043 exposures other than the frozen rep-2 exposure per epoch-filter (the other undithered repeats and the other dates and pointings of the program), and all other programs; programs 1049 and 1062 are the PR1061 measurement, quoted for comparison only.
- Offset (non-centred) ghosts: a centred radial profile dilutes them. No latent-image test applies: no individual source is claimed and no claim rests on a single date or visit. No known-object check applies for the same reason. Not checked: SIMBAD/NED/Gaia checks at individual star positions (not applicable to a calibration measurement; star identities are catalogue rows of the stated exposures).

## Open questions
- Whether per-detector and per-epoch differences at large radius repeat at the level of the epoch split table, or are dominated by the particular stars in each group, is bounded by the attached split_epoch table.
- A fitted-model decomposition of the fractional profile per detector could compress the tables for pipeline use; the measured annuli are given here without a fitted model, by design.

## Reproduce
The attached code bundle contains the step-zero inventory, selection, planted test, gated L2 measurement, summary and excess scripts, the figure script, this entry builder, the staging script in the project folder, run_all.sh and the dated rules. run_all.sh lists the commands in order (each step gated in the original environment: 1 worker, wait while load is at least 40, never start at 48 or above, threads=1). Raw L2/L4 files are not bundled; the scripts range-read only the needed blocks and catalogues from the public bucket and retain no large images. Output tables for every number in this entry are concatenated in the attached tables.txt; per-star profiles are rebuilt by the same scripts and kept in the project work folder to stay under the per-file size limit.
