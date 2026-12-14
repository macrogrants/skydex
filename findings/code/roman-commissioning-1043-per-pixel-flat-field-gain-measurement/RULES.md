# muse_1043flatpix — per-pixel flat-field gain measurement, program 1043 — FROZEN RULES

Frozen 2026-12-14 (kurn clock), BEFORE any per-pixel gain statistic
(epoch-pair covariance/correlation, per-pixel RMS, shuffle/roll
statistic) was computed for this search. What had been done at freeze
time: read AGENTS_COMMON.md, PLAN_BACKGROUND.md and the progress-muse.md
tail on kurn; read in full the muse_1043skyflat RULES.md/HANDOFF.md
(large-scale 128-px-block sky-flat residuals, same sample frame, on
kurn), the muse_kepflatpix RULES.md (per-pixel, 128-px high-pass,
epoch halves), the muse_lmcflatpix RULES.md incl. Amendment H1
(covariance gates on the high-pass component), and the
muse_bulgeflatpix code (proven per-frame library and measure/analyze
pattern); inventory counts only for this topic (the 24-exposure frozen
sample and 432 stored block grids of muse_1043skyflat). No 1043 pixel
value has been averaged per pixel by this agent, and no per-pixel map,
RMS, correlation or shuffle statistic has been computed or viewed.
Mechanics-only pilot (00_pilot.py) runs after this freeze and prints
no gain statistic.

## Novelty gate (checked first, 2026-12-14) — PASS, duplicate stop NOT triggered
- muse_1043skyflat (roman-commissioning-1043-sky-flat-residuals,
  published): post-plane residual pattern at 128-px block /
  arcminute scale only (32x32 block medians, 8x8 bins), 36 groups,
  0 REPRODUCIBLE-PATTERN. It measures no per-pixel quantity:
  individual pixel gains are averaged away inside each block median.
  Its numbers are quoted here, never re-measured as a headline.
- muse_skyflat PR1428 (deep fields 1049/1062/1084): same large-scale
  block estimator, disjoint programs, quoted method source only.
- Per-pixel flat siblings on disk use other programs: muse_kepflatpix
  (Kepler tile 1087 F146, 128-px high-pass), muse_bulgeflatpix (bulge
  1054, crowded bbox masks), muse_lmcflatpix (LMC 1018+1006,
  covariance gates, 8-px high-pass after Amendment H1). Each is a
  different field/sample; none measures program 1043.
- muse_1043gain: per-amplifier (128-column channel) segment level
  steps from the skyflat block grids. Segment means, not
  pixel-to-pixel gain. 1043 persistence/readnoise/hotpixels siblings:
  latents, noise scatter and extreme-pixel censuses — none is a
  stacked per-pixel gain quotient.
- Skydex index on kurn (work/skydex_index/findings.csv): no 1043
  flat/gain hit; no flatpix entry by id/name. Local folder checks:
  code/work/skydex muse_1043flatpix verified absent before this task.
- Dedup statement (frozen): this entry's observable is the per-pixel
  flat residual at scales below 128 px (pixel-to-pixel within-block
  structure), high-passed against the 128-px block medians so the
  skyflat large-scale component is removed by construction. The raw
  (un-high-passed) per-pixel mean map is reported descriptively only,
  for connection to the published large-scale result. If the
  coordinator judges this duplicative, the STOP rule applies.
- This is a non-positional instrument measurement; no cone search
  applies. No object is claimed; UNKNOWN-OBJECTS is expected empty.

## Question (frozen)
After masking sources in L2 1043 F062/F158 exposures and removing each
detector-exposure's scalar level and plane, is there a reproducible
PER-PIXEL (pixel-to-pixel, sub-128-px) flat-gain residual per
(filter,detector) in the DETECTOR frame, repeating across the three
epochs E1 (2026-09-20/10-08), E2 (2026-10-14/11-06) and E3
(2026-11-11/12-06) and across a stratified random split-half?
Passing groups are flat-gain MEASUREMENTS (candidate residual
per-pixel sensitivity systematics, hot/dead-pixel populations included
as measured); no astrophysical claim and no physical cause beyond the
named controls is claimed. A per-pixel map built from sky pixels
measures (sky x pixel sensitivity + additive dark/defect terms, plane
removed); additive hot-pixel structure and multiplicative gain
structure are not separated by this estimator and that limit is
stated wherever a passing RMS is quoted. L2 cal products are already
pipeline flat-corrected: this measures RESIDUAL per-pixel gain
deviations remaining in the public products, not the absolute
quantum-efficiency flat.

