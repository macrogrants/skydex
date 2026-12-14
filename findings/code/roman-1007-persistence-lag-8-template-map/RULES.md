# Program 1007 persistence lag-8 latent TEMPLATE MAPS - frozen rules

Date frozen: 2026-12-14, BEFORE any lag-8 successor-image pixel stamp
for this task is read or stacked. Exposure headers (the published 1007
exposure inventory and sequence tables), cached-catalogue counts and
contamination flags, the published lag-1 template tables, and the
lag-2/lag-3, lag-4, lag-5, lag-6 and lag-7 template summaries on disk were used only
to design the pair/target selection; no lag-8 successor pixel
statistic of any target has been looked at. The header-only audit
script 00_audit_pairs.py (output work/muse_lag8maps1007/pair_audit.csv,
derived from work/muse_1007persistence/exposures_1007_full.csv and
seqs.csv) was run before this freeze to design the pairs, exactly as
in muse_lag2maps1007, muse_lag4maps1007, muse_lag5maps1007,
muse_lag6maps1007 and muse_lag7maps1007 (geometry audit first, per brief).

## Novelty / dedup (checked 2026-12-14 on kurn; stop-check first)
- muse_1007persistencemap (roman-1007-persistence-latent-template-maps,
  lag-1 maps): Sample A (16 same-filter visit jumps, lag-1 successor =
  repeat 1 of next visit) and Sample C (7 cross-filter boundaries,
  lag-1 successor = repeat 1 of next filter block) 2D template maps.
  Its RULES state "Lags 2-4 ... are EXCLUDED from this map product".
- muse_lag2maps1007 (roman-1007-persistence-lag-2-lag-3-template-maps):
  the lag-2/lag-3 extension of the same frozen stacking on the same
  Sample A/C predecessor sequences; lag 4 out of its scope.
- muse_lag4maps1007 (roman-1007-persistence-lag-4-template-map):
  lag-4 only (repeat 4 of the separated successor visit).
- muse_lag5maps1007 (roman-1007-persistence-lag-5-template-map):
  lag-5 only (repeat 1 of the following visit, pred index +5); its
  entry lists lag>=6 as an open question.
- muse_lag6maps1007 (roman-1007-persistence-lag-6-template-map):
  lag-6 only (repeat 2 of the following visit, pred index +6; every
  1007 visit has repeats 1-4 only, so no "repeat 6" exists); its entry
  lists lag>=7 as an open question.
