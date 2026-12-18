# muse_1026flatpix — per-pixel flat-field gain measurement, program 1026 — FROZEN RULES

Frozen 2026-12-14T16:43Z (kurn clock), BEFORE any program-1026 per-pixel
gain statistic (per-pixel RMS map, high-pass variance, excess over the
pipeline-error floor, tile/band amplitude, shuffle or planted statistic)
was computed for this search. What had been done at freeze time: read
AGENTS_COMMON.md, PLAN_BACKGROUND.md and the progress-muse.md tail
(wave-41 launch line for 1026flatpix, audit-first) on kurn; read in full
the wave-39/40 flatpix siblings muse_lmcflatpix RULES.md (incl.
Amendment H1, 8-px high-pass covariance gates), muse_1043flatpix
RULES.md (128-px high-pass, epoch pairs), muse_1061flatpix RULES.md
(H8 gates, pointing split), and the same-program predecessors
muse_1026skyflat RULES.md/HANDOFF.md (single exposure, Branch B scoped
stop, bbox-primary Amendment A1) and muse_1026readnoise RULES.md plus
its published per-detector summary table (err_med vs sigma_hp ratios,
used below only to set the frozen error-model bracket width).
No 1026 pixel value has been averaged per pixel by this agent, and no
per-pixel map, RMS, excess variance or shuffle statistic has been
computed or viewed. A mechanics-only pilot (00_pilot.py) runs after
this freeze and prints no gain statistic.

## Audit-first decision (frozen; the brief's audit-first instruction)
Step 00 (00_audit.py) tabulates, from data/index/keys.tsv and the
muse_1026skyflat frames_new.csv ONLY (no pixel values): key counts by
level/product for roman/public/1026/, distinct L2 exposure stems,
filters, detectors per stem. The inventory already on record (sibling
audits, quoted not re-measured as a headline) is exactly ONE exposure
stem r0102601001001001001_0001, F146, 101.19905 s, 2026-10-23T04:04Z,
18 detectors wfi01..wfi18, 1188 keys total.
- Branch A (feasible, NOT expected): if the audit shows >=2 distinct
  exposure stems in any filter, the sibling multi-exposure design
  applies instead (muse_lmcflatpix H1 form: detector-frame stacks,
  split-half covariance gates, roll shuffles) and this file is amended
  with a dated amendment BEFORE any statistic, stating what was seen.
- Branch B (scoped stop, expected and taken from the audit counts
  mechanically): every filter has exactly 1 exposure stem. Then
  cross-exposure reproducibility is IMPOSSIBLE BY CONSTRUCTION:
  split-half covariance/correlation between independent exposures is
  undefined, and no REPRODUCIBLE-PERPIXEL-FLAT verdict can be issued
  for any group at any amplitude. The sibling covariance gates
  (cov_split > 10x floors etc.) have no input and are NOT applied, and
  no within-exposure pixel split is substituted for them (splitting
  pixels inside one exposure tests pixel noise, not reproducibility).
- Branch B measurement (frozen here, before measurement): the
  cross-sectional per-pixel response WITHIN the single frame IS
  measurable descriptively: after source masking, plane removal and
  an 8-px high-pass, the total per-pixel fractional scatter per
  detector, its pipeline-error-predicted floor, and the
  error-model-dependent excess bracket (below). Headline limits are
  (i) the model-independent bound: since per-pixel gain variance,
  noise variance and sky-structure variance are non-negative and
  (to first order) additive in the high-pass fractional residual,
  the per-pixel gain RMS is at most the total winsorised high-pass
  RMS A_pix; and (ii) a clearly labelled model-dependent bracket
  that assumes the pipeline err array predicts the white-noise
  variance to within a frozen +-10% in sigma. The excess over the
  err floor is reported descriptively inside that bracket and is
  NEVER called a reproducible gain, a measured gain, or a detection:
  a 10% sigma error in err alone would fake an excess RMS of
  sqrt(1-0.81)*err_rms ~ 0.44*err_rms, dwarfing any percent-level
  gain, and that arithmetic is stated wherever the bracket is quoted.
  Branch B verdict for every detector is therefore
  UNMEASURABLE-FOR-REPRODUCIBILITY, with descriptive single-frame
  amplitudes and limits attached. If this design is judged
  indefensible by the coordinator, the entry stands as the audit
  scoped-stop limits draft either way (the audit and the
  reproducibility verdicts do not depend on the descriptive table).