Discrimination limit (from muse_1043skyflat inventory, stated
pre-freeze): within-date repeats are same-pointing and cross-date
tile returns are <=~1 px, so sky content on a detector is nearly
identical between repeats within an epoch; cross-epoch pointings
(main tile in E1/E2, main+overlap in E3) move sky structure relative
to detector pixels. Reproducibility therefore rests primarily on the
cross-epoch pairs; any sky-fixed vs detector-fixed ambiguity at small
pointing change is carried into the entry as a stated limit. Roll
values are not in the sibling index (NaN there); no roll-based claim.

## Population and frozen sample (identical sample frame to muse_1043skyflat)
- Population: program 1043 exposures in the sibling list
  work/muse_1043deepvar/exposures.csv (191 exposure-filter rows,
  F062+F158, 2026-09-20..2026-12-06).
- Measured sample (frozen there, reused read-only here):
  work/muse_1043skyflat/sample.csv — 24 exposures: per (filter,epoch)
  the earliest and latest dates, 2 exposures per date in start order
  (main/repeat3 picks in E1/E2, main/overlap picks in E3), all 18
  detectors = 432 detector-exposures. The entry states plainly that
  24 of the population exposures were pixel-read; the population is
  the sampling frame only. Filters F062 and F158 only (stated limit:
  other 1043 tile filters out of scope).
- Planes (frozen reuse): per detector-exposure plane coefficients are
  refitted from the stored muse_1043skyflat 32x32 block grids
  work/muse_1043skyflat/grids/<exp>_<det>_<filt>.npz (G primary,
  Gb bright, data*SB units, SB = 1e15/206264.806^2), by the identical
  plane_from_grid OLS of muse_1043skyflat. Estimator identity is
  verified in the pilot against frames_new.csv plane coefficients.
  No new plane is fit from pixel data in the primary estimator.
- Frame quality (mechanical): a detector-exposure is BADQ/excluded
  from its group stack if its frames_new.csv row is not OK or is BADQ
  (there were 0 BADQ of 432 in that file), or its re-read usable
  fraction after masking (pre-clip) < 0.20, or its grid is missing.
  No frame is excluded because of its residual values.
- Stratified random split (frozen): rng
  np.random.default_rng(20261214); within each (filter,epoch) group
  of 4 sample exposures, permute and assign 2 to R1, 2 to R2 (so each
  half has 6 exposures: 2 per epoch). Written to
  work/muse_1043flatpix/split_assign.csv by 01_measure before any
  accumulation. The epoch pairs are primary (independent dates and
  pointings); the random split-half is the secondary split.

## Per-frame estimator (frozen; muse_1043skyflat mask/plane family)
- L2 _cal.asdf range reads (data, dq, dq2) and L4 catalogue in memory
  only (l3io copy). Nothing retained except per-group accumulator
  products, stride-4 maps, thumbnails/crops and summaries.
- Usable pixel: finite data, dq==0 and dq2==0, outside the catalogue
  mask of muse_1043skyflat's primary estimator adapted to a
  difference-array implementation (pilot-proved identical to the
  stamp union on a real frame): union of all catalogue bounding boxes
  expanded by 2 px. Bright variant adds magnitude discs (radii from
  the muse_1043skyflat table: m<17:20, <18:12, <19:8, <20:5, <21:3,
  <22:2, <24:1.2, else 0.8 arcsec; 1 arcsec = 1/0.1092 px) doubled for
  mag<19, UNION the primary bbox mask. Then two symmetric 5-sigma
  robust clipping passes (median +/- 5*1.4826*MAD over usable pixels,
  recomputed per pass, on the fractional residual f), independently
  for primary and bright variants (each with its own grid plane).
- Fractional residual: f = (data*SB - plane_model)/a with per-pixel
  plane model a + bx*u + by*v, u = (x-2043.5)/2043.5 (x = column),
  v likewise; plane from the stored grid of the same variant.
