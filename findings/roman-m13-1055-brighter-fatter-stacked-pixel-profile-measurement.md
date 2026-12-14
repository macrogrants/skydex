---
id: roman-m13-1055-brighter-fatter-stacked-pixel-profile-measurement
name: "Brighter-fatter stacked pixel-profile measurement in the M13 stare (1055 F146)"
batch_count: 36
short_description: "Flux-binned stacked L2 profiles in the M13 1055 F146 stare by date and cluster radius (pixel test)"
claim: "Measurement, not a candidate list. Flux-binned STACKED pixel profiles from Level-2 cal images in the M13 stare (program 1055, F146, first 3 sorted stride-subset exposures per date, all 18 detectors, 108 detector-exposures by HTTP range reads): 4625 kept star-exposures of 7564 tested candidates (2334 excluded core-saturated; same stars repeat across the 3 stare exposures of a date, dither NONE). Median normalised radial profiles per flux bin (AB 17-18, 18-19, 19-20, 20-21.5) give a stacked width W and growth curves, pooled per date and split by cluster radius (core60, inner60_180, mid180_540, outer540p arcsec; r>=180 and isolated nn>3 subsets). Pooled stacked slopes b(ln W) vs magnitude are +0.003 to +0.003 per mag (2 of 2 dates measured), and 0 of 2 dates pass the full frozen stacked-BF gate (200x within-cell label scramble, bright-minus-faint amplitude and bootstrap, exposure split halves, offset-stack gate, planted recovery, and the mandatory radial/isolation C8 signs). date0 core60 stacked slope nan per mag (bins 2;3, n=67); date1 core60 stacked slope nan per mag (bins 2;3, n=57); Core60 B4 has zero candidates at nn>1 arcsec (audit counts) and is reported empty, not filled. A physical brighter-fatter attribution is made only for gate-passing dates; every other date is reported as a measured or not-measured stacked trend with the failed gate element named. This estimator is distinct from the catalogue measurement roman-m13-1055-brighter-fatter-stare-measurement (pooled catalogue b(ln fwhm) -0.108 date0 and -0.020 date1 per mag quoted not refit; its frozen pixel subset P1 FAILED date0 and kept n=3 date1) and from the deep-fields stacked measurement (0/13 groups, quoted), and relabels neither. No source is claimed."
claim_type: measurement
status: candidate
kind: brighter-fatter-stacked-pixel-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutouts:
  - src: findings/assets/roman-m13-1055-brighter-fatter-stacked-pixel-profile-measurement/fig_profiles.png
    label: "Stacked normalised radial profiles per date and radial subgroup and flux bin (median surface brightness divided by star total within 14 pix) vs radius; the faintest bin is B4 (AB 20-21.5)"
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-m13-1055-brighter-fatter-stacked-pixel-profile-measurement/fig_widths.png
  figure_caption: "Left: stacked ln width vs bin median magnitude per date and radial subgroup. Right: stacked slopes b(ln W) per mag with bootstrap SE for every date x subgroup; red ticks are the pooled 200x label-scramble p99 band and triangles the pooled exposure split halves"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1055 (M13 stare, F146, dither NONE; cluster centre RA 250.4218 Dec +36.4599)