- muse_lag7maps1007 (roman-1007-persistence-lag-7-template-map):
  lag-7 only (repeat 3 of the following visit, pred index +7); its
  entry lists lag>=8 as an open question ("lag 8 would be repeat 4
  of the following (lag-5/lag-6/lag-7) visit"). Its templates table
  and summary are on disk on kurn at this freeze (read-only decay
  reference); its planted step status does not affect its template
  amplitudes quoted here. This task is the distinct lag-8 product:
  lag 8 only, neither a re-run of the lag-1, lag-2/3, lag-4, lag-5,
  lag-6 nor lag-7 maps. Lags 1-7 stamps are not re-read; published
  lag-1 template amplitudes (muse_1007persistencemap tables), the
  lag-2/lag-3 summary, the lag-4 templates table, the lag-5 templates
  table/summary, the lag-6 templates table/summary and the lag-7
  templates table/summary (read-only, on disk) are quoted for decay
  context, not refit here.
- muse_lag4mapsdeep (lags 4-9, deep fields 1049/1062/1084 only) covers
  disjoint programs; the lag-8 siblings launched in Wave 54
  (muse_lag8mapskep 1087, muse_lag8mapslmc, muse_lag8mapsbulge 1054,
  muse_lag8mapsm13 1055, muse_lag8maps1061, muse_lag8maps1043,
  muse_lag8mapsecliptic 1020/1083) likewise cover disjoint programs.
  No 1007 lag-8 template map exists in any of them.
- PR1425 roman-1007-persistence-latent-measurement
  (muse_1007persistence): forced APERTURE brackets vs predecessor
  AB/saturation and lag, Sample A lags 1-4 + Sample C lag 1, 5,419
  targets. It contains no lag-5, lag-6, lag-7 or lag-8 measurement and
  no template maps; its Sample-A lag-4 aperture scalars are quoted as
  a prior only.
- Own folders code/muse_lag8maps1007/, work/muse_lag8maps1007/,
  skydex/muse_lag8maps1007/ verified absent on kurn before starting
  (2026-12-14; this task). No 1007 lag-8 template-map product was
  found in code/skydex/ or skydex_repo/findings grep at freeze time.
  If one appears in a later folder this task stops and says so.

## Pairs (frozen; audited from headers only, see pair_audit.csv)
Same frozen stacking method and same Sample A/C predecessor sequences
as the lag-1, lag-2/lag-3, lag-4, lag-5, lag-6 and lag-7 1007 maps. GEOMETRY AUDIT
RESULT (the reason the lag-8 successor must be defined explicitly):
every program-1007 visit has exactly four repeats (136 visits,
repeats 1-4, no repeat 5, 6, 7 or 8 anywhere), so there is no "repeat 8"
and no "repeat 4 of the lag-1 successor visit" distinct from lag 4.
The lag-8 successor is therefore defined, frozen here, as the exposure
eight steps after the predecessor in exposures_1007_full.csv inventory
order (pred index +8): repeat 4 of the visit following the lag-1
successor visit, the same following visit whose repeat 1 is the lag-5
successor, whose repeat 2 is the lag-6 successor and whose repeat 3
is the lag-7 successor. Audit
(all 23 pairs): repeat == 4 for all 23; same visit and same filter as
the lag-5 successor (pred+5) for all 23 (centre jitter from the
lag-5 pointing <= 0.107 arcsec), as the lag-6 successor (pred+6)
for all 23 (centre jitter <= 0.182 arcsec) and as the lag-7 successor
(pred+7) for all 23 (centre jitter <= 0.091 arcsec); same successor filter and same
exposure time as the lag-1 successor for all 23 (66.41 s, 60.09 s
only where the successor filter is F146); the lag-8 visit differs
from both the lag-1 successor visit and the lag-4 successor visit
for all 23 (a new pointing relative to lags 1-4, shared with lags 5,
6 and 7); header dt from predecessor start: Sample A 11.204-12.227 min,
Sample C 11.474-12.420 min; cumulative predecessor shift
341.7-623.2 arcsec (Sample A; two sequence types, separation from the
lag-1 pointing 113.8 and 498.6 arcsec respectively) and 1363.5 arcsec
(Sample C; separation from the lag-1 pointing 227.7 arcsec), identical
to the lag-5/lag-6/lag-7 shifts within jitter because repeats 1-4 of the
following visit share a pointing. Where seqs.csv populates succ4_exp
(pred index +4; 16 Sample-A sequences) it matches the audit pred+4
exposure for all 16 (sanity check on the inventory indexing).
Sample-C succ8 was never populated in seqs.csv/targets.csv and is
derived here from the exposure inventory exactly as the Sample-C
lag-2/3/4/5/6/7 successors were derived in the lag-2/lag-3, lag-4, lag-5,
lag-6 and lag-7 tasks. Lag 1, 2, 3, 4, 5, 6, 7 and same-pointing predecessor
repeats (the four repeats of the predecessor visit itself) are out of
scope. Samples A and C are never pooled with each other.
ALTERNATIVES AUDITED AND REJECTED (headers only, in pair_audit.txt):
 A1 "repeat 8 of a visit" - REJECTED: no exposure has repeat 5, 6, 7 or 8
 (max repeat 4 over 136 visits).
 A2 "repeat 4 of the lag-1 successor visit" - REJECTED: that exposure
 is pred+4, already the frozen lag-4 successor; pred+8 equals pred+4
 for 0 of 23 pairs and shares the lag-1 successor visit for 0 of 23.
 A3 "eighth distinct pointing after the predecessor" - REJECTED as a
 lag-8 definition: pred+8 shares its visit/pointing with pred+5,
 pred+6 and pred+7 for all 23 pairs, so a distinct-pointing count would return
 the lag-5 pointing (the second pointing change) and would not
 continue the inventory-step counting frozen for lags 5 (pred+5),
 6 (pred+6) and 7 (pred+7).
 A4 "pred+8 crosses beyond the following visit" - TESTED, NOT the
 case: same visit as pred+5 for 23 of 23, as pred+6 for 23 of 23 and
 as pred+7 for 23 of 23.
 The adopted definition is pred+8 in inventory order with these
 audited counts; it is not pooled with any distinct-pointing count.
(Definition note, stated wherever compared: "lag 8" here is the eighth
separated exposure after the predecessor in inventory order; the
pointing change at the lag-5/6/7/8 boundary relative to lags 1-4 is a
stated confound in every lag-8-vs-lags-1-4 comparison, lag 8 shares
its pointing with lags 5, 6 and 7 (only elapsed time differs between
them within the following visit), and lag 8 is not pooled with the
same-pointing lags 1-4 geometry without that statement.)

## Targets (frozen)
Predecessor target rows are exactly the lag-1/lag-2/lag-3/lag-4/lag-5/lag-6/lag-7
maps base pool (re-derived in 01_select.py from
work/muse_1007persistence/targets.csv): contam1_25 == False,
isolated predecessors; PRIMARY = saturated (image_flags bit 2) and
16 <= AB_kron < 18; BRIGHT = saturated, AB < 16; NULLPOP = not
saturated and 19 <= AB_kron < 21. Base-pool counts are the published
lag-1 ones: Sample A primary 443, bright 949, nullpop 1,145;
Sample C primary 161, bright 359, nullpop 417 (total 3,474). No
target enters or leaves because of its lag-8 pixels.
Additional catalogue-only lag-8 contamination exclusions (PR1425 /
muse_1007persistence frozen logic, catalogue flags only, frozen here
before stamps, extending the lag-7 rule by one intervening successor):
lag 8 excludes contam1_3 OR contam2_3 OR contam3_3 OR contam4_3 OR
contam5_3 OR contam6_3 OR contam7_3 OR contam8_25 (a source within 3 px in any
intervening successor catalogue lag 1, 2, 3, 4, 5, 6 or 7, or within 2.5 px
in the lag-8 successor catalogue, same detector, with
aper04 > 0.005 * predecessor kron flux AND aper04 > 10 * aper04_err;
the intervening rule guards a bright source re-illuminating the
pixel and injecting its own shorter-lag latent into lag 8). For
Sample A the intervening flags for lags 1-4 are the published
targets.csv columns (contam1_3..contam4_3 present for all A rows).
For Sample C (whose lag-2/3/4/5/6/7/8 successors and flags were never
populated; contam2_3/contam3_3/contam4_25 are all-False placeholders
in targets.csv), 01_select.py computes contam1_3_c..contam4_3_c from
the L4 catalogues by the identical nearest-source test (lags 5, 6 and 7
enter as intervening lags, computed for all rows in the step below).
The lag-5, lag-6 and lag-7 intervening flags (contam5_3/contam6_3/contam7_3 headline
here, contam5_25/contam6_25/contam7_25 diagnostic) and the lag-8 successor flags
(contam8_25 headline, contam8_3 diagnostic) are computed from the L4
catalogues for ALL rows (A and C) by the identical test and recorded;
the computation is catalogue-only. Excluded rows are counted in
audit.txt, not dropped silently.

## Stamp measurement (frozen; identical to 1007 lag-1/2/3/4/5/6/7 stamps_lib)
L2 *_cal.asdf data+dq by HTTP range requests via the copied calio
pattern (nothing written to disk); nJy/pixel = conversion *
pixel_area. For each target at lag 8 and for two shifted controls at
(+37,-29) and (-29,+41) px in the SAME successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) in detector
  coordinates (integer centre; sub-pixel rounding disclosed as in the
  lag-1 maps);
