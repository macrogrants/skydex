# muse_kepflatpix — Kepler tile 1087 F146 per-pixel flat-field gain measurement — FROZEN RULES

Frozen 2026-12-14 (kurn clock, before any per-pixel statistic for this
search). What had been done at freeze time: read AGENTS_COMMON.md,
PLAN_BACKGROUND.md and the progress-muse.md tail on kurn; read the
muse_skyflat method (PR1428, deep fields 1049/1062/1084) and the
muse_kepskyflat RULES.md/HANDOFF.md/entry on kurn in full (Kepler tile
1087 F146 large-scale sky-flat residuals, published); inventory counts
only for this topic (988-exposure population and the 36-exposure frozen
sample already built by muse_kepskyflat from its metadata inventory);
Skydex index/programme check on kurn (1087 rows listed, none a per-pixel
flat measurement). No 1087 pixel value has been averaged per pixel, and
no per-pixel map, RMS, correlation or shuffle statistic has been
computed or viewed by this agent.

## Novelty gate (checked first, 2026-12-14) — PASS, duplicate stop NOT triggered
- muse_kepskyflat (roman-kepler-tile-1087-f146-sky-flat-residuals,
  published): post-plane residual pattern at 128-px block / arcminute
  scale only (32x32 block medians, 8x8 arcminute bins), 36 exposures,
  1 of 18 detectors passes its gates (wfi18, large-scale). It measures
  no per-pixel quantity: individual pixel gains are averaged away
  inside each 128-px block median. Its numbers are quoted here, never
  re-measured as a headline.
- muse_skyflat PR1428 (deep fields 1049/1062/1084): same large-scale
  block estimator, disjoint programs, quoted method source only.
- Gain/segment siblings on disk use other observables and geometries:
  muse_kepgain / muse_deepgain / muse_bulgegain = per-amplifier
  (128-column channel) level steps from block grids; readnoise agents =
  noise scatter/lag correlations; starflat PR1076 = multiplicative
  point-source sensitivity maps at star positions (deep fields).
  None measures a per-pixel (single-pixel-to-single-pixel) flat-gain
  residual map in the detector frame for Kepler tile 1087.
- Kepler-tile siblings (kepcosmic, kephotpix, keppersistence, kepvar*,
  kepcolvar, kepbrightflux, keplerpsfspatial, kepnonlin, kepcrosstalk,
  keppmroman, etc. by folder): cosmic rays, static defects, persistence,
  variability, PSF, nonlinearity, crosstalk — none is a per-pixel flat
  gain map from masked sky pixels averaged over exposures.
- Dedup statement (frozen): this entry's observable is the per-pixel
  flat residual at scales below 128 px (pixel-to-pixel within-block
  structure), high-passed against the 128-px block medians so the
  PR1428/kepskyflat large-scale component is removed by construction.
  The raw (un-high-passed) per-pixel mean map is reported descriptively
  only, for connection to the published large-scale result. If the
  coordinator judges this duplicative, the STOP rule applies.
- This is a non-positional instrument measurement; no cone search
  applies. No object is claimed; UNKNOWN-OBJECTS is expected empty.

## Question (frozen)
After masking sources in L2 1087 F146 exposures and removing each
detector-exposure's scalar level and plane, is there a reproducible
PER-PIXEL (pixel-to-pixel, sub-128-px) flat-gain residual per detector
in the DETECTOR frame, repeating between the two epochs
(2026-10-09/10 epoch A and 2026-11-03 epoch B) and across a stratified
random split-half? Passing detectors are flat-gain MEASUREMENTS
(candidate residual per-pixel sensitivity systematics, hot/dead-pixel
populations included as measured); no astrophysical claim and no
physical cause beyond the named controls is claimed. A per-pixel map
built from sky pixels measures (sky x pixel sensitivity + additive
dark/defect terms, plane removed); additive hot-pixel structure and
multiplicative gain structure are not separated by this estimator and
that limit is stated wherever a passing RMS is quoted.

## Population and frozen sample (identical sample frame to muse_kepskyflat)
- Population: program 1087, all F146, 988 exposures, 17784
  detector-exposures, 28.46223 s, epochs A (354 exposures,
  2026-10-09/10) and B (634 exposures, 2026-11-03). Source: the
  metadata inventory copied read-only from
  work/muse_kepskyflat/inventory1087.csv; if absent the manifest fails
  loudly and is not rebuilt from pixel data.
- Measured sample (frozen algorithm, metadata only): the same 36
  exposures as muse_kepskyflat — 18 per epoch, centre-of-stratum
  indices int((i+0.5)*N_epoch/18) within each epoch in start order.
  The entry states plainly that 36 of 988 exposures were pixel-read;
  the population is the sampling frame only. All 18 detectors.
- Frame quality (mechanical, kepskyflat Amendment K1): BADQ if usable
  fraction after masking (pre-clip) < 0.10, or kept 128-px blocks
  < 100, or conversion metadata missing. BADQ frames are listed and
  excluded from that detector's accumulators. No frame is excluded
  because of its residual values.
