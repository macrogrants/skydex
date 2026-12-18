---
id: roman-bulge-1054-persistence-lag8-template-map
name: 'Roman WFI bulge (program 1054) lag-8 persistence latent template map'
short_description: 'Bulge 1054 lag-8 template map: primary A02 9 nJy, nullpop -1611 nJy'
claim: 'Measurement only; no new source is claimed. Stacked Level-2 lag-8 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give a 2D lag-8 latent template map for program 1054 (Galactic bulge) only, extending the lag-1 bulge template map (roman-bulge-1054-persistence-latent-template-map), the lag-2/lag-3 bulge template maps (roman-bulge-1054-persistence-lag2-lag3-template-maps), the lag-4 bulge template map (roman-bulge-1054-persistence-lag4-template-map) and the lag-5 bulge template map (roman-bulge-1054-persistence-lag5-template-map) the lag-6 bulge template map (roman-bulge-1054-persistence-lag6-template-map) and the lag-7 bulge template map (roman-bulge-1054-persistence-lag7-template-map) with the frozen lag-8 pair and contamination rules and the mandatory crowded-field controls of those bulge measurements. Lag 8: 948 kept target rows (primary 140, bright 502, nullpop 306; 80 valid primary centre stamps), pooled primary (saturated AB 16-18) mean-stack A02 9 +/- 1253 nJy, median-stack -105 nJy, paired median -331 nJy, raw centre median 364 nJy; pooled bright (saturated AB<16) mean -766 +/- 706 nJy (median -60); nullpop (unsaturated AB 19-21) mean -1611 +/- 1032 nJy (median -158). Under the frozen detection rule (0 of 67 measured groups pass in total; none at lag 8) no pooled lag-8 template is a positive latent detection where the rule fails: the crowded bulge fields carry the predecessor-pixel suppression measured at lags 1-7, and the null population sits at the same level as the saturated groups. Crowding splits (symmetric-clean versus not, successor density, predecessor neighbours, nearest successor distance) are reported with every headline number, as mandatory crowded-field controls. The frozen latent-level planted test on lag-8 successor images gives median recovered/expected -0.28 (stack 34.69, band 0.80-1.25, verdict FAIL) and the supplementary bright set 1.27 (stack 0.97), reported as run; differential (planted minus unplanted) medians 0.94 / 0.89.'
claim_type: measurement
status: candidate
kind: persistence-latent-template-map
batch_count: 948
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-bulge-1054-persistence-lag8-template-map/fig2_detectors.png
    label: 'Per-detector lag-8 template A02 amplitudes for primary, bright and nullpop and the lag-8 crowding-split A02 points, bulge 1054. Detector blocks are confounded with sequence and filter; see tables.'
  - src: findings/assets/roman-bulge-1054-persistence-lag8-template-map/fig3_radial.png
    label: 'Pooled radial profile at lag 8 of the bulge 1054 lag-8 template map (mean stack): primary, bright, nullpop, and the primary control stack.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-bulge-1054-persistence-lag8-template-map/fig1_maps.png
  figure_caption: 'Lag-8 template maps (centre stack minus shifted-control stack), bulge 1054: primary mean and median maps, nullpop mean map, and primary symmetric-clean mean map. Common colour scale in nJy per pixel. A negative centre is the predecessor-pixel suppression measured by the bulge brackets, not a latent source.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1054 bulge persistence lag8 template map roman-bulge-1054-persistence-lag8-template-map
summary_rows:
- label: 'Searched'
  value: '948 kept lag-8 target rows (primary saturated AB16-18, bright saturated AB<16, nullpop unsaturated AB19-21), 72 successor detector-images, lag 8 only'
  dim: '12 Sample-A sequences, all 18 detectors in rotating blocks, 60.1/66.4 s; lag 8 only, lags 1-7 not re-stamped'
- label: 'Pooled primary template lag 8'
  value: 'mean A02 9 +/- 1253 nJy; median -105 nJy; paired -331 nJy; raw centre median 364 nJy'
  dim: 'n=80 valid centre stamps; control-stack A02 2611 nJy'
- label: 'Pooled bright and nullpop lag 8'
  value: 'bright mean A02 -766 +/- 706 nJy (median -60); nullpop mean -1611 +/- 1032 nJy (median -158)'
  dim: 'Saturated AB<16 and unsaturated AB 19-21 suppression control, lag 8'