## Novelty gate (checked first, 2026-12-14) — PASS, duplicate stop NOT triggered
DISTINCTION (the point of this entry): the skyflat series
(muse_skyflat PR1428; muse_1026skyflat, same single exposure) measures
LARGE-SCALE (128-px block / arcminute) post-plane patterns. The
wave-39/40 flatpix siblings (muse_lmcflatpix LMC 1018+1006,
muse_bulgeflatpix 1054, muse_kepflatpix 1087, muse_1043flatpix,
muse_1061flatpix, muse_m13flatpix, muse_eclipticflatpix,
muse_1007flatpix) measure PER-PIXEL gain reproducibility across
multiple exposures in DISJOINT programs. This entry is program 1026
only and, because 1026 has one exposure, measures only the
single-frame cross-sectional per-pixel scatter and its limits.
- muse_1026skyflat (same exposure, 18 detectors): 128-px block
  medians -> arcminute maps, A8_single median 6.62e-3 vs shuffle
  4.65e-3, 0/18 reproducible by construction. Per-pixel content nil
  by construction. Quoted here only as sample/plane/mask source.
- muse_1026gain (published batch): per-amplifier SEGMENT level steps
  (32 channels x 128 columns), single-exposure, 0/18. Segment means,
  not pixel-to-pixel gain.
- muse_1026readnoise (published): per-pixel NOISE sigma_hp and
  lag correlations in this same exposure. Noise scatter, no gain
  quotient, no high-pass fractional-residual RMS table. Its err vs
  sigma_hp agreement (ratios ~0.97-1.00 per detector in its summary
  table) motivates, but does not determine, the +-10% bracket above.
- muse_starflat (PR1076, catalogue fluxes, coarse bins, deep fields)
  and muse_1026hotpixels (static-defect census, scoped stop on this
  program): other observables, none a native-resolution per-pixel
  flat-scatter table for 1026.
- Skydex index on kurn (work/skydex_index/findings.csv, parsed
  read-only by 00_audit.py; NOT rebuilt): recorded in the audit
  output. Folders code/muse_1026flatpix, work/muse_1026flatpix,
  skydex/muse_1026flatpix verified absent on kurn before this task.
- This is a non-positional instrument measurement; no cone search
  applies. No object is claimed; UNKNOWN-OBJECTS is expected empty.

## Question (frozen)
L2 _cal products are already pipeline flat-corrected, so the absolute
QE flat cannot be recovered. Within the single 1026 F146 exposure,
after masking sources and removing each detector-exposure's plane,
what is the per-pixel (pixel-to-pixel, sub-8-px high-pass) fractional
scatter per detector in the detector frame, how does it compare with
the white-noise floor predicted by the pipeline err array, and what
upper limit on a residual per-pixel gain RMS follows (model-free
bound and +-10% err-model bracket)? Reproducibility across exposures
is NOT feasible for program 1026 in this release and is stated
verbatim wherever verdicts summarise. The estimator measures
(sky x pixel sensitivity + additive dark/defect terms + photon/read
noise + pixel-scale sky structure, plane and 8-px block means
removed) and does not separate multiplicative gain from additive
structure or from noise — stated wherever an amplitude is quoted.
No astrophysical source, diffuse-background claim, absolute-QE claim,
reproducible-gain claim, or physical cause is claimed.

Stated discrimination limits (frozen text, carried into the entry):
(i) ONE exposure, ONE filter, ONE date: no split-half, epoch,
cross-filter or cross-night test exists; the smallest reproducible
per-pixel gain amplitude testable in 1026 is unbounded (no test).
(ii) Additive hot/defect pixels are bounded only by DQ masking,
per-frame 5-sigma clipping and the bright variant; a direct
preceding-exposure latent pairing is NOT RUN (NOT CHECKED/NOT
APPLICABLE inside 1026: no preceding 1026 exposure exists; latents
from other programs on these detectors cannot be excluded and are a
stated limit, never recorded as a pass). Satellite trails are not
explicitly masked (stated limitation); in one snapshot a trail
enters the descriptive scatter with no split gate.
(iii) Faint PSF wings below the bbox mask and uncatalogued faint
sources contribute pixel-scale sky structure to the scatter; the
bright variant bounds the bright-source part only.

## Sample (frozen; reuse read-only, no new selection)
- Audit-driven: every distinct L2 exposure stem for program 1026 in
  keys.tsv (expectation: the single stem above, all 18 detectors).
- Planes (frozen reuse): per detector-exposure plane coefficients
  (a,bx,by) in G = data*SB units (SB = 1e15/206264.806^2) from
  work/muse_1026skyflat/frames_new.csv (18 rows, all OK, 0 BADQ at
  freeze time), built there from 128-px block medians under the
  Amendment-A1 bbox-primary mask. Read-only reuse; nothing under
  work/muse_1026skyflat is written by this search.
