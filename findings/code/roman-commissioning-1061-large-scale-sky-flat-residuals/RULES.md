# muse_1061skyflat — large-scale sky-flat residual measurement, program 1061 (9 pointings x 5 filters, single night) — FROZEN RULES

Frozen 2026-12-14 (UTC, kurn clock at write time), BEFORE any 1061 background
residual statistic (map, RMS, correlation) was computed or viewed.
Done before freezing: read AGENTS_COMMON.md, PLAN_BACKGROUND.md,
progress-muse.md tail (incl. muse_skyflat PR1428 completion), and
muse_skyflat RULES.md + HANDOFF.md + published entry in full (PR1428
method); inventory ONLY of data/index/exposures_1061.csv metadata
(counts by filter, dates, exptimes, target/roll ranges, pointing step
sizes) and of the wave-27 skyflat siblings' RULES scope statements
(bulge 1054, Kepler 1087, M13 1055, ecliptic 1020/1083). No L2 pixel
value, block median, plane, residual map or pattern statistic for
program 1061 has been computed or viewed. The muse_skyflat estimator
scripts were copied read-only into code/muse_1061skyflat/ to adapt
(mechanics only; adaptations listed below, all frozen here).

## Novelty gate (checked first, 2026-12-14) — PASS, duplicate stop NOT triggered
- muse_skyflat (PR1428, roman-commissioning-deep-field-large-scale-sky-flat-
  residuals): post-plane 2D detector-frame pattern reproducibility per
  (program,filter,detector) in the DEEP fields 1049/1062/1084 only
  (34 exposures, <=4 dates per program/filter, roll differences
  3.5-88 deg across dates). Program 1061 is NOT in that sample. This
  entry is 1061-only by design (dedup vs PR1428 frozen here).
- Wave-27 skyflat siblings (launched 2026-12-14, in progress on disk):
  muse_bulgeskyflat (1054 bulge, 8 filters, crowded-field adaptation),
  muse_kepskyflat (1087 Kepler F146 only, two epochs),
  muse_m13skyflat (1055 M13 stare, 32.8-deg roll epochs),
  muse_eclipticskyflat (1020/1083 ecliptic). None measures program
  1061; no sibling folder measures 1061 sky-flat (checked by folder
  listing: the muse_1061* agents on disk are alert4, brightflux,
  colvar, cosmic, ebls, orphan, psfspatial, varnative, widebin,
  persistence, hotpixels topics — catalogue/pixel searches of other
  observables, none a post-plane post-plane sky-flat pattern).
- muse_skybg (PR921) scalar sky levels and muse_skyslope (PR1054,
  note: PR number coincidence with bulge program 1054) plane slopes:
  deep-field/1018 terms, first-order only; not re-measured here.
- muse_starflat (PR1076) multiplicative point-source sensitivity maps:
  different observable (star fluxes vs masked sky pixels).
- Skydex findings listing contains PR1428 (deep fields) and no 1061
  sky-flat entry (findings grep "flat" checked on disk 2026-12-14 via
  the PR1428 folder; program-1061 entries in the index are other
  topics per the muse_1061* HANDOFFs read for scope).
If the coordinator judges this duplicative of PR1428 beyond the frozen
1061-only scope, the STOP rule applies; this file records why that is
not expected.

## Question (frozen)
After masking sources in L2 exposures of program 1061 and removing each
detector-exposure's scalar level and plane (the skybg + skyslope
terms), is there a reproducible large-scale (arcminute-to-detector)
residual background PATTERN per (filter,detector) in the DETECTOR
frame, repeating across the 9 pointings of the single 1061 imaging
night (2026-10-26/27 UTC) — and is it consistent across filters?
Pointings step by 205 arcsec between neighbours (metadata, this
inventory: 8 steps of exactly ~205 arcsec per filter, within-pointing
exposures at the same target); the roll_ref span across the whole
imaging night is only 164.788-164.970 deg (0.18 deg). Discrimination
therefore rests on the pointing steps (sky content on a given detector
shifts by ~3.7 arcminute bins / ~46% of a detector width between
pointings, while the detector does not move), NOT on roll changes.
Stated limits for this single-night design, carried into every table
and the entry: (1) no cross-epoch or cross-night reproducibility is
tested — a night-long detector-frame drift common to all pointings
cannot be separated from a static flat residual here; (2) a sky-fixed
pattern with spatial correlation length much larger than the 205-arcsec
step could partially masquerade as detector-fixed, bounded by the
per-frame plane removal (smooth gradients are removed) and by the
cross-detector/cross-filter/rotation controls; (3) cross-filter
comparisons span hours within the night at different exptimes
(F062 224.5 s, F146 151.8 s, F106/F158/F213 192.9 s) and are never
pooled. No astrophysical source, diffuse-background claim, or cause
is claimed under any outcome; passing maps are candidate
instrument/product residuals with amplitudes and controls. No object
is claimed; the UNKNOWN-OBJECTS table is expected empty and the
headline is the per-(filter,detector) verdict table.

