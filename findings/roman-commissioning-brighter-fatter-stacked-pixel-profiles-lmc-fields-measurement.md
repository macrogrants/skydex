---
id: roman-commissioning-brighter-fatter-stacked-pixel-profiles-lmc-fields-measurement
name: "Brighter-fatter stacked pixel-profile measurement in LMC fields 1018 and 1006"
batch_count: 30
short_description: "Flux-binned stacked L2 radial profiles and widths in LMC fields 1018 and 1006 (stacked pixel test)"
claim: "Measurement, not a candidate list. Flux-binned STACKED pixel profiles from Level-2 cal images in the LMC commissioning fields 1018 (F146 epochs E1 and E2) and 1006 (F062 to F213): 5501 kept stars in 10 program-filter/epoch groups (the frozen 40-exposure muse_lmcbf subsets, detectors 1/9/18, 120 detector-exposures by HTTP range reads; 8245 catalogue candidates tested, 1286 excluded as core-saturated). Median normalised radial profiles per flux bin (AB 17-18, 18-19, 19-20, 20-21.5) give a stacked width W (second moment within 10 pix) and growth curves G(r). Pooled stacked slopes b(ln W) vs magnitude are -0.017 to +0.107 per mag (10 of 10 groups measured), and 0 of 10 groups pass the full frozen stacked-BF gate (200x within-cell label scramble, bright-minus-faint amplitude and bootstrap, exposure split halves, offset-stack gate, planted recovery). A physical brighter-fatter attribution is made only for gate-passing groups; every other group is reported as a measured or not-measured stacked trend with the failed gate element named. This estimator is distinct from the LMC catalogue measurement (pooled ln-fwhm slopes -0.096 to -0.080 per mag in 10/10 groups, quoted not refit; its frozen per-star pixel subset P1 kept 0/1/0 stars and did not pass there) and does not relabel that result. No source is claimed."
claim_type: measurement
status: candidate
kind: brighter-fatter-stacked-pixel-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutouts:
  - src: findings/assets/roman-commissioning-brighter-fatter-stacked-pixel-profiles-lmc-fields-measurement/fig_profiles.png
    label: "Stacked normalised radial profiles per program-filter/epoch and flux bin (median surface brightness divided by star total within 14 pix) vs radius; the faintest bin is B4 (AB 20-21.5)"
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-brighter-fatter-stacked-pixel-profiles-lmc-fields-measurement/fig_widths.png
  figure_caption: "Left: stacked ln width vs bin median magnitude per program-filter/epoch. Right: pooled stacked slopes b(ln W) per mag with bootstrap SE, exposure split halves (triangles), and the 200x label-scramble p99 band (red ticks)"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI LMC commissioning programs 1018 (F146 time series, epochs E1 and E2) and 1006 (8 imaging filters, segments 1 and 2 pooled)