- Stratified random split (frozen): rng
  np.random.default_rng(20261214); within each epoch permute its 18
  sample exposures and assign the first 9 to half R1, the rest to R2
  (9 A + 9 B per half). This split is secondary/descriptive as a gate
  (gate 3 below); the epoch split is primary because the halves are
  independent dates and scan pointings.

## Per-frame estimator (frozen; kepskyflat Amendment-K1 estimator for mask/plane)
- L2 _cal.asdf range reads (data, dq, dq2) and L4 catalogue in memory
  only (l3io copy). Nothing retained except per-detector accumulator
  products, 32x32 block grids, thumbnails and summaries (below).
- Usable pixel: finite data, dq==0 and dq2==0, outside the catalogue
  mask with the K1 Kepler disc table (arcsec: AB<17: 8, <18: 5, <19: 3,
  <20: 2, <21: 1.2, <22: 0.8, <24: 0.5, else 0.4; non-finite mag 0.4;
  bbox expanded by 2 px UNION only for AB<22 sources; bright variant
  radii x1.5 for AB<19); then two symmetric 5-sigma robust clipping
  passes (median +/- 5*1.4826*MAD, recomputed per pass).
- Plane: OLS a + bx*u + by*v over kept 128-px block medians (block
  kept iff >=1000 usable px and >=20% of the block, K1 rule), grid
  units G = data*SB (SB = 1e15/206264.806^2, skyflat Amendment-M1
  convention; per-frame fractional quantities cancel the scalar).
  Per-pixel model at pixel (x,y): a + bx*u_pix + by*v_pix with
  u_pix = (x-2043.5)/2043.5. Fractional per-pixel residual
  f = (data*SB - model)/a. The bright variant uses the same per-frame
  plane with its own stricter usable mask.
- Pilot (mechanics only, before the main run): one frame measured
  twice through the identical path must give identical usable mask,
  kept-block count >= 100 and max|f1-f2| == 0. On FAIL fix mechanics;
  no threshold changes. The pilot frame is re-measured in the main run.

## Per-detector accumulators and statistics (frozen)
Processing is detector-by-detector (resumable per detector). For each
detector, float32 sum/sumsq/count maps are accumulated per pixel for:
epoch A, epoch B, random halves R1/R2 (primary mask), and epochs A/B
(bright mask). Per-pixel epoch MEAN map = sum/count where count >= 12
(of 18). Combined mean = (sumA+sumB)/(cntA+cntB), valid where
cntA>=12 and cntB>=12 (and cnt>=24).
- High-pass (primary per-pixel observable): for a mean map, subtract
  its own 128-px block medians (32x32 blocks, edges 0,128,...,4088;
  block median over valid pixels in the block, valid block iff
  >=8000 valid pixels; pixels in invalid blocks are invalid in the
  high-pass map). H = mean - blockmedian(mean). Scales >=128 px are
  removed by construction; this is the dedup boundary vs kepskyflat.
- Clipping for primary statistics: robust sigma s = 1.4826*MAD(H_all)
  per detector; H maps are winsorised to median(H_all) +/- 5s for the
  gated RMS/correlation statistics (hot-pixel tails are reported
  separately as a census: fraction of valid pixels with
  |H_all - median| > 5s and > 10s, unclipped). Unclipped RMS and
  robust sigma are tabulated descriptively.
- A_pix = RMS of the clipped high-pass combined-mean map (fractional,
  reported in 1e-3). Noise floor: D_H = H_A - H_B (clipped maps);
  noise_RMS_mean = RMS(D_H)/2 (equal-half independent-noise identity).
  Excess per-pixel RMS = sqrt(max(A_pix^2 - noise_RMS_mean^2, 0)).
  Per-pixel across-exposure scatter (from sumsq) is reported as the
  median per-frame sigma_f per detector (descriptive cross-check of
  the noise floor).
- r_epoch = Pearson(H_A, H_B) over pixels valid in both (clipped).
- r_rand = Pearson(H_R1, H_R2) over pixels valid in both halves
  (cntR1>=12, cntR2>=12; clipped with the same H_all clip bounds).
- r_rot = Pearson(H_all, 180-degree-rotated H_all) (descriptive).
- r_xdet = median over the other 17 detectors of Pearson(H_all_i,
  H_all_j) over a frozen common pixel subsample (262144 seeded pixel
  positions, same positions for every detector, intersected with
  per-detector validity; descriptive classification input).
- Bright variant: H_A_b, H_B_b, H_all_b by the identical definitions
  on bright accumulators; A_pix_bright, r_epoch_bright.
- Raw descriptive (connection to kepskyflat, NOT gated): RMS of the
  un-high-passed combined mean map about its median, and r_epoch_raw.
