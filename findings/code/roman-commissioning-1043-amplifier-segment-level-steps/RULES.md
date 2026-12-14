# muse_1043gain — per-amplifier readout-segment level-step census, program 1043 (F062/F158, 3 epochs) — FROZEN RULES

Frozen 2026-12-14T15:56Z (UTC, kurn clock), BEFORE any segment-step, profile,
or level-offset statistic was computed for this search.

## What had been done at freeze time (honest inventory)
Read: AGENTS_COMMON.md, PLAN_BACKGROUND.md, progress-muse.md tail (through
the 2026-12-14T15:40Z gate lines and the Wave-38 launch line naming this
agent), muse_kepgain RULES.md + HANDOFF.md + kepgain_lib.py + 01/02/03
scripts (the frozen-gate template this search adopts verbatim in
thresholds), muse_m13gain RULES.md (head), muse_1043skyflat RULES.md +
HANDOFF.md + 02_measure.py + 03_analyze.py (this field's published
sky-flat entry, PR1484, whose grids this search reuses — mask, fgrid and
epoch-aggregation code read in full), muse_1043crosstalk RULES.md geometry
section, muse_1043readnoise RULES.md amplifier statement. Skydex index on
disk (work/skydex_index/findings.csv, 1003 findings): grep for amplifier /
segment-step / segment level / readout segment / channel-step found no
instrument segment-step entry; program-1043 rows are catalogue/transient/
coverage topics. Data access before freeze: file listings and CSV
metadata only (work/muse_1043skyflat frames_new.csv counts: 432 det-exp,
all OK, nblocks min 935 median 1022, nblocks_bright min 374 median 601.5;
sample.csv epoch/date layout; maps_summary.csv column names and the
published F062 wfi01 pilot target values quoted in HOLDOUT below; one grid
npz KEYS/SHAPES/DTYPES check: G/Gb/C/Cb 32x32). No profile, step, boundary,
plane or any analysis statistic was computed or viewed. Load 6.11, disk
44% at freeze. No pixel data was read from the network before freeze.

## Novelty gate (checked first, 2026-12-14) — PASS, duplicate stop NOT triggered
The distinct observable claimed here: per-amplifier-segment STEP
DISCONTINUITIES / relative segment level offsets across readout-channel
boundaries, per detector/filter, from masked-sky post-plane residuals in
program 1043 (F062/F158) — NOT whole-detector patterns, not noise
covariance, not multiplicative star sensitivity. Neighbours, each checked:
- muse_1043skyflat (THIS FIELD, published PR1484): post-plane 2D residual
  PATTERN per (filter,detector) at 128-px blocks / 8x8 arcmin bins with
  within-epoch, cross-epoch, dilation and focal-plane gates (0/36
  REPRODUCIBLE-PATTERN; focal-plane detector level offsets coherent).
  NOT a boundary/segment decomposition; its block grid is a processing
  construct never identified with readout channels. Its per-group A8 /
  r_within / r_cross values are detector-level priors QUOTED here, never
  re-measured for any claim (except the bit-level pilot mechanics check).
- muse_kepgain (COMPLETE local draft, Kepler tile 1087): the SAME gated
  observable/frozen thresholds in a disjoint field (0/18 STEP-PATTERN).
  Method template adopted verbatim in thresholds; its field is NOT
  recounted. muse_m13gain (1055) and muse_deepgain (1049/1062/1084) and
  muse_bulgegain (1054): same observable, disjoint fields, COMPLETE.
- muse_1043readnoise (THIS FIELD): pixel noise in spatial bands; its
  RULES record bands are "never amplifiers" / no per-amplifier claims.
- muse_1043crosstalk (THIS FIELD): electrical ghost coefficients between
  readout channels/detectors from saturated aggressors — geometry SOURCE
  reused here, never level steps.
- muse_starflat (PR1076, multiplicative star maps), muse_skyflat (PR1428,
  deep fields 2D patterns), muse_skybg/skyslope/diffusebg: no channel
  steps in any field.
- Other 1043 siblings (persistence, deepvar, brightflux, colvar213, bf,
  nonlin, ebls, alert4, gaiadr41043*): latent decay, photometry,
  variability, catalogue classifications — none measures segment steps.