- Pilot (mechanics only, after freeze, before main run): one frame
  measured twice through the identical path must give identical
  usable masks and max|f1-f2| == 0; difference-array bbox mask must
  equal the stamp-union mask exactly on that frame; refitted plane
  must match frames_new.csv coefficients to 1e-9 relative. On FAIL
  fix mechanics; no threshold changes. The pilot frame is re-measured
  in the main run.

## Per-group accumulators and statistics (frozen)
Groups: (filter,detector), 36 groups, 12 exposures each (4 per epoch).
Processing is group-by-group (resumable per group). For each group,
float32 sums / uint16 counts per pixel are accumulated for primary
epochs E1,E2,E3 and random halves R1,R2, and bright epochs E1,E2,E3.
Epoch mean map valid iff count >= 2 (of 4); combined mean =
(total sum)/(total count), valid iff every epoch count >= 2 and total
count >= 6. Random-half mean valid iff count >= 3 (of 6).
- High-pass (primary per-pixel observable): for a mean map, subtract
  its own 128-px block medians (32x32 blocks, edges 0,128,...,4088;
  block median over valid pixels, valid block iff >= 8000 valid
  pixels; pixels in invalid blocks are invalid in the high-pass
  map). H = mean - blockmedian(mean). Scales >= 128 px are removed
  by construction; this is the dedup boundary vs muse_1043skyflat.
- Clipping for gated statistics: robust sigma s = 1.4826*MAD(H_all
  valid pixels) per group; maps are winsorised to median(H_all) +/- 5s
  for the gated RMS/covariance/correlation statistics (hot-pixel
  tails reported separately: fraction of valid pixels with
  |H_all - median| > 5s and > 10s, unclipped). Unclipped robust sigma
  is tabulated descriptively.
- A_pix = RMS (std) of the clipped high-pass combined-mean map
  (fractional, reported in 1e-3).
- Epoch pairs (E1,E2), (E1,E3), (E2,E3) on clipped high-pass maps
  over commonly valid pixels: cov_ij, r_ij, N_ij, var_i, var_j, and
  the independence floor sigma_cov_ij = sqrt(var_i*var_j/N_ij).
  A_repro_min = sqrt(max(min_ij cov_ij, 0)); r_epoch_min = min_ij r_ij.
  Noise floor: pairwise difference RMS_ij = RMS(H_i - H_j) clipped;
  noise_RMS_cons = median_ij(RMS_ij)/2 (conservative: the exact
  3-epoch combined-mean noise is median(RMS_ij)/sqrt(6); /2 is the
  two-epoch identity and is deliberately stricter). [Superseded by
  Amendment B2 below: exact divisor sqrt(6).]
- Random split: cov_R, r_R, N_R, sigma_cov_R between clipped
  high-pass R1/R2 maps, same definitions.
- Roll-shuffle nulls (frozen): 5 deterministic circular shifts
  [(13,29),(-41,17),(101,-53),(257,131),(-521,307)] applied to the
  second map of each epoch pair (15 roll covariances/correlations
  per group, over pixels valid in the first map and in the rolled
  second map). cov_roll_med = median(|cov_roll|) over the 15;
  r_roll_p95 = 95th percentile of the 15 roll correlations.
  A roll destroys pixel identity while preserving each map's value
  distribution and within-map spatial correlation; it is the
  operative covariance null (spatial permutation cannot change an
  RMS, so no roll RMS gate is frozen — stated plainly).
- Bright variant: identical definitions on bright accumulators:
  A_pix_b, cov pairs, A_repro_b, r_epoch_min_b, and per-pair
  sigma_cov_b (max over pairs recorded).
- Rotation (descriptive): r_rot = Pearson(H_all, 180-deg-rotated
  H_all) on stride-2 pixels.
- Cross-detector/cross-filter (descriptive, in 02_analyze): Pearson
  of stride-4 H_all maps between groups (same filter, other
  detectors: median = r_xdet of that map vs the group; same detector,
  other filter: r_xfilt).
- Raw descriptive (connection to muse_1043skyflat, NOT gated): robust
  sigma s of the unclipped combined mean map is NOT used; instead the
  high-pass robust sigma s (1e-3) above is the descriptive raw
  per-pixel scale, and the published large-scale A8 values are quoted
  from muse_1043skyflat, never re-measured here.
