# muse_eclipticgain — per-amplifier readout-segment level-step census, ecliptic fields 1020/1083 — FROZEN RULES

Frozen 2026-12-14T15:57Z (UTC, kurn clock), BEFORE any segment-step,
profile, or level-offset statistic was computed for this search.

## What had been done at freeze time (honest inventory)
Read: AGENTS_COMMON.md, PLAN_BACKGROUND.md, progress-muse.md tail
(incl. muse_eclipticskyflat completion, muse_kepgain/muse_m13gain
COMPLETE lines, Wave-38 launch of this agent); read in full:
muse_kepgain RULES.md (method template, gates adopted verbatim),
muse_m13gain RULES.md (multi-filter/group adaptation precedent),
muse_eclipticskyflat RULES.md + HANDOFF.md + 02_measure.py mask +
03_analyze.py aggregation (this field's published sky-flat, whose
grids this search reuses read-only if present — they ARE present:
1152 grid files). Data access before freeze: file listings and CSV
metadata only (work/muse_eclipticskyflat frames_new.csv: 1152 rows,
1151 OK non-BADQ + 1 BADQ; per texp_class nblocks medians T120 820,
T307 860, T294 689, nblocks_bright medians 450/558/267; unit counts
per group 3 (216 groups) or 4 (126 groups); one npz KEYS/SHAPES check
is NOT claimed — grid file names/counts only). Published
muse_eclipticskyflat maps_summary.csv values were read for the pilot
target and the Stage-B fallback ranking (their published A8/r_split,
quoted below; no new statistic computed). Load 5.37, disk checked at
freeze. No pixel data read from the network before freeze.

## Novelty gate (checked first, 2026-12-14) — PASS, duplicate stop NOT triggered
- muse_eclipticskyflat (this field 1020/1083, COMPLETE local limits,
  0/188 reproducible): post-plane 2D residual PATTERNS per
  (prog,texp,filt,det) at 8x8-arcmin bins; no channel/segment concept;
  its 27 near-passes fail only the frozen bright-dilation gate
  (bright bins median 1-4/64). Detector-level priors QUOTED here,
  never re-measured. Its grids are reused read-only at Stage A.
- muse_kepgain (1087 F146, COMPLETE quantified null 0/18) and
  muse_m13gain (1055, COMPLETE; 1 grid candidate not pixel-confirmed)
  and muse_deepgain (1049/1062/1084) + muse_bulgegain (1054): the SAME
  observable type in DISJOINT fields; per brief their gates/estimator
  are adopted verbatim; their results are QUOTED, never recounted.
- muse_eclipticreadnoise (published): pixel noise sigma / lag
  correlations in spatial bands; no per-amplifier level offsets.
- muse_eclipticcrosstalk: electrical ghost coefficients between
  channels from saturated aggressors; geometry source only, never
  level steps. Other ecliptic agents (persistence, cosmic, hotpix,
  nonlin, bf, brightflux, flare, orphan, psfspatial, var, pm, movers,
  nss, agn, 213, widebin): different observables (checked via RULES
  greps; their "segment" hits are strip/exposure segments).
- Skydex findings corpus grep (2026-12-14): segment-step /
  per-amplifier / amplifier-segment / channel-step / segment-level
  terms: ZERO finding .md hits. This field's "ecliptic sky-flat"
  entry (PR-batched per progress log) measures arcmin patterns only.
If the coordinator judges this duplicative, the STOP rule applies.

