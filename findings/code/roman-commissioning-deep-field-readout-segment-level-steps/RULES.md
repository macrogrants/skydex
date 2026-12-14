# muse_deepgain — per-amplifier readout-segment level-step census, deep fields 1049/1062/1084 — FROZEN RULES

Frozen 2026-12-14T14:17Z (kurn clock), BEFORE any segment-step, profile, or
level-offset statistic was computed for this search.

## What had been done at freeze time (honest inventory)
Read: AGENTS_COMMON.md (all gates through the 2026-12-12 04:45 UTC note),
PLAN_BACKGROUND.md, progress-muse.md tail (through the 2026-12-14T14:05Z
sweep-16 line that launched this agent), muse_skyflat RULES.md + HANDOFF.md
(PR1428, in full), muse_readnoise RULES.md (in full), muse_starflat RULES.md
(in full), muse_skyslope/bulgecrosstalk/eclipticcrosstalk/commissioningcrosstalk
RULES sections on geometry, work/muse_readnoise/audit.log, code/skydex/
build_index.py + match.py. Skydex index REBUILT (commit 8bcc2c09,
2026-12-14T13:53:52Z, 1000 findings) and queried per program (1049/1062/1084).
Data access before freeze: file listings and CSV headers/row counts of
work/muse_skyflat (frames_reuse.csv, frames_new.csv, sample.csv,
manifest_report.txt); npz array KEYS/SHAPES/DTYPES of two grid files, during
which 8 sample block VALUES of one grid were printed (schema verification;
no profile, step, level, plane or any analysis statistic was computed or
viewed). Load 15.98, disk 44% at freeze. No pixel data was read from the
network before freeze.

## Novelty gate (checked first, 2026-12-14) — PASS, duplicate stop NOT triggered
The distinct observable claimed here: per-amplifier-segment STEP
DISCONTINUITIES / relative segment level offsets across readout-channel
boundaries, per detector/filter, from masked-sky post-plane residuals —
NOT whole-detector patterns, not noise covariance, not multiplicative
star sensitivity. Neighbours, each checked on disk:
- muse_skyflat (PR1428, roman-commissioning-deep-field-large-scale-sky-flat-
  residuals; RULES + HANDOFF read in full): post-plane 2D residual PATTERN
  per detector at 8x8 arcmin bins (511-px) and 32x32 block RMS; gates on
  map amplitude/reproducibility; explicitly not a boundary/segment
  decomposition. Its 3 reproducible groups (1049 F062 wfi18 A8 9.49e-3;
  1062 F106 wfi12 7.33e-3; 1062 F184 wfi12 5.92e-3, all DETECTOR-SPECIFIC)
  are QUOTED here for comparison, never re-measured.
- muse_skyslope (PR1054): plane (bx,by) only. muse_skybg (PR921): scalar
  level + plane gradient magnitude. Neither measures channel-scale steps.
- muse_diffusebg (local draft): fluctuation POWER vs scale, plane-detrended
  per scale; scatter, no boundary localisation, no per-channel levels.
- muse_readnoise (PR1084) + the whole readnoise family (1007/1026/1043/1061/
  bulge/ecliptic/kep/lmc/m13): pixel NOISE sigma / lag correlations per 8
  row+column BANDS of 496 px ("spatial bands only, never as amplifiers";
  their RULES record "no per-amplifier mapping ... per-amplifier claims are
  NOT supported on-disk" — about the L2 HEADER, superseded for this search
  by the sourced geometry below). No level offsets, no channel boundaries.
- muse_starflat (PR1076): multiplicative point-source sensitivity maps
  from star photometry at 8x8/4x4 bins. Not masked-sky levels, no segments.
- crosstalk family (bulge/ecliptic/m13/1007/1043/1061/kep/lmc/
  commissioning; all RULES checked): same-exposure ELECTRICAL ghost
  positions between readout channels/detectors — point-source ghost
  coefficients, never background level steps. muse_commissioningcrosstalk
  covers these same deep fields for inter-detector crosstalk only.
