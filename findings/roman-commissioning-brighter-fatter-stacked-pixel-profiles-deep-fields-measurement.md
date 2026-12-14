---
id: roman-commissioning-brighter-fatter-stacked-pixel-profiles-deep-fields-measurement
name: "Brighter-fatter stacked pixel-profile measurement in deep fields 1049, 1062 and 1084"
batch_count: 38
short_description: "Flux-binned stacked L2 radial profiles and widths in deep fields 1049/1062/1084 (stacked pixel test)"
claim: "Measurement, not a candidate list. Flux-binned STACKED pixel profiles from Level-2 cal images in commissioning deep fields 1049, 1062 and 1084: 3947 kept stars in 13 program-filter groups (first 3 sorted exposures per group, detectors 1/9/18, 117 detector-exposures by HTTP range reads; 5744 catalogue candidates tested, 1582 excluded as core-saturated). Median normalised radial profiles per flux bin (AB 17-18, 18-19, 19-20, 20-21.5) give a stacked width W (second moment within 10 pix) and growth curves G(r). Pooled stacked slopes b(ln W) vs magnitude are -0.005 to +0.006 per mag (13 of 13 groups measured), and 0 of 13 groups pass the full frozen stacked-BF gate (200x within-cell label scramble, bright-minus-faint amplitude and bootstrap, exposure split halves, offset-stack gate, planted recovery). A physical brighter-fatter attribution is made only for gate-passing groups; every other group is reported as a measured or not-measured stacked trend with the failed gate element named. This estimator is distinct from PR1477 (catalogue ln-fwhm slopes -0.190 to -0.112 per mag quoted not refit; its frozen per-star pixel subset P1 FAILED where measured in 1049 and was NOT_MEASURED in 1062/1084 under its any-DQ central-5x5 rule) and does not relabel that result. No source is claimed."
claim_type: measurement
status: candidate
kind: brighter-fatter-stacked-pixel-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutouts:
  - src: findings/assets/roman-commissioning-brighter-fatter-stacked-pixel-profiles-deep-fields-measurement/fig_profiles.png
    label: "Stacked normalised radial profiles per program-filter and flux bin (median surface brightness divided by star total within 14 pix) vs radius; the faintest bin is B4 (AB 20-21.5)"
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-brighter-fatter-stacked-pixel-profiles-deep-fields-measurement/fig_widths.png
  figure_caption: "Left: stacked ln width vs bin median magnitude per program-filter. Right: pooled stacked slopes b(ln W) per mag with bootstrap SE, exposure split halves (triangles), and the 200x label-scramble p99 band (red ticks)"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI deep-field programs 1049 (COSMOS), 1062 (EDFS) and 1084 (PFAC)
- Stacked-estimator follow-up to roman-commissioning-brighter-fatter-deep-fields-measurement (PR1477), whose catalogue slopes are quoted not refit here and whose frozen pixel subset P1 is neither relabelled nor superseded
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1049, 1062 and 1084, public products via STScI MAST (Level-2 cal images by HTTP range reads; on-disk slim Level-4 catalogues read-only for star selection)"
reproduce:
  command: "sh findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-deep-fields-measurement/run_all.sh"
  files:
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-deep-fields-measurement/run_all.sh
    label: "Gated pipeline in order (load gate, audit, planted, stacked measurement, analysis, figures, entry)"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-deep-fields-measurement/gated_run.py
    label: "Load-gated launcher (wait while 1-min load >= 40, never start at >= 48, one worker)"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-deep-fields-measurement/calio.py
    label: "HTTP range reads of L2 cal arrays from the public bucket"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-deep-fields-measurement/stacklib.py
    label: "Radial binning, quadrant profiles and stacked width/growth estimator"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-deep-fields-measurement/01_audit.py
    label: "Slim inventory and catalogue bin counts only (before freezing)"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-deep-fields-measurement/02_planted.py
    label: "Planted Gaussian profile recovery and null plant through the identical estimator"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-deep-fields-measurement/03_measure.py
    label: "Frozen stacked measurement: candidates, saturation masking/exclusion rules, per-star and offset profiles"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-deep-fields-measurement/04_analysis.py
    label: "Stacks, widths, growth curves, bootstrap, label scramble, split halves, offset and rotation controls, frozen gate"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-deep-fields-measurement/05_figures.py
    label: "Stacked profile, width-slope and growth-curve figures"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-deep-fields-measurement/06_summary.py
    label: "Summary numbers, tables bundle and this entry, read from the measured tables"
  - path: findings/assets/roman-commissioning-brighter-fatter-stacked-pixel-profiles-deep-fields-measurement/fig_profiles.png
    label: "Stacked normalised radial profiles per group and flux bin"
  - path: findings/assets/roman-commissioning-brighter-fatter-stacked-pixel-profiles-deep-fields-measurement/fig_widths.png
    label: "Stacked width slopes with bootstrap, split-half and scramble controls"
  - path: findings/assets/roman-commissioning-brighter-fatter-stacked-pixel-profiles-deep-fields-measurement/fig_growth.png
    label: "Growth curves G(r) per group and flux bin"
  - path: findings/assets/roman-commissioning-brighter-fatter-stacked-pixel-profiles-deep-fields-measurement/tables_bundle.txt
    label: "Widths, controls, star counts, planted recovery, growth curves, frozen rules, and the quoted PR1477 background"
  data_inputs: "On-disk slim Level-4 catalogues read-only (muse_binaries 1049 slim, muse_psfshape 1062 slim, muse_bfdeepfields-built 1084 slim) for star selection; Level-2 cal pixels read from the public bucket by HTTP range requests (nothing retained). Frozen rules dated 2026-12-14 in the bundle."