- label: 'Crowding splits lag 8 (primary)'
  value: 'primary symclean3: A02 mean 1582 +/- 1270 nJy, median 4 nJy, paired -56 nJy (n_centre 64); primary not_symclean3: A02 mean -7241 +/- 2966 nJy, median -944 nJy, paired -2398 nJy (n_centre 16); primary dens16_le_med: A02 mean 457 +/- 2361 nJy, median 131 nJy, paired 577 nJy (n_centre 45); primary dens16_gt_med: A02 mean -549 +/- 1280 nJy, median -310 nJy, paired -1042 nJy (n_centre 35); primary predneigh12_0: A02 mean 76 +/- 1343 nJy, median -92 nJy, paired -381 nJy (n_centre 75); primary predneigh12_ge1: A02 mean -846 nJy (unmeasured, n_centre 5 below 15, no bootstrap sigma), median 64 nJy, paired 201 nJy; primary succdist_le3: A02 mean 811 nJy (unmeasured, n_centre 1 below 15, no bootstrap sigma), median 811 nJy, paired 811 nJy; primary succdist_3_5: A02 mean 2633 nJy (unmeasured, n_centre 9 below 15, no bootstrap sigma), median 355 nJy, paired -100 nJy; primary succdist_gt5: A02 mean -527 +/- 1532 nJy, median -255 nJy, paired -620 nJy (n_centre 70); bright symclean3: A02 mean 278 +/- 758 nJy, median 5 nJy, paired -125 nJy (n_centre 256); bright not_symclean3: A02 mean -3753 +/- 1395 nJy, median -344 nJy, paired -764 nJy (n_centre 102)'
  dim: 'Symmetric-clean, successor density, predecessor neighbours and nearest-successor-distance splits at the lag-8 successor; see Measured'
- label: 'Detection counts'
  value: '0 of 67 measured groups pass the frozen detection rule (none at lag 8)'
  dim: 'Detection requires mean, median and paired estimators positive, control stack consistent with zero, and (pooled) symclean mean positive'
- label: 'Decay diagnostics'
  value: 'lag8/lag1 ratio-of-medians primary 1.15, bright -0.66, nullpop -5.21; ratio-of-means lag8 primary -0.03; adjacent quoted: lag2 primary mean -2588 +/- 1568 nJy median -129 nJy; lag2 bright mean -2703 +/- 895 nJy median -78 nJy; lag2 nullpop mean -1057 +/- 828 nJy median -152 nJy; lag3 primary mean -2074 +/- 898 nJy median -183 nJy; lag3 bright mean -1766 +/- 1071 nJy median 34 nJy; lag3 nullpop mean -1680 +/- 987 nJy median -275 nJy; lag4 primary mean -611 +/- 864 nJy median -79 nJy; lag4 bright mean 376 +/- 1142 nJy median 88 nJy; lag4 nullpop mean -2708 +/- 1051 nJy median -296 nJy; lag5 primary mean -1689 +/- 838 nJy median -341 nJy; lag5 bright mean -805 +/- 908 nJy median -34 nJy; lag5 nullpop mean -1886 +/- 652 nJy median -351 nJy; lag6 primary mean -8314 +/- 3858 nJy median -321 nJy; lag6 bright mean -1648 +/- 1069 nJy median -117 nJy; lag6 nullpop mean -2939 +/- 1955 nJy median -57 nJy; lag7 primary mean -3270 +/- 3671 nJy median -291 nJy; lag7 bright mean -3483 +/- 911 nJy median -195 nJy; lag7 nullpop mean 22 +/- 1035 nJy median 184 nJy; paired-restricted lag8 primary count 12'
  dim: 'Ratio-of-medians and ratio-of-means against the published lag-1 bulge template, adjacent lag-2/lag-3/lag-4/lag-5/lag-6/lag-7 values quoted not refitted; paired per-target diagnostic restricted to lag-1 paired A02 > 30 nJy; diagnostic only'