- Stacked-pixel follow-up to roman-m13-1055-brighter-fatter-stare-measurement, whose catalogue slopes are quoted not refit here and whose frozen pixel subset P1 is neither relabelled nor superseded; same stacked estimator as the deep-fields stacked measurement in 1049/1062/1084
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1055, public products via STScI MAST (Level-2 cal images by HTTP range reads; the muse_m13bf slim Level-4 catalogues read-only for star selection)"
reproduce:
  command: "sh findings/code/roman-m13-1055-brighter-fatter-stacked-pixel-profile-measurement/run_all.sh"
  files:
  - path: findings/code/roman-m13-1055-brighter-fatter-stacked-pixel-profile-measurement/run_all.sh
    label: "Gated pipeline in order (load gate, audit, planted, stacked measurement, analysis, figures, entry)"
  - path: findings/code/roman-m13-1055-brighter-fatter-stacked-pixel-profile-measurement/gated_run.py
    label: "Load-gated launcher (wait while 1-min load >= 40, never start at >= 48, one worker)"
  - path: findings/code/roman-m13-1055-brighter-fatter-stacked-pixel-profile-measurement/calio.py
    label: "HTTP range reads of L2 cal arrays from the public bucket"
  - path: findings/code/roman-m13-1055-brighter-fatter-stacked-pixel-profile-measurement/stacklib.py
    label: "Radial binning, quadrant profiles and stacked width/growth estimator"
  - path: findings/code/roman-m13-1055-brighter-fatter-stacked-pixel-profile-measurement/01_audit.py
    label: "Catalogue counts only per date, mag bin and radial bin (before freezing)"
  - path: findings/code/roman-m13-1055-brighter-fatter-stacked-pixel-profile-measurement/02_planted.py
    label: "Planted Gaussian profile recovery and null plant through the identical estimator"
  - path: findings/code/roman-m13-1055-brighter-fatter-stacked-pixel-profile-measurement/03_measure.py
    label: "Frozen stacked measurement: candidates, saturation masking/exclusion rules, per-star and offset profiles with cluster radius"
  - path: findings/code/roman-m13-1055-brighter-fatter-stacked-pixel-profile-measurement/04_analysis.py
    label: "Stacks, widths, growth curves, bootstrap, label scramble, split halves, offset and rotation controls, mandatory radial splits, frozen gate"
  - path: findings/code/roman-m13-1055-brighter-fatter-stacked-pixel-profile-measurement/05_figures.py
    label: "Stacked profile, width-slope and growth-curve figures by date and radial subgroup"
  - path: findings/code/roman-m13-1055-brighter-fatter-stacked-pixel-profile-measurement/06_summary.py
    label: "Summary numbers, tables bundle and this entry, read from the measured tables"
  - path: findings/assets/roman-m13-1055-brighter-fatter-stacked-pixel-profile-measurement/fig_profiles.png
    label: "Stacked normalised radial profiles per date, radial subgroup and flux bin"
  - path: findings/assets/roman-m13-1055-brighter-fatter-stacked-pixel-profile-measurement/fig_widths.png
    label: "Stacked width slopes with bootstrap, split-half and scramble controls, by radial subgroup"
  - path: findings/assets/roman-m13-1055-brighter-fatter-stacked-pixel-profile-measurement/fig_growth.png
    label: "Growth curves G(r) per date, radial subgroup and flux bin"
  - path: findings/assets/roman-m13-1055-brighter-fatter-stacked-pixel-profile-measurement/tables_bundle.txt
    label: "Widths, radial splits, controls, star counts, planted recovery, growth curves, audit counts, frozen rules, and quoted background not refit"
  data_inputs: "On-disk slim Level-4 catalogues read-only (muse_m13bf-built 1055 slim for its frozen stride-72 subset) for star selection; Level-2 cal pixels read from the public bucket by HTTP range requests (nothing retained). Frozen rules dated 2026-12-14 in the bundle."
summary_rows:
- label: "Sample"
  value: "4625 kept star-exposures; 2 dates; 36 detector cells with pooled slopes"
  dim: "AB 17-21.5 in 4 flux bins, S/N>50, neighbour >1 arcsec, first 3 stride exposures per date x 18 detectors; 7564 tested, 2334 core-saturated excluded"
- label: "Stacked width slopes (pooled)"
  value: "+0.003 to +0.003 per mag (2 of 2 dates measured)"
  dim: "Median stacked profiles, W = second moment within 10 pix; bootstrap SEs in the bundle"
- label: "Frozen stacked-BF gate"
  value: "0 of 2 dates pass every element incl radial/isolation C8"
  dim: "Scramble null, amplitude+bootstrap, split halves, offset gate, planted recovery, r>=180 and isolated signs"
- label: "Relation to catalogue and deep stacked work"
  value: "Catalogue slopes -0.108 (date0) and -0.020 (date1) per mag quoted not refit; P1 pixel FAILED/n=3 there, not relabelled here"
  dim: "Distinct stacked estimator on the M13 stare; deep-fields stacked gate passed 0/13 (quoted)"
---

# Brighter-fatter stacked pixel profiles in the M13 stare (1055 F146)

Measurement only. No candidate is claimed. The catalogue measurement of
this stare (roman-m13-1055-brighter-fatter-stare-measurement) found pooled
Level-4 ln-fwhm slopes of -0.108 per mag on date0 (2026-10-02) and
-0.020 per mag on date1 (2026-11-04/05), quoted here and not refit, but
its frozen per-star pixel subset P1 did not confirm them in the images
(FAILED on date0 with n=264 and kept n=3 on date1 under an any-DQ
central-5x5 rule). The deep-fields stacked measurement applied a
larger-N flux-binned stacked radial-profile estimator to 1049/1062/1084
and passed 0/13 groups. This entry applies that stacked estimator to the
M13 stare only (first 3 sorted stride-subset exposures per date, all 18
detectors, 108 detector-exposures), with bad pixels masked rather than
discarding every star carrying any DQ flag, a core-saturated exclusion,
growth curves, a 200x within-cell label scramble, offset stacks, rotation
diagnostics, a planted recovery, and mandatory cluster-radius splits
(core60, inner60_180, mid180_540, outer540p arcsec, plus r>=180 and
isolated nn>3 arcsec), because in M13 the crowded core is the confounder
the catalogue work already flagged (its core60 catalogue slopes are
positive on both dates). Rules were frozen on 2026-12-14 before any pixel
profile was computed (bundle). Stacking neither relabels P1 nor the
catalogue result: all are reported in their own terms.