- Groups: (F146, detector) x 18, one frame each.
- Frame quality (mechanical): a detector-exposure is usable iff its
  frames_new row is OK/not BADQ, its plane intercept is finite and
  > 0, and its re-read primary usable fraction (pre-clip) >= 0.10.
  Read failures after helper retries are recorded ERROR and excluded
  from that detector's row. No frame is excluded because of its
  pixel values beyond the frozen clip.

## Per-frame estimator (frozen)
- L2 _cal.asdf range reads (data, dq, dq2, err) and L4 _cat.parquet
  in memory only (flatlib.py, adapted from muse_1061flatpix flatlib
  + muse_1026skyflat masks; l3io copy). Nothing retained except
  per-detector summaries, stride-4 high-pass intermediates, exemplar
  crops and tables.
- Usable pixel: finite data, dq==0 and dq2==0, outside the catalogue
  mask. PRIMARY mask: UNION of all L4 source bboxes expanded by 2 px
  (muse_1026skyflat Amendment A1 verbatim; difference-array
  implementation, pilot-proved identical to stamping). BRIGHT
  variant: primary UNION discs (normal frozen radii: m<17:20,
  <18:12, <19:8, <20:5, <21:3, <22:2, <24:1.2, else 0.8 arcsec;
  1 arcsec = 1/0.1092 px) for mag<19 sources only (Am2/A1 bright
  form), SAME plane as primary. The bright variant deliberately
  uses the same plane (the stored bright-plane intercept does not
  exist in frames_new.csv; muses_1061flatpix same-plane precedent).
- Fractional residual: f = data*SB/P - 1, P = a + bx*u + by*v,
  u = (x-2043.5)/2043.5 per column, v per row. Error fraction:
  e = err*SB/P (same plane; pipeline err in data units).
- Clipping (frozen): TWO symmetric 5-sigma robust passes on f over
  primary-usable pixels (median +/- 5*1.4826*MAD, recomputed per
  pass; med/MAD from every-7th usable pixel in raster order,
  threshold applied to every pixel — muse_bulgeflatpix/1061flatpix
  mechanics). Bright usable = clipped-primary AND outside the
  bright mask.
- Pilot (mechanics only, after freeze, before main run): one frame
  (F146 wfi07) measured twice through the identical path must give
  identical usable masks and max|f1-f2| == 0; difference-array
  primary mask must equal the stamp-union mask exactly on that
  frame; plane lookup must return the frames_new coefficients.
  On FAIL fix mechanics; no threshold changes. The pilot frame is
  re-measured in the main run.

## High-pass and per-detector statistics (frozen)
- High-pass H8 (muse_lmcflatpix Amendment H1, verbatim): aligned
  8x8-px blocks (4088 = 8*511); block mean over valid pixels (block
  valid iff >=32 of 64); H8(M) = M - blockmean, defined on valid
  pixels in valid blocks. The gated observable in the sibling
  multi-exposure design is pixel-to-pixel structure only; here the
  same operator defines the descriptive scatter and removes any
  >=8-px structure (including the muse_1026skyflat block-scale term)
  by construction — also the dedup boundary vs muse_1026skyflat.
  Attenuation of white per-pixel variance by (1 - 1/64) is applied
  explicitly in the err-floor formula below and stated, not hidden.
- Notation per detector: f (primary), H = H8(f), Hb = H8(f) on
  bright-valid pixels, e = error-fraction map.
- A_pix_raw = RMS of H about its median over H-valid pixels;
  A_pix = RMS of H winsorised to median(H) +/- 5*s_H, where
  s_H = 1.4826*MAD(H) over H-valid pixels (primary headline scatter;
  winsorisation matches the sibling 1043flatpix gated form).
  var_wins = A_pix^2 (about the median; median is ~0 by the clip).
  n_Hvalid, frac_Hvalid = count / 4088^2.
- Err floor (frozen formula): V_err = (63/64) * mean(e^2 over
  H-valid pixels); A_err = sqrt(V_err). The (63/64) factor is the
  white-noise H8 attenuation; lag-1 noise correlation (~0.04-0.06
  in the muse_1026readnoise table) makes this an approximation,
  stated as such.
- Excess bracket (descriptive, model-dependent):
  A_ex = sqrt(max(var_wins - V_err, 0));
  A_ex_lo = sqrt(max(var_wins - 1.21*V_err, 0))  [err sigma 10% high]
  A_ex_hi = sqrt(max(var_wins - 0.81*V_err, 0))  [err sigma 10% low;
  this is also the model-dependent upper-limit column UL_model].
