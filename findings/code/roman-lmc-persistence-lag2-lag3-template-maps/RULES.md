# Persistence lag-2/lag-3 latent TEMPLATE MAPS, LMC fields 1006/1018 — frozen rules
Date frozen: 2026-12-14, BEFORE any lag-2 or lag-3 successor-image pixel
stamp for this task is read or stacked. (Exposure-header inventory,
cached-catalogue target list from the lag-1 LMC map task, and the
published lag-1 template tables were used only to design the pair/target
selection and the planted levels; no lag-2/lag-3 successor pixel statistic
of any target has been looked at. The audit script is 00_audit_pairs.py,
outputs work/muse_lag2mapslmc/pair_audit.csv and audit_summary.txt.)

## Novelty / dedup (checked 2026-12-14 on kurn; stop-check first)
- roman-lmc-persistence-latent-template-maps (muse_lmcpersistencemap,
  lag-1 maps complete, quantified null): 2D lag-1 template MAPS for
  programs 1006/1018. Its RULES and entry state lag>=2 excluded
  ("Lag 1 only ... lag>=2: excluded"; entry "Left out: Lag 2 and lag 3
  templates ... this is a lag-1 map product only"). This task is the
  distinct lag-2/lag-3 extension of that frozen stacking method to the
  LMC fields: a different product, not a re-run of the lag-1 maps.
- roman-wfi-persistence-decay-law (muse_persistence, PR920): forced
  APERTURE medians at lags 1-3 for deep fields 1049/1084 only (lag2/lag1
  paired median 0.20; lag3/lag1 0.13 by ratio of medians). Aperture
  scalars, not 2D stacked template maps; no LMC lag-2/3 measurement.
  Quoted as prior, not refit.
- muse_lag2mapsdeep (wave 44, materialized on kurn): lag-2/lag-3 template
  maps for the deep fields 1049/1062/1084 only (same frozen stacking
  method, disjoint fields); parallel lag-2 map agents cover Kepler,
  bulge and M13 fields only. Grep of skydex_repo/findings and of all
  muse_*persist* / muse_lag2* folders (2026-12-14): NO LMC lag-2/lag-3
  map product exists. Proceeded; if an LMC lag>=2 map product appears in
  a later folder this task stops and says so.
- Distinct deliverable: 2D lag-2 and lag-3 latent TEMPLATE maps per
  (lag, filter, detector) for program 1006 from stacked successor stamps
  at the exact predecessor detector pixel minus stacked shifted-control
  stamps from the same successor images, with template amplitudes,
  radial profiles, bootstrap errors, a frozen null-population template
  per lag, lag2/lag1 and lag3/lag1 decay ratios of the template
  amplitudes against the published lag-1 LMC maps, and planted recovery
  at lag>=2 flux levels through the same stamp pipeline.

## Separated lag>=2 pair audit (frozen outcome, 00_audit_pairs.py)
Header inventory only (exposure times, filters, pointings, via the
release visit index for 1006 and data/index/exposures_1018.csv):
- Program 1006: 744 exposures, 8 filters x 93, 66.41 s (60.09 s for the
  F146 block), step gaps 1.8-4.3 min, step shifts median 66.8 arcsec.
  All-pred windows passing the frozen rule below: lag 2 = 712/742,
  lag 3 = 696/741. Separated lag>=2 repeats are abundant in 1006.
- Program 1018: 865 F146 exposures in three segments at different
  pointings/rolls (216 on 2026-11-17 roll ~153.6 deg; single 19.0 s
  tile-jump exposure roll 114.8 deg; 648 on 2026-11-29/30 roll
  166.4 deg). Within-segment consecutive shifts median 0.30 arcsec =
  same pointing: at any lag the star still occupies (nearly) the
  predecessor pixel, so a latent template cannot be separated there.
  All-pred windows passing the frozen rule: lag 2 = 0/863, lag 3 =
  0/862. The only separated transitions are segment-A last -> tile jump
  (10.71 min, shift 72834 arcsec, exptimes 66.41 -> 18.97 s, unequal)
  and tile jump -> segment-B first (12.0 days). Program 1018 therefore
  has NO qualifying separated lag-2 or lag-3 pair and is NOT measured
  at lag>=2: a stated coverage gap. No 1018 successor stamp is read.

## Pairs (frozen)
A measured (predecessor -> lag-L successor) pair must satisfy ALL of:
consecutive exposures in the program exposure sequence (steps of one
exposure each, lag = exposure count from the predecessor), same filter
as the predecessor, exposure time within 2% of the predecessor, every
step gap < 15 min, and cumulative pointing-centre shift from the
predecessor > 60 arcsec (so the latent pixel looks at different sky).
- 1006 (the only measured program at lag>=2): the exact 16 lag-1 pairs
  of muse_lmcpersistencemap (earliest two separated lag-1 pairs per
  filter, work/muse_lmcpersistencemap/pairs_selected.csv grp=1006,
  read-only). Lag-2 successor = pred+2, lag-3 successor = pred+3 in the
  1006 exposure sequence. Audit: all 16 pairs pass for BOTH lags (same
  filter, equal exptime, step shifts 66.8 arcsec, cumulative shifts
  133.6 arcsec at lag 2 and 200.4 arcsec at lag 3, dt from predecessor
  3.6-4.0 min at lag 2 and 5.4-5.9 min at lag 3). Headline pooled per
  lag = program 1006 (all 8 filters, all 18 detectors).
- 1018: zero qualifying lag-2/lag-3 pairs by the audit above (0/863 and
  0/862 all-pred windows). Within-epoch same-pointing repeats are
  excluded by design (stated here and in the entry); the separated
  transition windows fail the equal-exptime or every-step-gap rule.
  No cross-filter, unequal-exptime or long-gap successor is substituted.
- Lag 1 is not re-stamped. The published lag-1 LMC template tables
  (work/muse_lmcpersistencemap, read-only) are the lag-1 reference for
  decay ratios; a paired per-target lagL/lag-1 diagnostic uses the
  lag-1 aperture scalars (aperture_scalars.npz, read-only) on the
  intersection of valid targets, labelled diagnostic.

## Targets (frozen)
- Predecessor target rows are exactly the muse_lmcpersistencemap target
  list restricted to grp == 1006 (work/muse_lmcpersistencemap/
  targets_all.csv, read-only; row order preserved as tid for the paired
  lag-1 diagnostic): isolated predecessors, lag-1 successor-clean,
  PRIMARY = saturated flag (image_flags bit 2) and 16 <= AB_kron < 18;
  NULLPOP = not saturated and 19 <= AB_kron < 21, capped at 30 per
  (filter, detector) (10296 predecessor rows: 5976 primary, 4320
  nullpop). No target enters or leaves because of its lag-2/lag-3 pixels.
- Additional catalogue-only lag-L contamination exclusions (deep-field
  lag-2 rules, frozen here before stamps): for lag L, exclude a target
  from the lag-L sample if (a) the lag-L successor catalogue (same
  detector) has a source within 2.5 px of the predecessor pixel with
  aper04 > 0.005*pred_kron and aper04 > 10*aper04_err, or (b) any
  intervening successor catalogue (lag 1 for lag 2; lags 1-2 for lag 3)
  has a source within 3 px passing the same flux test (a bright star
  that sat on the pixel intervening would inject its own lag-1 latent
  into this lag). Catalogues are read by HTTP range (catread pattern);
  excluded rows are counted and flagged, not dropped silently.

## Stamp measurement (frozen; identical to the lag-1 LMC maps / stamps_lib)
L2 *_cal.asdf data+dq read by HTTP range requests via the copied calio
pattern (nothing written to disk); nJy/pixel = conversion * pixel_area.
For each target at each lag and for two shifted controls at (+37,-29)
and (-29,+41) px in the SAME successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) in detector
  coordinates (integer centre; sub-pixel rounding disclosed as in the
  lag-1 maps);
