# M13 1055 lag-4 persistence latent TEMPLATE MAP (separated mosaic predecessors only) — frozen rules
Date frozen: 2026-12-14, BEFORE any lag-4 successor-image pixel stamp for
this task is read or stacked. (Exposure-header inventory from
data/index/exposures_1055.csv, the PR1419 pair/target tables, the
published M13 lag-1 template-map tables, and the lag-2/lag-3 tasks'
frozen geometry were used only to design the selection and the planted
levels; no lag-4 successor pixel statistic of any target has been
looked at. The header-only audit is code/muse_lag4mapsm13/00_audit_pairs.py,
output work/muse_lag4mapsm13/pair_audit.csv; it runs before this freeze
and its lag-1..3 separations/dt reproduce PR1419 pairs.csv exactly,
max abs sep difference 0.0 arcsec, max abs dt difference <1e-13 s, all
successor exposure names matching.)

## Novelty / dedup (checked 2026-12-14 on kurn; stop-check first)
- PR1419, Skydex `roman-m13-persistence-latent-measurement`
  (code/muse_m13persistence): aperture BRACKET medians at lags 1-3 from
  the ten separated-pointing predecessors (saturated decay lag2/lag1
  0.35-0.40, lag3/lag1 0.11-0.14 by diff-of-medians). Aperture scalars,
  no 2D stacked template map at any lag, no lag-4 value. Quoted as prior.
- muse_m13persistencemap (all on disk, entry
  `roman-m13-1055-persistence-latent-template-maps`, lag-1 maps): its
  RULES state "Lag >= 2: excluded from the headline maps". Lag-1 template
  amplitudes are the published reference for decay ratios, not re-measured.
- muse_lag2mapsm13 (lag-2/lag-3 M13 maps draft, in progress on disk at
  freeze time with no final template tables): its RULES scope states
  "lag>=4 ... out of scope". This task is its distinct lag-4 extension.
  Its pair/target geometry (same ten predecessors, same target list) is
  reused read-only; its lag-2/lag-3 template numbers are not quoted
  numerically here because no final tables exist on disk at freeze time
  (PR1419 bracket ratios are quoted instead).
- muse_lag4mapsdeep (deep fields 1049/1062/1084, lags 4-9 maps, in
  progress): disjoint programs; its frozen stacking method (same-filter
  equal-exptime separated successors, step-gap and dt limits, intervening
  catalogue exclusions over ALL intervening lags, planted stack-ratio
  verdict) is the method template for the lag horizon here, applied to
  M13's own frozen lag-1 geometry. muse_lag4mapskep is Kepler tile 1087
  lag-4 only (disjoint). Grep of skydex_repo/findings on 2026-12-14: no
  lag-4/lag4 filename or content anywhere, and no M13 lag-4 product;
  work/muse_lag2maps*/RULES.md all state lag>=4 out of scope except the
  lag4maps* tasks, none of which covers program 1055. No stop triggered.
  Proceeded.

## Pairs (frozen; audited from headers only, see pair_audit.csv)
Same frozen stacking method as the M13 lag-1 and lag-2/lag-3 maps,
extended to the fourth successor, with the lag4mapsdeep horizon
criteria added. A measured (predecessor -> lag-4 successor) pair must
satisfy ALL of: consecutive exposures in the program exposure sequence
(lag = exposure count 4 from the predecessor), same filter as the
predecessor (F146), exposure time within 2% of the predecessor
(66.41 s throughout), every step gap pred->succ1->succ2->succ3->succ4
in (0, 15 min), elapsed dt from predecessor < 90 min, and cumulative
pointing-centre separation from the predecessor > 10 arcsec (the frozen
M13 lag-1 separation rule; the lag-4 latent pixel must look at
different sky).
- Predecessors: the ten Sample-A predecessors of PR1419
  (work/muse_m13persistence/pairs.csv, read-only): oct A_oct_4..9 and
  nov A_nov_0..3 (205 arcsec opening-mosaic steps, plus the 18.8 arcsec
  oct repointing pair A_oct_8/A_oct_9).
- Audit (00_audit_pairs.py, lags 1-9 computed from headers; lag 4 is
  the measured lag, lags 5-9 are audited and stated but NOT measured —
  horizon limit frozen here): lag 4 passes 9/10. The one failure is
  oct A_oct_8 (pred r0105501001001010001_0004): lag-4 separation
  0.30 arcsec (return to ~ the predecessor pointing). It contributes
  no lag-4 template at any grouping, stated as a coverage gap. All
  passing lag-4 pairs: separation 19.0-290.2 arcsec, dt 350-432 s,
  max step gap <=136 s. For the stated horizon: lags 5 and 6 pass 9/10,
  lags 7-9 pass 8/10 (A_oct_4 returns to 0.00-0.10 arcsec at lags 7-9);
  none of lags 5-9 is measured in this task.
- SEPARATED MOSAIC PREDECESSORS ONLY. The same-pointing stare runs
  themselves (the remaining ~1458 F146 exposures of the two blocks) are
  EXCLUDED by design and stated as excluded in the entry, as at lags
  1-3: no same-pointing latent template is measured or claimed here.
  Cross-filter pairs are likewise excluded.
