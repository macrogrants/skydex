# muse_1026gain — per-amplifier segment level-step census, program 1026 (F146, single exposure) — FROZEN RULES

Frozen 2026-12-14T15:58Z (UTC, kurn clock), BEFORE any segment-step,
column-profile, or level-offset statistic was computed for this search.

## What had been done at freeze time (honest inventory)
Read: AGENTS_COMMON.md, PLAN_BACKGROUND.md (kurn), progress.md tail;
muse_kepgain RULES.md + HANDOFF.md (Kepler tile 1087 segment-step census,
the method and geometry template), muse_m13gain RULES.md + HANDOFF.md
(M13 1055 segment-step census), and the 1026 sibling audits
muse_1026skyflat (RULES/HANDOFF/02_measure/03_analyze/07_pixelcheck and
its frames_new.csv, sample.csv, maps_summary.csv), muse_1026readnoise,
muse_1026cosmic, muse_1026hotpixels, muse_1026persistence HANDOFFs.
Audit (00_audit.py, counts/metadata ONLY, run before this freeze):
keys.tsv gives exactly 1188 keys under roman/public/1026/ (L2 72, L3 720,
L4 396); distinct L2 _cal keys = 18, all of ONE exposure id
r0102601001001001001_0001, detectors wfi01..wfi18, filter F146;
frames_new.csv (muse_1026skyflat) has 18 rows, status all OK, badq all
empty, exptime 101.19905 s, one date 2026-10-23, nblocks 824-982
(median 944), nblocks_bright 337-515; the 18 stored grids exist with
keys G/Gb/C/Cb, each 32x32 (shapes/dtypes only were inspected; no grid
VALUE was summarised). Skydex match.py --program 1026: Empty.
Load 4.70, disk 44% at freeze. No 1026 pixel or grid value was read
from the network by this agent before freeze.

## Audit verdict on feasibility (frozen decision, before any statistic)
Program 1026 in this release is ONE exposure (101.19905 s F146,
2026-10-23T04:04:00.853 start, target 282.25/+38.33334) x 18 detectors.
Therefore:
- Cross-sectional, within-frame segment-step statistics ARE measurable:
  each detector frame yields a 32-column masked-sky profile in the one
  frame, and the 18 detectors form a cross-detector ensemble for
  descriptive comparison (r_xdet).
- Reproducibility across dates/epochs/filters is NOT feasible: there is
  exactly one date, one filter and one exposure per detector. The
  kepgain/m13gain epoch-split gate (r_split across dates) is replaced,
  explicitly and only, by a WITHIN-FRAME row-half split (top 16 block
  rows vs bottom 16 block rows of the same frame; also an even/odd-row
  diagnostic). A within-frame pass is labelled WITHIN-FRAME candidate,
  never epoch-reproducible, and the latent-image / predecessor-exposure
  test is NOT RUN and cannot be run inside program 1026 (no predecessor
  exposure on the same detector exists in this program; stated in the
  entry, not hidden).
- The design is therefore defensible as a cross-sectional measurement /
  limits entry, NOT as a reproducibility claim. If the Stage-A census
  below were not computable (grids missing/unsupported), this would be a
  scoped-stop limits draft; grid support is inventoried above
  (824-982 of 1024 blocks per detector), so the census proceeds.

## Novelty gate (checked first, 2026-12-14) — PASS, duplicate stop NOT triggered
Distinct observable: per-amplifier-segment STEP discontinuities /
relative segment level offsets across readout-channel boundaries, per
detector, in program 1026 only. Neighbours checked on disk:
- muse_kepgain (1087 Kepler tile) and muse_m13gain (1055 M13 stare):
  the SAME observable type in OTHER fields (both quantified nulls at the
  confirmed level); they are the method templates, disjoint field
  sets, not re-measured or pooled here. This brief is 1026 only.
- muse_deepgain (1049/1062/1084), muse_bulgegain (1054): same type,
  other fields, COMPLETE; not duplicated.
- muse_1026skyflat (this field 1026 F146, scoped-stop Branch B):
  whole-detector 8x8 arcmin (A8) single-exposure maps and shuffles; NO
  channel/segment concept, verdicts UNMEASURABLE-FOR-REPRODUCIBILITY.
  Its quoted detector-level values (e.g. A8_single wfi12 12.651e-3,
  wfi04 12.032e-3, median 6.62e-3) are prior context quoted, never
  re-measured for any claim here; its grids/frames are reused READ-ONLY.
