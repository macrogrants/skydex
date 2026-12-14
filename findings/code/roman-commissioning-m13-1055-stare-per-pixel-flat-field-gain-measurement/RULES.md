# muse_m13flatpix -- per-pixel flat-field gain measurement, M13 (program 1055) stare -- FROZEN RULES

Frozen 2026-12-14 (kurn clock date), BEFORE any per-pixel flat statistic
was computed for this search. What had been done at freeze time: read
AGENTS_COMMON.md, PLAN_BACKGROUND.md and the progress-muse.md tail on
kurn; read in full the wave-39 flatpix method sources on kurn --
muse_kepflatpix RULES.md (128-px high-pass per-pixel estimator, epoch
split), muse_bulgeflatpix RULES.md + flatpix_lib.py + 01_measure.py
(split-half covariance gates, shift/shuffle nulls, bright variant,
median-stack verification), muse_lmcflatpix RULES.md incl. Amendment H1
(high-pass covariance; independence floor) -- and the M13 predecessor
muse_m13skyflat RULES.md (incl. Amendments A1/A2), HANDOFF.md and
02_measure.py in full (the crowded-core A1 mask adopted verbatim below,
the frozen sample, grids, planes and Core grids reused read-only).
Inventory only, before freezing: the muse_m13skyflat F146 sample frame
(12 exposures, 4 per date 2026-10-02 / 2026-11-04 / 2026-11-05, all NONE
dither; roll_ref 239.001 deg Oct vs 206.215 deg Nov, a 32.8-deg roll
change); its frames table for F146 (216 OK detector-exposures, 1 ERROR
row with an OK retry; usable fractions 0.49 on wfi02 in Oct and 0.51 on
wfi14 in Nov, 0.68-0.92 elsewhere; Core blocks only on wfi02-Oct
(~134 blocks/frame) and wfi14-Nov (~133)); the Skydex findings index on
kurn (1009 findings, "flatpix" substring 0 hits; program-1055 rows are
transient/variable/binary topics, none a flat measurement). Folders
code/muse_m13flatpix, work/muse_m13flatpix, skydex/muse_m13flatpix
verified absent on kurn before this task. No 1055 per-pixel value,
stack, covariance or gain statistic has been computed or viewed for
this search.

## Novelty gate (checked first, 2026-12-14) -- PASS, duplicate stop NOT triggered
- muse_m13skyflat (1055, THIS field, same F146 exposures): post-plane
  residual PATTERNS at 128-px-block / arcminute scale per
  (filter,detector), block medians over >=1000 px. Native per-pixel
  gains are averaged away by construction; no pixel-to-pixel
  statistic. Quoted here only as the large-scale prior and as the
  source of the reused sample, planes and Core grids; its A8/r values
  are NOT re-measured as a headline. Dedup boundary (frozen): the
  gated observable here is the 128-px-block-median HIGH-PASS component
  of the per-pixel mean maps (scales >=128 px removed by construction,
  the kepflatpix convention); the raw all-scale covariance is reported
  descriptively only, never gated.
- muse_m13gain (1055): per-amplifier segment LEVEL STEPS across
  31 channel boundaries from the skyflat block grids. Segment scale,
  not per-pixel gains. muse_m13hotpixels: static sharp-defect census
  (counts above empirical thresholds), not the RMS/covariance of the
  ordinary-pixel gain distribution; extreme defective pixels are
  clipped out of the present estimator (stated limit) exactly because
  they are that census observable. muse_m13readnoise: noise sigma /
  lag correlations, not gains. muse_m13persistence / muse_m13cosmic /
  muse_m13crosstalk / muse_m13nonlin / muse_m13bf: different
  observables, disjoint.
- Wave-39 flatpix siblings (same launch family, disjoint fields):
  muse_kepflatpix (1087 Kepler tile F146, own 36-exposure sample,
  128-px high-pass, r>=0.5 epoch gates), muse_bulgeflatpix (1054 bulge,
  4 exposures/group, covariance gates), muse_lmcflatpix (1018+1006,
  H8 high-pass covariance gates). This entry is the M13 1055 stare
  member: NONE-dither stare, epoch split across the 32.8-deg roll
  change, crowded-core A1 masking mandatory.
- muse_skyflat (PR1428, deep fields 1049/1062/1084) and muse_starflat
  (PR1076, deep-field catalogue-level coarse bins): block/arcminute
  and catalogue observables, disjoint programs.
- This is a non-positional instrument measurement; no cone search
  applies and the Skydex index was NOT rebuilt (read-only parse of the
  existing index, recorded here). No object is claimed; the
  UNKNOWN-OBJECTS table is expected empty.
