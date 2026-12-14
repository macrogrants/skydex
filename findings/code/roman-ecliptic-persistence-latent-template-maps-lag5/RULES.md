# Ecliptic 1020/1083 persistence latent TEMPLATE MAPS at lag 5 — frozen rules

Date frozen: 2026-12-14, BEFORE any lag-5 successor-image pixel stamp
for this task is read or stacked. Exposure-header audit
(00_audit_pairs.py -> work/muse_lag5mapsecliptic/pair_audit.csv),
cached PR1417 catalogue flags, and the already-published lag-1, lag-2,
lag-3 and lag-4 template tables of muse_eclipticpersistencemap,
muse_lag2mapsecliptic and muse_lag4mapsecliptic were used only to
design the pair/target selection and the planted levels; no lag-5
successor pixel statistic of any target has been looked at for this
task.

## Novelty / dedup (checked 2026-12-14 on kurn; no lag-5 ecliptic map product found)
- muse_eclipticpersistencemap: lag 1 only, per exposure-time
  class/sample S120/S294/S307/S307Q, never pooled; excludes lag>=2.
- muse_lag2mapsecliptic (roman-ecliptic-persistence-latent-template-
  maps-lag2-lag3): lag-2/lag-3 maps, same frozen stacking method; its
  RULES scope explicitly excludes lag>=4 and lag-1 re-measurement.
- muse_lag4mapsecliptic (roman-ecliptic-persistence-latent-template-
  maps-lag4): lag-4 maps for S120/S294 only (S307/S307Q no coverage),
  same frozen stacking; its RULES scope explicitly excludes lag>=5
  ("Lag>=5 is out of scope (horizon limit, frozen here)"). This task
  is the distinct lag-5 extension that task left out.
- muse_lag4mapsdeep: lags 4-9 maps for deep fields 1049/1062/1084
  only (that product already covers lag 5 for those fields; a
  separate lag-5 deep-fields task was stopped as a duplicate on
  2026-12-14). muse_lag4mapskep / wave-49 lag5mapskep: Kepler tile
  1087 only. Wave-48/50 lag4/lag5maps* tasks for other fields (LMC,
  bulge, M13, 1061, 1007, 1043, deep, Kepler) are distinct
  fields/products. No ecliptic lag-5 map exists there.
- PR1417 muse_eclipticpersistence: forced-aperture brackets at lags
  1-3 only, no 2D template map at lag>=2, nothing at lag 5.
- Distinct deliverable: 2D lag-5 latent template maps for ecliptic
  1020/1083, PER EXPOSURE-TIME CLASS / SAMPLE, NEVER POOLED across
  samples, exposure times, or lags (S120, S294, S307, S307Q never
  pooled with each other, including the two 306.76 s samples). The
  1083 single-pointing stare (120 exposures at 303.187,-19.973, zero
  separated steps) is EXCLUDED and stated as excluded wherever the
  sample is described; no stare exposure enters any pair (the S294
  strip sample is the 1083 separated-step strip, not the stare).

## Pairs (frozen; audited from headers only, before this freeze)
Lag 5 = the 5th consecutive exposure after the predecessor in the
time-sorted program exposure sequence (work/muse_eclipticpersistence/
exposures_full.csv). Sequence check: PR1417 succ1-3 equal pred+1..3
for 71/71 recorded cases (0 mismatches). A measured
(predecessor -> lag-5 successor) pair must satisfy ALL of: same
filter as the predecessor, exposure time within 2%, cumulative
pointing-centre shift from the predecessor > 60 arcsec, elapsed dt
< 90 min, and every step gap < 15 min (the step rule of the lag-1/
lag-2/lag-4 ecliptic maps, adopted unchanged).
Audit result (pair_audit.csv):
- S120 lag 5 passes 7/7 (120.17 s; same filter; dt 18.2-18.7 min;
  cumulative shifts 33700-33945 arcsec, about 9.4 deg to the lag-5
  strip tile; step gaps at most 5.2 min).
- S294 lag 5 passes 5/5 (294.11 s; same filter; dt 27.9-28.0 min;
  cumulative shifts about 1781 arcsec; step gaps at most 5.9 min).
- S307 lag 5 passes 0/7: the lag-5 exposure is the third exposure
  of the next filter block (different filter). S307 lag 5 is NOT
  measured, stated as a coverage gap. No substitute successor is used.
- S307Q lag 5 passes 0/7: likewise the second exposure of the next
  filter block (different filter). NOT measured; coverage gap.
Lag>=6 is out of scope (horizon limit, frozen here).