summary_rows:
- label: "Sample"
  value: "3947 kept stars; 13 program-filter groups; 38 detector cells with slopes"
  dim: "AB 17-21.5 in 4 flux bins, S/N>50, neighbour >2 arcsec; 5744 candidates tested, 1582 core-saturated excluded"
- label: "Stacked width slopes"
  value: "-0.005 to +0.006 per mag (13 of 13 groups measured)"
  dim: "Median stacked profiles, W = second moment within 10 pix; bootstrap SEs in the bundle"
- label: "Frozen stacked-BF gate"
  value: "0 of 13 groups pass every element"
  dim: "Scramble null, amplitude+bootstrap, split halves, offset gate, planted recovery"
- label: "Relation to PR1477"
  value: "Catalogue slopes -0.190 to -0.112 per mag quoted not refit; P1 pixel subset FAILED/NOT_MEASURED there, not relabelled here"
  dim: "Distinct stacked estimator over 117 detector-exposures vs the P1 per-star subset"
---

# Brighter-fatter stacked pixel profiles in deep fields 1049, 1062 and 1084

Measurement only. No candidate is claimed. PR1477
(roman-commissioning-brighter-fatter-deep-fields-measurement) found a strong
flux dependence in the Level-4 catalogue size columns (pooled ln-fwhm slopes
-0.190 to -0.112 per mag, quoted here and not refit), but its frozen
per-star pixel subset P1 did not confirm it in the images: in 1049 (n=15
kept under an any-DQ central-5x5 rule) the moment-size slope had the
opposite sign and failed the frozen agreement rule, and in 1062/1084 that
rule kept zero stars. This entry is the distinct stacked estimator
specified in the brief: larger-N flux-binned stacked radial profiles from
Level-2 pixels (first 3 sorted exposures per program-filter, detectors
1/9/18, 117 detector-exposures), with bad pixels (DO_NOT_USE/SATURATED)
masked rather than discarding every star carrying any DQ flag, a
core-saturated (r<=2.5 pix) star exclusion, growth curves, a 200x
within-cell label scramble, offset stacks, rotation diagnostics and a
planted-profile recovery. Rules were frozen on 2026-12-14 before any
pixel profile was computed (bundle). Stacking does not relabel P1: both
results are reported in their own terms.

## Measured