- Stacked-estimator counterpart for the LMC fields to the catalogue measurement roman-commissioning-brighter-fatter-lmc-fields-measurement, whose catalogue slopes are quoted not refit here and whose frozen pixel subset P1 is neither relabelled nor superseded
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1018 and 1006, public products via STScI MAST (Level-2 cal images by HTTP range reads; on-disk muse_lmcbf slim Level-4 catalogues read-only for star selection)"
reproduce:
  command: "sh findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-lmc-fields-measurement/run_all.sh"
  files:
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-lmc-fields-measurement/run_all.sh
    label: "Gated pipeline in order (load gate, audit, planted, stacked measurement, analysis, figures, entry)"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-lmc-fields-measurement/gated_run.py
    label: "Load-gated launcher (wait while 1-min load >= 40, never start at >= 48, one worker)"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-lmc-fields-measurement/calio.py
    label: "HTTP range reads of L2 cal arrays from the public bucket"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-lmc-fields-measurement/stacklib.py
    label: "Radial binning, quadrant profiles and stacked width/growth estimator"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-lmc-fields-measurement/01_audit.py
    label: "Slim inventory and catalogue bin counts only (before freezing the pixel measurement)"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-lmc-fields-measurement/02_planted.py
    label: "Planted Gaussian profile recovery and null plant through the identical estimator"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-lmc-fields-measurement/03_measure.py
    label: "Frozen stacked measurement: candidates, saturation masking/exclusion rules, per-star and offset profiles"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-lmc-fields-measurement/04_analysis.py
    label: "Stacks, widths, growth curves, bootstrap, label scramble, split halves, segment diagnostic, offset and rotation controls, frozen gate"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-lmc-fields-measurement/05_figures.py
    label: "Stacked profile, width-slope and growth-curve figures"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-lmc-fields-measurement/06_summary.py
    label: "Summary numbers, tables bundle and this entry, read from the measured tables"
  - path: findings/assets/roman-commissioning-brighter-fatter-stacked-pixel-profiles-lmc-fields-measurement/fig_profiles.png
    label: "Stacked normalised radial profiles per group and flux bin"
  - path: findings/assets/roman-commissioning-brighter-fatter-stacked-pixel-profiles-lmc-fields-measurement/fig_widths.png
    label: "Stacked width slopes with bootstrap, split-half and scramble controls"
  - path: findings/assets/roman-commissioning-brighter-fatter-stacked-pixel-profiles-lmc-fields-measurement/fig_growth.png
    label: "Growth curves G(r) per group and flux bin"
  - path: findings/assets/roman-commissioning-brighter-fatter-stacked-pixel-profiles-lmc-fields-measurement/tables_bundle.txt
    label: "Widths, controls, star counts, planted recovery, growth curves, frozen rules, and the quoted muse_lmcbf background"
  data_inputs: "On-disk slim Level-4 catalogues read-only (work/muse_lmcbf/cat_slim, frozen 40-exposure subsets in work/muse_lmcbf/exposures_subset.csv) for star selection; Level-2 cal pixels read from the public bucket by HTTP range requests (nothing retained). Frozen rules dated 2026-12-14 in the bundle."
summary_rows:
- label: "Sample"
  value: "5501 kept stars; 10 program-filter/epoch groups; 30 detector cells with slopes"
  dim: "AB 17-21.5 in 4 flux bins, S/N>50, neighbour >1 arcsec (Amendment A2); 8245 candidates tested, 1286 core-saturated excluded"
- label: "Stacked width slopes"
  value: "-0.017 to +0.107 per mag (10 of 10 groups measured)"
  dim: "Median stacked profiles, W = second moment within 10 pix; bootstrap SEs in the bundle"
- label: "Frozen stacked-BF gate"
  value: "0 of 10 groups pass every element"
  dim: "Scramble null, amplitude+bootstrap, split halves, offset gate, planted recovery"
- label: "Relation to the LMC catalogue entry"
  value: "Catalogue slopes -0.096 to -0.080 per mag quoted not refit; P1 pixel subset kept 0/1/0 stars there, not relabelled here"
  dim: "Distinct stacked estimator over the frozen 40-exposure subsets vs the P1 per-star subset"
---

# Brighter-fatter stacked pixel profiles in LMC fields 1018 and 1006

Measurement only. No candidate is claimed. The LMC catalogue measurement
(roman-commissioning-brighter-fatter-lmc-fields-measurement) found a strong
flux dependence in the Level-4 catalogue size columns (pooled ln-fwhm slopes
-0.096 to -0.080 per mag, 10/10 groups, quoted here and not refit), but its
frozen per-star pixel subset P1 did not confirm it in the images: under an
any-DQ central-5x5 rule it kept 0 stars (1018 E1), 1 star (1018 E2) and
0 stars (1006 F158 seg1), so no pixel agreement test was possible there.
This entry is the distinct stacked estimator already applied to the deep
fields (identical rules, disjoint fields): larger-N flux-binned stacked
radial profiles from Level-2 pixels over the frozen 40-exposure lmcbf
subsets (1018 F146 epochs E1/E2; 1006 eight filters pooled over segments),
detectors 1/9/18, with bad pixels (DO_NOT_USE/SATURATED) masked rather than
discarding every star carrying any DQ flag, a core-saturated (r<=2.5 pix)
star exclusion, growth curves, a 200x within-cell label scramble, exposure
split halves, a segment diagnostic, offset stacks, rotation diagnostics
and a planted-profile recovery. Rules were frozen on 2026-12-14 before any
LMC pixel profile was computed (bundle). Stacking does not relabel P1:
both results are reported in their own terms.

