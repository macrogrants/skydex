# Program 1043 persistence lag-2/lag-3 latent TEMPLATE MAPS (tile-step geometry) — frozen rules
Date frozen: 2026-12-14, BEFORE any lag-2 or lag-3 successor-image pixel
stamp for this task is read or stacked. Exposure times/filters and
catalogue astrometric displacements (00_audit_pairs.py ->
work/muse_lag2maps1043/pair_audit.csv, catalogue positions only, no
successor pixel flux), the PR1412 pair/target selection, and the
published lag-1 template tables of muse_1043persistencemap were used
only to design the sample; no lag-2/lag-3 successor pixel statistic of
any target has been looked at for this task.

## Novelty / dedup (checked 2026-12-14 on kurn)
- PR1412, Skydex `roman-1043-persistence-latent-measurement`
  (code/muse_1043persistence): forced aperture BRACKETS for the program
  1043 main pointing in tile-step geometry, including a lag-2 Sample-A
  centre-median decay ratio (lag2/lag1 0.86 for saturated AB<15 and 1.02
  for AB15-16, quoted in the lag-1 map entry). No 2D stacked template
  map at lag>=2, and no lag-3 measurement of any kind.
- muse_1043persistencemap, Skydex
  `roman-1043-persistence-latent-template-map` (PR1576 batch 12):
  2D lag-1 template MAPS for program 1043 in the same tile-step
  geometry. Its RULES state "Lag 1 only ... Lag>=2 ... excluded" and
  its HANDOFF lists "lag>=2 templates" under Not checked. This task is
  the lag-2/lag-3 extension of that frozen stacking method: a distinct
  product, not a re-run of the lag-1 maps. Lag-1 template amplitudes
  from its published tables (read-only) are the lag-1 reference for the
  decay diagnostics here; lag 1 is not re-stamped.
- muse_lag2mapsdeep (deep fields 1049/1062/1084 lag-2/lag-3 maps, same
  frozen stacking as muse_persistencemapsdeep PR1546) covers disjoint
  programs; no 1043 lag>=2 map exists there. The other per-program
  lag-1 map agents (bulge 1054, M13 1055, Kepler 1087, 1007, 1026,
  1061, LMC, ecliptic) all state lag-1 only. Grep of code/work/skydex
  muse_*persist* folders for a 1043 lag>=2 map product: none.
- Skydex index `--program 1043` checked before freezing (see 06_entry
  evidence): no lag-2/lag-3 template-map entry. PLAN_BACKGROUND.md and
  the progress-muse.md tail were read on kurn (wave-46 launch line for
  muse_lag2maps1043 noted; own folders verified absent on kurn before
  starting).

## Pairs (frozen; audited from times/filters/catalogue astrometry only)
Same tile-step geometry as PR1412 / muse_1043persistencemap, successors
extended to the 2nd and 3rd separated successor exposures. "Lag L"
here means the L-th separated successor exposure in the tile step
(PR1412/muse_1043persistencemap lag-1 definition), NOT the L-th
exposure after the predecessor in the full program sequence (in
Sample A the tile-A sequence intervenes between the F158 predecessor
and the first tile-B successor, as published).
- Sample A (3 within-epoch tile steps, all 18 detectors): predecessor
  = last F158 repeat of tile A; lag-1 (reference, not re-stamped) =
  first F062 exposure of tile B; lag-2 = next F062 exposure in time
  (PR1412 succ2_exp); lag-3 = the following F062 exposure.
  Audit: lag-2 dt from predecessor start 36.2-37.0 min, lag-3
  37.6-38.4 min; since the last tile-A illumination ended, about
  10.2-11.6 min (lag 2) and 11.6-13.0 min (lag 3) (lag-1 bracket was
  8.5-9.7 min end-to-start). Successor exptime 66.41 s, same as
  predecessor. Per-detector matched displacement predecessor ->
  lag-L successor: minimum over detectors >= 882 px; step displacement
  lag-1 -> lag-L successor: median <= 0.87 px (same tile-B pointing,
  as expected for consecutive repeats). The mapped latent remains the
  combined decayed latent of the tile-A illumination sequence, with
  the elapsed bracket above, never a clean single-exposure decay
  point and never pooled with PR920 lag values.