- sky = median of stamp pixels with 16 <= r < 20.5 px, excluding
  dq!=0 and non-finite pixels; stamp -= sky; units nJy/pixel;
  dq!=0 -> NaN;
- INVALID if it crosses the image edge, fewer than 100 sky-ring
  pixels usable, any pixel within r<=3 px of centre NaN/non-finite,
  or >20% of stamp pixels NaN. Centre and controls judged
  independently.
Raw stamps retained in work/ (not staged). Per-image stamp files are
resume-safe (02_stack occupies skips existing npz), and 02_stack is
run under a gated resume loop (run_stack.sh) that relaunches only
after the load gate; this mechanics does not change any statistic.

## Stacking, amplitudes and detection (frozen; identical estimators
to the 1007 lag-1/2/3/4/5/6/7 maps, lag 8 only)
For each group (batch A/C x sample, never pooled across batch):
overall; per-detector pooled; per-filter pooled (successor filter);
per-sequence (quad_id) pooled; per (filter, detector) pooled.
- signal_mean = nanmean(centre stamps) - nanmean(all valid control
  stamps) - FROZEN HEADLINE ESTIMATOR;
- signal_median = nanmedian(centre) - nanmedian(control) (diagnostic);
- A02 = sum of signal over r <= 1.818 px; A04 over r <= 3.636 px;
  peak = max within r <= 2 px; radial means in [0,1),[1,2),[2,3),
  [3,5),[5,8),[8,12),[12,20) px;