- Skydex index (1003 findings on disk): whole-corpus grep for amplifier /
  segment-step terms: no segment-step finding (hits are the gain siblings'
  own entries above). Whole-tree targeted greps as in the kepgain record.
If the coordinator judges this duplicative of any entry above, the STOP
rule applies; this file records why that is not expected.

## Sourced segment geometry (recorded BEFORE any statistic; no invention)
Identical to the geometry frozen in muse_kepgain/muse_m13gain RULES:
- Source 1 (pipeline source): work/transients2/inj/romancal_1.2.0_src/
  romancal/refpix/_data.py — Const.REF = 4, CHAN_WIDTH = 128 ("the number
  of columns in a channel (detector amplifier)"), N_DETECT_CHAN = 32;
  channel c occupies RAW columns [128c, 128c+127].
- Source 2 (data-product audit, work/muse_readnoise/audit.log):
  border_ref_pix_left [nread,4096,4]; amp33 [nread,4096,128]; cal science
  arrays 4088x4088.
- Source 3 (project precedent, this field): code/muse_1043crosstalk/
  RULES.md frozen geometry ("32 readout outputs of one detector"; raw =
  science + 4, output c = (x+4)//128) plus code/transients2/
  d1062_shape.py and the kepgain/m13gain records.
FROZEN: channel c = science x in [128c-4, 128c+123] (c=0..31); 31 internal
boundaries at x_b(c) = 128c+124. Segments are strips of constant x; no
boundaries along y. 180-degree rotation maps c -> 31-c (diagnostic).

## Relation to the reused 128-px block grids (mechanics, frozen)
work/muse_1043skyflat grids: block column j spans science x [128j,
128j+127] (last block 120 px); 124 px of channel j + 4 px of channel j+1
(96.875% purity; boundary lies inside block j). Adjacent block-column
differences estimate channel steps diluted to ~94-97% (calibrated by the
planted tests). Sub-block shifted-grid controls are done at pixel level.
GRID SUPPORT (pre-freeze inventory): all 432 frames have nblocks >= 935
(median 1022) and nblocks_bright >= 374 (median 601.5), so 32-column
profiles are supported — the STOP condition does not apply.

## Question (frozen)
After masking sources in the L2 program-1043 exposures and removing each
detector-exposure's level and plane (skybg + skyslope terms, inherited via
the fractional post-plane residual f), are there reproducible
per-amplifier-segment LEVEL STEPS across the 31 internal readout-channel
boundaries of each WFI detector that are STABLE ACROSS THE THREE EPOCHS
E1/E2/E3 (2026-09-20..10-08 / 2026-10-14..11-06 / 2026-11-11..12-06) in the
detector frame — in F062 and F158? Within-date repeats are same-pointing
and cross-date tile returns are near-identical (1043skyflat record:
median displacement <=2.5 px within date, <=~1 px cross-date; roll_ref
NaN in the sibling index, no roll claim), so detector-frame attribution
rests on pointing/tile changes and epoch stability, and any sky-fixed
ambiguity at small roll change is a stated limit. Any step found is a
"candidate readout-segment level offset" instrument measurement; NO cause
is attributed. No astrophysical claim; UNKNOWN table empty by design.
A quantified null is an acceptable outcome.

## Sample (frozen; 100% Stage-A reuse, read-only)
The complete muse_1043skyflat frozen sample, reused READ-ONLY from
work/muse_1043skyflat (grids/ 432 npz: G, Gb, C, Cb 32x32; frames_new.csv;
sample.csv): 24 exposures (2 filters x 3 epochs x 2 dates x 2 repeats,
incl. E3 overlap-pointing picks; exptime 66.41188 s) x 18 detectors = 432
detector-exposures, all status OK / non-BADQ. Dates per filter (6):
E1 2026-09-20, 2026-10-08; E2 2026-10-14, 2026-11-06; E3 2026-11-11,
2026-12-06. Groups = 36 (1043, F062/F158, wfi01..18). No new L2 read at
Stage A. Frames inherit 1043skyflat's primary mask (bbox+2px all sources,
NO discs in primary; two 5-sigma clips; block valid iff usable >=1000 px)
and bright variant (discs mag<19 added), and its BADQ rules (none fired).
Epoch/date_slot tags are taken from frames_new.csv (epoch, date_slot).
Note stated: only F062/F158 of the 1043 filter set are in the reused
sample; other filters are out of scope (stated limit, as in 1043skyflat).
Frames loading: status OK, badq != BADQ, sorted (prog,filt,det,date,
start,exp) for the global frame index gfi = shuffle-seed index.