- Sample B (3 cross-date tile jumps x 2 filters = 6 pair-instances,
  rotating detector blocks of six, same filter predecessor/successor):
  lag-1 (reference) = first repeat of the filter on the successor
  tile date; lag-2 = second repeat, lag-3 = third repeat in time
  (82 s start-to-start steps), elapsed 3.4-6.8 days from the
  predecessor. Expected latent effectively zero under any
  minutes-scale decay; separate days-lag bracket, NEVER pooled with
  Sample A and never in a decay ratio (as in muse_1043persistencemap).
- Samples A and B are NEVER pooled at any lag. Detector, pair and
  filter are partially confounded in Sample B and Sample A is a
  single cross-filter combination (F158 -> F062); stated wherever
  pooled values are quoted. No hardware correction is recommended
  from pooled values.
- Lag >= 4 and lag 1 are out of scope (lag 4/5 repeats exist in the
  tile-B F062 block but are not measured here).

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
- Each base row is carried to lag 2 and lag 3 (target-lag rows).
- Additional catalogue-only lag-L contamination exclusions (PR920 /
  lag2mapsdeep rules, frozen here before stamps; compact-cache
  catalogues work/muse_1043deepvar/cache/catcompact/, read-only):
  exclude a target-lag row if (a) the lag-L successor catalogue (same
  detector) has a source within 2.5 px of the predecessor pixel with
  aper02_flux > 0.005 * pred psf_flux AND aper02_flux > 10 *
  aper02_flux_err, or (b) any intervening separated-successor
  catalogue (lag 1 for lag 2; lags 1-2 for lag 3, same detector) has a
  source within 3 px passing the same flux test (a bright source on
  the pixel in an intervening successor would inject its own lag-1
  latent into lag L). Excluded rows are counted and flagged in
  targets_by_lag.csv, not dropped silently. The intervening tile-A
  same-pointing re-illumination in Sample A is the published geometry
  by design and is NOT an exclusion.
- Per-(pair, detector) displacement at lag L is >= 157 px for every
  pair-instance and detector (audit), so the >= 20 px rule is
  satisfied at both lags by construction; the lag-1 disp_px values are
  carried and the audit minima stated.

## Stamp measurement (frozen, stamps_lib.py copied verbatim from
## muse_1043persistencemap; calio.py copied from muse_1043persistencemap)
Identical to muse_1043persistencemap: L2 *_cal.asdf data+dq by HTTP
range requests (nothing written to disk); nJy/pixel = conversion *
pixel_area. For each target-lag row and for two shifted controls at
(+37,-29) and (-29,+41) px in the SAME lag-L successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) (integer
  centre; sub-pixel rounding blurs the template by <0.5 px, common to
  centre and controls);
- sky per pixel = iteratively 3-sigma-clipped MEAN (2 rounds,
  MAD-based) of ring pixels 16 <= r < 20.5 px, excluding dq!=0,
  non-finite, and pixels within 3 px of any lag-L successor catalogue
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
Identical estimators to muse_1043persistencemap, per lag:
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
Groups (never pooled across tilesamp A/B): overall per (lag, samp,
sample); per pair per lag; per (lag, samp, detector) pooled;
PR1412 AB subgroup (<15, 15-16) of primary per (lag, samp). A group
template is MEASURED only if n_valid_centre >= 15; otherwise listed
as insufficient in the coverage table.
Frozen detection rule (verbatim): DETECTED iff mean A02 > 3*sigma_boot
AND control-only A02 within 3*sigma_boot of zero. Otherwise reported
as a limit (A02 +/- sigma_boot), never a detection.
Headline amplitude = normalised A02 (fraction of pred psf_flux) of
primary Sample A at lag 2 and lag 3 (tabulated side by side, samples
never pooled, lags never pooled); raw nJy alongside. AB mix tabulated
per group.
Decay diagnostics (03d_decay.py, diagnostic only, never a headline):
median-stack A02 at lag L divided by the published
muse_1043persistencemap median-stack A02 at lag 1, per (lag, samp,
sample) overall group; and the same using PR1412 quoted lag-2
centre-median ratios (0.86 AB<15, 1.02 AB15-16) for Sample A primary
subgroups, quoted not refit. No decay law is fitted; Sample B is
never in a decay ratio. Elapsed-time brackets per lag are stated
with every ratio.

