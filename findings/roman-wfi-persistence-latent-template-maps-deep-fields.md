---
id: roman-wfi-persistence-latent-template-maps-deep-fields
name: 'Roman WFI lag-1 persistence latent template maps in the deep fields (programs 1049, 1062 and 1084)'
short_description: 'Stacked lag-1 latent template maps per detector/filter, deep fields 1049/1062/1084: pooled A02 80 nJy, null 5.6 nJy'
claim: 'Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give 2D lag-1 latent template maps per detector and filter for saturated AB 16-18 predecessors in programs 1049, 1062 and 1084 (7770 targets, 175 successor detector-images; 2104 valid primary centre stamps, 3639 valid null-population centre stamps). The pooled primary template from the frozen mean stack has aperture amplitude A02 80 +/- 8 nJy (normalised 1.52e-4 of predecessor kron flux) and A04 160 nJy, with a radial signal profile of 15.5 (0-1 px), 8.1 (1-2 px), 2.7 (2-3 px), 1.7 (3-5 px), 0.9 (5-8 px), 0.4 (8-12 px), 0.1 (12-20 px) nJy per pixel against a control stack near 1 nJy per pixel. The median-stack diagnostic gives a cleaner template at A02 64 nJy pooled (paired per-target median 64 nJy), and per-detector median-stack A02 amplitudes from 41 to 92 nJy across all 18 detectors, while the unsaturated AB 19-21 null population gives a pooled mean A02 of 5.6 +/- 3.2 nJy and a median-stack A02 of 3.1 nJy. Program 1062 (306.8 s exposures, 408.0 s in F184) is measured in template form here for the first time, with median-stack A02 amplitudes of 61 to 84 nJy across its six filters. Per-detector mean-stack amplitudes pass the frozen detection rule in 15 of 18 pooled detectors; the three exceptions (wfi05, wfi11, wfi15) are dominated by single-stamp outliers in the mean and are positive in the median diagnostic. The frozen latent-level planted test fails its median-ratio band (median 0.54, stack ratio 0.62, n=12 at 40-160 nJy in noisy 60 s images where single-stamp A02 scatter is about 107 nJy), while a supplementary bright planted set recovers with median ratio 1.01 and stack ratio 1.00, showing the stamp pipeline itself is unbiased at high signal-to-noise.'
claim_type: measurement
status: candidate
kind: persistence-latent-template-maps
batch_count: 7770
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-wfi-persistence-latent-template-maps-deep-fields/fig2_detectors.png
    label: 'Per-detector lag-1 template amplitudes pooled over program and filter: normalised primary amplitude (top) and raw primary versus null-population A02 (bottom), with bootstrap errors. wfi05, wfi11 and wfi15 mean-stack error bars are inflated by single-stamp outliers; see the median diagnostic in the tables.'
  - src: findings/assets/roman-wfi-persistence-latent-template-maps-deep-fields/fig3_radial.png
    label: 'Pooled radial profiles: primary signal (blue), null-population signal (grey) and primary control stack (orange dashed). The latent template is concentrated inside about 3 px.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-wfi-persistence-latent-template-maps-deep-fields/fig1_maps.png
  figure_caption: 'Lag-1 latent template maps (centre stack minus shifted-control stack) for saturated AB 16-18 predecessors. Top left: pooled mean stack over all programs (the frozen headline estimator); note the diagonal streak from a small number of outlier stamps, absent in the median map next to it. Top third: unsaturated AB 19-21 null-population mean stack, showing no central template. Remaining panels: median-stack maps for the largest measured (program, filter, detector) groups. Common colour scale in nJy per pixel.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI programs 1049 1062 and 1084 deep-field persistence latent template maps roman-wfi-persistence-latent-template-maps-deep-fields
summary_rows:
- label: 'Searched'
  value: '7770 targets (3030 primary saturated AB16-18, 4740 null unsaturated AB19-21 capped), 175 successor detector-images'
  dim: '1049/1084 lag-1 pairs from the published decay-law triples; 1062 earliest separated lag-1 pair per filter (6 filters, all 18 detectors)'
- label: 'Pooled primary template (mean stack)'
  value: 'A02 80 +/- 8 nJy, normalised 1.52e-4; A04 160 nJy; peak 15.5 nJy/pixel'
  dim: 'n=2104 valid centre stamps; control-stack A02 8.2 nJy'
