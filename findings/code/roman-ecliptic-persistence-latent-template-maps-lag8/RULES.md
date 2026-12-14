# Ecliptic 1020/1083 persistence latent TEMPLATE MAPS at lag 8 — frozen rules

Date frozen: 2026-12-14, BEFORE any lag-8 successor-image pixel stamp
for this task is read or stacked, and before any lag-8 catalogue
contamination flag is computed. Exposure-header audit
(00_audit_pairs.py -> work/muse_lag8mapsecliptic/pair_audit.csv),
cached PR1417 catalogue flags, and the already-published lag-1 to
lag-6 template tables of muse_eclipticpersistencemap,
muse_lag2mapsecliptic, muse_lag4mapsecliptic, muse_lag5mapsecliptic
and muse_lag6mapsecliptic were used only to design the pair/target
selection and the planted levels; no lag-8 successor pixel statistic
of any target has been looked at for this task.

## Novelty / dedup (checked 2026-12-14 on kurn; no lag-8 ecliptic map product found)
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
  maps-lag6, PR1606 batch23): lag-6 maps for S120/S294 only, same
  frozen stacking; horizon lag 6 only. This task is the distinct
  lag-8 extension. (Its on-disk RULES.md is a mismatched copy of the
  lag6maps1061 rules; its HANDOFF/code/summary are the ecliptic
  lag-6 method used here, and that file fault is noted in this
  task's HANDOFF, not inherited.)
- Lag-7 ecliptic: NO product exists on kurn at this freeze — no
  code/work/skydex muse_lag7mapsecliptic folder and no lag-7
  ecliptic entry in skydex_repo/findings (wave-52 launch line in
  progress-muse.md only). Lag-7 ecliptic is therefore NOT re-stamped
  here and no lag8/lag7 ratio is computed; lag-7 other-field tasks
  (muse_lag7mapskep etc.) are disjoint fields and were read only for
  the identical intervening-exclusion mechanics.
- muse_lag4mapsdeep: lags 4-9 maps for deep fields 1049/1062/1084
  only. Kepler/1061/LMC/bulge/M13/1007/1043 lag-4 to lag-8 tasks are
  disjoint programs/fields. No ecliptic lag-8 map exists there.
- PR1417 muse_eclipticpersistence: forced-aperture brackets at lags
  1-3 only, no 2D template map at lag>=2, nothing at lag 8.
- Distinct deliverable: 2D lag-8 latent template maps for ecliptic
  1020/1083, PER EXPOSURE-TIME CLASS / SAMPLE, NEVER POOLED across
  samples, exposure times, or lags (S120, S294, S307, S307Q never
  pooled with each other, including the two 306.76 s samples). The
  1083 single-pointing stare (120 exposures at 303.187,-19.973, zero
  separated steps) is EXCLUDED and stated as excluded wherever the
  sample is described; no stare exposure enters any pair (the S294
  strip sample is the 1083 separated-step strip, not the stare).
- Own folders code/muse_lag8mapsecliptic, work/muse_lag8mapsecliptic,
  skydex/muse_lag8mapsecliptic did not exist before this task.
  If an ecliptic lag-8 (or lag-7) map product appears in a later
  folder this task stops and says so.

## Pairs (frozen; audited from headers only, before this freeze)
Lag 8 = the 8th consecutive exposure after the predecessor in the
time-sorted program exposure sequence (work/muse_eclipticpersistence/
exposures_full.csv). Sequence check: PR1417 succ1-3 equal pred+1..3
for 71/71 recorded cases (0 mismatches). A measured
(predecessor -> lag-8 successor) pair must satisfy ALL of: same
filter as the predecessor, exposure time within 2%, cumulative
pointing-centre shift from the predecessor > 60 arcsec, elapsed dt
< 90 min, and every step gap < 15 min (the step rule of the lag-1/
lag-2/lag-3/lag-4/lag-5/lag-6 ecliptic maps, adopted unchanged).
Audit result (pair_audit.csv):
- S120 lag 8 passes 7/7 (120.17 s; same filter; dt 30.7-31.8 min;
  cumulative shifts 67635 arcsec, about 18.8 deg to the lag-8 strip
  tile; step gaps at most 5.7 min).
- S294 lag 8 passes 5/5 (294.11 s; same filter; dt 44.8 min;
  cumulative shifts about 3181 arcsec; step gaps at most 5.9 min).
- S307 lag 8 passes 0/7: the lag-8 exposure is the second exposure
  of the filter block two blocks on (different filter). S307 lag 8
  is NOT measured, stated as a coverage gap. No substitute successor
  is used.
- S307Q lag 8 passes 0/7: the lag-8 exposure is the first exposure
  of the filter block two blocks on (different filter). NOT
  measured; coverage gap.
Lag>=9 is out of scope (horizon limit, frozen here). Lag 7 is not
measured in this task (see dedup above).

## Targets (frozen)
- Predecessor target rows are exactly the ecliptic lag-1 template-map
  target list (work/muse_eclipticpersistencemap/targets_all.csv,
  read-only; 5339 rows: primary saturated AB16-18, bright saturated
  AB<16, nullpop unsaturated AB19-21), carried to lag 8 for S120 and
  S294 only (the samples with passing pairs). orig_tid is the row
  index in that lag-1 list; the correspondence with the PR1417 target
  list is reproduced by the identical frozen filter/labelling of the
  lag-1 task, asserted in 01_select.py. No target enters or leaves
  because of its lag-8 pixels.
- Catalogue-only lag-8 contamination exclusions (PR1417 rules,
  frozen here before stamps; per target):
  (a) intervening successors at lags 1-7: contam_mid1 OR
  contam_mid2 (PR1417 flags, read-only) OR a computed catalogue
  source within 3 px of the predecessor pixel passing the flux test
  (aper04 > 0.005*pred_kron and aper04 > 10*aper04_err) at lags 3, 4,
  5, 6 and 7, computed in 01_select.py from the public L4 catalogues
  before any L2 stamp is read — a bright star that sat on the pixel
  intervening would inject its own latent at this lag;
  (b) the lag-8 successor catalogue itself: a source within 2.5 px
  of the predecessor pixel on the same detector passing the same
  flux test (computed in 01_select.py likewise).
  A target whose required catalogue cannot be read is excluded as
  untestable (counted). Excluded rows are counted and flagged per
  sample, not dropped silently. Primary/bright/nullpop definitions
  unchanged.

## Crowding covariates (frozen, per lag-8 successor)
Computed in 01_select.py from the lag-8 successor L4 catalogue
positions (fetched by the same remote column-read pattern as PR1417;
positions cached in work/muse_lag8mapsecliptic/catxy/): nearest
lag-8 successor catalogue distance to the centre pixel and to each
shifted pixel, count of successor catalogue sources within 16 px of
centre, symclean3_8 = all three distances > 3 px (column symclean3
in the tables, as in the lag-1/2/3/4/5/6 map tables).

## Stamp measurement (frozen, identical to the ecliptic lag-1/2/3/4/5/6 maps)
L2 *_cal.asdf data+dq read by HTTP range requests via calio (copied);
nJy/pixel = conversion * pixel_area. For each kept target at lag 8
and for two shifted controls at (+37,-29) and (-29,+41) px in the
SAME lag-8 successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) (integer
  centre; sub-pixel rounding disclosed, common to centre/controls);
