---
id: roman-m13-1055-stare-psf-halo-wing-profile-measurement
name: 'Roman M13 (1055) stare PSF halo: bright-star wing radial profiles split by cluster radius'
short_description: 'M13 (program 1055) staring-field bright-star PSF wing profiles to 110 arcsec, split by cluster radius'
claim: 'A frozen measurement of the Roman WFI bright-star PSF wing (halo) profile in the M13 staring field (program 1055) from single-exposure Level-2 detector images (16 exposures: F146 stare, dither NONE, every 180th exposure in each of the two visits, plus the first visit-02 exposure in each of F062, F087, F106, F129, F158, F184 and F213; all 18 detectors). 190 unsaturated bright stars (AB 16.0-18.5, nearest neighbour beyond 3 arcsec, full 110 arcsec stamp), 122 faint-star controls scaled by flux and 102 offset-centre controls are processed identically to the deep-field per-detector halo measurement (muse_psfhalo, programs 1049/1062) and are not a repeat of it: this field is the crowded M13 globular-cluster stare, so every F146 stack is also split by cluster-centric radial stratum (core r<5 arcmin, mid 5-10 arcmin, outer >=10 arcmin from 250.4234, +36.4615) as a mandatory crowding control, with the neighbour-masked fraction and the isolated-star yield per stratum tabulated. The azimuthally averaged wing is reported as surface brightness mu(r) and as a fraction of the star flux per arcsec2 in 16 annuli from 0 to 110 arcsec, per filter, visit and detector and per radial stratum. No source candidate is claimed; this is the wing calibration for faint-source work in the crowded stare.'
claim_type: measurement
status: candidate
kind: psf-halo-wing-profile-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-14'
viewer: figure
images:
  figure: findings/assets/roman-m13-1055-stare-psf-halo-wing-profile-measurement/fig_profile_filter.png
  figure_caption: 'Azimuthally averaged bright-star wing surface brightness for M13 program 1055 (mu_AB at left, fainter is larger; fractional profile at right). Crosses in the left panel are the flux-scaled faint-star control stack. F146 stare lines are the two visits; single-exposure secondary filters are visit 02.'
  cutouts:
  - src: findings/assets/roman-m13-1055-stare-psf-halo-wing-profile-measurement/fig_radial.png
    label: 'Mandatory crowding split: F146 wing mu (left) and bright-minus-offset excess (right) per cluster-radial stratum (core r<5, mid 5-10, outer >=10 arcmin).'
  - src: findings/assets/roman-m13-1055-stare-psf-halo-wing-profile-measurement/fig_profile_detector.png
    label: 'Per-detector F146 wing mu at four annuli: visit 01 primary (left); visit 02 Tier B (right, primary yield is zero in visit 02 - see Amendment A1).'
  - src: findings/assets/roman-m13-1055-stare-psf-halo-wing-profile-measurement/fig_stamps.png
    label: 'Example bright-star stamps (log stretch, background-subtracted) with annuli at 4.4, 17.6 and 44 arcsec marked; first kept star per filter and visit.'
  - src: findings/assets/roman-m13-1055-stare-psf-halo-wing-profile-measurement/fig_controls.png
    label: 'Controls: offset-centre stack (expect zero) and quadrant anisotropy aligned versus rotated.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1055 M13 stare F146 halo wing profile
- M13 globular cluster staring field 1055 PSF wing radial strata
summary_rows:
- label: Sample
  value: '16 exposures, program 1055 only, 5 filter-visit groups x 18 detectors; 190 bright stars kept'
  dim: 'AB 16.0-18.5, S/N>20, neighbour >3 arcsec, 1020 pix margin, unsaturated core; saturation counts in tables'
- label: Wing profile
  value: 'mu(r) and SB(r)/F_star in 16 annuli, 0-110 arcsec'
  dim: 'per filter, visit and detector, and per cluster-radial stratum; masked mean per annulus, image background subtracted'
- label: Radial crowding splits
  value: 'core r<5, mid 5-10, outer >=10 arcmin from M13 centre'
  dim: 'F146 stacks per stratum with bright-minus-offset excess and masked-fraction/yield tables'
