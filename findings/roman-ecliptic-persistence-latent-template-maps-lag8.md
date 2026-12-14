---
id: roman-ecliptic-persistence-latent-template-maps-lag8
name: 'Roman WFI ecliptic (programs 1020 and 1083) lag-8 persistence latent template maps by exposure-time class'
short_description: 'Ecliptic 1020/1083 lag-8 latent template maps per exposure-time class, never pooled; stare excluded'
claim: 'Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-8 latent template maps for the ecliptic programs 1020 and 1083, per exposure-time class / sample, NEVER pooled across samples, exposure times, or lags (S120 120.17 s strip and S294 294.11 s strip measured; S307 and S307Q 306.76 s have no lag-8 pair under the frozen criteria and are stated coverage gaps), extending the published ecliptic lag-1 maps, the ecliptic lag-2/lag-3 maps, the ecliptic lag-4 maps, the ecliptic lag-5 maps and the ecliptic lag-6 maps (none is re-stamped here, and no lag-7 ecliptic map product exists at this freeze; they are read-only references for the decay diagnostics) to 2535 lag-8 target rows (2493 kept after the frozen catalogue contamination exclusions). Only separated steps (cumulative pointing shift over 60 arcsec, same filter, equal exposure time, header-audited per item) are used; the single-pointing 1083 stare (120 exposures, zero separated steps) is excluded and stated as excluded. Per sample, primary (saturated AB 16-18) template: lag8 S120 primary mean A02 -14 +/- 13 nJy (median 8, paired 8, raw centre median 4, control 25, n=262, detected=False); bright mean -1 +/- 5 nJy (median -0, n=332); nullpop mean A02 37 +/- 37 nJy (median 0, n=520) | lag8 S294 primary mean A02 11 +/- 8 nJy (median 2, paired -1, raw centre median 2, control 14, n=238, detected=False); bright mean -13 +/- 10 nJy (median 1, n=270); nullpop mean A02 -59 +/- 32 nJy (median -2, n=330) | lag8 S307: no coverage (audit 0/7; the lag-8 exposure is in a different filter block) | lag8 S307Q: no coverage (audit 0/7; the lag-8 exposure is in a different filter block). Under the frozen detection rule (1 of 155 measured groups pass) a group is a detected positive latent template only if mean, median and paired A02 are positive, the mean exceeds 3 bootstrap sigma, the control stack is within 3 sigma of zero, and (overall per sample) the symmetric-clean mean is positive; groups failing any item are bracketed template limits, not detections. The frozen latent-level planted test (10/20/40 nJy, first lag-8 successor image per measured sample, 12 plants) gives stack recovered/expected 1.60 (median ratio 1.00, frozen verdict band 0.80-1.25 on the stack ratio, verdict FAIL) and the supplementary bright set 0.96 median (stack 0.97); differential (planted minus unplanted at the identical pixel) medians are 1.00 (frozen) and 1.00 (bright), reported as run. Decay diagnostics against the published lag-1, lag-2/lag-3, lag-4, lag-5 and lag-6 maps (ratios per class only, no pooled decay law; lag8/lag7 not computed, no lag-7 ecliptic product): lag8 S120 primary lag8/lag1 ratio-of-means -0.20, ratio-of-medians 0.11, lag8/lag2 -2.81, lag8/lag3 5.61, lag8/lag4 -2.90, lag8/lag5 -1.14, lag8/lag6 -1.81, lag8/lag7 not computed (no lag-7 ecliptic product), paired per-target vs lag-1 median ratio 0.06 (n=177, lag-1 paired >30 nJy); lag8 S294 primary lag8/lag1 ratio-of-means 0.13, ratio-of-medians 0.03, lag8/lag2 1.08, lag8/lag3 -5.13, lag8/lag4 0.08, lag8/lag5 0.16, lag8/lag6 -0.09, lag8/lag7 not computed (no lag-7 ecliptic product), paired per-target vs lag-1 median ratio 0.01 (n=159, lag-1 paired >30 nJy).'
claim_type: measurement
status: candidate
kind: persistence-latent-template-map
batch_count: 2493
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-ecliptic-persistence-latent-template-maps-lag8/fig2_detectors.png
    label: 'Per-detector lag-8 primary template A02 per sample, within class only, ecliptic 1020/1083. Detector blocks rotate within each sample; see tables.'
  - src: findings/assets/roman-ecliptic-persistence-latent-template-maps-lag8/fig2b_crowding.png
    label: 'Crowding splits at lag 8 by sample (symmetric-clean versus not, successor density at the sample median): primary mean A02 with bootstrap errors.'
  - src: findings/assets/roman-ecliptic-persistence-latent-template-maps-lag8/fig3_radial.png
    label: 'Radial profiles per sample of the ecliptic lag-8 template maps (mean stack): primary signal, nullpop signal, and primary control stack.'
  - src: findings/assets/roman-ecliptic-persistence-latent-template-maps-lag8/fig4_decay.png
    label: 'Primary template A02 by sample at lag 1 (published lag-1 map, read-only reference), lags 2 and 3 (ecliptic lag-2/lag-3 maps, read-only), lag 4 (ecliptic lag-4 map, read-only), lag 5 (ecliptic lag-5 map, read-only), lag 6 (ecliptic lag-6 map, read-only) and lag 8 (this task; lag 7 has no ecliptic product): separate points per exposure-time class, no pooled decay law fitted.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-ecliptic-persistence-latent-template-maps-lag8/fig1_maps.png
  figure_caption: 'Lag-8 template maps (centre stack minus shifted-control stack), ecliptic 1020/1083, rows are lag-8 primary mean and lag-8 nullpop mean, columns the four exposure-time-class samples (S120 120 s and S294 294 s measured; S307 and S307Q 306.76 s have no lag-8 pair under the frozen criteria and are marked as no coverage; never pooled across samples or lags). Common colour scale in nJy per pixel set from the primary median maps. The 1083 single-pointing stare is excluded; only separated steps are used.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1020 ecliptic strip and visits (S120 S307 S307Q samples)
