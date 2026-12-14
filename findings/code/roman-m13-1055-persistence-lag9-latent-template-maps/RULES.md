# M13 1055 lag-9 persistence latent TEMPLATE MAP (separated mosaic predecessors only) — frozen rules
Date frozen: 2026-12-14 (kurn clock, after the header-only lag-9 pair
audit run for this task, work/muse_lag9mapsm13/00_audit.log; no image
stamp read) and BEFORE any lag-9 successor-image pixel stamp or
lag-9 successor-catalogue contamination statistic for this task is
read or stacked. (Exposure-header inventory from
data/index/exposures_1055.csv, the PR1419 pair/target tables, the
published M13 lag-1, lag-2/lag-3, lag-4, lag-5, lag-6, lag-7 and
lag-8 template-map tables were used only to design the selection
and the planted levels; no lag-9 successor pixel statistic of any
target has been looked at. The header-only audit is
code/muse_lag9mapsm13/00_audit_pairs.py, output
work/muse_lag9mapsm13/pair_audit.csv; its lag-1..3 separations/dt
reproduce PR1419 pairs.csv exactly (max sep diff 0.0 arcsec, exp
match True at lags 1-3 in 00_audit.log, as verified for the
identical audit code in the lag-4 to lag-8 tasks). Audit result at
lag 9: 8/10 predecessors pass (see Pairs below), so this is a
measurement task, not a scoped stop.)

## Novelty / dedup (checked 2026-12-14 on kurn; stop-check first)
- PR1419, Skydex `roman-m13-persistence-latent-measurement`
  (code/muse_m13persistence): aperture BRACKET medians at lags 1-3 from
  the ten separated-pointing predecessors (saturated decay lag2/lag1
  0.35-0.40, lag3/lag1 0.11-0.14 by diff-of-medians). Aperture scalars,
  no 2D stacked template map at any lag, no lag-4..lag-9 value.
  Quoted as prior.
- muse_m13persistencemap (all on disk, entry
  `roman-m13-1055-persistence-latent-template-maps`, lag-1 maps): its
  RULES state "Lag >= 2: excluded from the headline maps". Lag-1
  template amplitudes are the published reference for decay ratios,
  not re-measured.
- muse_lag2mapsm13 (entry
  `roman-m13-1055-persistence-lag2-lag3-template-maps`, batched PR1591):
  lags 2-3 maps on the same ten separated predecessors; pooled primary
  median-stack A02 lag2 14.4 nJy, lag3 6.0 nJy (paired 13.5/4.2); its
  RULES scope states lag>=4 out of scope. Quoted as prior, lags 2-3
  not re-measured here.
- muse_lag4mapsm13 (entry
  `roman-m13-1055-persistence-lag4-latent-template-maps`, batched
  PR1594): lag-4 only, same ten predecessors; pooled primary mean
  A02 -53.6 +/- 21.3 nJy (not detected), median-stack diagnostic
  +6.0 nJy, template-median lag4/lag1 0.14; lags 5-9 stated not
  measured in its frozen rules. Quoted as prior, lag 4 not
  re-measured here.
- muse_lag5mapsm13 (entry
  `roman-m13-1055-persistence-lag5-latent-template-maps`): lag-5 only,
  same ten predecessors; pooled primary mean A02 -70.2 +/- 34.6 nJy
  (not detected), median-stack diagnostic +1.1 nJy, 0/107 groups;
  lags 6-9 stated not measured there. Quoted as prior, lag 5 not
  re-measured here.
- muse_lag6mapsm13 (entry
  `roman-m13-1055-persistence-lag6-latent-template-maps`, batched
  PR1606): lag-6 only, same ten predecessors; pooled primary mean
  A02 -40.9 +/- 16.9 nJy (not detected), median-stack diagnostic
  +2.8 nJy, template-median lag6/lag1 0.07, 0/107 groups, planted
  stack 0.943 PASS; lags 7-9 audited (8/10 each) and stated not
  measured there (its frozen horizon). Quoted as prior, lag 6 not
  re-measured here.