## Sample (frozen algorithm, from data/index/exposures_1061.csv only)
- Program 1061 only; imaging filters only (GRISM excluded):
  F062 (36 exposures), F106, F146, F158, F213 (18 each) = 108 imaging
  exposures, all quality OK, one night 2026-10-26T21:01 to
  2026-10-27T03:58 UTC (the 2026-11-08 exposures are GRISM only and
  are excluded).
- Pointing groups (mechanical): per filter in start order, a new
  pointing group starts when the target angular separation from the
  previous exposure exceeds 0.01 deg (36 arcsec). Frozen expectation
  from the inventory: 9 groups per filter (2 exposures per group;
  F062 has 4 per group), groups labelled P01..P09 in chronological
  (first-appearance) order, the same target sequence for every filter.
- Exposure per (filter, pointing): the SECOND exposure in start order
  within the group (mirrors muse_skyflat's second-OK-per-date rule;
  avoids any first-exposure-of-pointing anomaly mechanically).
  Expected: 45 exposures (5 filters x 9 pointings) x 18 detectors
  = 810 detector-exposures, all newly range-read (no reusable 1061
  block grids exist on disk: muse_skybg/muse_skyslope/muse_skyflat
  grids cover deep fields + 1018 only; checked by inventory).
  The manifest script lists exactly what the algorithm selects and
  asserts the frozen expectations (5 filters, 9 groups each);
  deviations are reported, not patched.
- Frame quality (mechanical, as muse_skyflat): BADQ if usable fraction
  after masking (pre-clip) < 0.20, or kept blocks < 100, or conversion
  metadata missing. BADQ frames are listed and excluded from
  aggregates for that (filter,pointing,detector). No frame is excluded
  because of its residual values.

## Per-frame estimator (frozen; identical to muse_skyflat/PR1428)
- L2 _cal.asdf range read (data, dq, dq2) via copied l3io.py; L4 bucket
  catalogue fetched in memory. Nothing retained except 32x32 grids.
- Usable pixel: finite data, dq==0 and dq2==0, outside catalogue mask
  (magnitude discs m<17:20, <18:12, <19:8, <20:5, <21:3, <22:2, <24:1.2,
  else 0.8 arcsec, UNION bbox expanded by 2 px; 1 arcsec = 1/0.1092 px);
  then two symmetric 5-sigma robust clipping passes (median +/-
  5*1.4826*MAD, recomputed per pass).
- Blocks: 128 px edges (0,128,...,4088; last 120 px), block value =
  median of clipped usable pixels, kept if >=1000 usable px AND >=50%
  of the block. Grid G (32x32), convention G = data*SB
  (SB = 1e15/206264.806^2) exactly as muse_skyflat Amendment M1;
  conversion_megajanskys recorded, not applied (all analysis
  quantities per-frame fractional, scalar cancels).
- Plane: OLS equal weights on kept blocks, G = a + bx*u + by*v,
  u=(x_c-2043.5)/2043.5, v likewise; residual R = G - plane;
  fractional residual f = R/a.
- Bright-mask variant (mask dilation control): same with disc radii x2
  for AB<19 sources (grid Gb, own plane, own intercept).
- Stored per frame: G, Gb, C, Cb (npz in work/muse_1061skyflat/grids/),
  plus frames_new.csv row (prog=1061, filt, unit=P01..P09 stored in
  the `date` column for pipeline compatibility, exp, det, start,
  mjd_mid, exptime, roll_ref, dither, target_ra/dec, pointing_index,
  conversion, frac_usable0, nblocks, a, bx, by, badq, status,
  source=new).