- label: 'Planted recovery'
  value: 'frozen latent-level median ratio -0.28 (stack 34.69, FAIL); bright supplementary median 1.27 (stack 0.97); differential (planted-unplanted) medians 0.94 / 0.89'
  dim: 'n=12 frozen and n=12 bright plants in 3 lag-8 successor images; frozen band 0.80-1.25; absolute FAIL is the crowding valley offset (see Measured)'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1054 (Galactic bulge); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor targets are the public Level-4 products via the bulge bracket measurement target lists (read-only); lag-8 (and intervening lag-7, lag-6 and lag-5) successor catalogues are the public Level-4 products read by ranges in 01_select.py.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1054
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Lag-8 template: primary A02 9 nJy (mean) / -105 nJy (median); nullpop -1611 nJy'
reproduce:
  command: 'sh findings/code/roman-bulge-1054-persistence-lag8-template-map/run_all.sh'
  files:
  - path: findings/code/roman-bulge-1054-persistence-lag8-template-map/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-bulge-1054-persistence-lag8-template-map/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-bulge-1054-persistence-lag8-template-map/RULES.md
    label: 'Frozen dated rules (2026-12-14), written before any lag-8 successor pixel stamp was read for this task'
  - path: findings/code/roman-bulge-1054-persistence-lag8-template-map/00_audit_pairs.py
    label: 'Header-only lag-8 pair audit (same filter, equal exptime, cumulative shift, dt)'
  - path: findings/code/roman-bulge-1054-persistence-lag8-template-map/01_select.py
    label: 'Target selection: bulge lag-1 pool carried to lag 8, building the lag-8 successor catalogue cache and contam8_25/contam7_3/contam6_3/contam5_3 flags from the public Level-4 catalogues, with frozen catalogue contamination exclusions and lag-8 crowding covariates'
  - path: findings/code/roman-bulge-1054-persistence-lag8-template-map/02_stack.py
    label: 'Level-2 range-read lag-8 successor stamp extraction (centre plus two shifted controls per target)'
  - path: findings/code/roman-bulge-1054-persistence-lag8-template-map/stamps_lib.py
    label: 'Frozen 41x41 stamp extraction, clipped-mean source-excluded sky ring and aperture definitions'
  - path: findings/code/roman-bulge-1054-persistence-lag8-template-map/03_templates.py
    label: 'Frozen mean/median template maps at lag 8, aperture amplitudes, bootstrap errors, crowding splits, detection rule and decay diagnostics'
  - path: findings/code/roman-bulge-1054-persistence-lag8-template-map/04_planted.py
    label: 'Planted latent recovery on lag-8 successor images: frozen latent-level set plus supplementary bright set, with differential diagnostic'
  - path: findings/code/roman-bulge-1054-persistence-lag8-template-map/05_fig.py
    label: 'Figure script (lag-8 template maps, per-detector amplitudes, crowding splits, radial profiles)'
  - path: findings/code/roman-bulge-1054-persistence-lag8-template-map/06_entry.py
    label: 'Generator of this entry and of the tables bundle'
  - path: findings/code/roman-bulge-1054-persistence-lag8-template-map/calio.py
    label: 'HTTP range reader for Level-2 cal images (copied from the bulge bracket measurement)'
  - path: findings/code/roman-bulge-1054-persistence-lag8-template-map/catread.py
    label: 'HTTP range reader for Level-4 catalogue columns used to build the lag-8 successor catalogue cache and contam8_25/contam7_3/contam6_3/contam5_3 flags (copied from the bulge bracket measurement)'
  - path: findings/assets/roman-bulge-1054-persistence-lag8-template-map/fig1_maps.png
    label: 'Lag-8 template maps: primary mean and median, nullpop mean, and primary symmetric-clean mean maps'
  - path: findings/assets/roman-bulge-1054-persistence-lag8-template-map/fig2_detectors.png
    label: 'Per-detector lag-8 A02 amplitudes and crowding-split A02 points'
  - path: findings/assets/roman-bulge-1054-persistence-lag8-template-map/fig3_radial.png
    label: 'Pooled lag-8 radial profiles (primary, bright, nullpop signal and primary control stack)'
  - path: findings/assets/roman-bulge-1054-persistence-lag8-template-map/tables.txt
    label: 'All pair-audit, template amplitude, radial, crowding, decay and planted-recovery tables'
---

## Evidence

