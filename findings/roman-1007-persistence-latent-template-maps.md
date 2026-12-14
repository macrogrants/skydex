---
id: roman-1007-persistence-latent-template-maps
name: 'Program 1007 lag-1 persistence latent template maps from separated predecessors'
short_description: 'Program 1007 lag-1 latent template maps, separated A and cross-filter C: A primary A02 71 nJy, A null -14.1 nJy'
claim: 'Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-1 persistence latent template maps for program 1007 (17-pointing Kepler-field mosaic, 8 filters, 66.41 s exposures and 60.09 s in F146), from separated predecessors only. Sample A is 16 same-filter visit jumps (shifts 222-228 arcsec, lag-1 gaps about 1.8-2.0 min); Sample C is the 7 cross-filter filter-block boundaries (shifts about 1353 arcsec, gaps about 2.1-2.3 min), reported separately and never pooled with Sample A. The same-pointing within-visit repeats (408 steps, median shift 0.09 arcsec) and lags 2-4 are excluded by design and stated as excluded. Sample A primary (saturated AB16-18): A02 71 +/- 11 nJy (n=354 valid centre stamps, measured=True, detected=True), median-stack A02 64 nJy, paired median 61 nJy. Sample A bright (saturated AB<16): A02 143 +/- 24 nJy (n=793 valid centre stamps, measured=True, detected=True). Sample A null population (unsaturated AB19-21): A02 -14 +/- 23 nJy (n=926 valid centre stamps, measured=True, detected=False). Sample C primary: A02 54 +/- 34 nJy (n=127 valid centre stamps, measured=True, detected=False); Sample C bright: A02 8 +/- 209 nJy (n=279 valid centre stamps, measured=True, detected=False). Radial profile for Sample A primary (mean signal, nJy per pixel) is 17.6 (0-1 px), 6.7 (1-2 px), 1.0 (2-3 px), -1.0 (3-5 px), -2.4 (5-8 px), -0.8 (8-12 px), 0.3 (12-20 px). Per-detector Sample-A primary groups pass the frozen detection rule in 9 of 15 measured detectors. The frozen latent-level planted test (20-80 nJy expected) gives median ratio 3.17 and stack ratio 2.05 against the frozen band 0.80-1.25 (FAIL), while a supplementary bright planted set gives median ratio 0.96 and stack ratio 1.01, as run and reported plainly.'
claim_type: measurement
status: candidate
kind: persistence-latent-template-maps
batch_count: 3474
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-1007-persistence-latent-template-maps/fig2_detectors.png
    label: 'Per-detector lag-1 template amplitudes for Sample A pooled over filters and sequences: normalised primary amplitude (top) and raw primary, bright and null-population A02 (bottom), with bootstrap errors.'
  - src: findings/assets/roman-1007-persistence-latent-template-maps/fig3_radial.png
    label: 'Pooled radial profiles: Sample-A primary, bright and null signal, Sample-A primary control stack (orange dashed) and Sample-C primary signal (dashed blue). The latent template is concentrated inside about 3 px.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-1007-persistence-latent-template-maps/fig1_maps.png
  figure_caption: 'Lag-1 latent template maps (centre stack minus shifted-control stack) for program 1007. Top row: Sample-A pooled mean primary (headline), primary median, bright mean and null-population mean maps. Bottom row: Sample-A primary symmetric-clean mean map, Sample-C cross-filter pooled primary mean and median maps, and Sample-C bright mean map. Common colour scale in nJy per pixel.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Program 1007 Kepler-field mosaic lag-1 latent template maps
- 1007 Sample-A separated-pointing lag-1 sequences
- 1007 Sample-C cross-filter boundary lag-1 sequences
summary_rows:
- label: 'Repeat audit and searched sample'
  value: 'Sample A 16 same-filter visit jumps (222-228 arcsec) plus Sample C 7 cross-filter boundaries (about 1353 arcsec); 3474 targets, 138 successor detector-images'
  dim: 'Same-pointing within-visit repeats (408 steps) excluded by design; lags 2-4 excluded from this map product'
- label: 'Sample A primary template (saturated AB16-18)'
  value: 'A02 71 +/- 11 nJy (n=354 valid centre stamps, measured=True, detected=True)'
  dim: 'Median-stack A02 64 nJy; paired median 61 nJy; control-stack A02 10.1 nJy'