- muse_1026readnoise (this field): pixel sigma/lag correlations;
  explicitly no amplifier mapping claimed. Noise, not level steps.
- muse_1026crosstalk (this field): electrical ghost coefficients using
  the channel geometry; pair coupling, never additive level steps.
- Other 1026 siblings (bf, brightflux, cosmic, flare, hotpixels,
  nonlin, orphan, persistence, psfspatial): catalogue shapes, saturated
  recovery, cosmic rays, spikes, static defects, nonlinearity, orphans,
  latents, PSF maps. None measures segment level steps.
- Skydex index (commit 6811e07d, 2026-12-14): match.py --program 1026
  Empty; no 1026 segment-step finding file exists.
If the coordinator judges this duplicative, the STOP rule applies; this
file records why that is not expected.

## Sourced segment geometry (recorded BEFORE any statistic; no invention)
Identical to the geometry frozen in muse_kepgain/muse_m13gain RULES
(my brief directs this), re-verified on disk by this agent before freeze:
- Source 1 (pipeline source): work/transients2/inj/romancal_1.2.0_src/
  romancal/refpix/_data.py — Const.REF = 4, CHAN_WIDTH = 128 ("the
  number of columns in a channel (detector amplifier)"), N_DETECT_CHAN
  = 32, N_COLUMNS = 4096; data.reshape((frames, rows, channels,
  CHAN_WIDTH)) — channel c occupies RAW columns [128c, 128c+127].
- Source 2 (on-disk audit, work/muse_readnoise/audit.log):
  border_ref_pix_left [nread, 4096, 4]; amp33 [nread, 4096, 128];
  cal science arrays 4088x4088.
- Source 3 (project precedent): muse_kepgain RULES geometry record —
  raw column = science column + 4, output c = (x+4)//128; plus
  code/transients2/d1062_shape.py and the 1026 crosstalk family.
FROZEN segment definition: channel c = science columns x in
[128c-4, 128c+123] (c = 0..31; c=0 starts at x=0, c=31 ends at x=4087);
31 INTERNAL boundaries between science columns 128c+123 and 128c+124,
at x_b(c) = 128c+124, c = 0..30. Segments are strips of constant x;
NO segment boundaries along y. A 180-degree rotation maps channel c
onto channel 31-c exactly (orientation diagnostic below).

## Relation to the reused 128-px block grids (mechanics, frozen)
work/muse_1026skyflat grids (Amendment A1 mask: bbox+2px catalogue mask,
no discs primary; bright variant adds discs for mag<19): block column j
spans science x [128j, 128j+127] (last block 120 px); it contains 124 px
of channel j and 4 px of channel j+1 (96.875% purity; boundary x_b(j)
lies INSIDE block j, 4 px from its right edge; block 31 fully inside
channel 31). Adjacent block-column differences therefore estimate
channel steps diluted to ~94-97% (exact calibration by the planted
tests). Sub-block shifted grids are impossible on the grids; they are
done at pixel level (Stage B).

## Sample (frozen; 100% Stage-A reuse, read-only)
The complete muse_1026skyflat frozen sample, reused READ-ONLY from
work/muse_1026skyflat (grids/ 18 npz: G, Gb, C, Cb 32x32;
frames_new.csv; sample.csv): ONE exposure r0102601001001001001_0001
(F146, 101.19905 s, 2026-10-23), all 18 detectors (wfi01..wfi18) = 18
detector-exposures, all status OK / non-BADQ. Groups = 18 (1026, F146,
det). No new L2 read at Stage A. No file under work/muse_1026skyflat is
written or modified.

## Pilot (mechanics, BEFORE the census; PASS required to proceed)
Reproduce muse_1026skyflat's PUBLISHED A8_single for wfi12 from the SAME
stored grid with THEIR exact aggregation (fgrid plane, arcmin_map
>=8-of-16 rule): PASS iff |A8_recomputed - 12.651031235736804e-3| <
1e-6 (fractional) AND |A32_recomputed - 19.980244306388112e-3| < 1e-6
(both read from their maps_summary.csv; quoted, not re-measured for any
claim). Census does not start before PASS.

## Stage A estimator (frozen; single-frame adaptation of the kepgain estimator)
Per detector frame (the only frame), exactly the muse_1026skyflat /
kepgain conventions:
- f grid: plane OLS on kept (finite) G blocks, u = (128j+64-2043.5)/2043.5
  by column j, v likewise by row i; f = (G - (a + bx*u + by*v)) / a.
- Column profile P(j) = mean of finite f[:, j]; column valid iff >= 16
  of 32 valid blocks. Row profile R(i) likewise (control axis).
- Row-half profiles: P_top(j) = mean of finite f[0:16, j] (valid iff
  >= 8 of 16 blocks finite), P_bot(j) = mean of f[16:32, j] likewise;
  even/odd-row profiles P_even/P_odd (valid iff >= 8 of 16) as a
  reported diagnostic.
- Smooth model: OLS cubic in t = (j-15.5)/15.5 fit to P over valid
  columns; L(j) = P(j) - cubic(j); each half gets its OWN cubic.
- PRIMARY observable: per-boundary steps SL(c) = L(c+1) - L(c),
  c = 0..30, valid where both columns valid. stepRMS_seg = RMS of SL.
- Secondary raw steps Sbar(c) = P(c+1) - P(c); stepRMS_raw.
- Row-axis control: identical pipeline on R -> rowStepRMS_seg, rowSL.
- Bright variant on Gb: stepRMS_seg_bright, and its row-half r.
- r_rowhalf = Pearson(SL_top, SL_bottom) over commonly valid
  boundaries (>= 8 required). r_rowpar = Pearson(SL_even, SL_odd)
  (diagnostic, reported, ungated).
- r_xdet: median Pearson(SL_this, SL_other det) over the other 17
  detectors (>= 8 common boundaries).
- r_split / r_xfilt / epoch gates: NOT DEFINED (n_dates = n_filters = 1);
  written NaN with the reason. Never reported as passes or nulls.
- C1 block-shuffle null: 200 realisations per detector; per realisation
  the frame's kept G values are permuted among kept positions (seed
  20261214 + 1000*det_index + realisation), plane REFIT on the shuffled
  grid, f recomputed, IDENTICAL pipeline (incl. row halves and row
  axis) -> stepRMS_seg_sh, r_rowhalf_sh, rowStepRMS_seg_sh, and
  per-boundary sigma_sh(c) (std over realisations). Reported:
  median/p95 vs real, and the shuffle false-positive count under the
  frozen candidate gates below (pooled over all realisations). NOTE
  (stated): a block shuffle destroys real 2D texture, so the shuffle
  floor bounds only the uncorrelated-block contribution; the row-half
  and column-dominance gates are the texture guards.