- label: 'Median diagnostic'
  value: 'median-stack A02 64 nJy, A04 81 nJy; paired per-target median 64 nJy'
  dim: 'Per-detector median-stack A02 41 to 92 nJy (all 18 detectors positive)'
- label: 'Null population (unsaturated AB19-21)'
  value: 'pooled mean A02 5.6 +/- 3.2 nJy; median-stack A02 3.1 nJy'
  dim: 'n=3639 valid centre stamps; consistent with the small unsaturated latents of the decay law'
- label: 'Per-detector and per-group coverage'
  value: '15 of 18 pooled detectors pass the frozen mean-stack detection rule; 32 of 44 measured (program, filter, detector) primary groups detected'
  dim: 'wfi06 sampled only through program 1062; program 1049 per-detector groups are below the n>=15 measurement threshold (pooled only)'
- label: 'Program 1062 (new in template form)'
  value: 'median-stack A02: 61-84 nJy (filters f062, f087, f106, f129, f158, f184)'
  dim: '306.8 s exposures (408.0 s F184), about 6 min cadence, shifts about 1510 arcsec'
- label: 'Planted recovery'
  value: 'frozen latent-level median ratio 0.54 (fail, band 0.80-1.25), stack 0.62; bright supplementary median 1.01, stack 1.00'
  dim: 'n=12 each; single-stamp A02 scatter about 107 nJy in the 60 s planted images explains the latent-level failure'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Predecessor fluxes for 1049/1084 are from the public Level-4 catalogues via the published decay-law target lists (read-only); 1062 targets use the cached public Level-4 catalogues.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Pooled lag-1 latent template: A02 80 +/- 8 nJy (mean) / 64 nJy (median) for saturated AB16-18; null population 5.6 +/- 3.2 nJy'
reproduce:
  command: 'sh findings/code/roman-wfi-persistence-latent-template-maps-deep-fields/run_all.sh'
  files:
  - path: findings/code/roman-wfi-persistence-latent-template-maps-deep-fields/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-wfi-persistence-latent-template-maps-deep-fields/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-wfi-persistence-latent-template-maps-deep-fields/RULES.md
    label: 'Frozen dated rules (2026-12-14) with mechanics amendments, written before any successor pixel stamp was read'
  - path: findings/code/roman-wfi-persistence-latent-template-maps-deep-fields/01_select.py
    label: 'Pair and target selection (PR920 targets for 1049/1084; earliest separated lag-1 pair per filter for 1062)'
  - path: findings/code/roman-wfi-persistence-latent-template-maps-deep-fields/02_stack.py
    label: 'Level-2 range-read successor stamp extraction (centre plus two shifted controls per target)'
  - path: findings/code/roman-wfi-persistence-latent-template-maps-deep-fields/stamps_lib.py
    label: 'Frozen 41x41 stamp extraction, sky ring and aperture definitions'
  - path: findings/code/roman-wfi-persistence-latent-template-maps-deep-fields/03_templates.py
    label: 'Frozen mean-stack template maps, aperture amplitudes, bootstrap errors and detection rule'
  - path: findings/code/roman-wfi-persistence-latent-template-maps-deep-fields/03b_median.py
    label: 'Median-stack and paired-median diagnostic table'
  - path: findings/code/roman-wfi-persistence-latent-template-maps-deep-fields/03c_medmaps.py
    label: 'Median-stack template maps used in the figure'
  - path: findings/code/roman-wfi-persistence-latent-template-maps-deep-fields/04_planted.py
    label: 'Planted latent recovery: frozen latent-level set plus supplementary bright set'
  - path: findings/code/roman-wfi-persistence-latent-template-maps-deep-fields/05_fig.py
    label: 'Figure script (template maps, per-detector amplitudes, radial profiles)'
  - path: findings/code/roman-wfi-persistence-latent-template-maps-deep-fields/06_entry.py
    label: 'Generator of this entry'
  - path: findings/code/roman-wfi-persistence-latent-template-maps-deep-fields/calio.py
    label: 'HTTP range reader for Level-2 cal images (pattern copied from the published deep-field decay-law measurement)'
  - path: findings/assets/roman-wfi-persistence-latent-template-maps-deep-fields/fig1_maps.png
    label: 'Template maps: pooled mean (headline), pooled median and per-group median maps, null pooled mean'
  - path: findings/assets/roman-wfi-persistence-latent-template-maps-deep-fields/fig2_detectors.png
    label: 'Per-detector A02 amplitudes: normalised primary (top) and raw primary versus null population (bottom)'
  - path: findings/assets/roman-wfi-persistence-latent-template-maps-deep-fields/fig3_radial.png
    label: 'Pooled radial profiles of the template maps'
  - path: findings/assets/roman-wfi-persistence-latent-template-maps-deep-fields/tables.txt
    label: 'All template amplitude tables (mean stack, median diagnostic, radial profiles, coverage, planted recovery)'