## Measured

- **1006 F062** (n=576 kept stars, bins 1;2;3;4): stacked b(ln W) = +0.0147 +- +0.0210 per mag (bootstrap), bright-minus-faint Delta ln W = -0.0415 +- +0.0693, scramble SD +0.0046 (p99 |b| +0.0121), halves -0.0000/+0.0401, segment slopes +0.0163/+0.0066, offset max ratio +0.3311 (pass=False), growth slopes G2.5 -0.0835, G5 -0.0953, Delta G5 bright-faint +0.3137; per-detector slopes 1:0.0541;9:-0.0309;18:0.0280; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1006 F087** (n=576 kept stars, bins 1;2;3;4): stacked b(ln W) = +0.0245 +- +0.0254 per mag (bootstrap), bright-minus-faint Delta ln W = -0.0723 +- +0.0922, scramble SD +0.0058 (p99 |b| +0.0135), halves +0.0072/+0.0549, segment slopes +0.0102/+0.0311, offset max ratio +0.9046 (pass=False), growth slopes G2.5 -0.0787, G5 -0.0905, Delta G5 bright-faint +0.3093; per-detector slopes 1:0.0558;9:-0.0094;18:0.0266; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1006 F106** (n=576 kept stars, bins 1;2;3;4): stacked b(ln W) = +0.0388 +- +0.0189 per mag (bootstrap), bright-minus-faint Delta ln W = -0.1363 +- +0.0691, scramble SD +0.0051 (p99 |b| +0.0127), halves +0.0263/+0.0496, segment slopes +0.0304/+0.0416, offset max ratio +0.7589 (pass=False), growth slopes G2.5 -0.0747, G5 -0.0868, Delta G5 bright-faint +0.3037; per-detector slopes 1:0.0596;9:0.0026;18:0.0452; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1006 F129** (n=576 kept stars, bins 1;2;3;4): stacked b(ln W) = +0.0562 +- +0.0098 per mag (bootstrap), bright-minus-faint Delta ln W = -0.1953 +- +0.0356, scramble SD +0.0057 (p99 |b| +0.0156), halves +0.0488/+0.0653, segment slopes +0.0517/+0.0561, offset max ratio +0.6307 (pass=False), growth slopes G2.5 -0.0762, G5 -0.0876, Delta G5 bright-faint +0.3046; per-detector slopes 1:0.0631;9:0.0566;18:0.0473; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1006 F146** (n=518 kept stars, bins 1;2;3;4): stacked b(ln W) = +0.0895 +- +0.0144 per mag (bootstrap), bright-minus-faint Delta ln W = -0.2822 +- +0.0460, scramble SD +0.0081 (p99 |b| +0.0181), halves +0.0779/+0.0955, segment slopes +0.0840/+0.0952, offset max ratio +0.4664 (pass=False), growth slopes G2.5 -0.0858, G5 -0.0998, Delta G5 bright-faint +0.3076; per-detector slopes 1:0.1193;9:0.0864;18:0.0594; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1006 F158** (n=576 kept stars, bins 1;2;3;4): stacked b(ln W) = +0.0562 +- +0.0162 per mag (bootstrap), bright-minus-faint Delta ln W = -0.2044 +- +0.0577, scramble SD +0.0052 (p99 |b| +0.0132), halves +0.0434/+0.0677, segment slopes +0.0293/+0.0710, offset max ratio +0.3930 (pass=False), growth slopes G2.5 -0.0670, G5 -0.0798, Delta G5 bright-faint +0.2802; per-detector slopes 1:0.0966;9:0.0146;18:0.0442; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1006 F184** (n=576 kept stars, bins 1;2;3;4): stacked b(ln W) = -0.0013 +- +0.0141 per mag (bootstrap), bright-minus-faint Delta ln W = +0.0043 +- +0.0482, scramble SD +0.0041 (p99 |b| +0.0103), halves -0.0180/+0.0080, segment slopes -0.0152/+0.0151, offset max ratio +0.0920 (pass=False), growth slopes G2.5 -0.0450, G5 -0.0599, Delta G5 bright-faint +0.1986; per-detector slopes 1:0.0324;9:-0.0165;18:-0.0048; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1006 F213** (n=576 kept stars, bins 1;2;3;4): stacked b(ln W) = -0.0174 +- +0.0147 per mag (bootstrap), bright-minus-faint Delta ln W = +0.0444 +- +0.0480, scramble SD +0.0049 (p99 |b| +0.0124), halves -0.0006/-0.0322, segment slopes -0.0332/+0.0025, offset max ratio +0.0670 (pass=False), growth slopes G2.5 -0.0208, G5 -0.0307, Delta G5 bright-faint +0.0963; per-detector slopes 1:-0.0324;9:0.0101;18:-0.0094; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1018 F146E1** (n=471 kept stars, bins 1;2;3;4): stacked b(ln W) = +0.0957 +- +0.0112 per mag (bootstrap), bright-minus-faint Delta ln W = -0.3021 +- +0.0368, scramble SD +0.0135 (p99 |b| +0.0374), halves +0.1006/+0.0994, segment slopes nan/nan, offset max ratio +0.5641 (pass=False), growth slopes G2.5 -0.0853, G5 -0.1009, Delta G5 bright-faint +0.3151; per-detector slopes 1:0.1253;9:0.0548;18:0.0989; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **1018 F146E2** (n=480 kept stars, bins 1;2;3;4): stacked b(ln W) = +0.1073 +- +0.0149 per mag (bootstrap), bright-minus-faint Delta ln W = -0.3123 +- +0.0454, scramble SD +0.0118 (p99 |b| +0.0299), halves +0.0950/+0.1168, segment slopes nan/nan, offset max ratio +0.8072 (pass=False), growth slopes G2.5 -0.1005, G5 -0.1164, Delta G5 bright-faint +0.3453; per-detector slopes 1:0.1527;9:0.0926;18:0.0515; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.

