# Program 1007 persistence lag-4 latent TEMPLATE MAPS - frozen rules

Date frozen: 2026-12-14, BEFORE any lag-4 successor-image pixel stamp
for this task is read or stacked. Exposure headers (the published 1007
exposure inventory and sequence tables), cached-catalogue counts and
contamination flags, the published lag-1 template tables, and the
lag-2/lag-3 template summary on disk were used only to design the
pair/target selection; no lag-4 successor pixel statistic of any
target has been looked at. The header-only audit script
00_audit_pairs.py (output work/muse_lag4maps1007/pair_audit.csv,
derived from work/muse_1007persistence/exposures_1007_full.csv and
seqs.csv) was run before this freeze to design the pairs, exactly as
in muse_lag2maps1007.

## Novelty / dedup (checked 2026-12-14 on kurn; stop-check first)
- muse_1007persistencemap (roman-1007-persistence-latent-template-maps,
  lag-1 maps): Sample A (16 same-filter visit jumps, lag-1 successor =
  repeat 1 of next visit) and Sample C (7 cross-filter boundaries,
  lag-1 successor = repeat 1 of next filter block) 2D template maps.
  Its RULES state "Lags 2-4 ... are EXCLUDED from this map product".
- muse_lag2maps1007 (roman-1007-persistence-lag-2-lag-3-template-maps):
  the lag-2/lag-3 extension of the same frozen stacking on the same
  Sample A/C geometry; its RULES state "Lag 4 ... out of scope" and
  its entry lists one open question as lag-4 template maps completing
  the map-form decay sequence. This task is the distinct lag-4
  product: lag 4 only, neither a re-run of the lag-1 maps nor of the
  lag-2/lag-3 maps. Lags 1-3 stamps are not re-read; published
  lag-1 template amplitudes (muse_1007persistencemap tables) and the
  lag-2/lag-3 summary (work/muse_lag2maps1007/summary.json on disk at
  entry generation) are quoted for decay context, not refit here.
- muse_lag4mapsdeep (deep fields 1049/1062/1084, lag>=4 maps; its
  RULES exclude lag 1-3 re-measurement and state the Kepler lag-4
  sibling) covers disjoint programs. muse_lag4mapskep (Kepler 1087
  only) and muse_lag2mapsdeep (1049/1062/1084 lag-2/3) likewise.
  No 1007 lag-4 template map exists in any of them.
- PR1425 roman-1007-persistence-latent-measurement
  (muse_1007persistence): forced APERTURE brackets vs predecessor
  AB/saturation and lag, Sample A lags 1-4 + Sample C lag 1, 5,419
  targets. Its Sample-A lag-4 aperture scalars are quoted as a prior
  (saturated AB<15 centre medians 192/74/38/27 nJy at lags 1-4 per
  the lag-2 maps entry), not refit as any headline. There is no
  PR1425 Sample-C lag-4 measurement.
- Own folders code/muse_lag4maps1007/, work/muse_lag4maps1007/,
  skydex/muse_lag4maps1007/ verified absent on kurn before starting
  (wave-48 launch, progress-muse.md). Skydex index / skydex_repo
  findings grep for a 1007 lag-4 map product at freeze time: none
  (checked in 06_entry evidence step). If a 1007 lag-4 template-map
  product appears in a later folder this task stops and says so.

## Pairs (frozen; audited from headers only, see pair_audit.csv)
Same frozen stacking method and same Sample A/C geometry as the
lag-1 and lag-2/lag-3 1007 maps. For each of the 16 Sample-A and 7
Sample-C sequences, the lag-4 successor is repeat 4 of the lag-1
successor visit: the exposure four steps after the predecessor in
exposures_1007_full.csv order (pred index +4). Audit (all 23 pairs):
repeat == 4 for all; same visit, same successor filter and same
exposure time as the lag-1 successor for all 23 (66.41 s, 60.09 s
only where the successor filter is F146); centre jitter from the
lag-1 pointing <= 0.105 arcsec; cumulative predecessor shift
222.3-228.1 arcsec (Sample A) and about 1352.8 arcsec (Sample C),
equal to the lag-1 shift because the four repeats share a pointing;
header dt from predecessor start: Sample A 5.576-6.102 min, Sample C
5.898-6.366 min. Where seqs.csv populates succ4_exp (16 Sample-A
sequences) it matches the audit succ_exp for all 16; Sample-C succ4
was never populated in seqs.csv/targets.csv and is derived here from
the exposure inventory exactly as Sample-C lags 2-3 were in
muse_lag2maps1007. Lag 1, 2, 3 and same-pointing predecessor repeats
(the four repeats of the predecessor visit itself) are out of scope.
Samples A and C are never pooled with each other. (Definition note,
stated wherever compared: "lag 4" here is the muse_1007persistencemap
separated-successor count, i.e. repeat 4 of the successor visit, the
same definition as the lag-2/lag-3 1007 maps; it is not pooled with
any exposure-count lag definition from other programs.)