## Stage A decision rules (frozen thresholds; kepgain values, split adapted)
Group MEASURABLE iff >= 24 of 31 boundaries valid (columns valid as
above). A measurable group is a WITHIN-FRAME-STEP-CANDIDATE iff ALL:
  1. stepRMS_seg > 2 x median(stepRMS_seg_sh)   [above shuffle floor]
  2. r_rowhalf >= 0.5 AND r_rowhalf > p95(r_rowhalf_sh)
     [within-frame top/bottom-half reproducibility substitute]
  3. stepRMS_seg >= 1.5 x rowStepRMS_seg   [column-axis dominance]
  4. stepRMS_seg_bright >= 0.5 x stepRMS_seg AND
     r_rowhalf_bright >= 0.5   [not source-wing leakage]
Classification of candidates: DETECTOR-SPECIFIC if
r_rowhalf - r_xdet >= 0.2; FIELD-COMMON if r_xdet >= r_rowhalf - 0.05;
else ORIGIN-UNRESOLVED. (No epoch/filter classification exists.)
Everything not a candidate is reported as measured amplitude / limit
with its shuffle floor, r_rowhalf, r_rowpar and sigma_sh (quantified
null per detector). Per-boundary significance: z_sh(c) =
SL(c)/sigma_sh(c); also a half-split pseudo-SE(c) = |SL_top(c) -
SL_bottom(c)|/2 reported descriptively. Leave-one-detector-out: the
candidate count dropping each detector; range reported.

## Stage A planted tests (frozen; through the IDENTICAL pipeline)
Target group: first MEASURABLE group in sorted det order (expected
wfi01). Plants added to the f grid of the single frame (post-plane,
pre-profile; all rows, so both halves carry the plant):
- Plant A (alternating): delta(j) = 4e-3 x (-1)^j on all columns.
  Expected steps +-8e-3 alternating. PASS iff corr(recovered SL -
  baseline SL, expected SL) >= 0.9 AND RMS ratio in [0.5, 2.0].
  (Amplitude doubled vs kepgain, frozen here because this is a single
  frame with larger field scales, as in muse_m13gain.)
- Plant B (single pedestal): delta(16) = 8e-3, else 0. Expected steps
  +8e-3 at boundary 15, -8e-3 at 16. Same PASS rule.