- label: Controls
  value: '122 flux-scaled faint stars, 102 offset centres, rotated-quadrant comparison'
  dim: 'offset stack and quadrant RMS in fig_controls.png and summary tables'
- label: Saturation cost
  value: '{"bright": {"n_tested": 539, "n_saturated": 206, "n_kept": 190}, "brightB": {"n_tested": 789, "n_saturated": 317, "n_kept": 311}, "brightC": {"n_tested": 64, "n_saturated": 14, "n_kept": 28}, "faint": {"n_tested": 134, "n_saturated": 12, "n_kept": 122}, "faintB": {"n_tested": 272, "n_saturated": 16, "n_kept": 256}}'
  dim: 'stars with a SATURATED DQ pixel within 2 arcsec of centre are excluded, by tested rank'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1055 (M13 stare); data processed and served by the Roman Science Operations Center at STScI (MAST).'
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1055 M13 stare
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Bright-star wing surface brightness vs radius, 1055 F146 visit 01 pooled over detectors
  plot:
    mode: line
    x_label: Radius (arcsec)
    y_label: Wing mu (AB mag/arcsec2)
    y_ref: 27.0
    series:
    - label: '1055 F146 visit01 bright-star wing'
      color: "#257de0"
      points:
      - [0.275, 18.187, 0.0]
      - [0.778, 22.169, 0.0]
      - [1.347, 23.507, 0.0]
      - [1.905, 24.543, 0.0]
      - [2.694, 25.999, 0.0]
      - [3.811, 27.818, 0.0]
      - [15.242, 30.248, 0.0]
      - [20.638, 28.866, 0.0]
      - [28.260, 28.202, 0.0]
      - [38.105, 26.606, 0.0]
      - [51.595, 26.511, 0.0]
      - [70.649, 26.475, 0.0]
      - [95.263, 26.050, 0.0]
reproduce:
  command: 'bash findings/code/roman-m13-1055-stare-psf-halo-wing-profile-measurement/run_all.sh (run from the project root on kurn; each step load-gated: start only while 1-min load <40, never >=48, 1 worker, nice -n 19 ionice -c3, single-threaded; rebuilds the tables from the public bucket L2/L4 products by range-request reads, no large images retained)'
  data_inputs: 'Public Roman bucket roman/public/1055: L2 _cal.asdf data/dq blocks and L4 _cat.parquet catalogues (anonymous read-only range requests); exposure index data/index/exposures_1055.csv in the project repository; M13 centre (250.4234, +36.4615) from the visit-01 exposure target. Frozen dated rules are attached (RULES.md); the step-zero catalogue inventory (counts only, by filter, visit, magnitude, isolation and cluster-radial stratum) preceded the freeze and no L2 pixel profile was measured before it.'
  files:
  - path: findings/code/roman-m13-1055-stare-psf-halo-wing-profile-measurement/run_all.sh
    label: 'attached code bundle run_all.sh'
  - path: findings/code/roman-m13-1055-stare-psf-halo-wing-profile-measurement/RULES.md
    label: 'attached dated frozen rules muse_m13halo'
  - path: findings/code/roman-m13-1055-stare-psf-halo-wing-profile-measurement/gated_run.py
    label: 'attached file gated_run.py'
  - path: findings/code/roman-m13-1055-stare-psf-halo-wing-profile-measurement/calio.py
    label: 'attached file calio.py'
  - path: findings/code/roman-m13-1055-stare-psf-halo-wing-profile-measurement/profilelib.py
    label: 'attached file profilelib.py'
  - path: findings/code/roman-m13-1055-stare-psf-halo-wing-profile-measurement/00_stepzero.py
    label: 'attached file 00_stepzero.py'
  - path: findings/code/roman-m13-1055-stare-psf-halo-wing-profile-measurement/00b_diag.py
    label: 'attached file 00b_diag.py'
  - path: findings/code/roman-m13-1055-stare-psf-halo-wing-profile-measurement/01_select.py
    label: 'attached file 01_select.py'
  - path: findings/code/roman-m13-1055-stare-psf-halo-wing-profile-measurement/02_planted.py
    label: 'attached file 02_planted.py'
  - path: findings/code/roman-m13-1055-stare-psf-halo-wing-profile-measurement/03_measure.py
    label: 'attached file 03_measure.py'
  - path: findings/code/roman-m13-1055-stare-psf-halo-wing-profile-measurement/04_summary.py
    label: 'attached file 04_summary.py'
  - path: findings/code/roman-m13-1055-stare-psf-halo-wing-profile-measurement/04b_excess.py
    label: 'attached file 04b_excess.py'
  - path: findings/code/roman-m13-1055-stare-psf-halo-wing-profile-measurement/05_figures.py
    label: 'attached file 05_figures.py'
  - path: findings/code/roman-m13-1055-stare-psf-halo-wing-profile-measurement/05b_figfix.py
    label: 'attached file 05b_figfix.py'
  - path: findings/code/roman-m13-1055-stare-psf-halo-wing-profile-measurement/05c_figfix2.py
    label: 'attached file 05c_figfix2.py'
  - path: findings/code/roman-m13-1055-stare-psf-halo-wing-profile-measurement/06_make_entry.py
    label: 'attached file 06_make_entry.py'
  - path: findings/code/roman-m13-1055-stare-psf-halo-wing-profile-measurement/tables.txt
    label: 'attached file tables.txt'
