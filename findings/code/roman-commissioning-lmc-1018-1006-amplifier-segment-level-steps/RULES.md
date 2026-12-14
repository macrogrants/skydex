# muse_lmcgain — per-amplifier readout-segment level-step census, LMC programs 1018 + 1006 — FROZEN RULES

Frozen 2026-12-14 (kurn clock, recorded at scp time in HANDOFF), BEFORE any
segment-step, profile, or level-offset statistic was computed for this search.

## What had been done at freeze time (honest inventory)
Read on kurn (project root): AGENTS_COMMON.md, PLAN_BACKGROUND.md,
progress-muse.md tail (through the 2026-12-14 muse_kepgain COMPLETE and
muse_m13gain COMPLETE lines and the GATE-BATCH lines), in full:
code/muse_kepgain/RULES.md + HANDOFF.md + kepgain_lib.py + 00_pilot.py +
01_census.py + 02_planted_grid.py + 04_summary.py (one sibling template),
code/muse_m13gain/RULES.md (second sibling template), the muse_deepgain
RULES.md estimator/gates sections, code/muse_lmcskyflat/RULES.md +
work/muse_lmcskyflat/HANDOFF.md + 03_analyze.py + 02_measure.py (this
field's sky-flat sample whose grids are reused).
Data access before freeze: file listings and CSV metadata only
(work/muse_lmcskyflat sample.csv / frames_new.csv / maps_summary.csv
headers, counts, published A8/r_split values quoted below; date/epoch
counts: 1006 = 2 dates x 3 exposures per (filter,det); 1018 = epoch A
2026-11-17 x6, epoch B 2026-11-29 x1 + 2026-11-30 x5 per det;
nblocks min 1012 primary / 928 bright, median 1024/990; 1080/1080 OK);
npz KEYS/SHAPES/DTYPES/finite-counts of one grid file (G/Gb/C/Cb 32x32)
as a format check. NO grid value profile, step, boundary, plane-residual
or any segment statistic was computed or viewed before freeze. No pixel
data was read from the network before freeze. Load ~7, disk ~44%.

## Novelty gate (checked first, 2026-12-14) — PASS, duplicate stop NOT triggered
Distinct observable: per-amplifier-segment STEP DISCONTINUITIES / relative
segment level offsets across the 31 readout-channel boundaries, per
(program,filter,detector), from masked-sky post-plane residuals in LMC
programs 1018 and 1006 ONLY (my brief's dedup scope). Not whole-detector
2D patterns, not noise covariance, not multiplicative star sensitivity.
Neighbours checked on disk:
- muse_lmcskyflat (THIS FIELD 1018+1006, COMPLETE local draft, gate-batched
  PR1540): post-plane 2D residual PATTERN per (prog,filt,det) at 8x8-arcmin
  bins with amplitude/reproducibility/bright-dilation gates and a 1018
  cross-epoch gate; 0/162 REPRODUCIBLE-PATTERN. No channel/segment/boundary
  concept in its RULES/estimator. Its published A8/r values are QUOTED
  here, never re-measured for any claim. Its 32x32 block grids are reused
  READ-ONLY (the whole point of this search); see Amendment C1 mask below.
- muse_deepgain (COMPLETE, deep fields 1049/1062/1084, 0/215) and
  muse_bulgegain (COMPLETE, 1054, 0/144) and muse_kepgain (COMPLETE, 1087
  F146, 0/18) and muse_m13gain (COMPLETE, 1055, 0 pixel-confirmed):
  THE SAME observable type in disjoint fields — method/gate templates
  adopted here (with attribution), fields NOT recounted. LMC 1018/1006 is
  the remaining field not covered by any of them.
- muse_readnoise family incl. muse_lmcreadnoise (THIS FIELD): pixel noise
  sigma / lag correlations in 8 spatial BANDS; RULES record "bands never
  amplifiers / no amplifier mapping claimed". Noise covariance, not levels.
- muse_lmccrosstalk (THIS FIELD): same-exposure electrical ghost
  coefficients between readout channels/detectors. Uses the channel
  geometry (reused here as a geometry SOURCE) but measures pair coupling,
  never additive segment level steps.
- muse_lmcpersistence / lmcnonlin / lmchotpixels / lmccosmic / lmcbf /
  lmcpsfspatial and other LMC catalogue/variability agents: different
  observables (checked via progress log + folder scope statements).
- muse_skyflat (PR1428), muse_skyslope (PR1054), muse_skybg (PR921),
  muse_starflat (PR1076): 2D patterns / planes / scalar levels / star-flat
  maps in other fields; none measures channel-scale steps anywhere.
- Skydex findings corpus on disk: grep for amplifier-segment /
  segment-level-step / per-amplifier terms: no LMC instrument entry;
  findings grep for 1018/1006 + amplifier: none. Whole-tree: segment-step
  terms occur only in the four COMPLETE gain siblings above.
- Folders code/muse_lmcgain, work/muse_lmcgain, skydex/muse_lmcgain were
  ABSENT before this agent created them (verified 2026-12-14).
If the coordinator judges this duplicative, the STOP rule applies; this
file records why that is not expected.

## Sourced segment geometry (recorded BEFORE any statistic; no invention)
Identical to the geometry frozen in muse_deepgain/muse_kepgain/muse_m13gain:
- Source 1 (pipeline source): work/transients2/inj/romancal_1.2.0_src/
  romancal/refpix/_data.py — Const.REF = 4 ("columns used by the detector
  reference pixels"), CHAN_WIDTH = 128 ("columns in a channel (detector
  amplifier)"), N_DETECT_CHAN = 32, N_COLUMNS = 4096; "left =
  detector[:Const.REF]"; data.reshape((frames, rows, channels, CHAN_WIDTH))
  — channel c occupies RAW columns [128c, 128c+127].
- Source 2 (on-disk audit, work/muse_readnoise/audit.log):
  border_ref_pix_left [nread,4096,4], amp33 [nread,4096,128]; cal science
  arrays 4088x4088.
- Source 3 (THIS FIELD precedent): code/muse_lmccrosstalk/RULES.md frozen
  geometry — "the detector is read through 32 outputs of 128 columns (raw
  column = science column + 4), neighbouring outputs read in opposite
  directions"; code/transients2/d1062_shape.py same statement.
FROZEN segment definition: channel c = science x in [128c-4, 128c+123]
(c=0..31; c=0 from x=0, c=31 to x=4087); 31 internal boundaries at
x_b(c) = 128c+124, c=0..30. Segments are strips of constant x; NO segment
boundaries along y. 180-deg rotation maps channel c onto 31-c exactly
(orientation diagnostic in Stage B).

## Relation to the reused 128-px block grids (mechanics, frozen)
work/muse_lmcskyflat grids: block column j spans science x [128j,128j+127]
(last 120 px); contains 124 px of channel j + 4 px of channel j+1
(96.875% purity; boundary x_b(j) inside block j, 4 px from its right edge).
A per-channel pattern L(c) appears as ~0.969 L(j)+0.031 L(j+1); adjacent
block-column differences estimate channel steps diluted to ~94-97%
(exact calibration by the planted tests). Sub-block shifted controls are
impossible on grids; they are done at pixel level (Stage B).

## Question (frozen)
After masking sources in the L2 LMC exposures (muse_lmcskyflat Amendment C1
mask, inherited via the stored grids) and removing each detector-exposure's
level and plane (skybg + skyslope terms), are there reproducible
per-amplifier-segment LEVEL STEPS across the 31 internal boundaries of
each WFI detector — repeating across independent units in the detector
frame — in programs 1018 and 1006?
Discrimination (from lmcskyflat index metadata, pre-freeze):
- 1018 is two same-pointing stares; within an epoch sky content is fixed,
  so reproducibility is defined CROSS-EPOCH (epoch A 2026-11-17 vs epoch B
  2026-11-29/30, roll differs 12.8 deg, pointing offset ~64 arcsec).
- 1006 is a scan (roll span only ~0.93 deg/filter); detector-vs-sky rests
  on the pointing changes between exposures plus the 2-date split.
Any step found is an instrument/product measurement ("candidate
readout-segment level offset"); NO cause attributed beyond named controls.
No astrophysical claim; UNKNOWN-OBJECTS table empty by design.

## Sample (frozen; 100% Stage-A reuse, read-only)
The complete muse_lmcskyflat frozen sample, reused READ-ONLY from
work/muse_lmcskyflat (grids/ 1080 npz: G, Gb, C, Cb 32x32; frames_new.csv;
sample.csv): 60 exposures (1018: 12 F146, epochs A/B 6+6; 1006: 6 per
filter x 8 filters F062/F087/F106/F129/F146/F158/F184/F213) x 18 detectors
= 1080 detector-exposures, all status OK / non-BADQ. Groups = 162
(1018,F146,det)x18 + (1006,filt,det)x144. No new L2 read at Stage A. No
file under work/muse_lmcskyflat is written. Frames inherit lmcskyflat
Amendment C1 (primary mask bbox+2px only; bright variant bbox+2px UNION
AB<17 discs capped at 6 arcsec) and BADQ exclusions (none).
Frames loading rule: frames_new.csv rows status=="OK", badq != "BADQ",
sorted by (prog, filt, det, date, exp); global frame index gfi in that
order for shuffle seeds.
UNITS (frozen adaptation, reason stated): the pipeline unit is
- 1006: the DATE (2026-11-09, 2026-11-10; 3 exposures each per group);
- 1018: the EPOCH (A = 2026-11-17 exposures; B = 2026-11-29+2026-11-30
  pooled, 1+5 exposures per group).
Unit profile = mean of the unit's usable frame profiles (as deepgain date
profiles). Every group therefore has exactly 2 units; r_split is the
cross-unit (cross-date for 1006, cross-epoch for 1018) reproducibility —
the same compositional role r_split plays in muse_kepgain (where the
chronological date split equals the epoch split). Thresholds below are
identical to kepgain/deepgain; only the unit definition is adapted to
this field's structure, frozen here before any statistic.

## Stage A estimator (frozen; grid census — muse_deepgain estimator verbatim)
Per frame, exactly reproducing muse_lmcskyflat 03_analyze conventions:
- f grid: plane OLS on kept (finite) G blocks, u=(128j+64-2043.5)/2043.5
  by column j, v likewise by row i; f=(G-(a+bx*u+by*v))/a.
- Column profile P(j)=mean finite f[:,j]; column valid iff >=16 of 32
  blocks. Row profile likewise (control axis).
- Frame used on an axis iff >=20 of 32 lines valid.
Per group (prog,filt,det), per axis:
- Unit profiles (mean of usable frames); cross-unit-valid lines = valid
  (any frame of the unit valid, per deepgain dvalid rule) on ALL units.
- Smooth model: OLS cubic in t=(j-15.5)/15.5 to the unit-mean profile
  over cross-unit-valid lines.
- L = profile - cubic per unit (own cubic) and for the unit-mean.
- PRIMARY: steps SL(c)=Lbar(c+1)-Lbar(c), c=0..30, both lines valid;
  stepRMS_seg=RMS(SL). Per-boundary SE(c)=std over units of per-unit
  steps / sqrt(n_units), ddof=1 (n_units>=2 required).
- Secondary raw steps (no cubic) stepRMS_raw.
- Row-axis control identical -> rowStepRMS_seg.
- Bright variant Gb -> stepRMS_seg_bright, r_split_bright.
- r_split = Pearson(SL_unit1, SL_unit2) over commonly valid boundaries
  (>=8 required; units in chronological order).
- r_xdet: median Pearson(SL_this, SL_other det) over other dets of same
  (prog,filt), >=8 common. r_xfilt: median over other filters of same
  (prog,det), >=8 common; N/A for 1018 (single filter, stated).
- C1 block-shuffle: 20 realisations; per realisation each frame's kept G
  values permuted among kept positions (seed 20261214 + 1000*realisation
  + gfi — muse_bulgegain Amendment-M1 corrected formula with the
  realisation index present), plane REFIT, f recomputed, IDENTICAL group
  pipeline (same units) -> stepRMS_seg_sh, r_split_sh, rowStepRMS_seg_sh,
  per-boundary sigma_sh(c).

## Stage A decision rules (frozen; thresholds IDENTICAL to kepgain/deepgain)
Group MEASURABLE iff n_units >= 2 AND >=24 of 31 boundaries cross-unit-valid.
Measurable group is STEP-PATTERN iff ALL:
  1. stepRMS_seg > 2 x median(stepRMS_seg_sh)
  2. r_split >= 0.5 AND r_split > p95(r_split_sh)
  3. stepRMS_seg >= 1.5 x rowStepRMS_seg
  4. bright variant MEASURABLE AND stepRMS_seg_bright >= 0.5 x stepRMS_seg
     AND r_split_bright >= 0.5
Classification: DETECTOR-SPECIFIC if r_split - r_xdet >= 0.2; FIELD-COMMON
if r_xdet >= r_split - 0.05; else ORIGIN-UNRESOLVED. FILTER-COMMON flag if
r_xfilt >= 0.5 (1006 only; N/A 1018 stated).
Near-miss: passes 1+2+3, bright variant unmeasurable -> fails gate 4,
reported as near-miss (frozen gates unchanged). Everything else reported
as measured amplitude/limit with shuffle floor, r_split, SEs.
Leave-one-detector-out: STEP-PATTERN count recomputed dropping each
detector; range reported. z(c)=SL(c)/SE(c) with sigma_sh alongside.

## Stage A planted tests (frozen; identical pipeline, kepgain amplitudes)
Target: first MEASURABLE group sorted (prog,filt,det) (expected
1006 F062 wfi01). Plants added to f grids of ALL its units (post-plane):
- A alternating delta(j)=2e-3 x (-1)^j: PASS iff corr(recovered-baseline
  SL, expected SL)>=0.9 AND RMS ratio in [0.5,2.0].
- B pedestal delta(16)=4e-3: expected steps +4e-3 @15, -4e-3 @16; same PASS.
- Null: delta=0 on the next measurable group in sorted order after target;
  differential RMS ~0 by construction (reported).
Planted failure voids any STEP-PATTERN claim.

## Pilot (mechanics, BEFORE census; PASS required to proceed)
Reproduce muse_lmcskyflat PUBLISHED frozen statistics for group
(1006,F062,wfi01) from the SAME stored grids with THEIR exact aggregation
(arcmin_map >=8-of-16 median rule, group-valid >=ceil(2n/3), half-mean
valid >=2 exposures and both-halves+group-valid intersection for r_split,
chronological 3-vs-3 split): PASS iff |A8_recomputed - 27.97958149068648e-3|
< 5e-5 (fractional) AND |r_split_recomputed - 0.0581672351684201| < 0.01.
Published values stay QUOTED for any comparison; bit-level reuse proof.
Census does not start before PASS.

## Stage B pixel verification + fake boundaries (frozen; gates unchanged)
Selection (frozen BEFORE Stage A runs): all STEP-PATTERN groups, cap first
6 sorted (prog,filt,det) (excess reported). If NONE: targeted fallback =
the top-ranked group BY EACH PROGRAM by the PUBLISHED muse_lmcskyflat
A8_ratio_sh (A8_1e3 / A8_shuffle_med_1e3 in their maps_summary.csv,
quoted values only, read at Stage-B script start from that CSV):
1018 -> (1018,F146,wfi16) ratio 2.536; 1006 -> (1006,F106,wfi03) ratio
1.703 (expected; if unmeasurable in my census, next-ranked measurable
group of that program). Labelled targeted fallback (hypothesis-driven,
NOT a census; lmcskyflat itself had 0 reproducible groups, so no
skyflat-passer fallback exists for this field). Plus one planted-proof
frame: first frame (sorted by unit, then start) of the first Stage-B group.
Frames per group (frozen): per used unit, the FIRST sample exposure of
that unit in start order (2 frames per group here).
Per frame, detector frame only, in-memory (nothing retained):
- HTTP range read L2 data/dq/dq2 (l3io.py copy); L4 catalogue in memory
  via remote column ranges (catread.py copy, CATCOLS as lmcskyflat;
  mechanics only) from roman/public/<prog>/L4/<exp>_<det>_<filt>_cat.parquet.
- IDENTICAL frozen mask for this field: muse_lmcskyflat Amendment C1
  primary catalogue_mask (bright=False): bbox+2px union (exact int32
  difference array form), finite, dq==0 & dq2==0, then two symmetric
  5-sigma robust clipping passes. (The original discs-primary mask
  saturates at LMC densities — frac 0.0 — which is why C1 exists; the
  census bright gate already covers AB<17-disc dilation.)
- Exact per-channel medians M(c) (G-units data x 1e15/206264.806^2) over
  science x [max(0,128c-4), min(4087,128c+123)], all rows; valid iff
  >=20,000 usable px.
- Plane a+bx*u_c on channel medians (u_c=(centre-2043.5)/2043.5), cubic
  removal in t=(c-15.5)/15.5 -> L_pix(c); SL_pix(c); stepRMS_pix;
  unit-mean over the group's units.
- Fine 4-px column-bin profile (bin median, valid >=500 px; plane on bin
  centres): g(c)=mean(fp[32c+31:32c+39])-mean(fp[32c+23:32c+31]);
  gshift(c) same windows +64 px. Unit-mean; stepRMS_g, stepRMS_gshift.
- Shifted grids D in {32,64} (deepgain Amendment B1 EXACT masked-pixel
  medians over shifted ranges, not fine-profile approximations):
  stepRMS_fake32, stepRMS_fake64. D=32 reported ungated (B2 median
  degeneracy, predicted ~equal to true).
- rot90: exact medians over row ranges -> stepRMS_rot90.
  rot180 diagnostic r_rot180=Pearson(SL_pix(c), SL_pix(30-c)).
Stage B gates — PIXEL-CONFIRMED-CHANNEL-PINNED iff ALL:
  1. corr(SL_pix unit-mean, SL_grid unit-mean) >= 0.5
  2. stepRMS_g >= 1.5 x stepRMS_gshift
  3. stepRMS_pix > 1.5 x stepRMS_rot90
  4. stepRMS_pix > 1.10 x stepRMS_fake64
Plants on planted-proof frame (DIFFERENTIAL vs unplanted baseline of same
frame/mask, deepgain Amendment B3; amplitudes fraction x a, a = frame's
plane_a_njy_as2 from lmcskyflat frames_new.csv):
- P1 alternating +-2e-3 per TRUE channel: corr>=0.9 AND stepRMS ratio
  in [0.5,2.0] (true-geometry pipeline).
- P2 same pattern pinned to D=64 FAKE grid: TRUE pipeline stepRMS
  <= 0.25 x P1 planted stepRMS.
- P3 isolated step channels c>=16 +4e-3: true SL_pix(15) in [0.5,2.0] x
  planted AND argmax|SL|=15; D=64 SL_fake64(15) in [0.2,0.75] x planted
  (predicted 0.5); D=32 reported ungated (predicted ~1.0).
Planted failure voids any PIXEL-CONFIRMED claim.

## Headline (frozen form)
If any PIXEL-CONFIRMED-CHANNEL-PINNED: per-group table SL(c)+-SE(c)
(+sigma_sh), stepRMS, max step/boundary, classification, all controls,
with muse_lmcskyflat A8 values QUOTED (not re-measured).
If none: quantified upper limits — per (prog,filt) median stepRMS_seg
with median shuffle floor, detection floor (2x median shuffle), median
per-boundary SE — plus Stage-B fallback measurements labelled targeted.
A quantified null is an acceptable outcome.

## Controls summary (all mandatory)
C1 shuffle (per group); fake boundaries D=32/64 + gshift (Stage B) and
rot90 (both stages); rot180 diagnostic; detector-split (r_xdet, LOO);
filter-split (r_xfilt; 1018 N/A stated); unit-split (r_split = cross-date
1006 / cross-epoch 1018; per-unit step vectors for finalists);
bright-mask dilation (Gb variant, Amendment C1 bright); planted grid +
pixel incl. fake-boundary specificity.

## Claim discipline (frozen)
Measured vs inferred separate; "candidate readout-segment level offset"
language; no hardware cause attributed; lmcskyflat A8/r values quoted
only. Crowding: C1 primary mask is bbox-only — AB>=17 PSF-wing leakage
is a stated limit of the bright control (inherited from lmcskyflat C1);
1006 roll span ~0.93 deg limits detector-vs-sky separation there
(stated); 1018 cross-epoch gate is the discriminator (stated).
Latents: multi-unit aggregate bounded by block medians (>=1000 px),
5-sigma clips, bright variant; direct preceding-exposure latent pairing
NOT RUN (no single-unit feature claimed; stated in entry).
Satellite trails not explicitly masked (stated limitation).
No L3 coadd pixels measured. This agent is text-only: figures generated
and verified by size + numeric tables only, NEVER viewed; stated plainly;
coordinator views figures via scp.

## Machine discipline (frozen, per brief — supersedes sibling launch values)
kurn only, NO Mac compute. 1 computing worker. Run a step only while
1-min load < 40; NEVER start at load >= 48 (launcher refuses at >=40,
exit 99, relaunch later; no sleep loops). nice -n 19 ionice -c3;
OMP/OPENBLAS/MKL/NUMEXPR_NUM_THREADS=1 in shell AND at top of every script
before numpy import; verify own processes <= ~100% CPU after launch.
Downloads count as workers. No frame/catalogue retained; retained
footprint work/muse_lmcgain/ <= 2 GB (expected ~30 MB).
Own folders ONLY: code/muse_lmcgain/, work/muse_lmcgain/,
skydex/muse_lmcgain/. No git/PR/publishing (gate agent batches
measurements).

## Deliverables (frozen)
Scripts code/muse_lmcgain/: 00_pilot.py, 01_census.py, 02_planted_grid.py,
03_pixel.py, 04_summary.py, 05_make_entry.py, lmcgain_lib.py, l3io.py
(copy), catread.py (copy), run_all.sh, run_gated.sh, RULES.md.
Outputs work/muse_lmcgain/: pilot_report.txt,
census.csv, step_store.npz, controls_summary.txt, census_report.txt,
planted_grid.csv/report, pixel_stage.csv/report, planted_pixel.csv/report,
headline_limits.txt, figures (<=150 KB each), HANDOFF.md per stage.
Draft entry skydex/muse_lmcgain/roman-commissioning-lmc-1018-1006-
amplifier-segment-level-steps/ with claim:, reproduce: naming EVERY staged
file, images.figure (viewer figure), specific identifiers
((prog,filt,det,boundary) groups), batch_count omitted.
Stage script stage_muse_lmcgain.sh: <=95 files, <4 MB total, <=500 KB/file,
<=150 KB/image, if-grep-then-exit leftover-path test (never `! grep` under
set -e), proved by planted bad file in scratch dry run under own folders
(never /tmp clones); offline validator (skydex_repo/scripts/check_finding.py
--offline) exit 0 in scratch copy. Credit EXACTLY: discoverer
"@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao and Alex Cao, with
Muse Ember 1.1 (AI agent)"; measured_by "@pmcao, Anna Cao and Alex Cao, with
the analysis carried out by Muse Ember 1.1 (AI agent) on the public products".
Progress lines appended to progress-muse.md at major stages (own lines only).
