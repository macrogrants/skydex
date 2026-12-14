---
id: roman-commissioning-brighter-fatter-stacked-pixel-profiles-kepler-tile-1087-measurement
name: "Brighter-fatter stacked pixel-profile measurement in Kepler tile 1087 F146"
batch_count: 3
short_description: "Flux-binned stacked L2 radial profiles and widths for Kepler tile 1087 F146 (stacked pixel test)"
claim: "Measurement, not a candidate list. Flux-binned STACKED pixel profiles from Level-2 cal images in the Kepler-tile commissioning field 1087 F146: 990 kept stars in 1 program-filter group (first 12 sorted stride-subset exposures, detectors 1/9/18, 36 detector-exposures by HTTP range reads; 1030 catalogue candidates tested, 1 excluded as core-saturated). Median normalised radial profiles per flux bin (AB 17-18, 18-19, 19-20, 20-21.5) give a stacked width W (second moment within 10 pix) and growth curves G(r). The pooled stacked slope b(ln W) vs magnitude is -0.0035 per mag (1 of 1 groups measured), and 0 of 1 groups pass the full frozen stacked-BF gate (200x within-cell label scramble, bright-minus-faint amplitude and bootstrap, exposure split halves, offset-stack gate, planted recovery). A physical brighter-fatter attribution is made only if every gate element passes; otherwise the group is reported as a measured or not-measured stacked trend with the failed gate element named. This estimator is distinct from muse_kepbf PR1479 (catalogue ln-fwhm slope -0.12877 per mag quoted not refit; its frozen per-star pixel subset P1 was NOT_MEASURED with 0 of 665 stars kept under its any-DQ central-5x5 rule) and does not relabel that result. No source is claimed."
claim_type: measurement
status: candidate
kind: brighter-fatter-stacked-pixel-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutouts:
  - src: findings/assets/roman-commissioning-brighter-fatter-stacked-pixel-profiles-kepler-tile-1087-measurement/fig_profiles.png
    label: "Stacked normalised radial profiles for Kepler tile 1087 F146 per flux bin, pooled (left) and per detector descriptive (right); median surface brightness divided by star total within 14 pix vs radius; faintest bin B4 AB 20-21.5"
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-brighter-fatter-stacked-pixel-profiles-kepler-tile-1087-measurement/fig_widths.png
  figure_caption: "Left: pooled stacked ln width vs bin median magnitude for 1087 F146. Right: pooled stacked slope with bootstrap SE, exposure split halves, per-detector descriptive slopes, and the 200x label-scramble p99 band (shaded)"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI Kepler tile program 1087, F146 only
- Stacked-estimator follow-up to roman-commissioning-brighter-fatter-kepler-tile-1087-measurement (muse_kepbf PR1479), whose catalogue slope is quoted not refit here and whose frozen pixel subset P1 (NOT_MEASURED, 0 kept) is neither relabelled nor superseded
- Kepler tile stacked analogue of roman-commissioning-brighter-fatter-stacked-pixel-profiles-deep-fields-measurement (deep fields 1049/1062/1084, disjoint programs)
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1087 (Kepler tile, F146), public products via STScI MAST (Level-2 cal images by HTTP range reads; on-disk slim Level-4 catalogues read-only for star selection)"
reproduce:
  command: "sh findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-kepler-tile-1087-measurement/run_all.sh"
  files:
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-kepler-tile-1087-measurement/run_all.sh
    label: "Gated pipeline in order (load gate, audit, planted, stacked measurement, analysis, figures, entry)"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-kepler-tile-1087-measurement/gated_run.py
    label: "Load-gated launcher (wait while 1-min load >= 40, never start at >= 48, one worker)"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-kepler-tile-1087-measurement/calio.py
    label: "HTTP range reads of L2 cal arrays from the public bucket"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-kepler-tile-1087-measurement/stacklib.py
    label: "Radial binning, quadrant profiles and stacked width/growth estimator"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-kepler-tile-1087-measurement/01_audit.py
    label: "Slim inventory and catalogue bin counts only (before freezing)"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-kepler-tile-1087-measurement/02_planted.py
    label: "Planted Gaussian profile recovery and null plant through the identical estimator"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-kepler-tile-1087-measurement/03_measure.py
    label: "Frozen stacked measurement: candidates, saturation masking/exclusion rules, per-star and offset profiles"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-kepler-tile-1087-measurement/04_analysis.py
    label: "Stacks, widths, growth curves, bootstrap, label scramble, split halves, offset and rotation controls, frozen gate"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-kepler-tile-1087-measurement/05_figures.py
    label: "Stacked profile, width-slope and growth-curve figures"
  - path: findings/code/roman-commissioning-brighter-fatter-stacked-pixel-profiles-kepler-tile-1087-measurement/06_summary.py
    label: "Summary numbers, tables bundle and this entry, read from the measured tables"
  - path: findings/assets/roman-commissioning-brighter-fatter-stacked-pixel-profiles-kepler-tile-1087-measurement/fig_profiles.png
    label: "Stacked normalised radial profiles pooled and per detector"
  - path: findings/assets/roman-commissioning-brighter-fatter-stacked-pixel-profiles-kepler-tile-1087-measurement/fig_widths.png
    label: "Stacked width vs flux bin and slope forest with controls"
  - path: findings/assets/roman-commissioning-brighter-fatter-stacked-pixel-profiles-kepler-tile-1087-measurement/fig_growth.png
    label: "Growth curves G(r) per flux bin, pooled"
  - path: findings/assets/roman-commissioning-brighter-fatter-stacked-pixel-profiles-kepler-tile-1087-measurement/tables_bundle.txt
    label: "Widths, controls, star counts, planted recovery, growth curves, audit counts, frozen rules, and the quoted kepbf PR1479 background"
  data_inputs: "On-disk slim Level-4 catalogue read-only (muse_kepbf-built 1087 stride slim, work/muse_kepbf/cat_slim1087) for star selection; Level-2 cal pixels read from the public bucket by HTTP range requests (nothing retained). Frozen rules dated 2026-12-14 in the bundle."
