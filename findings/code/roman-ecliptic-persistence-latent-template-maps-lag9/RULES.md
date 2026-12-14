# Ecliptic 1020/1083 persistence latent TEMPLATE MAPS at lag 9 — frozen rules

Date frozen: 2026-12-14 (kurn clock, before any lag-9 successor-image
pixel stamp for this task is read or stacked, and before any lag-9
catalogue contamination flag is computed). Exposure-header audit
(00_audit_pairs.py -> work/muse_lag9mapsecliptic/pair_audit.csv),
cached PR1417 catalogue flags, and the already-published lag-1 to
lag-8 template tables of muse_eclipticpersistencemap,
muse_lag2mapsecliptic, muse_lag4mapsecliptic, muse_lag5mapsecliptic,
muse_lag6mapsecliptic, muse_lag7mapsecliptic and
muse_lag8mapsecliptic were used only to design the pair/target
selection and the planted levels; no lag-9 successor pixel statistic
of any target has been looked at for this task.

## Novelty / dedup (checked 2026-12-14 on kurn; no lag-9 ecliptic map product found)
- muse_eclipticpersistencemap: lag 1 only, per exposure-time
  class/sample S120/S294/S307/S307Q, never pooled; excludes lag>=2.
- muse_lag2mapsecliptic (roman-ecliptic-persistence-latent-template-
  maps-lag2-lag3): lag-2/lag-3 maps, same frozen stacking method; its
  RULES scope explicitly excludes lag>=4 and lag-1 re-measurement.
- muse_lag4mapsecliptic (roman-ecliptic-persistence-latent-template-
  maps-lag4): lag-4 maps for S120/S294 only (S307/S307Q no coverage),
  same frozen stacking; excludes lag>=5.
- muse_lag5mapsecliptic (roman-ecliptic-persistence-latent-template-
  maps-lag5): lag-5 maps for S120/S294 only, same frozen stacking;
  excludes lag>=6.
- muse_lag6mapsecliptic (roman-ecliptic-persistence-latent-template-
  maps-lag6): lag-6 maps for S120/S294 only, same frozen stacking;
  horizon lag 6 only.
- muse_lag7mapsecliptic (roman-ecliptic-persistence-latent-template-
  maps-lag7): lag-7 maps for S120/S294 only, same frozen stacking;
  S307/S307Q lag-7 gaps. Read-only decay reference here.
- muse_lag8mapsecliptic (roman-ecliptic-persistence-latent-template-
  maps-lag8): lag-8 maps for S120/S294 only, same frozen stacking;
  S307/S307Q lag-8 gaps. Read-only decay reference here. This task
  is the distinct lag-9 extension.
- muse_lag4mapsdeep: lags 4-9 maps for deep fields 1049/1062/1084
  only. Kepler/1061/LMC/bulge/M13/1007/1043 lag-4 to lag-9 tasks are
  disjoint programs/fields. No ecliptic lag-9 map exists there.
- PR1417 muse_eclipticpersistence: forced-aperture brackets at lags
  1-3 only, no 2D template map at lag>=2, nothing at lag 9.
- Skydex index on kurn (work/skydex_index/findings.csv) grep for
  ecliptic lag-9: no hits; skydex_repo/findings grep lag9 ecliptic:
  no hits; progress-muse.md: only the wave-56 launch line for this
  task. Own folders code/muse_lag9mapsecliptic,
  work/muse_lag9mapsecliptic, skydex/muse_lag9mapsecliptic did not
  exist before this task. If an ecliptic lag-9 map product appears
  in a later folder this task stops and says so.
- Distinct deliverable: 2D lag-9 latent template maps for ecliptic
  1020/1083, PER EXPOSURE-TIME CLASS / SAMPLE, NEVER POOLED across
  samples, exposure times, or lags (S120, S294, S307, S307Q never
  pooled with each other, including the two 306.76 s samples). The
  1083 single-pointing stare (120 exposures at 303.187,-19.973, zero
  separated steps) is EXCLUDED and stated as excluded wherever the
  sample is described; no stare exposure enters any pair (the S294
  strip sample is the 1083 separated-step strip, not the stare).