- muse_lag7mapsm13 (COMPLETE, entry
  `roman-m13-1055-persistence-lag7-latent-template-maps`, batched
  PR1612): lag-7 only, same ten predecessors; pooled primary mean
  A02 -6.9 +/- 15.1 nJy (not detected), median-stack diagnostic
  +1.7 nJy, 0/103 groups, planted stack 1.191 PASS (nov-only as
  run); header audit at lag 7 passes 8/10 (A_oct_4 sep 0.00 arcsec
  and A_oct_8 0.31 arcsec fail), lags 8-9 audited 8/10 each and
  stated not measured there (its frozen horizon). Quoted as prior,
  lag 7 not re-measured here.
- muse_lag8mapsm13 (COMPLETE, entry
  `roman-m13-1055-persistence-lag8-latent-template-maps`): lag-8
  only, same ten predecessors; pooled primary mean A02
  -23.5 +/- 15.5 nJy (not detected), median-stack diagnostic
  +2.5 nJy, template-median lag8/lag1 0.06, paired ratio 0.07
  (n=298), 0/103 groups, planted stack 0.941 PASS (nov-only as
  run, oct NO SOURCE diagnosed there); header audit at lag 8
  passes 8/10 (A_oct_4 sep 0.10 arcsec and A_oct_8 0.30 arcsec
  fail), lag 9 audited 8/10 and stated not measured there (its
  frozen horizon). Quoted as prior, lag 8 not re-measured here.
  This task is its distinct lag-9 extension.
- muse_lag4mapsdeep: lags 4-9 maps on deep fields 1049/1062/1084 only
  (disjoint programs). muse_lag5mapsdeep STOPPED as a duplicate of it.
  muse_lag4mapskep/muse_lag5mapskep etc.: Kepler tile 1087 only
  (disjoint).
- Folders code/work/skydex muse_lag9mapsm13 verified absent on kurn
  2026-12-14 before this task (wave-55 launch line in
  progress-muse.md is the only lag9mapsm13 mention; lag-9 folders
  exist for bulge/lmc only, disjoint fields) and created only for
  it. No lag-9 M13 product in skydex_repo/findings or the Skydex
  index (work/skydex_index/findings.csv) on kurn 2026-12-14. No
  stop triggered. Proceeded.

## Pairs (frozen; audited from headers only, see pair_audit.csv)
Same frozen stacking method as the M13 lag-1, lag-2/lag-3, lag-4,
lag-5, lag-6, lag-7 and lag-8 maps, extended to the ninth successor.
A measured (predecessor -> lag-9 successor) pair must satisfy ALL
of: consecutive exposures in the program exposure sequence (lag =
exposure count 9 from the predecessor), same filter as the
predecessor (F146), exposure time within 2% of the predecessor
(66.41 s throughout), every step gap
pred->succ1->succ2->...->succ9 in (0, 15 min), elapsed dt from
predecessor < 90 min, and cumulative pointing-centre separation
from the predecessor > 10 arcsec (the frozen M13 lag-1 separation
rule; the lag-9 latent pixel must look at different sky).
- Predecessors: the ten Sample-A predecessors of PR1419
  (work/muse_m13persistence/pairs.csv, read-only): oct A_oct_4..9 and
  nov A_nov_0..3 (205 arcsec opening-mosaic steps, plus the 18.8
  arcsec oct repointing pair A_oct_8/A_oct_9).
- Audit (00_audit_pairs.py, lags 1-10 computed from headers; lag 9
  is the measured lag, lag 10 is audited and stated but NOT
  measured - horizon limit frozen here): lag 9 passes 8/10. The
  two failures are oct A_oct_4 (pred r0105501001001003001_0002,
  lag-9 separation 0.10 arcsec, dt 831 s; return to the predecessor
  pointing) and oct A_oct_8 (pred r0105501001001010001_0004, lag-9
  separation 0.27 arcsec, dt 808 s). They contribute no lag-9
  template at any grouping, stated as coverage gaps. All passing
  lag-9 pairs: separation 19.0-290.2 arcsec, dt 792-884 s, max
  step gap <=136 s (oct dt 796-818 s, nov dt 792-884 s; 4 usable
  predecessors per block). For the stated horizon: lag 10 passes
  7/10 (A_nov_0 sep 0.07 arcsec, A_oct_4 and A_oct_8 also fail);
  lag 10 is not measured in this task.