summary_rows:
- label: "Sample"
  value: "990 kept stars; 1 group (1087 F146); 3 detector cells with slopes"
  dim: "AB 17-21.5 in 4 flux bins, S/N>50, neighbour >2 arcsec; 1030 candidates tested, 1 core-saturated excluded"
- label: "Stacked width slope"
  value: "-0.0035 per mag (1 of 1 groups measured)"
  dim: "Median stacked profiles, W = second moment within 10 pix; bootstrap SEs in the bundle"
- label: "Frozen stacked-BF gate"
  value: "0 of 1 groups pass every element"
  dim: "Scramble null, amplitude+bootstrap, split halves, offset gate, planted recovery"
- label: "Relation to kepbf PR1479"
  value: "Catalogue slope -0.12877 per mag quoted not refit; P1 pixel subset NOT_MEASURED (0 of 665 kept) there, not relabelled here"
  dim: "Distinct stacked estimator over 36 detector-exposures vs the P1 per-star subset"
---

# Brighter-fatter stacked pixel profiles in Kepler tile 1087 F146

Measurement only. No candidate is claimed. muse_kepbf PR1479
(roman-commissioning-brighter-fatter-kepler-tile-1087-measurement) found a
strong flux dependence in the Level-4 catalogue size columns on 1087 F146
(pooled ln-fwhm slope -0.12877 per mag, quoted here and not refit), but its
frozen per-star pixel subset P1 did not measure it in the images: under an
any-DQ central-5x5 rule it kept 0 of 665 stars (JUMP_DET in the central 5x5
of 210/210 det-1 P1 stars) and was NOT_MEASURED. This entry is the distinct
stacked estimator specified in the brief: larger-N flux-binned stacked
radial profiles from Level-2 pixels (first 12 sorted stride-subset exposures,
detectors 1/9/18), with bad pixels (DO_NOT_USE/SATURATED) masked rather than
discarding every star carrying any DQ flag, a core-saturated (r<=2.5 pix)
star exclusion, growth curves, a 200x within-cell label scramble, offset
stacks, rotation diagnostics and a planted-profile recovery. Rules were
frozen on 2026-12-14 before any pixel profile was computed (bundle).
Stacking does not relabel P1: both results are reported in their own terms.
The deep-fields stacked analogue (1049/1062/1084) is a disjoint program set
and is method lineage only.

## Measured

- **1087 F146** (n=990 kept stars, bins 1;2;3;4): stacked b(ln W) = -0.0035 +- +0.0023 per mag (bootstrap), bright-minus-faint Delta ln W = +0.0110 +- +0.0077, scramble SD +0.0012 (p99 |b| +0.0038, n_scramble 200), halves -0.0037/+0.0000, offset max ratio +0.0011 (pass=True), growth slopes G2.5 -0.0001, G5 +0.0026, Delta G5 bright-faint -0.0083; per-detector slopes 1:-0.0153;9:-0.0031;18:-0.0005; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.

## Controls and planted recovery

Planted (C6): noiseless Gaussian stamps with planted ln-width slope
-0.025 per mag are recovered at -0.0241 per mag through the identical
estimator, and the constant-width null plant recovers
+0.0000 per mag (frozen pass band -0.025 +- 0.0075 and
|null| < 0.0075; mechanics check on noiseless stamps, stated as such).
Label scrambles (C1), exposure split halves (C2), faint-bin contrasts (C3),
offset stacks (C4), rotation quadrant RMS (C5) and saturation accounting
(C7) are tabled in the bundle (controls.csv, star_counts.csv).
A physical brighter-fatter attribution is made only where every element of
the frozen stacked gate passes; the status line above names the outcome.

## Inferred

The stacked width/growth trend is reported above. Where the full frozen
gate passes, the in-image stacked profile broadens toward bright bins under
controls that collapse under label scramble, survive exposure split halves,
and are not reproduced by offset stacks, which is the stacked pixel-level
brighter-fatter signature this estimator was built to test. Where it does
not pass, no physical attribution is made from this measurement, whatever
the catalogue slope in PR1479. The catalogue result (quoted not refit) and
this stacked result answer different questions: the first asks whether
Level-4 size columns vary with flux (they do, strongly), the second whether
median Level-2 pixel profiles broaden with flux at larger N under a
saturation-aware frozen rule.

## Confidence and limits

Confidence rests on the scramble null, bootstrap errors on the stacked
amplitudes, exposure split halves, the offset gate and planted recovery,
all frozen before the pixel profiles were computed. Limits: rounded-centre
stamps (subpixel offsets average across bins, not modelled); masked-mean
imputation inside r<=14 pix; slim catalogues truncate at AB 17.0 so the
bright/saturated regime is not extrapolated to; detectors 1/9/18 and the
first-12 stride-subset exposures only (not the full tile); known
defocus-like subset exposures contribute near-zero primary candidates by
the frozen is_extended cut and are counted, not special-cased;
per-detector slopes descriptive; no latent-image test (no source claimed);
no external queries. Per-star profile rows are rebuilt by run_all.sh on
kurn and are not staged bulk.