## Sourced segment geometry (recorded BEFORE any statistic; no invention)
Identical to muse_kepgain/muse_m13gain frozen geometry:
- Source 1 (pipeline source): work/transients2/inj/romancal_1.2.0_src/
  romancal/refpix/_data.py — Const.REF=4, CHAN_WIDTH=128 ("columns in
  a channel (detector amplifier)"), N_DETECT_CHAN=32, N_COLUMNS=4096;
  channel c occupies RAW columns [128c,128c+127].
- Source 2 (on-disk audit, work/muse_readnoise/audit.log):
  border_ref_pix_left [nread,4096,4], amp33 [nread,4096,128], cal
  science arrays 4088x4088.
- Source 3 (project precedent): code/transients2/d1062_shape.py and
  the crosstalk family incl. code/muse_eclipticcrosstalk/RULES.md:
  science x in [128c-4,128c+123] for channel c.
FROZEN: channel c = science columns [128c-4,128c+123] (c=0..31);
31 internal boundaries at x_b(c)=128c+124 (c=0..30). Strips of
constant x; no boundaries along y. 180-deg rotation maps c->31-c.
Relation to the reused 128-px block grids (muse_eclipticskyflat):
block column j spans [128j,128j+127] (last 120 px): 124 px of channel
j + 4 px of channel j+1 (96.875% purity); adjacent block-column
differences estimate channel steps diluted ~94-97% (exact calibration
from planted tests). Sub-block shifted controls impossible on grids;
done at pixel level (Stage B).

## Question (frozen)
After masking sources in the L2 ecliptic exposures and removing each
detector-exposure's level and plane (fractional post-plane residual
f, inherited from the muse_eclipticskyflat grids), are there
reproducible per-amplifier-segment LEVEL STEPS across the 31 internal
readout-channel boundaries of each WFI detector — steps repeating
across independent UNITS in the detector frame — per
(program, exposure-time class, filter, detector) in 1020/1083?
Exposure-time classes are NEVER pooled in any primary statistic:
P1020_T307 (306.75962 s, 4 epochs 2026-09-15/10-24/10-25/11-01),
P1020_T120 (120.17387 s, single date 2026-11-29, 3 strip units),
P1083_T294 (294.10974 s, single date 2026-10-08, 3 strip units).
Cross-epoch reproducibility is claimable ONLY for T307; T120/T294
results are strip-position reproducibility on one date, stated in
every table/entry line, never upgraded. A step found is reported as
an instrument/product measurement ("candidate readout-segment level
offset"); NO hardware cause attributed. UNKNOWN-OBJECTS empty.

## Sample (frozen; 100% Stage-A reuse, read-only)
The complete muse_eclipticskyflat frozen sample, reused READ-ONLY
from work/muse_eclipticskyflat (grids/ 1152 npz [G,Gb,C,Cb 32x32];
frames_new.csv; sample.csv): 64 exposures (T307 28 = 7 filt x 4
epochs; T120 21 = 7x3 strip units; T294 15 = 5x3 strip units)
x 18 detectors = 1152 detector-exposures (1151 OK non-BADQ grids,
1 BADQ excluded by their status). Groups = 342 (prog, texp_class,
filt, det): T307 126, T120 126, T294 90. Units per group: T307 4
epoch units; T120/T294 3 strip units (unit_id ordering as stored).
No new L2 read at Stage A. No file under
work/muse_eclipticskyflat is written. 1083 stare excluded (inherited
frozen sample; confounded single pointing, stated). Frames loading
rule (frozen, from eclipticskyflat 03_analyze): status=="OK", badq
not "BADQ" (their 1 BADQ frame dropped; its group loses one unit —
reported, not patched). Global frame index gfi assigned sorted by
(prog, texp_class, filt, det, unit_id, exp) for shuffle seeds.

## Stage A estimator (frozen; kepgain pipeline verbatim, unit-keyed)
Per frame, exactly muse_eclipticskyflat 03_analyze conventions:
- f grid: plane OLS on kept (finite) G blocks, u=(128j+64-2043.5)/
  2043.5 by column j, v likewise; f=(G-(a+bx*u+by*v))/a.
- Column profile P(j)=mean of finite f[:,j]; column valid iff >=16
  of 32 valid blocks. Row profile R(i) likewise (control axis).
- Frame used for an axis iff >=20 of 32 lines valid. Unit profile =
  mean of that unit's usable frame profiles (1 frame per unit here).
Per group (prog, texp_class, filt, det), col axis unless stated:
- Used units: units with a usable frame. Cross-unit-valid columns:
  valid on ALL used units.
- Smooth model: OLS cubic in t=(j-15.5)/15.5 over cross-unit-valid
  columns of the unit-mean profile.
- Segment offsets L(j)=Pbar(j)-cubic(j); per-unit L_u (own cubic).
- PRIMARY: SL(c)=L(c+1)-L(c), c=0..30, both columns cross-unit-valid.
  stepRMS_seg=RMS(SL). Per-boundary SE(c)=std over units of
  (L_u(c+1)-L_u(c))/sqrt(n_units), ddof=1 (n_units>=2).
- Secondary raw steps (no cubic) -> stepRMS_raw. Row-axis identical
  -> rowStepRMS_seg (no-boundary control).
- Bright variant on Gb (eclipticskyflat bright mask: disc radii x2
  for AB<19) -> stepRMS_seg_bright, r_split_bright.
- Visit split: units in stored order; early=first ceil(n/2), late=
  rest; per-half L (own cubic/validity); r_split=Pearson(SL_early,
  SL_late), >=8 common boundaries. T307: 2-vs-2 epochs (cross-epoch).
  T120/T294: 2-vs-1 strip positions (single date; labelled as such).
- r_xdet: median Pearson(SL_this, SL_other det) over other detectors
  same (prog,texp_class,filt), >=8 common. r_xfilt likewise over
  other filters same (prog,texp_class,det). Never across texp classes.
- C1 block-shuffle null: 20 realisations; per realisation each
  frame's kept G values permuted among kept positions (seed
  20261214 + 1000*realisation + gfi), plane REFIT, f recomputed,
  IDENTICAL pipeline -> stepRMS_seg_sh, r_split_sh, rowStepRMS_sh,
  sigma_sh(c). Reported median/p95 vs real; shuffle false-positive
  tally for gate1, gate2 and joint gate1+2 on shuffled realisations.