- muse_zpconsist (PR864, whole-detector zeropoint medians), muse_zpdrift
  (PR1046, time drift), muse_photrepeat (PR1017): catalogue photometry;
  within-detector segment terms untested there.
- muse_bulgeskyflat/m13skyflat/lmcskyflat/eclipticskyflat/kepskyflat/
  1026skyflat/1043skyflat: other fields, arcmin-pattern observable.
- Skydex index (rebuilt, 1000 findings) queried per program 1049/1062/1084
  (all entries listed; none measures segment steps); findings corpus grepped
  for amplifier/per-channel/readout-channel/segment-boundary/channel-step/
  pedestal: only the compendium's readnoise "no amplifier mapping" quote and
  unrelated hits. PR1428 is published but not yet merged into the local
  main; its content was checked from the agent's own on-disk RULES/HANDOFF.
- Whole-tree grep (code/, work/, skydex/, *.py/*.md/*.txt/*.sh/*.csv) for
  amplifier/segment-boundary/per-segment/segment-step/channel-boundary:
  only the readnoise "no amplifier" statements, crosstalk channel-geometry
  code, and unrelated files (amplitude variables). No prior agent measures
  per-amplifier segment level steps in any field.
- muse_deepgain / muse_bulgegain folders were absent (this agent and the
  disjoint bulge sibling launched together by the coordinator; 1054 is the
  sibling's field, not mine).
If the coordinator judges this duplicative of any entry above, the STOP rule
applies; this file records why that is not expected.

## Sourced segment geometry (recorded BEFORE any statistic; no invention)
Source 1 (pipeline source code on disk):
work/transients2/inj/romancal_1.2.0_src/romancal/refpix/_data.py —
Const.REF = 4 ("number of columns used by the detector reference pixels"),
CHAN_WIDTH = 128 ("the number of columns in a channel (detector
amplifier)"), N_DETECT_CHAN = 32, N_COLUMNS = 4096; "left =
detector[:Const.REF]"; data.reshape((frames, rows, channels, CHAN_WIDTH))
— channel c occupies RAW columns [128c, 128c+127]; ChannelView doc: odd
index channels' column order is reversed (alternating read directions).
Source 2 (on-disk data-product audit, work/muse_readnoise/audit.log):
border_ref_pix_left [nread, 4096, 4] (4 reference columns at the left edge
of the raw grid — the +4 offset), amp33 [nread, 4096, 128] (the reference
amplifier's own 128-column register), cal science arrays 4088x4088.
Source 3 (project precedent, used frozen by 9 crosstalk agents):
code/transients2/d1062_shape.py header ("read through 32 outputs of 128
columns (raw column = science column + 4), neighbouring outputs read in
opposite directions") and the crosstalk RULES that froze the same.
FROZEN segment definition used throughout: channel (segment) c = science
columns x in [128c-4, 128c+123] (c = 0..31; c=0 starts at x=0, c=31 ends
at x=4087); the 31 INTERNAL boundaries lie between science columns
128c+123 and 128c+124, i.e. at x_b(c) = 128c+124, c = 0..30. Segments are
strips of constant x (column direction); there are NO segment boundaries
along y. A 180-degree rotation maps channel c onto channel 31-c exactly
(orientation diagnostic below).

## Relation to the reused 128-px block grids (mechanics, frozen)
work/muse_skyflat grids: block column j spans science x [128j, 128j+127]
(last block 120 px); it contains 124 px of channel j and 4 px of channel
j+1 (96.875% single-channel purity; boundary x_b(j) lies INSIDE block j,
4 px from its right edge). A per-channel level pattern L(c) therefore
appears in block-column profiles as ~0.969 L(j) + 0.031 L(j+1): adjacent
block-column differences estimate channel steps diluted to ~94-97% (exact
calibration delivered by the planted tests). This mixing is why sub-block
shifted-grid controls are impossible on the grids; they are done at pixel
level (Stage B).

## Question (frozen)
After masking sources in the L2 deep-field exposures and removing each
detector-exposure's level and plane (the skybg + skyslope terms), are there
reproducible per-amplifier-segment LEVEL STEPS across the 31 internal
readout-channel boundaries of each WFI detector — steps that repeat across
independent dates (visits) in the detector frame, per detector and filter —
in programs 1049, 1062, 1084? Roll angles differ across dates by degrees
to tens of degrees (skyflat HANDOFF: 1049 105.0/108.5/112.7 deg; 1062
~115-130; 1084 F158 265->177.5), so a detector-frame reproducible segment
pattern cannot be sky-fixed structure. Any step found is reported as an
instrument/product measurement ("candidate readout-segment level offset"),
with amplitude and controls; NO cause (bias drift, reference-pixel
correction residual, flat error) is attributed beyond what a named control
shows. No astrophysical claim; the UNKNOWN-OBJECTS table is empty by
design. Headline: the per-(program,filter,detector) verdict table with
per-boundary steps and uncertainties, or quantified upper limits.

## Sample (frozen; 100% reuse, read-only)
The complete muse_skyflat frozen sample, reused READ-ONLY from
work/muse_skyflat (grids/, reuse_grids/, frames_reuse.csv, frames_new.csv):
34 exposures (1049: 6, 1062: 12, 1084: 16; up to 4 dates per program/filter,
second quality-OK exposure per date, all 18 detectors, imaging filters only)
= 612 detector-exposures, all status OK / non-BADQ (skyflat HANDOFF);
234 (prog, filt, det) groups (13 program-filter combos x 18 detectors).
No new L2 read is done at Stage A. No file under work/muse_skyflat is
written or modified. Frames inherit skyflat's BADQ exclusions (none in this
sample); deviations are reported, not patched.

## Stage A estimator (frozen; grid census)
Per frame, exactly reproducing muse_skyflat 03_analyze.py conventions:
- f grid: plane OLS on kept (finite) G blocks, u = (128j+64-2043.5)/2043.5
  by column j, v likewise by row i; f = (G - (a + bx u + by v)) / a.
- Column profile P(j) = mean of finite f[:, j]; column valid iff >= 16
  valid blocks. Row profile R(i) likewise (control axis).
- Frame used for the column axis iff >= 20 of 32 columns valid; likewise
  rows. Date profile = mean of that date's frame profiles (one frame per
  date by sample design; implemented generally).
Per group (prog, filt, det):
- Used dates: dates with a usable frame (column axis).
- Cross-date-valid columns: valid on ALL used dates.
- Smooth model: OLS cubic in t = (j-15.5)/15.5 (basis 1, t, t^2, t^3) fit
  to the date profile over cross-date-valid columns.
- Segment offsets per date: L_d(j) = P_d(j) - cubic_d(j).
- Date-mean segment offsets Lbar(j) = mean over dates.
- PRIMARY observable: per-boundary steps SL(c) = Lbar(c+1) - Lbar(c),
  c = 0..30, valid where both columns cross-date-valid.
- stepRMS_seg = RMS of SL over valid boundaries.
- Per-boundary SE: SE(c) = std over dates of (L_d(c+1)-L_d(c)) / sqrt
  (n_dates), ddof=1 (n_dates >= 2 required).
- Secondary raw steps Sbar(c) = Pbar(c+1)-Pbar(c) (no cubic), stepRMS_raw.
- Row-axis control: identical pipeline on rows -> rowStepRMS_seg, rowSL.
- Bright variant on Gb (mask-dilation control): stepRMS_seg_bright,
  r_split_bright.
- Visit split: dates sorted; early half = first ceil(n/2) dates, late =
  rest; per-half L vectors (own cubic); r_split = Pearson(SL_early,
  SL_late) over commonly valid boundaries (>= 8 required).
- r_xdet: median Pearson(SL_this, SL_other det) over other detectors of
  the same (prog, filt) with >= 8 common boundaries.
- r_xfilt: median over other filters of the same (prog, det).
- C1 block-shuffle null: 20 realisations; per realisation each frame's
  kept G values are permuted among kept positions (seed 20261213 +
  1000*realisation + global frame index), plane REFIT on the shuffled
  grid, f recomputed, IDENTICAL group pipeline -> stepRMS_seg_sh,
  r_split_sh, rowStepRMS_seg_sh, per-boundary sigma_sh(c) (std over
  realisations). Reported: median/p95 vs real.

## Stage A decision rules (frozen thresholds)
Group MEASURABLE iff n_dates >= 2 AND >= 24 of 31 boundaries
cross-date-valid. A measurable group is STEP-PATTERN iff ALL:
  1. stepRMS_seg > 2 x median(stepRMS_seg_sh)   [above shuffle floor]
  2. r_split >= 0.5 AND r_split > p95(r_split_sh)  [visit reproducibility]
  3. stepRMS_seg >= 1.5 x rowStepRMS_seg   [column-axis dominance:
     segments are column strips; row-axis steps are the no-boundary
     control]
  4. stepRMS_seg_bright >= 0.5 x stepRMS_seg AND r_split_bright >= 0.5
     [not source-wing leakage]
Classification of STEP-PATTERN groups: DETECTOR-SPECIFIC if
r_split - r_xdet >= 0.2; FIELD-COMMON if r_xdet >= r_split - 0.05; else
ORIGIN-UNRESOLVED. FILTER-COMMON flag if r_xfilt >= 0.5. Everything not
STEP-PATTERN is reported as measured amplitude / limit with its shuffle
floor, r_split and SEs (quantified null per group). Leave-one-detector-out
(C6): the program-level count of STEP-PATTERN groups is recomputed dropping
each detector; range reported. Boundary-level significance for every
measurable group: z(c) = SL(c)/SE(c), with sigma_sh(c) alongside.

## Stage A planted tests (frozen; through the IDENTICAL pipeline)
Target group: first MEASURABLE group in sorted (prog, filt, det) order
(expected 1049 F062 wfi01). Plants are added to the f grids of ALL its
dates (post-plane, pre-profile):
- Plant A (alternating): delta(j) = 2e-3 x (-1)^j on all columns.
  Expected steps +-4e-3 alternating. PASS iff corr(recovered SL -
  baseline SL, expected SL) >= 0.9 AND RMS ratio in [0.5, 2.0].
- Plant B (single pedestal): delta(16) = 4e-3, else 0. Expected steps
  +4e-3 at boundary 15, -4e-3 at 16. Same PASS rule.
- Null plant: delta = 0 on (1049, F062, wfi07) if measurable, else the
  next group after the target in sorted order: differential RMS must be
  ~0 by construction (reported).
Planted failure voids any STEP-PATTERN claim.

## Stage B pixel-level verification + fake boundaries (frozen)
Selection (frozen BEFORE Stage A runs): all STEP-PATTERN groups, capped at
the first 6 in sorted (prog, filt, det) order (excess reported). If NONE:
the fallback set = the three PR1428-quoted skyflat reproducible groups
(1049 F062 wfi18, 1062 F106 wfi12, 1062 F184 wfi12), labelled in outputs as
targeted fallback (hypothesis-driven, NOT a census). Plus one planted-proof
frame: the first frame (sorted by date) of the first Stage-B group.
Per selected group, per used date's exposure, detector frame only:
- HTTP range read of L2 data/dq/dq2 (l3io.py copy; nothing retained on
  disk), L4 catalogue fetched in memory from
  roman/public/<prog>/L4/<exp>_<det>_<filt>_cat.parquet.
- IDENTICAL frozen mask (copied from muse_skyflat 02_measure): finite,
  dq==0 & dq2==0, catalogue magnitude discs (m<17:20, <18:12, <19:8,
  <20:5, <21:3, <22:2, <24:1.2, else 0.8 arcsec) UNION bbox+2px, then two
  symmetric 5-sigma robust clipping passes.
- Exact per-channel medians M(c) (G-units, data x 1e15/206264.806^2, same
  convention as the grids) over science x in [max(0,128c-4),
  min(4087,128c+123)], all rows; channel valid iff >= 20,000 usable px.
- Plane on channel medians: fit a + bx*u_c, u_c = (128c+59.5-2043.5)/
  2043.5 over valid channels (no by term: all channels share v=0);
  f_pix(c) = (M(c) - (a + bx u_c)) / a; cubic removal in t=(c-15.5)/15.5
  (OLS over valid channels) -> L_pix(c); steps SL_pix(c) = L_pix(c+1) -
  L_pix(c); stepRMS_pix; date-mean over the group's dates.
- Fine 4-px column-bin profile of the SAME masked pixels (bin median,
  valid iff >= 500 px; plane a+bx*u on bin centres 4b+2; fractional
  fp(b)): boundary step g(c) = mean(fp[32c+31 : 32c+39]) -
  mean(fp[32c+23 : 32c+31]) (+-32 px across the true boundary); shifted
  (fake) step gshift(c) = same with both windows moved +64 px (fully
  inside channel c+1). Date-mean vectors; stepRMS_g, stepRMS_gshift.
- Shifted segment grids (fake boundaries) from the fine profile (median
  of bin medians — approximation, controls only): segment c' = bins of
  science [128c'-4+D, 128c'+123+D] for D in {32, 64}; same plane+cubic+
  steps -> stepRMS_fake32, stepRMS_fake64.
- Rotated grids: rot90 = segment strips along y (fine 4-px ROW-bin
  profile, same pipeline) -> stepRMS_rot90 (no real boundaries on that
  axis); rot180 = channel pattern reversed (c -> 31-c): stepRMS unchanged
  by construction, so the reported rot180 diagnostic is r_rot180 =
  Pearson(SL_pix(c), SL_pix(30-c)) (symmetry / orientation check: if the
  real array orientation contradicted the sourced geometry, rot180 would
  systematically beat the true alignment; no channel-pinned claim is made
  if that happens).
Stage B gates — a Stage-B group is PIXEL-CONFIRMED-CHANNEL-PINNED iff ALL:
  1. corr(SL_pix date-mean, SL_grid date-mean) >= 0.5 over common
     boundaries [PIXEL-REPRODUCED]
  2. stepRMS_g >= 1.5 x stepRMS_gshift [steps are SHARP at true
     boundaries, not smooth texture]
  3. stepRMS_pix > 1.5 x stepRMS_rot90 [column dominance, pixel level]
  4. stepRMS_pix > 1.10 x max(stepRMS_fake32, stepRMS_fake64)
     [true alignment explains more step power than any shifted alignment;
     planted calibration below predicts ~1.26-2x for channel-pinned
     patterns and <1 for fake-pinned ones]
Stage B planted tests (planted-proof frame; amplitudes in G-units =
fraction x a with a = the frame's grid plane intercept from the skyflat
frames CSV):
- P1 (true boundaries): alternating +-{2e-3 x a} per true channel.
  True-geometry pixel pipeline: corr >= 0.9 vs expected steps AND
  stepRMS ratio in [0.5, 2.0].
- P2 (fake boundaries): the same alternating pattern pinned to the D=64
  shifted grid. The TRUE-geometry pipeline must report stepRMS <= 0.25 x
  the P1 planted stepRMS [specificity; expected ~0 because each true
  channel then contains half of a + and half of a - fake segment].
- P3 (isolated step): channels c >= 16 get +{4e-3 x a}. True geometry:
  SL_pix(15) in [0.5, 2.0] x planted AND the max-|SL| boundary is 15;
  D=64 grid: SL_fake64(15) in [0.2, 0.75] x planted (predicted 0.5:
  misaligned steps are split and diluted, not re-localised).
Planted failure voids any PIXEL-CONFIRMED claim.

## Headline (frozen form)
If any group is PIXEL-CONFIRMED-CHANNEL-PINNED: the per-group table with
per-boundary steps SL(c) +- SE(c) (and sigma_sh), stepRMS, max step with
boundary index, classification, all control values, and the PR1428
detector-level A8 values QUOTED (not re-measured) for comparison on the
same detectors. If none: quantified upper limits — per (prog, filt) the
median stepRMS_seg with its median shuffle floor, and the per-boundary
median SE — as the sensitivity statement, plus the Stage-B fallback
measurements labelled as targeted. A quantified null is an acceptable
outcome.

## Controls summary (all mandatory, all computed)
C1 shuffle (noise floor, per group); fake boundaries: shifted grids
D=32/64 + gshift windows (Stage B) and rot90 row-segment grid (both
stages); rot180 orientation/symmetry diagnostic; detector-split (census is
per detector; r_xdet coherence; leave-one-detector-out); filter-split
(r_xfilt + per-filter tables); visit-split (r_split + per-date step
vectors for finalists); bright-mask dilation (Gb variant); planted
recovery at grid and pixel level incl. fake-boundary specificity.

## Claim discipline (frozen)
Measured vs inferred separate; "candidate readout-segment level offset"
language; no hardware cause attributed; PR1428 values quoted only; the
1049 level bimodality (muse_skybg) is handled by the fractional
normalisation (noted, not re-measured); latents/persistence: multi-date
aggregate, bounded by block medians (>=1000 px), two 5-sigma clips and the
bright-dilation variant; direct preceding-exposure latent pairing NOT RUN
(no single-date feature is claimed; stated in the entry). Satellite trails
not explicitly masked (stated limitation; trail structure is row-like and
must survive the visit-split gate to matter). No L3 coadd pixels measured.
This agent is text-only: figures are generated and verified by size and
numeric tables only, NEVER viewed; stated plainly in HANDOFF and entry;
the coordinator views figures via scp.

## Machine discipline (frozen)
1 computing worker. Start a compute step only while 1-min load
(cut -d' ' -f1 /proc/loadavg) < 27; start nothing at >= 32; if a step
cannot start, it exits 99 and is relaunched later (no sleep loops). If
load stays >= 40 the current batch finishes and nothing new starts.
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR_NUM_THREADS=1 in the
shell AND at the top of every script before numpy import; after launch
verify no own process exceeds ~100% CPU. Downloads count as workers.
No frame or catalogue retained on disk (in-memory only); retained
footprint in work/muse_deepgain/ <= 2 GB (expected ~5-20 MB).

## Deliverables (frozen)
Scripts in code/muse_deepgain/: 01_census.py, 02_planted_grid.py,
03_pixel.py, 04_summary.py, 05_make_entry.py, l3io.py (copy),
run_all.sh, run_gated.sh, RULES.md (this file). Outputs in
work/muse_deepgain/: census.csv, step_store.npz, controls_summary.txt,
census_report.txt, planted_grid.csv/report, pixel_stage.csv/report,
planted_pixel.csv/report, headline tables, figures (<=150 KB each),
HANDOFF.md updated per stage. Draft entry in
skydex/muse_deepgain/roman-commissioning-deep-field-readout-segment-level-steps/
with claim:, reproduce: naming EVERY staged file, images.figure (viewer
figure), specific identifiers ((prog, filt, det[, boundary]) groups, not
generic program strings), batch_count omitted. Stage script
stage_muse_deepgain.sh: <=95 files, <4 MB total, <=500 KB/file,
<=150 KB/image, if-grep-then-exit leftover-path test (never `! grep`
under set -e), proved by a planted bad file in a scratch dry run under my
own folders (never /tmp clones); offline validator
(skydex_repo/scripts/check_finding.py --offline) exit 0 in the scratch
copy. Credit exactly: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by
"@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products". Progress lines
appended to progress-muse.md at each major stage. No git/PR/publishing by
this agent.

## Amendment P1 (2026-12-14, mechanics only, written BEFORE the census ran)
Adds 00_pilot.py: before the Stage-A census, the shared f-grid path is
verified by reproducing muse_skyflat's PUBLISHED frozen A8 / r_split for
their finalist 1049 F062 wfi18 (9.49e-3 / 0.88) from the same stored grids
with their exact aggregation code; PASS iff |dA8| < 5e-5 and
|dr_split| < 0.01; the census does not start before PASS. No threshold,
sample or estimator of this search changes; their values remain quoted,
not re-measured. (Script list in Deliverables becomes: 00_pilot.py,
01_census.py, 02_planted_grid.py, 03_pixel.py, 04_summary.py,
05_make_entry.py, deepgain_lib.py, l3io.py, run_all.sh, run_gated.sh.)

## Amendment B1 (2026-12-14, mechanics only, written BEFORE Stage B ran)
Stage-A outcome (recorded before this amendment): 0 of 215 measurable
groups pass all four frozen gates (gate1 12, gate2 24, gate3 48, gate4 2
singles; only 1084 F184 wfi15 passes 1+2+3 and it fails gate4 because its
bright variant is unmeasurable — reported as a near-miss, consistent with
the PR1428 treatment of unmeasurable bright variants). Stage B therefore
runs on the frozen fallback set. Mechanics refinement only: the shifted
(Delta = 32, 64) fake segment grids are COLUMN ranges, so their segment
values are computed as EXACT masked-pixel medians over the shifted x
ranges (same estimator class as the primary; stricter for gate 4 because
the fine-profile approximation would only have added noise to the fakes).
The originally frozen fine-profile (median-of-bin-medians) fake values are
still computed and reported as a secondary variant. rot90 row segments
likewise use exact masked-pixel medians. No threshold, gate, sample or
selection changes.

## Amendment B3 (2026-12-14, mechanics fix of the planted-test harness, dated at fix time)
First Stage-B run: the three pixel plants FAILED (P1 corr 0.887 ratio
1.467; P2 leakage 0.741; P3 argmax 14) — diagnosis: the plant checks
compared the PLANTED run's step vector ABSOLUTELY against the expected
pattern, without subtracting the unplanted baseline of the same frame
(the grid-stage plant subtracts; the pixel harness did not). The
planted-proof frame (1049 F062 wfi18 earliest date) carries real
per-boundary structure (stepRMS_pix 4.8e-3) larger than the planted
amplitudes (2e-3 / 4e-3), which contaminated the absolute correlation,
ratio and argmax. Fix (mechanics only; every frozen threshold unchanged):
all pixel plant recoveries are DIFFERENTIAL (planted minus unplanted,
same frame, same mask); expected differential behaviour: P1 exact
alternating +-2p/a; P2 ~0 (median of a symmetric 50/50 mixture is
unchanged when the modes move by +p/-p); P3 differential SL(15) ~
q/a, argmax 15, fake64 differential ~0.5 q/a, fake32 ~1.0 q/a
(reported). The Stage-B group gates on real data are unaffected (they
do not involve plants); their first-run values are recorded in the
HANDOFF. The planted failure of run 1 voided any claim until this fix;
run 2 repeats the plants through the corrected harness.

## Amendment B2 (2026-12-14, mechanics correction, written BEFORE Stage B ran; no Stage-B result had been computed or viewed)
Segment values are MEDIANs, and a median is unchanged until >50 percent of
its support moves across a boundary. Therefore a segment grid shifted by
Delta = 32 px (25 percent contamination) is INDISTINGUISHABLE from the
true grid for every piecewise-constant channel pattern: for an isolated
step at true boundary b the Delta=32 grid reports the SAME full step at
the same boundary index, and for an alternating pattern it reports the
same step vector. Only the Delta = 64 px (half-channel) shift genuinely
dilutes: isolated step -> two half-steps (stepRMS ratio true/fake64 =
sqrt(2) ~ 1.41); alternating -> ~0. Consequently frozen gate 4
("stepRMS_pix > 1.10 x max(stepRMS_fake32, stepRMS_fake64)") would reject
EVERY channel-pinned pattern (ratio 1.0 vs fake32) — it is corrected
BEFORE any Stage-B run to: gate 4 = stepRMS_pix > 1.10 x
stepRMS_fake64. stepRMS_fake32 stays computed and REPORTED as a
robustness diagnostic with its predicted degeneracy (predicted ~equal to
true for channel-pinned patterns; the P3 plant measures it). The planted
P3 fake check remains Delta=64-based as frozen (SL_fake64(15) in
[0.2, 0.75] x planted); the Delta=32 plant prediction (full step at the
same index) is added as a REPORTED (ungated) expectation. Sharpening
power against smooth ramps rests on gate 2 (g vs gshift), which is
unaffected. No other gate, threshold, sample or selection changes; no
Stage-B result existed when this amendment was written.