- Roman WFI program 1083 Orion strip S294 sample (stare excluded)
summary_rows:
- label: 'lag8 S120 primary template (sat AB16-18)'
  value: 'mean A02 -14 +/- 13 nJy; median 8 nJy; paired 8 nJy; raw centre median 4 nJy; control 25 nJy; detected=False'
  dim: 'n=262 valid centre stamps of 324 targets; normalised -1.1931226171321466e-05 +/- 1.5629493751258997e-05; never pooled across samples or lags'
- label: 'lag8 S120 bright and nullpop'
  value: 'bright sat AB<16 mean A02 -1 +/- 5 nJy (median -0 nJy, n=332); nullpop unsat AB19-21 mean A02 37 +/- 37 nJy (median 0 nJy, n=520)'
  dim: 'Within lag8 S120 only; radial primary signal mean (0-1/1-2/2-3/3-5/5-8/8-12/12-20 px): -1.6/-1.6/-1.7/-2.1/-8.1/-5.2/-1.5 nJy/px'
- label: 'lag8 S294 primary template (sat AB16-18)'
  value: 'mean A02 11 +/- 8 nJy; median 2 nJy; paired -1 nJy; raw centre median 2 nJy; control 14 nJy; detected=False'
  dim: 'n=238 valid centre stamps of 313 targets; normalised 2.56507973232863e-05 +/- 1.887151676041681e-05; never pooled across samples or lags'
- label: 'lag8 S294 bright and nullpop'
  value: 'bright sat AB<16 mean A02 -13 +/- 10 nJy (median 1 nJy, n=270); nullpop unsat AB19-21 mean A02 -59 +/- 32 nJy (median -2 nJy, n=330)'
  dim: 'Within lag8 S294 only; radial primary signal mean (0-1/1-2/2-3/3-5/5-8/8-12/12-20 px): 1.2/1.2/1.1/2.5/3.6/3.4/2.5 nJy/px'