The bulge lag-1 template map (`roman-bulge-1054-persistence-latent-template-map`) publishes 2D lag-1 latent template maps for program 1054. The lag-2/lag-3 bulge template maps (`roman-bulge-1054-persistence-lag2-lag3-template-maps`) publish the lag-2 and lag-3 maps and state that lag >= 4 is out of scope there. The lag-4 bulge template map (`roman-bulge-1054-persistence-lag4-template-map`) publishes the lag-4-only map and lists lags >= 5 templates as not checked. The lag-5 bulge template map (`roman-bulge-1054-persistence-lag5-template-map`) publishes the lag-5-only map and lists lags >= 6 templates as not checked. The lag-6 bulge template map (`roman-bulge-1054-persistence-lag6-template-map`) publishes the lag-6-only map and lists lags >= 7 templates as not checked. The lag-7 bulge template map (`roman-bulge-1054-persistence-lag7-template-map`) publishes the lag-7-only map and lists lags >= 8 templates as not checked. The bulge bracket measurement (`roman-bulge-1054-persistence-latent-measurement`) publishes bracketed aperture limits at lags 1-4 with no detection under its frozen gate (saturated AB<19 pooled diff-of-medians -2,278 +/- 423 nJy, symmetric-clean -1,120 nJy versus not-symmetric-clean -6,578 nJy, unsaturated AB 19-21 control -1,915 +/- 345 nJy). The deep-field lag>=4 template-map measurement (muse_lag4mapsdeep) covers lags 4-9 for 1049/1062/1084 only, with a sparse-field median sky; it is not bulge 1054 and has no crowded-field controls. No lag-8 template map exists for bulge 1054. This entry is that product: the bulge lag-1 to lag-7 frozen stacking (clipped-mean catalogue-excluded ring sky, shifted controls, mandatory crowding splits and symmetric-clean gate) carried to the lag-8 successors (the eighth consecutive same-filter exposure after the predecessor) of the same 12 Sample-A sequences, with catalogue contamination exclusions frozen in the bundled rules before any lag-8 stamp was read (lag-8 successor within 2.5 px; intervening lag-1/2/3/4/5/6/7 successors within 3 px; the lag-8, lag-7, lag-6 and lag-5 flags recomputed from the public Level-4 successor catalogues because the bracket cache ends at lag 4). Lag-1 templates are quoted from the published bulge lag-1 table and lag-2/lag-3/lag-4/lag-5/lag-6/lag-7 pooled values are quoted from the lag-2/lag-3, lag-4, lag-5, lag-6 and lag-7 bulge tables, for decay diagnostics, not re-stamped; bracket aperture values are quoted as priors, not refitted.

The main figure shows the lag-8 primary mean and median maps, nullpop mean map, and primary symmetric-clean mean map; the detector figure shows per-detector amplitudes and every crowding split at lag 8; the radial figure shows the pooled profile at lag 8. All group amplitudes, including groups below the measurement threshold, are in the tables bundle.

## Measured

