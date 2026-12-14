# M13 1055 lag-2/lag-3 persistence latent TEMPLATE MAPS (separated mosaic predecessors only) — frozen rules
Date frozen: 2026-12-14, BEFORE any lag-2 or lag-3 successor-image pixel
stamp for this task is read or stacked. (Exposure-header inventory from
data/index/exposures_1055.csv, the published PR1419 pair/target tables
and the published lag-1 template-map tables were used only to design the
selection and the planted levels; no lag-2/lag-3 successor pixel
statistic of any target has been looked at. The audit script is
00_audit_pairs.py, output work/muse_lag2mapsm13/pair_audit.csv.)

## Novelty / dedup (checked 2026-12-14 on kurn; stop-check first)
- PR1419, Skydex `roman-m13-persistence-latent-measurement`
  (code/muse_m13persistence): aperture BRACKET medians at lags 1-3 from
  the ten separated-pointing predecessors (saturated decay lag2/lag1
  0.35-0.40, lag3/lag1 0.11-0.14 by diff-of-medians). Aperture scalars,
  no 2D stacked template map at any lag. Its lag-2/lag-3 bracket values
  are quoted here as priors, not refit as the headline.
- muse_m13persistencemap (all on disk, entry
  `roman-m13-1055-persistence-latent-template-maps`): 2D lag-1 template
  MAPS for program 1055 from the same ten separated predecessors;
  its RULES state "Lag >= 2: excluded from the headline maps". This task
  is the lag-2/lag-3 extension of that frozen stacking method to the
  same ten predecessors: a distinct product, not a re-run of the lag-1
  maps. Lag-1 template amplitudes are the published reference for decay
  ratios, not re-measured.
- muse_lag2mapsdeep (deep fields 1049/1062/1084, lag-2/lag-3 maps):
  disjoint programs; no 1055 target or number is re-measured or pooled.
  Grep of all muse_*persist* folders: every per-program persistencemap
  product states lag-1 only, and no M13 lag>=2 map product exists.
  The parallel 1087 lag>=2 maps agent, if any, covers Kepler only.
  Proceeded.

## Pairs (frozen; audited from headers only, see pair_audit.csv)
Same frozen stacking method as the M13 lag-1 maps, successors extended
to lag 2/3. A measured (predecessor -> lag-L successor) pair must satisfy
ALL of: consecutive exposures in the program exposure sequence (steps of
one exposure each, lag = exposure count from the predecessor), same
filter as the predecessor (F146), exposure time within 2% of the
predecessor (66.41 s throughout), and cumulative pointing-centre
separation from the predecessor > 10 arcsec (the frozen M13 lag-1
separation rule; the lag>=2 latent pixel must look at different sky).
- Predecessors: the ten Sample-A predecessors of PR1419
  (work/muse_m13persistence/pairs.csv, read-only): oct block indices
  1,3,5,7 (205 arcsec opening-mosaic steps) and 443,444 (18.8 arcsec
  repointing); nov block indices 2,5,8,11 (205 arcsec steps).
- Audit (00_audit_pairs.py): lag 2 passes 9/10 and lag 3 passes 9/10.
  The one failure at both lags is oct 443 (A_oct_8): sep2 0.19 arcsec,
  sep3 0.35 arcsec (return to ~the predecessor pointing). It contributes
  no lag-2 or lag-3 template at any grouping, stated as a coverage gap.
  All other pairs: sep2 19.0-205.3 arcsec, sep3 18.9-290.2 arcsec,
  dt from predecessor 186-218 s at lag 2 and 268-300 s at lag 3.
- SEPARATED MOSAIC PREDECESSORS ONLY. The same-pointing stare runs
  themselves (the remaining ~1458 F146 exposures of the two blocks) are
  EXCLUDED by design and stated as excluded in the entry, as at lag 1:
  no same-pointing latent template is measured or claimed here.
  Cross-filter pairs are likewise excluded.
- Lag 1 is not re-stamped. The published M13 lag-1 maps
  (work/muse_m13persistencemap/, read-only) are the lag-1 reference for
  decay ratios; a paired per-target lagL/lag-1 diagnostic uses its
  aperture scalars (aperture_scalars.npz) on the intersection of valid
  targets, labelled diagnostic.

## Targets (frozen)
- Predecessor target rows are exactly the M13 lag-1 map target list
  (work/muse_m13persistencemap/targets_all.csv, read-only; tid = row
  order there): Sample A, contam1 == False, sep1 > 10 arcsec; PRIMARY =
  saturated (image_flags bit 2) and 16 <= AB_kron < 18; NULLPOP = not
  saturated and 19 <= AB_kron < 21. 918 primary + 1430 nullpop = 2348
  rows. No target enters or leaves because of its lag-2/lag-3 pixels.
  The oct-443 (A_oct_8) rows contribute to neither lag (pair audit).
- Additional catalogue-only lag-L contamination exclusions (PR920/PR1419
  thresholds, frozen here before stamps; L4 catalogues by range reads,
  the PR1419 catread pattern): for lag L, exclude a target from the
  lag-L sample if (a) the lag-L successor catalogue (same detector) has
  a source within 2.5 px of the predecessor pixel with
  aper04 > 0.005*pred_kron and aper04 > 10*aper04_err, or (b) any
  intervening successor catalogue (lag 1 for lag 2, already stored as
  contam_mid1 in the PR1419 target table; lags 1-2 for lag 3,
  contam_mid1/contam_mid2) has a source within 3 px passing the same
  flux test (a bright star that sat on the pixel intervening would
  inject its own lag-1 latent into this lag). Excluded rows are counted
  and flagged, not dropped silently. Primary/nullpop definitions are
  unchanged by lag.