## Pairs (frozen; audited from headers only, before this freeze)
Lag 9 = the 9th consecutive exposure after the predecessor in the
time-sorted program exposure sequence (work/muse_eclipticpersistence/
exposures_full.csv). Sequence check: PR1417 succ1-3 equal pred+1..3
for 71/71 recorded cases (0 mismatches). A measured
(predecessor -> lag-9 successor) pair must satisfy ALL of: same
filter as the predecessor, exposure time within 2%, cumulative
pointing-centre shift from the predecessor > 60 arcsec, elapsed dt
< 90 min, and every step gap < 15 min (the step rule of the lag-1/
lag-2/lag-3/lag-4/lag-5/lag-6/lag-7/lag-8 ecliptic maps, adopted
unchanged).
Audit result (pair_audit.csv):
- S120 lag 9 passes 7/7 (120.17387 s; same filter; dt 33.6-34.6 min;
  cumulative shifts 67487-67731 arcsec, about 18.8 deg to the lag-9
  strip tile; step gaps at most 5.71 min).
- S294 lag 9 passes 5/5 (294.10974 s; same filter; dt 50.50-50.61 min;
  cumulative shifts about 4243 arcsec; step gaps at most 5.86 min).
- S307 lag 9 passes 0/7: the lag-9 exposure is in a different filter
  block (the block two blocks on). S307 lag 9 is NOT measured, stated
  as a coverage gap. No substitute successor is used.
- S307Q lag 9 passes 0/7: the lag-9 exposure is in a different filter
  block (the block two blocks on). NOT measured; coverage gap.
Lag>=10 is out of scope (horizon limit, frozen here). Lags 1-8 are
not measured in this task (see dedup above).

## Targets (frozen)
- Predecessor target rows are exactly the ecliptic lag-1 template-map
  target list (work/muse_eclipticpersistencemap/targets_all.csv,
  read-only; 5339 rows: primary saturated AB16-18, bright saturated
  AB<16, nullpop unsaturated AB19-21), carried to lag 9 for S120 and
  S294 only (the samples with passing pairs). orig_tid is the row
  index in that lag-1 list; the correspondence with the PR1417 target
  list is reproduced by the identical frozen filter/labelling of the
  lag-1 task, asserted in 01_select.py. No target enters or leaves
  because of its lag-9 pixels.
- Catalogue-only lag-9 contamination exclusions (PR1417 rules,
  frozen here before stamps; per target):
  (a) intervening successors at lags 1-8: contam_mid1 OR
  contam_mid2 (PR1417 flags, read-only) OR a computed catalogue
  source within 3 px of the predecessor pixel passing the flux test
  (aper04 > 0.005*pred_kron and aper04 > 10*aper04_err) at lags 3, 4,
  5, 6, 7 and 8, computed in 01_select.py from the public L4 catalogues
  before any L2 stamp is read — a bright star that sat on the pixel
  intervening would inject its own latent at this lag;
  (b) the lag-9 successor catalogue itself: a source within 2.5 px
  of the predecessor pixel on the same detector passing the same
  flux test (computed in 01_select.py likewise).
  A target whose required catalogue cannot be read is excluded as
  untestable (counted). Excluded rows are counted and flagged per
  sample, not dropped silently. Primary/bright/nullpop definitions
  unchanged.

## Crowding covariates (frozen, per lag-9 successor)
Computed in 01_select.py from the lag-9 successor L4 catalogue
positions (fetched by the same remote column-read pattern as PR1417;
positions cached in work/muse_lag9mapsecliptic/catxy/): nearest
lag-9 successor catalogue distance to the centre pixel and to each
shifted pixel, count of successor catalogue sources within 16 px of
centre, symclean3_9 = all three distances > 3 px (column symclean3
in the tables, as in the lag-1/2/3/4/5/6/7/8 map tables).