## Measured

- **date0 pooled** (n=2232 star-exposures, bins 1;2;3;4): stacked b(ln W) = +0.0032 +- +0.0014 per mag (bootstrap), bright-minus-faint Delta ln W = -0.0095 +- +0.0048, scramble SD +0.0010 (p99 |b| +0.0027), halves +0.0034/+0.0024, offset max ratio +0.0024 (pass=True), growth slopes G2.5 -0.0029, G5 -0.0033, Delta G5 bright-faint +0.0103; C8 radial-isolation: b(r>=180 arcsec) = +0.0028, b(isolated nn>3 arcsec) = +0.0150 (pass=False); per-detector pooled slopes 1:-0.0079;2:0.0447;3:-0.0011;4:-0.0020;5:-0.0148;6:-0.0060;7:0.0031;8:0.0131;9:-0.2216;10:-0.0056;11:-0.0003;12:0.0025;13:0.0406;14:0.2018;15:0.0449;16:0.1077;17:0.1694;18:0.0425; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.
- **date1 pooled** (n=2393 star-exposures, bins 1;2;3;4): stacked b(ln W) = +0.0034 +- +0.0014 per mag (bootstrap), bright-minus-faint Delta ln W = -0.0093 +- +0.0044, scramble SD +0.0008 (p99 |b| +0.0035), halves +0.0035/+0.0042, offset max ratio +0.0014 (pass=True), growth slopes G2.5 -0.0043, G5 -0.0034, Delta G5 bright-faint +0.0102; C8 radial-isolation: b(r>=180 arcsec) = +0.0039, b(isolated nn>3 arcsec) = +0.0092 (pass=False); per-detector pooled slopes 1:-0.2270;2:0.0091;3:0.0036;4:0.0060;5:0.0033;6:0.1067;7:0.1057;8:0.0049;9:0.0124;10:0.0011;11:0.0020;12:-0.0043;13:-0.0027;14:-0.0187;15:0.0029;16:0.0101;17:0.0010;18:0.0042; frozen stacked-BF status: MEASURED_NOT_ATTRIBUTED.

## Radial splits (mandatory crowding control)

- date0 pooled: b_stack +0.0032 +- +0.0014 per mag, bins 1;2;3;4, span +3.05 mag, n=2232, scramble SD +0.0010 (p99 +0.0027), halves +0.0034/+0.0024, Delta ln W -0.0095.
- date0 core60: b_stack nan +- nan per mag, bins 2;3, span +0.62 mag, n=67, scramble SD nan (p99 nan), halves nan/nan, Delta ln W -0.4496.
- date0 inner60_180: b_stack +0.2202 +- +0.1008 per mag, bins 2;3;4, span +2.18 mag, n=72, scramble SD +0.0444 (p99 +0.1296), halves nan/nan, Delta ln W -0.4365.
- date0 mid180_540: b_stack -0.0047 +- +0.0021 per mag, bins 1;2;3;4, span +2.98 mag, n=733, scramble SD +0.0020 (p99 +0.0050), halves -0.0056/-0.0047, Delta ln W +0.0148.
- date0 outer540p: b_stack +0.0056 +- +0.0023 per mag, bins 1;2;3;4, span +3.09 mag, n=1360, scramble SD +0.0009 (p99 +0.0024), halves +0.0059/+0.0038, Delta ln W -0.0169.
- date0 r_ge180: b_stack +0.0028 +- +0.0016 per mag, bins 1;2;3;4, span +3.06 mag, n=2093, scramble SD +0.0011 (p99 +0.0030), halves +0.0031/+0.0026, Delta ln W -0.0084.
- date0 isolated: b_stack +0.0150 +- +0.0034 per mag, bins 1;2;3;4, span +3.13 mag, n=705, scramble SD +0.0012 (p99 +0.0046), halves +0.0174/+0.0088, Delta ln W -0.0468.
- date0 iso_rge180: b_stack +0.0150 +- +0.0034 per mag, bins 1;2;3;4, span +3.13 mag, n=705, scramble SD +0.0012 (p99 +0.0048), halves +0.0174/+0.0088, Delta ln W -0.0468.
- date1 pooled: b_stack +0.0034 +- +0.0014 per mag, bins 1;2;3;4, span +3.03 mag, n=2393, scramble SD +0.0008 (p99 +0.0035), halves +0.0035/+0.0042, Delta ln W -0.0093.
- date1 core60: b_stack nan +- nan per mag, bins 2;3, span +0.29 mag, n=57, scramble SD nan (p99 nan), halves nan/nan, Delta ln W +0.1644.
- date1 inner60_180: b_stack -0.0827 +- +0.0290 per mag, bins 1;2;3;4, span +3.00 mag, n=94, scramble SD +0.0107 (p99 +0.0263), halves nan/nan, Delta ln W +0.2792.
- date1 mid180_540: b_stack -0.0022 +- +0.0022 per mag, bins 1;2;3;4, span +2.86 mag, n=712, scramble SD +0.0013 (p99 +0.0035), halves -0.0033/+0.0010, Delta ln W +0.0049.
- date1 outer540p: b_stack +0.0049 +- +0.0018 per mag, bins 1;2;3;4, span +3.08 mag, n=1530, scramble SD +0.0009 (p99 +0.0036), halves +0.0048/+0.0049, Delta ln W -0.0116.
- date1 r_ge180: b_stack +0.0039 +- +0.0014 per mag, bins 1;2;3;4, span +3.04 mag, n=2242, scramble SD +0.0007 (p99 +0.0031), halves +0.0040/+0.0044, Delta ln W -0.0106.
- date1 isolated: b_stack +0.0092 +- +0.0025 per mag, bins 1;2;3;4, span +3.12 mag, n=841, scramble SD +0.0012 (p99 +0.0027), halves +0.0083/+0.0113, Delta ln W -0.0213.
- date1 iso_rge180: b_stack +0.0092 +- +0.0025 per mag, bins 1;2;3;4, span +3.12 mag, n=841, scramble SD +0.0013 (p99 +0.0029), halves +0.0083/+0.0113, Delta ln W -0.0213.

