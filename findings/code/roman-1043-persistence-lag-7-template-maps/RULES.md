# Program 1043 persistence lag-7 latent TEMPLATE MAPS (tile-step geometry) — frozen rules
Date frozen: 2026-12-14 (kurn clock), BEFORE any lag-7 successor-image pixel
stamp for this task is read or stacked. AUDIT-FIRST (header/catalogue only,
no successor pixel flux): the lag-7 pair audit (00_audit_pairs.py ->
work/muse_lag7maps1043/pair_audit.csv, catalogue positions only) was run
before this freeze to verify lag-7 predecessor-successor pairs actually
exist in the program 1043 visit structure. Result: all 9 pair-lags exist
and pass the criteria below (Sample A dt_from_pred 56.4-57.4 min, lag7-lag6
step 1.37 min, per-detector predecessor->lag7 displacement min 866.1 px
for Sample A and 157.2 px overall; lag1->lag7 step displacement median
<=1.36 px; exptime equal 66.41188 s; compact cache exists). No lag-7
successor pixel statistic of any target has been looked at for this task.
Exposure times/filters (header inventory
work/muse_1043persistence/inventory.csv), the PR1412 pair/target
selection, and the published lag-1 (muse_1043persistencemap), lag-2/lag-3
(muse_lag2maps1043), lag-4 (muse_lag4maps1043), lag-5 (muse_lag5maps1043)
and lag-6 (muse_lag6maps1043) template tables were used only to design
the sample; lags 1-6 are not re-stamped here.

## Novelty / dedup (checked 2026-12-14 on kurn and in the synced tree)
- PR1412, Skydex `roman-1043-persistence-latent-measurement`
  (code/muse_1043persistence): forced aperture BRACKETS for the program
  1043 main pointing in tile-step geometry, including a lag-2 Sample-A
  centre-median decay ratio (lag2/lag1 0.86 for saturated AB<15 and 1.02
  for AB15-16, quoted in the lag-1/lag-4/lag-5/lag-6 map entries). No 2D
  stacked template map at lag 7.
- muse_1043persistencemap, Skydex
  `roman-1043-persistence-latent-template-map` (PR1576): 2D lag-1
  template MAPS for program 1043. "Lag 1 only ... Lag>=2 excluded".
- muse_lag2maps1043 (PR1589): lag-2/lag-3 maps only, "Lag >= 4 ... out of
  scope". muse_lag4maps1043 (PR1594): lag-4 only, "lag >= 5 rows switch
  filter and/or visit and are not measured here". muse_lag5maps1043
  (PR1596): lag-5 only, lag>=6 out of scope. muse_lag6maps1043 (PR1604):
  lag-6 only, lag>=7 out of scope. This task is the distinct lag-7-only
  extension of that frozen stacking method; lags 1-6 are decay references
  from their published tables (read-only), not re-stamped.
