# Program 1007 persistence lag-2/lag-3 latent TEMPLATE MAPS - frozen rules

Date frozen: 2026-12-14, BEFORE any lag-2 or lag-3 successor-image pixel
stamp for this task is read or stacked. Exposure headers (the published
1007 exposure inventory and sequence tables), cached-catalogue counts
and contamination flags, and the published lag-1 template tables were
used only to design the pair/target selection; no lag-2/lag-3 successor
pixel statistic of any target has been looked at. The header-only audit
(script 00_audit_pairs.py, output work/muse_lag2maps1007/pair_audit.csv,
derived from work/muse_1007persistence/exposures_1007_full.csv and
seqs.csv) was run to design the pairs before this freeze.

## Novelty / dedup (checked 2026-12-14 on kurn; stop-check first)
- muse_1007persistencemap (roman-1007-persistence-latent-template-maps,
  lag-1 maps): Sample A (16 same-filter visit jumps, lag-1 successor =
  repeat 1 of next visit) and Sample C (7 cross-filter boundaries,
  lag-1 successor = repeat 1 of next filter block) 2D template maps.
  Its RULES state "Lags 2-4 ... are EXCLUDED from this map product".
  This task is the lag-2/lag-3 extension of that frozen stacking
  method on the same Sample A/C geometry: a distinct product, not a
  re-run of the lag-1 maps. Lag-1 stamps are not re-read; published
  lag-1 template amplitudes are the lag-1 reference for decay ratios.
- PR1425 roman-1007-persistence-latent-measurement
  (muse_1007persistence): aperture brackets vs predecessor AB/lag for
  Samples A (lags 1-4) and C (lag 1 only), including lag-2/lag-3
  Sample-A aperture medians. Aperture scalars, not 2D stacked template
  maps; no Sample-C lag-2/lag-3 measurement at all. PR1425 lag-2/lag-3
  Sample-A aperture values are quoted as priors, not refit.
- muse_lag2mapsdeep: lag-2/lag-3 template maps for deep fields
  1049/1062/1084 only (disjoint programs). muse_lag2mapskep: Kepler
  1087 only. Own folders code/muse_lag2maps1007/,
  work/muse_lag2maps1007/, skydex/muse_lag2maps1007/ verified absent
  before starting. If a 1007 lag>=2 template-map product appears in a
  later folder this task stops and says so.

## Pairs (frozen; audited from headers only, see pair_audit.csv)
Same frozen stacking method and same Sample A/C geometry as the lag-1
1007 maps. For each of the 16 Sample-A and 7 Sample-C sequences of
work/muse_1007persistence/seqs.csv, the lag-L successor (L=2,3) is
repeat L of the lag-1 successor visit: the exposure following the
predecessor by L steps in exposures_1007_full.csv order, which is
repeat 2 (lag 2) and repeat 3 (lag 3) of the same visit as the lag-1
successor, same detector block, same successor filter as lag 1, same
pointing as lag 1 (audit: visit and filter identical for all 23x2;
centre shift predecessor->lag-L equals the lag-1 shift, 222-228 arcsec
Sample A, about 1353 arcsec Sample C, because repeats share a pointing;
repeat-to-repeat centre jitter < 1 arcsec), exposure time equal to the
lag-1 successor (66.41 s, 60.09 s only where the successor filter is
F146). Header dt from predecessor: Sample A lag2 3.05-3.37 min, lag3
4.31-4.73 min; Sample C lag2/lag3 from the exposure inventory (about
3.5/4.9 min). Lag 4 and same-pointing predecessor repeats are out of
scope. Samples A and C are never pooled with each other; lags 2 and 3
are never pooled with each other or with lag 1.

