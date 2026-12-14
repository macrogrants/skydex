# Program 1043 persistence lag-5 latent TEMPLATE MAPS (tile-step geometry) - frozen rules
Date frozen: 2026-12-14 (kurn clock 20:30Z), BEFORE any lag-5 successor-image pixel
stamp for this task is read or stacked. Exposure times/filters (header
inventory work/muse_1043persistence/inventory.csv), the PR1412 pair/target
selection, and the published lag-1 (muse_1043persistencemap PR1576), lag-2/lag-3
(muse_lag2maps1043 PR1589) and lag-4 (muse_lag4maps1043, batch-18 queued) template
tables were used only to design the sample; no lag-5 successor pixel statistic
of any target has been looked at for this task. A header/catalogue-position
design audit (times, filters, catalogue astrometric displacements only, no
pixel flux) was run before this freeze to establish that a 5th separated
successor row exists for all 9 pair-instances: successor exptime 66.41188 s in
all cases, per-detector predecessor-to-lag5 displacement minimum 158 px,
lag-1-to-lag5 step displacement median at most 1.07 px. The pair audit script
(00_audit_pairs.py -> work/muse_lag5maps1043/pair_audit.csv, catalogue positions
only, no successor pixel flux) runs after this freeze and before any stamp,
exactly as in muse_lag4maps1043.

## Novelty / dedup (checked 2026-12-14 on kurn)
- PR1412, Skydex `roman-1043-persistence-latent-measurement`: forced aperture
  BRACKETS at lag 1 in tile-step geometry (lag-2 centre-median ratios quoted).
  No 2D stacked template map at lag 5.
- muse_1043persistencemap lag-1 maps (PR1576): lag-1 only. muse_lag2maps1043
  lag-2/lag-3 maps (PR1589): lags 2-3 only, lag>=4 out of scope.
  muse_lag4maps1043 lag-4 maps: lag 4 only; its RULES state "lag >= 5 not
  measured". This task is the lag-5-only extension of that frozen stacking
  method: a distinct product, not a re-run of the lag-1/2/3/4 maps. Lag-1/2/3/4
  template amplitudes from their published/draft tables (read-only) are the
  decay references here; lags 1-4 are not re-stamped.
