# muse_1007gain — per-amplifier readout-segment level-step census, program 1007 — FROZEN RULES

Frozen 2026-12-14T15:57Z (UTC, kurn clock), BEFORE any segment-step, profile,
or level-offset statistic was computed for this search.

## What had been done at freeze time (honest inventory)
Read: AGENTS_COMMON.md, PLAN_BACKGROUND.md, progress-muse.md tail (through
the 2026-12-14 wave-38 launch line naming muse_1007gain), muse_1007skyflat
RULES.md + HANDOFF.md + 02_measure.py + 03_analyze.py (this field's
published detector-level sky-flat, whose grids this search reuses, read-only),
and in full muse_kepgain RULES.md + HANDOFF context + kepgain_lib.py +
00_pilot.py + 01_census.py + 02_planted_grid.py + 03_pixel.py +
04_summary.py + 05_make_entry.py (COMPLETE sibling, Kepler tile 1087 F146)
and the muse_m13gain launch/complete lines in progress-muse.md. Skydex
index on disk: commit 6811e07d (2026-12-14T15:04:33Z, 1003 findings);
per-program query for 1007 run (2 entries: a Trapezium search and a
Kepler-transit/exomoon search; neither is an instrument segment census);
findings corpus grep for readout-segment/amplifier-segment entry names:
no 1007 segment-step entry. Data access before freeze: CSV metadata only
(work/muse_1007skyflat sample.csv / frames_new.csv / maps_summary.csv
PUBLISHED values quoted in that entry; nblocks counts below) and the
geometry sources below. No 1007 pixel value, block profile, or segment
statistic has been computed or viewed by this agent. Load ~3.6 at first
check. No network pixel read before freeze.

## Novelty gate (checked first, 2026-12-14) — PASS, duplicate stop NOT triggered
The distinct observable claimed here: per-amplifier-segment STEP
DISCONTINUITIES / relative segment level offsets across readout-channel
boundaries, per (filter, detector), from masked-sky post-plane residuals
in program 1007 — NOT whole-detector patterns, not noise covariance, not
multiplicative star sensitivity. Neighbours, each checked on disk:
- muse_kepgain (COMPLETE local draft, Kepler tile 1087 F146) and
  muse_m13gain (COMPLETE local draft, M13 1055 stare): the SAME observable
  type in disjoint fields — quantified null (kepgain 0/18) and quantified
  null + 1 unconfirmed candidate (m13gain). Their RULES/HANDOFF are the
  method template this search adapts (with attribution); my brief directs
  frozen gates identical to muse_kepgain.
- muse_deepgain (COMPLETE, deep fields 1049/1062/1084) and
  muse_bulgegain (COMPLETE, bulge 1054): same observable, disjoint fields,
  not re-measured or extended here. Wave-38 siblings muse_lmcgain /
  muse_1061gain / muse_1043gain / muse_eclipticgain / muse_1026gain are
  disjoint programs launched in parallel; program 1007 is assigned here
  ONLY and no other program is pooled or measured here.
- muse_1007skyflat (this field 1007, COMPLETE local draft): post-plane 2D
  residual PATTERNS per (filter,detector) at arcmin/32x32-block scale —
  whole-detector maps; no channel/segment concept. It found 0/144
  REPRODUCIBLE-PATTERN (8 near-passes passing its gates 1+2, bright
  variant unmeasurable in all 144 groups under its >=40-bin rule) and
  FP-PATTERN 8/8 filters on its focal-plane observable. Those values are
  the detector-level prior context QUOTED here, never re-measured.
- muse_1007readnoise / readnoise family: pixel noise / lag correlations
  in spatial bands, explicitly "bands never amplifiers"; noise covariance,
  not level offsets. muse_1007crosstalk: electrical ghost coefficients
  between readout channels/detectors; pair coupling, never additive
  segment level steps (its geometry sources are reused as a source below
  via the shared project precedent).
- Other muse_1007* agents on disk (brightflux, colvar, cosmic, ebls,
  flare, hotpixels, nss, orphan, persistence, pmroman, psfspatial,
  varnative, widebin, diff1007, alert4, bf, nonlin): catalogue photometry,
  variability, cosmic rates, static defects, persistence decay, PSF maps.
  None measures segment level steps.