- Block-grid cross-check: the per-frame 32x32 block-median fractional
  grids are stored; the pilot comparison in analysis recomputes the
  kepskyflat wfi18 arcminute amplitude/split correlation from those
  grids and requires agreement with the published values
  (A8 30.98e-3, r_split=r_epoch 0.833) within 2e-3 / 0.05 respectively
  as an estimator-identity check. Disagreement is reported as a
  mechanics failure and voids the per-pixel headline until explained.

## Controls and planted tests (frozen, all computed and reported)
- C1 spatial pixel shuffle (correlation null): per detector, 20
  realisations permuting the clipped H_A values among valid pixels
  (seed 20261214 + 1000*detector_index + realisation), Pearson vs H_B.
  Reported: median and p95 of r_shuffle. Amplitude null is the
  epoch-difference noise floor above (permuting pixels cannot change
  an RMS, so no shuffle RMS gate is frozen — stated plainly).
- C2 cross-detector r_xdet (above); C4 rotation r_rot (above);
  C5 bright-mask variant (above).
- Random-split control r_rand (above) — a second split-half with
  different exposure grouping; epoch halves are the primary split.
- Planted recovery (frozen): deterministic per-pixel pattern
  P ~ N(0, (5e-3)^2) per pixel (rng seed 20261215, detector shape),
  added to f of EVERY frame of one detector (wfi07 if measurable,
  else first measurable in detector order) in a dedicated re-read
  pass (02-style accumulation, epochs A/B only, planted and unplanted
  accumulator sets in the same pass). PASS iff corr(differential
  high-pass combined-mean map, high-pass P) >= 0.9 AND
  RMS(differential)/RMS(high-pass P) in [0.5, 2.0] over commonly
  valid pixels (clipped bounds from the unplanted H_all). Null plant
  P=0 is identically zero by construction and is reported as such
  (operative nulls are C1 and the epoch difference). Planted failure
  is an estimator failure and voids any reproducible claim.
- Pixel-level verification (threshold frozen HERE, before results):
  for each REPRODUCIBLE detector, a fresh re-read pass with an
  independent estimator: per-pixel MEDIAN across all usable sample
  exposures (pooled epochs), three-pass 4-sigma clipping per frame
  (instead of two-pass 5-sigma), same K1 mask, plane from 256-px
  block medians (own plane), high-pass at 64 px (instead of 128 px).
  PASS iff corr(verification high-pass median map, frozen H_all
  clipped) >= 0.5 over common valid pixels. Maps failing are reported
  FAIL and are not carried as verified in the headline count.
- Latent/persistence: no single-exposure feature is claimed; the
  observable is a 36-exposure per-pixel aggregate. Hot/defect pixels
  are bounded only by DQ masking, per-frame 5-sigma clipping and the
  bright variant; a direct preceding-exposure pairing is NOT RUN
  (NOT CHECKED, reason: aggregate measurement). Satellite trails are
  not explicitly masked (stated limitation).

## Decision rules (frozen thresholds)
MEASURABLE iff >=80% of detector pixels are valid in H_all (cntA>=12,
cntB>=12 and valid 128-px blocks) AND >=12 usable exposures in each
epoch for that detector.
REPRODUCIBLE-PER-PIXEL-FLAT iff ALL:
  1. A_pix > 2 x noise_RMS_mean (epoch-difference floor)
  2. r_epoch >= 0.5 AND r_epoch > p95(r_shuffle)
  3. r_rand >= 0.5
  4. A_pix_bright/A_pix >= 0.5 AND r_epoch_bright >= 0.5
Classification (for passing detectors): DETECTOR-SPECIFIC if
r_epoch - r_xdet >= 0.2; FIELD-COMMON if r_xdet >= r_epoch - 0.05;
else ORIGIN-UNRESOLVED. SYMMETRIC flag if r_rot >= r_epoch (reported).
Everything else is a measured amplitude/limit with its noise floor.
Sensitivity statement (frozen template): "the per-pixel reproducibility
floor per detector is 2x the epoch-difference noise RMS (quoted per
detector); the smallest reproducible per-pixel RMS this sample can
pass is that floor, and the planted 5e-3 RMS pattern recovery ratio
is quoted as the estimator sensitivity check."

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
work/muse_kepflatpix/ <= 2 GB (per-detector summary products and
thumbnails only; full per-pixel maps are not retained — planted and
pixel-verification passes re-read frames by design). Own folders
only: code/muse_kepflatpix/, work/muse_kepflatpix/,
skydex/muse_kepflatpix/. No git/PR/publishing by this agent.

## Deliverables (frozen)
Scripts in code/muse_kepflatpix/ (00_pilot, 01_manifest, pixlib,
02_measure, 03_analyze, 04_planted, 05_figs, 06_make_entry,
07_pixelcheck, l3io copy, run_all.sh, run_gated.sh); outputs in
work/muse_kepflatpix/; PNG figures <=150 KB each, VIEWED by this
agent via copies read on the Mac before finishing (viewing is not
compute); HANDOFF.md in work/muse_kepflatpix/ updated per stage.
Draft Skydex entry in skydex/muse_kepflatpix/<slug>/ with claim:,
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
