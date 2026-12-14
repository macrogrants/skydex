# Ecliptic 1020/1083 persistence latent TEMPLATE MAPS at lag 7 — frozen rules

Date frozen: 2026-12-14, BEFORE any lag-7 successor-image pixel stamp
for this task is read or stacked, and before any lag-7 catalogue
contamination flag is computed. Exposure-header audit
(00_audit_pairs.py -> work/muse_lag7mapsecliptic/pair_audit.csv,
headers only, run before this freeze), cached PR1417 catalogue flags,
and the published lag-1, lag-2, lag-3, lag-4, lag-5 and lag-6 template
tables of muse_eclipticpersistencemap, muse_lag2mapsecliptic,
muse_lag4mapsecliptic, muse_lag5mapsecliptic and
muse_lag6mapsecliptic were used only to design the pair/target
selection and the planted levels; no lag-7 successor pixel statistic
of any target has been looked at for this task. Code copied from
muse_lag6mapsecliptic (read-only) into this folder and adapted
lag 6 -> lag 7 (provenance: stacking/gate code identical in structure;
thresholds identical numbers; sole structural additions are the lag-6
intervening catalogue test and the lag-6 quoted decay reference,
mechanics only, recorded here before measurement).

## Novelty / dedup (checked 2026-12-14 on kurn; no lag-7 ecliptic map product found)
- muse_eclipticpersistencemap: lag 1 only, per exposure-time
  class/sample S120/S294/S307/S307Q, never pooled; excludes lag>=2.
- muse_lag2mapsecliptic (roman-ecliptic-persistence-latent-template-
  maps-lag2-lag3): lag-2/lag-3 maps, same frozen stacking; excludes
  lag>=4 and lag-1 re-measurement.
- muse_lag4mapsecliptic (...-lag4): lag-4 maps for S120/S294 only;
  excludes lag>=5.
- muse_lag5mapsecliptic (...-lag5): lag-5 maps for S120/S294 only;
  excludes lag>=6 ("horizon limit, frozen here").
- muse_lag6mapsecliptic (roman-ecliptic-persistence-latent-template-
  maps-lag6, published batch23 PR1606): lag-6 maps for S120/S294
  only (S307/S307Q lag-6 gaps 0/7); states lag>=7 out of scope.
  This task is the distinct lag-7 extension that task left out.
- muse_lag4mapsdeep: lags 4-9 for deep fields 1049/1062/1084 only.
  Kepler/LMC/bulge/M13/1061/1007/1043 lag-7 tasks are distinct
  fields/products. Own folders code/work/skydex/
  muse_lag7mapsecliptic did not exist before this task; no lag-7
  ecliptic product found in muse_* folders, Skydex findings listing,
  or progress-muse.md at check time. If one appears, stop and say so.
- PR1417 muse_eclipticpersistence: forced-aperture brackets at lags
  1-3 only, no 2D template map at lag>=2, nothing at lag 7.
- Distinct deliverable: 2D lag-7 latent template maps for ecliptic
  1020/1083, PER EXPOSURE-TIME CLASS / SAMPLE, NEVER POOLED across
  samples, exposure times, or lags (S120, S294, S307, S307Q never
  pooled with each other, including the two 306.76 s samples). The
  1083 single-pointing stare (120 exposures, zero separated steps)
  is EXCLUDED throughout; no stare exposure enters any pair (the
  S294 strip sample is the 1083 separated-step strip, not the stare).

## Pairs (frozen; audited from headers only, before this freeze)
Lag 7 = the 7th consecutive exposure after the predecessor in the
time-sorted program exposure sequence (work/muse_eclipticpersistence/
exposures_full.csv). Sequence check: PR1417 succ1-3 equal pred+1..3
for 71/71 recorded cases (0 mismatches). A measured
(predecessor -> lag-7 successor) pair must satisfy ALL of: same
filter as the predecessor, exposure time within 2%, cumulative
pointing-centre shift from the predecessor > 60 arcsec, elapsed dt
< 90 min, and every step gap < 15 min (identical to lag-1..6 ecliptic
maps).
Audit result (pair_audit.csv):
- S120 lag 7 passes 7/7 (120.17 s; same filter; dt 25.9-26.3 min;
  cumulative shifts 50599-50844 arcsec, about 14.1 deg; step gaps
  at most 5.14 min).
