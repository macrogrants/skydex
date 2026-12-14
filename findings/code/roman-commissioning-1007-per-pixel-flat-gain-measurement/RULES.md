# muse_1007flatpix — program 1007 per-pixel flat-field gain measurement — FROZEN RULES

Frozen 2026-12-14 (kurn clock, before any per-pixel statistic for this
search). What had been done at freeze time: read AGENTS_COMMON.md,
PLAN_BACKGROUND.md and the progress-muse.md tail on kurn; read the
wave-39 flatpix methods (muse_kepflatpix RULES/scripts/HANDOFF, and the
muse_bulgeflatpix / muse_lmcflatpix HANDOFFs) and the completed
muse_1007skyflat and muse_1007gain RULES/HANDOFF/entries on kurn;
inventory counts only for 1007 (the frozen 64-exposure sample already
built by muse_1007skyflat from metadata). No 1007 pixel value has been
averaged per pixel by this agent, and no per-pixel map, RMS,
correlation or shuffle statistic has been computed or viewed by this
agent for program 1007.

## Novelty gate (checked first, 2026-12-14) — PASS, duplicate stop NOT triggered
- muse_1007skyflat (roman-commissioning-1007-sky-flat-residuals):
  post-plane residual pattern at 128-px block / arcminute scale only
  (32x32 block medians, 8x8_bins), 144 groups, 0 reproducible. It
  measures no per-pixel quantity: pixel gains are averaged away inside
  each block median. Its numbers are quoted here, never re-measured
  as a headline (a block-grid identity pilot only, below).
- muse_1007gain (roman-commissioning-1007-amplifier-segment-level-steps):
  per-amplifier (128-column channel) level steps from the same block
  grids. Observable is segment steps, not pixel-to-pixel gain.
- PR1428 muse_skyflat and wave-27/39 skyflat/flatpix siblings cover
  disjoint programs (deep 1049/1062/1084, bulge 1054, Kepler 1087,
  LMC 1018/1006, M13 1055, ecliptic 1020/1083). Wave-39 flatpix
  siblings (muse_kepflatpix, muse_bulgeflatpix, muse_lmcflatpix) are
  disjoint fields; this search is program 1007 ONLY.
- muse_starflat PR1076 = catalogue point-source sensitivity at star
  positions (deep fields); muse_1007hotpixels = static defect census;
  muse_1007readnoise-type noise products (where present) = scatter,
  not mean sky-flat gain. None measures a native-resolution per-pixel
  flat-gain residual map in the detector frame for program 1007.
- Skydex program-1007 rows previously recorded (Trapezium, Kepler
  transit/exomoon, sky-flat, segment steps, crosstalk, cosmic,
  persistence, etc.): none is a per-pixel flat measurement. This is a
  non-positional instrument measurement; no cone search applies. No
  object is claimed; UNKNOWN-OBJECTS is expected empty.
- Dedup statement (frozen): this entry's observable is the per-pixel
  flat residual at scales below 128 px, high-passed against the
  128-px block medians so the muse_1007skyflat large-scale component
  is removed by construction. The raw (un-high-passed) per-pixel mean
  map is reported descriptively only. If the coordinator judges this
  duplicative, the STOP rule applies.

## Question (frozen)
After masking sources in L2 1007 exposures and removing each
detector-exposure's scalar level and plane, is there a reproducible
PER-PIXEL (pixel-to-pixel, sub-128-px) flat-gain residual per
(filter,detector) group in the DETECTOR frame, repeating across the
primary POINTING split-half and across a stratified random split-half?
1007 here is a SINGLE NIGHT (2026-11-14/15): cross-night
reproducibility cannot be tested, and no date/epoch split exists.
Primary split: early pointings [0,5] (4 exposures/filter) vs late
pointings [11,16] (4/filter). The co-pointed repeat split (repeat 2
vs repeat 3) is descriptive only: sky and detector are both fixed
within a co-pointed repeat pair, so repeat agreement alone cannot
separate detector-fixed from sky-fixed structure. Detector-vs-sky
attribution rests on the pointing changes (whole-sample roll span
0.78 deg, about 0.34 deg per filter, as recorded for muse_1007skyflat).
Passing groups are flat-gain MEASUREMENTS (candidate residual
per-pixel sensitivity systematics; hot/dead-pixel populations included
as measured); no astrophysical claim and no physical cause beyond the
named controls is claimed. A sky-built per-pixel map measures
(sky x pixel sensitivity + additive dark/defect terms, plane removed);
additive and multiplicative structure are not separated by this
estimator and that limit is stated wherever a passing RMS is quoted.