- label: 'lag8 S307 (no coverage)'
  value: 'Audit passes 0 of 7 items: the 8th consecutive exposure is in a different filter block, so no lag-8 successor exists under the frozen criteria and none is substituted'
  dim: 'Coverage gap stated wherever lag-8 coverage is described'
- label: 'lag8 S307Q (no coverage)'
  value: 'Audit passes 0 of 7 items: the 8th consecutive exposure is in a different filter block, so no lag-8 successor exists under the frozen criteria and none is substituted'
  dim: 'Coverage gap stated wherever lag-8 coverage is described'
- label: 'Crowding splits (primary, per sample at lag 8)'
  value: 'lag8 S120 symclean3: A02 mean -13 +/- 13 nJy, median 8 nJy, paired 8 nJy (n_centre 253); lag8 S120 not_symclean3: A02 mean -67 (no bootstrap sigma; unmeasured under the frozen n>=15 rule), median -6 nJy, paired -36 nJy (n_centre 9); lag8 S120 dens16_le_med: A02 mean -27 +/- 14 nJy, median 5 nJy, paired 4 nJy (n_centre 220); lag8 S120 dens16_gt_med: A02 mean 51 +/- 20 nJy, median 32 nJy, paired 29 nJy (n_centre 42); lag8 S294 symclean3: A02 mean 8 +/- 8 nJy, median 2 nJy, paired -1 nJy (n_centre 232); lag8 S294 not_symclean3: A02 mean 46 (no bootstrap sigma; unmeasured under the frozen n>=15 rule), median -16 nJy, paired -8 nJy (n_centre 6); lag8 S294 dens16_le_med: A02 mean 7 +/- 7 nJy, median -0 nJy, paired -2 nJy (n_centre 201); lag8 S294 dens16_gt_med: A02 mean 34 +/- 29 nJy, median 12 nJy, paired 1 nJy (n_centre 37)'
  dim: 'Symmetric-clean and successor-density splits within each sample; see Measured'
- label: 'Detection counts'
  value: '1 of 155 measured groups pass the frozen detection rule (lag8 det_pooled wfi14/S120 (S120/primary): mean A02 39 +/- 9 nJy, median 41 nJy, paired 21 nJy, control -20 nJy, n_centre 16)'
  dim: 'Detection requires mean, median and paired estimators positive, mean over 3 bootstrap sigma, control stack consistent with zero, and (overall per sample) symclean mean positive. Samples, exposure-time classes and lags are never pooled.'
- label: 'Planted recovery'
  value: 'frozen latent-level stack ratio 1.60 (median ratio 1.00, verdict FAIL against the frozen 0.80-1.25 stack band); bright supplementary median 0.96 (stack 0.97); differential medians 1.00 / 1.00'
  dim: 'n=12 frozen (10/20/40 nJy) and n=8 bright plants, first lag-8 successor image per measured sample; single-stamp ratios at these levels are noise-dominated by construction (see Measured)'