- S294 lag 7 passes 5/5 (294.11 s; same filter; dt 39.17-39.33 min;
  cumulative shifts about 3001 arcsec; step gaps at most 5.86 min).
- S307 lag 7 passes 0/7: the lag-7 exposure is in a later filter
  block (different filter). NOT measured; coverage gap.
- S307Q lag 7 passes 0/7: likewise the fourth exposure of the next
  filter block (different filter). NOT measured; coverage gap.
Lag>=8 is out of scope (horizon limit, frozen here).

## Targets (frozen)
- Predecessor target rows are exactly the ecliptic lag-1 template-map
  target list (work/muse_eclipticpersistencemap/targets_all.csv
  read-only via the reproduced PR1417 filter in 01_select.py; 5339
  rows: primary saturated AB16-18, bright saturated AB<16, nullpop
  unsaturated AB19-21), carried to lag 7 for S120 and S294 only (the
  samples with passing pairs; 2535 rows before exclusions, as at
  lags 5-6). orig_tid is the row index in that lag-1 list. No target
  enters or leaves because of its lag-7 pixels.
- Catalogue-only lag-7 contamination exclusions (PR1417 rules,
  frozen here before stamps; per target):
  (a) intervening successors at lags 1-6: contam_mid1 OR contam_mid2
  (PR1417 flags, read-only) OR a computed catalogue source within
  3 px of the predecessor pixel passing the flux test (aper04 >
  0.005*pred_kron and aper04 > 10*aper04_err) at lag 3, lag 4, lag 5
  and lag 6 (the lag-6 test is the one structural addition vs the
  lag-6 task, mechanics only), all computed in 01_select.py from the
  public L4 catalogues before any L2 stamp is read;
  (b) the lag-7 successor catalogue itself: a source within 2.5 px
  of the predecessor pixel on the same detector passing the same
  flux test.
  A target whose required catalogue cannot be read is excluded as
  untestable. Excluded rows are counted and flagged per sample, not
  dropped silently. Primary/bright/nullpop definitions unchanged.

## Crowding covariates (frozen, per lag-7 successor)
Computed in 01_select.py from the lag-7 successor L4 catalogue
positions (cached in work/muse_lag7mapsecliptic/catxy/): nearest
successor distance to centre and each shifted pixel, count within
16 px, symclean3_7 = all three distances > 3 px (column symclean3).

## Stamp measurement (frozen, identical to ecliptic lag-1..6 maps)
L2 *_cal.asdf data+dq read by HTTP range requests via calio (copied);
nJy/pixel = conversion * pixel_area. For each kept target at lag 7
and two shifted controls at (+37,-29) and (-29,+41) px in the SAME
lag-7 successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5));
- sky = iteratively 3-sigma-clipped MEAN (2 rounds, MAD-based) of
  ring pixels 16 <= r < 20.5 px, excluding dq!=0, non-finite, and
  pixels within 3 px of any lag-7 successor catalogue source;
- dq!=0 -> NaN; INVALID if it crosses the image edge, fewer than
  100 ring pixels usable, any pixel within r <= 3 px NaN/non-finite,
  or >20% of stamp pixels NaN. Centre/controls judged independently.

## Stacking, amplitudes and detection (frozen; 03_templates.py)
Identical estimators to lag-1..6 maps, within single lag 7 and one
sample — never pooled across samples or lags:
- signal_mean = nanmean(centre) - nanmean(all valid controls): headline;
- signal_median = nanmedian(centre) - nanmedian(controls): diagnostic;
- A02 = sum r <= 1.818 px, A04 r <= 3.636 px; peak max within r <= 2 px;
  radial means [0,1),[1,2),[2,3),[3,5),[5,8),[8,12),[12,20) px;
- raw nJy and kron-normalised maps separately;
- paired diagnostic: per-target centre A02 minus mean shifted A02s,
  median over targets; centre raw median A02 tabulated;
- bootstrap over targets (seed 20261214+lag*7919+n_group as lag-6,
  200 resamples), 1-sigma on mean A02/A04 raw and A02 normalised.