---

## Evidence
The measurement uses single-exposure Level-2 detector images (data and DQ blocks read by HTTP range requests), not L3 coadds or the aggregated stare catalogues, so every profile is attributable to one detector, filter and visit. Stars come from the Level-4 catalogues of the same exposures. The dated rules (2026-12-14, attached) were frozen before any L2 pixel profile was measured for this task; a step-zero catalogue inventory (counts only, including the isolated bright-star yield per cluster-radial stratum) sized the exposure plan. Primary stars are unsaturated bright stars (AB 16.0-18.5 from psf_flux, S/N>20, not extended, nearest catalogue neighbour beyond 3 arcsec, at least 1020 pixels from every detector edge so a full 110 arcsec radius stamp fits), at most 2 kept per exposure-detector in a fixed (x,y) test order with at most 5 tested; a star is excluded if any pixel within 2 arcsec of its centre carries the DQ SATURATED bit. Pixels within 8 pixels of any other catalogue source are masked, as are non-finite and DO_NOT_USE/SATURATED DQ pixels. The per-image background is the median of good, source-unmasked pixels sampled every fourth pixel, subtracted before profiling; the outer annulus is not subtracted. Annuli are in pixels [0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000] (0.11 arcsec/pixel). The estimator per annulus is the masked mean (the azimuthal average); the masked median is tabulated as a diagnostic. Crowding is handled two ways, both frozen: the neighbour mask above, and mandatory radial splits by the star cluster-centric separation from the M13 centre (250.4234, +36.4615): core r<5 arcmin, mid 5-10 arcmin, outer >=10 arcmin. The isolated-star yield and the masked fraction fall steeply toward the core in this field, so a pooled profile that hid the strata would mix a nearly empty core sample with the outer field; every F146 radial stack is therefore reported separately with its n_stars, and the offset control is matched by stratum.