- If the coordinator judges the high-pass per-pixel observable
  duplicative of muse_m13skyflat, the STOP rule applies.

## Question (frozen)
L2 _cal products are already pipeline flat-corrected with a reference
flat the public files do not carry as a separable array in this
measurement, so the absolute QE flat cannot be recovered here. What
CAN be measured, and is the frozen question: after masking sources in
L2 F146 exposures of the M13 stare (program 1055, crowded globular
cluster core) and removing each detector-exposure scalar level and
plane, then removing each half-mean map's own 128-px block medians, is
there a reproducible PER-PIXEL (native 4088x4088 pixel-to-pixel)
fractional gain-deviation pattern per detector in the DETECTOR frame,
repeating between the two roll epochs (2026-10-02, roll 239.00 deg vs
2026-11-04/05 pooled, roll 206.21 deg)? Passing detectors are residual
per-pixel gain MEASUREMENTS (candidate residual flat systematics in
the L2 cal products as traced by masked sky background); no
astrophysical source, diffuse-background claim, absolute-QE claim or
cause (pixel QE vs additive dark/defect terms, which this sky-pixel
estimator does not separate) is claimed under any outcome.

Stated discrimination limits (frozen text, carried into the entry):
(i) The stare is fixed-pointing within each date (NONE dither), so the
primary split is the cross-epoch split across the 32.8-deg roll
change: sky-fixed structure (unmasked PSF wings of the dense cluster
population, which rotate with the sky) does not repeat at the same
detector pixels across epochs, while a detector-fixed per-pixel gain
does; the within-November split (same roll both dates) is computed
only as a descriptive sky-leakage diagnostic and gates nothing.
Residual structure centred exactly on the roll axis would rotate in
place; it is bounded by the core-exclusion sensitivity (gate 4), and
wfi02 (Oct core detector) / wfi14 (Nov core detector) always carry
their core numbers. (ii) Crowding: the A1 bbox+disc mask leaves faint
wings partially unmasked by design; wing leakage is bounded by the
bright-dilation variant (gate 3) and would shrink under dilation if
it drove the signal. (iii) The estimator clips extreme per-frame
outliers, so persistently extreme defective pixels (the hotpixels
census observable) are excluded from the gain RMS; the measurement is
the distribution of ordinary pixels.

