---
id: roman-ecliptic-1020-1083-brighter-fatter-stacked-pixel-profiles-measurement
name: "Brighter-fatter stacked pixel-profile measurement in ecliptic programs 1020 and 1083 per exposure-time class"
batch_count: 51
short_description: "Flux-binned stacked L2 radial profiles and widths in ecliptic 1020/1083 per exposure-time class (stacked pixel test)"
claim: "Measurement, not a candidate list. Flux-binned STACKED pixel profiles from Level-2 cal images in ecliptic commissioning programs 1020 and 1083, split by exposure-time class (1020 at 120.17 s and 306.76 s, 1083 at 294.11 s) with classes never pooled; 6388 kept stars in 19 program-class-filter groups (first 3 planned exposures per group, detectors 1/9/18, 171 detector-exposures by HTTP range reads; 9088 catalogue candidates tested, 2460 excluded as core-saturated). Median normalised radial profiles per flux bin (AB 17-18, 18-19, 19-20, 20-21.5) give a stacked width W (second moment within 10 pix) and growth curves G(r). Pooled stacked slopes b(ln W) vs magnitude are -0.010 to +0.007 per mag (17 of 19 groups measured), and 0 of 19 groups pass the full frozen stacked-BF gate (200x within-cell label scramble, bright-minus-faint amplitude and bootstrap, exposure split halves, offset-stack gate, planted recovery). A physical brighter-fatter attribution is made only for gate-passing groups; every other group is reported as a measured or not-measured stacked trend with the failed gate element named. This estimator is distinct from the ecliptic catalogue measurement (pooled ln-fwhm slopes -0.195 to -0.111 per mag quoted not refit; its frozen per-star pixel subset P1 failed in all 3 program-class units) and from the deep-field stacked measurement (1049/1062/1084, disjoint programs), and it does not relabel either result. No source is claimed."
claim_type: measurement
status: candidate
kind: brighter-fatter-stacked-pixel-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutouts:
  - src: findings/assets/roman-ecliptic-1020-1083-brighter-fatter-stacked-pixel-profiles-measurement/fig_profiles.png
    label: "Stacked normalised radial profiles per program-class-filter and flux bin, median surface brightness divided by star total within 14 pix vs radius; faintest bin is B4 AB 20-21.5; exposure-time classes never pooled"
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-ecliptic-1020-1083-brighter-fatter-stacked-pixel-profiles-measurement/fig_widths.png
  figure_caption: "Left stacked ln width vs bin median magnitude per program-class-filter. Right pooled stacked slopes b(ln W) per mag with bootstrap SE, exposure split halves as triangles, and the 200x label-scramble p99 band as red ticks; classes never pooled"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI ecliptic programs 1020 (120.17 s strip pairs and 306.76 s field visits) and 1083 (294.11 s strip triples and stares)