## Stamp measurement (frozen; identical to the M13 lag-1 maps stamps_lib)
L2 *_cal.asdf data+dq read by HTTP range requests (nothing written to
disk); nJy/pixel = conversion * pixel_area. For each target at each lag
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
For each group (lag, block, detector, sample) and pooled per-lag,
per-(lag,block) and per-(lag,detector) groups:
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
- Decay ratios (diagnostic, from template amplitudes): lagL/lag-1 =
  median-stack A02 at lag L divided by the published lag-1 median-stack
  A02, per pooled/block/detector group; paired per-target median of
  (centre-control A02 at lag L)/(centre-control A02 at lag 1) on the
  valid intersection, restricted to lag-1 paired A02 > 30 nJy (the
  lag2mapsdeep/PR920 restriction).
- Headline per-detector amplitude = normalised A02 (fraction of pred
  kron) of the PRIMARY sample; raw nJy tabulated alongside. AB mix
  (median AB, fraction AB16-17) tabulated per group.

## Planted latent recovery (frozen)
Method as the M13 lag-1 maps / lag2mapsdeep, at lag>=2 levels. Empirical
stamps from the brightest valid catalogue source in the same image
(outer-ring sky subtracted via extract(); DQ/non-finite pixels set to 0
only inside the source stamp before scaling; expected A02 from that
filled stamp), planted at pixels with no catalogue source within 30 px,
DQ clean within r<=5 px of plant centre, >30 px from edges (plant centre
60..4028 px), plants >=60 px apart. Images: the first lag-2 successor
detector-image (sorted keys) of each block (oct, nov) — 2 images.
- Frozen latent-level set at lag>=2 levels: expected A02 cycling
  10/20/40 nJy (the PR1419 expectation: lag-2 bracket ~0.35-0.40 of the
  ~43 nJy pooled lag-1 median template, i.e. ~15 nJy; lag-3 ~5 nJy),
  12 plants per image, 24 total.
- FROZEN VERDICT at latent level: PASS iff the STACK ratio (mean
  measured / mean expected over all 24 frozen plants) is in [0.80, 1.25].
  The pooled median ratio is reported regardless. Rationale frozen in
  advance (as lag2mapsdeep): single-stamp A02 scatter in the crowded
  66 s M13 images is tens of nJy (lag-1 planted scatter), larger than a
  10-40 nJy lag>=2 plant, so a single-stamp median ratio at these levels
  is noise-dominated by construction; the stack ratio is the
  level-recovery statistic at lag>=2 levels. A FAIL is reported as run.
- Supplementary bright set (expected A02 = 0.001/0.003/0.01/0.03 of the
  source stamp A02, 4 per image), reported separately with the original
  median-ratio band [0.80, 1.25] as at lag 1.
- Source-candidate rule frozen as the lag-1 maps amendment: top 60
  target rows by kron in the same (succ_exp, det) group regardless of
  sample, first valid extract() stamp wins (brightest saturated stamps
  fail validity at their DQ cores).

## Figures (frozen plan)
Fig1 maps: lag-2 pooled primary MEAN (headline), lag-2 pooled primary
median, lag-2 pooled nullpop mean, lag-3 pooled primary MEAN, lag-3
pooled primary median, lag-3 pooled nullpop mean, plus median maps for
the largest measured lag-2 and lag-3 per-detector primary groups; common
colour scale in nJy/pixel. Fig2: per-detector lag-2 and lag-3 primary
A02 (normalised top, raw primary-vs-nullpop bottom) with bootstrap
errors. Fig3: pooled radial profiles by lag (primary signal, nullpop
signal, control stack).

## Scope limits stated in advance
Separated mosaic predecessors only (9 of 10 pairs at each lag); the
same-pointing stare runs EXCLUDED by design (stated above); lag>=4,
cross-filter pairs and lag-1 re-measurement out of scope; crowded M13
field (shifted controls can land on real sources; the median diagnostic
and null population are the safeguards, and mean-stack per-group
amplitudes at small n will be outlier-sensitive — reported as run, as at
lag 1); block and elapsed time partially confounded (oct lag-2 dt
186-199 s vs nov 205-218 s; oct contributes 5 usable predecessors at
each lag, nov 4, after the oct-443 audit failure); integer-centre
rounding <0.5 px; predecessor peak fluence not measured (saturation
flag + kron AB, as PR920/PR1419/lag-1 maps); elapsed time and lag count
confounded (near-constant cadence within a block); two intervening
exposures can contribute their own latents to the same pixel at lag 3
(guarded by the frozen intervening-catalogue exclusion, not by any
pixel-level separation).

## Machine / deliverables
1 worker, gate: wait while 1-min load >= 40, never start at >= 48;
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads =1 set before
numpy import. Own folders only: code/muse_lag2mapsm13,
work/muse_lag2mapsm13, skydex/muse_lag2mapsm13. Kurn only, no Mac
compute. No git/PR. House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons.

Amendment 2026-12-14 (figures, presentation only, after viewing fig1/fig2): fig2 y-ranges are clipped to the bulk of detectors with wfi18 (lag-2 norm -87 +/- 66 and lag-3 -114 +/- 88 in units of 1e-5; raw -339 +/- 270 and -529 +/- 452 nJy, tabulated in full) annotated as off scale, as in the M13 lag-1 fig2. No statistic, threshold or headline number changes.