- label: 'Decay diagnostics vs the published lag-1, lag-2/lag-3, lag-4, lag-5 and lag-6 maps'
  value: 'lag8 S120 primary lag8/lag1 ratio-of-means -0.20, ratio-of-medians 0.11, lag8/lag2 -2.81, lag8/lag3 5.61, lag8/lag4 -2.90, lag8/lag5 -1.14, lag8/lag6 -1.81, lag8/lag7 not computed (no lag-7 ecliptic product), paired per-target vs lag-1 median ratio 0.06 (n=177, lag-1 paired >30 nJy); lag8 S294 primary lag8/lag1 ratio-of-means 0.13, ratio-of-medians 0.03, lag8/lag2 1.08, lag8/lag3 -5.13, lag8/lag4 0.08, lag8/lag5 0.16, lag8/lag6 -0.09, lag8/lag7 not computed (no lag-7 ecliptic product), paired per-target vs lag-1 median ratio 0.01 (n=159, lag-1 paired >30 nJy)'
  dim: 'Ratios per class only (template mean/median ratios and a paired per-target diagnostic against lag 1 restricted to lag-1 paired A02 over 30 nJy); no pooled decay law across classes is fitted'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1020 (ecliptic field visits and strip) and 1083 (Orion strip; the single-pointing stare is excluded here); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor and successor catalogues are the public Level-4 products via the PR1417 ecliptic bracket measurement target lists and successor catalogue cache (read-only), and the published lag-1, lag-2/lag-3, lag-4, lag-5 and lag-6 ecliptic template-map target lists and tables (read-only; no lag-7 ecliptic product exists).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1020 and 1083
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Ecliptic lag-8 templates per exposure-time class, never pooled; 1083 stare excluded; S307/S307Q lag-8 absent'
reproduce:
  command: 'sh findings/code/roman-ecliptic-persistence-latent-template-maps-lag8/run_all.sh'
  files:
  - path: findings/code/roman-ecliptic-persistence-latent-template-maps-lag8/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-ecliptic-persistence-latent-template-maps-lag8/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-ecliptic-persistence-latent-template-maps-lag8/RULES.md
    label: 'Frozen dated rules (2026-12-14), written before any lag-8 successor pixel stamp was read for this task, after the header-only pair audit'
  - path: findings/code/roman-ecliptic-persistence-latent-template-maps-lag8/00_audit_pairs.py
    label: 'Header-only lag-8 pair audit: same filter, equal exposure time, cumulative shift over 60 arcsec, step gaps and elapsed time per item'
  - path: findings/code/roman-ecliptic-persistence-latent-template-maps-lag8/01_select.py
    label: 'Target selection: exact ecliptic lag-1 map target list carried to lag 8 for S120/S294, catalogue-only intervening (lags 1-7) and lag-8 successor contamination exclusions, lag-8 crowding covariates; stare excluded'
  - path: findings/code/roman-ecliptic-persistence-latent-template-maps-lag8/02_stack.py
    label: 'Level-2 range-read lag-8 successor stamp extraction (centre plus two shifted controls per target)'
  - path: findings/code/roman-ecliptic-persistence-latent-template-maps-lag8/stamps_lib.py
    label: 'Frozen 41x41 stamp extraction, clipped-mean source-excluded sky ring and aperture definitions (identical to the ecliptic lag-1/lag-2/lag-3/lag-4/lag-5/lag-6 maps)'
  - path: findings/code/roman-ecliptic-persistence-latent-template-maps-lag8/03_templates.py
    label: 'Frozen mean/median lag-8 template maps per sample, never pooled, aperture amplitudes, bootstrap errors, crowding splits, detection rule and decay diagnostics'
  - path: findings/code/roman-ecliptic-persistence-latent-template-maps-lag8/04_planted.py
    label: 'Planted latent recovery at lag>=2 levels: frozen 10/20/40 nJy set with stack-ratio verdict plus supplementary bright set, first lag-8 image per measured sample'
  - path: findings/code/roman-ecliptic-persistence-latent-template-maps-lag8/05_fig.py
    label: 'Figure script (lag-8 template maps per sample, per-detector amplitudes, crowding splits, radial profiles, decay points)'
  - path: findings/code/roman-ecliptic-persistence-latent-template-maps-lag8/06_entry.py
    label: 'Generator of this entry and of the tables bundle'
  - path: findings/code/roman-ecliptic-persistence-latent-template-maps-lag8/calio.py
    label: 'HTTP range reader for Level-2 cal images (copied from the ecliptic lag-1/lag-2/lag-3/lag-4/lag-5/lag-6 maps)'
  - path: findings/code/roman-ecliptic-persistence-latent-template-maps-lag8/catread.py
    label: 'HTTP range reader for Level-4 catalogue columns for the lag-8 contamination tests (copied from the PR1417 ecliptic brackets)'
  - path: findings/assets/roman-ecliptic-persistence-latent-template-maps-lag8/fig1_maps.png
    label: 'Lag-8 template maps per sample: primary mean and nullpop mean; S307 and S307Q marked as no lag-8 coverage'
  - path: findings/assets/roman-ecliptic-persistence-latent-template-maps-lag8/fig2_detectors.png
    label: 'Per-detector primary A02 amplitudes at lag 8 per sample, within class only'
  - path: findings/assets/roman-ecliptic-persistence-latent-template-maps-lag8/fig2b_crowding.png
    label: 'Crowding-split (symclean, density) primary A02 points at lag 8 per sample'
  - path: findings/assets/roman-ecliptic-persistence-latent-template-maps-lag8/fig3_radial.png
    label: 'Radial profiles per sample of the lag-8 template maps'
  - path: findings/assets/roman-ecliptic-persistence-latent-template-maps-lag8/fig4_decay.png
    label: 'Primary template A02 by sample at lags 1 (published), 2 and 3 (lag-2/lag-3 maps), 4 (lag-4 map), 5 (lag-5 map), 6 (lag-6 map) and 8 (this task; no lag-7 ecliptic product): separate points per class, no pooled decay law'
  - path: findings/assets/roman-ecliptic-persistence-latent-template-maps-lag8/tables.txt
    label: 'All lag-8 template amplitude, radial, crowding, coverage, decay and planted-recovery tables, plus the pair audit'