## Targets (frozen)
Predecessor target rows are exactly the lag-1/lag-2/lag-3 maps base
pool (re-derived in 01_select.py from
work/muse_1007persistence/targets.csv): contam1_25 == False,
isolated predecessors; PRIMARY = saturated (image_flags bit 2) and
16 <= AB_kron < 18; BRIGHT = saturated, AB < 16; NULLPOP = not
saturated and 19 <= AB_kron < 21. Base-pool counts are the published
lag-1 ones: Sample A primary 443, bright 949, nullpop 1,145;
Sample C primary 161, bright 359, nullpop 417 (total 3,474). No
target enters or leaves because of its lag-4 pixels.
Additional catalogue-only lag-4 contamination exclusions (PR1425 /
muse_1007persistence frozen logic, catalogue flags only, frozen here
before stamps, extending the lag-2/lag-3 rule by one intervening
successor): lag 4 excludes contam1_3 OR contam2_3 OR contam3_3 OR
contam4_25 (a source within 3 px in any intervening successor
catalogue lag 1, 2 or 3, or within 2.5 px in the lag-4 successor
catalogue, same detector, with aper04 > 0.005 * predecessor kron
flux AND aper04 > 10 * aper04_err; the intervening rule guards a
bright source re-illuminating the pixel and injecting its own
shorter-lag latent into lag 4). For Sample A these flags are the
published targets.csv columns (contam4_25/3 present for all A rows).
For Sample C (whose lag-2/3/4 successors and flags were never
populated; contam2_3/contam3_3/contam4_25 are all-False placeholders
in targets.csv), 01_select.py computes contam1_3_c, contam2_3_c,
contam3_3_c, contam4_25_c (and contam4_3_c, diagnostic) from the
L4 catalogues by the identical nearest-source test and records the
counts; the computation is catalogue-only. Excluded rows are
counted in audit.txt, not dropped silently.

## Stamp measurement (frozen; identical to 1007 lag-1/2/3 stamps_lib)
L2 *_cal.asdf data+dq by HTTP range requests via the copied calio
pattern (nothing written to disk); nJy/pixel = conversion *
pixel_area. For each target at lag 4 and for two shifted controls at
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
to the 1007 lag-1/2/3 maps, lag 4 only)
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
symmetric-clean (symclean3, computed against the lag-4 successor
catalogue) mean A02 > 0 (identical add-on gate as the lag-2/lag-3
maps amendment; Sample-C overall groups use the core rule). Groups
failing any item are reported as limits (mean +/- sigma, median,
paired median, raw centre median), never detections.
Crowding splits (frozen, as lag-1/2/3 maps) for Sample-A pooled
primary and bright: symclean vs not; successor density within 16 px
split at subset median; predecessor neighbours within 12 px (0 vs
>=1); nearest successor catalogue distance to centre (<=3, 3-5,
>5 px). No latent value is headlined from a group whose crowding
splits disagree in sign without stating so.
Decay diagnostics (03d_decay.py, diagnostic only, never a headline):
template-median ratio = median-stack A02 at lag 4 / published lag-1
median-stack A02 (muse_1007persistencemap templates_table.csv,
read-only), per pooled overall group; the same ratio against the
lag-3 median-stack A02 from muse_lag2maps1007 templates_table.csv
(read-only, if present at decay runtime; otherwise the lag-3 ratio
is quoted in the entry from that task's summary.json and labelled
as such); and paired per-target lag4/lag1 diagnostic on the valid
intersection with lag-1 aperture scalars
(work/muse_1007persistencemap/aperture_scalars.npz, read-only),
matched by (pred_exp, det, x, y), restricted to lag-1 paired
A02 > 30 nJy. Elapsed-time brackets per lag are stated with every
ratio; no decay law is fitted, lags are never pooled.