- sky = median of stamp pixels with 16 <= r < 20.5 px, excluding dq!=0
  and non-finite pixels; stamp -= sky; units nJy/pixel; dq!=0 -> NaN;
- INVALID if it crosses the image edge, fewer than 100 sky-ring pixels
  usable, any pixel within r<=3 px of centre NaN/non-finite, or >20%
  of stamp pixels NaN. Centre and controls judged independently.
Raw stamps and kron-normalised stamps both retained in work/ (not staged).

## Stacking and amplitudes (frozen; identical estimators to the lag-1 maps)
For each group (lag, filter, detector, sample) and pooled per-(lag,
detector), per-(lag,filter), per-(lag,program=1006) and per-lag overall
groups:
- signal_mean = nanmean(centre stamps) - nanmean(all valid control stamps)
- signal_median = nanmedian(centre) - nanmedian(control) (diagnostic)
- A02 = sum of signal_mean over centre distance <=1.818 px; A04 = r<=3.636 px;
  peak = max within r<=2 px; radial means in [0,1),[1,2),[2,3),[3,5),
  [5,8),[8,12),[12,20) px.
- Errors: bootstrap over targets (seed 20261214, 200 resamples; a
  resampled target carries its valid control stamps), 1-sigma on A02/A04.
- MEASURED only if n_valid_centre >= 15; otherwise listed as
  insufficient in the coverage table (counts, not amplitudes).
- Frozen detection rule (per group): DETECTED if A02 > 3*sigma_boot AND
  control-only A02 within 3*sigma_boot of zero. Otherwise reported as a
  limit (A02 +/- sigma_boot), not a detection.
