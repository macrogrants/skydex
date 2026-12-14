---
id: roman-bulge-1054-brighter-fatter-stacked-pixel-profiles-measurement
name: "Brighter-fatter stacked pixel-profile measurement in the crowded Roman bulge (program 1054)"
batch_count: 10
short_description: "Stacked L2 pixel profiles vs flux in crowded bulge 1054 with mandatory nn>2 arcsec isolation"
claim: "Measurement, not a candidate list. Flux-binned STACKED pixel profiles from Level-2 cal images in Roman bulge program 1054: 3034 kept stars (mandatory crowded-field isolation neighbour beyond 2 arcsec, S/N>50, AB 17-21.5; 5360 candidates tested of 123986 catalogue candidates, 2176 excluded as core-saturated) in 7 gated groups (F146 subfields sf0-sf5 plus pooled ALL_F146, which overlaps them) and 7 descriptive single-exposure other-filter groups, detectors 1/9/18 over the frozen muse_bulgebf exposure subset (93 detector-exposures by HTTP range reads). Median normalised radial profiles per flux bin (AB 17-18, 18-19, 19-20, 20-21.5) give a stacked width W (second moment within 10 pix) and growth curves G(r). Pooled stacked slopes b(ln W) vs magnitude: +0.036 per mag in sf0, the only subfield with a reported slope; sf1_F146, sf2_F146, sf3_F146, sf4_F146, sf5_F146 NOT_MEASURED under the frozen >=3 measured bins and >=1.5 mag bin-median span rule (3 measured bins, B1-B3; B4 unmeasured there); pooled ALL_F146 -0.0979 per mag (2 of 7 gate groups measured), and 0 of 7 gate groups pass the full frozen stacked-BF gate (200x within-(subfield,detector,exposure) label scramble, bright-minus-faint amplitude and bootstrap, exposure split halves, offset-stack gate, planted recovery). A physical brighter-fatter attribution is made only for gate-passing groups; every other group is reported as a measured or not-measured stacked trend with the failed gate element named. This pixel stacking is distinct from the 1054 catalogue measurement roman-bulge-1054-brighter-fatter-measurement (pooled catalogue b(ln fwhm) -0.154 to -0.125 per mag in sf0-sf5 and -0.141 pooled, quoted not refit; its frozen per-star pixel subset P1 retained zero stars under its any-DQ central-5x5 rule and is NOT_MEASURED there, not relabelled here) and from the deep-field stacked measurement in 1049/1062/1084 (disjoint programs). No source is claimed."
claim_type: measurement
status: candidate
kind: brighter-fatter-stacked-pixel-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutouts:
  - src: findings/assets/roman-bulge-1054-brighter-fatter-stacked-pixel-profiles-measurement/fig_profiles.png
    label: "Stacked normalised radial profiles per 1054 group and flux bin, median surface brightness divided by star total within 14 pix, vs radius (pix); faintest bin is B4 AB 20-21.5 where measured"
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-bulge-1054-brighter-fatter-stacked-pixel-profiles-measurement/fig_widths.png
  figure_caption: "Left: stacked ln width vs bin median magnitude per 1054 group. Right: pooled stacked slopes b(ln W) per mag with bootstrap SE, exposure split halves (triangles), 200x label-scramble p99 band (red ticks), and the quoted muse_bulgebf catalogue ALL_F146 slope -0.141 per mag (dashed, not refit)"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI bulge program 1054 stacked pixel estimator, subfields sf0-sf5 F146 gated plus pooled ALL_F146, mandatory neighbour beyond 2 arcsec isolation