## Population and frozen sample (identical frame to muse_1007skyflat)
- Population: program 1007, 544 quality-OK exposures in the metadata
  inventory (136 visits = 17 pointings x 8 filters, 4 co-pointed
  repeats per visit, single night 2026-11-14/15, exptimes 66.4 s
  except F146 60.1 s). Source: work/muse_1007skyflat/sample.csv
  (built by muse_1007skyflat from the persistence inventory), copied
  read-only; if absent the manifest fails loudly and is not rebuilt
  from pixel data.
- Measured sample (frozen, identical to muse_1007skyflat): 64
  exposures = 8 filters (F062, F087, F106, F129, F146, F158, F184,
  F213) x pointings [0,5,11,16] of 17 x repeats 2,3; 1152
  detector-exposures; 144 (filter,detector) groups, all 18 detectors.
  The entry states plainly that 64 of 544 exposures were pixel-read.
- Frame quality (mechanical, muse_1007skyflat rule): BADQ if usable
  fraction after masking (pre-clip) < 0.20, or kept 128-px blocks
  < 100, or conversion metadata missing. BADQ frames are listed and
  excluded from that group's accumulators. No frame is excluded
  because of its residual values.
- Stratified random split (frozen): rng
  np.random.default_rng(20261214); within each filter and each of its
  4 selected pointings, the two repeats (2,3) are assigned one to R1
  and one to R2 by a seeded coin flip per (filter,pointing) in sorted
  order. Each half therefore has 4 exposures (one per pointing).
  This is a secondary split-half (gate 3); the pointing split is
  primary because its halves use disjoint pointings.

## Per-frame estimator (frozen; muse_1007skyflat estimator verbatim)
- L2 _cal.asdf range reads (data, dq, dq2) and L4 catalogue in memory
  only (l3io copy). Nothing retained except per-group accumulator
  products, 32x32 block grids, thumbnails and summaries.
- Usable pixel: finite data, dq==0 and dq2==0, outside the catalogue
  mask (bbox expanded by 2 px for every source, UNION discs only in
  the bright variant for mag<19 sources with radii arcsec m<17:20,
  <18:12, <19:8, exactly as muse_1007skyflat Amendment C1 code);
  then two symmetric 5-sigma robust clipping passes
  (median +/- 5*1.4826*MAD, recomputed per pass).
- Block grid / plane: 32x32 blocks of 128 px; block value = median of
  usable pixels, valid iff usable count >= 1000 px AND >= 50% of the
  block (muse_1007skyflat rule). OLS plane a + bx*u + by*v over valid
  blocks, u = (block_x*128+64-2043.5)/2043.5 (same for v), grid units
  G = data*SB (SB = 1e15/206264.806^2). Per-pixel model at (x,y):
  a + bx*u_pix + by*v_pix, u_pix = (x-2043.5)/2043.5. Fractional
  per-pixel residual f = (data*SB - model)/a. The bright variant uses
  the same per-frame plane (primary) with its own stricter usable mask.
- Pilot (mechanics only, before the main run): one frame measured
  twice through the identical path must give identical usable masks,
  kept blocks >= 100 and max|f1-f2| == 0; its plane (a,bx,by) and
  nblocks must also reproduce the muse_1007skyflat frames_new.csv row
  for the same frame within 1e-6 relative (estimator identity). On
  FAIL fix mechanics; no threshold changes. The pilot frame is
  re-measured in the main run.

## Per-group accumulators and statistics (frozen)
Processing is group-by-group (filter,detector), resumable per group.
For each group, float32 sum/sumsq/count maps are accumulated per
pixel for: pointing-early E, pointing-late L, random R1/R2, repeats
2/3 (descriptive), and bright E/L. Per-pixel half MEAN map =
sum/count where count >= 3 (of 4). Combined mean =
(sumE+sumL)/(cntE+cntL), valid where cntE>=3 and cntL>=3.
- High-pass (primary per-pixel observable): for a mean map, subtract
  its own 128-px block medians (32x32 blocks, edges 0,128,...,4088;
  block median over valid pixels, valid block iff >=8000 valid
  pixels; pixels in invalid blocks are invalid in the high-pass map).
  H = mean - blockmedian(mean). Scales >=128 px are removed by
  construction; this is the dedup boundary vs muse_1007skyflat.
- Clipping for primary statistics: robust sigma s = 1.4826*MAD(H_all)
  per group; H maps are winsorised to median(H_all) +/- 5s for the
  gated RMS/correlation statistics (hot-pixel tails are reported
  separately as a census: fraction of valid pixels with
  |H_all - median| > 5s and > 10s, unclipped). Unclipped RMS and
  robust sigma are tabulated descriptively.
- A_pix = RMS of the clipped high-pass combined-mean map (fractional,
  reported in 1e-3). Noise floor: D_H = H_E - H_L (clipped maps);
  noise_RMS_mean = RMS(D_H)/2 (equal-half identity).
  Excess per-pixel RMS = sqrt(max(A_pix^2 - noise_RMS_mean^2, 0)).
  Median per-frame sigma_f (from sumsq) is reported descriptively.