- SEPARATED MOSAIC PREDECESSORS ONLY. The same-pointing stare runs
  themselves (the remaining ~1458 F146 exposures of the two blocks)
  are EXCLUDED by design and stated as excluded in the entry, as at
  lags 1-8: no same-pointing latent template is measured or claimed
  here. Cross-filter pairs are likewise excluded.
- Lags 1-8 are not re-stamped. The published M13 lag-1 maps
  (work/muse_m13persistencemap/, read-only) are the lag-1 reference
  for decay ratios; a paired per-target lag9/lag-1 diagnostic uses
  its aperture scalars (aperture_scalars.npz) on the intersection of
  valid targets, labelled diagnostic. Lag 2/lag 3 template medians,
  lag-4, lag-5, lag-6, lag-7 and lag-8 template values from the
  published entries are quoted as priors only.

## Targets (frozen)
- Predecessor target rows are exactly the M13 lag-1 map target list
  (work/muse_m13persistencemap/targets_all.csv, read-only; tid = row
  order there): Sample A, contam1 == False, sep1 > 10 arcsec;
  PRIMARY = saturated (image_flags bit 2) and 16 <= AB_kron < 18;
  NULLPOP = not saturated and 19 <= AB_kron < 21. 918 primary + 1430
  nullpop = 2348 rows. No target enters or leaves because of its
  lag-9 pixels. The A_oct_4 and A_oct_8 rows contribute to no
  lag-9 grouping (pair audit).
- Additional catalogue-only lag-9 contamination exclusions
  (PR920/PR1419 thresholds, frozen here before stamps; L4 catalogues
  by range reads, the PR1419 catread pattern): exclude a target
  from the lag-9 sample if (a) the lag-9 successor catalogue (same
  detector) has a source within 2.5 px of the predecessor pixel
  with aper04 > 0.005*pred_kron and aper04 > 10*aper04_err, or (b)
  ANY intervening successor catalogue (lags 1, 2, 3, 4, 5, 6, 7
  and 8, each at its own exposure from the sequence; contam_mid1/
  contam_mid2 carried from the PR1419 target table at 3 px,
  contam_mid3..contam_mid8 computed here from the lag-3..lag-8
  successor catalogues at 3 px with the same flux test) has a
  source within 3 px passing the same flux test (a bright star that
  sat on the pixel intervening would inject its own latent into
  lag 9; eight intervening exposures are guarded, as in
  lag4mapsdeep over all intervening lags). Excluded rows are
  counted and flagged, not dropped silently. Primary/nullpop
  definitions are unchanged by lag. The two audit-failing
  predecessors (A_oct_4, A_oct_8) have no usable lag-9 successor
  under the frozen separation rule and contribute no rows at all.

## Stamp measurement (frozen; identical to the M13 lag-1 maps stamps_lib)
L2 *_cal.asdf data+dq read by HTTP range requests via calio (calio.py /
stamps_lib.py copied unchanged from the lag-1 maps; nothing written
to disk); nJy/pixel = conversion * pixel_area. For each target at
lag 9 and for two shifted controls at (+37,-29) and (-29,+41) px in
the SAME successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) (integer
  centre; sub-pixel rounding blurs the template by <0.5 px, common
  to centre and controls);
- sky = median of pixels with 16 <= r < 20.5 px, excluding dq!=0 and
  non-finite; stamp -= sky; units nJy/pixel; dq!=0 set NaN;
- a stamp is INVALID if it crosses the image edge, fewer than 100
  sky-ring pixels are usable, any pixel within r<=3 px of centre is
  NaN/non-finite, or >20% of stamp pixels are NaN. Judged
  independently for centre and each control.
Raw stamps (nJy) and kron-normalised stamps retained in work/, not
staged.

## Stacking and amplitudes (frozen; identical estimators to lag-1 maps)
For lag 9, for each group (block, detector, sample) and pooled
per-lag, per-(block) and per-(detector) groups, exactly as the
previous-lag code loops over its lag:
- signal_mean = nanmean(centre stamps) - nanmean(all valid control
  stamps)  [FROZEN HEADLINE ESTIMATOR]