- Pixel counterpart (distinct estimator) to the 1054 catalogue measurement roman-bulge-1054-brighter-fatter-measurement, whose catalogue slopes are quoted not refit and whose frozen pixel subset P1 (0 stars retained, NOT_MEASURED) is neither relabelled nor superseded
- Disjoint programs from the deep-field stacked measurement roman-commissioning-brighter-fatter-stacked-pixel-profiles-deep-fields-measurement (1049, 1062, 1084)
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument bulge program 1054, public products via STScI MAST; on-disk muse_bulgebf slim Level-4 catalogues read-only for star selection, Level-2 cal pixels by HTTP range reads"
reproduce:
  command: "sh findings/code/roman-bulge-1054-brighter-fatter-stacked-pixel-profiles-measurement/run_all.sh"
  files:
  - path: findings/code/roman-bulge-1054-brighter-fatter-stacked-pixel-profiles-measurement/run_all.sh
    label: "Gated pipeline in order (load gate, audit, planted, stacked measurement, analysis, figures, entry)"
  - path: findings/code/roman-bulge-1054-brighter-fatter-stacked-pixel-profiles-measurement/gated_run.py
    label: "Load-gated launcher (wait while 1-min load >= 40, never start at >= 48, one worker)"
  - path: findings/code/roman-bulge-1054-brighter-fatter-stacked-pixel-profiles-measurement/calio.py
    label: "HTTP range reads of L2 cal arrays from the public bucket (copied helper, see header)"
  - path: findings/code/roman-bulge-1054-brighter-fatter-stacked-pixel-profiles-measurement/stacklib.py
    label: "Radial binning, quadrant profiles and stacked width/growth estimator (copied helper, see header)"
  - path: findings/code/roman-bulge-1054-brighter-fatter-stacked-pixel-profiles-measurement/01_audit.py
    label: "Slim inventory and candidate bin counts only under the frozen cuts (no pixel profile, no shape statistic)"
  - path: findings/code/roman-bulge-1054-brighter-fatter-stacked-pixel-profiles-measurement/02_planted.py
    label: "Planted Gaussian profile recovery and null plant through the identical estimator"
  - path: findings/code/roman-bulge-1054-brighter-fatter-stacked-pixel-profiles-measurement/03_measure.py
    label: "Frozen stacked measurement: mandatory-isolation candidates, saturation masking/exclusion rules, per-star and offset profiles"
  - path: findings/code/roman-bulge-1054-brighter-fatter-stacked-pixel-profiles-measurement/04_analysis.py
    label: "Stacks, widths, growth curves, bootstrap, label scramble, split halves, offset and rotation controls, C8 isolation sensitivity, frozen gate"
  - path: findings/code/roman-bulge-1054-brighter-fatter-stacked-pixel-profiles-measurement/05_figures.py
    label: "Stacked profile, width-slope and growth-curve figures"
  - path: findings/code/roman-bulge-1054-brighter-fatter-stacked-pixel-profiles-measurement/06_summary.py
    label: "Summary numbers, tables bundle and this entry, read from the measured tables"
  - path: findings/assets/roman-bulge-1054-brighter-fatter-stacked-pixel-profiles-measurement/fig_profiles.png
    label: "Stacked normalised radial profiles per group and flux bin"
  - path: findings/assets/roman-bulge-1054-brighter-fatter-stacked-pixel-profiles-measurement/fig_widths.png
    label: "Stacked width slopes with bootstrap, split-half and scramble controls"
  - path: findings/assets/roman-bulge-1054-brighter-fatter-stacked-pixel-profiles-measurement/fig_growth.png
    label: "Growth curves G(r) per group and flux bin"
  - path: findings/assets/roman-bulge-1054-brighter-fatter-stacked-pixel-profiles-measurement/tables_bundle.txt
    label: "Widths, controls, star counts, planted recovery, growth curves, frozen rules, and quoted catalogue background"
  data_inputs: "On-disk muse_bulgebf slim Level-4 catalogues for program 1054 read-only (selection columns only) and its frozen exposure subset list; Level-2 cal pixels read from the public bucket by HTTP range requests (nothing retained). Frozen rules dated 2026-12-14 in the bundle."
summary_rows:
- label: "Sample"
  value: "3034 kept stars; 7 gated groups plus 7 descriptive groups"
  dim: "AB 17-21.5 in 4 flux bins, S/N>50, neighbour beyond 2 arcsec mandatory; 5360 candidates tested, 2176 core-saturated excluded"
- label: "Stacked width slopes F146 subfields"
  value: "+0.036 per mag in sf0, the only subfield with a reported slope; sf1_F146, sf2_F146, sf3_F146, sf4_F146, sf5_F146 NOT_MEASURED under the frozen >=3 measured bins and >=1.5 mag bin-median span rule (3 measured bins, B1-B3; B4 unmeasured there); pooled ALL_F146 -0.0979 per mag (overlapping group)"
  dim: "Median stacked profiles, W second moment within 10 pix; bootstrap SEs in the bundle"
- label: "Frozen stacked-BF gate"
  value: "0 of 7 gate groups pass every element"
  dim: "Scramble null, amplitude and bootstrap, split halves, offset gate, planted recovery"