Core60 has no B4 (AB 20-21.5) candidates at nn>1 arcsec on either date
(audit counts in the bundle), so its slope, where reported, spans only
the brighter bins; that emptiness is a crowding fact about the core, not
a bin filled after the fact by relaxing the neighbour cut. The isolated
(nn>3 arcsec) and r>=180 arcsec subsets are the frozen C8 sign elements
of the attribution gate: a pooled stacked trend confined to the crowded
inner field does not become a brighter-fatter claim.

## Controls and planted recovery

Planted (C6): noiseless Gaussian stamps with planted ln-width slope
-0.025 per mag are recovered at -0.0241 per mag through the identical
estimator, and the constant-width null plant recovers
+0.0000 per mag (frozen pass band -0.025 +- 0.0075 and
|null| < 0.0075; mechanics check on noiseless stamps, stated as such).
Label scrambles (C1), exposure split halves (C2), faint-bin contrasts (C3),
offset stacks (C4), rotation quadrant RMS (C5) and saturation/crowding
accounting (C7) are tabled per date and subgroup in the bundle
(radial_splits.csv, controls.csv, star_counts.csv). A physical
brighter-fatter attribution is made only where every element of the frozen
stacked gate passes, including both C8 radial signs; the status line above
names the outcome per date.

## Inferred

The stacked width/growth trends are reported date by date and radial bin
by radial bin above. Where the full frozen gate passes, the in-image
stacked profile broadens toward bright bins under controls that collapse
under label scramble, survive exposure split halves, are not reproduced
by offset stacks, and persist at r>=180 arcsec and in the isolated subset,
which is the stacked pixel-level brighter-fatter signature this estimator
was built to test in this crowded field. Where it does not pass, no
physical attribution is made from that date or subgroup, whatever the
catalogue slope. The catalogue result (quoted not refit) and this stacked
result answer different questions: the first asks whether Level-4 size
columns vary with flux in the stare (date0 strongly, date1 weakly), the
second whether median Level-2 pixel profiles broaden with flux at larger
N under a saturation- and crowding-aware frozen rule, in the core and
outside it separately.

## Confidence and limits

Confidence rests on the scramble null, bootstrap errors on the stacked
amplitudes, exposure split halves, the offset gate, planted recovery and
the radial/isolation splits, all frozen before the pixel profiles were
computed. Limits: rounded-centre stamps (subpixel offsets average across
bins, not modelled); masked-mean imputation inside r<=14 pix; flux bins
start at AB 17 so the bright/saturated regime is not extrapolated to;
only the first 3 stride exposures per date are pixel-stacked (the same
stars repeat across them, dither NONE, so counts are star-exposures);
unresolved cluster light in core/inner annuli is masked only at
catalogued neighbour centres (4 pix discs), not modelled; is_extended is
recorded per star but not used as a cut (on date1 it is set for 97-100%
of rows outside the core detector, per the catalogue work); per-detector
and per-radial slopes descriptive except for the C8 signs; no
latent-image test (no source claimed); no external queries. Per-star
profile rows are rebuilt by run_all.sh on kurn and are not staged bulk.