## Adaptations from the copied PR1428 pipeline (mechanics, frozen here)
A1. Unit = pointing (P01..P09), not date: the `date` column carries
    the pointing label; all grouping/split/shuffle code is unchanged,
    sorting P01..P09 chronologically.
A2. No reused grids and no pilot step (nothing to reuse for 1061);
    the PR1428 pilot gate does not apply. Estimator identity is by
    construction (copied code paths) and is additionally exercised by
    the planted recovery below.
A3. Focal-plane observable without slot geometry: per (filter), the
    18-detector fractional post-plane level offsets (mean f per
    det-exposure) form one vector per pointing; cross-pointing
    coherence C_fp = mean pairwise Pearson over pointing pairs, null
    = 1000 detector-label permutations within each pointing (seed
    20261214+filter), FP-PATTERN iff C_fp > null p99. The PR1428
    slot-plane gradient fit is DROPPED (no 1061 catalogue-cache slot
    geometry was assumed); stated as a scope limit.
A4. Split-half = pointings in chronological order: early = P01..P05
    (first ceil(9/2)), late = P06..P09.
A5. Pixel verification for finalists (the PR1428 Amendment V1 rule,
    frozen here BEFORE any finalist exists): for each
    REPRODUCIBLE-PATTERN (filter,detector), re-range-read its L2
    frames and compute an independent map (256-px blocks, per-block
    three-pass 4-sigma-clipped MEAN, same frozen catalogue mask and
    2x5-sigma pixel clip, own plane fit, fractional, 2x2-binned to
    8x8 arcmin). PASS iff corr(verification map, frozen mean map)
    >= 0.5 over commonly valid bins. Strengthening control only.

## Per-(filter,detector) statistics (frozen; PR1428 definitions, unit=pointing)
- Arcminute map: 8x8 bins per detector; bin = median of its (up to 16)
  valid 128-px sub-blocks' f values, valid if >=8 sub-blocks valid;
  cross-pointing-valid iff valid on ALL used pointings. Mean map =
  mean over used pointings of per-pointing bin values
  (cross-pointing-valid bins only).
- Primary amplitude A8 = RMS of the mean arcmin map over
  cross-pointing-valid bins (1e-3 units). Secondary A32 = RMS of the
  mean 32x32 f map over cross-pointing-valid blocks.
- Split-half: early pointings P01..P05, late P06..P09; r_split =
  Pearson of the two half-mean arcmin maps over cross-pointing-valid
  bins.
- Cross-detector control C2: per other detector of same filter,
  Pearson over intersected valid bins; r_xdet = median.
- Cross-filter C3: per other filter (same detector), Pearson over
  intersected valid bins; r_xfilt = median. Reported for every
  measurable map; FILTER-COMMON flag iff >= 0.5.
- Rotation control C4: r_rot = Pearson(mean map, 180-deg-rotated mean
  map); SYMMETRIC flag iff r_rot >= r_split on a passing map.
- Roll spread per filter (max-min roll_ref over used pointings)
  reported; expected ~0.18 deg (limit stated above).
- Focal-plane: A3 above.

## Controls and planted tests (frozen, all computed and reported)
- C1 block-shuffle: per frame permute kept G values among kept block
  positions (seed 20261214 + 1000*frame_index + realisation 0..19),
  refit plane, recompute f, rerun identical pipeline. 20 realisations
  per map give A8_sh and r_sh distributions; also the false-positive
  calibration (count of shuffle realisations passing gates 1+2).
- C2 cross-detector, C3 cross-filter, C4 rotation, C5 bright-mask
  dilation (full pipeline on Gb), C6 leave-one-detector-out (ensemble
  median A8 over passing maps recomputed dropping each detector):
  as PR1428.
- Planted recovery (frozen): P(u,v) = 1e-3*(u^2-v^2)/2 added to the f
  grids of ALL pointings of (1061, F062, wfi07) if measurable, else
  the first measurable (filter,detector) in sorted order; identical
  aggregation rerun; PASS iff corr(differential mean map, binned P)
  >= 0.9 AND RMS(differential)/RMS(P) in [0.5, 2.0]. Null plant P=0
  on (1061, F158, wfi07) (same fallback): differential RMS reported
  (~0 by construction; operative null is C1). Planted failure voids
  any reproducible-pattern claim and is reported as estimator failure.