- Decay ratios (diagnostic, from template amplitudes): lagL/lag-1 =
  median-stack A02 at lag L divided by lag-1 median-stack A02 of
  muse_lmcpersistencemap, per pooled/filter/detector group; paired
  per-target median of (centre-control A02 at lag L)/(centre-control
  A02 at lag 1) on the valid intersection, restricted to lag-1 paired
  A02 > 30 nJy as in the deep-field decay law.

## Planted latent recovery (frozen)
Empirical stamps from the brightest isolated catalogue source in the
same image (outer-ring sky subtracted via extract(); DQ/non-finite
pixels set to 0 only inside the source stamp before scaling; expected
A02 from that filled stamp), planted at pixels with no catalogue source
within 15 px, DQ clean within r<=5 px of plant centre, >30 px from
edges, plants >=60 px apart; source isolation >12 px. (Dense-field
geometry frozen here in advance, following the dated 2026-12-14
mechanics amendment of the lag-1 LMC planted test: in these crowded
images the sparse-field 25/30 px geometry is unattainable.) Images:
the first 3 lag-2 successor detector-images of the program 1006 sample
(sorted prog, succ_exp, filt, det keys).
- Frozen latent-level set at lag>=2 levels: expected A02 cycling
  10/20/40 nJy (the deep-field lag-2 expectation is ~0.2 x the lag-1
  pooled median template; the LMC lag-1 primary median-stack A02 is
  +29 nJy, so lag-2/lag-3 expectations are of order 4-6 nJy and
  10/20/40 nJy brackets them), 12 plants per image, 36 total.
- FROZEN VERDICT at latent level: PASS iff the STACK ratio (mean
  measured / mean expected over all 36 frozen plants) is in
  [0.80, 1.25]. The pooled median ratio and per-image stack ratios are
  reported regardless. Rationale frozen in advance (deep-field lag-2
  rule): single-stamp A02 scatter in the dense 66 s LMC images was
  ~275 nJy in the lag-1 planted test, larger than a 10-40 nJy lag-2
  plant, so a single-stamp median ratio at these levels is
  noise-dominated by construction; the stack ratio is the
  level-recovery statistic at lag>=2 levels. A FAIL is reported as run.
- Supplementary bright set (expected A02 = 0.001/0.003/0.01/0.03 of the
  source stamp A02, 4 per image), reported separately with the original
  median-ratio band [0.80, 1.25] as in the lag-1 maps.

## Figures (frozen plan)
Fig1 maps: lag-2 pooled primary MEAN (headline), lag-2 pooled primary
median, lag-2 pooled nullpop mean, lag-3 pooled primary MEAN, lag-3
pooled primary median, lag-3 pooled nullpop mean, plus median maps for
the largest measured lag-2 and lag-3 (filter,detector) groups; common
colour scale in nJy/pixel. Fig2: per-detector lag-2 and lag-3 primary
A02 (normalised top, raw primary-vs-nullpop bottom) with bootstrap
errors. Fig3: pooled radial profiles by lag (primary signal, nullpop
signal, control stack).

## Scope limits stated in advance
Program 1006 only at lag>=2 (same-filter equal-exptime separated
successors); program 1018 has no qualifying separated lag-2/lag-3 pair
(0/863, 0/862 windows; within-epoch repeats are same-pointing and
excluded, stated here and in the entry); cross-filter successors,
unequal-exptime or long-gap separated transitions (incl. the 1018 tile
jump at lag>=2), lag>=4 and lag-1 re-measurement are out of scope.
The remaining ~700 separated lag-2/lag-3 windows of program 1006 beyond
the frozen earliest-two-pairs-per-filter sample are not stacked.
Detector/filter/group partially confounded in pooled groups (F146 block
is 60.09 s, others 66.41 s); integer-centre rounding blurs templates by
<0.5 px; predecessor peak fluence not measured (catalogue saturation
flag + kron AB); elapsed time and lag count confounded (near-constant
~1.9 min cadence; lag-2 dt ~3.6-4.0 min, lag-3 dt ~5.4-5.9 min).

## Machine / deliverables
1 worker, gate: wait while 1-min load >=40, never start at >=48;
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads =1 set before
numpy import. Own folders only: code/muse_lag2mapslmc,
work/muse_lag2mapslmc, skydex/muse_lag2mapslmc. No git/PR.
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons.

Amendment 2026-12-14 (staging mechanics only, after all measurements): bundled tables.txt floats rounded to 5 significant figures (full-precision CSVs retained in work/) to meet the 500 KB/file staging limit, first tripped at 670473 bytes; entry YAML scalars single-quoted after the offline validator hard-failed on unquoted colons. No threshold, target, stamp or stacking change. Regenerated entry stages to 21 files, 925401 bytes; offline validator exit 0 (minimal and full-repo scratch).