## Stage A decision rules (frozen — identical thresholds to muse_kepgain)
Group MEASURABLE iff n_units>=2 AND >=24 of 31 boundaries
cross-unit-valid. A measurable group is STEP-PATTERN iff ALL:
  1. stepRMS_seg > 2 x median(stepRMS_seg_sh)
  2. r_split >= 0.5 AND r_split > p95(r_split_sh)
  3. stepRMS_seg >= 1.5 x rowStepRMS_seg
  4. bright variant MEASURABLE AND stepRMS_seg_bright >= 0.5 x
     stepRMS_seg AND r_split_bright >= 0.5
Classification: DETECTOR-SPECIFIC if r_split-r_xdet>=0.2; FIELD-COMMON
if r_xdet>=r_split-0.05; else ORIGIN-UNRESOLVED. FILTER-COMMON flag
if r_xfilt>=0.5 (reported, not a gate; within texp class only).
Near-miss discipline (kepgain): passes gates 1+2+3 but bright
variant unmeasurable -> near-miss, NOT a finalist. Everything else:
quantified null per group (amplitude, shuffle floor, r_split, SEs).
Leave-one-detector-out (C6): STEP-PATTERN count dropping each
detector; range reported. Per-boundary z(c)=SL(c)/SE(c) with
sigma_sh(c) alongside; pooled |SL/sigma_sh| quartiles vs shuffle.

## Stage A planted tests (frozen; identical pipeline)
Target: first MEASURABLE group in sorted (prog,texp_class,filt,det)
order. Plants added to f grids of ALL its units (post-plane,
pre-profile), amplitudes identical to muse_kepgain:
- Plant A: delta(j)=2e-3 x (-1)^j. Expected steps +-4e-3 alternating.
  PASS iff corr(recovered-expected differential SL)>=0.9 AND RMS
  ratio in [0.5,2.0].
- Plant B: delta(16)=4e-3 else 0. Expected +4e-3 at boundary 15,
  -4e-3 at 16. Same PASS rule.