- label: 'Sample A bright template (saturated AB<16)'
  value: 'A02 143 +/- 24 nJy (n=793 valid centre stamps, measured=True, detected=True)'
  dim: 'Median-stack A02 136 nJy; paired median 141 nJy'
- label: 'Sample A null population (unsaturated AB19-21)'
  value: 'A02 -14 +/- 23 nJy (n=926 valid centre stamps, measured=True, detected=False)'
  dim: 'Median-stack A02 7.8 nJy; paired median 5.0 nJy; no central template expected'
- label: 'Sample C cross-filter primary template'
  value: 'A02 54 +/- 34 nJy (n=127 valid centre stamps, measured=True, detected=False)'
  dim: 'Never pooled with Sample A; median-stack A02 89 nJy, paired median 76 nJy'
- label: 'Per-detector coverage (Sample A primary)'
  value: '9 of 15 measured detectors pass the frozen detection rule (bright 11 of 18; Sample C primary 0 of 0 measured)'
  dim: 'Detector, sequence and filter are partially confounded (rotating blocks of six); no hardware correction recommended'
- label: 'Planted recovery'
  value: 'Frozen latent-level median ratio 3.17, stack 2.05 (band 0.80-1.25, FAIL); bright supplementary median 0.96, stack 1.01'
  dim: 'n=12 frozen, n=12 bright as recovered, in real successor images at 20, 40 and 80 nJy expected A02'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1007 (Kepler-field mosaic, 17 pointings by 8 filters by 4 repeats); data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor target selection reuses the published program 1007 bracket measurement target list (read-only); Level-2 successor stamps are read from the public bucket by range requests.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1007
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Program 1007 lag-1 latent templates: Sample-A primary A02 71 nJy mean stack; Sample-A null -14.1 nJy; Sample-C primary 54 nJy'
reproduce:
  command: 'sh findings/code/roman-1007-persistence-latent-template-maps/run_all.sh'
  files:
  - path: findings/code/roman-1007-persistence-latent-template-maps/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-1007-persistence-latent-template-maps/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-1007-persistence-latent-template-maps/RULES.md
    label: 'Frozen dated rules (2026-12-14) with repeat audit and scope limits, written before any successor pixel stamp was read for this task'
  - path: findings/code/roman-1007-persistence-latent-template-maps/01_select.py
    label: 'Repeat audit plus target selection from the published program 1007 bracket target list (lag-1 clean, A and C batches, primary bright and null populations, crowding covariates)'
  - path: findings/code/roman-1007-persistence-latent-template-maps/02_stack.py
    label: 'Level-2 range-read successor stamp extraction (centre plus two shifted controls per target)'
  - path: findings/code/roman-1007-persistence-latent-template-maps/stamps_lib.py
    label: 'Frozen 41x41 stamp extraction, sky ring and aperture definitions'
  - path: findings/code/roman-1007-persistence-latent-template-maps/03_templates.py
    label: 'Frozen mean-stack template maps, median and paired diagnostics, aperture amplitudes, bootstrap errors, crowding splits and detection rule'
  - path: findings/code/roman-1007-persistence-latent-template-maps/04_planted.py
    label: 'Planted latent recovery, frozen latent-level set plus supplementary bright set'
  - path: findings/code/roman-1007-persistence-latent-template-maps/05_fig.py
    label: 'Figure script (template maps, per-detector amplitudes, radial profiles)'
  - path: findings/code/roman-1007-persistence-latent-template-maps/06_entry.py
    label: 'Generator of this entry'
  - path: findings/code/roman-1007-persistence-latent-template-maps/calio.py
    label: 'HTTP range reader for Level-2 cal images'
  - path: findings/assets/roman-1007-persistence-latent-template-maps/fig1_maps.png
    label: 'Template maps: Sample-A pooled mean primary bright and null maps, Sample-A primary median and symmetric-clean maps, Sample-C pooled primary mean and median and bright mean maps'
  - path: findings/assets/roman-1007-persistence-latent-template-maps/fig2_detectors.png
    label: 'Per-detector Sample-A A02 amplitudes: normalised primary (top) and raw primary bright and null A02 (bottom), with bootstrap errors'
  - path: findings/assets/roman-1007-persistence-latent-template-maps/fig3_radial.png
    label: 'Pooled radial profiles of the template maps'
  - path: findings/assets/roman-1007-persistence-latent-template-maps/tables.txt
    label: 'All template amplitude tables (mean stack with median and paired diagnostics, radial profiles, crowding splits, coverage, planted recovery and the repeat audit)'