- sky per pixel = iteratively 3-sigma-clipped MEAN (2 rounds,
  MAD-based) of ring pixels 16 <= r < 20.5 px, excluding dq!=0,
  non-finite, and pixels within 3 px of any lag-8 successor
  catalogue source (this task catxy cache for that image);
- dq!=0 pixels are set NaN; INVALID if it crosses the image edge,
  fewer than 100 ring pixels usable, any pixel within r <= 3 px of
  centre NaN/non-finite, or >20% of stamp pixels NaN. Centre and
  each control judged independently.

## Stacking, amplitudes and detection (frozen, 03_templates.py)
Identical estimators to the ecliptic lag-1/2/3/4/5/6 maps, for each
group defined ALWAYS within the single lag 8 and one sample — never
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
  in muse_lag6mapsecliptic, 200 resamples; a resampled target carries
  its valid control stamps), 1-sigma on mean A02/A04 raw and A02
  normalised.
MEASURED only if n_valid_centre >= 15. DETECTED iff ALL hold: mean
A02 > 0; mean A02 > 3 x bootstrap sigma; control-only mean A02
within 3 sigma of zero; median-stack A02 > 0; paired-median A02 > 0;
and, for overall per-sample groups, the symclean3_8 mean A02 > 0.
Groups failing any item are bracketed template limits, never detections.

## Groups and controls (frozen; mandatory)
Within lag 8 and a single sample only: overall per (sample,
mapsample); per-detector pooled within sample; per-filter pooled
within sample; per-item pooled within sample; per (filter,
detector) pooled within sample. Crowding splits for primary within
each sample: symclean3_8 vs not; successor density within 16 px
split at that sample primary median. Detector/item/filter partially
confounded within a sample (blocks of six, one filter per item),
stated wherever quoted; no hardware correction from pooled values.
S307/S307Q have no lag-8 group at all (coverage gaps above); the
1083 stare is not measured in any group.