## Stage A estimator (frozen; kepgain_lib conventions, epoch stats added)
Per frame, exactly as muse_1043skyflat 03_analyze / muse_kepgain lib:
f = (G - plane OLS a+bx*u+by*v)/a, u=(128j+64-2043.5)/2043.5.
Column profile P(j) = mean of finite f[:,j]; column valid iff >=16 valid
blocks; frame usable on axis iff >=20/32 lines valid. Date profile = mean
of that date's usable frame profiles (2 frames per date here).
Per group (1043, filt, det), col axis unless stated:
- Used dates/epochs: dates with a usable frame; epoch of each date from
  frames_new. Cross-date-valid columns: valid on ALL used dates.
- OLS cubic in t=(j-15.5)/15.5 on the date-mean profile; L(j)=Pbar-cubic;
  per-date L_d with own cubic; PRIMARY steps SL(c)=L(c+1)-L(c), c=0..30;
  stepRMS_seg = RMS(SL); SE(c) = std over dates of per-date steps /
  sqrt(n_dates), ddof=1. Raw (no-cubic) steps secondary. Row-axis control
  identical on rows. Bright variant on Gb identical (incl. epoch stats).
- EPOCH step vectors: for each epoch e, SL_e from the mean of its date
  profiles over lines valid on all dates of e, own cubic (the kepgain
  subset-step machinery generalised to epoch subsets).
- EPOCH STABILITY (the epoch gate here, thresholds identical to kepgain
  gate 2): r_cross pairwise = Pearson(SL_E1,SL_E2), (E1,E3), (E2,E3) over
  common valid boundaries (>=8); r_cross_min = min available pair.
  r_within_e = Pearson(SL_date1, SL_date2) within epoch e (>=8);
  r_within_median = median over epochs. Both reported per group.
- Chronological split diagnostic (kepgain r_split generalised, REPORTED
  ungated): early = first ceil(n_dates/2)=3 dates, late = last 3; r_split
  = Pearson(SL_early, SL_late), shuffle distribution likewise.
- r_xdet: median Pearson(SL_this, SL_other det same filter), >=8 common.
  r_xfilt: Pearson(SL_this, SL_other filter same det), >=8 common.
- C1 shuffle: 20 realisations per measurable group; per realisation each
  frame's kept G permuted among kept positions (seed 20261214 + 1000*real
  + gfi — the realisation-index formula, M1 lesson), plane REFIT, f
  recomputed, IDENTICAL pipeline incl. epoch stats -> stepRMS_sh,
  r_cross_min_sh, r_within_median_sh, r_split_sh, rowStepRMS_sh,
  per-boundary sigma_sh(c). FP tally: realisations passing gate1, gate2a
  (>own p95 component counts), gate2b, joint gate1+gate2, reported.

## Stage A decision rules (frozen thresholds — identical numbers to kepgain)
MEASURABLE iff usable dates in ALL 3 epochs (>=1 date each; expected 2
each = 6) AND >=24 of 31 boundaries cross-date-valid.
A measurable group is STEP-PATTERN iff ALL:
  1. stepRMS_seg > 2 x median(stepRMS_seg_sh)
  2. EPOCH STABILITY: r_cross_min >= 0.5 AND r_cross_min > p95(r_cross_min_sh)
     AND r_within_median >= 0.5 AND r_within_median > p95(r_within_median_sh)
     [kepgain gate-2 thresholds applied to the two epoch-stability
     statistics of the 1043skyflat design; both must pass]
  3. stepRMS_seg >= 1.5 x rowStepRMS_seg
  4. bright variant MEASURABLE (same rule) AND stepRMS_seg_bright >=
     0.5 x stepRMS_seg AND r_cross_min_bright >= 0.5 AND
     r_within_median_bright >= 0.5
Classification: DETECTOR-SPECIFIC if r_cross_min - r_xdet >= 0.2;
FIELD-COMMON if r_xdet >= r_cross_min - 0.05; else ORIGIN-UNRESOLVED.
FILTER-COMMON flag if r_xfilt >= 0.5. Near-miss: passes 1+2+3, bright
unmeasurable -> fails gate 4, reported not finalist. Everything else is a
quantified limit. Leave-one-detector-out count range reported.
Per-boundary z(c)=SL(c)/SE(c) with sigma_sh(c) alongside, all groups.