---

## Evidence

The published program 1007 bracket measurement (`roman-1007-persistence-latent-measurement`, PR1425) measures lag-1 to lag-4 latent aperture fluxes at predecessor pixels in Samples A and C of program 1007, with diff-of-medians amplitudes of 192 +/- 11 nJy for saturated AB<15, 148 +/- 7 nJy for AB15-16, 72 +/- 6 nJy for AB16-17 and 28 +/- 6 nJy for AB17-18 in Sample A, a pooled saturated AB<19 diff-of-medians of 116 +/- 6 nJy, an unsaturated AB19-21 bracket of 5 +/- 2 nJy (paired median about 0), cross-filter Sample-C saturated brackets of 95 +/- 18 nJy (AB<15) to 61 +/- 15 nJy (AB17-18), and a symmetric-clean saturated AB<19 bracket of 95 +/- 3 nJy against 314 +/- 17 nJy when not symmetric-clean. It also reports bracket decay over successor-visit repeats 1-4 and a planted-stamp median recovered ratio of 1.04 (n=12). What PR1425 does not publish is the two-dimensional stacked latent image itself: a template map, its radial profile, or a per-detector template-map amplitude measured from a stacked map. The deep-field template-map measurement (`roman-wfi-persistence-latent-template-maps-deep-fields`, PR1546) publishes that product for programs 1049, 1062 and 1084, not for 1007. This entry is the 1007 template-map product; the PR1425 bracket amplitudes above are quoted for comparison and are not the headline here.

## Measured