- label: "Relation to catalogue measurement"
  value: "Catalogue slopes -0.154 to -0.125 per mag in sf0-sf5 quoted not refit here"
  dim: "Frozen pixel subset P1 there retained 0 stars (NOT_MEASURED), not relabelled; C8 nn>3 sensitivity NOT_MEASURED under the frozen measured-bin and span rule on 174 kept nn>3 stars (bins 1;2;3); no C8 slope is quoted"
---

# Brighter-fatter stacked pixel profiles in the crowded bulge (program 1054)

Measurement only. No candidate is claimed. The earlier 1054 catalogue
measurement (roman-bulge-1054-brighter-fatter-measurement) found a strong
flux dependence in the Level-4 catalogue size columns (pooled ln-fwhm
slopes -0.154 to -0.125 per mag across F146 subfields sf0-sf5 and -0.141
pooled, quoted here and not refit), stable under its neighbour-distance
isolation ladder, but its frozen per-star pixel subset P1 retained zero
stars under an any-DQ central-5x5 rule, so pixel agreement there is
NOT_MEASURED. This entry is the distinct stacked estimator of the
deep-field stacked measurement applied to the crowded bulge: flux-binned
stacked radial profiles from Level-2 pixels over the frozen muse_bulgebf
exposure subset (F146 stride-6 core exposures per subfield plus single
sf2-nearest exposures in other filters, detectors 1/9/18), with crowded
isolation mandatory (neighbour beyond 2 arcsec), bad pixels masked rather
than discarding every star carrying any DQ flag, a core-saturated
(r<=2.5 pix) star exclusion, growth curves, a 200x within-cell label
scramble, exposure split halves, offset stacks, rotation diagnostics, an
nn>3 arcsec sensitivity and a planted-profile recovery. Rules were frozen
on 2026-12-14 before any 1054 pixel profile was computed (bundle).
Stacking neither relabels the catalogue measurement nor P1.

## Measured