- Null plant: delta=0 on the NEXT measurable group in sorted order;
  differential RMS ~0 by construction (reported).
Planted failure voids any STEP-PATTERN claim.

## Pilot (mechanics, BEFORE the census; PASS required to proceed)
Reproduce muse_eclipticskyflat's PUBLISHED frozen statistics for
their first measurable group (1020, P1020_T120, F062, wfi01: A8
10.659873e-3, r_split 0.955605, 52/64 cross-valid bins in their
maps_summary.csv) from the SAME stored grids with THEIR exact
aggregation (fgrid; arcmin_map >=8-of-16; cross-unit-valid = valid
on ALL units; split ceil(3/2)=2 vs 1; RMS over >=8 bins). PASS iff
|A8_recomputed-10.659873e-3|<5e-5 AND |r_split-0.955605|<0.01.
Their values remain QUOTED, not re-measured for any claim.

## Stage B pixel-level verification + fake boundaries (frozen)
Selection (frozen BEFORE Stage A runs): all STEP-PATTERN groups,
capped at first 6 in sorted (prog,texp_class,filt,det) order (excess
reported). If NONE: targeted fallback = the top muse_eclipticskyflat
near-pass group by their published A8/A8_shuffle_med ratio
(1020, P1020_T120, F062, wfi18; ratio 3.276; their numbers, never
re-measured here) if measurable in this census, else the first
measurable group; labelled targeted fallback (NOT a census). Plus
one planted-proof frame: first unit frame of the first Stage-B group.
Frames per group: the (single) sample exposure of each used unit
(4 for T307 groups, 3 for strip groups), detector frame only.
Per frame: HTTP range read L2 data/dq/dq2 (l3io.py copy, in memory),
L4 catalogue in memory from roman/public/<prog>/L4/<exp>_<det>_<filt
lower>_cat.parquet. IDENTICAL frozen mask (copied from
muse_eclipticskyflat 02_measure.py): finite, dq==0 & dq2==0,
catalogue mask = discs (AB<17:20, <18:12, <19:8, <20:5, <21:3,
<22:2, <24:1.2, else 0.8 arcsec) UNION bbox+2px all sources; then
two symmetric 5-sigma robust clipping passes.
- Exact per-channel medians M(c) (G-units data x 1e15/206264.806^2)
  over x in [max(0,128c-4),min(4087,128c+123)], all rows; valid iff
  >=20,000 usable px. Plane a+bx*u_c on channel medians (u_c from
  actual clipped-range centres); fractional; cubic removal ->
  L_pix(c); SL_pix; stepRMS_pix; unit-mean over the group's units.
- Fine 4-px column-bin profile (bin median, valid >=500 px; plane
  a+bx*u): g(c)=mean(fp[32c+31:32c+39])-mean(fp[32c+23:32c+31]);
  gshift(c) both windows +64 px. Unit-mean; stepRMS_g/gshift.
- Shifted grids D in {32,64}: exact medians over [128c-4+D,
  128c+123+D]; same pipeline -> stepRMS_fake32/64 (D=32 median-
  degenerate for piecewise-constant patterns: reported ungated).
- rot90 = row-strip medians -> stepRMS_rot90 (no real boundaries);
  rot180 diagnostic r_rot180=Pearson(SL_pix(c),SL_pix(30-c)).
Stage B gates — PIXEL-CONFIRMED-CHANNEL-PINNED iff ALL:
  1. corr(SL_pix unit-mean, SL_grid unit-mean) >= 0.5
  2. stepRMS_g >= 1.5 x stepRMS_gshift
  3. stepRMS_pix > 1.5 x stepRMS_rot90
  4. stepRMS_pix > 1.10 x stepRMS_fake64
Stage B plants (planted-proof frame; differential vs same-frame
unplanted baseline, same mask; amplitudes fraction x a, a = frame's
plane_a_njy_as2 from eclipticskyflat frames_new.csv):
- P1 alternating +-2e-3xa per true channel: corr>=0.9 AND stepRMS
  ratio in [0.5,2.0].