- Null plant: delta = 0 on the next measurable detector in sorted
  order (expected wfi02): differential RMS must be ~0 (reported).
Planted failure voids any candidate claim.

## Stage B pixel-level verification + fake boundaries (frozen)
Selection (frozen BEFORE Stage A runs): all WITHIN-FRAME-STEP-
CANDIDATE groups, capped at the first 6 in sorted det order (excess
reported). If NONE: the targeted fallback set = ONE detector, the
argmax of muse_1026skyflat's PUBLISHED A8_single (read from their
maps_summary.csv by the code, ties by sorted det; expected wfi12) —
hypothesis-driven, NOT a census, labelled as such. Plus one
planted-proof frame: the (single) frame of the first Stage-B group.
Per selected group (single frame), detector frame only:
- HTTP range read of L2 data/dq/dq2 (l3io.py copy from muse_1026skyflat;
  nothing retained on disk), L4 catalogue in memory from
  roman/public/1026/L4/<exp>_<det>_f146_cat.parquet.
- IDENTICAL frozen mask to the reused grids (muse_1026skyflat
  Amendment A1): finite, dq==0 & dq2==0, outside bbox+2px catalogue
  mask (all sources), then two symmetric 5-sigma robust clipping passes
  (their clipped() in 02_measure.py, imported read-only by path copy).
- Exact per-channel medians M(c) (G-units, data x SB = 1e15/206264.806^2,
  same convention as the grids) over science x in
  [max(0,128c-4), min(4087,128c+123)], all rows; channel valid iff
  >= 20,000 usable px.
- Plane on channel medians: a + bx*u_c, u_c = (actual clipped-range
  centre - 2043.5)/2043.5 over valid channels; f_pix(c) =
  (M(c) - (a + bx u_c))/a; cubic removal in t=(c-15.5)/15.5 -> L_pix(c);
  steps SL_pix(c); stepRMS_pix. (Single frame: no date-mean.)
- Within-frame pixel row-half: channel medians over rows 0:2044 and
  2044:4088 separately, same plane/cubic per half -> SL_pix_top/bot,
  r_rowhalf_pix (diagnostic reported; gate 1 uses the full-frame
  correlation).
- Fine 4-px column-bin profile of the SAME masked pixels (bin median,
  valid iff >= 500 px; plane a+bx*u on bin centres 4b+2; fractional
  fp(b)): boundary step g(c) = mean(fp[32c+31:32c+39]) -
  mean(fp[32c+23:32c+31]); shifted (fake) step gshift(c) = both windows
  moved +64 px. stepRMS_g, stepRMS_gshift.
- Shifted segment grids (fake boundaries): EXACT masked-pixel medians
  over shifted x ranges for D in {32, 64}: segment c' = science
  [128c'-4+D, 128c'+123+D]; same plane+cubic+steps -> stepRMS_fake32,
  stepRMS_fake64. D=32 is MEDIAN-DEGENERATE for piecewise-constant
  channel patterns (kepgain Amendment B2 lesson): reported ungated.
- Rotated grids: rot90 = exact masked-pixel medians over ROW ranges
  -> stepRMS_rot90; r_rot180 = Pearson(SL_pix(c), SL_pix(30-c)).
Stage B gates — PIXEL-CONFIRMED-CHANNEL-PINNED-WITHIN-FRAME iff ALL:
  1. corr(SL_pix, SL_grid) >= 0.5 over common boundaries
  2. stepRMS_g >= 1.5 x stepRMS_gshift
  3. stepRMS_pix > 1.5 x stepRMS_rot90
  4. stepRMS_pix > 1.10 x stepRMS_fake64
Stage B planted tests (planted-proof frame; DIFFERENTIAL — planted
minus unplanted baseline, same mask; amplitudes in G-units =
fraction x a, a = that detector's plane_a_njy_as2 from
muse_1026skyflat frames_new.csv):
- P1 (true boundaries): alternating +-{2e-3 x a} per true channel.
  True-geometry pixel pipeline: corr >= 0.9 AND stepRMS ratio in
  [0.5, 2.0].
- P2 (fake boundaries): same alternating pattern pinned to the D=64
  shifted grid. TRUE-geometry pipeline must report stepRMS <= 0.25 x
  the P1 planted stepRMS [specificity].