---

## Evidence

The published ecliptic lag-1 template-map entry (`roman-ecliptic-persistence-latent-template-map`) gives 2D lag-1 latent maps for programs 1020/1083 per exposure-time class/sample (S120 120.17 s, S294 294.11 s, S307 and S307Q 306.76 s, never pooled), and states lag>=2 templates were not measured. PR1417 (`roman-ecliptic-persistence-latent-measurement`) gives forced-aperture brackets at lags 1-3 for the same samples (saturated lag2/lag1 about 0.10-0.31) but no 2D stacked map. The ecliptic lag-2/lag-3 map entry (`roman-ecliptic-persistence-latent-template-maps-lag2-lag3`) extends the identical method to lags 2 and 3 (S307 lag 3 absent) and explicitly leaves lag>=4 out of scope. The ecliptic lag-4 map entry (roman-ecliptic-persistence-latent-template-maps-lag4) extends the identical method to lag 4 for S120/S294 and explicitly leaves lag>=5 out of scope. The ecliptic lag-5 map entry (roman-ecliptic-persistence-latent-template-maps-lag5) extends the identical method to lag 5 for S120/S294 and explicitly leaves lag>=6 out of scope. The ecliptic lag-6 map entry (roman-ecliptic-persistence-latent-template-maps-lag6) extends the identical method to lag 6 for S120/S294. No lag-7 ecliptic map product exists on kurn at this freeze (wave-52 launch line only; checked in the bundled rules), so lag 7 is neither re-measured nor used as a decay denominator here. The deep-field lag-4-to-lag-9 map work covers programs 1049/1062/1084 only, and the Kepler lag-4/lag-6 work tile 1087 only. This entry is the ecliptic lag-8 map product: the identical frozen stacking method and sky estimator, the exact lag-1 map target list carried to the lag-8 successors of the PR1417 separated-step pairs (read-only; targets were not re-selected on successor pixels), kept strictly per sample and never pooled across samples, exposure times, or lags. Lag 1, 2, 3, 4, 5 and 6 are not re-stamped; their published amplitudes are read-only decay references. Only separated steps (same filter, equal exposure time, cumulative pointing shift over 60 arcsec, every step gap under 15 min, header-audited item by item in the bundled audit table) are used. The 1083 stare pointing (303.187, -19.973; 120 exposures, zero separated steps) is excluded throughout. For S307 and S307Q the eighth consecutive exposure after each predecessor is in a different filter block, so those two 306.76 s samples have no lag-8 pair under the frozen criteria: stated coverage gaps, no substitute exposure used.