- Lag 1 is not re-stamped. The published M13 lag-1 maps
  (work/muse_m13persistencemap/, read-only) are the lag-1 reference for
  decay ratios; a paired per-target lag4/lag-1 diagnostic uses its
  aperture scalars (aperture_scalars.npz) on the intersection of valid
  targets, labelled diagnostic.

## Targets (frozen)
- Predecessor target rows are exactly the M13 lag-1 map target list
  (work/muse_m13persistencemap/targets_all.csv, read-only; tid = row
  order there): Sample A, contam1 == False, sep1 > 10 arcsec; PRIMARY =
  saturated (image_flags bit 2) and 16 <= AB_kron < 18; NULLPOP = not
  saturated and 19 <= AB_kron < 21. 918 primary + 1430 nullpop = 2348
  rows. No target enters or leaves because of its lag-4 pixels.
  The A_oct_8 rows contribute to no lag-4 grouping (pair audit).
- Additional catalogue-only lag-4 contamination exclusions (PR920/PR1419
  thresholds, frozen here before stamps; L4 catalogues by range reads,
  the PR1419 catread pattern): exclude a target from the lag-4 sample if
  (a) the lag-4 successor catalogue (same detector) has a source within
  2.5 px of the predecessor pixel with aper04 > 0.005*pred_kron and
  aper04 > 10*aper04_err, or (b) ANY intervening successor catalogue
  (lags 1, 2 and 3, each at its own exposure from the sequence;
  contam_mid1/contam_mid2 carried from the PR1419 target table at 3 px,
  contam_mid3 computed here from the lag-3 successor catalogue at 3 px
  with the same flux test) has a source within 3 px passing the same
  flux test (a bright star that sat on the pixel intervening would
  inject its own latent into lag 4; three intervening exposures are
  guarded, as in lag4mapsdeep over all intervening lags). Excluded rows
  are counted and flagged, not dropped silently. Primary/nullpop
  definitions are unchanged by lag.

## Stamp measurement (frozen; identical to the M13 lag-1 maps stamps_lib)
L2 *_cal.asdf data+dq read by HTTP range requests via calio (calio.py /
stamps_lib.py copied unchanged from the lag-1 maps; nothing written to
disk); nJy/pixel = conversion * pixel_area. For each target at lag 4
and for two shifted controls at (+37,-29) and (-29,+41) px in the SAME
successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) (integer
  centre; sub-pixel rounding blurs the template by <0.5 px, common to
  centre and controls);
- sky = median of pixels with 16 <= r < 20.5 px, excluding dq!=0 and
  non-finite; stamp -= sky; units nJy/pixel; dq!=0 set NaN;
- a stamp is INVALID if it crosses the image edge, fewer than 100
  sky-ring pixels are usable, any pixel within r<=3 px of centre is
  NaN/non-finite, or >20% of stamp pixels are NaN. Judged independently
  for centre and each control.
Raw stamps (nJy) and kron-normalised stamps retained in work/, not staged.

## Stacking and amplitudes (frozen; identical estimators to lag-1 maps)
For lag 4, for each group (block, detector, sample) and pooled per-lag,
per-(block) and per-(detector) groups, exactly as the lag-2/lag-3 code
loops over its lags:
- signal_mean = nanmean(centre stamps) - nanmean(all valid control stamps)
  [FROZEN HEADLINE ESTIMATOR]
- signal_median = nanmedian(centre) - nanmedian(control) (diagnostic)
- A02 = sum of signal over r <= 1.818 px; A04 = r <= 3.636 px;
  peak = max within r <= 2 px; radial means in
  [0,1),[1,2),[2,3),[3,5),[5,8),[8,12),[12,20) px.
- Errors: bootstrap over targets (seed 20261214, 200 resamples; a
  resampled target carries its valid control stamps), 1-sigma on A02/A04.
- MEASURED only if n_valid_centre >= 15; otherwise listed as
  insufficient in the coverage table (counts, not amplitudes).
- Frozen detection rule (per group): DETECTED iff A02 > 3*sigma_boot AND
  the control-only A02 is within 3*sigma_boot of zero. Otherwise
  reported as a limit (A02 +/- sigma_boot), not a detection.
- Decay ratios (diagnostic, from template amplitudes): lag4/lag-1 =
  median-stack A02 at lag 4 divided by the published lag-1 median-stack
  A02, per pooled/block/detector group; paired per-target median of
  (centre-control A02 at lag 4)/(centre-control A02 at lag 1) on the
  valid intersection, restricted to lag-1 paired A02 > 30 nJy (the
  lag2mapsdeep/PR920 restriction).
- Headline per-detector amplitude = normalised A02 (fraction of pred
  kron) of the PRIMARY sample; raw nJy tabulated alongside. AB mix
  (median AB, fraction AB16-17) tabulated per group.