## Sample (frozen; reuse read-only, no new selection)
- The muse_m13skyflat frozen sample restricted to F146 exactly:
  work/muse_m13skyflat/sample.csv rows with filt=F146 (12 exposures,
  4 per date on 2026-10-02, 2026-11-04, 2026-11-05, all NONE dither,
  exptime 66.41188 s) and work/muse_m13skyflat/grids/*.npz for those
  exposures (G, Gb 32x32 block grids used ONLY to refit each frame
  plane; Core grids used for gate 4). Read-only; nothing under
  work/muse_m13skyflat is written by this search. 01_manifest verifies
  the 12-exposure list, the 216 OK F146 frame rows and grid presence,
  and fails loudly otherwise (expected values above).
- Epochs (frozen, from sample metadata roll_ref): epoch A = the
  2026-10-02 exposures (4); epoch B = 2026-11-04 + 2026-11-05 pooled
  (8; identical roll 206.215 deg). The primary split-half is
  A vs B. (The muse_m13skyflat ceil-half date split mixed Nov-04 into
  the early half; that split is NOT reused here -- epoch purity across
  the roll change is the point of the stare geometry, and this choice
  is frozen from metadata before any pixel statistic.)
- Detectors: all 18 (wfi01..wfi18), F146 only. Other filters are NOT
  measured here (scope limit stated in the entry; their large-scale
  behaviour is muse_m13skyflat scope).
- Frame quality (mechanical): a detector-exposure is BADQ and excluded
  from its epoch accumulator iff its refitted plane intercept a is
  non-finite or <=0 (either variant), its grid file is missing, its
  muse_m13skyflat frame row is not OK, or a read fails. BADQ frames
  are listed per group; no frame is excluded because of its residual
  values.
- New L2 _cal.asdf range reads (data, dq, dq2) and L4 _cat.parquet
  fetches per detector-exposure, in memory only, nothing retained.

## Per-frame estimator (frozen)
- Pixel value V = data * SB, SB = 1e15/206264.806^2 (muse_skyflat M1
  convention; per-frame scalar cancels in the fractional residual).
- Plane per frame: OLS plane a + bx*u + by*v refitted from the stored
  32x32 block grid G (and from Gb for the bright variant), their
  plane_from_grid verbatim (block-centre u,v in [-1,1]). Per-pixel
  fractional residual f = (V - (a + bx*u_xy + by*v_xy)) / a with
  u_xy = (x - 2043.5)/2043.5 per column, v_xy likewise per row.
  Bright variant f_B uses the Gb-refitted plane.
- Usable pixel: finite data, dq==0 and dq2==0, outside the catalogue
  mask. PRIMARY mask (muse_m13skyflat Amendment A1, crowded-core
  mandatory, identical geometry): UNION of all L4 source bboxes
  expanded by 1 px PLUS discs of radius 1.0 arcsec for AB<19 sources
  only (1 arcsec = 1/0.1092 px; EDT dilation on rounded centres,
  verbatim from muse_m13skyflat catalogue_mask). BRIGHT variant:
  bboxes expanded by 1 px for AB>=19 and by 6 px for AB<19 PLUS discs
  of radius 2.0 arcsec for AB<19 only (their bright variant verbatim).
  Bbox union via a 2D difference array (exact rectangles); pilot gate
  below proves the difference-array bbox union identical to naive
  rectangle stamping on the pilot frame.
- Clipping (frozen, bulgeflatpix semantics on f): on primary-usable
  pixels, TWO symmetric 5-sigma robust passes on f_P (median +/-
  5*1.4826*MAD, recomputed per pass; med/MAD from the deterministic
  every-7th usable pixel in raster order). The resulting clip applies
  to both variants (bright usable = primary clipped-usable AND outside
  the bright mask).
- Coverage counts retained per frame (usable fractions primary/bright
  pre- and post-clip, ncat) and reported in aggregate.
- Pilot (mechanics only, before the main run; 00_pilot.py): on the
  first F146 sample exposure, wfi02 (the crowded Oct core detector)
  and wfi18: (a) frame_f computed twice gives identical usable masks
  and identical f on usable pixels; (b) the G-refitted plane equals
  the muse_m13skyflat frames.csv plane (a, bx, by) for that frame to
  1e-9 relative; (c) the difference-array bbox union equals a naive
  stamp union exactly (primary and bright). PASS iff all three hold;
  on FAIL fix mechanics, no threshold changes. The pilot frame is
  re-measured in the main run.

## Stacking and per-detector statistics (frozen)
- Group = detector (18 groups), its 12 sample exposures. Accumulators
  per group in memory only (float32 sums + uint8 counts): epoch A
  (Oct, 4 frames), Nov-04 (4), Nov-05 (4), for primary and bright
  variants; epoch B sums/counts are the Nov-04+Nov-05 sums. No frame
  retained.
- Half-mean validity: epoch-A mean valid iff count_A >= 3 (of 4);
  epoch-B mean valid iff count_B >= 6 (of 8); likewise per variant.
  Full map = (sum_A+sum_B)/(cnt_A+cnt_B) where valid in both halves.
- HIGH-PASS (primary observable): H128(M) = M - (own 128-px block
  medians of M), blocks edges 0,128,...,3968,4088 (last block 120 px),
  block median over M-valid pixels in the block, block valid iff
  >=4000 valid pixels; pixels in invalid blocks are invalid in H128.
  Applied to each half mean and to the full map separately. The raw
  (un-high-passed) half means are kept for descriptive *_raw
  statistics only.
- Primary per-detector statistics over pixels valid in H128(A) and
  H128(B): cov_hp = covariance(H_A, H_B); covRMS_hp = sqrt(max(cov,0))
  (x1e3 reported); r_epoch = Pearson(H_A, H_B); RMS(H_A), RMS(H_B),
  RMS(full H), RMS(H_A-H_B) reported alongside (noise floor visible);
  var_A, var_B and N for the independence floor
  sigma_cov = sqrt(var_A*var_B/N).
- Shift/shuffle nulls C1 (frozen, bulgeflatpix set): 3 circular shifts
  of H_B by (+13,+29), (-41,+17), (+101,-53) px (rows,cols) and
  2 seeded permutations of H_B values over the common set (rng seed
  20261214 + 1000*group_index + realisation), cov recomputed
  identically; A_sh_i = sqrt(max(cov_i,0)); operative amplitude floor
  = max(A_sh_i). False-positive count of gates 1+2 on the 5x18 control
  realisations reported in aggregate (descriptive).
- Bright variant: identical accumulation/validity/high-pass on bright
  usable pixels, giving covRMS_hp_b, r_epoch_b on its own common set,
  and r_brightcorr = Pearson(full-primary H, full-bright H) over
  pixels valid in both, stride-2 subsampled.
- Core-exclusion sensitivity (gate 4): core pixel = pixel whose
  128-px block is Core=True in ANY of the group's 12 stored skyflat
  Core grids. cov_hp_core / r_core recomputed on the primary common
  set minus core pixels (identical by construction when a detector
  has no core blocks in either epoch).
- Within-November diagnostic (descriptive, gates nothing): Nov-04 vs
  Nov-05 primary H128 means (valid iff count >=3 of 4 each):
  cov_nov, r_nov. Same roll both dates, so sky-fixed leakage repeats
  here; reported as the leakage scale, never as a flat claim.
- Raw descriptive (connection to muse_m13skyflat, NOT gated):
  covRMS_raw, r_raw on the un-high-passed half means.
- Cross-detector / rotation (descriptive flags): stride-4 full-primary
  H maps saved per group during measurement (npz intermediates,
  deleted after analysis): r_xdet = median Pearson vs the other
  17 detectors over pixels finite in both; r_rot = Pearson(full H,
  180-deg-rotated full H) stride-2. Row/column profile RMS of the
  stride-4 full H map (values clipped at +/-0.5) reported.
- Target detector for figures/planting: wfi07 if measurable, else the
  first measurable detector in wfi01..wfi18 order. Its full-resolution
  epoch-A, epoch-B and full primary H maps are saved during
  measurement (one file).

## Controls and planted tests (frozen, all computed and reported)
- C1 shift/shuffle nulls (above), per detector.
- C2 bright dilation variant (gate 3). C3 core exclusion (gate 4).
- C4 within-November same-roll diagnostic (above, descriptive).
- C5 cross-detector / rotation (above, descriptive flags).
- Planted recovery (frozen): per-pixel white pattern P ~ N(0, 0.01^2)
  per pixel (rng seed 20261214, detector shape 4088x4088, clipped to
  +/-0.05), added to f of EVERY frame of the target detector (identical
  masks/clipping path: plant added after masking, before accumulation,
  in a dedicated rerun of that detector only, planted and real
  accumulator sets in the same pass). D = planted full H128 map minus
  real full H128 map over commonly valid pixels. PASS iff
  corr(D, H128(P)) >= 0.9 AND RMS(D)/RMS(H128(P)) in [0.5, 2.0].
  Null plant P=0 reported (differential identically 0 by construction;
  operative nulls are C1 and the epoch difference). Planted failure
  is an estimator failure and voids any reproducible claim.
- Pixel verification (threshold frozen HERE, before results): for each
  detector passing all gates (cap 18, i.e. all of them), a fresh
  re-read pass computing the per-pixel MEDIAN of f_P over usable frames
  (pooled epochs, valid iff usable in >=8 of 12 frames), high-passed
  with the same H128 operator. PASS iff corr(median-stack H map,
  frozen full-primary H map) >= 0.5 over common valid pixels. Failing
  maps are reported FAIL and excluded from the verified headline count.
- Latent/persistence: no single-exposure feature is claimed (the
  quantity is a 12-exposure, cross-epoch aggregate); sparse latents
  are bounded by the f-clip and by the cross-epoch split (a latent
  falls on different detector pixels after the 32.8-deg roll change
  unless its source saturated the same pixel in both epochs). A direct
  preceding-exposure pairing is NOT RUN (NOT CHECKED, reason: aggregate
  measurement; muse_m13persistence measures that observable on F146).
  Satellite trails are not explicitly masked (stated limitation);
  trail pixels are single-frame and dilute rather than create
  cross-epoch covariance.

## Decision rules (frozen thresholds)
A detector is MEASURABLE iff >=3 epoch-A and >=6 epoch-B frames are
non-BADQ AND common-valid H128 pixels >= 1,000,000 AND bright
common-valid H128 pixels >= 1,000,000.
A measurable detector is REPRODUCIBLE-PER-PIXEL-FLAT iff ALL:
  1. covRMS_hp >= 2 * max(A_sh_i) over the 5 controls AND
     covRMS_hp >= 1e-3 (0.1% materiality floor) AND
     cov_hp > 10 * sigma_cov (independence floor; wave-39 gate forms
     from bulgeflatpix gate 1 and lmcflatpix gate 1, verbatim).
  2. r_epoch >= 0.01 (frozen minimal split-half correlation at the
     pixel scale; bulgeflatpix rationale: with >=1e6 pixels and the
     max-null amplitude gate this is a significance statement -- a
     block-scale r>=0.5 gate would demand the flat dominate
     single-pixel noise in a 4-frame half, which is not the
     pixel-scale question and was NOT adopted).
  3. covRMS_hp_b >= 0.5 * covRMS_hp AND r_brightcorr >= 0.5 AND
     r_epoch_b >= 0.01 (bright variant measurable by the rule above).
  4. covRMS_hp_core >= 0.5 * covRMS_hp AND r_core >= 0.5 * r_epoch
     (core-exclusion sensitivity; ratios are 1 by construction for
     detectors with no core blocks).
Classification flags (descriptive): COMMON-GEOMETRY if r_xdet >= 0.5;
SYMMETRIC if r_rot >= 0.5. Ensemble: the F146 stare is claimed to have
a reproducible per-pixel flat (majority claim) iff >=5 of 18 detectors
are REPRODUCIBLE-PER-PIXEL-FLAT (the skyflat-family majority rule);
otherwise per-detector verdicts stand alone. Everything else is a
measured amplitude/limit with its per-detector null floor.
Sensitivity statement (frozen template): "the per-pixel reproducibility
floor per detector is max(2x the largest shift/shuffle control
amplitude, 10x the independence sigma_cov in variance, 1e-3 RMS),
quoted per detector; the planted 0.01 RMS white pattern recovery
(corr and ratio) is the estimator sensitivity check."

## Machine discipline (frozen)
kurn only, NO Mac compute (scripts authored in the synced tree and
copied to kurn; every execution -- including pilots, figures and the
validator -- runs on kurn; only reading/viewing of copied-back figures
and tables on the Mac). 1 computing worker. Gates: start a worker
only while 1-min load < 40 (launcher waits while load >= 40, polling);
NEVER start at load >= 48. nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR = 1
in shell AND at top of every script before numpy import. No process
above ~100% CPU per core; no process above ~20 GB. Range reads only;
no frame/catalogue retained on disk. Retained footprint in
work/muse_m13flatpix/ <= 2 GB (per-detector summary products, stride-4
intermediates deleted after analysis, one target full-res file).
Own folders only: code/muse_m13flatpix/, work/muse_m13flatpix/,
skydex/muse_m13flatpix/. No git/PR/publishing by this agent.

## Deliverables (frozen)
Scripts in code/muse_m13flatpix/ (00_pilot, 01_manifest, flatpix_lib,
02_measure, 03_analyze, 04_planted, 05_pixelcheck, 06_figs,
07_make_entry, l3io copy, run_all.sh, run_gated.sh, stage script);
outputs in work/muse_m13flatpix/; PNG figures <=150 KB each, VIEWED by
this agent via copies read on the Mac before finishing (viewing is not
compute); HANDOFF.md in work/muse_m13flatpix/ updated per stage.
Draft Skydex entry in skydex/muse_m13flatpix/<slug>/ with claim:,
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
wording discipline: the word null never appears in a title; the entry
is a measurement/limits draft. No git/PR by this agent.

## Amendment log
- Mechanics amendment M1 (2026-12-14, before any execution; no statistic,
  sample or gate value affected): the load-gate launcher WAITS (polls)
  while the 1-min load is >= 40 and starts a worker only below 40, so it
  never starts at >= 48; this matches the brief wording "wait>=40
  never>=48". The frozen text above ("refuses >= 40") is superseded by
  this amendment. Also recorded here (mechanics, pre-statistics): in
  flatpix_lib.frame_f the bright fractional map is computed independently
  as (V-planeGb)/ab, not derived from the primary map (the wave-39 bulge
  library derives it from fP, which double-subtracts a plane; noted in
  the lib docstring).
- Mechanics amendment M2 (2026-12-14, pixelcheck runtime only; seen
  before amendment: 05_pixelcheck had run 17 min without completing its
  first detector -- numpy nanmedian over the (12,4088,4088) stack -- so
  no pixelcheck correlation had been seen; the step was stopped and its
  partial output discarded). The per-pixel median over usable frames is
  computed instead by replacing NaN (unusable) with +inf, sorting along
  the 12-frame axis, and gathering the middle element(s) by per-pixel
  usable count -- algebraically identical to nanmedian for every pixel
  with count>=1 (odd count: the middle; even: mean of the two middles).
  Estimator, validity (>=8 of 12) and the corr>=0.5 gate are unchanged.
  Equivalence of the sentinel-sort median to nanmedian was verified
  exactly (maxdiff 0.0) on a synthetic (12,50,60) array before relaunch.
- Mechanics amendment M2b (2026-12-14, runtime only; seen before
  amendment: the M2 form still had not completed one detector in 11 min
  -- axis-0 sort on (12,4088,4088) is cache-hostile -- and no pixelcheck
  correlation had been seen; the step was stopped again). The stack is
  transposed to (4088,4088,12) contiguous so the sort/gather run along
  the innermost axis. Identical values; estimator and gates unchanged.