The main figure shows per-sample primary mean and null-population mean lag-8 maps on a common scale (the S307 and S307Q cells are marked as no coverage); the detector figure shows per-detector primary amplitudes within each sample; the crowding figure shows the symmetric-clean and density splits; the radial figure shows the per-sample profiles; the decay figure shows primary A02 at lags 1/2/3/4/5/6/8 per sample as separate points (no lag-7 point; no ecliptic lag-7 product). All group amplitudes, including groups below the measurement threshold, are in the tables bundle.

## Measured

- **Sample (frozen 2026-12-14 in the bundled rules, before any lag-8 successor stamp was read for this task; the header-only pair audit was run first and is bundled).** Lag 8 for S120 (1020 strip, 120.17 s, 7/7 items pass; elapsed 30.7-31.8 min; cumulative shifts about 18.8 deg to the lag-8 strip tile) and S294 (1083 strip, 294.11 s, 5/5 items; elapsed 44.8 min; cumulative shifts about 3181 arcsec); S307 and S307Q pass 0/7 each and contribute no lag-8 template. The 1083 stare is excluded. Targets are the exact ecliptic lag-1 map list (primary saturated AB 16-18, bright saturated AB<16, null population unsaturated AB 19-21; 2493 lag-8 kept rows of 2535 target-lag rows) with frozen catalogue-only exclusions: intervening-successor contamination at lags 1-7 (38 rows, of which 9 by the lag-3 catalogue test, 5 by the lag-4 catalogue test, 7 by the lag-5 catalogue test, 8 by the lag-6 catalogue test and 13 by the lag-7 catalogue test computed for this task) and lag-8 successor contamination (7 rows). Samples are never pooled with each other, including the two 306.76 s samples (neither measured at lag 8). No target was selected on its lag-8 pixels.
- **Stamps and stacks.** Identical to the ecliptic lag-1, lag-2/lag-3, lag-4, lag-5 and lag-6 maps: 41 by 41 px stamps at the integer predecessor pixel in the Level-2 lag-8 successor image, sky-subtracted by the iteratively clipped mean of the 16-20.5 px ring excluding DQ, non-finite and lag-8 successor catalogue-source pixels, with identical stamps at (+37,-29) and (-29,+41) px as shifted controls in the same successor image. Mean stack (headline), median stack and per-target paired median are all reported; A02 (r<=1.818 px) and A04 (r<=3.636 px) are sums of the template map, bootstrap errors over targets (200 resamples). A group is measured only with at least 15 valid centre stamps; detected only if mean, median and paired A02 are all positive, the mean exceeds 3 bootstrap sigma, the control stack is within 3 sigma of zero, and, for overall per-sample groups, the symmetric-clean mean is positive.
- **Per-sample templates.** lag8 S120 primary mean A02 -14 +/- 13 nJy (median 8, paired 8, raw centre median 4, control 25, n=262, detected=False); bright mean -1 +/- 5 nJy (median -0, n=332); nullpop mean A02 37 +/- 37 nJy (median 0, n=520) | lag8 S294 primary mean A02 11 +/- 8 nJy (median 2, paired -1, raw centre median 2, control 14, n=238, detected=False); bright mean -13 +/- 10 nJy (median 1, n=270); nullpop mean A02 -59 +/- 32 nJy (median -2, n=330) | lag8 S307: no coverage (audit 0/7; the lag-8 exposure is in a different filter block) | lag8 S307Q: no coverage (audit 0/7; the lag-8 exposure is in a different filter block). Radial mean profiles (0-1/1-2/2-3/3-5/5-8/8-12/12-20 px, nJy per pixel, primary): lag8 S120 -1.6/-1.6/-1.7/-2.1/-8.1/-5.2/-1.5; lag8 S294 1.2/1.2/1.1/2.5/3.6/3.4/2.5. Normalised primary A02 (fraction of predecessor kron): lag8 S120 -1.1931226171321466e-05 +/- 1.5629493751258997e-05; lag8 S294 2.56507973232863e-05 +/- 1.887151676041681e-05. Decay diagnostics against the published lag-1, lag-2/lag-3, lag-4, lag-5 and lag-6 maps (per class only; lag8/lag7 not computed, no lag-7 ecliptic product): lag8 S120 primary lag8/lag1 ratio-of-means -0.20, ratio-of-medians 0.11, lag8/lag2 -2.81, lag8/lag3 5.61, lag8/lag4 -2.90, lag8/lag5 -1.14, lag8/lag6 -1.81, lag8/lag7 not computed (no lag-7 ecliptic product), paired per-target vs lag-1 median ratio 0.06 (n=177, lag-1 paired >30 nJy); lag8 S294 primary lag8/lag1 ratio-of-means 0.13, ratio-of-medians 0.03, lag8/lag2 1.08, lag8/lag3 -5.13, lag8/lag4 0.08, lag8/lag5 0.16, lag8/lag6 -0.09, lag8/lag7 not computed (no lag-7 ecliptic product), paired per-target vs lag-1 median ratio 0.01 (n=159, lag-1 paired >30 nJy). No decay or fluence law is fitted across classes; elapsed-time and lag-count decay are confounded within a sample (near-constant cadence), as in PR1417. lag8 S120 centre-stamp A02 max 18132 nJy (largest stamp: nearest lag-8 successor catalogue source 7.8 px from the centre pixel), 99th percentile 343 nJy; lag8 S294 centre-stamp A02 max 1746 nJy (largest stamp: nearest lag-8 successor catalogue source 20.0 px from the centre pixel), 99th percentile 400 nJy; single-stamp outliers and any mean-versus-median differences are reported as run, not removed; template claims rest on the frozen detection rule (mean, median, paired, shifted controls), never on single stamps.
- **Crowding controls.** lag8 S120 symclean3: A02 mean -13 +/- 13 nJy, median 8 nJy, paired 8 nJy (n_centre 253); lag8 S120 not_symclean3: A02 mean -67 (no bootstrap sigma; unmeasured under the frozen n>=15 rule), median -6 nJy, paired -36 nJy (n_centre 9); lag8 S120 dens16_le_med: A02 mean -27 +/- 14 nJy, median 5 nJy, paired 4 nJy (n_centre 220); lag8 S120 dens16_gt_med: A02 mean 51 +/- 20 nJy, median 32 nJy, paired 29 nJy (n_centre 42); lag8 S294 symclean3: A02 mean 8 +/- 8 nJy, median 2 nJy, paired -1 nJy (n_centre 232); lag8 S294 not_symclean3: A02 mean 46 (no bootstrap sigma; unmeasured under the frozen n>=15 rule), median -16 nJy, paired -8 nJy (n_centre 6); lag8 S294 dens16_le_med: A02 mean 7 +/- 7 nJy, median -0 nJy, paired -2 nJy (n_centre 201); lag8 S294 dens16_gt_med: A02 mean 34 +/- 29 nJy, median 12 nJy, paired 1 nJy (n_centre 37). Each split is within one sample, with the symmetric-clean covariate recomputed on the lag-8 successor catalogue; where a split is unmeasured or disagrees with the overall sign, that is stated in the tables and no pooled value is offered as a substitute.
- **Per-detector, per-filter and per-item coverage.** 155 groups are measured, 1 pass the frozen detection rule: lag8 det_pooled wfi14/S120 (S120/primary): mean A02 39 +/- 9 nJy, median 41 nJy, paired 21 nJy, control -20 nJy, n_centre 16. With 1 passing group(s) among 155 measured groups and no overall per-sample group passing, no detection population is claimed; the passing subgroup is tabulated as run. Detector blocks of six rotate within each sample and each item has one filter, so detector, item and filter are partially confounded within a sample; pooled-within-sample per-detector values are reported as measured amplitudes, not hardware corrections, and no correction is recommended. Per-(filter, detector) groups within a sample are listed with counts in the tables; groups below the frozen n>=15 threshold are listed as unmeasured with raw values, not quoted as amplitudes.
- **Planted recovery (reported as run).** Frozen latent-level plants at lag>=2 levels (10/20/40 nJy expected A02 — lag-1 primary means are 64-120 nJy, PR1417 saturated lag2/lag1 is about 0.10-0.31, and the lag-2 to lag-6 primary means are of order a few nJy or less in S120 (S294 mean stacks are outlier-dominated as run at lags 4-6, medians of order a few nJy), while single-stamp A02 scatter is of order 100 nJy) in the first lag-8 successor image of each measured sample: pooled stack recovered/expected 1.60 against the frozen band 0.80-1.25 (verdict FAIL; the stack ratio is the frozen verdict statistic at these levels because a single-stamp median ratio is noise-dominated by construction), pooled median ratio 1.00, n=12. Per-sample stack and median ratios are in the tables bundle, as run. Supplementary bright plants (n=8): median ratio 0.96, stack 0.97. The differential diagnostic (planted minus unplanted A02 at the identical pixel, same extract code) gives frozen-set median ratio 1.00 and bright-set 1.00; it isolates the pipeline response from any local background offset and does not change the frozen verdict. Template claims rest on stacks with bootstrap errors and shifted controls, never on single stamps.

