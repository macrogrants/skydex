# muse_1061gain - per-amplifier readout-segment level-step census, program 1061
# (single night, 5 filters x 9 pointings) - FROZEN RULES

Frozen 2026-12-14T15:56Z (UTC, kurn clock), BEFORE any segment-step,
profile, or level-offset statistic was computed for this search.

## What had been done at freeze time (honest inventory)
Read: AGENTS_COMMON.md, PLAN_BACKGROUND.md, progress-muse.md tail
(incl. muse_deepgain/muse_bulgegain/muse_kepgain/muse_m13gain COMPLETE
lines), muse_kepgain RULES.md + HANDOFF.md + all scripts (method
template; brief directs gates/geometry identical to kepgain),
muse_m13gain RULES.md + HANDOFF.md (multi-filter adaptations),
muse_1061skyflat RULES.md + HANDOFF.md + 02_measure.py mask +
03_analyze.py aggregation (this field 1061 sample whose grids this
search reuses read-only). Novelty gate below. Data access before
freeze: CSV metadata only (work/muse_1061skyflat frames_new.csv:
810 rows all OK, badq all empty, nblocks G min 653 median 873,
Gb min 312 median 587; 5 filters x 9 pointings P01..P09 x 18 det);
grid SUPPORT counts only (finite blocks per column >=16 per frame;
cross-pointing-valid boundaries per group: G measurable-range
82/90 groups with >=24 boundaries, median 31; Gb 0/90 groups,
median 0 boundaries, max 19 - the bright variant collapses under
the all-9-pointings intersection in this crowded field, exactly as
muse_1061skyflat recorded for its arcmin gate 3). NO profile, step,
boundary value, plane or any analysis statistic was computed or
viewed. Load 6.18 at freeze. No pixel data read before freeze.

## Novelty gate (checked first, 2026-12-14) - PASS, duplicate stop NOT triggered
Distinct observable: per-amplifier-segment STEP DISCONTINUITIES /
relative segment level offsets across readout-channel boundaries,
per (filter,detector), from masked-sky post-plane residuals in
program 1061, repeating across the 9 pointing steps of the single
night - NOT whole-detector patterns, not noise, not star sensitivity.
- muse_kepgain (COMPLETE 2026-12-14T15:42Z, Kepler tile 1087 F146),
  muse_m13gain (COMPLETE, M13 1055), muse_deepgain (COMPLETE, deep
  1049/1062/1084), muse_bulgegain (COMPLETE, bulge 1054): the SAME
  observable type in DISJOINT fields; mine is the 1061 remainder,
  NOT re-measured or extended.
- muse_1061skyflat (THIS field, draft queued GATE-BATCH): whole-
  detector 2D arcmin post-plane patterns over the same grids
  (56 measurable maps by its >=40-bin rule, 0 REPRODUCIBLE-PATTERN,
  median A8 3.71e-3 vs shuffle 2.59e-3, gate singles amplitude 5 /
  reproducibility 16 / dilation 0 because Gb is unmeasurable in
  all 56). Those values are QUOTED here, never re-measured. Its
  grids are reused read-only.
