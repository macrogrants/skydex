---
id: roman-lmc-1018-1006-unsaturated-nonlinearity-curvature
name: 'Roman LMC programs 1018 and 1006: unsaturated detector nonlinearity curvature vs Gaia prediction'
short_description: 'LMC 1018/1006 unsaturated curvature vs Gaia: pooled k range -0.0189..+0.0009 (1460505 headline units)'
claim: 'Frozen dated rules (2026-12-14; Amendments A1-A3, dated in the attached RULES.md, cover the isolation-threshold, matching and pixel-subset mechanics stated there) defined unsaturated units in Roman LMC programs 1018 (F146, epochs E1/E2) and 1006 (8 filters, segments 1/2): parentS Roman sources matched to Gaia DR4 within 0.3 arcsec propagated (eligible count in tables), scanned in a frozen 40-exposure subset (720 detector catalogues, wide slim fetch mag 12-24), units = source x program x filter x epoch x detector with no saturated-pixel flag (sat_frac=0). Gaia prediction per (program,filter) uses a wide unsaturated transform mag = a + b*(G-17) + c*(bp_rp-1) + d*(bp_rp-1)^2 (3-sigma clipped; coefficients in tables; wide fit adopted pre-emptively for the truncation failure documented in the Kepler-tile sibling). Headline units: 1460505 of 1624836 units (94411 saturated-flagged units excluded and counted). Differential logR is relative to each stratum''s predicted-mag 19-20 bin. For 1018 F146 pooled, the brightest populated bin (17-18) has dlogR -0.1023 dex (n=549). Per-(program,filter) flux-slope k (logR = alpha - k*x, x=1 at pred mag 19.5) ranges -0.01893 (1018 F146) to +0.00091 (1006 F106); full per-detector, per-group and per-epoch tables attached. Planted validation: PASS (increment +0.00500 for injected 0.005 on the seeded 60,000-unit subsample). LogR-permutation control C2b (200 reps within group x detector x colour strata): see attached C2b table for exceedances. Colour-split control C3 blocks a pure detector-nonlinearity attribution in 9 of 9 (program,filter) strata (blue/red k differ by more than 3 combined sigma there); where blocked, the curvature is reported as a flux-dependent catalogue-vs-Gaia residual, not detector nonlinearity. Pixel second way (1018 F146 E2 bright subset): 34 of 36 PASS, 0 fetch errors. No new celestial object is claimed; UNKNOWN-OBJECTS headline = 0 (all units are matched known Gaia DR4/Roman sources).'
claim_type: measurement
status: candidate
kind: unsaturated-nonlinearity-curvature-measurement
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/fig1_pooled_bins.png
    label: 'Pooled median differential logR by predicted-mag bin per program/filter (19-20 bin is the reference).'
  - src: findings/assets/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/fig2_k_groupdet.png
    label: 'Flux-slope k per group (program x filter x epoch) by detector.'
  - src: findings/assets/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/fig3_colour_split.png
    label: 'Colour-split slopes (control C3): blue vs red halves per program/filter.'
  - src: findings/assets/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/fig4_epoch_split.png
    label: 'Epoch split (control C4): 1018 E1 vs E2 bin medians and k per group.'
  - src: findings/assets/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/fig5_calibration.png
    label: 'Wide-transform residuals vs Gaia G and colour for the two largest strata (subsample).'
  - src: findings/assets/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/fig6_pixel_peak.png
    label: 'Pixel second way: L2 peak pixel vs catalogue mag for the bright 1018 F146 E2 subset.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/fig1_pooled_bins.png
  figure_caption: 'Pooled median differential logR by predicted-mag bin per program/filter (19-20 bin is the reference).'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI programs 1018 and 1006 LMC unsaturated nonlinearity curvature measurement roman-lmc-1018-1006-unsaturated-nonlinearity-curvature
summary_rows:
- label: 'Sample (frozen)'
  value: 'Headline units 1460505 of 1624836; 18 groups (1018 F146 E1/E2; 1006 8 filters x 2 segments); 40 exposures / 720 catalogues'
  dim: 'Unsaturated only (sat_frac=0); wide slim fetch mag 12-24; tight Gaia match <=0.3 arcsec, isolation nn>=0.6 arcsec (Amendment A1)'
- label: 'Curvature (differential to pred-mag 19-20 bin)'
  value: '1018 F146 brightest populated bin dlogR -0.1023 dex; per-(program,filter) k range -0.01893..+0.00091'
  dim: 'Per-detector/per-group/per-epoch tables and figures attached; colour-split caveat in claim'
- label: 'UNKNOWN-OBJECTS'
  value: '0 headline (measurement; no object claimed)'
  dim: 'All units are matched known Gaia DR4 and Roman sources'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1018 and 1006; data processed and served by the Roman Science Operations Center at STScI (MAST). Gaia DR4 via the cached ESA TAP LMC cone query of the lmcdr4new sibling (read-only reuse).'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1018 and 1006 (LMC); Gaia DR4
  release: First public Roman commissioning release; Roman L4 slim fetched by HTTP range reads; Gaia DR4 cache reused read-only
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order (audit, source build, slim fetch, detector scan, wide transform, bins/slopes with controls, planted validation, pixel subset, figures, entry). Per-exposure slim catalogues and unit tables are rebuilt by the fetch/scan steps and are not attached.'
  files:
  - path: findings/code/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/run_all.sh
    label: 'attached file run_all.sh'
  - path: findings/code/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/RULES.md
    label: 'attached file RULES.md'
  - path: findings/code/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/00_audit.py
    label: 'attached file 00_audit.py'
  - path: findings/code/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/01_build.py
    label: 'attached file 01_build.py'
  - path: findings/code/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/02_fetch_slim.py
    label: 'attached file 02_fetch_slim.py'
  - path: findings/code/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/03_scan.py
    label: 'attached file 03_scan.py'
  - path: findings/code/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/04_fit.py
    label: 'attached file 04_fit.py'
  - path: findings/code/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/05_analyze.py
    label: 'attached file 05_analyze.py'
  - path: findings/code/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/06_planted.py
    label: 'attached file 06_planted.py'
  - path: findings/code/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/07_pixels.py
    label: 'attached file 07_pixels.py'
  - path: findings/code/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/08_figs.py
    label: 'attached file 08_figs.py'
  - path: findings/code/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/09_entry.py
    label: 'attached file 09_entry.py'
  - path: findings/code/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/gated_run.py
    label: 'attached file gated_run.py'
  - path: findings/code/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/calio.py
    label: 'attached file calio.py'
  - path: findings/code/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/common_fit.py
    label: 'attached file common_fit.py'
  - path: findings/code/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/tables.txt
    label: 'attached file tables.txt'
  - path: findings/assets/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/fig1_pooled_bins.png
    label: 'attached figure fig1_pooled_bins.png'
  - path: findings/assets/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/fig2_k_groupdet.png
    label: 'attached figure fig2_k_groupdet.png'
  - path: findings/assets/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/fig3_colour_split.png
    label: 'attached figure fig3_colour_split.png'
  - path: findings/assets/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/fig4_epoch_split.png
    label: 'attached figure fig4_epoch_split.png'
  - path: findings/assets/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/fig5_calibration.png
    label: 'attached figure fig5_calibration.png'
  - path: findings/assets/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature/fig6_pixel_peak.png
    label: 'attached figure fig6_pixel_peak.png'
  - path: findings/roman-lmc-1018-1006-unsaturated-nonlinearity-curvature.md
    label: 'this entry'
---