## Measured
- **F062 visit02** (median star AB 16.96, n=1 bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 13.2-17.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 33-44 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 82.5-110 arcsec: mu=30.75 mag/arcsec2.
- **F146 visit01** (median star AB 18.31, n=98 bright stars in first bin): 4.4-6.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 13.2-17.6 arcsec: mu=30.25 mag/arcsec2; 33-44 arcsec: mu=26.61 mag/arcsec2; 82.5-110 arcsec: mu=26.05 mag/arcsec2.
- **F158 visit02** (median star AB 17.70, n=25 bright stars in first bin): 4.4-6.6 arcsec: mu=28.80 mag/arcsec2; 13.2-17.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 33-44 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 82.5-110 arcsec: mu=27.00 mag/arcsec2.
- **F184 visit02** (median star AB 17.73, n=34 bright stars in first bin): 4.4-6.6 arcsec: mu=29.04 mag/arcsec2; 13.2-17.6 arcsec: mu=n/a (non-positive stack) mag/arcsec2; 33-44 arcsec: mu=27.99 mag/arcsec2; 82.5-110 arcsec: mu=26.83 mag/arcsec2.
- **F213 visit02** (median star AB 17.83, n=32 bright stars in first bin): 4.4-6.6 arcsec: mu=26.86 mag/arcsec2; 13.2-17.6 arcsec: mu=27.77 mag/arcsec2; 33-44 arcsec: mu=27.43 mag/arcsec2; 82.5-110 arcsec: mu=26.38 mag/arcsec2.
- **Outer annuli and common mode.** The headline values at 13-110 arcsec are the frozen masked-mean estimator. As in the deep-field halo measurement, the offset-centre control stack and the bright MEDIAN profile must be read with them before any outer level is called a smooth wing: the bright-minus-offset excess table (stack_excess_over_offset.csv per filter-visit, and stack_f146_radial_excess.csv per F146 radial stratum) is the wing estimate beyond the core. Where the excess is consistent with zero, no smooth-wing detection is claimed at that radius, whatever the raw mean level (uncatalogued-source mean and common-mode residuals dominate the raw outer mean in a crowded cluster field even more than in the deep fields).
- **Radial crowding splits (F146, visits pooled).** Bright-minus-offset excess and bright mu per stratum at the headline annuli:
- F146 stratum mid_5-10: bin 4.4-6.6 arcsec: bright mu=n/a (non-positive stack), excess over offset=0.378 nJy/pix (bright -0.175, offset -0.554; n_bright=24, n_offset=15)
- F146 stratum mid_5-10: bin 13.2-17.6 arcsec: bright mu=27.85, excess over offset=0.702 nJy/pix (bright 0.319, offset -0.383; n_bright=24, n_offset=15)
- F146 stratum mid_5-10: bin 33-44 arcsec: bright mu=25.07, excess over offset=3.840 nJy/pix (bright 4.105, offset 0.266; n_bright=24, n_offset=15)
- F146 stratum mid_5-10: bin 82.5-110 arcsec: bright mu=25.71, excess over offset=1.759 nJy/pix (bright 2.276, offset 0.516; n_bright=24, n_offset=15)
- F146 stratum outer_>=10: bin 4.4-6.6 arcsec: bright mu=n/a (non-positive stack), excess over offset=0.030 nJy/pix (bright -0.006, offset -0.037; n_bright=74, n_offset=35)
- F146 stratum outer_>=10: bin 13.2-17.6 arcsec: bright mu=30.99, excess over offset=-0.171 nJy/pix (bright 0.018, offset 0.189; n_bright=74, n_offset=35)
- F146 stratum outer_>=10: bin 33-44 arcsec: bright mu=26.67, excess over offset=0.233 nJy/pix (bright 0.943, offset 0.710; n_bright=74, n_offset=35)
- F146 stratum outer_>=10: bin 82.5-110 arcsec: bright mu=26.57, excess over offset=-0.245 nJy/pix (bright 1.036, offset 1.281; n_bright=74, n_offset=35)
  Strata with no kept star, or with a single kept star, are stated by their counts in the tables and are not interpreted. In particular the primary core stratum (r<5 arcmin, nn>3 arcsec) has zero candidates in every filter-visit at step zero (11574 bright rows with nn unrestricted in the F146 visit01 core, none with nn>3 arcsec): the core is crowding-limited for isolated-star work, and that zero yield is itself a headline crowding number for this field.
- **Secondary tiers (Amendment A1, frozen before any pixel profile from step-zero catalogue counts; never pooled with primary).** Tier B repeats the primary cuts on the is_extended==True complement rows (the visit02 catalogue flags essentially every bright row extended: 80/80 in the diagnostic exposure vs 1/140 in visit01), rescuing F146 visit02 and the F087/F106/F129 secondaries as a labelled sensitivity tier. Tier C (bright, 2<nn<=3 arcsec, core r<5 arcmin only) is the core diagnostic: its inner annuli carry the neighbour caveat and it is not pooled anywhere.
- Tier B (is_extended complement, Amendment A1) F062 visit02 bin 4.4-6.6 arcsec: bright mu=26.82, excess over offset=1.248 nJy/pix (n_bright=31, n_offset=24)
- Tier B (is_extended complement, Amendment A1) F062 visit02 bin 33-44 arcsec: bright mu=27.67, excess over offset=0.246 nJy/pix (n_bright=31, n_offset=24)
- Tier B (is_extended complement, Amendment A1) F087 visit02 bin 4.4-6.6 arcsec: bright mu=28.38, excess over offset=0.536 nJy/pix (n_bright=34, n_offset=22)
- Tier B (is_extended complement, Amendment A1) F087 visit02 bin 33-44 arcsec: bright mu=n/a (non-positive stack), excess over offset=-0.071 nJy/pix (n_bright=34, n_offset=22)
- Tier B (is_extended complement, Amendment A1) F106 visit02 bin 4.4-6.6 arcsec: bright mu=30.45, excess over offset=0.530 nJy/pix (n_bright=34, n_offset=21)
- Tier B (is_extended complement, Amendment A1) F106 visit02 bin 33-44 arcsec: bright mu=27.54, excess over offset=0.240 nJy/pix (n_bright=34, n_offset=21)
- Tier B (is_extended complement, Amendment A1) F129 visit02 bin 4.4-6.6 arcsec: bright mu=28.06, excess over offset=0.707 nJy/pix (n_bright=34, n_offset=19)
- Tier B (is_extended complement, Amendment A1) F129 visit02 bin 33-44 arcsec: bright mu=28.51, excess over offset=-0.172 nJy/pix (n_bright=34, n_offset=19)
- Tier B (is_extended complement, Amendment A1) F146 visit01 bin 4.4-6.6 arcsec: bright mu=26.09, excess over offset=-26.207 nJy/pix (n_bright=18, n_offset=12)
- Tier B (is_extended complement, Amendment A1) F146 visit01 bin 33-44 arcsec: bright mu=25.14, excess over offset=-67.745 nJy/pix (n_bright=18, n_offset=12)
- Tier B (is_extended complement, Amendment A1) F146 visit02 bin 4.4-6.6 arcsec: bright mu=n/a (non-positive stack), excess over offset=0.648 nJy/pix (n_bright=134, n_offset=77)
- Tier B (is_extended complement, Amendment A1) F146 visit02 bin 33-44 arcsec: bright mu=28.97, excess over offset=0.152 nJy/pix (n_bright=134, n_offset=77)
- Tier B (is_extended complement, Amendment A1) F158 visit02 bin 4.4-6.6 arcsec: bright mu=27.03, excess over offset=-0.531 nJy/pix (n_bright=15, n_offset=6)
- Tier B (is_extended complement, Amendment A1) F158 visit02 bin 33-44 arcsec: bright mu=27.95, excess over offset=-0.652 nJy/pix (n_bright=15, n_offset=6)
- Tier B (is_extended complement, Amendment A1) F184 visit02 bin 4.4-6.6 arcsec: bright mu=25.80, excess over offset=0.314 nJy/pix (n_bright=7, n_offset=4)
- Tier B (is_extended complement, Amendment A1) F184 visit02 bin 33-44 arcsec: bright mu=24.61, excess over offset=6.247 nJy/pix (n_bright=7, n_offset=4)
- Tier B (is_extended complement, Amendment A1) F213 visit02 bin 4.4-6.6 arcsec: bright mu=19.48, excess over offset=709.180 nJy/pix (n_bright=4, n_offset=2)
- Tier B (is_extended complement, Amendment A1) F213 visit02 bin 33-44 arcsec: bright mu=20.85, excess over offset=200.369 nJy/pix (n_bright=4, n_offset=2)
- **Detector variation.** Per-detector stacks (median across the kept stars of that detector) at the same annuli:
- F146 visit01 4.4-6.6 arcsec: detector mu range 20.42 to 28.74 (median 25.32, 16 detectors)
- F146 visit01 13.2-17.6 arcsec: detector mu range 20.81 to 30.07 (median 27.23, 16 detectors)
- F146 visit01 33-44 arcsec: detector mu range 22.33 to 28.69 (median 25.13, 16 detectors)
- F146 visit01 82.5-110 arcsec: detector mu range 22.21 to 28.47 (median 26.27, 16 detectors)
- F158 visit02 4.4-6.6 arcsec: detector mu range 24.62 to 28.75 (median 26.62, 13 detectors)
- F158 visit02 13.2-17.6 arcsec: detector mu range 27.05 to 27.77 (median 27.55, 13 detectors)
- F158 visit02 33-44 arcsec: detector mu range 23.85 to 26.45 (median 25.01, 13 detectors)
- F158 visit02 82.5-110 arcsec: detector mu range 23.86 to 27.73 (median 26.55, 13 detectors)
- F062 visit02 4.4-6.6 arcsec: detector mu range n/a (non-positive stack) to n/a (non-positive stack) (median n/a (non-positive stack), 1 detectors)
- F062 visit02 13.2-17.6 arcsec: detector mu range n/a (non-positive stack) to n/a (non-positive stack) (median n/a (non-positive stack), 1 detectors)
- F062 visit02 33-44 arcsec: detector mu range n/a (non-positive stack) to n/a (non-positive stack) (median n/a (non-positive stack), 1 detectors)
- F062 visit02 82.5-110 arcsec: detector mu range 30.75 to 30.75 (median 30.75, 1 detectors)
  Full per-detector tables are attached; detector groups with few kept stars are tabulated with n_stars stated.
- **Fractional profile.** SB(r)/F_star (per arcsec2) is tabulated per filter-visit (profile_pooled.csv) and per F146 radial stratum (profile_f146_radial.csv); it is the quantity that transfers to a star of any brightness under the linearity checks below.
- **Where the wing limits faint detection.** For each filter-visit, and for each F146 radial stratum, the radius at which the excess-over-offset wing mu (for the median kept star of that group) crosses 26, 27 and 28 mag/arcsec2:
- F062_visit02: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at None / None / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- F146_visit01: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 2.80 / 3.63 / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- F158_visit02: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 3.96 / None / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- F184_visit02: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at 3.77 / 4.91 / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- F213_visit02: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at None / None / None arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).
- F146 radial stratum mid_5-10: excess-over-offset wing mu reaches 26/27/28 at 3.85 / 4.71 / None arcsec (annuli up to 6.6 arcsec only).
- F146 radial stratum outer_>=10: excess-over-offset wing mu reaches 26/27/28 at 2.73 / 3.27 / 3.89 arcsec (annuli up to 6.6 arcsec only).
  Inside that radius the wing surface brightness of a typical kept bright star is brighter than the stated mu, so a faint source there must be detected against the wing as background; outside it the wing is fainter than that mu. The crossing radii scale with star flux through the fractional profile.