## Planted latent recovery (frozen, 04_planted.py; lag2mapsdeep levels)
On the first 3 lag-2 successor detector-images (sorted keys of the
lag-2 target rows): source stamp = empirical stamp of the brightest
target (top 60 by psf_flux in the same (succ_exp, det) group,
regardless of sample) from its PREDECESSOR image with the same
extract() slice/sky/aperture code but without the validity gate,
DQ/non-finite pixels filled 0 before scaling, expected A02
recomputed from the filled stamp (the muse_1043persistencemap
amendment mechanics, frozen here from the outset; saturated cores
fail the validity gate). Plants at pixels with no successor-catalogue
source within 30 px (compact cache), no planted neighbour within
60 px, DQ clean within r <= 5 px, >60 px from edges; recovered with
the same extract()/aperture code on the injected image.
- Frozen latent-level set: expected A02 cycling 10/20/40 nJy, 12
  plants per image, 36 total (the lag2mapsdeep lag>=2 levels: PR920
  lag-2 expectation ~0.2 x the ~64 nJy deep lag-1 template; for
  program 1043 the PR1412 lag-2/lag-1 ratios 0.86-1.02 apply only to
  the ~1.7 min lag-1 -> lag-2 step within the elapsed bracket, so
  10-40 nJy brackets a decayed-to-similar level).
- FROZEN VERDICT at latent level: PASS iff the STACK ratio (mean
  measured / mean expected over all 36 frozen plants) is in
  [0.80, 1.25] (lag2mapsdeep rationale frozen in advance: single-stamp
  A02 scatter in 66 s images exceeds a 10-40 nJy plant, so the stack
  ratio is the level-recovery statistic; the pooled median ratio and
  per-image stack ratios are reported regardless). A FAIL is reported
  as run.
- Supplementary bright set (expected A02 = 0.001/0.003/0.01/0.03 of
  the source stamp A02, 4 per image), reported separately with the
  median-ratio band [0.80, 1.25] as in muse_1043persistencemap.
- Differential diagnostic (pre-frozen here): the unplanted A02 at the
  identical pixel and (planted minus unplanted)/expected recorded
  alongside; it does not change the frozen verdict.

## Figures (frozen plan)
Fig1 maps (common colour scale, set by the Sample-A lag-2 primary
median-map peak as in the lag-1 entry): Sample-A lag-2 primary mean
(headline), lag-2 primary median, lag-2 nullpop mean, lag-3 primary
mean, lag-3 primary median, lag-3 nullpop mean, Sample-B lag-2
primary mean, Sample-B lag-3 primary mean. Fig2: per-detector A02
for lag 2 and lag 3 (Sample A primary, sat1618, nullpop; Sample B
primary) with bootstrap errors, raw top / normalised bottom;
axes clipped to the bulk with an on-figure note (full values in
tables). Fig3: pooled radial profiles by lag (Sample A primary
signal/control, Sample A lag-2 nullpop, Sample B primary per lag).

## Scope limits stated in advance
Tile-step lag-2/lag-3 geometry only (Sample A elapsed brackets above;
Sample B days); same-pointing repeats EXCLUDED as predecessor-
successor separation (the lag-2/3 successors are separated tile-step
repeats, step displacement <1 px from lag 1); lag 1 and lag >= 4 not
measured; Sample A is cross-filter (F158 -> F062) so filter
dependence is not separable; Samples A and B never pooled, lags never
pooled; predecessor peak fluence not measured (catalogue saturation
flag + psf AB, as PR920/PR1412/muse_1043persistencemap); integer-
centre rounding <0.5 px; clipped-mean ring differs from the
deep-fields median ring (stated above); per-detector groups at
n~25-50 are outlier-sensitive in the mean stack (median diagnostic
alongside); elapsed time and lag ordinal are confounded within each
sample (near-constant cadence), so lag-2/lag-3 ratios are bracket
diagnostics, not a decay law.

## Machine / deliverables / credit
1 computing worker; gate: wait while 1-min load >= 40, never start at
>= 48; nice -n 19 ionice -c3; thread env vars = 1 set before numpy
import in every script. Kurn only, no Mac compute. Own folders only:
code/muse_lag2maps1043/, work/muse_lag2maps1043/,
skydex/muse_lag2maps1043/. No git, no PR, no publication.
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons, stating
what had already been measured when the amendment was made.

Amendment 2026-12-14 (figures, presentation only, after viewing fig1):
the fig1 gridspec was copied from the 6-panel lag-1 figure (3 data
columns) but this figure has 8 panels, so the 4th panel of each row
overflowed into the colour-bar column. The grid is corrected to
4 data columns plus colour bar and fig1 is re-rendered. No statistic,
threshold or headline number changes (templates, planted and decay
tables were already complete when fig1 was viewed).