- Model-free bound (headline limit): UL_total = A_pix. Frozen
  statement: per-pixel gain RMS <= A_pix under variance additivity
  with non-negative noise/sky-structure terms, after the frozen
  mask/clip/H8; this bound includes ALL pixel-scale noise and is
  therefore weak (expected ~0.1), which is precisely why no gain
  measurement is claimed from one exposure.
- Bright analogues: A_pix_b, A_err_b, A_ex_b, A_ex_hi_b on
  bright-H-valid pixels; r_brightcorr = Pearson(H, Hb) over pixels
  H-valid in both.
- Bands (frozen, muse_lmcflatpix form): 16 tiles of 1022 px
  (edges 0,1022,2044,3066,4088), 8 row bands + 8 col bands of
  511 px. Per band: N, A_pix_band (winsorised RMS of H in band,
  band-own median/sigma), A_err_band, A_ex_band. Tile breadth
  count = tiles with var_band > V_err_band (descriptive only).
- Cross-detector (descriptive, from stride-4 H maps saved per
  detector): r_xdet = median Pearson vs the other 17 detectors
  over pixels finite in both. With one exposure a common pattern
  is degenerate between field-common sky and focal-plane
  systematics; NO classification (DETECTOR-SPECIFIC/FIELD-COMMON)
  is issued. r_rot = Pearson(H, 180-deg-rotated H) stride-2,
  descriptive only.
- Stride-4 H maps (1022x1022, NaN where invalid) saved per detector
  as intermediates for r_xdet/figures/pixelcheck. Central
  1024x1024 crops (1532:2556) of f, H and validity saved for
  exactly three detectors: (F146,wfi01) first, (F146,wfi07)
  planted target, (F146,wfi18) last.

## Controls and planted tests (frozen, all computed and reported)
- C1 err-shuffle floor: 20 seeded permutations of e among
  H-valid pixels per detector (rng 20261214 + detector index),
  V_err recomputed each time. Stated expectation: mean(e^2) is
  permutation-invariant, so C1 is a degenerate mechanics check
  (distribution collapses to V_err); it is reported to show the
  floor does not depend on err-map alignment, NOT as a detection
  null. The operative stated null for any excess is the +-10%
  err-model bracket above.
- C2 pixel-permutation: 5 seeded permutations of H values among
  H-valid pixels (per detector); RMS recomputed. Stated
  expectation: identical RMS by construction (a permutation cannot
  change an RMS, muse_1043flatpix form); reported to prove no
  shuffle in this single-frame design can manufacture or remove
  scatter. Operative spatial nulls are C3 rolls (correlation) and
  the bright variant.
- C3 roll correlations (descriptive): Pearson(H, roll(H)) for
  circular shifts (+13,+29), (-41,+17), (+101,-53) px (validity
  rolled identically); median/max|r_roll| recorded. Expectation
  ~0; a large value would flag large-scale leakage into H8, not gain.
- C4 bright variant (above): A_ex_b vs A_ex and r_brightcorr
  reported descriptively (mask-leakage indicator only; no gate,
  because no verdict can pass in Branch B).
- C5 rotation / cross-detector descriptives (above).
- Planted recovery (frozen): pattern P per pixel ~ N(0,1), clipped
  at +/-5 sigma, centred, scaled to RMS exactly 0.01 over all
  4088x4088 pixels (rng seed 20261214). Target detector
  (F146,wfi07) if measurable-single-frame, else first such detector
  in sorted order. Re-read its frame with data multiplied by
  (1+P) before masking/clipping/normalisation (identical path,
  same plane), D = f_planted - f_real over pixels usable in both.
  PASS iff corr(D, P) >= 0.9 AND RMS(D)/RMS(P) in [0.5, 2.0] over
  common-valid pixels (raw f; H8 corr/ratio also recorded).
  Secondary recorded diagnostic (no gate): variance recovery
  (Var(H_planted) - Var(H_real)) / ((63/64)*Var(P over H-valid)),
  winsorised variances as in the main table. Null plant P=0 is
  identically zero by construction and reported as such (operative
  checks are C1-C5 and the err bracket). Planted failure is an
  estimator failure and voids even the descriptive amplitudes.