- **Sample (frozen 2026-12-14 in the bundled rules, before any lag-8 stamp was read).** The 12 Sample-A sequences (same filter and exposure time, step gaps under 5 min, detector blocks of six rotating over all 18 detectors, 60.1/66.4 s). Header audit: all 12 sequences pass at lag 8 (same filter, equal exptime, cumulative shift over 60 arcsec; dt from predecessor 12.49-13.76 min). Targets are the bulge lag-1 pool (contam1_25 excluded) carried to lag 8 with the frozen exclusions: lag 8 keeps 948 rows (primary 140, bright 502, nullpop 306 of 1515 base rows); 72 successor detector-images. No target was selected on its lag-8 pixels.
- **Stamps and stacks.** Identical to the bulge lag-1 to lag-7 maps: 41 by 41 px stamps at the integer predecessor pixel in the lag-8 Level-2 successor image, sky by the iteratively clipped mean of the 16-20.5 px ring excluding DQ, non-finite and lag-8 catalogue-source pixels, with identical stamps at (+37,-29) and (-29,+41) px as shifted controls. Mean stack (headline), median stack and per-target paired median are all reported at lag 8; A02 (r<=1.818 px) and A04 (r<=3.636 px), bootstrap errors over targets (200 resamples). Measured only with at least 15 valid centre stamps; detected only if mean, median and paired A02 are all positive, the mean exceeds 3 bootstrap sigma, the control stack is within 3 sigma of zero, and, for pooled groups, the symmetric-clean mean is positive.
- **Pooled template lag 8.** Primary: mean A02 9 +/- 1253 nJy, A04 -718 nJy, median-stack A02 -105 nJy, paired median -331 nJy, raw centre median 364 nJy, control-stack A02 2611 nJy (n=80 valid centre stamps). Bright: mean A02 -766 +/- 706 nJy, median -60 nJy, paired -163 nJy, raw centre median 193 nJy (n=358). Nullpop: mean A02 -1611 +/- 1032 nJy, median -158 nJy, paired -488 nJy, raw centre median 156 nJy (n=218). Radial mean profiles (0-1/1-2/2-3/3-5/5-8/8-12/12-20 px, nJy per pixel): primary -49.6/7.4/-74.9/104.6/53.3/110.6/32.1, bright -27.7/-92.3/-138.9/-130.0/-174.5/-140.5/-48.0, nullpop -208.1/-175.3/-188.6/-159.9/-50.8/-135.7/-195.1, primary control 358.3/281.6/394.0/526.3/587.2/590.2/664.4. Where the null population tracks the saturated groups at lag 8 as it does at lags 1-7, the centre-minus-shifted level is predecessor-pixel suppression in template form, and raw centre medians are the corresponding upper envelope for latent plus crowding at the centre pixel.
- **Crowding controls (mandatory in this field set, at lag 8).** primary symclean3: A02 mean 1582 +/- 1270 nJy, median 4 nJy, paired -56 nJy (n_centre 64); primary not_symclean3: A02 mean -7241 +/- 2966 nJy, median -944 nJy, paired -2398 nJy (n_centre 16); primary dens16_le_med: A02 mean 457 +/- 2361 nJy, median 131 nJy, paired 577 nJy (n_centre 45); primary dens16_gt_med: A02 mean -549 +/- 1280 nJy, median -310 nJy, paired -1042 nJy (n_centre 35); primary predneigh12_0: A02 mean 76 +/- 1343 nJy, median -92 nJy, paired -381 nJy (n_centre 75); primary predneigh12_ge1: A02 mean -846 nJy (unmeasured, n_centre 5 below 15, no bootstrap sigma), median 64 nJy, paired 201 nJy; primary succdist_le3: A02 mean 811 nJy (unmeasured, n_centre 1 below 15, no bootstrap sigma), median 811 nJy, paired 811 nJy; primary succdist_3_5: A02 mean 2633 nJy (unmeasured, n_centre 9 below 15, no bootstrap sigma), median 355 nJy, paired -100 nJy; primary succdist_gt5: A02 mean -527 +/- 1532 nJy, median -255 nJy, paired -620 nJy (n_centre 70); bright symclean3: A02 mean 278 +/- 758 nJy, median 5 nJy, paired -125 nJy (n_centre 256); bright not_symclean3: A02 mean -3753 +/- 1395 nJy, median -344 nJy, paired -764 nJy (n_centre 102). Successor density, predecessor-neighbour and nearest-successor-distance splits are tabulated with the same estimators; where splits disagree in sign, no pooled latent value is headlined.
- **Per-detector, per-filter and per-sequence coverage.** 67 groups are measured, 0 pass the frozen detection rule (none at lag 8). Detector, sequence and filter are confounded by the rotating blocks of six (each sequence has one filter), so per-detector values are reported as measured amplitudes, not hardware corrections, and no correction is recommended. Per-(filter, detector) groups below n>=15 are listed with counts in the tables.
- **Decay diagnostics (diagnostic only).** Against the published lag-1 pooled templates (primary mean -311 nJy, median -91 nJy; bright mean -2473 nJy, median +91 nJy; nullpop mean -1970 nJy, median +30 nJy): lag-8/lag-1 ratio-of-medians primary 1.15, bright -0.66, nullpop -5.21. Ratio-of-means: lag 8 primary -0.03, bright 0.31, nullpop 0.82. These denominators are within about one bootstrap sigma of zero for the primary median, so the ratios are unstable diagnostics, stated as such, and no decay law is claimed from them. Adjacent lag-2/lag-3/lag-4/lag-5/lag-6/lag-7 pooled values quoted (not refitted): lag2 primary mean -2588 +/- 1568 nJy median -129 nJy; lag2 bright mean -2703 +/- 895 nJy median -78 nJy; lag2 nullpop mean -1057 +/- 828 nJy median -152 nJy; lag3 primary mean -2074 +/- 898 nJy median -183 nJy; lag3 bright mean -1766 +/- 1071 nJy median 34 nJy; lag3 nullpop mean -1680 +/- 987 nJy median -275 nJy; lag4 primary mean -611 +/- 864 nJy median -79 nJy; lag4 bright mean 376 +/- 1142 nJy median 88 nJy; lag4 nullpop mean -2708 +/- 1051 nJy median -296 nJy; lag5 primary mean -1689 +/- 838 nJy median -341 nJy; lag5 bright mean -805 +/- 908 nJy median -34 nJy; lag5 nullpop mean -1886 +/- 652 nJy median -351 nJy; lag6 primary mean -8314 +/- 3858 nJy median -321 nJy; lag6 bright mean -1648 +/- 1069 nJy median -117 nJy; lag6 nullpop mean -2939 +/- 1955 nJy median -57 nJy; lag7 primary mean -3270 +/- 3671 nJy median -291 nJy; lag7 bright mean -3483 +/- 911 nJy median -195 nJy; lag7 nullpop mean 22 +/- 1035 nJy median 184 nJy. Paired per-target diagnostic on the lag-1/lag-8 valid intersection: lag-8 median paired A02 on the intersection primary -124 (n=31), bright 77 (n=196), nullpop -733 (n=124); restricted to lag-1 paired A02 > 30 nJy, counts are lag-8 primary 12, bright 104, nullpop 55, with restricted median ratio nan (primary) where the frozen n>=15 restriction is met, else unmeasured. The bulge bracket decay table and the deep-field PR920 lag2/lag1 paired ratio 0.20 are quoted priors, not refitted here.
- **Planted recovery (reported as run).** Frozen latent-level plants (40/80/160 nJy expected A02, n=12) in three lag-8 successor images: median recovered/expected -0.28, stack ratio 34.69, against the frozen band 0.80-1.25 (verdict FAIL). Supplementary bright plants (n=12): median ratio 1.27, stack 0.97. As pre-stated in the rules from the bulge lag-1 to lag-7 amendments, absolute single-stamp A02 at the frozen plant sites carries a crowding valley offset (aperture in an inter-source valley, sky ring in source wings) that the shifted-control stacks are designed to cancel; the differential diagnostic (planted minus unplanted A02 at the identical pixel) isolates the pipeline response: frozen-set differential median ratio 0.94, bright-set 0.89. Single-stamp latent-level ratios in crowded bulge images are noise- and crowding-dominated, which is why template claims rest on stacks with bootstrap errors and shifted controls, never on single stamps.