- **sf0_F146** (gated, n=536 kept stars, bins 1;2;3;4): stacked b(ln W) = +0.0361 +- +0.0257 per mag (bootstrap), bright-minus-faint Delta ln W = -0.0786 +- +0.0777, scramble SD +0.0148 (p99 |b| +0.0450, n_scramble 200), halves +0.0387/+0.0387, offset max ratio +0.1980 (pass=False), growth slopes G2.5 -0.0353, G5 -0.0475, Delta G5 bright-faint +0.1336; per-detector slopes 1:0.2094;9:0.0460;18:-0.1134; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **sf1_F146** (gated, n=378 kept stars, bins 1;2;3): stacked b(ln W) = nan +- nan per mag (bootstrap), bright-minus-faint Delta ln W = -0.1962 +- +0.0442, scramble SD nan (p99 |b| nan, n_scramble 0), halves nan/nan, offset max ratio +1.1252 (pass=False), growth slopes G2.5 nan, G5 nan, Delta G5 bright-faint +0.2006; per-detector slopes 1:nan;9:nan;18:nan; frozen stacked-BF status: NOT_MEASURED.
- **sf2_F146** (gated, n=390 kept stars, bins 1;2;3): stacked b(ln W) = nan +- nan per mag (bootstrap), bright-minus-faint Delta ln W = -0.1955 +- +0.0427, scramble SD nan (p99 |b| nan, n_scramble 0), halves nan/nan, offset max ratio +0.8008 (pass=False), growth slopes G2.5 nan, G5 nan, Delta G5 bright-faint +0.1965; per-detector slopes 1:nan;9:nan;18:nan; frozen stacked-BF status: NOT_MEASURED.
- **sf3_F146** (gated, n=372 kept stars, bins 1;2;3): stacked b(ln W) = nan +- nan per mag (bootstrap), bright-minus-faint Delta ln W = -0.1747 +- +0.0645, scramble SD nan (p99 |b| nan, n_scramble 0), halves nan/nan, offset max ratio +0.7183 (pass=False), growth slopes G2.5 nan, G5 nan, Delta G5 bright-faint +0.1950; per-detector slopes 1:nan;9:nan;18:-0.1791; frozen stacked-BF status: NOT_MEASURED.
- **sf4_F146** (gated, n=384 kept stars, bins 1;2;3): stacked b(ln W) = nan +- nan per mag (bootstrap), bright-minus-faint Delta ln W = -0.2469 +- +0.0585, scramble SD nan (p99 |b| nan, n_scramble 0), halves nan/nan, offset max ratio +1.7002 (pass=False), growth slopes G2.5 nan, G5 nan, Delta G5 bright-faint +0.2193; per-detector slopes 1:nan;9:nan;18:nan; frozen stacked-BF status: NOT_MEASURED.
- **sf5_F146** (gated, n=373 kept stars, bins 1;2;3): stacked b(ln W) = nan +- nan per mag (bootstrap), bright-minus-faint Delta ln W = -0.1992 +- +0.0464, scramble SD nan (p99 |b| nan, n_scramble 0), halves nan/nan, offset max ratio +1.3544 (pass=False), growth slopes G2.5 nan, G5 nan, Delta G5 bright-faint +0.1696; per-detector slopes 1:nan;9:nan;18:nan; frozen stacked-BF status: NOT_MEASURED.
- **ALL_F146** (gated, n=2433 kept stars, bins 1;2;3;4): stacked b(ln W) = -0.0979 +- +0.0320 per mag (bootstrap), bright-minus-faint Delta ln W = +0.2265 +- +0.0804, scramble SD +0.0099 (p99 |b| +0.1868, n_scramble 200), halves -0.0983/-0.0980, offset max ratio +0.2937 (pass=False), growth slopes G2.5 +0.0427, G5 +0.0463, Delta G5 bright-faint -0.0990; per-detector slopes 1:0.0668;9:-0.0929;18:-0.2387; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **other_F062** (descriptive single-exposure, n=28 kept stars, bins nan): stacked b(ln W) = nan +- nan per mag (bootstrap), bright-minus-faint Delta ln W = nan +- nan, scramble SD nan (p99 |b| nan, n_scramble 0), halves nan/nan, offset max ratio nan (pass=False), growth slopes G2.5 nan, G5 nan, Delta G5 bright-faint nan; per-detector slopes 18:nan; frozen stacked-BF status: NOT_MEASURED gate_note: NOT_MEASURED_single_exposure_descriptive.
- **other_F087** (descriptive single-exposure, n=52 kept stars, bins 4): stacked b(ln W) = nan +- nan per mag (bootstrap), bright-minus-faint Delta ln W = nan +- nan, scramble SD nan (p99 |b| nan, n_scramble 0), halves nan/nan, offset max ratio +0.4290 (pass=False), growth slopes G2.5 nan, G5 nan, Delta G5 bright-faint +0.0000; per-detector slopes 1:nan;9:nan;18:nan; frozen stacked-BF status: NOT_MEASURED gate_note: NOT_MEASURED_single_exposure_descriptive.
- **other_F106** (descriptive single-exposure, n=99 kept stars, bins 2;3;4): stacked b(ln W) = nan +- +0.0486 per mag (bootstrap), bright-minus-faint Delta ln W = -0.4131 +- +0.0783, scramble SD nan (p99 |b| nan, n_scramble 0), halves nan/nan, offset max ratio +6.5798 (pass=False), growth slopes G2.5 nan, G5 nan, Delta G5 bright-faint +0.3536; per-detector slopes 1:nan;9:nan;18:0.2169; frozen stacked-BF status: NOT_MEASURED gate_note: NOT_MEASURED_single_exposure_descriptive.
- **other_F129** (descriptive single-exposure, n=108 kept stars, bins 1;2;3): stacked b(ln W) = +0.2657 +- +0.0458 per mag (bootstrap), bright-minus-faint Delta ln W = -0.4355 +- +0.0724, scramble SD +0.0552 (p99 |b| +0.1358, n_scramble 200), halves +0.2657/nan, offset max ratio +0.7382 (pass=False), growth slopes G2.5 -0.1783, G5 -0.2070, Delta G5 bright-faint +0.3376; per-detector slopes 1:0.2305;9:0.2750;18:nan; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED gate_note: NOT_MEASURED_single_exposure_descriptive.
- **other_F158** (descriptive single-exposure, n=106 kept stars, bins 1;2;3): stacked b(ln W) = nan +- +0.0624 per mag (bootstrap), bright-minus-faint Delta ln W = -0.3063 +- +0.0887, scramble SD nan (p99 |b| nan, n_scramble 0), halves nan/nan, offset max ratio +1.3290 (pass=False), growth slopes G2.5 nan, G5 nan, Delta G5 bright-faint +0.2427; per-detector slopes 1:0.1431;9:0.1805;18:nan; frozen stacked-BF status: NOT_MEASURED gate_note: NOT_MEASURED_single_exposure_descriptive.
- **other_F184** (descriptive single-exposure, n=100 kept stars, bins 1;2;3): stacked b(ln W) = nan +- +0.1330 per mag (bootstrap), bright-minus-faint Delta ln W = -0.0151 +- +0.2021, scramble SD nan (p99 |b| nan, n_scramble 0), halves nan/nan, offset max ratio +0.4309 (pass=False), growth slopes G2.5 nan, G5 nan, Delta G5 bright-faint +0.1851; per-detector slopes 1:nan;9:0.0070;18:nan; frozen stacked-BF status: NOT_MEASURED gate_note: NOT_MEASURED_single_exposure_descriptive.
- **other_F213** (descriptive single-exposure, n=108 kept stars, bins 1;2;3): stacked b(ln W) = nan +- +0.0699 per mag (bootstrap), bright-minus-faint Delta ln W = -0.2396 +- +0.1472, scramble SD nan (p99 |b| nan, n_scramble 0), halves nan/nan, offset max ratio +0.4128 (pass=False), growth slopes G2.5 nan, G5 nan, Delta G5 bright-faint +0.1444; per-detector slopes 1:nan;9:nan;18:nan; frozen stacked-BF status: NOT_MEASURED gate_note: NOT_MEASURED_single_exposure_descriptive.