---

## Evidence

The published deep-field decay law (`roman-wfi-persistence-decay-law`, PR920) measures median lag-1 latent aperture fluxes as a function of predecessor brightness, saturation, detector and program for programs 1084 and 1049, using forced photometry at predecessor pixels in rotating detector blocks (wfi06 unsampled). The LMC, 1061, Kepler, M13, bulge and other persistence measurements in this repository likewise report aperture brackets per program. None of them publishes the two-dimensional stacked latent image itself: the per-detector, per-filter template map, its radial profile, or a template amplitude measured from the stacked map with shifted-control stacks from the same successor images. A grep of all `muse_*persist*` folders and of Skydex findings for latent map, template or stack products found no such product before this task, so this entry is the map product rather than a re-measurement of the PR920 medians, which are quoted here for comparison and not refitted.

The main figure shows the pooled mean-stack template, the pooled median-stack template, the null-population map, and median maps for the largest measured (program, filter, detector) groups. The detector figure shows per-detector amplitudes pooled over program and filter, and the radial figure shows the pooled profile. All group amplitudes, including groups below the measurement threshold, are tabulated in the bundle.

## Measured

- **Sample (frozen before any successor pixel was read, dated rules in the bundle).** Lag-1 pairs only, same filter and equal exposure time: for 1049 and 1084, the lag-1 pairs of the twelve PR920 triples (detector blocks as implemented there, so wfi06 is absent for these two programs); for 1062, the earliest separated lag-1 pair per filter from the exposure headers (consecutive exposures, same filter, start gap under 15 min, pointing shift over 60 arcsec; in practice shifts of about 1510 arcsec and gaps of about 6 min), all 18 detectors. Targets are isolated catalogue predecessors with no successor-catalogue source above 0.5 percent of the predecessor kron flux within 2.5 px. The primary sample is saturated-flagged predecessors with kron AB 16-18 (3030 targets); the null population is unsaturated AB 19-21 predecessors capped at 30 per (program, filter, detector) (4740 targets). No target was selected on its successor pixels.
- **Stamps and stacks.** For each target, a 41 by 41 pixel stamp is cut from the Level-2 successor image at the integer predecessor pixel, sky-subtracted by the median of the 16-20.5 px ring, with DQ pixels masked; identical stamps at (+37,-29) and (-29,+41) px in the same image form the controls. A stamp is invalid if it crosses the image edge, has fewer than 100 usable ring pixels, has any masked pixel within 3 px of centre, or is more than 20 percent masked. Of 7770 centre stamps, 5743 are valid (2104 primary, 3639 null); 11420 control stamps are valid. The headline template is the mean centre stack minus the mean control stack; the median stack and the per-target paired median are reported as diagnostics (see the outlier discussion below). Aperture amplitudes A02 (radius 1.818 px) and A04 (3.636 px) are sums of the template map; errors are bootstrap over targets (200 resamples, seed fixed in the rules). A group is measured only with at least 15 valid centre stamps, and detected only if A02 exceeds 3 bootstrap sigma with the control-only A02 within 3 sigma of zero.
- **Pooled template.** Mean stack (n=2104): A02 80 +/- 8 nJy, normalised 1.52e-4 of predecessor kron flux; A04 160 nJy; peak 15.5 nJy per pixel; control-stack A02 8.2 nJy. Median stack: A02 64 nJy and A04 81 nJy (peak 14.1 nJy per pixel), paired per-target median 64 nJy. The radial signal profile (mean stack, nJy per pixel by annulus) is 15.5 (0-1 px), 8.1 (1-2 px), 2.7 (2-3 px), 1.7 (3-5 px), 0.9 (5-8 px), 0.4 (8-12 px), 0.1 (12-20 px), against a control stack near 0.7-1.6 nJy per pixel at all radii and a null-population signal below 1.3 nJy per pixel in every annulus (below 0.6 beyond 1 px). The template is therefore concentrated inside about 3 px with a small wing to about 8 px, and the mean-stack A04/A02 ratio of about 2.0 is inflated by outlier stamps relative to the median-stack ratio of about 1.3; the median radial shape is the cleaner template description.
- **Per-detector amplitudes (pooled over program and filter).** Mean-stack normalised A02 fractions range from 5.5e-5 (wfi11) to 2.5e-4 (wfi15) with 15 of 18 detectors passing the frozen detection rule; wfi05 (mean 207 +/- 105 nJy), wfi11 (20 +/- 33 nJy) and wfi15 (101 +/- 37 nJy) do not pass. The median diagnostic is uniformly positive: median-stack A02 from 41 nJy (wfi07) to 92 nJy (wfi06), paired medians 42-91 nJy. wfi06 is sampled only through program 1062 (63 valid primary stamps; mean A02 102 +/- 7 nJy, normalised 1.88e-4, detected). Detector, program, filter and exposure time are partially confounded in the pooled groups (the 1049 detectors come only from F062/F158 at 60 s, the 1062 detectors from six filters at 306.8/408.0 s), so the pooled per-detector spread is reported as measured amplitudes, not as a hardware correction. Within program 1084 F158 alone, mean-stack per-group amplitudes are outlier-dominated for several detectors (for example wfi11 at -95 +/- 83 nJy in the mean while its pooled median-stack value is +57 nJy), which is why the median maps are shown per group in the figure.
- **Per-filter amplitudes.** Median-stack A02 by program: 1049 F062 51 nJy and F158 50 nJy; 1062 filters F062/F087/F106/F129/F158/F184 give 61/84/77/75/61/79 nJy; 1084 F106/F129/F158 give 63/68/50 nJy. Mean-stack values are tabulated alongside; two 1062 filter means (F106 137 +/- 45 nJy, F184 183 +/- 91 nJy) are inflated by single-stamp outliers and their median values (77 and 79 nJy) are the representative template amplitudes. At fixed saturated AB 16-18, the 1062 normalised median amplitudes (0.93e-4 to 1.55e-4) sit between the 1049 values (about 0.5e-4) and the 1084 values (0.85e-4 to 1.24e-4), consistent with the exposure-time dependence of the fraction established in PR920 (60 s versus 297 s) extended to the 306.8 s cadence of 1062, with the F184 exposure (408.0 s) not obviously separated from the other 1062 filters at fixed AB.
- **Null population.** Unsaturated AB 19-21 predecessors (n=3639 valid): pooled mean A02 5.6 +/- 3.2 nJy, median-stack A02 3.1 nJy, paired median 2.5 nJy. Per-detector pooled mean amplitudes are consistent with zero within bootstrap errors except for two outlier-inflated detectors (wfi03 41 +/- 39 nJy, wfi17 35 +/- 18 nJy in the raw mean; their median-stack values are 4.2 and 4.4 nJy). The null template in the figure shows no central source. This matches the PR920 law, under which unsaturated predecessors leave at most about 8 nJy median latent flux.
- **Coverage and detection counts.** Of 157 primary (program, filter, detector) groups defined by the sampled pairs, 44 meet the n>=15 measurement threshold and 32 pass the frozen detection rule. All 21 program-1049 groups fall below threshold individually (3-7 valid stamps each) and are measured only in pooled groups. Program 1062 contributes 18 measured groups (15 detected); program 1084 contributes 26 (17 detected). Insufficient groups are listed in the tables with their counts, not their amplitudes.
- **Planted recovery (reported as run).** Twelve empirical star stamps scaled to expected A02 of 40, 80 and 160 nJy were planted into three real 60 s successor images and recovered with the stamp pipeline. The frozen verdict fails: median recovered/expected 0.54 against the frozen band 0.80-1.25, stack ratio 0.62. The twelve measurements scatter with standard deviation about 107 nJy around their expected values, larger than the planted fluxes themselves for the 40 nJy plants, so single-stamp ratios at latent level in these images are noise-dominated (the same images give per-target paired A02 scatter of order 100 nJy for real targets). A supplementary bright planted set on the same images (expected A02 from about 50 to 3400 nJy) recovers cleanly: median ratio 1.01, stack ratio 1.00 (n=12). The stamp extraction, sky ring and aperture code are therefore unbiased at high signal-to-noise, and the latent-level plants measure the single-stamp noise floor rather than a pipeline bias; the template stacks average that noise down over thousands of stamps (bootstrap A02 sigma 8 nJy pooled).