## Stage A planted tests (frozen; identical pipeline)
Target = first MEASURABLE group in sorted (prog,filt,det) order (expected
1043 F062 wfi01). Plants added to f grids of ALL its dates (post-plane):
- A alternating +-2e-3: corr(recovered-baseline SL, expected) >= 0.9 AND
  RMS ratio in [0.5,2.0].
- B pedestal: delta(16)=4e-3 only. Same PASS rule.
- Null on F062 wfi07 if measurable else next group: differential RMS ~0.
Planted failure voids any STEP-PATTERN claim.

## Pilot (mechanics, BEFORE the census; PASS required)
Reproduce muse_1043skyflat's PUBLISHED statistics for 1043 F062 wfi01 from
the SAME grids with THEIR exact aggregation (fgrid; arcmin_map >=8-of-16;
per-epoch maps >=ceil(2/3) exposures; cross-epoch-valid pooled; copied
from 03_analyze aggregate_epoch/rms/pear): PASS iff
|A8_pooled - 12.475698848108996e-3| < 5e-5 (fractional) AND
|r_within_median - 0.4883025445617225| < 0.01 AND
|r_cross_min - (-0.2086333285890845)| < 0.01. Their values remain QUOTED,
not re-measured for any claim. Census does not start before PASS.

## Stage B pixel verification + fake boundaries (frozen)
Selection: all STEP-PATTERN groups capped at first 6 sorted (filt,det).
If NONE: targeted fallback (labelled NOT a census) = {F062 wfi01} UNION
{closest measurable group: most of gates 1/2/3 passed (count of the three
gate blocks), tie-break higher stepRMS/shuf_med, then sorted order},
capped at 2 groups. Plus planted-proof frame = first frame of the first
Stage-B group (sorted filt,det order).
Frames per group: per used date, the FIRST sample exposure of that date
in start order (6 frames; 2 per epoch). Per frame, detector frame only:
- HTTP range read L2 data/dq/dq2 (l3io.py copy; nothing retained), L4
  catalogue in memory from roman/public/1043/L4/<exp>_<det>_<filt>_cat.
- IDENTICAL muse_1043skyflat PRIMARY mask (02_measure.py verbatim:
  finite, dq==0 & dq2==0, catalogue bbox+2px for ALL sources, NO discs in
  primary, then two symmetric 5-sigma robust clipping passes).
- Exact per-channel medians (data x SB = 1e15/206264.806^2) over science
  x in [max(0,128c-4), min(4087,128c+123)], all rows; channel valid iff
  >=20,000 usable px. Plane a+bx*u_c on valid channel medians (by term
  absent); fractional f_pix; cubic in t -> L_pix; steps SL_pix;
  stepRMS_pix; date-mean over the group's 6 dates.
- Fine 4-px column-bin profile (bin median, valid >=500 px; plane on bin
  centres; fractional): g(c) = mean(fp[32c+31:32c+39]) -
  mean(fp[32c+23:32c+31]); gshift(c) same windows +64 px. Date-mean.
- Shifted grids D in {32,64}: EXACT masked-pixel medians over shifted
  ranges [128c'-4+D, 128c'+123+D]; same plane+cubic+steps (B1 mechanics).
- Rot90 row-segment grid -> stepRMS_rot90; rot180 diagnostic =
  Pearson(SL_pix(c), SL_pix(30-c)) on date-mean.
- Pixel epoch diagnostic (REPORTED ungated): epoch-mean SL_pix vectors
  (2 dates each) pairwise Pearson and their min, per Stage-B group.
Stage B gates — PIXEL-CONFIRMED-CHANNEL-PINNED iff ALL (kepgain numbers):
  1. corr(SL_pix date-mean, SL_grid date-mean) >= 0.5
  2. stepRMS_g >= 1.5 x stepRMS_gshift
  3. stepRMS_pix > 1.5 x stepRMS_rot90
  4. stepRMS_pix > 1.10 x stepRMS_fake64 (Delta=32 reported ungated with
     its predicted median degeneracy, B2 mechanics)