- r_point = Pearson(H_E, H_L) over pixels valid in both (clipped).
- r_repeat = Pearson(H_rep2, H_rep3) (descriptive only, NOT a gate).
- r_rand = Pearson(H_R1, H_R2) over pixels valid in both (cnt>=3;
  clipped with the same H_all bounds).
- r_rot = Pearson(H_all, 180-degree-rotated H_all) (descriptive).
- r_xdet = median over the other 17 detectors of the same filter of
  Pearson(H_all_i, H_all_j) over a frozen common pixel subsample
  (262144 seeded pixel positions, same positions for every group,
  intersected with per-group validity; descriptive/classification).
- r_xfilt = median over the other 7 filters of the same detector of
  the same subsample correlation (descriptive).
- Bright variant: H_E_b, H_L_b, H_all_b by identical definitions on
  bright accumulators; A_pix_bright, r_point_bright.
- Raw descriptive (connection to muse_1007skyflat, NOT gated): RMS of
  the un-high-passed combined mean map about its median, and
  r_point_raw (early vs late raw means).
- Block-grid cross-check: the per-frame 32x32 block-median grids are
  stored; analysis recomputes the muse_1007skyflat-style A8/r_split
  for (F062,wfi01) from those grids (8 exposures, 8x8 arcminute bins
  median of >=8 valid sub-blocks, group-valid >=6 exposures, halves
  valid >=2) and requires agreement with the published values
  (A8 14.75915e-3, r_split 0.659358) within 2e-3 / 0.05 respectively
  as an estimator-identity check. Disagreement is reported as a
  mechanics failure and voids the per-pixel headline until explained.

## Controls and planted tests (frozen, all computed and reported)
- C1 spatial pixel shuffle (correlation null): per group, 20
  realisations permuting the clipped H_E values among valid pixels
  (seed 20261214 + 1000*group_index + realisation, group_index =
  filter_index*18 + detector_index in sorted order), Pearson vs H_L.
  Reported: median and p95 of r_shuffle. Amplitude null is the
  pointing-difference noise floor (permuting pixels cannot change an
  RMS, so no shuffle RMS gate is frozen — stated plainly).
- C2 cross-detector r_xdet, C4 rotation r_rot, C5 bright-mask variant,
  repeat-split descriptive r_repeat (above).
- Random-split control r_rand (above) — a second split-half with
  different exposure grouping; pointing halves are primary.
- Planted recovery (frozen): deterministic per-pixel pattern
  P ~ N(0, (5e-3)^2) per pixel (rng seed 20261215, detector shape),
  added to f of EVERY frame of one group ((F146,wfi07) if measurable,
  else first measurable group in sorted (filter,detector) order) in a
  dedicated re-read pass (planted and unplanted accumulators in the
  same pass, pointing halves E/L). PASS iff corr(differential
  high-pass combined-mean map, high-pass P) >= 0.9 AND
  RMS(differential)/RMS(high-pass P) in [0.5, 2.0] over commonly
  valid pixels (clipped bounds from the unplanted H_all). Null plant
  P=0 is identically zero by construction and is reported as such
  (operative nulls are C1 and the pointing difference). Planted
  failure is an estimator failure and voids any reproducible claim.
- Pixel-level verification (threshold frozen HERE, before results):
  for each REPRODUCIBLE group, a fresh re-read pass with an
  independent estimator: per-pixel MEDIAN across all usable sample
  exposures, three-pass 4-sigma clipping per frame (instead of
  two-pass 5-sigma), same catalogue mask, plane from 256-px block
  medians (own plane, >=1000 px and >=50% of block), high-pass at
  64 px (instead of 128 px), validity count >=6 of 8 for both the
  frozen-mean and median maps. PASS iff corr(verification high-pass
  median map, frozen H_all clipped) >= 0.5 over common valid pixels.
  Groups failing are reported FAIL and are not carried as verified
  in the headline count.
- Latent/persistence: no single-exposure feature is claimed; the
  observable is an 8-exposure per-group aggregate over 4 pointings.
  Hot/defect pixels are bounded only by DQ masking, per-frame
  5-sigma clipping and the bright variant; a direct
  preceding-exposure pairing is NOT RUN (NOT CHECKED, reason:
  aggregate measurement; predecessors within a visit are co-pointed
  repeats). Satellite trails are not explicitly masked (stated
  limitation).