- **1049 62** (n=275 kept stars, bins 1;2;3;4): stacked b(ln W) = +0.0055 +- +0.0052 per mag (bootstrap), bright-minus-faint Delta ln W = -0.0143 +- +0.0173, scramble SD +0.0036 (p99 |b| +0.0088), halves -0.0018/nan, offset max ratio +0.0057 (pass=True), growth slopes G2.5 -0.0015, G5 -0.0019, Delta G5 bright-faint +0.0054; per-detector slopes 1:0.0037;9:0.0038;18:0.0038; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1049 158** (n=376 kept stars, bins 1;2;3;4): stacked b(ln W) = -0.0027 +- +0.0044 per mag (bootstrap), bright-minus-faint Delta ln W = +0.0096 +- +0.0151, scramble SD +0.0015 (p99 |b| +0.0037), halves -0.0076/+0.0024, offset max ratio +0.0058 (pass=True), growth slopes G2.5 +0.0015, G5 -0.0002, Delta G5 bright-faint +0.0007; per-detector slopes 1:-0.0084;9:-0.0097;18:0.0043; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1062 62** (n=210 kept stars, bins 2;3;4): stacked b(ln W) = +0.0024 +- +0.0035 per mag (bootstrap), bright-minus-faint Delta ln W = -0.0045 +- +0.0072, scramble SD +0.0023 (p99 |b| +0.0065), halves nan/nan, offset max ratio +0.0010 (pass=True), growth slopes G2.5 -0.0021, G5 -0.0010, Delta G5 bright-faint +0.0019; per-detector slopes 1:0.0092;9:nan;18:-0.0066; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1062 87** (n=272 kept stars, bins 2;3;4): stacked b(ln W) = -0.0027 +- +0.0025 per mag (bootstrap), bright-minus-faint Delta ln W = +0.0050 +- +0.0048, scramble SD +0.0018 (p99 |b| +0.0051), halves -0.0002/-0.0032, offset max ratio +0.0011 (pass=True), growth slopes G2.5 +0.0006, G5 +0.0007, Delta G5 bright-faint -0.0013; per-detector slopes 1:0.0017;9:-0.0036;18:0.0016; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1062 106** (n=274 kept stars, bins 2;3;4): stacked b(ln W) = +0.0041 +- +0.0038 per mag (bootstrap), bright-minus-faint Delta ln W = -0.0081 +- +0.0077, scramble SD +0.0021 (p99 |b| +0.0086), halves +0.0045/nan, offset max ratio +0.0014 (pass=True), growth slopes G2.5 -0.0004, G5 -0.0005, Delta G5 bright-faint +0.0009; per-detector slopes 1:0.0015;9:-0.0013;18:0.0044; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1062 129** (n=283 kept stars, bins 2;3;4): stacked b(ln W) = +0.0017 +- +0.0026 per mag (bootstrap), bright-minus-faint Delta ln W = -0.0034 +- +0.0053, scramble SD +0.0018 (p99 |b| +0.0057), halves +0.0012/+0.0044, offset max ratio +0.0010 (pass=True), growth slopes G2.5 +0.0002, G5 -0.0011, Delta G5 bright-faint +0.0021; per-detector slopes 1:0.0018;9:0.0020;18:0.0027; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1062 158** (n=296 kept stars, bins 2;3;4): stacked b(ln W) = -0.0002 +- +0.0028 per mag (bootstrap), bright-minus-faint Delta ln W = +0.0008 +- +0.0057, scramble SD +0.0020 (p99 |b| +0.0055), halves +0.0036/-0.0076, offset max ratio +0.0008 (pass=True), growth slopes G2.5 +0.0000, G5 -0.0002, Delta G5 bright-faint +0.0004; per-detector slopes 1:-0.0012;9:-0.0014;18:-0.0003; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1062 184** (n=329 kept stars, bins 2;3;4): stacked b(ln W) = +0.0024 +- +0.0030 per mag (bootstrap), bright-minus-faint Delta ln W = -0.0053 +- +0.0069, scramble SD +0.0015 (p99 |b| +0.0043), halves +0.0042/-0.0001, offset max ratio +0.0002 (pass=True), growth slopes G2.5 -0.0016, G5 -0.0006, Delta G5 bright-faint +0.0013; per-detector slopes 1:0.0049;9:-0.0065;18:0.0086; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1084 87** (n=299 kept stars, bins 2;3;4): stacked b(ln W) = -0.0029 +- +0.0022 per mag (bootstrap), bright-minus-faint Delta ln W = +0.0053 +- +0.0040, scramble SD +0.0015 (p99 |b| +0.0042), halves -0.0025/-0.0034, offset max ratio +0.0015 (pass=True), growth slopes G2.5 +0.0006, G5 +0.0004, Delta G5 bright-faint -0.0006; per-detector slopes 1:-0.0002;9:-0.0065;18:-0.0037; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1084 106** (n=321 kept stars, bins 2;3;4): stacked b(ln W) = -0.0027 +- +0.0026 per mag (bootstrap), bright-minus-faint Delta ln W = +0.0055 +- +0.0053, scramble SD +0.0015 (p99 |b| +0.0039), halves -0.0023/-0.0047, offset max ratio +0.0051 (pass=True), growth slopes G2.5 +0.0005, G5 +0.0008, Delta G5 bright-faint -0.0016; per-detector slopes 1:-0.0068;9:0.0036;18:0.0009; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1084 129** (n=325 kept stars, bins 2;3;4): stacked b(ln W) = -0.0049 +- +0.0026 per mag (bootstrap), bright-minus-faint Delta ln W = +0.0118 +- +0.0060, scramble SD +0.0014 (p99 |b| +0.0038), halves -0.0034/-0.0066, offset max ratio +0.0015 (pass=True), growth slopes G2.5 +0.0017, G5 +0.0015, Delta G5 bright-faint -0.0034; per-detector slopes 1:-0.0011;9:-0.0013;18:-0.0035; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1084 158** (n=293 kept stars, bins 2;3;4): stacked b(ln W) = -0.0012 +- +0.0021 per mag (bootstrap), bright-minus-faint Delta ln W = +0.0025 +- +0.0045, scramble SD +0.0016 (p99 |b| +0.0046), halves -0.0016/-0.0000, offset max ratio +0.0009 (pass=True), growth slopes G2.5 -0.0010, G5 +0.0007, Delta G5 bright-faint -0.0014; per-detector slopes 1:0.0017;9:-0.0029;18:0.0024; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1084 184** (n=394 kept stars, bins 1;2;3;4): stacked b(ln W) = -0.0025 +- +0.0016 per mag (bootstrap), bright-minus-faint Delta ln W = +0.0094 +- +0.0051, scramble SD +0.0010 (p99 |b| +0.0028), halves -0.0022/-0.0024, offset max ratio +0.0011 (pass=True), growth slopes G2.5 +0.0022, G5 +0.0010, Delta G5 bright-faint -0.0037; per-detector slopes 1:0.0016;9:-0.0049;18:0.0047; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.