## Decay diagnostics (frozen, in 03_templates.py; labelled diagnostic)
- Template-amplitude ratios: per (sample, mapsample), lag8/lag1 =
  lag-8 overall A02 (mean, and separately median) divided by the
  published lag-1 map A02 (work/muse_eclipticpersistencemap/
  summary.json, read-only); lag8/lag2, lag8/lag3, lag8/lag4,
  lag8/lag5 and lag8/lag6 likewise against muse_lag2mapsecliptic,
  muse_lag4mapsecliptic, muse_lag5mapsecliptic and
  muse_lag6mapsecliptic summary.json overall values, only where both
  are measured, with n for both. Lag8/lag7 is NOT computed (no lag-7
  ecliptic product exists at this freeze; stated, not filled).
  Per-class ratios only; never a pooled decay law across classes.
- Paired per-target diagnostic: per-target paired A02 at lag 8
  divided by the lag-1 paired A02 from the published lag-1 aperture
  scalars (work/muse_eclipticpersistencemap/aperture_scalars.npz,
  read-only, orig_tid intersection), median, restricted to lag-1
  paired A02 > 30 nJy (PR920). Diagnostic only.

## Planted latent recovery (frozen, 04_planted.py)
Adopting the muse_lag2mapsecliptic / muse_lag4mapsecliptic /
muse_lag5mapsecliptic / muse_lag6mapsecliptic frozen rationale,
stated in advance: ecliptic lag-1 primary mean A02 are 64-120 nJy,
PR1417 saturated lag2/lag1 is about 0.10-0.31, and the lag-2 to
lag-6 maps give primary mean A02 of order a few nJy or less in S120
(S294 mean stacks are outlier-dominated as run at lags 4-6, medians
of order a few nJy); single-stamp A02 scatter is of order 100 nJy.
A single-stamp median ratio at 10-40 nJy plants is noise-dominated
by construction; the frozen verdict statistic is the stack ratio.
- Images: the first lag-8 successor detector-image (sorted keys) of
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
Fig1 maps: lag-8 primary MEAN and nullpop MEAN rows x four sample
columns (S307/S307Q panels marked no coverage), common scale set
from the primary MEDIAN maps. Fig2: per-detector primary mean A02 at
lag 8 per sample, plus crowding splits figure (Fig2b). Fig3: radial
profiles per sample. Fig4: decay diagnostic — overall primary A02
mean +/- sigma at lags 1 (published), 2 and 3 (muse_lag2mapsecliptic),
4 (muse_lag4mapsecliptic), 5 (muse_lag5mapsecliptic), 6
(muse_lag6mapsecliptic) and 8 (this task) per sample, separate
points per class, no pooled decay law fitted; lag 7 absent (no
product) and the x-axis break stated in the caption.

## Scope limits stated in advance
Same-filter, equal-exptime (within 2%), separated (>60 arcsec
cumulative shift) lag-8 successors only; cross-filter successors,
same-pointing repeats, lag>=9, lag-7 and lag-1/2/3/4/5/6
re-measurement out of scope; S307 and S307Q lag 8 do not exist under
these criteria (coverage gaps, no substitute exposures); the 1083
stare excluded throughout; detector/item/filter/date/exptime
partially confounded within a sample; integer-centre rounding blurs
templates by <0.5 px; predecessor peak fluence not measured
(saturation flag + kron AB); elapsed time and lag count confounded
within a sample (dt stated per group from the audit: S120 about
30.7-31.8 min, S294 about 44.8 min); seven intervening exposures can
contribute their own latents to the same pixel (guarded by the
frozen intervening-catalogue exclusions at lags 1-7, but not by any
pixel-level separation); samples/exposure-time classes never pooled,
so no single decay or fluence law is fitted across classes.
S120 lag-8 cumulative shifts are about 18.8 deg (strip geometry);
the latent is a detector-pixel effect, so separation is what
matters, stated here.

## Machine / deliverables / credit
1 computing worker; gate: wait while 1-min load >= 40, never start
at >= 48; nice -n 19 ionice -c3; thread env vars = 1 before numpy
import in every script. Kurn only, no Mac compute. Own folders only:
code/muse_lag8mapsecliptic/, work/muse_lag8mapsecliptic/,
skydex/muse_lag8mapsecliptic/. No git, no PR, no publication.
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons.
Amendments: none at freezing time.
Amendment 2026-12-14 (presentation only, after the counts were seen; no
threshold, cut, target or stamp changed): the entry generator adds one
sentence stating that the single passing subgroup (1 of 155 measured
groups; no overall per-sample group passes) is reported as run and is
not claimed as a detection population. The frozen detection rule and
its tabulated pass/fail outcome are unchanged.
