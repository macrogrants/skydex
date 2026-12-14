# muse_m13gain — per-amplifier readout-segment level-step census, M13 (program 1055) stare — FROZEN RULES

Frozen 2026-12-14T15:18Z (kurn clock), BEFORE any segment-step, profile,
or level-offset statistic was computed for this search.

## What had been done at freeze time (honest inventory)
Read: AGENTS_COMMON.md (all gates through the 2026-12-12 04:45 UTC note +
2026-12-14 USER POLICY CHANGE batching line in progress-muse.md),
PLAN_BACKGROUND.md, progress-muse.md tail (through the 2026-12-14 USER
POLICY CHANGE line), muse_skyflat RULES.md (PR1428, novelty + estimator
sections), muse_readnoise RULES.md (novelty + "no amplifier" section),
muse_starflat RULES.md (novelty + step-zero), muse_m13skyflat RULES.md +
HANDOFF.md (THIS FIELD's sky-flat wave, in full, incl. Amendments A1/A2),
muse_deepgain RULES.md + HANDOFF.md (in full: the direct method sibling,
deep fields, COMPLETE quantified null), muse_bulgegain RULES.md (in full:
crowded-field sibling, bulge 1054, COMPLETE quantified null, Amendment M1
shuffle-seed lesson), muse_m13crosstalk RULES.md (geometry section),
muse_m13readnoise RULES.md header + amplifier statement, headers of
muse_m13nonlin / muse_m13persistence / muse_m13cosmic / muse_m13psfspatial
/ muse_m13hotpixels / muse_m13bf / muse_m13colvar / muse_m13deepvar /
muse_m13pmroman scope statements, code/skydex/build_index.py + match.py.
Skydex index REBUILT (commit 6811e07d310a36a405aadf2d179b64be067b9074,
2026-12-14T15:04:33Z, 1003 findings) and queried per program (1055: 10
entries, all variable-star/transient searches). Data access before freeze:
file listings, CSV headers/row counts and npz array KEYS/SHAPES/DTYPES of
work/muse_m13skyflat (frames.csv 756 OK rows + 1 ERROR retry row, sample.csv
42 exposures, grids/ 756 npz files, manifest_report.txt); ONE grid file's
array list printed (schema verification; NO grid VALUES were opened and no
profile, step, level, plane or any analysis statistic was computed or
viewed). Load 6.16, disk 44% at freeze. No pixel data was read from the
network before freeze.

## Novelty gate (checked first, 2026-12-14) — PASS, duplicate stop NOT triggered
The distinct observable claimed here: per-amplifier-segment STEP
DISCONTINUITIES / relative segment level offsets across readout-channel
boundaries, per detector/filter, from masked-sky post-plane residuals —
NOT whole-detector patterns, not noise covariance, not multiplicative
star sensitivity. My field is the 1055 remainder: deep fields
(1049/1062/1084) and bulge (1054) are COMPLETE quantified nulls by the
prior-scope siblings and are NOT recounted here. Neighbours, each checked
on disk:
- muse_m13skyflat (THIS FIELD, local draft + published per progress log;
  RULES + HANDOFF read in full): post-plane 2D residual PATTERN per
  (filt,det) at 128-px blocks / 8x8 arcmin bins with reproducibility /
  bright-dilation / core-exclusion gates. NOT a boundary/segment
  decomposition; its 32x32 block grid is a processing construct never
  identified with readout channels. Its 10 primary passers (F087 wfi07
  5.54e-3; F146 wfi06 11.32, wfi07 2.39, wfi08 3.42, wfi12 4.06, wfi13
  6.42, wfi14 109.7 [their pixelcheck FAIL], wfi16 3.09, wfi17 5.78;
  F213 wfi13 3.76, all x1e-3, all DETECTOR-SPECIFIC) are the
  detector-level priors QUOTED here for comparison, never re-measured.
- muse_skyflat (PR1428, deep fields): same arcmin-pattern observable,
  other fields; values quoted in deepgain, not re-measured here.
- muse_readnoise (PR1084) + muse_m13readnoise (THIS FIELD, published):
  pixel NOISE sigma / lag correlations in 8 row+column BANDS of 496 px;
  their RULES record "per-amplifier claims are NOT supported on-disk ...
  bands are spatial bands only, never as amplifiers". No level offsets,
  no channel boundaries.
- muse_starflat (PR1076): multiplicative point-source sensitivity maps
  from repeat-star catalogue photometry (deep fields). Not masked-sky
  levels, no segments.
- muse_m13crosstalk (THIS FIELD, published): same-exposure ELECTRICAL
  ghost positions between readout channels — pair coupling coefficients
  from saturated aggressors, never background level steps. Its frozen
  geometry section is a geometry SOURCE for this search (below).
- muse_m13persistence (latent decay), muse_m13nonlin (flux curvature),
  muse_m13hotpixels (static defects), muse_m13cosmic (CR rate),
  muse_m13psfspatial (PSF spatial model from stars), muse_m13bf /
  muse_m13colvar / muse_m13deepvar / muse_m13pmroman (photometry /
  variability): none measures segment level steps (checked via their
  RULES/scope statements; "segment" hits there are time-series segments
  or segmentation areas).
- muse_skyslope (PR1054: plane term), muse_skybg (PR921: scalar levels),
  muse_diffusebg (fluctuation power vs scale): no channel-scale steps.
- muse_deepgain + muse_bulgegain (prior scope, both COMPLETE quantified
  nulls): the SAME observable type in the deep fields and the bulge;
  disjoint fields from this agent's 1055; their RULES/HANDOFF are the
  method lineage reused here (with their Amendments B1/B2/B3 and M1
  lessons incorporated). Their results are QUOTED for cross-field
  comparison, never recounted.
- Skydex index (rebuilt, 1003 findings, commit 6811e07d 15:04:33Z):
  --program 1055 lists 10 entries (close-binary PSF limits, eclipse BLS,
  flares, transit-like eclipses, hot-Jupiter limit, periodic variables,
  short brightenings, V55 period, occultation dips, WISE excess/dimming)
  — none is an instrument segment-step measurement. Findings corpus grep
  for amplifier / per-amp / amp boundary / segment offset / channel step
  / gain step / amp33 / readout segment / segment level: ZERO hits.
- Whole-tree targeted sweep (2026-12-14): grep of every code/muse_* and
  work/muse_* RULES.md / RULES_*.md / HANDOFF.md for segment/amplifier/
  per-amp terms — instrument-relevant hits are exactly the readnoise
  family's "no amplifier mapping" statements, the crosstalk family's
  channel-geometry sections, the skyflat family's pattern observables,
  and the two prior-scope gain siblings; all other hits are galaxy
  morphology (segmentation, spiral segments) or time-series segments.
  muse_m13gain folders were absent before this agent created them.
If the coordinator judges this duplicative of any entry above, the STOP
rule applies; this file records why that is not expected.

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
amp33 [nread, 4096, 128] (the reference amplifier's own 128-column
register), border_ref_pix_left/right [nread, 4096, 4] (4 reference
columns at the raw-grid edges — the +4 offset); cal science arrays
4088x4088.
Source 3 (project precedent, this field + 8 other fields, frozen by the
crosstalk agents): code/transients2/d1062_shape.py ("read through 32
outputs of 128 columns (raw column = science column + 4), neighbouring
outputs read in opposite directions"); code/muse_m13crosstalk/RULES.md
frozen geometry (THIS FIELD): "raw column rx = sx + 4; readout segment
c = floor(rx/128) (0..31)"; identical geometry frozen in
muse_bulgecrosstalk/kepcrosstalk/m13crosstalk/lmccrosstalk/
eclipticcrosstalk RULES (per bulgegain's sourced-geometry record).
FROZEN segment definition used throughout (identical to muse_deepgain):
channel (segment) c = science columns x in [128c-4, 128c+123]
(c = 0..31; c=0 starts at x=0, c=31 ends at x=4087); the 31 INTERNAL
boundaries lie at x_b(c) = 128c+124 (c = 0..30), i.e. x = 124, 252, ...,
3964 (bulgegain's equivalent statement: 128c-4 for c=1..31). Segments are
strips of constant x (column direction); there are NO segment boundaries
along y. A 180-degree rotation maps channel c onto channel 31-c exactly
(orientation diagnostic). Neighbouring channels read in opposite
directions (relevant to crosstalk timing, NOT to static level offsets;
recorded, not used).

## Relation to the reused 128-px block grids (mechanics, frozen)
work/muse_m13skyflat grids: block column j spans science x [128j,
128j+127] (last block 120 px); it contains 124 px of channel j and 4 px
of channel j+1 (96.875% single-channel purity; boundary x_b(j) lies
INSIDE block j, 4 px from its right edge). A per-channel level pattern
L(c) appears in block-column profiles as ~0.969 L(j) + 0.031 L(j+1):
adjacent block-column differences estimate channel steps diluted to
~94-97% (exact calibration delivered by the planted tests). Sub-block
shifted-grid controls are impossible on the grids; they are done at
pixel level (Stage B), exactly as in muse_deepgain.

## Question (frozen)
After masking sources in the L2 program-1055 exposures (crowded cluster
field; m13skyflat Amendment A1 mask, inherited) and removing each
detector-exposure's level and plane (the skybg + skyslope terms), are
there reproducible per-amplifier-segment LEVEL STEPS across the 31
internal readout-channel boundaries of each WFI detector — steps that
repeat across independent dates (and, for single-date filters, across
independent exposure halves within the date) in the detector frame, per
detector and filter? The roll change between 2026-10-02 (roll_ref
~239.00) and 2026-11-04/05 (roll_ref ~206.21) is 32.8 deg, so a
detector-frame reproducible segment pattern cannot be sky-fixed
structure, except structure centred on the roll axis — the crowded M13
core — which is what the frozen core-exclusion gate (5) and the
m13skyflat Core grids test. Any step found is reported as an
instrument/product measurement ("candidate readout-segment level
offset"), with amplitude and controls; NO cause (bias drift,
reference-pixel correction residual, flat error, cluster light) is
attributed beyond what a named control shows. No astrophysical claim;
the UNKNOWN-OBJECTS table is empty by design. Headline: the
per-(filter,detector) verdict table with per-boundary steps and
uncertainties, or quantified upper limits. A quantified null is an
acceptable outcome.

## Sample (frozen; 100% reuse, read-only)
The complete muse_m13skyflat frozen sample, reused READ-ONLY from
work/muse_m13skyflat (grids/, frames.csv, sample.csv,
manifest_report.txt): 42 exposures (F146 4/date x 3 dates NONE-dither
2026-10-02 / 2026-11-04 / 2026-11-05; F087 3/date x 2 dates
2026-10-02 + 2026-11-05; F158 3/date x 2 dates 2026-10-02 + 2026-11-04;
F213 3/date x 2 dates 2026-10-02 + 2026-11-04; F062/F106/F129/F184 3
each, 2026-11-04 only; all quality OK, exptime 66.41188 s) x 18
detectors = 756 detector-exposures, all status OK / non-BADQ (their
HANDOFF: 756/756 OK; frames.csv dedupe rule below). 144 (filt, det)
groups: 72 PRIMARY (multi-date: F146/F087/F158/F213 x 18) + 72
SECONDARY (single-date: F062/F106/F129/F184 x 18). No new L2 read is
done at Stage A. No file under work/muse_m13skyflat is written or
modified. Frames inherit m13skyflat's A1 mask (bbox+1px all sources +
1.0-arcsec discs AB<19; bright variant bbox+6px AB<19 + 2.0-arcsec
discs) and their BADQ exclusions (none in this sample); deviations are
reported, not patched.
Frames loading rule (frozen, copied from m13skyflat 03_analyze.py):
frames.csv rows with status=="OK", badq not "BADQ", deduplicated on
(exp, det, filt) keeping the LAST row (resume-retry safe), sorted by
(filt, det, date, start, exp); global frame index gfi assigned in that
order for shuffle seeds.

## Stage A estimator (frozen; grid census; identical to muse_deepgain
## deepgain_lib.py, with the two documented field adaptations)
Per frame, exactly reproducing the m13skyflat conventions:
- f grid: plane OLS on kept (finite) G blocks, u = (128j+64-2043.5)/
  2043.5 by column j, v likewise by row i; f = (G - (a + bx*u + by*v))/a.
- Column profile P(j) = mean of finite f[:, j]; column valid iff >= 16
  valid blocks. Row profile R(i) likewise (control axis).
- Frame used for the column axis iff >= 20 of 32 columns valid; likewise
  rows. Date profile = mean of that date's frame profiles.
Per PRIMARY group (filt, det), col axis unless stated:
- Used dates: dates with a usable frame. Cross-date-valid columns:
  valid on ALL used dates.
- Smooth model: OLS cubic in t = (j-15.5)/15.5 fit to the date-mean
  profile over cross-date-valid columns.
- Segment offsets per date: L_d(j) = P_d(j) - cubic_d(j); date-mean
  Lbar(j); PRIMARY observable per-boundary steps SL(c) = Lbar(c+1) -
  Lbar(c), c = 0..30, valid where both columns cross-date-valid;
  stepRMS_seg = RMS of SL; per-boundary SE(c) = std over dates of
  (L_d(c+1)-L_d(c))/sqrt(n_dates), ddof=1; secondary raw steps (no
  cubic) stepRMS_raw; row-axis control identical on rows ->
  rowStepRMS_seg; bright variant on Gb (A1 bright mask) ->
  stepRMS_seg_bright, r_split_bright; CORE-EXCLUSION variant (m13skyflat
  gate-4 analogue): f set NaN where the frame's Core grid is True, then
  identical pipeline -> stepRMS_seg_core, r_split_core (the frozen
  crowded-cluster control).
- Visit split (PRIMARY): dates sorted; early = first ceil(n/2) dates,
  late = rest; per-half L vectors (own cubic); r_split = Pearson(SL_early,
  SL_late) over commonly valid boundaries (>= 8 required).
- EPOCH-PURE diagnostic (REPORTED, never gated; m13skyflat HANDOFF
  precedent, frozen here BEFORE results): for F146 groups r_epoch =
  Pearson(SL_Oct, SL_Novmean) with SL_Oct from the 2026-10-02 date and
  SL_Novmean from the mean of 2026-11-04 + 2026-11-05 (own cubics),
  because the frozen 3-date split-half (early = Oct+Nov04 vs late =
  Nov05) partly tests Nov-vs-Nov (Nov dates share roll 206.215).
- SECONDARY groups (single-date filters): the SAME pipeline with
  pseudo-dates: exposures of the date sorted by start, half A = indices
  0,2,4..., half B = indices 1,3,5... (3 exposures -> A has 2, B has 1);
  r_wdate = the pipeline's r_split between the halves; verdict label
  WITHIN-DATE-STEP-PATTERN; NEVER upgraded to a cross-date claim.
- r_xdet: median Pearson(SL_this, SL_other det) over other detectors of
  the same filter with >= 8 common boundaries. r_xfilt likewise over
  other filters of the same detector.
- C1 block-shuffle null: 20 realisations; per realisation each frame's
  kept G values are permuted among kept positions (seed 20261214 +
  1000*gfi + realisation, gfi = global frame index — the m13skyflat
  formula; the realisation index is present, avoiding muse_bulgegain
  Amendment M1's degenerate-controls bug), plane REFIT on the shuffled
  grid, f recomputed, IDENTICAL group pipeline (same date keys /
  pseudo-halves) -> stepRMS_seg_sh, r_split_sh (r_wdate_sh for
  secondary), rowStepRMS_seg_sh, per-boundary sigma_sh(c). Reported:
  median/p95 vs real; false-positive tally of gates 1+2 on shuffled
  realisations.

## Stage A decision rules (frozen thresholds)
PRIMARY group MEASURABLE iff n_dates >= 2 AND >= 24 of 31 boundaries
cross-date-valid. A measurable PRIMARY group is STEP-PATTERN iff ALL:
  1. stepRMS_seg > 2 x median(stepRMS_seg_sh)   [above shuffle floor]
  2. r_split >= 0.5 AND r_split > p95(r_split_sh) [visit reproducibility]
  3. stepRMS_seg >= 1.5 x rowStepRMS_seg   [column-axis dominance:
     segments are column strips; row-axis steps are the no-boundary
     control]
  4. bright variant MEASURABLE (same rule) AND stepRMS_seg_bright >=
     0.5 x stepRMS_seg AND r_split_bright >= 0.5 [not source-wing
     leakage; A1 bright mask]
  5. core-exclusion variant MEASURABLE (same rule) AND stepRMS_seg_core
     >= 0.5 x stepRMS_seg AND r_split_core >= 0.5 [not cluster-core
     leakage; m13skyflat gate-4 analogue. A group whose core-excluded
     variant is unmeasurable FAILS this gate and is reported as such —
     m13skyflat/deepgain unmeasurable-variant discipline.]
SECONDARY group MEASURABLE-W iff both pseudo-halves have usable frames
AND >= 24/31 boundaries cross-half-valid. A measurable-W SECONDARY group
is WITHIN-DATE-STEP-PATTERN iff ALL: (1) stepRMS_seg > 2 x shuffle
median; (2w) r_wdate >= 0.5 AND r_wdate > p95(r_wdate_sh); (3) column
dominance as above; (4w) bright ratio >= 0.5 AND r_wdate_bright >= 0.5;
(5w) core ratio >= 0.5 AND r_wdate_core >= 0.5. The secondary label
never upgrades to a cross-date claim.
Classification of STEP-PATTERN groups: DETECTOR-SPECIFIC if
r_split - r_xdet >= 0.2; FIELD-COMMON if r_xdet >= r_split - 0.05; else
ORIGIN-UNRESOLVED. FILTER-COMMON flag if r_xfilt >= 0.5. Everything not
passing is reported as measured amplitude / limit with its shuffle
floor, r_split (r_wdate) and SEs (quantified null per group).
Leave-one-detector-out (C6): the count of STEP-PATTERN groups is
recomputed dropping each detector; range reported. Boundary-level
significance for every measurable group: z(c) = SL(c)/SE(c), with
sigma_sh(c) alongside; pooled real-vs-shuffle |SL/sigma_sh| quartiles
and the |z|>3 count vs expected (deepgain summary precedent).

## Stage A planted tests (frozen; through the IDENTICAL pipeline)
Target group: first MEASURABLE PRIMARY group in sorted (filt, det)
order (expected F087 wfi01). Plants are added to the f grids of ALL its
dates (post-plane, pre-profile). Amplitudes are DOUBLE the deepgain
values, frozen here because this field's residual/noise scales are
larger (m13skyflat median primary A8 7.33e-3 vs deep-field 2-9e-3) and
the groups have fewer dates (2-3 vs up to 4): the PASS rule itself is
unchanged.
- Plant A (alternating): delta(j) = 4e-3 x (-1)^j on all columns.
  Expected steps +-8e-3 alternating. PASS iff corr(recovered SL -
  baseline SL, expected SL) >= 0.9 AND RMS ratio in [0.5, 2.0].
- Plant B (single pedestal): delta(16) = 8e-3, else 0. Expected steps
  +8e-3 at boundary 15, -8e-3 at 16. Same PASS rule.
- Null plant: delta = 0 on the next PRIMARY measurable group in sorted
  order: differential RMS must be ~0 by construction (reported).
Planted failure voids any STEP-PATTERN claim.

## Stage B pixel-level verification + fake boundaries (frozen)
Selection (frozen BEFORE Stage A runs): all PRIMARY STEP-PATTERN
groups, capped at the first 6 in sorted (filt, det) order (excess
reported). If NONE: the targeted fallback set = the muse_m13skyflat
primary REPRODUCIBLE-PATTERN passers (their 10 published groups),
ranked by their published A8_ratio_sh (A8 / median A8_sh, read-only
from their maps_summary.csv; their numbers, never re-measured here),
cap 6, ties by sorted (filt, det); labelled in outputs as targeted
fallback (hypothesis-driven, NOT a census; their wfi14 pixelcheck FAIL
is carried in the label). Plus one planted-proof frame: the first frame
(sorted by date then start) of the first Stage-B group.
Per selected group, per used date, ONE exposure (the date's first by
start in the sample; cost control), detector frame only:
- HTTP range read of L2 data/dq/dq2 (l3io.py copy; nothing retained on
  disk), L4 catalogue fetched in memory from
  roman/public/1055/L4/<exp>_<det>_<filt>_cat.parquet.
- IDENTICAL frozen mask (copied from muse_m13skyflat 02_measure.py
  Amendment A1): finite data, dq==0 & dq2==0, outside bbox-union mask
  (all sources, expand 1 px; bright variant not used at Stage B — the
  census bright gate already covers dilation) PLUS 1.0-arcsec discs for
  AB<19 sources only; then two symmetric 5-sigma robust clipping passes
  (median +- 5*1.4826*MAD, recomputed per pass).
- Exact per-channel medians M(c) (G-units, data x 1e15/206264.806^2,
  same convention as the grids) over science x in [max(0,128c-4),
  min(4087,128c+123)], all rows; channel valid iff >= 20,000 usable px.
- Plane on channel medians: a + bx*u_c, u_c = (128c+59.5-2043.5)/2043.5
  over valid channels; f_pix(c) = (M(c) - (a + bx*u_c))/a; cubic removal
  in t=(c-15.5)/15.5 -> L_pix(c); steps SL_pix(c); stepRMS_pix;
  date-mean over the group's dates.
- Fine 4-px column-bin profile of the SAME masked pixels (bin median,
  valid iff >= 500 px; plane a+bx*u on bin centres): boundary step
  g(c) = mean(fp[32c+31:32c+39]) - mean(fp[32c+23:32c+31]) (+-32 px
  across the true boundary); shifted (fake) step gshift(c) = same with
  both windows moved +64 px. Date-mean; stepRMS_g, stepRMS_gshift.
- Shifted segment grids (fake boundaries; deepgain Amendment B1: EXACT
  masked-pixel medians over the shifted x ranges, not fine-profile
  approximations): segment c' = science [128c'-4+D, 128c'+123+D] for D
  in {32, 64}; same plane+cubic+steps -> stepRMS_fake32, stepRMS_fake64.
  Delta=32 is MEDIAN-DEGENERATE for piecewise-constant channel patterns
  (deepgain Amendment B2): predicted ~equal to true, REPORTED ungated.
- Rotated grids: rot90 = row-strip segments (exact masked-pixel medians
  over y ranges) -> stepRMS_rot90 (no real boundaries on that axis);
  rot180 orientation diagnostic r_rot180 = Pearson(SL_pix(c),
  SL_pix(30-c)).
Stage B gates — a Stage-B group is PIXEL-CONFIRMED-CHANNEL-PINNED iff
ALL:
  1. corr(SL_pix date-mean, SL_grid date-mean) >= 0.5 over common
     boundaries [PIXEL-REPRODUCED]
  2. stepRMS_g >= 1.5 x stepRMS_gshift [steps SHARP at true boundaries]
  3. stepRMS_pix > 1.5 x stepRMS_rot90 [column dominance, pixel level]
  4. stepRMS_pix > 1.10 x stepRMS_fake64 [true alignment explains more
     step power than the half-channel-shifted alignment; deepgain
     Amendment B2 correction — the Delta=64 shift genuinely dilutes,
     Delta=32 does not]
Stage B planted tests (planted-proof frame; DIFFERENTIAL, deepgain
Amendment B3: planted minus unplanted baseline of the SAME frame and
mask; amplitudes in G-units = fraction x a, a = the frame's grid plane
intercept from the m13skyflat frames CSV):
- P1 (true boundaries): alternating +-{2e-3 x a} per true channel.
  True-geometry pixel pipeline: corr >= 0.9 vs expected steps AND
  stepRMS ratio in [0.5, 2.0].
- P2 (fake boundaries): the same alternating pattern pinned to the D=64
  shifted grid. The TRUE-geometry pipeline must report stepRMS <=
  0.25 x the P1 planted stepRMS [specificity].
- P3 (isolated step): channels c >= 16 get +{4e-3 x a}. True geometry:
  SL_pix(15) in [0.5, 2.0] x planted AND max-|SL| boundary is 15;
  D=64 grid: SL_fake64(15) in [0.2, 0.75] x planted (predicted 0.5);
  D=32 grid: SL_fake32(15) reported ungated (predicted ~1.0, the
  median degeneracy).
Planted failure voids any PIXEL-CONFIRMED claim.

## Headline (frozen form)
If any group is PIXEL-CONFIRMED-CHANNEL-PINNED: the per-group table with
per-boundary steps SL(c) +- SE(c) (and sigma_sh), stepRMS, max step with
boundary index, classification, all control values, and the m13skyflat
detector-level A8 values QUOTED (not re-measured) for the same
(filt,det). If none: quantified upper limits — per filter the median
stepRMS_seg with its median shuffle floor, and the per-boundary median
SE — as the sensitivity statement, plus the Stage-B fallback
measurements labelled as targeted. WITHIN-DATE-STEP-PATTERN secondary
verdicts (if any) are reported as within-date-only measurements with
their r_wdate and controls, never as cross-date claims. A quantified
null is an acceptable outcome.

## Controls summary (all mandatory, all computed)
C1 shuffle (noise floor, per group, primary + secondary); fake
boundaries: shifted grids D=32/64 + gshift windows (Stage B) and rot90
row-segment grid (both stages); rot180 orientation/symmetry diagnostic;
detector-split (census per detector; r_xdet coherence;
leave-one-detector-out); filter-split (r_xfilt + per-filter tables);
visit-split (r_split primary / r_wdate secondary; per-date step vectors
for finalists); bright-mask dilation (A1 bright variant); core-exclusion
(m13skyflat Core grids); planted recovery at grid and pixel level incl.
fake-boundary specificity; epoch-pure F146 diagnostic (reported).

## Claim discipline (frozen)
Measured vs inferred separate; "candidate readout-segment level offset"
language; no hardware cause attributed; m13skyflat A8 values quoted
only; the m13skyflat epoch caveat (F146 split-half partly Nov-vs-Nov;
core detector moves wfi02 Oct -> wfi14 Nov) is carried in the entry;
wfi02/wfi14 (core-adjacent) results always carry their core-exclusion
numbers; latents/persistence: multi-date aggregate, bounded by block
medians (>=1000 px), two 5-sigma clips and the bright-dilation variant;
direct preceding-exposure latent pairing NOT RUN (no single-date
feature is claimed; stated in the entry; F146 latent decay is
muse_m13persistence scope). Satellite trails not explicitly masked
(stated limitation; trail structure is row-like and must survive the
column-dominance and visit-split gates to matter). No L3 coadd pixels
measured. This agent is text-only (non-multimodal): figures are
generated and verified by size + numeric tables only, NEVER viewed;
stated plainly in HANDOFF and entry; the coordinator views figures via
scp.

## Machine discipline (frozen)
1 computing worker. Start a compute step only while 1-min load
(cut -d' ' -f1 /proc/loadavg) < 27; start nothing at >= 32; if a step
cannot start, it exits 99 and is relaunched later (no sleep loops).
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR_NUM_THREADS=1 in the
shell AND at the top of every script before numpy import; after launch
verify no own process exceeds ~100% CPU. Downloads count as workers.
No frame or catalogue retained on disk (in-memory only); retained
footprint in work/muse_m13gain/ <= 2 GB (expected ~30 MB).

## Deliverables (frozen)
Scripts in code/muse_m13gain/: 00_pilot.py, 01_census.py,
02_planted_grid.py, 03_pixel.py, 04_summary.py, 05_figs.py,
06_make_entry.py, m13gain_lib.py, l3io.py (copy), run_all.sh,
run_gated.sh, RULES.md (this file). Outputs in work/muse_m13gain/:
pilot_report.txt, census.csv, step_store.npz, controls_summary.txt,
census_report.txt, planted_grid.csv/report, pixel_stage.csv/report,
planted_pixel.csv/report, headline tables, figures (<= 150 KB each),
HANDOFF.md updated per stage. Draft entry in
skydex/muse_m13gain/roman-commissioning-m13-1055-stare-amplifier-
segment-level-steps/ with claim:, reproduce: naming EVERY staged file,
images.figure (viewer figure), specific identifiers ((filt, det,
boundary) groups, not generic program strings), batch_count omitted.
Stage script stage_muse_m13gain.sh: <= 95 files, < 4 MB total,
<= 500 KB/file, <= 150 KB/image, if-grep-then-exit leftover-path test
(never `! grep` under set -e), proved by a planted bad file in a
scratch dry run under my own folders (never /tmp clones); offline
validator (skydex_repo/scripts/check_finding.py --offline) exit 0 in
the scratch copy. Credit exactly: discoverer "@pmcao, Anna Cao, Alex
Cao"; found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI
agent)"; measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis
carried out by Muse Ember 1.1 (AI agent) on the public products".
Progress lines appended to progress-muse.md at each major stage. No
git/PR/publishing by this agent.