## Targets (frozen)
- Predecessor target rows are exactly the ecliptic lag-1 template-map
  target list (work/muse_eclipticpersistencemap/targets_all.csv,
  read-only; 5339 rows: primary saturated AB16-18, bright saturated
  AB<16, nullpop unsaturated AB19-21), carried to lag 5 for S120 and
  S294 only (the samples with passing pairs). orig_tid is the row
  index in that lag-1 list; the correspondence with the PR1417 target
  list is reproduced by the identical frozen filter/labelling of the
  lag-1 task, asserted in 01_select.py. No target enters or leaves
  because of its lag-5 pixels.
- Catalogue-only lag-5 contamination exclusions (PR1417 rules,
  frozen here before stamps; per target):
  (a) intervening successors at lags 1-4: contam_mid1 OR
  contam_mid2 (PR1417 flags, read-only) OR a lag-3 catalogue source
  within 3 px of the predecessor pixel passing the flux test
  (aper04 > 0.005*pred_kron and aper04 > 10*aper04_err), OR the same
  test at lag 4, both computed in 01_select.py from the public L4
  catalogues before any L2 stamp is read — a bright star that sat on
  the pixel intervening would inject its own latent at this lag;
  (b) the lag-5 successor catalogue itself: a source within 2.5 px
  of the predecessor pixel on the same detector passing the same
  flux test (computed in 01_select.py likewise).
  A target whose required catalogue cannot be read is excluded as
  untestable. Excluded rows are counted and flagged per sample, not
  dropped silently. Primary/bright/nullpop definitions unchanged.

## Crowding covariates (frozen, per lag-5 successor)
Computed in 01_select.py from the lag-5 successor L4 catalogue
positions (fetched by the same remote column-read pattern as PR1417;
positions cached in work/muse_lag5mapsecliptic/catxy/): nearest
lag-5 successor catalogue distance to the centre pixel and to each
shifted pixel, count of successor catalogue sources within 16 px of
centre, symclean3_5 = all three distances > 3 px (column symclean3
in the tables, as in the lag-1/2/3/4 map tables).

## Stamp measurement (frozen, identical to the ecliptic lag-1/2/3/4 maps)
L2 *_cal.asdf data+dq read by HTTP range requests via calio (copied);
nJy/pixel = conversion * pixel_area. For each kept target at lag 5
and for two shifted controls at (+37,-29) and (-29,+41) px in the
SAME lag-5 successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) (integer
  centre; sub-pixel rounding disclosed, common to centre/controls);
- sky per pixel = iteratively 3-sigma-clipped MEAN (2 rounds,
  MAD-based) of ring pixels 16 <= r < 20.5 px, excluding dq!=0,
  non-finite, and pixels within 3 px of any lag-5 successor
  catalogue source (this task catxy cache for that image);
- dq!=0 pixels are set NaN; INVALID if it crosses the image edge,
  fewer than 100 ring pixels usable, any pixel within r <= 3 px of
  centre NaN/non-finite, or >20% of stamp pixels NaN. Centre and
  each control judged independently.

## Stacking, amplitudes and detection (frozen, 03_templates.py)
Identical estimators to the ecliptic lag-1/2/3/4 maps, for each group
defined ALWAYS within the single lag 5 and one sample — never pooled
across samples or lags:
- signal_mean = nanmean(centre) - nanmean(all valid controls): headline;
- signal_median = nanmedian(centre) - nanmedian(controls): diagnostic;
- A02 = sum over r <= 1.818 px, A04 over r <= 3.636 px; peak = max
  within r <= 2 px; radial means in [0,1),[1,2),[2,3),[3,5),[5,8),
  [8,12),[12,20) px, for mean and median;
- raw nJy maps and kron-normalised maps (raw / pred_kron) separately;
- paired diagnostic: per-target centre A02 minus mean shifted A02s,
  median over targets; centre raw median A02 tabulated;
- errors: bootstrap over targets (seed 20261214, 200 resamples; a
  resampled target carries its valid control stamps), 1-sigma on
  mean A02/A04 raw and A02 normalised.
MEASURED only if n_valid_centre >= 15. DETECTED iff ALL hold: mean
A02 > 0; mean A02 > 3 x bootstrap sigma; control-only mean A02
within 3 sigma of zero; median-stack A02 > 0; paired-median A02 > 0;
and, for overall per-sample groups, the symclean3_5 mean A02 > 0.
Groups failing any item are bracketed template limits, never detections.

## Groups and controls (frozen; mandatory)
Within lag 5 and a single sample only: overall per (sample,
mapsample); per-detector pooled within sample; per-filter pooled
within sample; per-item pooled within sample; per (filter,
detector) pooled within sample. Crowding splits for primary within
each sample: symclean3_5 vs not; successor density within 16 px
split at that sample primary median. Detector/item/filter partially
confounded within a sample (blocks of six, one filter per item),
stated wherever quoted; no hardware correction from pooled values.
S307/S307Q have no lag-5 group at all (coverage gaps above); the
1083 stare is not measured in any group.