## Decision rules (frozen thresholds)
MEASURABLE iff >=80% of detector pixels are valid in H_all (cntE>=3,
cntL>=3 and valid 128-px blocks) AND >=3 usable (non-BADQ) exposures
in each pointing half for that group.
REPRODUCIBLE-PER-PIXEL-FLAT iff ALL:
  1. A_pix > 2 x noise_RMS_mean (pointing-difference floor)
  2. r_point >= 0.5 AND r_point > p95(r_shuffle)
  3. r_rand >= 0.5
  4. A_pix_bright/A_pix >= 0.5 AND r_point_bright >= 0.5
Classification (for passing groups): DETECTOR-SPECIFIC if
r_point - r_xdet >= 0.2; FIELD-COMMON if r_xdet >= r_point - 0.05;
else ORIGIN-UNRESOLVED. SYMMETRIC flag if r_rot >= r_point (reported).
Everything else is a measured amplitude/limit with its noise floor.
Sensitivity statement (frozen template): "the per-pixel reproducibility
floor per group is 2x the pointing-difference noise RMS (quoted per
group); the smallest reproducible per-pixel RMS this sample can pass
is that floor, and the planted 5e-3 RMS pattern recovery ratio is
quoted as the estimator sensitivity check. Program 1007 is a single
night: no cross-night reproducibility is tested or claimed."

## Machine discipline (frozen)
kurn only, NO Mac compute (scripts authored as text and copied to
kurn; every execution — including pilots, figures and the validator —
runs on kurn; only reading/viewing of copied-back figures and tables
on the Mac). 1 computing worker. Gates: start a worker only while
1-min load < 40; NEVER start at load >= 48 (launcher refuses >= 40).
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR = 1 in shell AND at
top of every script before numpy import. No process above ~100% CPU
per core; no process above ~20 GB. Range reads only; no
frame/catalogue retained on disk. Retained footprint in
work/muse_1007flatpix/ <= 2 GB (per-group summary products and
thumbnails only; full per-pixel maps are not retained — planted and
pixel-verification passes re-read frames by design). Own folders
only: code/muse_1007flatpix/, work/muse_1007flatpix/,
skydex/muse_1007flatpix/. No git/PR/publishing by this agent.

## Deliverables (frozen)
Scripts in code/muse_1007flatpix/ (00_pilot, 01_manifest, pixlib,
02_measure, 03_analyze, 04_planted, 05_figs, 06_make_entry,
07_pixelcheck, l3io copy, run_all.sh, run_gated.sh); outputs in
work/muse_1007flatpix/; PNG figures <=150 KB each, VIEWED by this
agent via copies read on the Mac before finishing (viewing is not
compute); HANDOFF.md in work/muse_1007flatpix/ updated per stage.
Draft Skydex entry in skydex/muse_1007flatpix/<slug>/ with claim:,
reproduce: naming EVERY staged file, images.figure (viewer figure);
staging <=95 files, <4 MB total, <=500 KB per file, <=150 KB per
image, enforced by the stage script with an if-grep-then-exit
leftover-path test (never `! grep` under set -e), proved with a
planted bad file in a scratch dry run; offline validator
(scripts/check_finding.py --offline) in a scratch copy on kurn,
exit 0; tables concatenated with ### headers. Credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao
and Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao,
Anna Cao and Alex Cao, with the analysis carried out by Muse Ember
1.1 (AI agent) on the public products". Progress line(s) appended to
progress-muse.md on kurn at major stages (own lines only). Claim
wording discipline: the word null never appears in a title; the
entry is a measurement/limits draft. No git/PR by this agent.


## Amendment M1 (2026-12-14, mechanics only, runtime)
No threshold, sample, split, estimator definition or gate value changes.
After 13 groups of 02_measure had completed (values seen: F062 groups,
all with verdict inputs far from any gate), the chain was stopped and
restarted clean (those 13 groups discarded and recomputed) with two
exactly-equivalent mechanics changes, because the as-written shuffle
(permuting a 12M-element float64 array 20x per group) made the census
a ~5.5-hour single-worker run: (1) the bbox-union catalogue mask uses
an integer difference array instead of per-rectangle slice assignment
(identical boolean mask; bright discs unchanged); (2) the C1 shuffle
correlation is computed as dot(permuted centred a, centred b)/denom,
algebraically identical to Pearson(permuted a, b) since permuting a
preserves its mean and variance (same seeds, same 20 realisations;
floating-point rounding at ~1e-12 relative level). Equivalence checks
required before the rerun counts: the 00_pilot plane identity must
PASS unchanged, a synthetic rectangle-union unit test must match the
slice method exactly, the shuffle identity must match
Pearson(permutation) on test arrays, and the first recomputed groups
must reproduce the discarded run's headline statistics (A_pix, noise,
r_point, r_rand, r_repeat, valid_frac) to rounding; r_shuffle_p95 may
differ at Monte-Carlo rounding level only. If any check fails, the
M1 code is abandoned and the original code restored.