## Stamp measurement (frozen, identical to the ecliptic lag-1/2/3/4/5/6/7/8 maps)
L2 *_cal.asdf data+dq read by HTTP range requests via calio (copied);
nJy/pixel = conversion * pixel_area. For each kept target at lag 9
and for two shifted controls at (+37,-29) and (-29,+41) px in the
SAME lag-9 successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) (integer
  centre; sub-pixel rounding disclosed, common to centre/controls);
- sky per pixel = iteratively 3-sigma-clipped MEAN (2 rounds,
  MAD-based) of ring pixels 16 <= r < 20.5 px, excluding dq!=0,
  non-finite, and pixels within 3 px of any lag-9 successor
  catalogue source (this task catxy cache for that image);
- dq!=0 pixels are set NaN; INVALID if it crosses the image edge,
  fewer than 100 ring pixels usable, any pixel within r <= 3 px of
  centre NaN/non-finite, or >20% of stamp pixels NaN. Centre and
  each control judged independently.

## Stacking, amplitudes and detection (frozen, 03_templates.py)
Identical estimators to the ecliptic lag-1/2/3/4/5/6/7/8 maps, for each
group defined ALWAYS within the single lag 9 and one sample — never
pooled across samples or lags:
- signal_mean = nanmean(centre) - nanmean(all valid controls): headline;
- signal_median = nanmedian(centre) - nanmedian(controls): diagnostic;
- A02 = sum over r <= 1.818 px, A04 over r <= 3.636 px; peak = max
  within r <= 2 px; radial means in [0,1),[1,2),[2,3),[3,5),[5,8),
  [8,12),[12,20) px, for mean and median;
- raw nJy maps and kron-normalised maps (raw / pred_kron) separately;
- paired diagnostic: per-target centre A02 minus mean shifted A02s,
  median over targets; centre raw median A02 tabulated;
- errors: bootstrap over targets (seed 20261214+lag*7919+n_group as
  in muse_lag6mapsecliptic/muse_lag7mapsecliptic/muse_lag8mapsecliptic,
  200 resamples; a resampled target carries its valid control stamps),
  1-sigma on mean A02/A04 raw and A02 normalised.
MEASURED only if n_valid_centre >= 15. DETECTED iff ALL hold: mean
A02 > 0; mean A02 > 3 x bootstrap sigma; control-only mean A02
within 3 sigma of zero; median-stack A02 > 0; paired-median A02 > 0;
and, for overall per-sample groups, the symclean3_9 mean A02 > 0.
Groups failing any item are bracketed template limits, never detections.

## Groups and controls (frozen; mandatory)
Within lag 9 and a single sample only: overall per (sample,
mapsample); per-detector pooled within sample; per-filter pooled
within sample; per-item pooled within sample; per (filter,
detector) pooled within sample. Crowding splits for primary within
each sample: symclean3_9 vs not; successor density within 16 px
split at that sample primary median. Detector/item/filter partially
confounded within a sample (blocks of six, one filter per item),
stated wherever quoted; no hardware correction from pooled values.
S307/S307Q have no lag-9 group at all (coverage gaps above); the
1083 stare is not measured in any group.

## Decay diagnostics (frozen, in 03_templates.py; labelled diagnostic)
- Template-amplitude ratios: per (sample, mapsample), lag9/lag1 =
  lag-9 overall A02 (mean, and separately median) divided by the
  published lag-1 map A02 (work/muse_eclipticpersistencemap/
  summary.json, read-only); lag9/lag2, lag9/lag3, lag9/lag4,
  lag9/lag5, lag9/lag6, lag9/lag7 and lag9/lag8 likewise against
  muse_lag2mapsecliptic, muse_lag4mapsecliptic, muse_lag5mapsecliptic,
  muse_lag6mapsecliptic, muse_lag7mapsecliptic and
  muse_lag8mapsecliptic summary.json overall values, only where both
  are measured, with n for both. Per-class ratios only; never a
  pooled decay law across classes.