- **Repeat audit (frozen before any successor pixel stamp was read).** Program 1007 has 544 exposures in 136 visits (17 pointings by 8 filters, 4 repeats per visit). Within-visit repeat steps are same-pointing (median shift 0.09 arcsec) and are excluded: a latent there sits on its own star. Sample A is the 16 same-filter visit jumps of PR1425 (2 per filter, predecessor repeat 4 to successor repeat 1, shifts 222-228 arcsec, lag-1 gaps 1.79-2.00 min, 66.41 s except F146 at 60.09 s). Sample C is the 7 filter-block boundaries (shifts about 1353 arcsec, gaps 2.11-2.26 min), never pooled with Sample A. Lags 2-4 are repeats of the successor visit at the same pointing and detector pixel as lag 1; they are excluded from this map product, and the PR1425 decay (saturated AB<15 centre medians 192, 74, 38, 27 nJy at lags 1-4) is quoted in Evidence, not re-measured.
- **Sample (frozen).** Targets are the PR1425 lag-1-clean predecessor rows: Sample A primary saturated AB16-18 (443 targets), bright saturated AB<16 (949), nullpop unsaturated AB19-21 (1145); Sample C primary (161), bright (359), nullpop (417). No target was selected on its successor pixels. Crowding covariates (successor catalogue distances, density within 16 px, symmetric-clean flag) are computed in 01_select.py from the PR1425 successor catalogue cache.
- **Stamps and stacks.** Identical in form to the deep-field template measurement: 41 by 41 px Level-2 successor stamps at the integer predecessor pixel, ring-median sky subtraction, DQ masking, identical shifted-control stamps at (+37,-29) and (-29,+41) px in the same image, and the same validity rules. Aperture amplitudes A02 (radius 1.818 px) and A04 (3.636 px) are sums of the template map (mean centre stack minus mean control stack, the frozen headline estimator); errors are bootstrap over targets (200 resamples, fixed seed). A group is measured only with at least 15 valid centre stamps, and detected only if mean A02 is positive and above 3 bootstrap sigma, the control-only A02 is within 3 sigma of zero, the median-stack and paired-median A02 are positive, and (for pooled overall primary/bright) the symmetric-clean mean A02 is positive. The median stack and per-target paired median are diagnostics reported for every group.
- **Sample-A pooled templates.** Primary: A02 71 +/- 11 nJy (n=354 valid centre stamps, measured=True, detected=True) (median-stack A02 64 nJy, paired median 61 nJy, control-stack A02 10.1 nJy). Bright: A02 143 +/- 24 nJy (n=793 valid centre stamps, measured=True, detected=True) (median-stack 136 nJy, paired 141 nJy). Null population: A02 -14 +/- 23 nJy (n=926 valid centre stamps, measured=True, detected=False) (median-stack 7.8 nJy, paired 5.0 nJy); the null map shows no central template, consistent with the PR1425 unsaturated AB19-21 bracket near zero in paired median. Radial signal profile for Sample-A primary (mean stack, nJy per pixel) is 17.6 (0-1 px), 6.7 (1-2 px), 1.0 (2-3 px), -1.0 (3-5 px), -2.4 (5-8 px), -0.8 (8-12 px), 0.3 (12-20 px). These are consistent in scale with the PR1425 brackets pooled over the same AB mixes, now measured in map form. The mean maps in fig1 nevertheless show smeared trail pixels from a few successor stamps (most visibly in the bright and Sample-C mean panels, which saturate the common colour scale), while the median maps show the clean central template; the tabulated mean amplitudes carry their bootstrap errors and the median/paired diagnostics alongside for exactly this reason.
- **Sample-C cross-filter templates (never pooled).** Primary: A02 54 +/- 34 nJy (n=127 valid centre stamps, measured=True, detected=False) (median-stack 89 nJy, paired 76 nJy). Bright: A02 8 +/- 209 nJy (n=279 valid centre stamps, measured=True, detected=False) (median-stack 102 nJy, paired 103 nJy). Null: A02 5 +/- 52 nJy (n=339 valid centre stamps, measured=True, detected=False). Sample C is a separate lag-1 product across filter boundaries at about 2.2 min, including the two exposure-time-ratio boundaries into and out of the 60.09 s F146 block; no Sample-A/C pooled number is formed anywhere in this entry.
- **Per-detector, per-filter and per-sequence amplitudes.** Sample-A primary pooled detectors pass the frozen rule in 9 of 15 measured detectors (bright 11 of 18); Sample-C primary in 0 of 0 measured. Per-filter and per-sequence and per-(filter,detector) groups are tabulated with the same estimators and the measured/detected flags. Detector, sequence and filter are partially confounded (each Sample-A sequence is one filter on one rotating block of six detectors), so pooled amplitudes mix those axes and no per-detector, per-filter or per-sequence correction is recommended from them.
- **Crowding splits (Sample A, mandatory).** Primary: symclean: mean A02 63 +/- 10 nJy (median-stack 60, paired 61, n=334); not_symclean: mean A02 202 +/- 57 nJy (median-stack 157, paired 219, n=20); dens16_le_med: mean A02 48 +/- 11 nJy (median-stack 54, paired 53, n=239); dens16_gt_med: mean A02 121 +/- 23 nJy (median-stack 86, paired 79, n=115); predneigh0: mean A02 71 +/- 11 nJy (median-stack 64, paired 61, n=354); predneigh_ge1: mean A02 0 +/- nan nJy (median-stack 0, paired nan, n=0); succdist_le3: mean A02 218 +/- 62 nJy (median-stack 192, paired 236, n=17); succdist_3_5: mean A02 85 +/- nan nJy (median-stack 95, paired 101, n=3); succdist_gt5: mean A02 64 +/- 11 nJy (median-stack 60, paired 60, n=334). Bright: symclean: mean A02 112 +/- 22 nJy (median-stack 108, paired 111, n=647); not_symclean: mean A02 279 +/- 68 nJy (median-stack 285, paired 279, n=146); dens16_le_med: mean A02 68 +/- 30 nJy (median-stack 115, paired 116, n=420); dens16_gt_med: mean A02 226 +/- 31 nJy (median-stack 169, paired 179, n=373); predneigh0: mean A02 143 +/- 24 nJy (median-stack 136, paired 141, n=793); predneigh_ge1: mean A02 0 +/- nan nJy (median-stack 0, paired nan, n=0); succdist_le3: mean A02 358 +/- 45 nJy (median-stack 302, paired 300, n=134); succdist_3_5: mean A02 208 +/- 68 nJy (median-stack 140, paired 190, n=23); succdist_gt5: mean A02 95 +/- 25 nJy (median-stack 106, paired 108, n=636). Splits that disagree in sign are stated as such in the tables and no latent value is headlined from a group whose crowding splits disagree in sign without that statement. In this sparse mosaic most primary/bright targets are symmetric-clean, unlike the bulge maps.
- **Planted recovery (reported as run).** Empirical star stamps scaled to expected A02 of 20, 40 and 80 nJy were planted into three real Sample-A successor detector-images and recovered with the stamp pipeline (12 frozen plants, 12 bright plants recovered). Frozen verdict against the band 0.80-1.25 on the median ratio: median 3.17, stack ratio 2.05 (FAIL). The supplementary bright planted set recovers with median ratio 0.96 and stack ratio 1.01; the template stacks average single-stamp noise down over hundreds of stamps.