- raw nJy maps and kron-normalised maps separately;
- paired diagnostic: per-target centre A02 minus mean shifted A02s,
  median over targets with valid centre and >=1 valid control;
- errors: bootstrap over targets (seed 20261214, 200 resamples; a
  resampled target carries its valid control stamps), 1-sigma on
  mean A02/A04 raw and normalised A02.
A group is MEASURED only if n_valid_centre >= 15. A MEASURED group
is DETECTED iff ALL hold: mean A02 > 0; mean A02 > 3 x bootstrap
sigma; control-only mean A02 within 3 sigma of zero; median-stack
A02 > 0; paired-median A02 > 0. For pooled overall Sample-A
primary/bright groups, DETECTED additionally requires the
symmetric-clean (symclean3, computed against the lag-8 successor
catalogue) mean A02 > 0 (identical add-on gate as the lag-2/lag-3/
lag-4/lag-5/lag-6/lag-7 maps; Sample-C overall groups use the core rule). Groups
failing any item are reported as limits (mean +/- sigma, median,
paired median, raw centre median), never detections.
Crowding splits (frozen, as lag-1/2/3/4/5/6/7 maps) for Sample-A pooled
primary and bright: symclean vs not; successor density within 16 px
split at subset median; predecessor neighbours within 12 px (0 vs
>=1); nearest successor catalogue distance to centre (<=3, 3-5,
>5 px). No latent value is headlined from a group whose crowding
splits disagree in sign without stating so.
Decay diagnostics (03d_decay.py, diagnostic only, never a headline):
template-median ratio = median-stack A02 at lag 8 / published lag-1
median-stack A02 (muse_1007persistencemap templates_table.csv,
read-only), per pooled overall group; the same ratio against the
lag-3 median-stack A02 from muse_lag2maps1007 templates_table.csv
(read-only), against the lag-4 median-stack A02 from
muse_lag4maps1007 templates_table.csv (read-only), against the lag-5
median-stack A02 from muse_lag5maps1007 templates_table.csv
(read-only), against the lag-6 median-stack A02 from
muse_lag6maps1007 templates_table.csv (read-only) and against the
lag-7 median-stack A02 from muse_lag7maps1007 templates_table.csv
(read-only); and paired
per-target lag8/lag1 diagnostic on the valid intersection with lag-1
aperture scalars (work/muse_1007persistencemap/aperture_scalars.npz,
read-only), matched by (pred_exp, det, x, y), restricted to lag-1
paired A02 > 30 nJy. Elapsed-time brackets per lag are stated with
every ratio; the lag-8 (and lag-5/lag-6/lag-7) pointing change relative to
lags 1-4 is stated with every such ratio, and the shared
lag-5/lag-6/lag-7/lag-8 pointing is stated with the lag8/lag5, lag8/lag6
and lag8/lag7 ratios; no decay law is fitted, lags are never pooled.

## Planted latent recovery (frozen; lag-2/3/4/5/6/7 levels kept identical)
On the first 3 Sample-A lag-8 successor detector-images (sorted
keys): empirical source stamps from the predecessor image of the
brightest catalogue targets in the same (succ_exp, det) group
(top 60 by kron, first valid extract(); DQ/non-finite pixels set
to 0 only inside the source stamp before scaling; expected A02
from that filled stamp), planted at pixels >=30 px from any
successor catalogue source, >=60 px from edges, DQ-clean within
r<=5 px, >=60 px from each other.
- Frozen latent-level set at lag-8 levels: expected A02 cycling
  10/20/40 nJy, 12 plants per image, 36 total. Rationale frozen in
  advance (identical levels and verdict statistic as muse_lag2maps1007,
  muse_lag4maps1007, muse_lag5maps1007, muse_lag6maps1007,
  muse_lag7maps1007 and muse_lag4mapsdeep, so recovery is comparable
  across lags, and NOT retuned to any lag-8 expectation): the lag-4, lag-5,
  lag-6 and lag-7 pooled Sample-A primary templates are already at or
  below the lag-2 level (order 10 nJy) and single-stamp A02 scatter
  in these images is ~100-200 nJy (the lag-1 planted frozen set failed
  its single-stamp median band for exactly this reason), so a
  single-stamp median ratio at 10-40 nJy is noise-dominated by
  construction. FROZEN VERDICT at latent level: PASS iff the STACK
  ratio (mean measured / mean expected over all 36 frozen plants) is
  in [0.80, 1.25]. Median ratio and per-image stack ratios are
  reported regardless. A FAIL is reported as run.
