# muse_kepgain — per-amplifier readout-segment level-step census, Kepler tile program 1087 (F146) — FROZEN RULES

Frozen 2026-12-14T15:20Z (UTC, kurn clock), BEFORE any segment-step, profile,
or level-offset statistic was computed for this search.

## What had been done at freeze time (honest inventory)
Read: AGENTS_COMMON.md (all gates through the 2026-12-12 04:45 UTC note),
PLAN_BACKGROUND.md, progress-muse.md tail (through the 2026-12-14T15:10Z
muse_deepgain COMPLETE line and the 2026-12-14 USER POLICY CHANGE batching
note); read in full: muse_skyflat RULES.md + HANDOFF.md (PR1428),
muse_readnoise RULES.md (PR1084), muse_starflat RULES.md (PR1076),
muse_kepreadnoise RULES.md (this field's noise census), muse_kepskyflat
RULES.md + HANDOFF.md + 03_analyze.py + 02_measure.py (this field's
published detector-level sky-flat, whose grids this search reuses),
muse_deepgain RULES.md + HANDOFF.md (sibling, deep fields, COMPLETE),
muse_bulgegain RULES.md + HANDOFF.md (sibling, bulge 1054, COMPLETE).
Skydex index REBUILT (commit 6811e07d310a36a405aadf2d179b64be067b9074,
2026-12-14T15:04:33Z, 1003 findings) and queried per program 1087.
Data access before freeze: file listings and CSV metadata only
(work/muse_kepskyflat sample.csv date/epoch counts, frames_new.csv column
values incl. per-frame nblocks 840-1022, nblocks_bright 477-1004, roll_ref,
plane_a, status 648/648 OK, badq all empty; date totals 216/108/324 rows =
12/6/18 exposures x 18 detectors); npz KEYS/SHAPES/DTYPES of one grid file,
during which the scalar nanmean of its G and Gb arrays was printed as a
format check (same class as the muse_bulgegain freeze-time peek; no
profile, step, boundary, plane or any analysis statistic was computed or
viewed). Load 6.31, disk 44% at freeze. No pixel data was read from the
network before freeze.

## Novelty gate (checked first, 2026-12-14) — PASS, duplicate stop NOT triggered
The distinct observable claimed here: per-amplifier-segment STEP
DISCONTINUITIES / relative segment level offsets across readout-channel
boundaries, per detector, from masked-sky post-plane residuals in program
1087 (Kepler tile, F146) — NOT whole-detector patterns, not noise
covariance, not multiplicative star sensitivity. Neighbours, each checked
on disk:
- muse_deepgain (COMPLETE local draft 2026-12-14T15:10Z): the SAME
  observable type in the DEEP fields 1049/1062/1084 — quantified null
  (0/215 measurable groups pass; floors 2.96-5.72e-3). Its field set is
  disjoint from 1087; per my brief it is COMPLETE and is NOT re-measured
  or extended here. Its RULES/HANDOFF are the method template this search
  adapts (with attribution).
- muse_bulgegain (COMPLETE local draft 2026-12-14T15:10Z): the SAME
  observable type in bulge program 1054 — quantified null (0/144). Also
  COMPLETE, disjoint field, not duplicated here.
- muse_kepskyflat (this field 1087 F146, published; PR number in git log):
  post-plane 2D residual PATTERN per detector at 8x8-arcmin bins and
  32x32 blocks — whole-detector maps with reproducibility/dilation/
  focal-plane gates; no channel/segment concept anywhere in its RULES or
  HANDOFF. It found 1 REPRODUCIBLE-PATTERN detector (wfi18: A8 30.98e-3
  vs shuffle 14.87e-3, r_split = r_epoch 0.833 vs p95 0.234, pixel corr
  0.989, DETECTOR-SPECIFIC) and 17 no-pattern detectors (median A8
  6.87e-3 vs shuffle 6.55e-3). Those values are the detector-level prior
  context QUOTED here, never re-measured.
- muse_kepreadnoise (this field): pixel noise sigma / lag correlations in
  8 row+column BANDS of 496 px; its RULES/entry record "no documented
  per-amplifier mapping to the cal grid ... row and column bands are
  spatial bands only, never amplifiers" and "no amplifier mapping is
  claimed". Noise covariance, not level offsets; distinct.
- muse_kepcrosstalk (this field): same-exposure ELECTRICAL ghost
  coefficients between readout channels/detectors from saturated
  aggressors. It uses the channel geometry (reused here as a source) but
  measures pair coupling, never additive segment level steps.
- Other Kepler-tile agents (keppersistence, kepcosmic, kephotpix,
  kepbf, kepnonlin, keplerpsfspatial, kepbrightflux, kepcolvar, kepvar*,
  kepxp4, kepnss4, keporphanx, kepflare, kep213excess, kepalert4x,
  kepgaia4new, kepgc, kepleragn, keppmroman, kepvarnative, kepebls):
  HANDOFF first lines + RULES greps — latent decay, cosmic rates, static
  defects, brighter-fatter, nonlinearity curvature, PSF morphology maps,
  catalogue photometry, variability, proper motion, excesses. None
  measures segment level steps.
- muse_skyflat (PR1428, deep fields): 2D arcmin patterns, not a boundary
  decomposition. muse_skyslope (PR1054): plane terms only. muse_skybg
  (PR921): scalar levels. muse_diffusebg: fluctuation power vs scale.
  muse_starflat (PR1076): multiplicative point-source sensitivity maps.
  None measures channel-scale steps in any field.
- Skydex index (rebuilt, 1003 findings, 2026-12-14T15:04Z): queried per
  program 1087 — 20 entries, all catalogue/transient/proper-motion/coverage
  topics; grep of all findings for amplifier / per-amp / segment-step /
  segment-offset / channel-step / gain-step / amp-boundary / amp33: ZERO
  finding files.
- Whole-tree sweeps (2026-12-14, pre-freeze): (a) targeted grep of all
  code/muse_* + work/muse_* *.md/*.py/*.sh for segment-step / per-amplifier
  / channel-step / step-discontinuity terms: hits ONLY in muse_deepgain +
  muse_bulgegain (the COMPLETE siblings above), the readnoise family's
  "no amplifier mapping / bands never amplifiers" statements, and
  unrelated light-curve segment-offset models (bulgeceph, bulgerrl) and
  scan-strip pointing-segment text (eclipticpersistence, 1007ebls scratch
  copies); (b) full recursive grep including work trees: same file set.
  No prior agent measures per-amplifier segment level steps in 1087 or
  claims any per-amplifier level offset in any field.
If the coordinator judges this duplicative of any entry above, the STOP
rule applies; this file records why that is not expected.

## Sourced segment geometry (recorded BEFORE any statistic; no invention)
Identical to the geometry frozen in muse_deepgain RULES (my brief directs
this), all sources on disk and re-verified by this agent before freeze:
- Source 1 (pipeline source code): work/transients2/inj/romancal_1.2.0_src/
  romancal/refpix/_data.py — Const.REF = 4 ("number of columns used by the
  detector reference pixels"), CHAN_WIDTH = 128 ("the number of columns in
  a channel (detector amplifier)"), N_DETECT_CHAN = 32, N_COLUMNS = 4096;
  "left = detector[:Const.REF]"; data.reshape((frames, rows, channels,
  CHAN_WIDTH)) — channel c occupies RAW columns [128c, 128c+127].
- Source 2 (on-disk data-product audit, work/muse_readnoise/audit.log;
  same schema confirmed for 1087 by muse_kepreadnoise 00_audit):
  border_ref_pix_left [nread, 4096, 4] (4 reference columns at the left
  edge of the raw grid — the +4 offset), amp33 [nread, 4096, 128] (the
  reference amplifier's own 128-column register), cal science arrays
  4088x4088.
- Source 3 (project precedent, THIS field): code/muse_kepcrosstalk/
  16_make_entry.py frozen geometry record — "the 4088x4088 science image
  is read through 32 outputs of 128 columns, raw column = science column
  + 4, output c = (x+4)//128, offset o = (x+4)%128, neighbouring outputs
  expected to read in opposite directions"; plus
  code/transients2/d1062_shape.py ("read through 32 outputs of 128
  columns (raw column = science column + 4)") used frozen by 9 crosstalk
  agents and both gain siblings.
FROZEN segment definition used throughout: channel (segment) c = science
columns x in [128c-4, 128c+123] (c = 0..31; c=0 starts at x=0, c=31 ends
at x=4087); the 31 INTERNAL boundaries lie between science columns
128c+123 and 128c+124, i.e. at x_b(c) = 128c+124, c = 0..30. Segments are
strips of constant x (column direction); there are NO segment boundaries
along y. A 180-degree rotation maps channel c onto channel 31-c exactly
(orientation diagnostic below).

## Relation to the reused 128-px block grids (mechanics, frozen)
work/muse_kepskyflat grids: block column j spans science x [128j, 128j+127]
(last block 120 px); it contains 124 px of channel j and 4 px of channel
j+1 (96.875% single-channel purity; boundary x_b(j) lies INSIDE block j,
4 px from its right edge; block 31 lies fully inside channel 31). A
per-channel level pattern L(c) therefore appears in block-column profiles
as ~0.969 L(j) + 0.031 L(j+1): adjacent block-column differences estimate
channel steps diluted to ~94-97% (exact calibration delivered by the
planted tests). This mixing is why sub-block shifted-grid controls are
impossible on the grids; they are done at pixel level (Stage B).
GRID SUPPORT (inventory check, pre-freeze): every one of the 648 frames
kept >= 840 of 1024 blocks (median 997) and >= 477 bright-variant blocks
(median 916), so 32-column profiles are supported; the grids CAN support
segment steps — the STOP condition does not apply.

## Question (frozen)
After masking sources in the L2 Kepler-tile exposures and removing each
detector-exposure's level and plane (the skybg + skyslope terms, inherited
via the fractional post-plane residual f), are there reproducible
per-amplifier-segment LEVEL STEPS across the 31 internal readout-channel
boundaries of each WFI detector — steps that repeat across independent
dates/epochs in the detector frame — in program 1087, F146? 1087 is a
scan mosaic: every exposure points at a different sky position (target ra
279.8-301.4, dec 36.7-52.3), and the two epochs (2026-10-09/10 A,
2026-11-03 B) revisit the tile, so a detector-frame reproducible segment
pattern cannot be sky-fixed structure. Roll is near-constant (~248.4-248.6
deg across the sample), so roll discrimination is weak and is NOT relied
on; detector-vs-sky attribution rests on the multi-degree pointing
changes (as muse_kepskyflat recorded). Any step found is reported as an
instrument/product measurement ("candidate readout-segment level
offset"), with amplitude and controls; NO cause (bias drift,
reference-pixel correction residual, flat error) is attributed beyond
what a named control shows. No astrophysical claim; the UNKNOWN-OBJECTS
table is empty by design. Headline: the per-detector verdict table with
per-boundary steps and uncertainties, or quantified upper limits.

## Sample (frozen; 100% Stage-A reuse, read-only)
The complete muse_kepskyflat frozen sample, reused READ-ONLY from
work/muse_kepskyflat (grids/ 648 npz: G, Gb, C, Cb 32x32; frames_new.csv;
sample.csv): 36 exposures of the 988-exposure population (18 per epoch,
centre-of-stratum by start order — their frozen selection; exptime
28.46223 s; dates 2026-10-09 (12), 2026-10-10 (6), 2026-11-03 (18);
epochs A/A/B), all 18 detectors (wfi01..wfi18) = 648 detector-exposures,
all status OK / non-BADQ (their HANDOFF; re-verified from the CSV). Groups
= 18 (1087, F146, detector). No new L2 read at Stage A. No file under
work/muse_kepskyflat is written or modified. Frames inherit kepskyflat's
BADQ exclusions (none in this sample); deviations are reported, not
patched. The entry states plainly that 36 of 988 population exposures are
analysed (the sampling frame is the population; sensitivity is for this
sample).

## Stage A estimator (frozen; grid census — adapted from muse_deepgain,
## whose Stage-A estimator is followed verbatim except where stated)
Per frame, exactly reproducing muse_kepskyflat 03_analyze.py conventions
(verified identical to muse_skyflat's):
- f grid: plane OLS on kept (finite) G blocks, u = (128j+64-2043.5)/2043.5
  by column j, v likewise by row i; f = (G - (a + bx*u + by*v)) / a.
- Column profile P(j) = mean of finite f[:, j]; column valid iff >= 16
  of 32 valid blocks. Row profile R(i) likewise (control axis).
- Frame used for the column axis iff >= 20 of 32 columns valid; likewise
  rows. Date profile = mean of that date's usable frame profiles
  (12/6/18 frames per date here; the estimator is implemented generally).
Per group (1087, F146, det):
- Used dates: dates with a usable frame (column axis). Expected 3.
- Cross-date-valid columns: valid on ALL used dates.
- Smooth model: OLS cubic in t = (j-15.5)/15.5 (basis 1, t, t^2, t^3) fit
  to the date-mean profile over cross-date-valid columns.
- Segment offsets: L(j) = Pbar(j) - cubic(j); per-date L_d with each
  date's own cubic.
- PRIMARY observable: per-boundary steps SL(c) = L(c+1) - L(c), c = 0..30,
  valid where both columns cross-date-valid. stepRMS_seg = RMS of SL over
  valid boundaries.
- Per-boundary SE: SE(c) = std over dates of (L_d(c+1)-L_d(c)) / sqrt
  (n_dates), ddof=1 (n_dates >= 2 required).
- Secondary raw steps Sbar(c) = Pbar(c+1)-Pbar(c) (no cubic), stepRMS_raw.
- Row-axis control: identical pipeline on rows -> rowStepRMS_seg, rowSL.
- Bright variant on Gb (mask-dilation control): stepRMS_seg_bright,
  r_split_bright.
- Visit split (deepgain rule, applied to n_dates = 3): dates sorted;
  early half = first ceil(3/2) = 2 dates (2026-10-09 + 2026-10-10 =
  epoch A), late = 1 date (2026-11-03 = epoch B); per-half L vectors (own
  cubic, own validity); r_split = Pearson(SL_early, SL_late) over commonly
  valid boundaries (>= 8 required). NOTE (stated): with this sample the
  chronological date split is compositionally identical to the epoch
  A-vs-B split (all epoch-A starts precede epoch-B); r_split is therefore
  the epoch-reproducibility of the step vector.
- r_dateA diagnostic (added for this field, REPORTED not gated): Pearson
  (SL_{2026-10-09}, SL_{2026-10-10}) — within-epoch-A date reproducibility.
- r_xdet: median Pearson(SL_this, SL_other det) over the other 17
  detectors (>= 8 common boundaries required).
- r_xfilt: NOT APPLICABLE (single filter F146 by design; stated, as
  muse_kepskyflat did).
- C1 block-shuffle null: 20 realisations; per realisation each frame's
  kept G values are permuted among kept positions (seed 20261214 +
  1000*realisation + global frame index — the muse_bulgegain Amendment-M1
  corrected formula, avoiding the missing-realisation degeneracy), plane
  REFIT on the shuffled grid, f recomputed, IDENTICAL group pipeline ->
  stepRMS_seg_sh, r_split_sh, rowStepRMS_seg_sh, per-boundary sigma_sh(c)
  (std over realisations). Reported: median/p95 vs real.

## Stage A decision rules (frozen thresholds — identical to muse_deepgain)
Group MEASURABLE iff n_dates >= 2 AND >= 24 of 31 boundaries
cross-date-valid. A measurable group is STEP-PATTERN iff ALL:
  1. stepRMS_seg > 2 x median(stepRMS_seg_sh)   [above shuffle floor]
  2. r_split >= 0.5 AND r_split > p95(r_split_sh)  [visit/epoch
     reproducibility]
  3. stepRMS_seg >= 1.5 x rowStepRMS_seg   [column-axis dominance:
     segments are column strips; row-axis steps are the no-boundary
     control]
  4. stepRMS_seg_bright >= 0.5 x stepRMS_seg AND r_split_bright >= 0.5
     [not source-wing leakage]
Classification of STEP-PATTERN groups: DETECTOR-SPECIFIC if
r_split - r_xdet >= 0.2; FIELD-COMMON if r_xdet >= r_split - 0.05; else
ORIGIN-UNRESOLVED. FILTER-COMMON flag: N/A (single filter; stated).
Near-miss discipline (as muse_deepgain applied): a group passing gates
1+2+3 whose bright variant is UNMEASURABLE fails gate 4 and is reported
as a near-miss, not a finalist (frozen gates unchanged). Everything not
STEP-PATTERN is reported as measured amplitude / limit with its shuffle
floor, r_split and SEs (quantified null per group). Leave-one-detector-out
(C6): the count of STEP-PATTERN groups recomputed dropping each detector;
range reported. Boundary-level significance for every measurable group:
z(c) = SL(c)/SE(c), with sigma_sh(c) alongside.

## Stage A planted tests (frozen; through the IDENTICAL pipeline)
Target group: first MEASURABLE group in sorted (prog, filt, det) order
(expected wfi01). Plants are added to the f grids of ALL its dates
(post-plane, pre-profile):
- Plant A (alternating): delta(j) = 2e-3 x (-1)^j on all columns.
  Expected steps +-4e-3 alternating. PASS iff corr(recovered SL -
  baseline SL, expected SL) >= 0.9 AND RMS ratio in [0.5, 2.0].
- Plant B (single pedestal): delta(16) = 4e-3, else 0. Expected steps
  +4e-3 at boundary 15, -4e-3 at 16. Same PASS rule.
- Null plant: delta = 0 on wfi07 if measurable, else the next group
  after the target in sorted order: differential RMS must be ~0 by
  construction (reported).
Planted failure voids any STEP-PATTERN claim.

## Pilot (mechanics, BEFORE the census; PASS required to proceed)
Reproduce muse_kepskyflat's PUBLISHED frozen statistics for their
finalist (1087 F146 wfi18) from the SAME stored grids with THEIR exact
aggregation code (fgrid, arcmin_map with the >=4-of-16 K1 rule,
>=80% cross-valid aggregate, chronological split): PASS iff
|A8_recomputed - 30.983e-3| < 5e-5 (fractional) AND
|r_split_recomputed - 0.83299| < 0.01. Their published values (maps_
summary.csv: A8 30.983282e-3, r_split 0.8329864, r_epoch 0.8329864,
shuffle med 14.873e-3, p95 0.23374, A8_bright 30.863e-3) remain QUOTED,
not re-measured for any claim; this is a bit-level mechanics verification
of the reuse path. Census does not start before PASS.

## Stage B pixel-level verification + fake boundaries (frozen)
Selection (frozen BEFORE Stage A runs): all STEP-PATTERN groups, capped at
the first 6 in sorted det order (excess reported). If NONE: the fallback
set = the muse_kepskyflat REPRODUCIBLE-PATTERN detector of this field
(wfi18) if measurable in my census, else the first measurable group in
sorted det order; labelled in outputs as targeted fallback
(hypothesis-driven, NOT a census). Plus one planted-proof frame: the
first frame (sorted by date, then start) of the first Stage-B group.
Frame selection per group (frozen): per used date, the FIRST sample
exposure of that date in start order (3 frames for a 3-date group); the
other exposures of the date are not pixel-read (stated in the entry).
Per selected group, per selected frame, detector frame only:
- HTTP range read of L2 data/dq/dq2 (l3io.py copy; nothing retained on
  disk), L4 catalogue fetched in memory from
  roman/public/1087/L4/<exp>_<det>_f146_cat.parquet.
- IDENTICAL frozen mask (copied from muse_kepskyflat 02_measure.py):
  finite, dq==0 & dq2==0, catalogue mask = magnitude discs (AB<17:8,
  <18:5, <19:3, <20:2, <21:1.2, <22:0.8, <24:0.5, else 0.4 arcsec; disc
  for every source) UNION bbox+2px for AB<22 sources only (their K1
  crowded-field adaptation), then two symmetric 5-sigma robust clipping
  passes.
- Exact per-channel medians M(c) (G-units, data x SB = 1e15/206264.806^2,
  same convention as the grids) over science x in [max(0,128c-4),
  min(4087,128c+123)], all rows; channel valid iff >= 20,000 usable px.
- Plane on channel medians: fit a + bx*u_c, u_c = (actual clipped-range
  centre - 2043.5)/2043.5 over valid channels (no by term: all channels
  share v=0); f_pix(c) = (M(c) - (a + bx u_c)) / a; cubic removal in
  t=(c-15.5)/15.5 (OLS over valid channels) -> L_pix(c); steps
  SL_pix(c) = L_pix(c+1) - L_pix(c); stepRMS_pix; date-mean over the
  group's dates.
- Fine 4-px column-bin profile of the SAME masked pixels (bin median,
  valid iff >= 500 px; plane a+bx*u on bin centres 4b+2; fractional
  fp(b)): boundary step g(c) = mean(fp[32c+31 : 32c+39]) -
  mean(fp[32c+23 : 32c+31]) (+-32 px across the true boundary); shifted
  (fake) step gshift(c) = same with both windows moved +64 px (fully
  inside channel c+1). Date-mean vectors; stepRMS_g, stepRMS_gshift.
- Shifted segment grids (fake boundaries): EXACT masked-pixel medians
  over the shifted x ranges (Amendment B1 mechanics of muse_deepgain,
  adopted from the start) for D in {32, 64}: segment c' = science
  [128c'-4+D, 128c'+123+D]; same plane+cubic+steps -> stepRMS_fake32,
  stepRMS_fake64. The fine-profile median-of-bin-medians approximation
  is also computed and reported as a secondary variant.
- Rotated grids: rot90 = exact masked-pixel medians over ROW ranges
  (same pipeline) -> stepRMS_rot90 (no real boundaries on that axis);
  rot180 = channel pattern reversed (c -> 31-c): the reported rot180
  diagnostic is r_rot180 = Pearson(SL_pix(c), SL_pix(30-c)) (symmetry /
  orientation check: if the real array orientation contradicted the
  sourced geometry, rot180 would systematically beat the true alignment;
  no channel-pinned claim is made if that happens).
Stage B gates — a Stage-B group is PIXEL-CONFIRMED-CHANNEL-PINNED iff ALL:
  1. corr(SL_pix date-mean, SL_grid date-mean) >= 0.5 over common
     boundaries [PIXEL-REPRODUCED]
  2. stepRMS_g >= 1.5 x stepRMS_gshift [steps are SHARP at true
     boundaries, not smooth texture]
  3. stepRMS_pix > 1.5 x stepRMS_rot90 [column dominance, pixel level]
  4. stepRMS_pix > 1.10 x stepRMS_fake64 [true alignment explains more
     step power than the half-channel-shifted alignment; the muse_deepgain
     Amendment B2 correction is adopted from the start: a Delta=32 grid is
     median-degenerate for piecewise-constant channel patterns (reported
     with its predicted degeneracy, ungated)]
Stage B planted tests (planted-proof frame; amplitudes in G-units =
fraction x a with a = the frame's plane intercept plane_a_njy_as2 from
the kepskyflat frames CSV; all recoveries DIFFERENTIAL — planted minus
unplanted baseline of the same frame, same mask — adopting muse_deepgain
Amendment B3 mechanics from the start, thresholds unchanged):
- P1 (true boundaries): alternating +-{2e-3 x a} per true channel.
  True-geometry pixel pipeline: corr >= 0.9 vs expected steps AND
  stepRMS ratio in [0.5, 2.0].
- P2 (fake boundaries): the same alternating pattern pinned to the D=64
  shifted grid. The TRUE-geometry pipeline must report stepRMS <= 0.25 x
  the P1 planted stepRMS [specificity].
- P3 (isolated step): channels c >= 16 get +{4e-3 x a}. True geometry:
  SL_pix(15) in [0.5, 2.0] x planted AND the max-|SL| boundary is 15;
  D=64 grid: SL_fake64(15) in [0.2, 0.75] x planted (predicted 0.5);
  D=32 reported ungated (predicted ~1.0).
Planted failure voids any PIXEL-CONFIRMED claim.

## Headline (frozen form)
If any group is PIXEL-CONFIRMED-CHANNEL-PINNED: the per-group table with
per-boundary steps SL(c) +- SE(c) (and sigma_sh), stepRMS, max step with
boundary index, classification, all control values, and the muse_kepskyflat
detector-level A8 values QUOTED (not re-measured) for comparison on the
same detectors. If none: quantified upper limits — per detector the
stepRMS_seg with its shuffle floor, the detection floor (2x shuffle median
stepRMS), and the median per-boundary SE — as the sensitivity statement,
plus the Stage-B fallback measurements labelled as targeted. A quantified
null is an acceptable outcome.

## Controls summary (all mandatory, all computed)
C1 shuffle (noise floor, per group); fake boundaries: shifted grids
D=32/64 + gshift windows (Stage B) and rot90 row-segment grid (both
stages); rot180 orientation/symmetry diagnostic; detector-split (census is
per detector; r_xdet coherence; leave-one-detector-out); filter-split
(N/A, single filter, stated); visit-split (r_split = epoch split here +
r_dateA within-epoch diagnostic + per-date step vectors for finalists);
bright-mask dilation (Gb variant); planted recovery at grid and pixel
level incl. fake-boundary specificity.

## Claim discipline (frozen)
Measured vs inferred separate; "candidate readout-segment level offset"
language; no hardware cause attributed; muse_kepskyflat (and PR1428 /
muse_bulgeskyflat / muse_deepgain / muse_bulgegain) values quoted only,
never re-measured here; latents/persistence: multi-date aggregate,
bounded by block medians (>=1000 px), two 5-sigma clips and the
bright-dilation variant; direct preceding-exposure latent pairing NOT
RUN (no single-date feature is claimed; stated in the entry). Satellite
trails not explicitly masked (stated limitation; trail structure is
row-like and must survive the visit-split + column-dominance gates to
matter). No L3 coadd pixels measured. This agent is text-only: figures
are generated and verified by size and numeric tables only, NEVER viewed;
stated plainly in HANDOFF and entry; the coordinator views figures via
scp.

## Machine discipline (frozen)
1 computing worker. Start a compute step only while 1-min load
(cut -d' ' -f1 /proc/loadavg) < 27; start nothing at >= 32; never launch
anything at >= 48; if a step cannot start it exits 99 and is relaunched
later (no sleep loops). If load stays >= 40 the current batch finishes
and nothing new starts. nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR_
NUM_THREADS=1 in the shell AND at the top of every script before numpy
import; after launch verify no own process exceeds ~100% CPU. Downloads
count as workers. No frame or catalogue retained on disk (in-memory
only); retained footprint in work/muse_kepgain/ <= 2 GB (expected
~10-30 MB).

## Deliverables (frozen)
Scripts in code/muse_kepgain/: 00_pilot.py, 01_census.py,
02_planted_grid.py, 03_pixel.py, 04_summary.py, 05_make_entry.py,
kepgain_lib.py, l3io.py (copy), run_all.sh, run_gated.sh, RULES.md (this
file). Outputs in work/muse_kepgain/: census.csv, step_store.npz,
controls_summary.txt, census_report.txt, planted_grid.csv/report,
pixel_stage.csv/report, planted_pixel.csv/report, headline tables,
figures (<=150 KB each), HANDOFF.md updated per stage. Draft entry in
skydex/muse_kepgain/roman-commissioning-kepler-tile-1087-f146-readout-
segment-level-steps/ with claim:, reproduce: naming EVERY staged file,
images.figure (viewer figure), specific identifiers ((prog, filt, det[,
boundary]) groups, not generic program strings), batch_count omitted.
Stage script skydex/muse_kepgain/stage_muse_kepgain.sh: <=95 files,
<4 MB total, <=500 KB/file, <=150 KB/image, if-grep-then-exit
leftover-path test (never `! grep` under set -e), proved by a planted
bad file in a scratch dry run under my own folders (never /tmp clones);
offline validator (skydex_repo/scripts/check_finding.py --offline) exit 0
in the scratch copy. Credit exactly: discoverer "@pmcao, Anna Cao, Alex
Cao"; found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI
agent)"; measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis
carried out by Muse Ember 1.1 (AI agent) on the public products".
Progress lines appended to progress-muse.md at each major stage. No
git/PR/publishing by this agent.