## Decay diagnostics (frozen, in 03_templates.py; labelled diagnostic)
- Template-amplitude ratios: per (sample, mapsample), lag5/lag1 =
  lag-5 overall A02 (mean, and separately median) divided by the
  published lag-1 map A02 (work/muse_eclipticpersistencemap/
  summary.json, read-only); lag5/lag2, lag5/lag3 and lag5/lag4
  likewise against muse_lag2mapsecliptic summary.json and
  muse_lag4mapsecliptic summary.json overall values, only where
  both are measured, with n for both. Per-class ratios only; never
  a pooled decay law across classes.
- Paired per-target diagnostic: per-target paired A02 at lag 5
  divided by the lag-1 paired A02 from the published lag-1 aperture
  scalars (work/muse_eclipticpersistencemap/aperture_scalars.npz,
  read-only, orig_tid intersection), median, restricted to lag-1
  paired A02 > 30 nJy (PR920). Diagnostic only.

## Planted latent recovery (frozen, 04_planted.py)
Adopting the muse_lag2mapsdeep / muse_lag2mapsecliptic /
muse_lag4mapsecliptic frozen rationale, stated in advance: ecliptic
lag-1 primary mean A02 are 64-120 nJy, PR1417 saturated lag2/lag1 is
about 0.10-0.31, and the lag-2/lag-3/lag-4 maps give primary mean
A02 of order a few to about 10 nJy in S120 (S294 mean stacks are
outlier-dominated as run at lag 4, medians of order 7 nJy);
single-stamp A02 scatter is of order 100 nJy. A single-stamp median
ratio at 10-40 nJy plants is noise-dominated by construction; the
frozen verdict statistic is the stack ratio.
- Images: the first lag-5 successor detector-image (sorted keys) of
  each measured sample: S120 and S294 (2 images; S307/S307Q none).
- Frozen latent-level set: expected A02 cycling 10/20/40 nJy,
  6 plants per image (two cycles), 12 total, planted from empirical
  stamps (DQ/non-finite filled 0 before scaling, no validity gate on
  the source stamp; expected A02 from the same filled stamp) at
  pixels >=25 px from any successor catalogue source, >=60 px from
  edges, DQ-clean within r <= 5 px, >=60 px from each other, >=12 px
  isolation for source stamps; recovered with the same stamp code,
  plus the unplanted A02 at the identical pixel (differential
  diagnostic (planted minus unplanted)/expected).
- FROZEN VERDICT: PASS iff the pooled STACK ratio (mean measured /
  mean expected over all 12 frozen plants with valid recovery) is
  in [0.80, 1.25]. Pooled median ratio, per-sample stack ratios and
  differential medians reported alongside, as run.
- Supplementary bright set (expected A02 = 0.001/0.003/0.01/0.03 of
  the source stamp A02, 4 per image), separately, no verdict.

## Figures (frozen plan)
Fig1 maps: lag-5 primary MEAN and nullpop MEAN rows x four sample
columns (S307/S307Q panels marked no coverage), common scale set
from the primary MEDIAN maps. Fig2: per-detector primary mean A02 at
lag 5 per sample, plus crowding splits figure (Fig2b). Fig3: radial
profiles per sample. Fig4: decay diagnostic — overall primary A02
mean +/- sigma at lags 1 (published), 2 and 3 (muse_lag2mapsecliptic),
4 (muse_lag4mapsecliptic) and 5 (this task) per sample, separate
points per class, no pooled decay law fitted.

## Scope limits stated in advance
Same-filter, equal-exptime (within 2%), separated (>60 arcsec
cumulative shift) lag-5 successors only; cross-filter successors,
same-pointing repeats, lag>=6 and lag-1/2/3/4 re-measurement out of
scope; S307 and S307Q lag 5 do not exist under these criteria
(coverage gaps, no substitute exposures); the 1083 stare excluded
throughout; detector/item/filter/date/exptime partially confounded
within a sample; integer-centre rounding blurs templates by
<0.5 px; predecessor peak fluence not measured (saturation flag +
kron AB); elapsed time and lag count confounded within a sample
(dt stated per group from the audit: S120 about 18.2-18.7 min,
S294 about 27.9-28.0 min); samples/exposure-time classes never
pooled, so no single decay or fluence law is fitted across classes.
S120 lag-5 cumulative shifts are about 9.4 deg (strip geometry);
the latent is a detector-pixel effect, so separation is what
matters, stated here.

## Machine / deliverables / credit
1 computing worker; gate: wait while 1-min load >= 40, never start
at >= 48; nice -n 19 ionice -c3; thread env vars = 1 before numpy
import in every script. Kurn only, no Mac compute. Own folders only:
code/muse_lag5mapsecliptic/, work/muse_lag5mapsecliptic/,
skydex/muse_lag5mapsecliptic/. No git, no PR, no publication.
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons.