- muse_1061readnoise / other muse_1061* agents: noise bands ("never
  amplifiers"), persistence, cosmic, hot pixels, bright-flux,
  colvar, ebls, orphan, varnative, widebin, psfspatial, alert4,
  crosstalk (electrical ghost coefficients using the 32-output
  geometry; pair coupling, not level steps). None measures segment
  level steps in 1061.
- muse_skyflat PR1428 (deep fields), muse_skyslope (plane terms),
  muse_skybg (scalar levels), muse_starflat PR1076 (multiplicative
  star maps): distinct observables.
- Skydex index (work/skydex_index, commit 6811e07d 2026-12-14T15:04Z,
  1003 findings): --program 1061 returns 22 entries, all catalogue/
  galaxy/cluster/WD/transient topics, none instrument segment steps.
  Findings-corpus grep amplifier/segment-step/channel-step: only
  unrelated code text (transient diffpipe row/channel median code,
  a detector-systematics compendium entry stating no amplifier
  mapping is claimed, a Mosaic-II amplifier download label).
- Whole-tree targeted greps (2026-12-14): readout-segment /
  segment-step terms only in the four COMPLETE gain siblings above.
If the coordinator judges this duplicative, the STOP rule applies.

## Sourced segment geometry (recorded BEFORE any statistic; no invention)
- Source 1 (pipeline source): work/transients2/inj/romancal_1.2.0_src/
  romancal/refpix/_data.py - Const.REF=4, CHAN_WIDTH=128 ("the number
  of columns in a channel (detector amplifier)"), N_DETECT_CHAN=32.
- Source 2 (L2 product audit, work/muse_readnoise/audit.log):
  border_ref_pix_left [nread,4096,4]; amp33 [nread,4096,128].
- Source 3 (project precedent): code/transients2/d1062_shape.py and
  code/muse_kepcrosstalk/16_make_entry.py ("32 outputs of 128 columns,
  raw column = science column + 4, output c=(x+4)//128") and this
  field code/muse_1061crosstalk/RULES.md (32 readout outputs).
FROZEN: channel c = science x [128c-4, 128c+123] (c=0..31); 31
internal boundaries at x=128c+124, c=0..30; no boundaries along y.
180-degree rotation maps channel c onto 31-c (diagnostic below).

## Reused grids (mechanics, frozen)
work/muse_1061skyflat grids (810 npz: G, Gb, C, Cb 32x32 per
det-exposure; frames_new.csv with pointing label P01..P09 in the
date column). Block column j = science x [128j,128j+127] contains
124 px of channel j + 4 px of channel j+1 (96.875% purity), as in
muse_kepgain. Grid support (pre-freeze inventory, above): G supports
segment profiles in 82/90 groups; Gb supports none at the frozen
>=24-boundary measurability - recorded now, gate 4 handling below.

## Question (frozen; single-night design stated)
After masking sources in the L2 program-1061 exposures and removing
each detector-exposure level+plane (fractional post-plane residual
f), are there reproducible per-amplifier-segment LEVEL STEPS across
the 31 internal boundaries of each detector - steps repeating across
pointing steps in the detector frame? Single night 2026-10-26/27
UTC, roll span 0.182 deg: the epoch-split IS the pointing-split
(early P01..P05 vs late P06..P09, stated everywhere); there is no
cross-night/cross-epoch test, and a night-long detector-frame drift
cannot be separated from a static segment pattern (stated limit).
Pointings step 205 arcsec, so sky content shifts ~46% of a detector
width between pointings while the detector does not move.
Any step found is a "candidate readout-segment level offset"
measurement; no hardware cause attributed. No astrophysical claim;
UNKNOWN-OBJECTS empty by design.

## Sample (frozen; 100% Stage-A reuse, read-only)
Complete muse_1061skyflat frozen sample: 45 exposures (5 filters x
9 pointings, second exposure per pointing group), 810
detector-exposures, all 18 detectors, all OK/non-BADQ. Groups =
90 (1061, filter, detector). No new L2 read at Stage A; nothing
under work/muse_1061skyflat is written.

## Stage A estimator (frozen; muse_kepgain estimator verbatim, units=pointings)
Per frame: f = (G - plane)/a with plane OLS on kept G blocks,
u=(128j+64-2043.5)/2043.5 (identical to muse_1061skyflat fgrid).
Column profile P(j)=mean finite f[:,j]; column valid iff >=16 of
32 blocks; frame usable on axis iff >=20 valid lines; pointing
profile = mean of usable frames (1 per pointing in this sample).
Per group: cross-pointing-valid columns = valid on ALL used
pointings; cubic OLS in t=(j-15.5)/15.5 on the pointing-mean
profile; L(j)=Pbar-cubic; PRIMARY SL(c)=L(c+1)-L(c), c=0..30;
stepRMS_seg=RMS(SL); SE(c)=std over pointings of per-pointing
steps / sqrt(n_pointings); raw steps Sbar (no cubic) reported;
row-axis identical pipeline = no-boundary control; bright variant
on Gb identical pipeline. Visit split: early = first ceil(9/2)=5
pointings P01..P05, late = P06..P09 (own cubic/validity each);
r_split=Pearson(SL_early,SL_late), >=8 common boundaries required.
r_adj diagnostic (reported, ungated): median Pearson between
consecutive-pointing SL vectors. r_xdet = median Pearson vs other
detectors same filter; r_xfilt = median Pearson vs other filters
same detector (both now applicable, multi-filter field).
C1 shuffle: 20 realisations; per frame permute kept G values among
kept positions (seed 20261214 + 1000*realisation + global frame
index), plane REFIT, identical pipeline -> stepRMS_seg_sh,
r_split_sh, rowStepRMS_seg_sh, sigma_sh(c).

## Stage A decision rules (frozen thresholds - identical to muse_kepgain)
MEASURABLE iff n_pointings>=2 AND >=24/31 boundaries
cross-pointing-valid. STEP-PATTERN iff ALL:
 1. stepRMS_seg > 2 x median(stepRMS_seg_sh)
 2. r_split >= 0.5 AND r_split > p95(r_split_sh)
 3. stepRMS_seg >= 1.5 x rowStepRMS_seg
 4. stepRMS_seg_bright >= 0.5 x stepRMS_seg AND r_split_bright>=0.5
Classification: DETECTOR-SPECIFIC if r_split-r_xdet>=0.2;
FIELD-COMMON if r_xdet>=r_split-0.05; else ORIGIN-UNRESOLVED.
FILTER-COMMON flag if r_xfilt>=0.5. Near-miss discipline (frozen,
as kepgain/deepgain): passing 1+2+3 with bright variant
UNMEASURABLE fails gate 4 and is a near-miss, not a finalist.
Pre-freeze inventory predicts this for every group (Gb support
0/90); the rule is NOT relaxed. Leave-one-detector-out (C6) on
the STEP-PATTERN count reported. z(c)=SL(c)/SE(c) with sigma_sh
alongside for every measurable group.

## Stage A planted tests (frozen; identical pipeline)
Target: first MEASURABLE group in sorted (prog,filt,det) order.
Plant A alternating delta(j)=2e-3*(-1)^j on all pointings:
PASS iff corr(recovered SL-baseline, expected)>=0.9 AND RMS ratio
in [0.5,2]. Plant B pedestal delta(16)=4e-3: same rule. Null plant
delta=0 on F062 wfi07 if measurable else next group after target:
differential RMS reported (~0). Planted failure voids claims.

## Pilot (mechanics, BEFORE census; PASS required)
Reproduce muse_1061skyflat PUBLISHED statistics for F062 wfi06
from the same stored grids with THEIR exact aggregation (>=8 of
16 sub-blocks per arcmin bin, cross-pointing-valid on ALL 9
pointings, pointing-mean map, early P01..P05 vs late P06..P09):
published A8=5.498501606715531e-3, r_split=0.7446176898298079
(maps_summary.csv). PASS iff |dA8|<5e-5 AND |dr_split|<0.01.
Their values remain QUOTED; bit-level mechanics check only.

## Stage B pixel verification + fake boundaries (frozen; kepgain machinery)
Selection frozen now: all STEP-PATTERN groups capped at first 6
in sorted (filt,det) order (excess reported). If NONE: targeted
fallback = the measurable group with the largest stepRMS_seg /
median(stepRMS_seg_sh) ratio (ties: sorted (filt,det) order),
labelled targeted fallback, NOT a census; if no group is
measurable, Stage B is skipped and stated. Planted-proof frame:
first frame (P01 chronologically first) of the first Stage-B group.
Frames per group: the sample exposure of each used pointing
(9 frames), L2 range read in-memory only (nothing retained), L4
catalogue in memory, IDENTICAL muse_1061skyflat frozen mask
(02_measure.py: finite, dq==0 & dq2==0; discs AB<17:20, <18:12,
<19:8, <20:5, <21:3, <22:2, <24:1.2, else 0.8 arcsec UNION bbox+2px
for every source; two symmetric 5-sigma robust clips).
Exact per-channel medians (G-units, data x SB=1e15/206264.806^2)
over x in [max(0,128c-4), min(4087,128c+123)], valid iff >=20000
usable px; plane a+bx*u_c on channel centres; cubic removal;
SL_pix steps; pointing-mean vectors. Fine 4-px bin profile (bin
median >=500px, plane a+bx*u): g(c)=mean(fp[32c+31:32c+39]) -
mean(fp[32c+23:32c+31]); gshift(c) same windows +64px. Shifted
fake grids D in {32,64}: exact masked medians over
[128c-4+D,128c+123+D]. rot90: row-range medians. r_rot180 =
Pearson(SL_pix(c), SL_pix(30-c)) diagnostic.
PIXEL-CONFIRMED-CHANNEL-PINNED iff ALL:
 1. corr(SL_pix mean, SL_grid mean) >= 0.5
 2. stepRMS_g >= 1.5 x stepRMS_gshift
 3. stepRMS_pix > 1.5 x stepRMS_rot90
 4. stepRMS_pix > 1.10 x stepRMS_fake64 (Delta=32 reported ungated:
    predicted median degeneracy, kepgain Amendment B2 adopted)
Plants P1/P2/P3 differential on planted-proof frame (a from
frames plane_a_njy_as2): P1 alternating +-2e-3 per true channel:
corr>=0.9 and stepRMS ratio [0.5,2]. P2 same pinned to D=64 fake
grid: true-geometry stepRMS <=0.25 x P1 planted. P3 isolated step
4e-3 channels>=16: SL_pix(15)/planted in [0.5,2], argmax=15,
fake64 SL(15) in [0.2,0.75] (predicted 0.5), fake32 reported.
Planted failure voids PIXEL-CONFIRMED claims.

## Headline (frozen form)
Per-group verdict/sensitivity table (stepRMS, shuffle floor,
2x detection floor, median SE, gates, classification) or, for any
PIXEL-CONFIRMED group, per-boundary SL(c)+-SE(c) with sigma_sh.
Quantified null acceptable. muse_1061skyflat values QUOTED only.

## Controls summary (all mandatory)
C1 shuffle; fake boundaries D=32/64 + gshift + rot90; rot180
diagnostic; detector-split (r_xdet, leave-one-detector-out);
filter-split (r_xfilt, FILTER-COMMON flag); pointing-split
(r_split = P01-P05 vs P06-P09 exactly, the epoch-split equivalent
for this single night, stated) + r_adj + per-pointing vectors;
bright-mask dilation (Gb); planted grid+pixel incl. specificity.

## Claim discipline (frozen)
Measured vs inferred separate; "candidate readout-segment level
offset" language; no hardware cause; 1061skyflat values quoted
only. Latents: multi-pointing aggregate, block medians >=1000px,
two 5-sigma clips, bright variant; direct preceding-exposure
pairing NOT RUN (no single-pointing feature claimed; stated).
Satellites not explicitly masked (stated). No L3 coadds. Agent is
text-only: figures generated, verified by size+numeric tables,
NEVER viewed; coordinator views via scp.

## Machine discipline (frozen brief gates)
All compute on kurn only (NO Mac compute). 1 computing worker.
Start a compute step only while 1-min load < 40; NEVER start at
>=48; if load stays >=40 the current batch finishes and nothing
new starts; a step that cannot start exits 99 for relaunch (no
sleep loops). nice -n 19 ionice -c3; thread vars =1 in shell AND
at top of every script before numpy import. No frame retained;
work/muse_1061gain/ <= 2 GB (expected <60 MB).

## Deliverables (frozen)
code/muse_1061gain/: RULES.md, 00_pilot.py, 01_census.py,
02_planted_grid.py, 03_pixel.py, 04_summary.py, 05_make_entry.py,
gain1061_lib.py, l3io.py (copy), run_all.sh, run_gated.sh.
work/muse_1061gain/: census.csv, step_store.npz, reports, planted
tables, pixel tables, headline_limits.txt, figs (<=150KB), HANDOFF.
skydex/muse_1061gain/ entry roman-commissioning-1061-readout-
segment-level-steps/ with claim:, reproduce: naming EVERY staged
file, images.figure (viewer figure), specific identifiers
((filt,det[,boundary]) groups), batch_count omitted. Stage script
<=95 files, <4MB, <=500KB/file, <=150KB/image, if-grep-then-exit
leftover-path test proved by planted bad file in scratch dry run;
offline validator exit 0 in scratch copy. Credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao
and Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by
"@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
Muse Ember 1.1 (AI agent) on the public products". No git/PR.