- Stacked-estimator companion to the ecliptic catalogue brighter-fatter measurement in the same programs, whose catalogue slopes are quoted not refit here and whose frozen pixel subset P1 is neither relabelled nor superseded
- Ecliptic counterpart of the deep-field stacked pixel-profile measurement in programs 1049, 1062 and 1084, whose frozen estimator and gates are adapted here with exposure-time class carried in every grouping
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1020 and 1083 (ecliptic), public products via STScI MAST; slim Level-4 catalogues from the ecliptic catalogue pipeline read-only for star selection and Level-2 cal pixels by HTTP range reads"
reproduce:
  command: "sh findings/code/roman-ecliptic-1020-1083-brighter-fatter-stacked-pixel-profiles-measurement/run_all.sh"
  files:
  - path: findings/code/roman-ecliptic-1020-1083-brighter-fatter-stacked-pixel-profiles-measurement/run_all.sh
    label: "Gated pipeline in order (load gate, audit, planted, stacked measurement, analysis, figures, entry)"
  - path: findings/code/roman-ecliptic-1020-1083-brighter-fatter-stacked-pixel-profiles-measurement/gated_run.py
    label: "Load-gated launcher (wait while 1-min load >= 40, never start at >= 48, one worker)"
  - path: findings/code/roman-ecliptic-1020-1083-brighter-fatter-stacked-pixel-profiles-measurement/calio.py
    label: "HTTP range reads of L2 cal arrays from the public bucket"
  - path: findings/code/roman-ecliptic-1020-1083-brighter-fatter-stacked-pixel-profiles-measurement/stacklib.py
    label: "Radial binning, quadrant profiles and stacked width and growth estimator"
  - path: findings/code/roman-ecliptic-1020-1083-brighter-fatter-stacked-pixel-profiles-measurement/RULES.md
    label: "Frozen rules dated 2026-12-14 before any ecliptic pixel profile, with dedup and never-pooled class rule"
  - path: findings/code/roman-ecliptic-1020-1083-brighter-fatter-stacked-pixel-profiles-measurement/01_audit.py
    label: "Slim inventory, frozen first-3 exposure plan and catalogue bin counts only"
  - path: findings/code/roman-ecliptic-1020-1083-brighter-fatter-stacked-pixel-profiles-measurement/02_planted.py
    label: "Planted Gaussian profile recovery and null plant through the identical estimator"
  - path: findings/code/roman-ecliptic-1020-1083-brighter-fatter-stacked-pixel-profiles-measurement/03_measure.py
    label: "Frozen stacked measurement per class, candidates, saturation masking and exclusion rules, per-star and offset profiles"
  - path: findings/code/roman-ecliptic-1020-1083-brighter-fatter-stacked-pixel-profiles-measurement/04_analysis.py
    label: "Stacks, widths, growth curves, bootstrap, label scramble, split halves, offset and rotation controls, frozen gate, per class"
  - path: findings/code/roman-ecliptic-1020-1083-brighter-fatter-stacked-pixel-profiles-measurement/05_figures.py
    label: "Stacked profile, width-slope and growth-curve figures per class"
  - path: findings/code/roman-ecliptic-1020-1083-brighter-fatter-stacked-pixel-profiles-measurement/06_summary.py
    label: "Summary numbers, tables bundle and this entry, read from the measured tables"
  - path: findings/assets/roman-ecliptic-1020-1083-brighter-fatter-stacked-pixel-profiles-measurement/fig_profiles.png
    label: "Stacked normalised radial profiles per group and flux bin"
  - path: findings/assets/roman-ecliptic-1020-1083-brighter-fatter-stacked-pixel-profiles-measurement/fig_widths.png
    label: "Stacked width slopes with bootstrap, split-half and scramble controls"
  - path: findings/assets/roman-ecliptic-1020-1083-brighter-fatter-stacked-pixel-profiles-measurement/fig_growth.png
    label: "Growth curves G(r) per group and flux bin"
  - path: findings/assets/roman-ecliptic-1020-1083-brighter-fatter-stacked-pixel-profiles-measurement/tables_bundle.txt
    label: "Widths, controls, star counts, planted recovery, growth curves, frozen plan and rules, and quoted background not refit here"
  data_inputs: "On-disk slim Level-4 catalogues from muse_eclipticbf read-only (1020 and 1083 slims and selected exposures) for star selection; Level-2 cal pixels read from the public bucket by HTTP range requests (nothing retained). Frozen rules dated 2026-12-14 in the bundle; exposure-time classes carried in every grouping and never pooled."
summary_rows:
- label: "Sample"
  value: "6388 kept stars; 19 program-class-filter groups; 51 detector cells with slopes"
  dim: "AB 17-21.5 in 4 flux bins, S/N>50, neighbour >2 arcsec; 9088 candidates tested, 2460 core-saturated excluded"
- label: "Stacked width slopes"
  value: "-0.010 to +0.007 per mag (17 of 19 groups measured)"
  dim: "Median stacked profiles, W as second moment within 10 pix; bootstrap SEs in the bundle; per class never pooled"
- label: "Frozen stacked-BF gate"
  value: "0 of 19 groups pass every element"
  dim: "Scramble null, amplitude plus bootstrap, split halves, offset gate, planted recovery, all per class"
- label: "Relation to ecliptic catalogue result"
  value: "Catalogue slopes -0.195 to -0.111 per mag quoted not refit; P1 pixel subset failed in 3 of 3 units there, not relabelled here"
  dim: "Distinct stacked estimator over the frozen first-3 plan per class versus the P1 per-star subset"
---

# Brighter-fatter stacked pixel profiles in ecliptic programs 1020 and 1083

Measurement only. No candidate is claimed. The ecliptic catalogue
measurement in these programs (quoted here, not refit) found pooled
ln-fwhm slopes of -0.195 to -0.111 per mag in 19 of 19
program-class-filter groups, but its frozen per-star pixel subset P1 did
not confirm the effect in the images (0 of 3 program-class units pass;
the two long-exposure classes retained zero stars under its any-DQ
central-5x5 rule). This entry is the distinct stacked estimator frozen
for the deep fields and adapted here per exposure-time class: larger-N
flux-binned stacked radial profiles from Level-2 pixels (first 3 planned
exposures per program-class-filter group, detectors 1/9/18), with bad
pixels (DO_NOT_USE/SATURATED) masked rather than discarding every star
carrying any DQ flag, a core-saturated (r<=2.5 pix) star exclusion,
growth curves, a 200x within-cell label scramble, offset stacks, rotation
diagnostics and a planted-profile recovery. Program 1020 was taken at
two exposure times and program 1083 at one; classes are carried in every
grouping and are never pooled, because depth, saturation distance and
catalogue fit behaviour all change with exposure time. Rules were frozen
on 2026-12-14 before any ecliptic pixel profile was computed (bundle).
Stacking does not relabel P1 or the catalogue result: each is reported
in its own terms, and this entry is the ecliptic counterpart of the
deep-field stacked measurement (1049/1062/1084, disjoint programs).