## Planted latent recovery (frozen)
Method as the M13 lag-1 maps / lag4mapsdeep, at lag-4 levels. Empirical
stamps from the brightest valid catalogue source in the same image
(outer-ring sky subtracted via extract(); DQ/non-finite pixels set to 0
only inside the source stamp before scaling; expected A02 from that
filled stamp), planted at pixels with no catalogue source within 30 px,
DQ clean within r<=5 px of plant centre, >30 px from edges (plant centre
60..4028 px), plants >=60 px apart. Images: the first lag-4 successor
detector-image (sorted keys) of each block (oct, nov) — 2 images.
- Frozen latent-level set at lag-4 levels: expected A02 cycling
  10/20/40 nJy (the same levels as the M13 lag-2/lag-3 and lag4mapsdeep
  tasks, kept identical so the stack-ratio statistic is comparable
  across lags; the lag-4 expectation from the PR1419 decay ladder,
  lag3/lag1 0.11-0.14 of the ~43 nJy pooled lag-1 median template with
  a further decay step, is at or below the lag-3 level, i.e. of order
  a few nJy), 12 plants per image, 24 total.
- FROZEN VERDICT at latent level: PASS iff the STACK ratio (mean
  measured / mean expected over all 24 frozen plants) is in [0.80, 1.25].
  The pooled median ratio is reported regardless. Rationale frozen in
  advance (as lag4mapsdeep): single-stamp A02 scatter in the crowded
  66 s M13 images is tens of nJy (lag-1 planted scatter), larger than a
  10-40 nJy lag-4 plant, so a single-stamp median ratio at these levels
  is noise-dominated by construction; the stack ratio is the
  level-recovery statistic. A FAIL is reported as run.
- Supplementary bright set (expected A02 = 0.001/0.003/0.01/0.03 of the
  source stamp A02, 4 per image), reported separately with the original
  median-ratio band [0.80, 1.25] as at lag 1.
- Source-candidate rule frozen as the lag-1 maps amendment: top 60
  target rows by kron in the same (succ_exp, det) group regardless of
  sample, first valid extract() stamp wins (brightest saturated stamps
  fail validity at their DQ cores); the source stamp is read from the
  predecessor image of that target row at its predecessor pixel, as in
  the lag-2/lag-3 planted code.

## Figures (frozen plan)
Fig1 maps (lag-4 row): pooled primary MEAN (headline), pooled primary
median (diagnostic), pooled nullpop mean, plus the median map of the
largest measured lag-4 per-detector primary group; common colour scale
in nJy/pixel. Fig2: per-detector lag-4 primary A02 (normalised top,
raw primary-vs-nullpop bottom) with bootstrap errors. Fig3: pooled
radial profiles (lag-4 primary signal, nullpop signal, lag-4 primary
control stack as reference), with the published lag-1 primary median
profile quoted in the caption text from its radial table if available
on disk at figure time (mechanics only).

## Scope limits stated in advance
Separated mosaic predecessors only (9 of 10 pairs at lag 4); the
same-pointing stare runs EXCLUDED by design (stated above); lags 5-9
audited (9/10, 9/10, 8/10, 8/10, 8/10) but NOT measured (horizon limit,
stated here); lag>=10 out of scope; cross-filter pairs and lag-1/2/3
re-measurement out of scope; crowded M13 field (shifted controls can
land on real sources; the median diagnostic and null population are
the safeguards, and mean-stack per-group amplitudes at small n will be
outlier-sensitive — reported as run, as at lag 1); block and elapsed
time partially confounded (oct lag-4 dt 350-376 s vs nov 382-432 s;
oct contributes 5 usable predecessors, nov 4, after the A_oct_8 audit
failure); integer-centre rounding <0.5 px; predecessor peak fluence
not measured (saturation flag + kron AB, as PR920/PR1419/lag-1 maps);
elapsed time and lag count confounded (near-constant cadence within a
block); three intervening exposures can contribute their own latents
to the same pixel at lag 4 (guarded by the frozen
intervening-catalogue exclusion over lags 1-3, not by any pixel-level
separation); expectation stated in advance (not a result): at lag 4
the pooled primary template is expected at or below the few-nJy level
(PR1419 lag-3 bracket ~0.11-0.14 of lag 1) and may fall below the
frozen detection rule in most groups; limits are reported either way.

## Machine / deliverables
1 worker, gate: wait while 1-min load >= 40, never start at >= 48;
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads =1 set before
numpy import. Own folders only: code/muse_lag4mapsm13,
work/muse_lag4mapsm13, skydex/muse_lag4mapsm13. Kurn only, no Mac
compute (Mac used only to transfer text scripts/figures). No git/PR.
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Entry: claim:/reproduce: complete (every staged file named);
images.figure set; staging limits <=95 files, <4 MB total, <=500 KB
per file, <=150 KB per image; planted-bad-file staging test must trip;
offline validator exit 0. Amendments, if any, will be dated below this
line with reasons.

## Amendment 2026-12-14 (display mechanics only, after agent viewing of fig1)
Fig1 colour scale is set by the pooled primary median map crop maximum
(as in the published Kepler lag-2/lag-3 maps) and the four panels are
laid out in a single row; the mean-stack panels saturate under
single-stamp outliers and the caption says so. No target, stamp,
amplitude, threshold or verdict changed by this amendment.