- signal_median = nanmedian(centre) - nanmedian(control) (diagnostic)
- A02 = sum of signal over r <= 1.818 px; A04 = r <= 3.636 px;
  peak = max within r <= 2 px; radial means in
  [0,1),[1,2),[2,3),[3,5),[5,8),[8,12),[12,20) px.
- Errors: bootstrap over targets (seed 20261214, 200 resamples; a
  resampled target carries its valid control stamps), 1-sigma on
  A02/A04.
- MEASURED only if n_valid_centre >= 15; otherwise listed as
  insufficient in the coverage table (counts, not amplitudes).
- Frozen detection rule (per group): DETECTED iff A02 > 3*sigma_boot
  AND the control-only A02 is within 3*sigma_boot of zero.
  Otherwise reported as a limit (A02 +/- sigma_boot), not a
  detection.
- Decay ratios (diagnostic, from template amplitudes): lag9/lag-1 =
  median-stack A02 at lag 9 divided by the published lag-1
  median-stack A02, per pooled/block/detector group; paired
  per-target median of (centre-control A02 at lag 9)/(centre-control
  A02 at lag 1) on the valid intersection, restricted to lag-1
  paired A02 > 30 nJy (the lag2mapsdeep/PR920 restriction).
- Headline per-detector amplitude = normalised A02 (fraction of
  pred kron) of the PRIMARY sample; raw nJy tabulated alongside.
  AB mix (median AB, fraction AB16-17) tabulated per group.

## Planted latent recovery (frozen)
Method as the M13 lag-1 maps / lag4mapsdeep, at lag-9 levels.
Empirical stamps from the brightest valid catalogue source in the
same image (outer-ring sky subtracted via extract(); DQ/non-finite
pixels set to 0 only inside the source stamp before scaling;
expected A02 from that filled stamp), planted at pixels with no
catalogue source within 30 px, DQ clean within r<=5 px of plant
centre, >30 px from edges (plant centre 60..4028 px), plants >=60
px apart. Images: the first lag-9 successor detector-image (sorted
keys) of each block (oct, nov) — 2 images.
- Frozen latent-level set at lag-9 levels: expected A02 cycling
  10/20/40 nJy (the same levels as the M13 lag-2/lag-3, lag-4,
  lag-5, lag-6, lag-7, lag-8 and lag4mapsdeep tasks, kept identical
  so the stack-ratio statistic is comparable across lags; the lag-9
  expectation from the decay ladder lag2/lag1 0.35-0.40,
  lag3/lag1 0.11-0.14, published lag-3 template median 6.0 nJy,
  published lag-4 template median 6.0 nJy, published lag-5 median
  1.1 nJy, published lag-6 median 2.8 nJy, published lag-7 median
  1.7 nJy and published lag-8 median 2.5 nJy, with a further decay
  step, is of order a few nJy or below), 12 plants per image, 24
  total planned.
- FROZEN VERDICT at latent level: PASS iff the STACK ratio (mean
  measured / mean expected over all 24 frozen plants) is in
  [0.80, 1.25]. The pooled median ratio is reported regardless.
  Rationale frozen in advance (as lag4mapsdeep): single-stamp A02
  scatter in the crowded 66 s M13 images is tens of nJy (lag-1
  planted scatter), larger than a 10-40 nJy lag-9 plant, so a
  single-stamp median ratio at these levels is noise-dominated by
  construction; the stack ratio is the level-recovery statistic.
  A FAIL is reported as run.
- Supplementary bright set (expected A02 = 0.001/0.003/0.01/0.03 of
  the source stamp A02, 4 per image), reported separately with the
  original median-ratio band [0.80, 1.25] as at lag 1.
- Source-candidate rule frozen as the lag-1 maps amendment: top 60
  target rows by kron in the same (succ_exp, det) group regardless
  of sample, first valid extract() stamp wins (brightest saturated
  stamps fail validity at their DQ cores); the source stamp is read
  from the predecessor image of that target row at its predecessor
  pixel, as in the previous-lag planted code.