- Latent/persistence: no single-pointing source is claimed; the
  claimed quantity is a 9-pointing aggregate. Sparse latents are
  bounded by block medians (>=1000 px), the 5-sigma clip, and the
  bright-mask dilation variant. A direct preceding-exposure latent
  pairing is NOT run (NOT CHECKED, reason: multi-pointing aggregate,
  no single-pointing feature rests on it; stated in the entry).
- Known-object/archive checks: not applicable (no objects/positions
  claimed); stated as such in the entry.

## Decision rules (frozen thresholds, identical to PR1428)
A (filter,detector) is MEASURABLE iff n_pointings >= 2 and >= 40 of 64
arcmin bins are cross-pointing-valid. A measurable map is
REPRODUCIBLE-PATTERN iff ALL:
  1. A8 > 2 x median(A8_sh)
  2. r_split >= 0.5 AND r_split > p95(r_sh)
  3. A8_bright/A8 >= 0.5 AND r_split_bright >= 0.5
Classification of passing maps: DETECTOR-SPECIFIC if
r_split - r_xdet >= 0.2; FIELD-COMMON if r_xdet >= r_split - 0.05;
ORIGIN-UNRESOLVED otherwise; SYMMETRIC flag if r_rot >= r_split;
FILTER-COMMON flag if r_xfilt >= 0.5. Everything else is reported as
a measured amplitude/limit with shuffle floor and r_split.
Program-level statement: 1061 has a reproducible large-scale
background residual pattern if >= 5 of 18 detectors are
REPRODUCIBLE-PATTERN in >= 2 filters. Focal-plane FP-PATTERN per
filter iff C_fp > permutation p99 (9 pointings). Sensitivity: planted
recovery ratio and median shuffle floor A8_sh per filter are the
stated floors. Single-night limits (question section) apply to every
verdict: reproducibility here means across-pointing within one night
at fixed roll, not across epochs.

## Claim discipline (frozen)
- Measured vs inferred kept separate; any pattern is a "candidate"
  instrument residual; no cause attributed beyond named controls.
- No EBL/diffuse-astrophysical claim. No statement about other
  programs, other nights, or L3 coadds beyond the focal-plane term.

## Machine discipline (frozen; brief gates override older AGENTS_COMMON gates)
1 computing worker; start a compute step only while 1-min load < 40,
never start at >= 48; nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR
= 1 in shell AND at the top of every script before numpy import;
verify after launch that no own process exceeds ~100% CPU; range
reads only, nothing retained except grids/tables/figures; retained
footprint in work/muse_1061skyflat/ <= 2 GB (expected ~150 MB).
All compute on kurn only; no Mac compute.

## Deliverables (frozen)
Scripts in code/muse_1061skyflat/ (01_manifest, 02_measure,
03_analyze, 04_planted, 05_figs, 06_make_entry, 07_pixelcheck,
l3io copy, RULES.md, run_all.sh, run_gated.sh); outputs in
work/muse_1061skyflat/; three PNG figures (<=150 KB each; the agent
does not view images — file sizes verified by stat, coordinator views
via scp; recorded as a deviation from PR1428's viewed-figure line);
HANDOFF.md in work/muse_1061skyflat/ updated per stage; draft Skydex
entry in skydex/muse_1061skyflat/roman-commissioning-1061-large-scale-
sky-flat-residuals/ with claim:, reproduce: naming EVERY staged file,
images.figure (viewer: figure); staging <=95 files, <4 MB total,
<=500 KB/file, <=150 KB/image, enforced by the stage script with an
if-grep-then-exit leftover-path test (never `! grep` under set -e),
proved with a planted bad file in a scratch dry run; offline validator
(scripts/check_finding.py --offline) in a scratch copy, exit 0; minor
tables concatenated with ### headers. Credit exactly:
discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao
and Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao,
Anna Cao and Alex Cao, with the analysis carried out by Muse Ember
1.1 (AI agent) on the public products". No git/PR/publishing.