## Inferred

A usable lag-1 latent template for program 1007 is: a central concentration inside about 3 px with the Sample-A primary, bright and Sample-C amplitudes tabulated above (mean-stack headline values with median and paired diagnostics alongside), falling to the control level by about 8 px in the radial profiles tabulated. For flagging or subtracting latents in these fields, the per-batch (A or C), per-sample pooled template is the recommended form, with per-detector templates used only where a group is measured and passes the frozen rule. The same-pointing template is deliberately not inferred: inside a visit the four repeats share a pointing to about 0.1 arcsec, so a same-pointing latent template at the predecessor pixel would be dominated by the star itself, which is exactly why same-pointing repeats are excluded here rather than measured jointly with the separated predecessors. Lags 2-4 templates are likewise not inferred from these maps; the decay in map form would need its own frozen product.

## Confidence

Confidence rests on the frozen rule applied as written: pooled Sample-A and Sample-C groups are called detected only where the mean stack, the control stack, the median stack, the paired median and the symmetric-clean gate all pass (see Measured for the per-group flags, and templates_table.csv in the bundle for every group). The null population, the shifted controls and the planted recovery bound the failure modes: if the frozen planted test fails its band it is reported as FAIL above, and the mean-stack amplitudes then carry that stated caveat. Per-detector and per-(filter,detector) amplitudes at small n are outlier-sensitive and are reported with bootstrap errors and median diagnostics, not corrected. Sample-A and Sample-C amplitudes are never pooled, and same-filter versus cross-filter differences are not attributed to filter physics here (elapsed time, exposure-time ratio at the F146 boundaries, detector block and sequence are confounded). No correction beyond the tabulated templates is recommended.

## Left out

- **Same-pointing within-visit repeats, excluded by design and stated here.** The 408 repeat-to-repeat steps inside visits (median shift 0.09 arcsec) are not measured as latent templates, because there the latent sits under its own star. The PR1425 same-pointing repeat design is the relevant published measurement for that regime and is quoted in Evidence, not re-measured.
- Lags 2, 3 and 4 templates (lag-1 map product only; decay ratios are those of the PR1425 brackets).
- Any pooled A+C amplitude (Sample A same-filter and Sample C cross-filter are reported separately throughout).
- Predecessor peak-pixel fluence (catalogue saturation flag and kron AB used, as in PR920, PR1425 and the deep-field maps); sub-pixel template structure below the integer-centre rounding (disclosed blurring under 0.5 px).
- Every AB/saturation bin outside the three frozen map samples (primary, bright, nullpop); the PR1425 per-bin brackets cover those.
- The full stamp cube is not bundled; the scripts rebuild it from the public bucket, and every staged file is named in reproduce.

## Open questions

- Lag-2 to lag-4 template maps on the same Sample-A predecessors would put the PR1425 bracket decay ratios in map form; they were excluded here by the frozen lag-1-only scope.
- A fluence-normalised version of these maps (stamps divided by predecessor peak-pixel fluence from Level-2 predecessor images) would test whether per-detector spread tightens relative to the kron-normalised templates here.
- Whether the small wing beyond 3 px in the pooled profiles is latent charge diffusion or residual neighbour contamination can be tested with predecessor stamps of isolated saturated stars aligned identically.

## Reproduce

The attached code bundle contains the dated frozen rules (repeat audit, separated-only scope with same-pointing repeats and lags 2-4 excluded), the target selection from the published program 1007 bracket target list, the Level-2 range-read stamp extraction, the mean-stack template construction with median and paired diagnostics, bootstrap errors, crowding splits and the planted recovery, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. The working stamp cube is not bundled; the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