- muse_lag4mapsdeep (1049/1062/1084 lags 4-9, entry
  roman-wfi-persistence-lag4-to-lag9-template-maps-deep-fields) and
  muse_lag5mapsdeep (scoped-stop duplicate of that product) cover disjoint
  programs; muse_lag5mapskep covers Kepler 1087 only. No 1043 lag-5 map exists
  in any of them. Skydex index `--program 1043` / grep for lag-5 on kurn before
  freezing: no lag-5 template-map entry for 1043. PLAN_BACKGROUND.md,
  AGENTS_COMMON.md and the progress-muse.md tail were read on kurn (wave-50
  launch line for muse_lag5maps1043 noted; own folders verified absent before
  starting). Method sources read in full on kurn: code/muse_lag4maps1043/*.py +
  RULES/HANDOFF and code/muse_lag2maps1043/RULES.md.

## Pairs (frozen; audited from times/filters/catalogue astrometry only)
Same tile-step geometry as PR1412 / muse_1043persistencemap /
muse_lag2maps1043 / muse_lag4maps1043, successor extended to the 5th separated
successor exposure ONLY. "Lag 5" here means the 5th separated successor
exposure in the tile step (the lag-1 definition of PR1412/muse_1043persistencemap):
the 5th consecutive row in the F062/F158-only main inventory at/after the lag-1
successor (lag-1 index + 4). Unlike lags 2-4, the lag-5 row does not keep the
lag-1 filter for every pair: it is same-filter for Sample A (all 3) and for
B2f062/B3f062, first F158 repeat after the F062 block for B1f062 (14.5 min after
lag 4, same successor tile), and the first F062 exposure of a later same-tile
visit for B1f158/B2f158/B3f158 (step displacement from lag 1 still <1 px).
Persistence is a detector effect and does not depend on the successor filter;
the successor catalogue/filter enter only the ring-sky exclusion and the
contamination tests, per pair as tabulated. This filter heterogeneity in
Sample B is stated wherever Sample-B values are quoted; Sample B is a
days-lag bracket in any case.
- Sample A (3 within-epoch tile steps, all 18 detectors): predecessor
  = last F158 repeat of tile A; lag-1 (reference, not re-stamped) =
  first F062 exposure of tile B; lag-5 = the 5th F062 exposure of tile B
  in time (consecutive rows in the F062/F158-only main inventory after
  the lag-1 exposure: lags 2,3,4,5 at offsets +1,+2,+3,+4). Header times
  give lag-5 dt from predecessor start about 40-41 min, i.e. about
  14.4-15.8 min since the last tile-A illumination ended (lag-1 bracket
  was 8.5-9.7 min end-to-start; lag-4 bracket 13.0-14.4 min; the audit
  table carries the exact per-pair dt_from_pred_min and dt_from_succ1_min).
  Successor exptime 66.41 s, same as predecessor. The mapped latent remains
  the combined decayed latent of the tile-A illumination sequence, with the
  elapsed bracket above, never a clean single-exposure decay point and never
  pooled with PR920 lag values.
- Sample B (3 cross-date tile jumps x 2 filters = 6 pair-instances,
  rotating detector blocks of six, same filter predecessor/successor):
  lag-1 (reference) = first repeat of the filter on the successor tile
  date; lag-5 = 5th consecutive main-inventory row after lag 1, i.e.
  elapsed 3.4-8.9 days from the predecessor (the three f158 pairs reach
  their lag-5 row 0.7-3.5 days after their lag-4 row, at the next same-tile
  visit). Expected latent effectively zero under any minutes-scale decay;
  separate days-lag bracket, NEVER pooled with Sample A and never in a
  decay ratio (as in muse_1043persistencemap / muse_lag2maps1043 /
  muse_lag4maps1043).
- Samples A and B are NEVER pooled. Detector, pair and filter are
  partially confounded in Sample B and Sample A is a single cross-filter
  combination (F158 -> F062); stated wherever pooled values are quoted.
  No hardware correction is recommended from pooled values.
- Lags 1, 2, 3, 4 and lag >= 6 are out of scope.
- Audit pass criteria (frozen here, checked by 00_audit_pairs.py from
  catalogue positions only, before any stamp): the lag-5 successor must be
  the 5th consecutive row in the main inventory at/after lag-1 with exptime
  equal to the predecessor; per-detector predecessor -> lag-5 displacement
  minimum >= 20 px (the target rule; design audit found >= 158 px);
  lag-1 -> lag-5 step displacement reported (expected median <~2 px, same
  pointing). Lags 1-4 must be consecutive same-filter rows as asserted in
  the lag-4 audit. A pair failing any criterion is excluded at lag 5 and
  reported in pair_audit.csv / HANDOFF, not silently dropped and not
  replaced.

## Targets (frozen)
- Base rows: exactly the muse_1043persistencemap lag-1 map target rows
  (work/muse_1043persistencemap/targets_all.csv, read-only), i.e.
  PR1412 targets with contam1 == False and per-(pair, detector)
  displacement >= 20 px, labelled by predecessor catalogue AB_psf and
  saturation flag (image_flags bit 2):
  - primary: saturated, AB_psf < 16;
  - sat1618: saturated, 16 <= AB_psf < 18;
  - nullpop: not saturated, 19 <= AB_psf < 21.
  Normalisation flux = pred psf_flux (stated everywhere). AB sub-bins
  <15 / 15-16 of primary are a subgroup level.
- Each base row is carried to lag 5 (target-lag rows, lag = 5 only).
- Additional catalogue-only lag-5 contamination exclusions (PR920 /
  lag2maps1043 / lag4maps1043 rules, frozen here before stamps;
  compact-cache catalogues work/muse_1043deepvar/cache/catcompact/,
  read-only): exclude a target-lag row if (a) the lag-5 successor
  catalogue (same detector) has a source within 2.5 px of the
  predecessor pixel with aper02_flux > 0.005 * pred psf_flux AND
  aper02_flux > 10 * aper02_flux_err, or (b) ANY intervening separated-
  successor catalogue (lags 1, 2, 3 and 4, same detector, at their own
  filters from the exposure sequence) has a source within 3 px passing
  the same flux test (a bright source on the pixel in an intervening
  successor would inject its own lag-1 latent into lag 5). Excluded rows
  are counted and flagged in targets_by_lag.csv, not dropped silently.
  The intervening tile-A same-pointing re-illumination in Sample A is
  the published geometry by design and is NOT an exclusion.
- Per-(pair, detector) displacement at lag 5 is audited in
  00_audit_pairs.py; the >= 20 px rule must hold by construction for
  every passing pair (lag-1 disp_px values are carried).

## Stamp measurement (frozen, stamps_lib.py copied verbatim from
## muse_lag4maps1043; calio.py copied from muse_lag4maps1043)
Identical to muse_lag4maps1043 / muse_lag2maps1043: L2 *_cal.asdf
data+dq by HTTP range requests (nothing written to disk); nJy/pixel =
conversion * pixel_area. For each target-lag row and for two shifted
controls at (+37,-29) and (-29,+41) px in the SAME lag-5 successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) (integer
  centre; sub-pixel rounding blurs the template by <0.5 px, common to
  centre and controls);
- sky per pixel = iteratively 3-sigma-clipped MEAN (2 rounds,
  MAD-based) of ring pixels 16 <= r < 20.5 px, excluding dq!=0,
  non-finite, and pixels within 3 px of any lag-5 successor catalogue
  source (compact cache, same detector). The clipped-mean ring (not
  the deep-fields median ring) is the PR1412/muse_1043persistencemap
  estimator for this program; the difference is stated in the entry;
- dq!=0 pixels are set NaN; a stamp is INVALID if it crosses the image
  edge, fewer than 100 ring pixels are usable, any pixel within
  r <= 3 px of centre is NaN/non-finite, or >20% of stamp pixels are
  NaN. Centre and each control are judged independently.
Raw stamps (nJy) and psf-normalised stamps (raw / pred psf_flux) are
retained in work/, not staged.

## Stacking, amplitudes and detection (frozen, 03_templates.py)
Identical estimators to muse_lag4maps1043, at lag 5 only:
- signal_mean = nanmean(centre stamps) - nanmean(all valid control
  stamps) [FROZEN HEADLINE ESTIMATOR];
- signal_median = nanmedian(centre) - nanmedian(controls)
  (diagnostic, 03b_median.py);
- A02 = sum of signal over r <= 1.818 px; A04 = r <= 3.636 px;
  peak = max within r <= 2 px; radial means in
  [0,1),[1,2),[2,3),[3,5),[5,8),[8,12),[12,20) px;
- paired diagnostic: per-target centre A02 minus mean shifted A02s,
  median over targets with a valid centre and at least one valid
  control;
- errors: bootstrap over targets (seed 20261214, 200 resamples; a
  resampled target carries its valid control stamps), 1-sigma on
  A02/A04 raw and on normalised A02.
Groups (never pooled across tilesamp A/B): overall per (samp, sample);
per pair; per (detector, sample) pooled over pairs within the sample;
PR1412 AB subgroup (<15, 15-16) of primary per samp. A group template
is MEASURED only if n_valid_centre >= 15; otherwise listed as
insufficient in the coverage table.
Frozen detection rule (verbatim): DETECTED iff mean A02 > 3*sigma_boot
AND control-only A02 within 3*sigma_boot of zero. Otherwise reported
as a limit (A02 +/- sigma_boot), never a detection.
Headline amplitude = normalised A02 (fraction of pred psf_flux) of
primary Sample A at lag 5 (raw nJy alongside); Sample B lag-5 primary
is the separate days-lag bracket, never pooled with A. AB mix tabulated
per group.
Decay diagnostics (03d_decay.py, diagnostic only, never a headline):
median-stack A02 at lag 5 divided by (i) the published
muse_1043persistencemap median-stack A02 at lag 1, (ii) the
muse_lag2maps1043 median-stack A02 at lag 2 and at lag 3, and (iii) the
muse_lag4maps1043 median-stack A02 at lag 4, per (samp, sample) overall
group, Sample A only for any ratio interpretation (Sample B rows carry
amplitudes; B ratios are not interpreted and are tabulated as
not-applicable, because the B elapsed bracket is days); and the PR1412
quoted lag-2/lag-1 centre-median ratios (0.86 AB<15, 1.02 AB15-16)
quoted not refit for context. No decay law is fitted. Elapsed-time
brackets per lag are stated with every ratio. Mean-stack ratios are
tabulated with the same ~zero-denominator warning as in
muse_lag2maps1043/muse_lag4maps1043 and are never a headline.

## Planted latent recovery (frozen, 04_planted.py; lag2maps1043/lag4maps1043 levels)
On the first 3 lag-5 successor detector-images (sorted keys of the
lag-5 target rows): source stamp = empirical stamp of the brightest
target (top 60 by psf_flux in the same (succ_exp, det) group,
regardless of sample) from its PREDECESSOR image with the same
extract() slice/sky/aperture code but without the validity gate,
DQ/non-finite pixels filled 0 before scaling, expected A02 recomputed
from the filled stamp (the muse_1043persistencemap amendment
mechanics). Plants at pixels with no successor-catalogue source within
30 px (compact cache), no planted neighbour within 60 px, DQ clean
within r <= 5 px, >60 px from edges; recovered with the same
extract()/aperture code on the injected image.
- Frozen latent-level set: expected A02 cycling 10/20/40 nJy, 12 plants
  per image, 36 total (identical levels to muse_lag2maps1043 and
  muse_lag4maps1043, kept identical so the stack-ratio statistic is
  comparable across lags; at lag 5 the expectation from the lag-1..4
  references is at or below the lag-4 level).
- FROZEN VERDICT at latent level: PASS iff the STACK ratio (mean
  measured / mean expected over all 36 frozen plants) is in
  [0.80, 1.25] (lag2maps1043/lag4maps1043 rationale frozen in advance:
  single-stamp A02 scatter in 66 s images exceeds a 10-40 nJy plant, so
  the stack ratio is the level-recovery statistic; the pooled median
  ratio and per-image stack ratios are reported regardless). A FAIL is
  reported as run.
- Supplementary bright set (expected A02 = 0.001/0.003/0.01/0.03 of the
  source stamp A02, 4 per image), reported separately with the
  median-ratio band [0.80, 1.25] as in muse_lag4maps1043.
- Differential diagnostic (pre-frozen): the unplanted A02 at the
  identical pixel and (planted minus unplanted)/expected recorded
  alongside; it does not change the frozen verdict.

## Figures (frozen plan)
Fig1 maps (common colour scale, set by the Sample-A lag-5 primary
median-map peak as in the lag-1/2/3/4 entries): Sample-A lag-5 primary mean
(headline), lag-5 primary median, lag-5 nullpop mean, Sample-B lag-5
primary mean. Fig2: per-detector A02 at lag 5 (Sample A primary,
Sample A nullpop, Sample B primary) with bootstrap errors, raw top /
normalised bottom; axes clipped to the bulk with an on-figure note
(full values in tables). Fig3: pooled radial profiles at lag 5
(Sample A primary signal/control, Sample A nullpop, Sample B primary).

## Scope limits stated in advance
Tile-step lag-5 geometry only (Sample A elapsed bracket above; Sample B
days); same-pointing repeats EXCLUDED as predecessor-successor
separation (the lag-5 successor is a separated tile-step repeat, step
displacement <~2 px from lag 1); lags 1-4 not re-stamped and lag >= 6
not measured; Sample A is cross-filter (F158 -> F062) so filter
dependence is not separable; Sample B lag-5 successor filter switches
for 4 of 6 pair-instances (stated above); Samples A and B never pooled;
predecessor peak fluence not measured (catalogue saturation flag +
psf AB, as PR920/PR1412/muse_1043persistencemap/muse_lag2maps1043/
muse_lag4maps1043); integer-centre rounding <0.5 px; clipped-mean ring
differs from the deep-fields median ring (stated above); per-detector
groups at n~25-50 are outlier-sensitive in the mean stack (median
diagnostic alongside); elapsed time and lag ordinal are confounded
within each sample (near-constant cadence in Sample A; in Sample B the
lag-4-to-lag-5 step is 1.37 min for f062 pairs, 14.5 min for B1f062 and
0.7-3.5 days for the f158 pairs), so lag-5/lag-1..4 ratios are bracket
diagnostics, not a decay law.

## Machine / deliverables / credit
1 computing worker; gate: wait while 1-min load >= 40, never start at
>= 48; nice -n 19 ionice -c3; thread env vars = 1 set before numpy
import in every script. Kurn only, no Mac compute (scripts authored in
the synced tree and scp'd, or written on kurn; every execution - audit,
select, stack, templates, planted, figures, entry, validator - runs on
kurn; only reading/viewing of copied-back figures and text happens
locally). Own folders only: code/muse_lag5maps1043/,
work/muse_lag5maps1043/, skydex/muse_lag5maps1043/. No git, no PR, no
publication.
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons, stating
what had already been measured when the amendment was made.

Amendment 2026-12-14 (after templates/planted measured, before entry generation;
mechanics only, no rule/threshold change): 06_entry.py variable lag4A2s had been
renamed to lag5A2s by the lag4->lag5 text transform; restored. No measured
quantity was affected.