## Inferred

Within each measured exposure-time class separately, the lag-8 template maps give the spatial form of any latent that persists at the predecessor pixel eight separated exposures later, its radial fall-off, and its per-sample amplitude relative to the published lag-1, lag-2, lag-3, lag-4, lag-5 and lag-6 maps of the same class (decay diagnostics tabulated per class; no pooled decay law across the 120/294/307 s classes or the two 306.76 s patterns is fitted here). For catalogue work in these fields, the per-sample lag-8 templates tabulated here are the appropriate latent-image predictor for separated-step sequences at lag 8 in the S120 and S294 patterns; the 1083 stare, which has no separated step, cannot be corrected from these templates and remains excluded, and S307/S307Q have no lag-8 template because their samples have no qualifying lag-8 successor. Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated within-sample amplitudes is recommended given the block confounding.

## Confidence

Confidence in the per-sample lag-8 template measurement is good where the frozen detection rule passes in full (mean, median and paired estimators, shifted controls, null population, symmetric-clean gate per overall group), and the audit trail (rules frozen before any lag-8 stamp was read, header pair audit bundled, planted test reported as run including its frozen stack band) is in the bundled files. Confidence is weaker at lag 8, where amplitudes are smallest and expected at or below the lag-2 to lag-6 levels: groups failing any frozen item are reported as bracketed limits, not detections, and the per-sample stack ratios of the planted test are tabulated as run alongside the pooled verdict. The live Skydex index and live validator are for the coordinator at publish time; the offline validator result is recorded in the working folder.

## Left out

- Lags 1, 2, 3, 4, 5 and 6 (published ecliptic maps, used read-only as decay references), lag 7 (no ecliptic lag-7 map product exists; not measured here) and lag >= 9.
- S307 and S307Q at lag 8 (no qualifying successor under the frozen criteria; coverage gaps, no substitute exposures used).
- The 1083 single-pointing stare and any same-pointing repeat (no separated step; cannot be corrected from these templates).
- Cross-filter pairs and any pooling across exposure-time classes or across the two 306.76 s samples.
- Predecessor peak-pixel fluence (catalogue saturation flag and kron AB used); sub-pixel template structure below the integer-centre rounding (disclosed blurring under 0.5 px).
- Per-(filter, detector) maps below the frozen n>=15 threshold (counts listed, amplitudes not quoted).
- The full stamp cube is not bundled; the scripts rebuild it from the public bucket, and the template maps summarised here are in the tables and figures.