- P2 same alternating pinned to D=64 fake grid: TRUE pipeline
  stepRMS <= 0.25 x P1 planted stepRMS.
- P3 channels c>=16 get +4e-3xa: SL_pix(15) in [0.5,2.0]x planted AND
  argmax|SL|=15; D=64 SL(15) in [0.2,0.75]x (predicted 0.5); D=32
  reported ungated (predicted ~1.0).
Planted failure voids any PIXEL-CONFIRMED claim.

## Headline (frozen form)
Per-texp_class (never pooled): measurable/STEP-PATTERN counts, median
stepRMS vs shuffle floor, median r_split vs p95, per-boundary SE.
If any PIXEL-CONFIRMED: per-group table SL(c)+-SE(c) (sigma_sh),
stepRMS, max step/boundary, classification, all controls, and
muse_eclipticskyflat A8 values QUOTED for the same groups. If none:
quantified upper limits per texp class (stepRMS with shuffle floor,
detection floor 2x shuffle median, median per-boundary SE) plus
Stage-B fallback labelled targeted. Strip-class verdicts never
described as cross-epoch. Quantified null acceptable.

## Controls summary (all mandatory, all computed)
C1 shuffle (20 realisations/group; FP tally gates 1/2/joint);
fake boundaries D=32/64 + gshift + rot90 (both stages); rot180;
r_xdet / r_xfilt (within texp class); leave-one-detector-out;
visit split (r_split; per-unit vectors for finalists); bright-mask
dilation (Gb); planted recovery grid+pixel incl. fake specificity.

## Claim discipline (frozen)
Measured vs inferred separate; "candidate readout-segment level
offset" language; no hardware cause; eclipticskyflat values quoted
only; latents: multi-unit aggregate bounded by block medians
(>=1000 px), two 5-sigma clips, bright variant; direct
preceding-exposure latent pairing NOT RUN (no single-unit feature
claimed; muse_eclipticpersistence scope). Satellite trails not
explicitly masked (stated limitation). No L3 pixels. Figures:
generated on kurn; this agent views them (stated with sizes) —
deviation from kepgain text-only wording recorded here BEFORE
measurement, per brief requirement to view figs.

## Machine discipline (frozen; per brief)
1 computing worker, kurn only, NO Mac compute. Gates: start a
compute step only while 1-min load < 40; NEVER start at >= 48
(run_gated.sh exits 99 at >=40, relaunched later; no sleep loops).
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR_NUM_THREADS=1 in
shell AND top of every script before numpy import; verify no own
process >~100% CPU after launch. Downloads count as workers.
Nothing retained but grids/tables (Stage B in-memory); retained
footprint work/muse_eclipticgain/ <= 2 GB.

## Deliverables (frozen)
Scripts code/muse_eclipticgain/: 00_pilot.py, 01_census.py,
02_planted_grid.py, 03_pixel.py, 04_summary.py, 05_make_entry.py,
eclipticgain_lib.py, l3io.py (copy), run_all.sh, run_gated.sh,
RULES.md. Outputs work/muse_eclipticgain/: pilot_report.txt,
census.csv, step_store.npz, controls_summary.txt, census_report.txt,
planted_grid/pixel reports, headline tables, figs (<=150 KB each),
HANDOFF.md. Draft skydex/muse_eclipticgain/roman-commissioning-
ecliptic-readout-segment-level-steps/ with claim:, reproduce:
naming EVERY staged file, images.figure, specific identifiers
((prog,texp,filt,det) groups), batch_count omitted. Stage script:
<=95 files, <4 MB, <=500 KB/file, <=150 KB/image, if-grep-then-exit
leftover-path test proved by planted bad file in scratch dry run;
offline validator exit 0 in scratch copy. Credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao
and Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by
"@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
Muse Ember 1.1 (AI agent) on the public products". Progress lines
to progress-muse.md per stage. No git/PR/publishing by this agent.