## Inferred

For bulge 1054 the lag-8 predecessor-pixel template extends the lag-1 to lag-7 bracketed anomaly maps: centre-minus-shifted stacks, null-population level, raw centre medians and symmetric-clean splits at lag 8 are tabulated above, and any pooled positive latent at this lag must clear the same crowding gate that the earlier lags failed to clear at pooled level. The elapsed-time baseline here is short (lag-8 dt 12.49-13.76 min) and lag count and elapsed time are confounded at near-constant cadence, so no persistence time constant is inferred. For catalogue work in 1054 sequences, a lag-8 latent at the deep-field decayed level would sit below the crowding/suppression floor measured here for saturated predecessors and must be handled with the symmetric-clean templates and shifted controls tabulated here, not with pooled raw centre flux. Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated template amplitudes is recommended given the block confounding.

## Confidence

Confidence in the bracketed lag-8 template measurement is good: three estimators (mean stack, median stack, paired median) and two independent shifted controls are tabulated for every group, the null population was frozen in advance, and the crowding splits are reported rather than selected on. Confidence in any positive latent claim is deliberately nil where the frozen rule fails, and individual per-group amplitudes remain crowding-limited: the bulge fields are the most crowded in the release and single-stamp scatter is large (see the planted table). Decay ratios against lag 1 are diagnostics with near-zero denominators for the primary sample and carry no detection weight. The live Skydex index and live validator are for the coordinator at publish time; the offline validator result is recorded in the working folder.

## Left out

- Lag 1-7 re-measurement (published bulge lag-1, lag-2/lag-3, lag-4, lag-5, lag-6 and lag-7 tables quoted only) and lags >= 9 templates (not measured).
- Cross-filter pairs, same-pointing repeats as the predecessor-successor separation, and the long-gap Sample-C control of the bracket measurement (not pooled here).
- Predecessor peak-pixel fluence (catalogue saturation flag and kron AB used); sub-pixel template structure below the integer-centre rounding (disclosed blurring under 0.5 px); a persistence time constant (lag and elapsed time confounded).
- Per-(filter, detector) maps below the frozen n>=15 threshold (counts listed, amplitudes not claimed).
- The full stamp cube is not bundled; the scripts rebuild it from the public bucket, and the template maps summarised here are in the tables and figures.