## Targets (frozen)
Predecessor target rows are exactly the lag-1 maps target pool
(work/muse_1007persistencemap/targets_all.csv definition, re-derived
in 01_select.py from work/muse_1007persistence/targets.csv):
contam1_25 == False, isolated predecessors; PRIMARY = saturated
(image_flags bit 2) and 16 <= AB_kron < 18; BRIGHT = saturated,
AB < 16; NULLPOP = not saturated and 19 <= AB_kron < 21. No target
enters or leaves because of its lag-2/lag-3 pixels.
Additional catalogue-only lag-L contamination exclusions (PR1425 /
muse_1007persistence frozen logic, catalogue flags only, frozen here
before stamps): lag 2 excludes contam1_3 OR contam2_25; lag 3 excludes
contam1_3 OR contam2_3 OR contam3_25 (a source within 2.5 px in the
lag-L successor catalogue, or within 3 px in an intervening successor
catalogue, with aper04 > 0.005 * predecessor kron and aper04 >
10 * aper04_err). For Sample A these flags are the published
targets.csv columns. For Sample C lags 2-3 (never computed before),
01_select.py computes the identical nearest-source test from the
lag-L successor L4 catalogues (same thresholds, same radii) and
records flags per target; the computation is catalogue-only and its
counts are reported. Excluded rows are counted, not dropped silently.

## Stamp measurement (frozen; identical to 1007 lag-1 stamps_lib)
L2 *_cal.asdf data+dq by HTTP range requests via the copied calio
pattern (nothing written to disk); nJy/pixel = conversion * pixel_area.
For each target at each lag and for two shifted controls at
(+37,-29) and (-29,+41) px in the SAME successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) in detector
  coordinates (integer centre; sub-pixel rounding disclosed as in the
  lag-1 maps);
- sky = median of stamp pixels with 16 <= r < 20.5 px, excluding dq!=0
  and non-finite pixels; stamp -= sky; units nJy/pixel; dq!=0 -> NaN;
- INVALID if it crosses the image edge, fewer than 100 sky-ring pixels
  usable, any pixel within r<=3 px of centre NaN/non-finite, or >20%
  of stamp pixels NaN. Centre and controls judged independently.
Raw stamps retained in work/ (not staged).

## Stacking, amplitudes and detection (frozen; identical estimators
to the 1007 lag-1 maps, per lag)
For each group (lag x batch A/C x sample, never pooled across batch
or lag): overall; per-detector pooled; per-filter pooled (successor
filter); per-sequence (quad_id) pooled; per (filter, detector) pooled.
- signal_mean = nanmean(centre stamps) - nanmean(all valid control stamps)
  - FROZEN HEADLINE ESTIMATOR;
- signal_median = nanmedian(centre) - nanmedian(control) (diagnostic);
- A02 = sum of signal over r <= 1.818 px; A04 over r <= 3.636 px;
  peak = max within r <= 2 px; radial means in [0,1),[1,2),[2,3),[3,5),
  [5,8),[8,12),[12,20) px;
- raw nJy maps and kron-normalised maps separately;
- paired diagnostic: per-target centre A02 minus mean shifted A02s,
  median over targets with valid centre and >=1 valid control;
- errors: bootstrap over targets (seed 20261214, 200 resamples; a
  resampled target carries its valid control stamps), 1-sigma on
  mean A02/A04 raw and normalised A02.
A group is MEASURED only if n_valid_centre >= 15. MEASURED group is
DETECTED iff ALL hold: mean A02 > 0; mean A02 > 3 x bootstrap sigma;
control-only mean A02 within 3 sigma of zero; median-stack A02 > 0;
paired-median A02 > 0. For pooled overall primary/bright groups,
DETECTED additionally requires the symmetric-clean (symclean3, computed
against the lag-L successor catalogue) mean A02 > 0. Groups failing any
item are reported as limits (mean +/- sigma, median, paired median,
raw centre median), never detections.
Crowding splits (frozen, as lag-1 maps) for per-lag Sample-A pooled
primary and bright: symclean vs not; successor density within 16 px
split at subset median; predecessor neighbours within 12 px (0 vs >=1);
nearest successor catalogue distance to centre (<=3, 3-5, >5 px).
Decay ratios (diagnostic): template-median ratio = median-stack A02 at
lag L divided by the published lag-1 median-stack A02 of
muse_1007persistencemap (templates_table.csv, read-only), per pooled
overall group; paired per-target lagL/lag1 diagnostic on the valid
intersection with lag-1 aperture scalars
(work/muse_1007persistencemap/aperture_scalars.npz, read-only),
matched by (pred_exp, det, x, y), restricted to lag-1 paired A02 > 30 nJy.