- Paired per-target diagnostic: per-target paired A02 at lag 9
  divided by the lag-1 paired A02 from the published lag-1 aperture
  scalars (work/muse_eclipticpersistencemap/aperture_scalars.npz,
  read-only, orig_tid intersection), median, restricted to lag-1
  paired A02 > 30 nJy (PR920). Diagnostic only.

## Planted latent recovery (frozen, 04_planted.py)
Adopting the muse_lag2mapsecliptic / muse_lag4mapsecliptic /
muse_lag5mapsecliptic / muse_lag6mapsecliptic / muse_lag7mapsecliptic /
muse_lag8mapsecliptic frozen rationale, stated in advance: ecliptic
lag-1 primary mean A02 are 64-120 nJy, PR1417 saturated lag2/lag1 is
about 0.10-0.31, and the lag-2 to lag-8 maps give primary mean A02 of
order a few nJy or less in S120 (S294 mean stacks are outlier-dominated
as run at some earlier lags, medians of order a few nJy); single-stamp
A02 scatter is of order 100 nJy. A single-stamp median ratio at
10-40 nJy plants is noise-dominated by construction; the frozen
verdict statistic is the stack ratio.
- Images: the first lag-9 successor detector-image (sorted keys) of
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
Fig1 maps: lag-9 primary MEAN and nullpop MEAN rows x four sample
columns (S307/S307Q panels marked no coverage), common scale set
from the primary MEDIAN maps. Fig2: per-detector primary mean A02 at
lag 9 per sample, plus crowding splits figure (Fig2b). Fig3: radial
profiles per sample. Fig4: decay diagnostic — overall primary A02
mean +/- sigma at lags 1 (published), 2 and 3 (muse_lag2mapsecliptic),
4 (muse_lag4mapsecliptic), 5 (muse_lag5mapsecliptic), 6
(muse_lag6mapsecliptic), 7 (muse_lag7mapsecliptic), 8
(muse_lag8mapsecliptic) and 9 (this task) per sample, separate
points per class, no pooled decay law fitted.

## Scope limits stated in advance
Same-filter, equal-exptime (within 2%), separated (>60 arcsec
cumulative shift) lag-9 successors only; cross-filter successors,
same-pointing repeats, lag>=10, and lag-1/2/3/4/5/6/7/8
re-measurement out of scope; S307 and S307Q lag 9 do not exist under
these criteria (coverage gaps, no substitute exposures); the 1083
stare excluded throughout; detector/item/filter/date/exptime
partially confounded within a sample; integer-centre rounding blurs
templates by <0.5 px; predecessor peak fluence not measured
(saturation flag + kron AB); elapsed time and lag count confounded
within a sample (dt stated per group from the audit: S120 about
33.6-34.6 min, S294 about 50.5-50.6 min); eight intervening exposures
can contribute their own latents to the same pixel (guarded by the
frozen intervening-catalogue exclusions at lags 1-8, but not by any
pixel-level separation); samples/exposure-time classes never pooled,
so no single decay or fluence law is fitted across classes.
S120 lag-9 cumulative shifts are about 18.8 deg (strip geometry);
the latent is a detector-pixel effect, so separation is what
matters, stated here.

## Machine / deliverables / credit
1 computing worker; gate: wait while 1-min load >= 40, never start
at >= 48; nice -n 19 ionice -c3; thread env vars = 1 before numpy
import in every script. Kurn only, no Mac compute. Own folders only:
code/muse_lag9mapsecliptic/, work/muse_lag9mapsecliptic/,
skydex/muse_lag9mapsecliptic/. No git, no PR, no publication.
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons.
Amendments: none at freezing time.