## Measured

- **1020 120s F062** (exptime 120.17 s, n=341 kept stars, bins 2;3;4): stacked b(ln W) = +0.0001 +- +0.0048 per mag (bootstrap), bright-minus-faint Delta ln W = -0.0003 +- +0.0109, scramble SD +0.0014 (p99 |b| +0.0039), halves +0.0088/-0.0187, offset max ratio +0.0187 (pass=True), growth slopes G2.5 -0.0001, G5 -0.0011, Delta G5 bright-faint +0.0027; per-detector slopes 1:-0.0092;9:0.0059;18:-0.0009; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1020 120s F087** (exptime 120.17 s, n=391 kept stars, bins 1;2;3;4): stacked b(ln W) = +0.0043 +- +0.0020 per mag (bootstrap), bright-minus-faint Delta ln W = -0.0140 +- +0.0066, scramble SD +0.0012 (p99 |b| +0.0032), halves +0.0038/+0.0115, offset max ratio +0.0024 (pass=True), growth slopes G2.5 -0.0017, G5 -0.0018, Delta G5 bright-faint +0.0054; per-detector slopes 1:0.0066;9:0.0051;18:0.0036; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1020 120s F106** (exptime 120.17 s, n=398 kept stars, bins 1;2;3;4): stacked b(ln W) = -0.0019 +- +0.0028 per mag (bootstrap), bright-minus-faint Delta ln W = +0.0059 +- +0.0088, scramble SD +0.0013 (p99 |b| +0.0041), halves -0.0046/+0.0033, offset max ratio +0.0060 (pass=True), growth slopes G2.5 +0.0008, G5 +0.0005, Delta G5 bright-faint -0.0014; per-detector slopes 1:0.0070;9:-0.0021;18:-0.0042; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1020 120s F129** (exptime 120.17 s, n=424 kept stars, bins 1;2;3;4): stacked b(ln W) = -0.0013 +- +0.0026 per mag (bootstrap), bright-minus-faint Delta ln W = +0.0049 +- +0.0084, scramble SD +0.0010 (p99 |b| +0.0027), halves -0.0024/+0.0010, offset max ratio +0.0162 (pass=True), growth slopes G2.5 +0.0002, G5 +0.0000, Delta G5 bright-faint -0.0002; per-detector slopes 1:0.0008;9:0.0014;18:0.0039; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1020 120s F158** (exptime 120.17 s, n=427 kept stars, bins 1;2;3;4): stacked b(ln W) = +0.0023 +- +0.0029 per mag (bootstrap), bright-minus-faint Delta ln W = -0.0067 +- +0.0092, scramble SD +0.0012 (p99 |b| +0.0028), halves -0.0013/+0.0081, offset max ratio +0.0024 (pass=True), growth slopes G2.5 -0.0005, G5 -0.0012, Delta G5 bright-faint +0.0038; per-detector slopes 1:-0.0092;9:0.0036;18:0.0025; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1020 120s F184** (exptime 120.17 s, n=425 kept stars, bins 1;2;3;4): stacked b(ln W) = -0.0096 +- +0.0028 per mag (bootstrap), bright-minus-faint Delta ln W = +0.0328 +- +0.0093, scramble SD +0.0016 (p99 |b| +0.0040), halves -0.0069/-0.0123, offset max ratio +0.0041 (pass=True), growth slopes G2.5 +0.0047, G5 +0.0046, Delta G5 bright-faint -0.0156; per-detector slopes 1:-0.0037;9:-0.0099;18:0.0009; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1020 120s F213** (exptime 120.17 s, n=422 kept stars, bins 1;2;3;4): stacked b(ln W) = -0.0011 +- +0.0030 per mag (bootstrap), bright-minus-faint Delta ln W = +0.0041 +- +0.0103, scramble SD +0.0013 (p99 |b| +0.0033), halves -0.0013/+0.0015, offset max ratio +0.0020 (pass=True), growth slopes G2.5 +0.0022, G5 +0.0020, Delta G5 bright-faint -0.0076; per-detector slopes 1:0.0050;9:-0.0018;18:0.0028; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1020 307s F062** (exptime 306.76 s, n=135 kept stars, bins 3;4): stacked b(ln W) = nan +- nan per mag (bootstrap), bright-minus-faint Delta ln W = +0.0014 +- +0.0251, scramble SD nan (p99 |b| nan), halves nan/nan, offset max ratio +0.0010 (pass=True), growth slopes G2.5 nan, G5 nan, Delta G5 bright-faint +0.0033; per-detector slopes 1:nan;9:nan;18:nan; frozen stacked-BF status: NOT_MEASURED.
- **1020 307s F087** (exptime 306.76 s, n=282 kept stars, bins 2;3;4): stacked b(ln W) = -0.0099 +- +0.0049 per mag (bootstrap), bright-minus-faint Delta ln W = +0.0210 +- +0.0106, scramble SD +0.0030 (p99 |b| +0.0116), halves -0.0217/-0.0020, offset max ratio +0.0033 (pass=True), growth slopes G2.5 +0.0044, G5 +0.0033, Delta G5 bright-faint -0.0072; per-detector slopes 1:-0.0025;9:-0.0022;18:-0.0202; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1020 307s F106** (exptime 306.76 s, n=292 kept stars, bins 2;3;4): stacked b(ln W) = -0.0024 +- +0.0051 per mag (bootstrap), bright-minus-faint Delta ln W = +0.0040 +- +0.0112, scramble SD +0.0038 (p99 |b| +0.0100), halves +0.0067/-0.0117, offset max ratio +0.0062 (pass=True), growth slopes G2.5 +0.0005, G5 +0.0018, Delta G5 bright-faint -0.0034; per-detector slopes 1:-0.0101;9:-0.0136;18:0.0017; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1020 307s F129** (exptime 306.76 s, n=292 kept stars, bins 2;3;4): stacked b(ln W) = -0.0009 +- +0.0054 per mag (bootstrap), bright-minus-faint Delta ln W = +0.0026 +- +0.0120, scramble SD +0.0032 (p99 |b| +0.0109), halves +0.0050/-0.0035, offset max ratio +0.0033 (pass=True), growth slopes G2.5 +0.0001, G5 +0.0002, Delta G5 bright-faint -0.0009; per-detector slopes 1:-0.0016;9:-0.0030;18:0.0019; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1020 307s F158** (exptime 306.76 s, n=309 kept stars, bins 2;3;4): stacked b(ln W) = +0.0049 +- +0.0051 per mag (bootstrap), bright-minus-faint Delta ln W = -0.0093 +- +0.0112, scramble SD +0.0029 (p99 |b| +0.0102), halves +0.0034/+0.0023, offset max ratio +0.0012 (pass=True), growth slopes G2.5 -0.0008, G5 -0.0005, Delta G5 bright-faint +0.0007; per-detector slopes 1:0.0134;9:0.0043;18:0.0072; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1020 307s F184** (exptime 306.76 s, n=381 kept stars, bins 1;2;3;4): stacked b(ln W) = +0.0067 +- +0.0030 per mag (bootstrap), bright-minus-faint Delta ln W = -0.0184 +- +0.0096, scramble SD +0.0022 (p99 |b| +0.0077), halves +0.0096/+0.0013, offset max ratio +0.0024 (pass=True), growth slopes G2.5 -0.0057, G5 -0.0012, Delta G5 bright-faint +0.0030; per-detector slopes 1:0.0031;9:0.0005;18:0.0111; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1020 307s F213** (exptime 306.76 s, n=385 kept stars, bins 1;2;3;4): stacked b(ln W) = +0.0010 +- +0.0029 per mag (bootstrap), bright-minus-faint Delta ln W = -0.0005 +- +0.0097, scramble SD +0.0015 (p99 |b| +0.0058), halves -0.0011/+0.0032, offset max ratio +0.0007 (pass=True), growth slopes G2.5 -0.0000, G5 -0.0008, Delta G5 bright-faint +0.0015; per-detector slopes 1:-0.0071;9:-0.0073;18:0.0077; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1083 294s F062** (exptime 294.11 s, n=193 kept stars, bins 2;3;4): stacked b(ln W) = -0.0022 +- +0.0041 per mag (bootstrap), bright-minus-faint Delta ln W = +0.0039 +- +0.0083, scramble SD +0.0025 (p99 |b| +0.0055), halves -0.0009/nan, offset max ratio +0.0053 (pass=True), growth slopes G2.5 -0.0003, G5 -0.0002, Delta G5 bright-faint +0.0006; per-detector slopes 1:0.0033;9:-0.0026;18:-0.0039; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1083 294s F106** (exptime 294.11 s, n=324 kept stars, bins 2;3;4): stacked b(ln W) = -0.0052 +- +0.0022 per mag (bootstrap), bright-minus-faint Delta ln W = +0.0121 +- +0.0047, scramble SD +0.0014 (p99 |b| +0.0042), halves -0.0051/-0.0061, offset max ratio +0.0095 (pass=True), growth slopes G2.5 +0.0024, G5 +0.0021, Delta G5 bright-faint -0.0047; per-detector slopes 1:-0.0011;9:-0.0014;18:-0.0128; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1083 294s F146** (exptime 294.11 s, n=216 kept stars, bins 3;4): stacked b(ln W) = nan +- nan per mag (bootstrap), bright-minus-faint Delta ln W = +0.0017 +- +0.0042, scramble SD nan (p99 |b| nan), halves nan/nan, offset max ratio +0.0006 (pass=True), growth slopes G2.5 nan, G5 nan, Delta G5 bright-faint -0.0003; per-detector slopes 1:nan;9:nan;18:nan; frozen stacked-BF status: NOT_MEASURED.
- **1083 294s F158** (exptime 294.11 s, n=324 kept stars, bins 2;3;4): stacked b(ln W) = -0.0049 +- +0.0021 per mag (bootstrap), bright-minus-faint Delta ln W = +0.0117 +- +0.0047, scramble SD +0.0013 (p99 |b| +0.0031), halves -0.0042/-0.0070, offset max ratio +0.0014 (pass=True), growth slopes G2.5 +0.0018, G5 +0.0009, Delta G5 bright-faint -0.0022; per-detector slopes 1:0.0029;9:-0.0083;18:-0.0013; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1083 294s F213** (exptime 294.11 s, n=427 kept stars, bins 1;2;3;4): stacked b(ln W) = +0.0034 +- +0.0025 per mag (bootstrap), bright-minus-faint Delta ln W = -0.0113 +- +0.0080, scramble SD +0.0012 (p99 |b| +0.0033), halves +0.0014/+0.0062, offset max ratio +0.0017 (pass=True), growth slopes G2.5 -0.0022, G5 -0.0021, Delta G5 bright-faint +0.0076; per-detector slopes 1:0.0028;9:0.0032;18:0.0002; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.