- muse_lag4mapsdeep covers lags 4-9 for deep fields 1049/1062/1084 only;
  muse_lag5mapskep/muse_lag6mapskep cover Kepler 1087 only. Disjoint
  programs. Own folders muse_lag7maps1043 verified absent before starting
  (code/, work/ and skydex/ on kurn and in the synced tree); no lag-7
  program-1043 template map exists in any muse_* folder checked.
  PLAN_BACKGROUND.md, AGENTS_COMMON.md and the progress-muse.md tail were
  read on kurn (wave-52 launch line naming lag7maps1043 noted; lag-7 for
  1043 is the next distinct lag, explicitly left out by lag6). Method
  sources read in full: code/muse_lag6maps1043/*.py + RULES/HANDOFF and
  work/muse_lag5maps1043/HANDOFF.md + the lag-5 Skydex entry (successor-
  filter conventions, intervening-lag contamination to lag 5, decay
  references to lag 5) plus the lag-6 entry for lag-6 conventions.

## Pairs (frozen; audited from times/filters/catalogue astrometry only)
Same tile-step geometry as PR1412 / lag-1/2/3/4/5/6 maps, successor
extended to the 7th separated successor exposure ONLY. "Lag 7" here means
the 7th consecutive row in the F062/F158-only main inventory at/after the
lag-1 successor (the lag-6 definition of muse_lag6maps1043 extended by
one row), NOT the 7th exposure after the predecessor in the full program
sequence (in Sample A the tile-A sequence intervenes between the F158
predecessor and the first tile-B successor, as published). No
same-filter assertion at lag 7; the lag-7 successor filter is recorded
per pair (persistence is a detector effect; the successor filter enters
only sky/catalogue handling). Confirmed by the pre-freeze audit (not
assumed in any amplitude): Sample A lag 7 is F158 (the second F158
exposure of tile B, after the five tile-B F062 rows lags 1-5 and the
first tile-B F158 row lag 6); Sample B pairs switch for all 6 relative
to lag 1 (the three f062 pairs to F158 on the successor tile; the three
f158 pairs to F062 at the next same-tile visit), and at lag 7 the
successor filter equals the lag-6 filter for all 9 pairs.
- Sample A (3 within-epoch tile steps, all 18 detectors): predecessor
  = last F158 repeat of tile A; lag-1 (reference, not re-stamped) =
  first F062 exposure of tile B; lag-7 = 7th consecutive main-inventory
  row after lag-1 (audit-confirmed: second F158 of tile B, about
  1.37 min after lag 6). Header times give lag-7 dt from predecessor
  start 56.4-57.4 min, i.e. about 30-32 min since the last tile-A
  illumination ended (lag-1 bracket was 8.5-9.7 min end-to-start plus
  about 21-22 min from lag-1 to lag-7 within tile B; the audit table
  carries the exact per-pair dt_from_pred_min and dt_from_succ1_min,
  and the entry computes the elapsed-since-last-tile-A-light bracket
  per pair from pairs.csv + audit).
  Successor exptime 66.41 s, same as predecessor. The mapped latent
  remains the combined decayed latent of the tile-A illumination
  sequence, with the elapsed bracket above, never a clean
  single-exposure decay point and never pooled with PR920 lag values.
- Sample B (3 cross-date tile jumps x 2 filters = 6 pair-instances,
  rotating detector blocks of six): lag-1 (reference) = first repeat of
  the filter on the successor tile date; lag-7 = 7th consecutive
  main-inventory successor (audit dt 3.5-8.9 days from the predecessor,
  lag7-lag6 step 1.37 min). Expected latent effectively zero under any
  minutes-scale decay; separate days-lag bracket, NEVER pooled with
  Sample A and never in a decay ratio (as in
  muse_1043persistencemap / lag2 / lag4 / lag5 / lag6).
- Samples A and B are NEVER pooled. Detector, pair and filter are
  partially confounded in Sample B and Sample A is a single cross-filter
  combination (F158 -> F062 at lags 1-5, -> F158 at lags 6-7); stated
  wherever pooled values are quoted. No hardware correction is
  recommended from pooled values.
- Lags 1, 2, 3, 4, 5, 6 and lag >= 8 are out of scope (lag-8+ rows switch
  filter and/or visit and are not measured here).
- Audit pass criteria (frozen here, checked by 00_audit_pairs.py from
  catalogue positions only, before any stamp; the pre-freeze audit-first
  run already satisfied them): the lag-7 successor must exist as the
  7th consecutive main-inventory row after lag-1 with exptime equal to
  the predecessor; lags 1-4 must be same-filter rows as at lags 4/5/6
  (assertion retained); per-detector predecessor -> lag-7 displacement
  minimum >= 20 px (expected >>20 px, tile-step geometry as at lags 2-6
  where audit minima were 157-159 px); lag-1 -> lag-7 step displacement
  median <= 2.0 px (same-pointing repeats, expected <~1.4 px as audited);
  compact catalogue cache exists for the lag-7 successor. A pair failing
  any criterion is excluded at lag 7 and reported in pair_audit.csv /
  HANDOFF, not silently dropped and not replaced. The audit records the
  lag-2..7 successor exposures and filters per pair for the
  intervening-lag contamination tests. (Pre-freeze audit outcome:
  9/9 pass; no scoped-stop is triggered.)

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
- Each base row is carried to lag 7 (target-lag rows, lag = 7 only).
- Additional catalogue-only lag-7 contamination exclusions (PR920 /
  lag2/4/5/6 rules, frozen here before stamps; compact-cache catalogues
  work/muse_1043deepvar/cache/catcompact/, read-only): exclude a
  target-lag row if (a) the lag-7 successor catalogue (same detector,
  at the lag-7 successor's own filter) has a source within 2.5 px of
  the predecessor pixel with aper02_flux > 0.005 * pred psf_flux AND
  aper02_flux > 10 * aper02_flux_err, or (b) ANY intervening separated-
  successor catalogue (lags 1, 2, 3, 4, 5 and 6, same detector, at their
  own filters from the exposure sequence) has a source within 3 px
  passing the same flux test (a bright source on the pixel in an
  intervening successor would inject its own lag-1 latent into lag 7).
  Excluded rows are counted and flagged in targets_by_lag.csv, not
  dropped silently. The intervening tile-A same-pointing
  re-illumination in Sample A is the published geometry by design and
  is NOT an exclusion.
- Per-(pair, detector) displacement at lag 7 is audited in
  00_audit_pairs.py; the >= 20 px rule must hold by construction for
  every passing pair (lag-1 disp_px values are carried).

## Stamp measurement (frozen, stamps_lib.py copied verbatim from
## muse_lag2maps1043 via muse_lag4maps1043/lag6maps1043; calio.py copied from muse_lag4maps1043)
Identical to muse_lag2maps1043 / muse_1043persistencemap / lag4 / lag5 / lag6:
L2 *_cal.asdf data+dq by HTTP range requests (nothing written to disk);
nJy/pixel = conversion * pixel_area. For each target-lag row and for
two shifted controls at (+37,-29) and (-29,+41) px in the SAME lag-7
successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) (integer
  centre; sub-pixel rounding blurs the template by <0.5 px, common to
  centre and controls);
- sky per pixel = iteratively 3-sigma-clipped MEAN (2 rounds,
  MAD-based) of ring pixels 16 <= r < 20.5 px, excluding dq!=0,
  non-finite, and pixels within 3 px of any lag-7 successor catalogue
  source (compact cache, same detector). The clipped-mean ring (not
  the deep-fields median ring) is the PR1412/muse_1043persistencemap/
  lag2/lag4/lag5/lag6 estimator for this program; the difference is
  stated in the entry;
- dq!=0 pixels are set NaN; a stamp is INVALID if it crosses the image
  edge, fewer than 100 ring pixels are usable, any pixel within
  r <= 3 px of centre is NaN/non-finite, or >20% of stamp pixels are
  NaN. Centre and each control are judged independently.
Raw stamps (nJy) and psf-normalised stamps (raw / pred psf_flux) are
retained in work/, not staged.

## Stacking, amplitudes and detection (frozen, 03_templates.py)
Identical estimators to muse_lag2maps1043/lag4/lag5/lag6, at lag 7 only:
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
primary Sample A at lag 7 (raw nJy alongside); Sample B lag-7 primary
is the separate days-lag bracket, never pooled with A. AB mix tabulated
per group.
Decay diagnostics (03d_decay.py, diagnostic only, never a headline):
median-stack A02 at lag 7 divided by (i) the published
muse_1043persistencemap median-stack A02 at lag 1, (ii) the
muse_lag2maps1043 median-stack A02 at lags 2 and 3, (iii) the
muse_lag4maps1043 median-stack A02 at lag 4, (iv) the
muse_lag5maps1043 median-stack A02 at lag 5 and (v) the
muse_lag6maps1043 median-stack A02 at lag 6, per (samp, sample) overall
group, Sample A only for any ratio interpretation (Sample B rows carry
amplitudes; B ratios are not interpreted and are tabulated as
not-applicable, because the B elapsed bracket is days); and the PR1412
quoted lag-2/lag-1 centre-median ratios (0.86 AB<15, 1.02 AB15-16)
quoted not refit for context. No decay law is fitted. Elapsed-time
brackets per lag are stated with every ratio. Mean-stack ratios are
tabulated with the same ~zero-denominator warning as in
muse_lag2maps1043/lag4/lag5/lag6 and are never a headline.

## Planted latent recovery (frozen, 04_planted.py; lag2/lag4/lag5/lag6 levels)
On the first 3 lag-7 successor detector-images (sorted keys of the
lag-7 target rows): source stamp = empirical stamp of the brightest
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
  per image, 36 total (identical levels to muse_lag2maps1043/lag4/lag5/lag6,
  kept identical so the stack-ratio statistic is comparable across
  lags; at lag 7 the expectation from the lag-1..6 references is at or
  below the lag-6 level).
- FROZEN VERDICT at latent level: PASS iff the STACK ratio (mean
  measured / mean expected over all 36 frozen plants) is in
  [0.80, 1.25] (lag2/lag4/lag5/lag6 rationale frozen in advance: single-stamp
  A02 scatter in 66 s images exceeds a 10-40 nJy plant, so the stack
  ratio is the level-recovery statistic; the pooled median ratio and
  per-image stack ratios are reported regardless). A FAIL is reported
  as run.
- Supplementary bright set (expected A02 = 0.001/0.003/0.01/0.03 of the
  source stamp A02, 4 per image), reported separately with the
  median-ratio band [0.80, 1.25] as in muse_lag2maps1043/lag4/lag5/lag6.
- Differential diagnostic (pre-frozen): the unplanted A02 at the
  identical pixel and (planted minus unplanted)/expected recorded
  alongside; it does not change the frozen verdict.

## Figures (frozen plan)
Fig1 maps (common colour scale, set by the Sample-A lag-7 primary
median-map peak as in the lag-1/2/4/5/6 entries): Sample-A lag-7 primary
mean (headline), lag-7 primary median, lag-7 nullpop mean, Sample-B
lag-7 primary mean. Fig2: per-detector A02 at lag 7 (Sample A primary,
Sample A nullpop, Sample B primary) with bootstrap errors, raw top /
normalised bottom; axes clipped to the bulk with an on-figure note
(full values in tables). Fig3: pooled radial profiles at lag 7
(Sample A primary signal/control, Sample A nullpop, Sample B primary).

## Scope limits stated in advance
Tile-step lag-7 geometry only (Sample A elapsed bracket above; Sample B
days); same-pointing repeats EXCLUDED as predecessor-successor
separation (the lag-7 successor is a separated tile-step repeat, step
displacement <~2 px from lag 1); lags 1-6 not re-stamped and lag >= 8
not measured; Sample A is cross-filter (F158 -> F062 at lags 1-5,
F158 at lags 6-7) so filter dependence is not separable; Samples A and B
never pooled; predecessor peak fluence not measured (catalogue
saturation flag + psf AB, as PR920/PR1412/lag1/lag2/lag4/lag5/lag6);
integer-centre rounding <0.5 px; clipped-mean ring differs from the
deep-fields median ring (stated above); per-detector groups at n~25-50
are outlier-sensitive in the mean stack (median diagnostic alongside);
elapsed time and lag ordinal are confounded within each sample
(near-constant cadence), so lag-7/lag-1..6 ratios are bracket
diagnostics, not a decay law.

## Machine / deliverables / credit
1 computing worker; gate: wait while 1-min load >= 40, never start at
>= 48; nice -n 19 ionice -c3; thread env vars = 1 set before numpy
import in every script. Kurn only, no Mac compute (scripts authored in
the synced tree and scp'd; every execution — audit, select, stack,
templates, planted, figures, entry, validator — runs on kurn; only
reading/viewing of copied-back figures and text happens locally).
Own folders only: code/muse_lag7maps1043/, work/muse_lag7maps1043/,
skydex/muse_lag7maps1043/. No git, no PR, no publication.
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons, stating
what had already been measured when the amendment was made.
Amendment 2026-12-14 (mechanics, after figure viewing): the entry
figure_caption in 06_entry.py still read "Lag-6" (capitalised form missed
by the lag6->lag7 rename). Caption corrected to lag-7 and the entry
regenerated gated on kurn before staging/validation. No measured
quantity, cut, or threshold changed; tables and figures unchanged.