- **Controls.** (1) Faint stars (AB 20.5-22.0, same isolation/margin rules, 1 per exposure-detector) scaled per star by the group reference flux divided by their own flux: their scaled stack is plotted in the first figure and tabulated. In this crowded field the scaled-faint stack diverges brightward of the bright stack at large radius (scaled-faint mu of order 23-24 mag/arcsec2 near 10 arcsec vs bright 27-30), because faint-star annuli sit on neighbours' wings and the cluster background gradient, amplified by the ~100x scaling (Amendment A2, dated, reporting only). The faint control therefore does not validate the outer wing here; the wing estimate rests on the stratum-matched bright-minus-offset excess. Likewise the F146 mid-stratum outer annuli are contamination-dominated (excess +3.84 nJy/pix at 33-44 arcsec, n=24, vs +0.23 for the outer stratum, n=74) and are not quoted as PSF wing. (2) Offset centres shifting (+350,-350) pixels from each kept bright star, at least 60 pixels from any AB<20 source, matched to the parent star radial stratum: the offset stack is shown in the controls figure and tabulated per annulus. (3) Quadrant sectors in annuli 2.2-6.6 arcsec (where the wing is detected): the median quadrant RMS deviation is 0.5873843126974719 aligned versus 0.6242824312439474 after a per-star random rotation (n=416), so no detector-frame quadrant concentration is seen beyond the rotated frame. (4) Odd/even exposure split halves within each filter-visit are tabulated (split_half.csv).
- **Saturation cost.** {"bright": {"n_tested": 539, "n_saturated": 206, "n_kept": 190}, "brightB": {"n_tested": 789, "n_saturated": 317, "n_kept": 311}, "brightC": {"n_tested": 64, "n_saturated": 14, "n_kept": 28}, "faint": {"n_tested": 134, "n_saturated": 12, "n_kept": 122}, "faintB": {"n_tested": 272, "n_saturated": 16, "n_kept": 256}} Saturation rises steeply with brightness, so the kept bright sample is weighted to its faint end; the fractional profile, not the raw surface brightness, is the transferable quantity.
- **Planted test.** A synthetic stamp with a known power-law wing, core and a constant 12-27 arcsec ring, with a masked corner patch, pushed through the identical profile function, is recovered with maximum fractional mean error 1.07e-08 over the 16 annuli (planted_proof.csv); this validates binning, masking and conversion arithmetic, not sensitivity.