## Planted latent recovery (frozen)
On the first 3 Sample-A lag-2 successor detector-images (sorted keys):
empirical source stamps from the predecessor image of the brightest
catalogue targets in the same (succ_exp, det) group (lag-1 maps
mechanics: top 60 by kron, first valid extract(); DQ/non-finite pixels
set to 0 only inside the source stamp before scaling; expected A02
from that filled stamp), planted at pixels >=30 px from any successor
catalogue source, >=60 px from edges, DQ-clean within r<=5 px, >=60 px
from each other.
- Frozen latent-level set at lag>=2 levels: expected A02 cycling
  10/20/40 nJy, 12 plants per image, 36 total. Rationale frozen in
  advance: the lag-1 1007 maps measured pooled primary A02
  71.5 +/- 11.5 nJy and PR1425 lag2/lag1 about 0.2, so lag-2/3 levels
  are about 7-15 nJy; single-stamp A02 scatter in these images is
  ~100-200 nJy (lag-1 planted frozen set at 20/40/80 nJy failed its
  single-stamp median band for exactly this reason), so a single-stamp
  median ratio at 10-40 nJy is noise-dominated by construction.
  FROZEN VERDICT at latent level: PASS iff the STACK ratio (mean
  measured / mean expected over all 36 frozen plants) is in
  [0.80, 1.25]. Median ratio and per-image stack ratios reported
  regardless. A FAIL is reported as run.
- Supplementary bright set (expected A02 = 0.001/0.003/0.01/0.03 of the
  source stamp A02, 4 per image), reported separately with the
  original median-ratio band [0.80, 1.25] as in the lag-1 maps.

## Figures (frozen plan)
Fig1 maps: per lag (2 and 3) Sample-A pooled primary MEAN (headline),
Sample-A primary median, Sample-A bright MEAN, Sample-A nullpop MEAN,
Sample-C primary MEAN, Sample-C primary median; common colour scale
set from the lag-2 Sample-A primary central 5x5 px x3 (presentation
rule of the lag-1 maps amendment). Fig2: per-detector lag-2/lag-3
primary A02 (normalised top, raw primary/bright/nullpop bottom) with
bootstrap errors. Fig3: pooled radial profiles by lag (Sample A
primary/bright/nullpop signal, Sample A primary control stack,
Sample C primary signal).

## Scope limits stated in advance
Lag 2-3 only; lag 1 not re-stamped (published amplitudes quoted);
lag 4 and same-pointing within-visit predecessor repeats excluded;
Samples A and C never pooled; detector/sequence/filter partially
confounded (rotating blocks of six); F146 exposure time differs and
enters only through its own filter groups / successor-filter C
boundaries, never corrected pooled; elapsed time and lag count
confounded (near-constant cadence); integer-centre rounding <0.5 px;
predecessor peak fluence not measured (saturation flag + kron AB);
Sample-C lag-2/3 contamination flags are newly computed from the L4
catalogues by the identical frozen test (stated, counts reported).

## Machine / deliverables / credit
1 computing worker; gate: wait while 1-min load >= 40, never start at
>= 48; nice -n 19 ionice -c3; thread env vars = 1 before numpy import
in every script. Kurn only, no Mac compute. Own folders only:
code/muse_lag2maps1007/, work/muse_lag2maps1007/,
skydex/muse_lag2maps1007/. No git/PR (gate batches measurements).
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons.

Amendment 2026-12-14 (pre-stamp clarification, before any lag-2/lag-3
successor stamp is read): the symmetric-clean additional gate applies
to pooled overall Sample-A primary/bright groups (the batch for
which crowding splits are frozen below); Sample-C overall groups use
the core detection rule without the symclean add-on, since no Sample-C
crowding split is frozen. No threshold, estimator, group or sample
changes.

Amendment 2026-12-14 (figures, presentation only, after viewing fig1/fig3
v1): the common colour scale set by the lag-2 Sample-A primary MEAN
central 5x5 px (x3.0, frozen plan) is dominated by smeared trail pixels
in the mean stacks, compressing the much weaker lag-2/lag-3 median
centres (about 2 nJy/px) to invisibility, and the fig3 legend covers
the bright radial line. The scale is now set by the central 5x5 px of
the lag-2 Sample-A primary MEDIAN map (x2.0), so mean panels saturate
at the top of the scale as trail-contaminated panels, and the fig3
legend moves below the axes. No statistic, threshold, group or
headline number changes; all template tables were complete before
this amendment.