Planted pixel tests (planted-proof frame; a = plane_a_njy_as2 from the
1043skyflat frames CSV; DIFFERENTIAL planted-minus-baseline, B3):
- P1 alternating +-2e-3*a per TRUE channel: corr >= 0.9 AND ratio [0.5,2].
- P2 same alternating pinned to D=64 fake grid: TRUE pipeline stepRMS
  <= 0.25 x P1 planted stepRMS.
- P3 isolated step +4e-3*a channels>=16: SL_pix(15)/planted in [0.5,2],
  argmax boundary 15; fake64 SL(15) in [0.2,0.75]x planted; fake32
  reported ungated (predicted ~1.0).
Planted failure voids any PIXEL-CONFIRMED claim.

## Headline (frozen form)
If any PIXEL-CONFIRMED: per-group table, per-boundary SL±SE (+sigma_sh),
controls, 1043skyflat A8 values QUOTED (PR1484, not re-measured).
If none: quantified upper limits — per group stepRMS_seg with shuffle
floor, detection floor (2x shuffle median), median per-boundary SE, epoch
rs — plus Stage-B fallback labelled targeted. Quantified null acceptable.

## Controls summary (all mandatory)
C1 shuffle (per group, joint FP tally); shifted grids D=32/64 + gshift
(Stage B); rot90 both stages; rot180 orientation diagnostic; cross-detector
(r_xdet, LOO); cross-filter (r_xfilt, FILTER-COMMON flag); epoch splits
(r_cross pairs/min, r_within per epoch/median, chronological r_split
diagnostic); bright dilation (Gb); plants grid + pixel incl. specificity.

## Claim discipline (frozen)
Measured vs inferred separate; "candidate readout-segment level offset"
language; no hardware cause; 1043skyflat/kepgain/m13gain/deepgain/bulgegain
values quoted only. Latents: multi-date/multi-epoch aggregate, block
medians >=1000 px, two 5-sigma clips, bright variant; direct
preceding-exposure pairing NOT RUN (stated). Satellite trails not masked
(stated). Pointing/roll ambiguity stated (roll_ref NaN; near-identical
pointings within/cross date). No L3 pixels. Figures: generated on kurn,
copied to the synced tree and VIEWED by this agent via the image reader
before finishing (viewing is not compute); sizes verified <=150 KB.
Only F062/F158 measured; other 1043 filters NOT CHECKED (stated).

## Machine discipline (frozen — this brief's gate)
kurn ONLY, NO Mac compute (authoring/viewing on Mac only). 1 computing
worker. Gates: wait while 1-min load >= 40, NEVER start at >= 48
(run_gated.sh refuses >=40, exit 99, relaunch later; no sleep loops).
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR_NUM_THREADS=1 in shell AND
at top of every script before numpy import. No frame/catalogue retained
on disk. Retained footprint in work/muse_1043gain/ <= 2 GB (~30 MB exp.).

## Deliverables (frozen)
Scripts code/muse_1043gain/: 00_pilot.py, 01_census.py, 02_planted_grid.py,
03_pixel.py, 04_summary.py, 05_make_entry.py, gain1043_lib.py, l3io.py
(copy), run_all.sh, run_gated.sh, RULES.md. Outputs work/muse_1043gain/:
census.csv, step_store.npz, controls_summary.txt, census_report.txt,
planted_*, pixel_*, headline tables, figs (<=150 KB), HANDOFF.md.
Entry skydex/muse_1043gain/roman-commissioning-1043-amplifier-segment-
level-steps/ with claim:, reproduce: naming EVERY staged file,
images.figure (viewer figure), specific (1043,filt,det) identifiers,
batch_count omitted. Stage skydex/muse_1043gain/stage_muse_1043gain.sh:
<=95 files, <4 MB, <=500 KB/file, <=150 KB/image, if-grep-then-exit
leftover-path test proved by planted bad file in a scratch dry run under
my own folders; offline validator (skydex_repo/scripts/check_finding.py
--offline) exit 0 in scratch. Credit EXACTLY: discoverer "@pmcao, Anna
Cao, Alex Cao"; found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember
1.1 (AI agent)"; measured_by "@pmcao, Anna Cao and Alex Cao, with the
analysis carried out by Muse Ember 1.1 (AI agent) on the public products".
Progress lines appended to progress-muse.md at launch/stages/completion.
No git/PR/publishing by this agent.