## Controls and planted recovery

Planted (C6): noiseless Gaussian stamps with planted ln-width slope
-0.025 per mag are recovered at -0.0241 per mag through the identical
estimator, and the constant-width null plant recovers
+0.0000 per mag (frozen pass band -0.025 +- 0.0075 and
|null| < 0.0075; mechanics check on noiseless stamps, stated as such).
Label scrambles (C1), exposure split halves (C2), faint-bin contrasts (C3),
offset stacks (C4), rotation quadrant RMS (C5), saturation accounting (C7)
and segment consistency (C8) are tabled per group in the bundle
(controls.csv, star_counts.csv). A physical brighter-fatter attribution
is made only where every element of the frozen stacked gate passes; the
status line above names the outcome per group.

## Inferred

The stacked width/growth trends are reported group by group above. Where
the full frozen gate passes, the in-image stacked profile broadens toward
bright bins under controls that collapse under label scramble, survive
exposure split halves, and are not reproduced by offset stacks, which is
the stacked pixel-level brighter-fatter signature this estimator was
built to test. Where it does not pass, no physical attribution is made
from that group, whatever the catalogue slope in the LMC catalogue entry.
The catalogue result (quoted not refit) and this stacked result answer
different questions: the first asks whether Level-4 size columns vary with
flux (they do, strongly), the second whether median Level-2 pixel profiles
broaden with flux at larger N under a saturation-aware frozen rule in
these crowded fields.

## Confidence and limits

Confidence rests on the scramble null, bootstrap errors on the stacked
amplitudes, exposure split halves, the offset gate and planted recovery,
all frozen before the pixel profiles were computed. Limits: rounded-centre
stamps (subpixel offsets average across bins, not modelled); masked-mean
imputation inside r<=14 pix; neighbour masking uses slim rows only
(AB<=21.5) so fainter neighbours are unmasked; crowded-field background
annuli; slim catalogues truncate at AB 17.0 so the bright/saturated regime
is not extrapolated to; detectors 1/9/18 and the frozen 40-exposure subsets
only (not a full census); 1006 segments pooled in headline groups with the
C8 segment diagnostic tabled; per-detector slopes descriptive; no
latent-image test (no source claimed); no external queries. Per-star
profile rows are rebuilt by run_all.sh on kurn and are not staged bulk.