MEASURED only if n_valid_centre >= 15. DETECTED iff ALL hold: mean
A02 > 0; mean A02 > 3 x bootstrap sigma; control-only mean A02
within 3 sigma of zero; median-stack A02 > 0; paired-median A02 > 0;
and, for overall per-sample groups, symclean3_7 mean A02 > 0.
Groups failing any item are bracketed template limits.

## Groups and controls (frozen)
Within lag 7 and a single sample only: overall per (sample,
mapsample); per-detector, per-filter, per-item, per-(filter,detector)
pooled within sample. Crowding splits for primary within each
sample: symclean3_7 vs not; density within 16 px split at that
sample primary median. S307/S307Q have no lag-7 group; 1083 stare
not measured in any group.

## Decay diagnostics (frozen; labelled diagnostic)
- lag7/lag1 = lag-7 overall A02 (mean, separately median) / published
  lag-1 map A02 (work/muse_eclipticpersistencemap/summary.json);
  lag7/lag2, lag7/lag3 (muse_lag2mapsecliptic), lag7/lag4
  (muse_lag4mapsecliptic), lag7/lag5 (muse_lag5mapsecliptic) and
  lag7/lag6 (muse_lag6mapsecliptic) likewise from their summary.json
  overall values, only where both measured, with n for both.
- Paired per-target: lag-7 paired / lag-1 paired (published lag-1
  aperture scalars, orig_tid intersection), median, restricted to
  lag-1 paired A02 > 30 nJy. Diagnostic only. No pooled decay law.

## Planted latent recovery (frozen, 04_planted.py)
Same frozen rationale as lag-2..6 ecliptic: lag-1 primary means
64-120 nJy, PR1417 saturated lag2/lag1 about 0.10-0.31, lag-2..6
primary means of order a few to ~10 nJy in S120 (S294 means
outlier-dominated at lags 4-6 as run, medians of order 0-7 nJy);
single-stamp scatter of order 100 nJy, so a single-stamp median
ratio at 10-40 nJy is noise-dominated; stack ratio is the verdict.
- Images: first lag-7 successor detector-image (sorted keys) of each
  measured sample: S120 and S294 (2 images).
- Frozen set: expected A02 cycling 10/20/40 nJy, 6 per image,
  12 total, empirical stamps (DQ/non-finite filled 0 before scaling;
  expected from filled stamp) at pixels >=25 px from any successor
  catalogue source, >=60 px from edges, DQ-clean within r<=5 px,
  >=60 px apart, >=12 px isolation for source stamps; recovered with
  same stamp code, plus unplanted A02 at identical pixel
  (differential diagnostic).
- FROZEN VERDICT: PASS iff pooled STACK ratio (mean measured / mean
  expected, 12 plants) in [0.80, 1.25]. Reported as run; a FAIL stays.
- Supplementary bright set (0.001/0.003/0.01/0.03 of source A02,
  4 per image) separately, no verdict.

## Figures (frozen plan)
Fig1 maps: lag-7 primary MEAN and nullpop MEAN rows x four sample
columns (S307/S307Q no coverage), common scale from primary MEDIAN
maps. Fig2 per-detector primary mean A02 per sample (+Fig2b crowding).
Fig3 radial profiles. Fig4 decay: overall primary A02 mean +/- sigma
at lags 1-6 (quoted/published) and 7 (this task) per sample, separate
points, no pooled decay law.
Note: agent does not open image files (model limit); figures verified
by size/stat + numeric tables; coordinator views via scp.

## Scope limits stated in advance
Same-filter equal-exptime separated lag-7 successors only;
cross-filter, same-pointing repeats, lag>=8 and lag-1..6
re-measurement out of scope; S307/S307Q lag-7 coverage gaps; 1083
stare excluded; detector/item/filter/exptime partially confounded
within a sample; integer-centre rounding <0.5 px; predecessor peak
fluence not measured (saturation flag + kron AB); elapsed/lag
confounded (S120 dt 25.9-26.3 min, S294 39.17-39.33 min); samples
never pooled, no cross-class decay/fluence law.

## Machine / deliverables / credit
1 worker; gate wait while load>=40, never start >=48; nice -n 19
ionice -c3; thread env =1 before numpy import. Kurn only, no Mac
compute. Own folders only: code/muse_lag7mapsecliptic/,
work/muse_lag7mapsecliptic/, skydex/muse_lag7mapsecliptic/. No git/PR.
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons.
Amendments: none at freezing time.