- Pixel verification (threshold frozen HERE, before results): for
  every measurable-single-frame detector, a fresh re-read pass with
  an independent estimator: own plane from 256-px block medians of
  G = data*SB (16x16 blocks, block kept iff >=1000 usable px and
  >=50% of block; OLS plane over kept blocks), f2 from that plane
  with the same primary mask and three-pass 4-sigma clip, high-pass
  at 64 px (H64 operator, blocks 64x64, valid iff >=2048 of 4096).
  PASS-descriptive iff corr(H64 stride-4, frozen H stride-4) >= 0.5
  over common-valid pixels. Detectors failing are flagged FAIL and
  excluded from headline medians (mirror of muse_1026skyflat);
  PASS-descriptive verifies only that the snapshot scatter map is
  not an H8/plane artefact of the frozen estimator. No gain or
  reproducibility claim follows from PASS-descriptive.
- Latent/persistence: NOT RUN (NOT CHECKED/NOT APPLICABLE inside
  program 1026 — single exposure, no predecessor in-program;
  other-program latents a stated limit above). Known-object/archive
  checks: not applicable (no objects claimed).

## Decision rules (frozen thresholds)
MEASURABLE-SINGLEFRAME iff the frame is usable (above),
N_Hvalid >= 1,000,000 and primary usable fraction >= 0.10. This is
explicitly NOT a reproducibility-measurable verdict.
REPRODUCIBLE-PERPIXEL-FLAT: 0 of 18 BY CONSTRUCTION in Branch B
(n_exp = 1; split-half covariance undefined). Every detector verdict
is UNMEASURABLE-FOR-REPRODUCIBILITY regardless of its descriptive
amplitudes, excess bracket, tile breadth, bright consistency or
rolls. Everything else is a measured descriptive amplitude/limit:
A_pix (headline scatter), A_err floor, A_ex bracket
[A_ex_lo, A_ex, A_ex_hi], UL_model = A_ex_hi, UL_total = A_pix.
Sensitivity statement (frozen template): "the reproducibility test
requires >=2 exposures; program 1026 has exactly 1 exposure
(101.19905 s, F146, 2026-10-23), so the smallest reproducible
per-pixel gain amplitude this program can test is unbounded (no
test). Within the single frame, the model-free per-pixel gain bound
is the total winsorised H8 scatter A_pix per detector (expected
~0.1, dominated by photon/read noise); under the stated assumption
that the pipeline err sigma is accurate to +-10%, the excess bracket
is [A_ex_lo, A_ex_hi] per detector, and a 10% err-sigma error alone
would fake an excess of ~0.44*A_err — the bracket is a sensitivity
statement, not a gain measurement. The planted 0.01-RMS pattern
recovery corr/ratio is quoted as the estimator sensitivity check."

## Machine discipline (frozen)
kurn only, NO Mac compute (scripts authored in the synced tree and
scp'd; every execution — including pilot, figures and validator —
runs on kurn; only reading/viewing of copied-back figures and
tables on the Mac). 1 computing worker. Gates: wait while 1-min
load >= 40, NEVER start at load >= 48 (launcher refuses >= 40).
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR = 1 in shell AND at
top of every script before numpy import. No process above ~100%
CPU per core; no process above ~20 GB. Range reads only; no
frame/catalogue retained on disk. Retained footprint in
work/muse_1026flatpix/ <= 2 GB (summaries, stride-4 intermediates,
crops only). Own folders only: code/muse_1026flatpix/,
work/muse_1026flatpix/, skydex/muse_1026flatpix/. No git/PR.

## Deliverables (frozen)
Scripts in code/muse_1026flatpix/ (00_audit, 00_pilot, flatlib,
01_measure, 02_analyze, 03_planted, 04_pixelcheck, 05_figs,
06_make_entry, l3io copy, run_all.sh, run_gated.sh); outputs in
work/muse_1026flatpix/; PNG figures <=150 KB each, VIEWED by this
agent via copies read on the Mac before finishing (viewing is not
compute); HANDOFF.md in work/muse_1026flatpix/ updated per stage.
Draft Skydex entry in skydex/muse_1026flatpix/<slug>/ with claim:,
reproduce: naming EVERY staged file, images.figure (viewer figure);
staging <=95 files, <4 MB total, <=500 KB per file, <=150 KB per
image, enforced by the stage script with an if-grep-then-exit
leftover-path test (never `! grep` under set -e), proved with a
planted bad file in a scratch dry run; offline validator
(scripts/check_finding.py --offline) in a scratch copy on kurn,
exit 0; tables concatenated with ### headers. Credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao
and Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by
"@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
Muse Ember 1.1 (AI agent) on the public products". Progress
line(s) appended to progress-muse.md on kurn at major stages (own
lines only). Claim wording discipline: the word null never appears
in a title; the entry is a measurement/limits draft.

## Amendment log
None at freeze. Later amendments will be dated here with reason and
a statement of what had been seen, before any gate value changes.