## Inferred

A usable lag-1 latent template for the deep fields is: a central concentration with pooled median-stack A02 about 64 nJy for saturated AB 16-18 predecessors (normalised about 1.1e-4 of kron flux in the median stack, 1.5e-4 in the mean stack), falling to about 1 nJy per pixel beyond 8 px, with per-detector median amplitudes spanning a factor of about two (41-92 nJy) across the array. For subtracting or flagging latents in catalogue work, the median-stack template is recommended over the mean stack, because individual successor stamps frequently contain unrelated real sources, cosmic rays or trails inside the 41 px window that dominate mean stacks of tens of stamps (the diagonal streak in the pooled mean map, absent in the median map, is one such feature). The unsaturated null template at a few nJy confirms that saturation remains the operational predictor, as in PR920. Program 1062 extends the template measurement to a third deep field at 306.8 s cadence: its per-filter median amplitudes (61-84 nJy) and normalised fractions are close to the 1084 values, as expected at similar exposure time, and no filter (including the 408.0 s F184 pair) stands out in the median diagnostic. Nothing here re-adjudicates any named source, and no per-detector correction beyond the tabulated template amplitudes is recommended, given the program/filter confounding in the pooled detector groups.

## Confidence

Confidence in the pooled template detection and shape is good: the primary centre stack exceeds its control stack by 9 sigma in the pooled mean A02 and the median and paired estimators agree at 64 nJy; the null population, measured identically, is consistent with a few nJy; per-detector median amplitudes are positive for all 18 detectors with a narrow range; and the bright planted set recovers to 1 percent in the stack. Confidence in individual per-group mean amplitudes is deliberately low where n is small: bootstrap errors are large, several groups are dominated by single outlier stamps (documented detector by detector in the tables), and the frozen latent-level planted test fails its band at single-stamp level, which limits how literally any single-stamp latent flux can be read. The 1049 per-detector templates are unmeasured individually (pooled only), and wfi06 rests on program 1062 alone.