No gate group passes every element of the frozen gate, so no physical brighter-fatter attribution is made from these stacks. The C8 isolation sensitivity for pooled ALL_F146 is NOT_MEASURED under the frozen measured-bin and span rule on 174 kept nn>3 stars (bins 1;2;3); no C8 slope is quoted.
Other-filter groups are single-exposure descriptive stacks: their gate is
recorded NOT_MEASURED by construction and no attribution is made from
them. Saturation accounting (candidates tested, core-saturated and other
exclusions, kept, masked fraction per bin) is in star_counts.csv in the
bundle; the B4 faint bin is sparse in several 1054 subfields and its
counts are stated there and in the per-group bin lists above.

## Controls and planted recovery

Planted (C6): noiseless Gaussian stamps with planted ln-width slope
-0.025 per mag are recovered at -0.0241 per mag through the identical
estimator, and the constant-width null plant recovers
+0.0000 per mag (frozen pass band -0.025 +- 0.0075 and
|null| < 0.0075; mechanics check on noiseless stamps, stated as such).
Label scrambles (C1), exposure split halves (C2), faint-bin contrasts
(C3), offset stacks (C4), rotation quadrant RMS (C5), saturation
accounting (C7) and the C8 nn>3 sensitivity are tabled per group in the
bundle (controls.csv, star_counts.csv). A physical brighter-fatter
attribution is made only where every element of the frozen stacked gate
passes; the status line above names the outcome per group.

## Inferred

The stacked width and growth trends are reported group by group above,
beside the quoted catalogue slopes. Where the full frozen gate passes,
the in-image stacked profile broadens toward bright bins under controls
that collapse under label scramble, survive exposure split halves, are
not reproduced by offset stacks, and persist in the stricter-isolation
sensitivity where measured, which is the stacked pixel-level
brighter-fatter signature this estimator was built to test in the crowded
bulge. Where it does not pass, no physical attribution is made from that
group, whatever the catalogue slope. The catalogue result and this
stacked result answer different questions: the first asks whether
Level-4 size columns vary with flux under mandatory nn>2 arcsec isolation
(catalogue measurement, quoted not refit), the second whether median
Level-2 pixel profiles broaden with flux at larger N under a
saturation-aware frozen rule in the same crowded field.

## Confidence and limits

Confidence rests on the scramble null, bootstrap errors on the stacked
amplitudes, exposure split halves, the offset gate, the isolation
sensitivity and planted recovery, all frozen before the pixel profiles
were computed. Limits: rounded-centre stamps (subpixel offsets average
across bins, not modelled) and candidates tested in (x,y) order as in the
deep stacked estimator; masked-mean imputation inside r<=14 pix; slim
catalogues truncate at AB 17.0 so the bright/saturated regime is not
extrapolated to, and neighbours outside the slim mag range are not
pixel-masked; detectors 1/9/18 and the frozen bulgebf exposure subsets
only (2026-09-15/16 excluded as trailed); per-detector slopes descriptive;
ALL_F146 overlaps the six subfield groups; no latent-image test (no source
claimed); no external queries; catalogue slopes and P1 quoted not refit.
Per-star profile rows are rebuilt by run_all.sh on kurn and are not staged bulk.