- Stride-4 H_all maps (1022x1022, unclipped, NaN where invalid) are
  saved per group as analysis intermediates for cross-detector
  correlations and figures; full-resolution maps are not retained
  (planted and pixel-verification passes re-read frames by design).
  Central 1024x1024 crops of the E1/E2/E3/combined mean maps are
  saved for exactly three groups: (F158,wfi07) [planted group],
  (F062,wfi01), (F158,wfi01).

## Controls and planted tests (frozen, all computed and reported)
- C1 roll-shuffle (above); C2 cross-detector r_xdet; C3 cross-filter
  r_xfilt; C4 rotation r_rot; C5 bright-dilation variant (above).
- Random-split control cov_R/r_R (above) — a second split-half with
  different exposure grouping; epoch pairs are primary.
- Planted recovery (frozen): deterministic per-pixel pattern
  P ~ N(0,1) per pixel (rng seed 20261215, detector shape), scaled to
  RMS exactly 5e-3 over all pixels, added to f of EVERY frame of one
  group ((F158,wfi07) if measurable, else first measurable group in
  sorted (filter,detector) order) in a dedicated re-read pass
  accumulating real and planted combined sums (12 frames, primary
  mask, masks/clips recomputed per version through frame_f with the
  plant added before clipping, same planes). PASS iff
  corr(high-pass(differential combined-mean map), high-pass(P)) >= 0.9
  AND RMS(differential)/RMS(high-pass P) in [0.5, 2.0] over commonly
  valid pixels. Null plant P=0 is identically zero by construction
  and is reported as such (operative nulls are the rolls and the
  epoch differences). Planted failure is an estimator failure and
  voids any reproducible claim.
- Pixel-level verification (threshold frozen HERE, before results):
  for each REPRODUCIBLE group, a fresh re-read pass with an
  independent estimator: per-pixel MEDIAN across all usable sample
  exposures (pooled epochs, 12 frames), three-pass 4-sigma clipping
  per frame (instead of two-pass 5-sigma), same primary mask, own
  plane from 256-px block medians per frame, high-pass at 64 px
  (instead of 128 px). PASS iff corr(verification high-pass median
  map [stride-4], frozen H_all [stride-4, clipped bounds applied])
  >= 0.5 over common valid pixels. Groups failing are reported FAIL
  and are not carried as verified in the headline count.
- Latent/persistence: no single-exposure feature is claimed; the
  observable is a 12-exposure per-pixel aggregate. Hot/defect pixels
  are bounded only by DQ masking, per-frame 5-sigma clipping and the
  bright variant; a direct preceding-exposure pairing is NOT RUN
  (NOT CHECKED, reason: aggregate measurement; sibling 1043
  persistence entry already brackets latents on this program).
  Satellite trails are not explicitly masked (stated limitation).

## Decision rules (frozen thresholds)
MEASURABLE iff >= 80% of detector pixels are valid in H_all (every
epoch count >= 2, >= 8000 valid pixels in every 128-px block) AND
>= 3 usable frames in each epoch for that group AND N_minpair >= 1e6.
REPRODUCIBLE-PER-PIXEL-FLAT iff ALL:
  1. min_ij cov_ij > 10 * max(cov_roll_med, max_ij sigma_cov_ij)
  2. A_pix > 2 * noise_RMS_cons
  3. r_epoch_min > r_roll_p95 AND r_epoch_min > 5/sqrt(N_minpair)
  4. cov_R > 10 * sigma_cov_R (and cov_R > 0)
  5. A_repro_b >= 0.5 * A_repro_min AND min_ij cov_ij(bright) >
     10 * max_ij sigma_cov_ij(bright)
Classification (for passing groups): DETECTOR-SPECIFIC if
r_epoch_min - r_xdet >= 0.2; FIELD-COMMON if r_xdet >= r_epoch_min -
0.05; else ORIGIN-UNRESOLVED. SYMMETRIC flag if r_rot >= r_epoch_min.
FILTER-COMMON flag if r_xfilt >= 0.5. A filter has a reproducible
per-pixel pattern iff >= 5 of 18 detectors are REPRODUCIBLE in that
filter (descriptive; gates are per group). Everything else is a
measured amplitude/limit with its floors. Sensitivity statement
(frozen template): "the per-group sensitivity to reproducible
per-pixel gain is sqrt(max(cov_roll_med, max sigma_cov)) (quoted per
group); the smallest reproducible per-pixel RMS this sample can pass
is ~3.2x that floor by gate 1 combined with gate 2, and the planted
5e-3 RMS pattern recovery ratio is quoted as the estimator
sensitivity check."