## Left out

- Lag 2 and lag 3 templates (this is a lag-1 map product only; decay ratios are those of PR920).
- Cross-filter predecessor/successor pairs and same-pointing repeats, excluded by design as in PR920.
- wfi06 for programs 1049 and 1084 (absent from the PR920 detector rotation reused here); present through program 1062.
- Program 1049 per-(filter, detector) maps (below the frozen n>=15 threshold; pooled per-filter and per-detector values only).
- Predecessor peak-pixel fluence (catalogue saturation flag and kron AB used as in PR920); sub-pixel template structure below the integer-centre rounding (disclosed blurring under 0.5 px); elapsed-time versus exposure-count separation (near-constant cadence within each program).
- The full 7770 by 3 stamp cube (about 120 MB in the working folder) is not bundled; the scripts rebuild it from the public bucket, and the template maps summarised here are in the tables and figure. Mean-stack per-group maps are not shown individually because at n of tens they are outlier-dominated; their amplitudes are tabulated.

## Open questions

- A fluence-based template (normalising stamps by predecessor peak-pixel fluence from Level-2 predecessor images) would test whether the per-detector amplitude spread tightens relative to the kron-normalised values here.
- Templates for the remaining deep-field-style programs with separated lag-1 pairs (for example the 1061 sequential filter blocks measured at catalogue level by another agent) would complete the exposure-time ladder between 60 s and 408 s in map form.
- Whether the small wing (1-3 nJy per pixel at 3-8 px in the pooled profile) is charge diffusion in the latent release or residual neighbour contamination can be tested with predecessor stamps of isolated saturated stars aligned identically.

## Reproduce

The attached code bundle contains the dated frozen rules (with mechanics amendments on the sample label, the planted-proof stamp selection and the figures), the pair and target selection, the Level-2 range-read stamp extraction, the mean-stack template construction with bootstrap errors, the median diagnostic, the planted recovery, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range requests and never written to disk. The working stamp cube is not bundled (about 120 MB); the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