## Controls and planted recovery

Planted (C6): noiseless Gaussian stamps with planted ln-width slope
-0.025 per mag are recovered at -0.0241 per mag through the identical
estimator, and the constant-width null plant recovers
+0.0000 per mag (frozen pass band -0.025 +- 0.0075 and
|null| < 0.0075; mechanics check on noiseless stamps, stated as such).
Label scrambles (C1), exposure split halves (C2), faint-bin contrasts (C3),
offset stacks (C4), rotation quadrant RMS (C5) and saturation accounting
(C7) are tabled per group in the bundle (controls.csv, star_counts.csv).
A physical brighter-fatter attribution is made only where every element of
the frozen stacked gate passes; the status line above names the outcome
per group.

## Inferred

The stacked width/growth trends are reported group by group above. Where
the full frozen gate passes, the in-image stacked profile broadens toward
bright bins under controls that collapse under label scramble, survive
exposure split halves, and are not reproduced by offset stacks, which is
the stacked pixel-level brighter-fatter signature this estimator was
built to test. Where it does not pass, no physical attribution is made
from that group, whatever the catalogue slope in PR1477. The catalogue
result (PR1477, quoted not refit) and this stacked result answer different
questions: the first asks whether Level-4 size columns vary with flux (they
do, strongly), the second whether median Level-2 pixel profiles broaden
with flux at larger N under a saturation-aware frozen rule.

## Confidence and limits

Confidence rests on the scramble null, bootstrap errors on the stacked
amplitudes, exposure split halves, the offset gate and planted recovery,
all frozen before the pixel profiles were computed. Limits: rounded-centre
stamps (subpixel offsets average across bins, not modelled); masked-mean
imputation inside r<=14 pix; slim catalogues truncate at AB 17.0 so the
bright/saturated regime is not extrapolated to; detectors 1/9/18 and the
first-3-exposure subsets only; per-detector slopes descriptive; no
latent-image test (no source claimed); no external queries. Per-star
profile rows are rebuilt by run_all.sh on kurn and are not staged bulk.