- P3 (isolated step): channels c >= 16 get +{4e-3 x a}. True geometry:
  SL_pix(15) in [0.5, 2.0] x planted AND max-|SL| boundary is 15;
  D=64 grid: SL_fake64(15) in [0.2, 0.75] x planted (predicted 0.5);
  D=32 reported ungated (predicted ~1.0).
Planted failure voids any PIXEL-CONFIRMED claim. Pixel confirmation in
this single frame confers NO epoch/reproducibility claim (stated).

## Headline (frozen form)
If any group is PIXEL-CONFIRMED-CHANNEL-PINNED-WITHIN-FRAME: per-group
table with per-boundary steps SL(c) +- sigma_sh(c) (and half-split
pseudo-SE), stepRMS, max step with boundary index, classification, all
control values, and the muse_1026skyflat detector-level A8 values
QUOTED (not re-measured). If none: quantified limits — per detector
stepRMS_seg with its shuffle floor, detection floor (2x shuffle
median), median sigma_sh, r_rowhalf — plus the Stage-B fallback
measurement labelled targeted. A quantified null is acceptable.

## Controls summary (all mandatory, all computed)
C1 shuffle (noise floor + pooled false-positive count under the frozen
gates, per detector); fake boundaries: shifted grids D=32/64 + gshift
windows (Stage B) and rot90 row-segment grid (both stages); rot180
orientation diagnostic; cross-detector coherence (r_xdet;
leave-one-detector-out); within-frame splits (row-half gated,
even/odd-row reported); bright-mask dilation (Gb variant, gated);
planted recovery at grid and pixel level incl. fake-boundary
specificity; epoch/filter/visit splits: NOT FEASIBLE (n=1), stated.

## Claim discipline (frozen)
Measured vs inferred separate; "candidate readout-segment level
offset (within-frame)" language; no hardware cause attributed;
muse_1026skyflat A8 values quoted only; latents/persistence: NOT RUN
(no predecessor exposure exists in program 1026; block medians of
>=1000 px, two 5-sigma clips and the bright-dilation variant bound
contamination in the aggregate; stated in the entry). Satellite trails
not explicitly masked (stated limitation; trail structure is row-like
and must survive the column-dominance + row-half gates to matter).
No L3 coadd pixels measured. Sky-fixed structure CANNOT be excluded
by repetition here (one pointing): a within-frame candidate could in
principle be sky structure aligned with detector columns; the pixel
fake-boundary/rot90 controls bound channel-pinning, not sky origin;
stated plainly. Figures: generated on kurn, copied to the Mac ONLY to
be viewed as images (no Mac compute); when viewed, that is recorded;
otherwise stated as not viewed.

## Machine discipline (frozen)
1 computing worker. Gates (this brief, overriding older load numbers):
wait while 1-min load >= 40 before every compute step; never start at
>= 48; a gated step that cannot start exits 99 and is relaunched later
(no sleep loops). nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR_
NUM_THREADS=1 in the shell AND at the top of every script before numpy
import; after launch verify no own process exceeds ~100% CPU. Downloads
count as workers. No frame or catalogue retained on disk (in-memory
only); retained footprint in work/muse_1026gain/ <= 2 GB (expected
< 50 MB). NO Mac compute: every execution is on kurn via /usr/bin/ssh;
the Mac is used only to view figures.

## Deliverables (frozen)
Scripts in code/muse_1026gain/: 00_audit.py, 00_pilot.py,
01_census.py, 02_planted_grid.py, 03_pixel.py,
04_summary.py, 05_figs.py, 06_make_entry.py, gain1026_lib.py, l3io.py
(copy), run_all.sh, run_gated.sh, RULES.md (this file). Outputs in
work/muse_1026gain/. Draft entry in
skydex/muse_1026gain/roman-1026-f146-readout-segment-level-steps/
with claim:, reproduce: naming EVERY staged file, images.figure
(viewer figure), specific identifiers ((det, boundary) groups, not
generic program strings), batch_count omitted (a single exposure is
not a batch; stated). Stage script stage_muse_1026gain.sh: <= 95
files, < 4 MB total, <= 500 KB/file, <= 150 KB/image, if-grep-then-exit
leftover-path test (never `! grep` under set -e), proved by a planted
bad file in a scratch dry run under my own folders (never /tmp
clones); offline validator (skydex_repo/scripts/check_finding.py
--offline, in the scratch copy, on kurn) exit 0. Credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao
and Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao,
Anna Cao and Alex Cao, with the analysis carried out by Muse Ember
1.1 (AI agent) on the public products". Progress lines appended to
progress-muse.md at major stages (kurn). No git/PR/publishing.