- Supplementary bright set (expected A02 = 0.001/0.003/0.01/0.03 of
  the source stamp A02, 4 per image), reported separately with the
  original median-ratio band [0.80, 1.25] as in the lag-1/2/3/4/5/6/7 maps.

## Controls (frozen)
Two shifted controls per target in the same successor image (above);
control-only stack A02 tabulated per group and used in the detection
rule; null population measured identically; symclean/crowding
splits as above. No new target selection on successor pixels.

## Figures (frozen plan)
Fig1 maps (common colour scale set from the lag-8 Sample-A primary
central 5x5 px x3, the presentation rule of the lag-1 maps
amendment, with the lag-1..7 fallback of 40 nJy/pixel if that
central maximum is not positive): Sample-A pooled primary MEAN
(headline), Sample-A primary median, Sample-A bright MEAN,
Sample-A nullpop MEAN, Sample-C pooled primary MEAN, Sample-C
primary median. Fig2: per-detector lag-8 Sample-A primary A02
(normalised top; raw primary/bright/nullpop bottom) with bootstrap
errors. Fig3: pooled radial profiles (Sample A primary/bright/
nullpop signal, Sample A primary control stack, Sample C primary
signal). Figures will be viewed by the agent after generation
(per this task brief), unlike the size-only check in some siblings.

## Scope limits stated in advance
Lag 8 only; lags 1-7 not re-stamped (published amplitudes quoted);
lag >=9 and same-pointing within-visit predecessor repeats excluded
(the lag-8 successor is repeat 4 of the following visit, a new
pointing relative to lags 1-4 and the same pointing as lags 5, 6
and 7, not a same-pointing predecessor repeat and not a repeat of
the lag-1 successor visit, which has only four repeats); Samples A and C
never pooled; detector/sequence/filter partially confounded
(rotating blocks of six); F146 exposure time differs (60.09 s) and
enters only through its own filter groups / successor-filter C
boundaries, never corrected pooled; elapsed time, lag count and
(from lag 5) successor pointing confounded, so lag-8 ratios are
bracket diagnostics, not a decay law (the lag8-vs-lag5/lag6/lag7
comparisons alone share a pointing and differ only in elapsed time);
integer-centre rounding <0.5 px; predecessor peak fluence not
measured (saturation flag + kron AB); Sample-C lag-8 successors and
intervening contamination flags, Sample-C lag-5/lag-6/lag-7 intervening (3 px)
flags, all lag-5/lag-6/lag-7 intervening flags and all lag-8 successor flags
are newly derived/computed by the identical frozen tests (stated,
counts reported).

## Machine / deliverables / credit
1 computing worker; gate: wait while 1-min load >= 40, never start
at >= 48; nice -n 19 ionice -c3; thread env vars = 1 set before
numpy import in every script. Kurn only, no Mac compute (Mac used
only to transfer text scripts and to view figures). Own folders
only: code/muse_lag8maps1007/, work/muse_lag8maps1007/,
skydex/muse_lag8maps1007/. No git, no PR, no publication.
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Entry: roman-1007-persistence-lag-8-template-map; claim:/reproduce:
complete (every staged file named); images.figure set; staging
limits <=95 files, <4 MB total, <=500 KB per file, <=150 KB per
image; planted-bad-file staging test must trip; offline validator
exit 0. Amendments, if any, will be dated below this line with
reasons, stating what had already been measured when made.

Amendment 2026-12-14 (figures/entry wording only, after viewing
fig1/fig2/fig3; all template tables complete): the fig1 caption now
states that the mean maps are dominated off-centre by smeared trail
pixels from a few successor stamps while the median maps show no
strong central peak. No statistic, threshold, group or headline
number changes; the entry was regenerated by 06_entry.py with this
caption change only.