## Controls and planted recovery

Planted (C6): noiseless Gaussian stamps with planted ln-width slope
-0.025 per mag are recovered at -0.0241 per mag through the identical
estimator, and the constant-width null plant recovers
+0.0000 per mag (frozen pass band -0.025 +- 0.0075 and
|null| < 0.0075; mechanics check on noiseless stamps, stated as such).
Label scrambles (C1), exposure split halves (C2), faint-bin contrasts (C3),
offset stacks (C4), rotation quadrant RMS (C5) and saturation accounting
(C7) are tabled per group in the bundle (controls.csv, star_counts.csv).
A physical brighter-fatter attribution is made only where every element
of the frozen stacked gate passes; the status line above names the
outcome per group.

## Inferred

The stacked width and growth trends are reported group by group above,
per exposure-time class. Where the full frozen gate passes, the in-image
stacked profile broadens toward bright bins under controls that collapse
under label scramble, survive exposure split halves, and are not
reproduced by offset stacks, which is the stacked pixel-level
brighter-fatter signature this estimator was built to test. Where it does
not pass, no physical attribution is made from that group, whatever the
catalogue slope quoted above. The catalogue result and this stacked
result answer different questions: the first asks whether Level-4 size
columns vary with flux (they do, strongly, per class), the second
whether median Level-2 pixel profiles broaden with flux at larger N
under a saturation-aware frozen rule, per exposure-time class. No single
ecliptic stacked slope is quoted, because classes are never pooled.

## Confidence and limits

Confidence rests on the scramble null, bootstrap errors on the stacked
amplitudes, exposure split halves, the offset gate and planted recovery,
all frozen before the pixel profiles were computed. Limits:
rounded-centre stamps (subpixel offsets average across bins, not
modelled); masked-mean imputation inside r<=14 pix; slim catalogues
truncate at AB 17.0 so the bright/saturated regime is not extrapolated
to; detectors 1/9/18 and the first-3-exposure plan only; per-detector
slopes descriptive; no latent-image test (no source claimed); no
external queries. Per-star profile rows are rebuilt by run_all.sh on
kurn and are not staged bulk.