- Skydex index (1003 findings, commit 6811e07d): program-1007 query =
  2 entries (Trapezium quadruple search; Kepler transit/exomoon limits),
  neither instrument-segment. Findings grep for amplifier / segment-step /
  channel-step in entry names: only the gain siblings' local drafts for
  OTHER fields are on disk; no 1007 entry.
If the coordinator judges this duplicative of any entry above, the STOP
rule applies; this file records why that is not expected.

## Sourced segment geometry (recorded BEFORE any statistic; no invention)
Identical to the geometry frozen in muse_kepgain RULES (my brief directs
frozen gates identical to kepgain), all sources on disk and re-verified
by this agent before freeze:
- Source 1 (pipeline source code): work/transients2/inj/romancal_1.2.0_src/
  romancal/refpix/_data.py — Const.REF = 4 ("number of columns used by the
  detector reference pixels"), CHAN_WIDTH = 128 ("the number of columns in
  a channel (detector amplifier)"), N_DETECT_CHAN = 32, N_COLUMNS = 4096;
  data.reshape((frames, rows, channels, CHAN_WIDTH)) — channel c occupies
  RAW columns [128c, 128c+127].
- Source 2 (on-disk data-product audit, work/muse_readnoise/audit.log):
  border_ref_pix_left [nread, 4096, 4] (4 reference columns at the left
  edge of the raw grid — the +4 offset), amp33 [nread, 4096, 128] (the
  reference amplifier's own 128-column register), cal science arrays
  4088x4088.
- Source 3 (project precedent): code/transients2/d1062_shape.py ("read
  through 32 outputs of 128 columns (raw column = science column + 4)")
  and the crosstalk agents' frozen geometry records (e.g.
  muse_kepcrosstalk: science image read through 32 outputs of 128
  columns, output c = (x+4)//128).
FROZEN segment definition used throughout: channel (segment) c = science
columns x in [128c-4, 128c+123] (c = 0..31; c=0 starts at x=0, c=31 ends
at x=4087); the 31 INTERNAL boundaries lie between science columns
128c+123 and 128c+124, i.e. at x_b(c) = 128c+124, c = 0..30. Segments are
strips of constant x (column direction); there are NO segment boundaries
along y. A 180-degree rotation maps channel c onto channel 31-c exactly
(orientation diagnostic below).

## Relation to the reused 128-px block grids (mechanics, frozen)
work/muse_1007skyflat grids: block column j spans science x [128j, 128j+127]
(last block 120 px); it contains 124 px of channel j and 4 px of channel
j+1 (96.875% single-channel purity; boundary x_b(j) lies INSIDE block j,
4 px from its right edge; block 31 lies fully inside channel 31). A
per-channel level pattern L(c) therefore appears in block-column profiles
as ~0.969 L(j) + 0.031 L(j+1): adjacent block-column differences estimate
channel steps diluted to ~94-97% (exact calibration delivered by the
planted tests). Sub-block shifted-grid controls are impossible on the
grids; they are done at pixel level (Stage B).
GRID SUPPORT (inventory check, pre-freeze, from frames_new.csv counts
only): all 1152 frames status OK, no BADQ; nblocks median 998/1024
(min 710), nblocks_bright median 250/1024 (min 122, max 497). Primary
32-column profiles are supported; the bright variant's column validity
(>=16 blocks/column) is NOT guaranteed — it is handled by the frozen
measurable rule and near-miss discipline exactly as in muse_kepgain
(bright unmeasurable => gate 4 fails, reported as near-miss, thresholds
unchanged). The STOP condition does not apply.

## Question (frozen)
After masking sources in the L2 exposures of program 1007 and removing
each detector-exposure's level and plane (the skybg + skyslope terms,
inherited via the fractional post-plane residual f), are there
reproducible per-amplifier-segment LEVEL STEPS across the 31 internal
readout-channel boundaries of each WFI detector — steps that repeat
across independent pointings in the detector frame — in program 1007,
all 8 imaging filters? 1007 is a SINGLE NIGHT (2026-11-14/15; sample
roll_ref span 239.46-240.24 deg, 0.78 deg; per-filter roll span ~0.34 deg;
per-filter pointing steps in target ra/dec of order 0.23 deg rms in ra,
0.05 deg in dec between the 4 selected pointings). Cross-night
reproducibility CANNOT be tested. Detector-frame reproducibility rests on
the pointing changes between visits (sky content moves across the
detector while the detector does not) and is assessed by the pointing
split below; the co-pointed repeats (sky and detector both fixed) can
only give the repeat diagnostic, which alone cannot separate
detector-fixed from sky-fixed structure. A sky-fixed segment-scale
pattern rotated by <=0.92 deg (whole-program span) cannot be fully
separated from a detector-fixed one by this test alone; this limit is
carried into the entry and no stronger claim is made. Any step found is
reported as an instrument/product measurement ("candidate readout-segment
level offset"), with amplitude and controls; NO cause (bias drift,
reference-pixel correction residual, flat error) is attributed beyond
what a named control shows. No astrophysical claim; the UNKNOWN-OBJECTS
table is empty by design. Headline: the per-(filter,detector) verdict
table with per-boundary steps and uncertainties, or quantified upper
limits.

## Sample (frozen; 100% Stage-A reuse, read-only)
The complete muse_1007skyflat frozen sample, reused READ-ONLY from
work/muse_1007skyflat (grids/ 1152 npz: G, Gb, C, Cb 32x32; frames_new.csv;
sample.csv): 64 exposures (8 filters x 4 selected pointings [0, 5, 11, 16]
of 17 per filter x repeats 2,3 co-pointed), all 18 detectors
(wfi01..wfi18) = 1152 detector-exposures, all status OK / non-BADQ.
Groups = 144 (1007, filter, detector). No new L2 read at Stage A. No
file under work/muse_1007skyflat is written or modified. Frames inherit
1007skyflat's BADQ exclusions (none in this sample); deviations are
reported, not patched. The entry states plainly the single-night
sampling frame (64 of the 544-exposure population; sensitivity is for
this sample).

## Stage A estimator (frozen; grid census — muse_kepgain estimator verbatim
## except where the single-night pointing structure requires renaming)
Per frame, exactly as muse_1007skyflat 03_analyze.py / muse_kepgain lib:
- f grid: plane OLS on kept (finite) G blocks, u = (128j+64-2043.5)/2043.5
  by column j, v likewise by row i; f = (G - (a + bx*u + by*v)) / a.
- Column profile P(j) = mean of finite f[:, j]; column valid iff >= 16
  of 32 valid blocks. Row profile R(i) likewise (control axis).
- Frame used for the column axis iff >= 20 of 32 columns valid; likewise
  rows. Pointing profile = mean of that pointing's usable frame profiles
  (2 repeats per pointing here; the estimator is implemented generally
  over pointing units).
Per group (1007, filt, det) — "dates" of muse_kepgain become the 4
selected POINTINGS of this program (the independent-pointing unit):
- Used pointings: pointings with a usable frame (column axis). Expected 4.
- Cross-pointing-valid columns: valid on ALL used pointings.
- Smooth model: OLS cubic in t = (j-15.5)/15.5 (basis 1, t, t^2, t^3) fit
  to the pointing-mean profile over cross-pointing-valid columns.
- Segment offsets: L(j) = Pbar(j) - cubic(j); per-pointing L_d with each
  pointing's own cubic.
- PRIMARY observable: per-boundary steps SL(c) = L(c+1) - L(c), c = 0..30,
  valid where both columns cross-pointing-valid. stepRMS_seg = RMS of SL
  over valid boundaries.
- Per-boundary SE: SE(c) = std over pointings of (L_d(c+1)-L_d(c)) /
  sqrt(n_pointings), ddof=1 (n_pointings >= 2 required).
- Secondary raw steps Sbar(c) = Pbar(c+1)-Pbar(c) (no cubic), stepRMS_raw.
- Row-axis control: identical pipeline on rows -> rowStepRMS_seg, rowSL.
- Bright variant on Gb (mask-dilation control): stepRMS_seg_bright,
  r_split_bright.
- PRIMARY SPLIT (single-night splits, stated): pointing split — early
  half = first ceil(n_pointings/2) pointings chronologically/release
  order (= pointing_idx [0,5]), late half = rest (= [11,16]); per-half L
  vectors (own cubic, own validity); r_split = Pearson(SL_early,
  SL_late) over commonly valid boundaries (>= 8 required). This is the
  chronological half split of muse_1007skyflat (its pointing_half
  column), NOT a date split: most filters fall on one calendar date and
  F146 crosses midnight within the single night, so a date split would
  be meaningless here.
- r_repeat diagnostic (REPORTED, not gated — analogue of kepgain's
  r_dateA slot): Pearson(SL_repeat2, SL_repeat3) where each repeat's
  step vector is the pointing-mean pipeline restricted to that repeat
  (4 pointings each, own cubic). Co-pointed repeats share sky and
  detector, so a high r_repeat with a low r_split indicates sky-fixed or
  per-exposure structure, not a detector-pinned step.
- r_xdet: median Pearson(SL_this, SL_other det) over the other 17
  detectors of the same filter (>= 8 common boundaries required).
- r_xfilt: median Pearson(SL_this, SL_same det, other filter) over the
  other 7 filters (REPORTED; FILTER-COMMON flag if >= 0.5 on a
  STEP-PATTERN group; not gated). (kepgain had one filter; here the
  multi-filter quantity exists and is reported descriptively.)
- C1 block-shuffle null: 20 realisations; per realisation each frame's
  kept G values are permuted among kept positions (seed 20261214 +
  1000*realisation + global frame index — the muse_bulgegain
  Amendment-M1 corrected formula adopted by muse_kepgain), plane REFIT
  on the shuffled grid, f recomputed, IDENTICAL group pipeline ->
  stepRMS_seg_sh, r_split_sh, rowStepRMS_seg_sh, per-boundary
  sigma_sh(c) (std over realisations). Reported: median/p95 vs real.

## Stage A decision rules (frozen thresholds — identical numbers to muse_kepgain)
Group MEASURABLE iff n_pointings >= 2 AND >= 24 of 31 boundaries
cross-pointing-valid. A measurable group is STEP-PATTERN iff ALL:
  1. stepRMS_seg > 2 x median(stepRMS_seg_sh)   [above shuffle floor]
  2. r_split >= 0.5 AND r_split > p95(r_split_sh)  [pointing-split
     reproducibility across the single night]
  3. stepRMS_seg >= 1.5 x rowStepRMS_seg   [column-axis dominance:
     segments are column strips; row-axis steps are the no-boundary
     control]
  4. stepRMS_seg_bright >= 0.5 x stepRMS_seg AND r_split_bright >= 0.5
     [not source-wing leakage]
Classification of STEP-PATTERN groups: DETECTOR-SPECIFIC if
r_split - r_xdet >= 0.2; FIELD-COMMON if r_xdet >= r_split - 0.05; else
ORIGIN-UNRESOLVED. FILTER-COMMON flag as above. Near-miss discipline
(as muse_kepgain): a group passing gates 1+2+3 whose bright variant is
UNMEASURABLE fails gate 4 and is reported as a near-miss, not a finalist
(frozen gates unchanged). Everything not STEP-PATTERN is reported as
measured amplitude / limit with its shuffle floor, r_split and SEs
(quantified null per group). Leave-one-detector-out (C6): the count of
STEP-PATTERN groups recomputed dropping each detector; range reported.
Boundary-level significance for every measurable group: z(c) =
SL(c)/SE(c), with sigma_sh(c) alongside.

## Stage A planted tests (frozen; through the IDENTICAL pipeline)
Target group: first MEASURABLE group in sorted (filt, det) order
(expected F062 wfi01). Plants are added to the f grids of ALL its
pointings (post-plane, pre-profile):
- Plant A (alternating): delta(j) = 2e-3 x (-1)^j on all columns.
  Expected steps +-4e-3 alternating. PASS iff corr(recovered SL -
  baseline SL, expected SL) >= 0.9 AND RMS ratio in [0.5, 2.0].
- Plant B (single pedestal): delta(16) = 4e-3, else 0. Expected steps
  +4e-3 at boundary 15, -4e-3 at 16. Same PASS rule.
- Null plant: delta = 0 on (target filter, wfi07) if measurable, else
  the next measurable group after the target in sorted order:
  differential RMS must be ~0 by construction (reported).
Planted failure voids any STEP-PATTERN claim.

## Pilot (mechanics, BEFORE the census; PASS required to proceed)
Reproduce muse_1007skyflat's PUBLISHED frozen statistics for their
near-pass group (1007 F062 wfi01; gates 1+2 pass, dilation fails — NOT a
reproducible pattern) from the SAME stored grids with THEIR exact
aggregation code (fgrid, arcmin_map with the >=8-of-16 rule,
>=ceil(2n/3)=6-of-8 group validity, half-mean validity >=2, chronological
split; copied from code/muse_1007skyflat/03_analyze.py): PASS iff
|A8_recomputed - 14.759149e-3| < 5e-5 (fractional) AND
|r_split_recomputed - 0.659358| < 0.01. Their published values
(maps_summary.csv: A8 14.75914905256524e-3, r_split 0.6593581961380994,
A8_shuffle_med 4.333481e-3, r_shuffle_p95 0.177778) remain QUOTED, not
re-measured for any claim; this is a bit-level mechanics verification of
the reuse path. Census does not start before PASS.

## Stage B pixel-level verification + fake boundaries (frozen)
Selection (frozen BEFORE Stage A runs): all STEP-PATTERN groups, capped
at the first 6 in sorted (filt, det) order (excess reported). If NONE:
the fallback set = the first group in sorted (filt, det) order passing
gates 1+2 of THIS census (the skyflat-near-pass analogue: the strongest
segment-step candidates by the frozen amplitude+reproducibility gates),
else the first measurable group in sorted order; labelled in outputs as
targeted fallback (hypothesis-driven, NOT a census). Plus one
planted-proof frame: the first frame (sorted by start) of the first
Stage-B group.
Frame selection per group (frozen): per used pointing, the FIRST sample
exposure of that pointing in start order (repeat 2; 4 frames for a
4-pointing group); the other repeat is not pixel-read (stated in the
entry).
Per selected group, per selected frame, detector frame only:
- HTTP range read of L2 data/dq/dq2 (l3io.py copy; nothing retained on
  disk), L4 catalogue fetched in memory from
  roman/public/1007/L4/<exp>_<det>_<filt>_cat.parquet.
- IDENTICAL frozen mask (copied from muse_1007skyflat 02_measure.py
  primary variant): finite, dq==0 & dq2==0, catalogue mask = bbox+2px
  UNION for EVERY source (primary variant has NO magnitude discs;
  discs exist only in its bright dilation variant), then two symmetric
  5-sigma robust clipping passes.
- Exact per-channel medians M(c) (G-units, data x SB = 1e15/206264.806^2,
  same convention as the grids) over science x in [max(0,128c-4),
  min(4087,128c+123)], all rows; channel valid iff >= 20,000 usable px.
- Plane on channel medians: fit a + bx*u_c, u_c = (actual clipped-range
  centre - 2043.5)/2043.5 over valid channels (no by term: all channels
  share v=0); f_pix(c) = (M(c) - (a + bx u_c)) / a; cubic removal in
  t=(c-15.5)/15.5 (OLS over valid channels) -> L_pix(c); steps
  SL_pix(c) = L_pix(c+1) - L_pix(c); stepRMS_pix; pointing-mean over the
  group's pointings.
- Fine 4-px column-bin profile of the SAME masked pixels (bin median,
  valid iff >= 500 px; plane a+bx*u on bin centres 4b+2; fractional
  fp(b)): boundary step g(c) = mean(fp[32c+31 : 32c+39]) -
  mean(fp[32c+23 : 32c+31]) (+-32 px across the true boundary); shifted
  (fake) step gshift(c) = same with both windows moved +64 px (fully
  inside channel c+1). Pointing-mean vectors; stepRMS_g, stepRMS_gshift.
- Shifted segment grids (fake boundaries): EXACT masked-pixel medians
  over the shifted x ranges (muse_deepgain Amendment B1 mechanics,
  adopted by muse_kepgain) for D in {32, 64}: segment c' = science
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
  1. corr(SL_pix pointing-mean, SL_grid pointing-mean) >= 0.5 over common
     boundaries [PIXEL-REPRODUCED]
  2. stepRMS_g >= 1.5 x stepRMS_gshift [steps are SHARP at true
     boundaries, not smooth texture]
  3. stepRMS_pix > 1.5 x stepRMS_rot90 [column dominance, pixel level]
  4. stepRMS_pix > 1.10 x stepRMS_fake64 [true alignment explains more
     step power than the half-channel-shifted alignment; Delta=32 grid
     is median-degenerate for piecewise-constant channel patterns
     (reported with its predicted degeneracy, ungated)]
Stage B planted tests (planted-proof frame; amplitudes in G-units =
fraction x a with a = the frame's plane intercept plane_a_njy_as2 from
the 1007skyflat frames CSV; all recoveries DIFFERENTIAL — planted minus
unplanted baseline of the same frame, same mask — muse_deepgain
Amendment B3 mechanics adopted by muse_kepgain, thresholds unchanged):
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
boundary index, classification, all control values, and the
muse_1007skyflat detector-level A8 values QUOTED (not re-measured) for
comparison on the same groups. If none: quantified upper limits — per
(filt,det) the stepRMS_seg with its shuffle floor, the detection floor
(2x shuffle median stepRMS), and the median per-boundary SE — as the
sensitivity statement, plus the Stage-B fallback measurements labelled
as targeted. A quantified null is an acceptable outcome.

## Controls summary (all mandatory, all computed)
C1 shuffle (noise floor, per group); fake boundaries: shifted grids
D=32/64 + gshift windows (Stage B) and rot90 row-segment grid (both
stages); rot180 orientation/symmetry diagnostic; detector-split (census
is per detector; r_xdet coherence; leave-one-detector-out); filter-split
(r_xfilt descriptive + flag); pointing-split (r_split PRIMARY, the
single-night split) + repeat-split diagnostic r_repeat (co-pointed,
descriptive) + per-pointing step vectors for finalists; bright-mask
dilation (Gb variant); planted recovery at grid and pixel level incl.
fake-boundary specificity.

## Claim discipline (frozen)
Measured vs inferred separate; "candidate readout-segment level offset"
language; no hardware cause attributed; muse_1007skyflat values quoted
only, never re-measured here; latents/persistence: multi-pointing
aggregate, bounded by block medians (>=1000 px), two 5-sigma clips and
the bright-dilation variant; direct preceding-exposure latent pairing
NOT RUN (no single-exposure feature is claimed; stated in the entry).
Satellite trails not explicitly masked (stated limitation; trail
structure is row-like and must survive the pointing-split +
column-dominance gates to matter). No L3 coadd pixels measured.
Single-night limits stated in the Question section are carried into
the entry verbatim in substance.

## Machine discipline (frozen)
kurn only, NO Mac compute. 1 computing worker. Gates per my brief:
start a worker only while 1-min load < 40; NEVER start at load >= 48
(wait and retry later; the launcher refuses >= 40). nice -n 19 ionice
-c3; OMP/OPENBLAS/MKL/NUMEXPR_NUM_THREADS=1 in the shell AND at the top
of every script before numpy import. No frame/catalogue retained on
disk (in-memory only); retained footprint in work/muse_1007gain/
<= 2 GB (expected ~10-40 MB). Own folders only: code/muse_1007gain/,
work/muse_1007gain/, skydex/muse_1007gain/. No git/PR/publishing.

## Deliverables (frozen)
Scripts in code/muse_1007gain/: 00_pilot.py, 01_census.py,
02_planted_grid.py, 03_pixel.py, 04_summary.py, 05_make_entry.py,
gain1007_lib.py, l3io.py (copy), run_all.sh, run_gated.sh, RULES.md
(this file). Outputs in work/muse_1007gain/: census.csv, step_store.npz,
controls_summary.txt, census_report.txt, planted_grid.csv/report,
pixel_stage.csv/report, planted_pixel.csv/report, headline tables,
figures (<=150 KB each; VIEWED by this agent before finishing via
copies transferred for viewing only — viewing is not compute),
HANDOFF.md updated per stage. Draft entry in
skydex/muse_1007gain/roman-commissioning-1007-amplifier-segment-level-steps/
with claim:, reproduce: naming EVERY staged file, images.figure
(viewer figure), specific identifiers ((filt,det[,boundary]) groups,
not generic program strings), batch_count omitted. Stage script
skydex/muse_1007gain/stage_muse_1007gain.sh: <=95 files, <4 MB total,
<=500 KB/file, <=150 KB/image, if-grep-then-exit leftover-path test
(never `! grep` under set -e), proved by a planted bad file in a scratch
dry run under my own folders (never /tmp clones); offline validator
(skydex_repo/scripts/check_finding.py --offline) exit 0 in the scratch
copy. Credit exactly: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI
agent)"; measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis
carried out by Muse Ember 1.1 (AI agent) on the public products".
Progress lines appended to progress-muse.md at each major stage (own
line only). No git/PR/publishing by this agent.