## Inferred
The wing is measured per detector in single exposures and, uniquely for this field, per cluster-radial stratum: a faint-source search in the M13 stare should use the stratum table for the radius at which its background sits, because the isolated-star sample (and hence the reliability of the outer annuli) is stratum-dependent even when the underlying PSF wing is not. The scaled-faint and offset controls bound how much of the outer profile could be background mis-estimation or uncatalogued-source mean; the tabulated values, not this paragraph, carry the numbers. No annulus is claimed as a separate halo component and no fitted model is imposed.

## Confidence
Confidence comes from the planted arithmetic test, the flux-scaled faint stack, the stratum-matched offset stacks, the rotated-quadrant comparison and the odd/even exposure split, all tabulated. Remaining systematics are neighbour masking at 8 pixels (faint uncatalogued cluster sources remain in the mean, worst in the core stratum), the image-median background (a very extended wing component common to the whole detector would be partly absorbed, and in a globular cluster the unresolved stellar background is itself a gradient), and the saturation-weighted bright sample.

## Left out
- Radii beyond 110 arcsec, stars brighter than AB 16.0 (mostly saturated and excluded by the frozen rule), stars with a neighbour within 3 arcsec (the great majority in the core stratum), extended sources, and stars within 1020 pixels of a detector edge.
- Programs and filters outside 1055, and the visit-01 exposures in secondary filters (the secondary set is the first visit-02 exposure per filter, stated in the claim); no exposure outside the frozen plan is measured.
- Offset (non-centred) ghosts: a centred radial profile dilutes them. No latent-image test applies: no individual source is claimed and no claim rests on a single date or visit. No known-object check applies for the same reason. Not checked: SIMBAD/NED/Gaia checks at individual star positions (not applicable to a calibration measurement; star identities are catalogue rows of the stated exposures).

## Open questions
- Whether per-detector differences at large radius repeat exposure to exposure at the level of the odd/even split, or are dominated by the particular stars in each stratum, is bounded by the attached split-half table.
- A fitted-model decomposition of the fractional profile per detector and stratum could compress the tables for pipeline use; the measured annuli are given here without a fitted model, by design.

## Reproduce
The attached code bundle contains the step-zero inventory, selection, planted test, gated L2 measurement, summary, excess, figure and entry scripts, this entry builder, run_all.sh and the dated rules. run_all.sh lists the commands in order (each step gated on machine load in the original environment: 1 worker, start only while 1-min load <40 and never at >=48, threads=1). Raw L2/L4 files are not bundled; the scripts range-read only the needed blocks/catalogues from the public bucket and retain no large images. Output tables for every number in this entry are concatenated in the attached tables.txt; per-star profiles are rebuilt by the same scripts and kept in the project work folder to stay under the per-file size limit.