## Machine discipline (frozen)
kurn only, NO Mac compute (scripts authored in the synced tree and
copied to kurn; every execution — including pilots, figures and the
validator — runs on kurn; only reading/viewing of copied-back figures
and tables on the Mac). 1 computing worker. Gates: start a worker
only while 1-min load < 40; NEVER start at load >= 48 (launcher
refuses >= 40). nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR = 1
in shell AND at top of every script before numpy import. No process
above ~100% CPU per core; no process above ~20 GB. Range reads only;
no frame/catalogue retained on disk. Retained footprint in
work/muse_1043flatpix/ <= 2 GB (per-group summary products, stride-4
maps and crops only; full per-pixel maps are not retained). Own
folders only: code/muse_1043flatpix/, work/muse_1043flatpix/,
skydex/muse_1043flatpix/. No git/PR/publishing by this agent.

## Deliverables (frozen)
Scripts in code/muse_1043flatpix/ (00_pilot, pixlib, 01_measure,
02_analyze, 03_planted, 04_pixelcheck, 05_figs, 06_make_entry,
l3io copy, run_all.sh, run_gated.sh); outputs in
work/muse_1043flatpix/; PNG figures <=150 KB each, VIEWED by this
agent via copies read on the Mac before finishing (viewing is not
compute); HANDOFF.md in work/muse_1043flatpix/ updated per stage.
Draft Skydex entry in skydex/muse_1043flatpix/<slug>/ with claim:,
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

## Amendment B1 (2026-12-14, mechanics; before any gain statistic)
Pilot evidence (00_pilot first run, mechanics only): with disc radii
doubled for mag<19 as the frozen text above states, the bright usable
fraction on the pilot frame was 0.0067 — the variant would mask
99.3% of the detector and is unusable. Inspection of the source code
that built the stored Gb grids (muse_1043skyflat 02_measure.py,
catalogue_mask bright branch) shows their disc call passes
bright=False, i.e. the Gb planes in the grids were built with the
UNDOUBLED radii table. Estimator identity with those stored planes
requires the undoubled geometry. Amendment: bright discs use the
undoubled muse_1043skyflat radius table (mag<19 only), UNION the
primary bbox mask. No gate, threshold (gate 5's form), sample or
statistic definition changes. The pilot also used nanmax where data
NaNs propagate (identical-mask check already held); mechanics only.

## Amendment B2 (2026-12-14, estimator-definition correction; disclosed)
Trigger (seen on kurn, measure log line 1 only): the first completed
group (F062,wfi01) printed meas=True and A_repro_min=32.64e-3 at
184 s/group in the log. No A_pix, noise, covariance-pair,
correlation or roll statistic for any group had been computed into a
viewed table or read by this agent when the run was stopped (log had
exactly one completed group; the second was in progress and was
discarded with the first group's outputs, measure restarted clean).
Diagnosis (definition, not a threshold): the frozen text above
defines noise_RMS_cons = median pairdiff RMS / 2, calling /2
"deliberately stricter" than the exact 3-epoch value /sqrt(6). That
translation from the two-epoch (kepflatpix) identity is an error in
this three-epoch design: with equal frame counts per epoch, a
pair-difference variance equals 2x the per-epoch mean noise variance,
and the 3-epoch combined-mean noise variance is that divided by 3,
i.e. pairdiff RMS/sqrt(6) exactly. Gate 2 as frozen (/2) would
require the reproducible signal RMS to exceed ~1.3x the per-epoch
noise RMS — unreachable for any percent-level gain and inconsistent
with the frozen sensitivity template ("smallest passable RMS ~3.2x
the floor by gate 1 combined with gate 2"), which presupposes gate 2
compares A_pix against the noise of the SAME combined mean whose RMS
A_pix is.
Amendment (no gate NUMBER changes; gate 2's factor 2 and all other
gates/thresholds unchanged): noise_RMS_cons = median_ij(RMS_ij) /
sqrt(6), the exact combined-mean noise. The first group's outputs
are discarded and the measure restarted from group 1 under B2; its
printed log line above is the only statistic seen before this
amendment. Column name noise_cons_1e3 unchanged.