## Figures (frozen plan)
Fig1 maps (lag-9 row): pooled primary MEAN (headline), pooled
primary median (diagnostic), pooled nullpop mean, plus the median
map of the largest measured lag-9 per-detector primary group;
common colour scale in nJy/pixel. Fig2: per-detector lag-9 primary
A02 (normalised top, raw primary-vs-nullpop bottom) with bootstrap
errors. Fig3: pooled radial profiles (lag-9 primary signal,
nullpop signal, lag-9 primary control stack as reference), with
the published lag-1 primary median profile quoted in the caption
text from its radial table if available on disk at figure time
(mechanics only).

## Scope limits stated in advance
Separated mosaic predecessors only (8 of 10 pairs at lag 9); the
same-pointing stare runs EXCLUDED by design (stated above); lag
10 audited (7/10) but NOT measured (horizon limit, stated
here); lag>=11 out of scope; cross-filter pairs and
lag-1 through lag-8 re-measurement out of scope; crowded M13 field
(shifted controls can land on real sources; the median diagnostic
and null population are the safeguards, and mean-stack per-group
amplitudes at small n will be outlier-sensitive - reported as run,
as at lag 1); block and elapsed time partially confounded (oct
lag-9 dt 796-818 s vs nov 792-884 s; oct and nov contribute 4
usable predecessors each, after the A_oct_4 and A_oct_8 audit
failures); integer-centre rounding <0.5 px; predecessor peak
fluence not measured (saturation flag + kron AB, as
PR920/PR1419/lag-1 maps); elapsed time and lag count confounded
(near-constant cadence within a block); eight intervening exposures
can contribute their own latents to the same pixel at lag 9
(guarded by the frozen intervening-catalogue exclusion over lags
1-8, not by any pixel-level separation); expectation stated in
advance (not a result): at lag 9 the pooled primary template is
expected at or below the few-nJy level (published lag-3 median
template 6.0 nJy, published lag-4 median template 6.0 nJy, lag-5
median 1.1 nJy, lag-6 median 2.8 nJy, lag-7 median 1.7 nJy, lag-8
median 2.5 nJy, lag3/lag1 0.14, with further decay) and may fall
below the frozen detection rule in most groups; limits are
reported either way.

## Machine / deliverables
1 worker, gate: wait while 1-min load >= 40, never start at >= 48;
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads =1 set
before numpy import. Own folders only: code/muse_lag9mapsm13,
work/muse_lag9mapsm13, skydex/muse_lag9mapsm13. Kurn only, no Mac
compute (Mac used only to transfer text scripts/figures). No
git/PR. House credit EXACT: discoverer "@pmcao, Anna Cao, Alex
Cao"; found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1
(AI agent)"; measured_by "@pmcao, Anna Cao and Alex Cao, with the
analysis carried out by Muse Ember 1.1 (AI agent) on the public
products". Entry: claim:/reproduce: complete (every staged file
named); images.figure set; staging limits <=95 files, <4 MB total,
<=500 KB per file, <=150 KB per image; planted-bad-file staging
test must trip; offline validator exit 0. Amendments, if any, will
be dated below this line with reasons.

Amendments, if any, will be dated below this line with reasons.

Amendment 2026-12-14 (after the chain run, before staging; mechanics and
wording only, no threshold, selection or estimator change): the planted
recovery as run contains only the 12 nov frozen plants plus 4 nov bright
plants. The first oct lag-9 detector-image (wfi01, succ_exp
r0105501001001004001_0005) yielded NO SOURCE under the frozen top-60
first-valid-stamp rule: a gated diagnostic on kurn (diag_source9.py,
diag_source9.log in the work folder) reproduced that all 17 candidate
predecessor stamps for that detector-image fail the frozen
stamp-validity rules in the predecessor image
(r0105501001001003001_0004, wfi01: 8 saturated primaries with DQ cores,
9 nullpop stamps also invalid). No oct plants were added by changing
the source rule after seeing this. The entry generator states the
as-run counts conditionally (12 nov plants executed, oct untested by
plants; frozen stack ratio 1.129 PASS on the executed nov set, bright
median 1.366) instead of the planned 12-per-image/24-total. Tables
unchanged.