## Planted latent recovery (frozen; lag-2 levels kept identical)
On the first 3 Sample-A lag-4 successor detector-images (sorted
keys): empirical source stamps from the predecessor image of the
brightest catalogue targets in the same (succ_exp, det) group
(top 60 by kron, first valid extract(); DQ/non-finite pixels set
to 0 only inside the source stamp before scaling; expected A02
from that filled stamp), planted at pixels >=30 px from any
successor catalogue source, >=60 px from edges, DQ-clean within
r<=5 px, >=60 px from each other.
- Frozen latent-level set at lag-4 levels: expected A02 cycling
  10/20/40 nJy, 12 plants per image, 36 total. Rationale frozen in
  advance (identical levels and verdict statistic as muse_lag2maps1007
  and muse_lag4mapsdeep, so recovery is comparable across lags):
  PR1425 Sample-A lag4/lag1 about 27/192 = 0.14 on the AB<15 centre
  medians and the lag-1 1007 pooled primary template 71.5 nJy put
  the lag-4 expectation at or below the lag-2 level (order 10 nJy);
  single-stamp A02 scatter in these images is ~100-200 nJy (the
  lag-1 planted frozen set failed its single-stamp median band for
  exactly this reason), so a single-stamp median ratio at 10-40 nJy
  is noise-dominated by construction. FROZEN VERDICT at latent
  level: PASS iff the STACK ratio (mean measured / mean expected
  over all 36 frozen plants) is in [0.80, 1.25]. Median ratio and
  per-image stack ratios are reported regardless. A FAIL is
  reported as run.
- Supplementary bright set (expected A02 = 0.001/0.003/0.01/0.03 of
  the source stamp A02, 4 per image), reported separately with the
  original median-ratio band [0.80, 1.25] as in the lag-1/2/3 maps.

## Controls (frozen)
Two shifted controls per target in the same successor image (above);
control-only stack A02 tabulated per group and used in the detection
rule; null population measured identically; symclean/crowding
splits as above. No new target selection on successor pixels.

## Figures (frozen plan)
Fig1 maps (common colour scale set from the lag-4 Sample-A primary
central 5x5 px x3, the presentation rule of the lag-1 maps
amendment): Sample-A pooled primary MEAN (headline), Sample-A
primary median, Sample-A bright MEAN, Sample-A nullpop MEAN,
Sample-C pooled primary MEAN, Sample-C primary median. Fig2:
per-detector lag-4 Sample-A primary A02 (normalised top; raw
primary/bright/nullpop bottom) with bootstrap errors. Fig3: pooled
radial profiles (Sample A primary/bright/nullpop signal, Sample A
primary control stack, Sample C primary signal).

## Scope limits stated in advance
Lag 4 only; lags 1-3 not re-stamped (published amplitudes quoted);
lag >=5 and same-pointing within-visit predecessor repeats excluded
(the lag-4 successor is repeat 4 of the separated successor visit,
not a same-pointing predecessor repeat); Samples A and C never
pooled; detector/sequence/filter partially confounded (rotating
blocks of six); F146 exposure time differs (60.09 s) and enters only
through its own filter groups / successor-filter C boundaries,
never corrected pooled; elapsed time and lag count confounded
(near-constant cadence), so lag-4 ratios are bracket diagnostics,
not a decay law; integer-centre rounding <0.5 px; predecessor peak
fluence not measured (saturation flag + kron AB); Sample-C lag-4
successors/contamination flags are newly derived/computed by the
identical frozen tests (stated, counts reported).

## Machine / deliverables / credit
1 computing worker; gate: wait while 1-min load >= 40, never start
at >= 48; nice -n 19 ionice -c3; thread env vars = 1 set before
numpy import in every script. Kurn only, no Mac compute (Mac used
only to transfer text scripts and to view figures). Own folders
only: code/muse_lag4maps1007/, work/muse_lag4maps1007/,
skydex/muse_lag4maps1007/. No git, no PR, no publication.
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Entry: roman-1007-persistence-lag-4-template-map; claim:/reproduce:
complete (every staged file named); images.figure set; staging
limits <=95 files, <4 MB total, <=500 KB per file, <=150 KB per
image; planted-bad-file staging test must trip; offline validator
exit 0. Amendments, if any, will be dated below this line with
reasons, stating what had already been measured when made.

Amendment 2026-12-14 (figures/entry wording only, after viewing fig1
and completing all template tables): the fig1 caption now states
that the mean maps are dominated off-centre by smeared trail pixels
from a few successor stamps while the median maps show no strong
central peak, and the Measured section now reports the total
defined/measured/detected group counts (618/198/3, bright subgroups
only, unclaimed). No statistic, threshold, group or headline number
changes; the entry was regenerated by 06_entry.py with these
sentences computed from templates_table.csv.
