# Program 1007 persistence lag-5 latent TEMPLATE MAPS - frozen rules

Date frozen: 2026-12-14, BEFORE any lag-5 successor-image pixel stamp
for this task is read or stacked. Exposure headers (the published 1007
exposure inventory and sequence tables), cached-catalogue counts and
contamination flags, the published lag-1 template tables, and the
lag-2/lag-3 and lag-4 template summaries on disk were used only to
design the pair/target selection; no lag-5 successor pixel statistic
of any target has been looked at. The header-only audit script
00_audit_pairs.py (output work/muse_lag5maps1007/pair_audit.csv,
derived from work/muse_1007persistence/exposures_1007_full.csv and
seqs.csv) was run before this freeze to design the pairs, exactly as
in muse_lag2maps1007 and muse_lag4maps1007.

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
  lag-4 only (repeat 4 of the separated successor visit); its entry
  lists lag>=5 as an open question ("the successor visit has only
  four repeats"). This task is the distinct lag-5 product: lag 5
  only, neither a re-run of the lag-1, lag-2/lag-3 nor lag-4 maps.
  Lags 1-4 stamps are not re-read; published lag-1 template
  amplitudes (muse_1007persistencemap tables), the lag-2/lag-3
  summary and the lag-4 templates table (read-only, on disk) are
  quoted for decay context, not refit here.
- muse_lag5mapsdeep STOPPED on dedup (its HANDOFF, 2026-12-14):
  deep fields 1049/1062/1084 lag-5 is covered by muse_lag4mapsdeep
  (lags 4-9, deep fields only). It read no 1007 pixels and created
  no 1007 product. muse_lag4mapskep / muse_lag5mapskep (Kepler 1087)
  and muse_lag5mapslmc (LMC) likewise cover disjoint programs.
  No 1007 lag-5 template map exists in any of them.
- PR1425 roman-1007-persistence-latent-measurement
  (muse_1007persistence): forced APERTURE brackets vs predecessor
  AB/saturation and lag, Sample A lags 1-4 + Sample C lag 1, 5,419
  targets. It contains no lag-5 measurement and no template maps;
  its Sample-A lag-4 aperture scalars are quoted as a prior only.
- Own folders code/muse_lag5maps1007/, work/muse_lag5maps1007/,
  skydex/muse_lag5maps1007/ verified absent on kurn before starting
  (checked 2026-12-14; this task). No 1007 lag-5 template-map product
  was found in the folders above at freeze time. If one appears in a
  later folder this task stops and says so.

## Pairs (frozen; audited from headers only, see pair_audit.csv)
Same frozen stacking method and same Sample A/C predecessor sequences
as the lag-1, lag-2/lag-3 and lag-4 1007 maps. GEOMETRY AUDIT RESULT
(the reason the lag-5 successor must be defined explicitly): every
program-1007 visit has exactly four repeats (136 visits, repeats
1-4, no repeat 5 anywhere in exposures_1007_full.csv), so there is
no "repeat 5 of the successor visit". The lag-5 successor is therefore
defined, frozen here, as the exposure five steps after the
predecessor in exposures_1007_full.csv inventory order (pred index
+5): repeat 1 of the visit following the lag-1 successor visit.
Audit (all 23 pairs): repeat == 1 for all 23; same successor filter
and same exposure time as the lag-1 successor for all 23 (66.41 s,
60.09 s only where the successor filter is F146); the lag-5 visit
differs from both the lag-1 successor visit and the lag-4 successor
visit for all 23 (a new pointing, unlike lags 1-4 which share the
successor-visit pointing); header dt from predecessor start:
Sample A 7.417-8.124 min, Sample C 7.687-8.316 min; cumulative
predecessor shift 341.8-623.1 arcsec (Sample A; two sequence types,
separation from the lag-1 pointing 113.9 and 498.6 arcsec
respectively) and 1363.5 arcsec (Sample C; separation from the
lag-1 pointing 227.8 arcsec). Where seqs.csv populates succ4_exp
(pred index +4; 16 Sample-A sequences) it matches the audit pred+4
exposure for all 16 (sanity check on the inventory indexing).
Sample-C succ5 was never populated in seqs.csv/targets.csv and is
derived here from the exposure inventory exactly as the Sample-C
lag-2/3/4 successors were derived in the lag-2/lag-3 and lag-4
tasks. Lag 1, 2, 3, 4 and same-pointing predecessor repeats (the
four repeats of the predecessor visit itself) are out of scope.
Samples A and C are never pooled with each other. (Definition note,
stated wherever compared: "lag 5" here is the fifth separated
exposure after the predecessor in inventory order; the pointing
change at the lag-5 boundary is a stated confound in every
lag-5-vs-lags-1-4 comparison, and lag 5 is not pooled with the
same-pointing lags 1-4 geometry without that statement.)

## Targets (frozen)
Predecessor target rows are exactly the lag-1/lag-2/lag-3/lag-4 maps
base pool (re-derived in 01_select.py from
work/muse_1007persistence/targets.csv): contam1_25 == False,
isolated predecessors; PRIMARY = saturated (image_flags bit 2) and
16 <= AB_kron < 18; BRIGHT = saturated, AB < 16; NULLPOP = not
saturated and 19 <= AB_kron < 21. Base-pool counts are the published
lag-1 ones: Sample A primary 443, bright 949, nullpop 1,145;
Sample C primary 161, bright 359, nullpop 417 (total 3,474). No
target enters or leaves because of its lag-5 pixels.
Additional catalogue-only lag-5 contamination exclusions (PR1425 /
muse_1007persistence frozen logic, catalogue flags only, frozen here
before stamps, extending the lag-4 rule by one intervening
successor): lag 5 excludes contam1_3 OR contam2_3 OR contam3_3 OR
contam4_3 OR contam5_25 (a source within 3 px in any intervening
successor catalogue lag 1, 2, 3 or 4, or within 2.5 px in the lag-5
successor catalogue, same detector, with aper04 > 0.005 *
predecessor kron flux AND aper04 > 10 * aper04_err; the intervening
rule guards a bright source re-illuminating the pixel and injecting
its own shorter-lag latent into lag 5). For Sample A the intervening
flags are the published targets.csv columns (contam1_3..contam4_3
present for all A rows). For Sample C (whose lag-2/3/4/5 successors
and flags were never populated; contam2_3/contam3_3/contam4_25 are
all-False placeholders in targets.csv), 01_select.py computes
contam1_3_c, contam2_3_c, contam3_3_c, contam4_3_c from the L4
catalogues by the identical nearest-source test (lag 4 enters at
3 px here as an intervening lag; in the lag-4 task the Sample-C
lag-4 3 px flag was computed as a diagnostic). The lag-5 successor
flags contam5_25 (headline) and contam5_3 (diagnostic) are computed
from the L4 catalogues for ALL rows (A and C) by the identical test
and recorded; the computation is catalogue-only. Excluded rows are
counted in audit.txt, not dropped silently.

## Stamp measurement (frozen; identical to 1007 lag-1/2/3/4 stamps_lib)
L2 *_cal.asdf data+dq by HTTP range requests via the copied calio
pattern (nothing written to disk); nJy/pixel = conversion *
pixel_area. For each target at lag 5 and for two shifted controls at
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
to the 1007 lag-1/2/3/4 maps, lag 5 only)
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
symmetric-clean (symclean3, computed against the lag-5 successor
catalogue) mean A02 > 0 (identical add-on gate as the lag-2/lag-3/
lag-4 maps; Sample-C overall groups use the core rule). Groups
failing any item are reported as limits (mean +/- sigma, median,
paired median, raw centre median), never detections.
Crowding splits (frozen, as lag-1/2/3/4 maps) for Sample-A pooled
primary and bright: symclean vs not; successor density within 16 px
split at subset median; predecessor neighbours within 12 px (0 vs
>=1); nearest successor catalogue distance to centre (<=3, 3-5,
>5 px). No latent value is headlined from a group whose crowding
splits disagree in sign without stating so.
Decay diagnostics (03d_decay.py, diagnostic only, never a headline):
template-median ratio = median-stack A02 at lag 5 / published lag-1
median-stack A02 (muse_1007persistencemap templates_table.csv,
read-only), per pooled overall group; the same ratio against the
lag-3 median-stack A02 from muse_lag2maps1007 templates_table.csv
(read-only) and against the lag-4 median-stack A02 from
muse_lag4maps1007 templates_table.csv (read-only, if present at
decay runtime; otherwise those ratios are quoted in the entry from
those tasks' summaries and labelled as such); and paired per-target
lag5/lag1 diagnostic on the valid intersection with lag-1 aperture
scalars (work/muse_1007persistencemap/aperture_scalars.npz,
read-only), matched by (pred_exp, det, x, y), restricted to lag-1
paired A02 > 30 nJy. Elapsed-time brackets per lag are stated with
every ratio; the lag-5 pointing change is stated with every
lag-5-vs-earlier ratio; no decay law is fitted, lags are never pooled.

## Planted latent recovery (frozen; lag-2/3/4 levels kept identical)
On the first 3 Sample-A lag-5 successor detector-images (sorted
keys): empirical source stamps from the predecessor image of the
brightest catalogue targets in the same (succ_exp, det) group
(top 60 by kron, first valid extract(); DQ/non-finite pixels set
to 0 only inside the source stamp before scaling; expected A02
from that filled stamp), planted at pixels >=30 px from any
successor catalogue source, >=60 px from edges, DQ-clean within
r<=5 px, >=60 px from each other.
- Frozen latent-level set at lag-5 levels: expected A02 cycling
  10/20/40 nJy, 12 plants per image, 36 total. Rationale frozen in
  advance (identical levels and verdict statistic as muse_lag2maps1007,
  muse_lag4maps1007 and muse_lag4mapsdeep, so recovery is comparable
  across lags, and NOT retuned to any lag-5 expectation):
  the lag-4 pooled Sample-A primary template is already at or below
  the lag-2 level (order 10 nJy) and single-stamp A02 scatter in
  these images is ~100-200 nJy (the lag-1 planted frozen set failed
  its single-stamp median band for exactly this reason), so a
  single-stamp median ratio at 10-40 nJy is noise-dominated by
  construction. FROZEN VERDICT at latent level: PASS iff the STACK
  ratio (mean measured / mean expected over all 36 frozen plants)
  is in [0.80, 1.25]. Median ratio and per-image stack ratios are
  reported regardless. A FAIL is reported as run.
- Supplementary bright set (expected A02 = 0.001/0.003/0.01/0.03 of
  the source stamp A02, 4 per image), reported separately with the
  original median-ratio band [0.80, 1.25] as in the lag-1/2/3/4 maps.

## Controls (frozen)
Two shifted controls per target in the same successor image (above);
control-only stack A02 tabulated per group and used in the detection
rule; null population measured identically; symclean/crowding
splits as above. No new target selection on successor pixels.

## Figures (frozen plan)
Fig1 maps (common colour scale set from the lag-5 Sample-A primary
central 5x5 px x3, the presentation rule of the lag-1 maps
amendment, with the lag-1..4 fallback of 40 nJy/pixel if that
central maximum is not positive): Sample-A pooled primary MEAN
(headline), Sample-A primary median, Sample-A bright MEAN, Sample-A
nullpop MEAN, Sample-C pooled primary MEAN, Sample-C primary
median. Fig2: per-detector lag-5 Sample-A primary A02 (normalised
top; raw primary/bright/nullpop bottom) with bootstrap errors.
Fig3: pooled radial profiles (Sample A primary/bright/nullpop
signal, Sample A primary control stack, Sample C primary signal).

## Scope limits stated in advance
Lag 5 only; lags 1-4 not re-stamped (published amplitudes quoted);
lag >=6 and same-pointing within-visit predecessor repeats excluded
(the lag-5 successor is repeat 1 of the following visit, a new
pointing, not a same-pointing predecessor repeat and not a fifth
repeat of the lag-1 successor visit, which does not exist);
Samples A and C never pooled; detector/sequence/filter partially
confounded (rotating blocks of six); F146 exposure time differs
(60.09 s) and enters only through its own filter groups /
successor-filter C boundaries, never corrected pooled; elapsed
time, lag count and (at lag 5) successor pointing confounded, so
lag-5 ratios are bracket diagnostics, not a decay law;
integer-centre rounding <0.5 px; predecessor peak fluence not
measured (saturation flag + kron AB); Sample-C lag-5 successors
and contamination flags, Sample-C lag-4 intervening (3 px) flags
and all lag-5 successor flags are newly derived/computed by the
identical frozen tests (stated, counts reported).

## Machine / deliverables / credit
1 computing worker; gate: wait while 1-min load >= 40, never start
at >= 48; nice -n 19 ionice -c3; thread env vars = 1 set before
numpy import in every script. Kurn only, no Mac compute (Mac used
only to transfer text scripts and to view figures). Own folders
only: code/muse_lag5maps1007/, work/muse_lag5maps1007/,
skydex/muse_lag5maps1007/. No git, no PR, no publication.
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Entry: roman-1007-persistence-lag-5-template-map; claim:/reproduce:
complete (every staged file named); images.figure set; staging
limits <=95 files, <4 MB total, <=500 KB per file, <=150 KB per
image; planted-bad-file staging test must trip; offline validator
exit 0. Amendments, if any, will be dated below this line with
reasons, stating what had already been measured when made.
