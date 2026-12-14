# muse_bulgegain — per-amplifier segment level-step census, bulge program 1054 — FROZEN RULES

Frozen 2026-12-14T14:19Z (UTC, kurn clock at write time), BEFORE any segment
statistic beyond file-inventory counts was computed for this search.

What had been done at freeze time (no segment statistic computed or viewed):
read AGENTS_COMMON.md (incl. all 2026-12-12/13/14 notes), PLAN_BACKGROUND.md,
progress-muse.md tail (waves 27-33 + sweeps 11-16); read in full the
HANDOFF/RULES of muse_skyflat (PR1428), muse_bulgeskyflat (local, 1054),
muse_readnoise (PR1084), muse_starflat (PR1076); Skydex index refreshed
(commit 8bcc2c09b5a66a57faedf93712b8d8f43eb83892, 2026-12-14T13:53Z, 1000
findings) and queried; L2 header schema/metadata audit of two program-1054
files (00_audit.py -> work/muse_bulgegain/audit_l2meta.txt; metadata only,
no pixel values); inventory ONLY of the reusable grids (file counts, npz
keys/shapes/dtypes, frames CSV columns — no grid VALUES opened beyond one
dtype/shape check). The npz value peek printed median/std of ONE grid's G
as a format check before this freeze; no channel, step, boundary or any
analysis statistic was computed from it.

## Novelty gate (checked first, 2026-12-14) — PASS, duplicate stop NOT triggered
Prior scope read in full or in summary as named in the brief:
- muse_skyflat (PR1428, deep fields 1049/1062/1084) + muse_bulgeskyflat
  (local draft, THIS field 1054): post-plane 2D residual PATTERNS per
  (prog,filt,det) at 128-px-block / arcmin scale, whole-detector maps with
  reproducibility/dilation/focal-plane gates. NO per-amplifier segmentation;
  their 32x32 block grid is a processing construct, never identified with
  readout channels; their HANDOFF/RULES contain no channel/segment concept.
  These are the detector-level priors I QUOTE, not re-measure.
- muse_readnoise (PR1084; and the per-program readnoise RULES 1007/1026/
  1043/1061/m13/ecliptic/lmc/kep): within-exposure noise sigma and lag-1
  covariance. Each RULES records "no documented per-amplifier mapping to the
  cal grid ... Row/col bands are spatial bands only, never amplifiers".
  Noise covariance, not level offsets; explicitly leaves amplifier claims
  unmeasured. Distinct.
- muse_starflat (PR1076): multiplicative point-source sensitivity maps from
  repeat-star catalogue photometry (deep fields). Distinct observable.
- muse_bulgecrosstalk (local, THIS field, F146): electrical coupling
  COEFFICIENTS between readout channels/detectors from saturated aggressors
  (0/1984 pairs pass gates). Uses the channel geometry (reused here) but
  measures pair coupling, not additive segment level offsets/steps.
- muse_skyslope (PR1054 plane term), muse_skybg (PR921 scalar levels),
  muse_diffusebg (fluctuation power), muse_bulgenonlin, muse_bulgebf,
  muse_bulgerrl, muse_bulgecolvar: none measures segment steps (swept by
  folder-name + HANDOFF first lines + targeted greps for "channel step /
  column step / segment level / striping / banding / level offset / step
  discontinu" across all code/muse_* and work/muse_*).
- Skydex index (1000 findings, refreshed above): grep for "amplifier",
  "per-amp", "amp step", "segment offset", "channel step", "gain step",
  "amp boundary", "amp33" over all findings/*.md -> ZERO hits. Program-1054
  entries listed via match.py --program 1054 (25 rows: variables, movers,
  microlensing, flares, eclipses, null compendia, the systematics
  compendium) — none is an instrument segment-step measurement.
- gh/PR level: per brief this agent does no git/gh operations; the Skydex
  index refresh above is the publication-state check (the index is built
  from the repository HEAD).
- Parallel agent muse_deepgain (AGENT 1) covers the SAME observable type in
  the DEEP fields 1049/1062/1084 — disjoint field from this agent's 1054;
  folders absent at my launch; no overlap.
If the coordinator judges this duplicative of any entry above, the STOP rule
applies; this file records why that is not expected.

## Segment geometry (SOURCED from on-disk project materials — recorded, not invented)
Primary on-disk sources (all read before freeze):
- code/transients2/d1062_shape.py (docstring, transients2 vetting code):
  "the detector is read through 32 outputs of 128 columns (raw column =
  science column + 4), neighbouring outputs read in opposite directions."
- code/transients2/spec_uncal_rate.py (docstring): "for each of the 32
  amplifier channels (128 columns) the mean of the 4+4 reference rows ...".
- code/muse_bulgecrosstalk/RULES.md "Frozen readout geometry" section
  (SAME FIELD, frozen 2026-12-14): "Each detector is read through 32 output
  channels of 128 raw columns; raw column = science column + 4. For a pixel
  at science (x, y): raw R = x + 4, channel c = R // 128, offset-in-channel
  o = R % 128. Neighbouring channels are read in opposite directions."
  The same geometry is restated frozen in muse_kepcrosmic, muse_m13crosstalk,
  muse_lmccrosstalk and muse_eclipticcrosstalk entries/rules, all sourced
  from the transients2 vetting code.
Corroboration from the on-disk L2 data products themselves (my 00_audit.py,
metadata only): amp33 = "Amplifier 33 Reference Pixel Data (DN)" with shape
[nread, 4096, 128] (reference channel of the same 128-column pitch);
border_ref_pix_left/right [nread, 4096, 4] and top/bottom [nread, 4, 4096]
(4-px reference borders on the 4096x4096 raw grid); science/cal grid
4088x4088 = raw columns/rows 4..4091. roman_datamodels 1.2.0 schemas
(on-disk in .venv) title amp33 as the reference amplifier output; no schema
documents a science-channel map, which is why the transients2/crosstalk
geometry record above is the operative source.
FROZEN GEOMETRY for this search: each WFI detector = 32 amplifier channels
(channel/segment c = 0..31), each a VERTICAL strip of 128 RAW columns
spaning all rows; raw column = cal column + 4. Segment c covers cal columns
[128c-4, 128c+124) for 1<=c<=30; segment 0 covers cal [0,124) (raw 0..3 are
reference pixels), segment 31 covers cal [3964,4088). 31 internal segment
boundaries at cal x = 128c-4 (c=1..31): 124, 252, ..., 3964. Neighbouring
channels read in opposite directions (relevant to crosstalk timing, NOT to
static level offsets; recorded, not used). All 18 detectors (wfi01..wfi18)
share this layout; no per-detector variation is documented on disk.
Grid alignment note (mechanical, frozen): the reused block grids have block
column j = cal [128j, 128j+128) (last block 120 px), which overlaps channel
j by 124 px and channel j+1 by 4 px (block 31 lies fully inside channel 31).
Block column j is therefore assigned to channel j; the <=3.1% area
cross-contamination dilutes a step by at most ~3% (measured exactly by the
planted test). The pixel-level pass uses EXACT channel-aligned strips.

## Data inventory (recorded before freeze)
- REUSED read-only (nothing copied into my folders except by reading):
  work/muse_bulgeskyflat/grids/*.npz — 576 files, one per (exposure,
  detector): G, Gb (32x32 block-median grids; G = data*SB per the
  muse_skyflat M1 convention, per-frame scalar cancels in fractional f),
  C, Cb (usable-pixel counts). Sample: 32 exposures = 4 per filter x 8
  filters (F062/F087/F106/F129/F146/F158/F184/F213), all 18 detectors, all
  status OK, 0 BADQ (their frozen T1 sample; second-OK exposure per
  filter-date, round-robin by date — first exposures dropped, which also
  avoids the known trailed first exposures of 2026-09-15/16).
  work/muse_bulgeskyflat/frames_new.csv — per-frame plane/level metadata
  (a, bx, by, roll_ref, dither, conversion, ncat, frac_usable0, nblocks).
  work/muse_bulgeskyflat/sample.csv — selection metadata.
- Dates per filter: F062 3 dates, F087 3, F106 1, F129 1, F146 3, F158 1,
  F184 3, F213 4 (2026-09-15..2026-10-20). Roll spans per filter 0.5-1.8
  deg (weak roll discrimination, as muse_bulgeskyflat recorded); the 4
  exposures per filter are at DIFFERENT pointings (target pointings spread
  ~3 deg RA x 2-3 deg Dec per filter), so a detector-frame segment pattern
  reproducing across exposures is not sky-fixed.
- NEW L2 range reads ONLY for the pixel-level pass (finalists + frozen
  subset), public bucket, in memory only, deleted after use; L4
  _cat.parquet fetched per detector-exposure for the identical mask,
  deleted after use. No frames or catalogues retained on disk.
- The full 1054 L2 inventory: 16,956 _cal.asdf (942 exposures x 18 dets);
  my census uses the 576 reused grids; the pixel pass is expected to need
  <= 60 frames.

## Crowded-field masking rules (frozen BEFORE any segment statistic)
Inherited frozen from muse_bulgeskyflat (their Amendments C1/C1b, frozen by
them before their pattern statistics; adopted read-only): usable pixel =
finite data, dq==0 AND dq2==0, OUTSIDE the catalogue mask = UNION of all
L4-catalogue source bboxes expanded by 2 px (bbox-only; magnitude discs are
NOT used — they saturate coverage at 1054 densities; their coverage test
showed disc masks leave 0 usable blocks), then two symmetric 5-sigma robust
clipping passes (median +/- 5*1.4826*MAD, recomputed per pass). Bright
variant (dilation control, Gb): mag<19 source bboxes padded by 8 px/side
instead of 2. Block value = median of clipped usable pixels, kept iff
>=1000 usable px (their frozen crowded adaptation). My census inherits
these grids as built; my pixel-level pass re-applies the IDENTICAL mask
(code copied read-only from muse_bulgeskyflat/02_measure.py). No new
masking decision is made after seeing any segment statistic.

## Question (frozen)
After masking sources and removing each detector-exposure's scalar level
and plane (the skybg+skyslope terms, inherited via the fractional post-plane
residual f), are there reproducible STEP DISCONTINUITIES / RELATIVE LEVEL
OFFSETS across the 32 amplifier-segment boundaries per detector/filter in
bulge program 1054 — i.e. per-segment level offsets that repeat across
independent exposures (visits/pointings) in the DETECTOR frame — and are
they channel-locked (present at the true boundaries, absent at fake
shifted/rotated boundaries)? No astrophysical claim is made under any
outcome; any step pattern found is reported as an instrument/product
measurement ("candidate per-amplifier segment level offset"), with
amplitudes, uncertainties and controls; the headline is the per-(filter,
detector) verdict table with per-boundary steps and uncertainties, or a
quantified null with sensitivity. The detector-level prior context quoted
(NOT re-measured): muse_bulgeskyflat 3-of-144 whole-detector
REPRODUCIBLE-PATTERN maps (F062 wfi07 A8 12.93e-3, F062 wfi10 12.30e-3,
F087 wfi09 53.28e-3; median A8 31.2e-3 vs shuffle floor 21.1e-3) and
PR1428 deep-field values.

## Estimator (frozen; identical f to muse_bulgeskyflat for comparability)
- Per frame: f = (G - plane)/a from the stored G grid, plane = OLS on all
  finite blocks, u=(x_c-2043.5)/2043.5, v likewise (copy of their
  fgrid/plane_fit functions, unmodified). Bright variant fb from Gb.
- Channel level per frame: L_e,c = median over rows r with finite f[r,c]
  of f[r, c] (block column c -> channel c). Valid iff >= 16 of 32 rows
  finite. Per-frame channel SE from row scatter: 1.4826*MAD_r/sqrt(n_rows).
- Step per frame: s_e,c = L_e,c+1 - L_e,c for c = 0..30 (31 steps), valid
  iff both channels valid.
- Group (filter, detector): exposures sorted by start; group step
  s_c = mean over exposures with valid s_e,c; SE_c = max(empirical
  std_e(s_e,c)/sqrt(n_e), formal sqrt(sum_e(SE_L,e,c^2+SE_L,e,c+1^2))/n_e).
  A group is MEASURABLE iff >= 30 of 32 channels valid in >= 3 of 4
  exposures (expected: all 144, given kept blocks 1014-1024/1024).
- Primary amplitude A_seg = RMS over the 31 group steps (x1e3 reported).
  Rotated control A_rowseg: the IDENTICAL pipeline on the transposed f
  grid (32 fake ROW segments, 31 fake row steps).
- Visit-split: halves = first 2 vs last 2 exposures (by start);
  r_split = Pearson(mean step profile early, late) over steps valid in
  both halves.
- Cross-detector r_xdet: median Pearson(group step profile, each other
  detector's step profile in the same filter). Cross-filter r_xfilt:
  median Pearson vs the same detector's other filters.
- Detector-set split (program-level only): wfi01-09 vs wfi10-18 halves.
- Date consistency (reported, not gated): for filters with >= 2 dates,
  Pearson(date-mean profiles across date pairs).

## Controls and planted tests (frozen, all computed and reported)
- C1 block-shuffle (noise null): per frame, permute the kept G values
  among kept block positions (seed 20261214 + global frame index), refit
  plane, recompute f and the IDENTICAL channel-step pipeline. 20
  realisations -> A_seg_sh and r_sh distributions per group.
- C2 rotated fake boundaries: A_rowseg (above); a channel-locked signal
  gives A_seg >> A_rowseg.
- C3 shifted fake boundaries (pixel-level pass, frozen subset): fake
  segment boundaries at cal x = 128c + 60 (c=0..31; mid-channel phase
  +64 px from the true 128c-4); identical estimator on fake segments.
  A channel-locked step pattern is diluted/halved at fake boundaries
  (fake segment = half channel c + half channel c+1); a pitch-periodic
  non-channel pattern would appear at BOTH.
- C4 detector-split (r_xdet + detector-set halves), C5 filter-split
  (r_xfilt + per-filter tables), C6 visit-split (r_split + date pairs).
- C7 bright-mask dilation variant (fb): A_seg_bright, r_split_bright on
  the Gb grids (source-wing leakage control, inherited variant).
- Planted recovery (census level, frozen): P_c = 1e-3 * (-1)^c added to
  the f grids of ALL 4 exposures of the first MEASURABLE group in sorted
  (filt, det) order (F062 wfi01 if measurable); rerun the identical
  aggregation; PASS iff corr(recovered differential step profile,
  planted step profile) >= 0.9 AND A_seg ratio in [0.5, 2.0]
  (differential vs the unplanted baseline). Null plant P=0 on the second
  group (differential RMS ~0 by construction; reported).
- Planted recovery (pixel level, frozen): the same P_c applied
  MULTIPLICATIVELY (data*(1+P_c)) to the raw pixel values of the planted
  group's frames before masking/clipping; rerun the FULL pixel pipeline
  (mask, clip, block plane, f, exact-channel levels, steps); PASS iff
  corr >= 0.9 AND ratio [0.5, 2.0]. The same planted frames through the
  SHIFTED-boundary estimator give the fake-boundary efficiency
  (expected ~0 for the alternating plant); reported.
- Latent/persistence (AGENTS_COMMON 2026-12-12 04:45 note): no
  single-exposure source is claimed; the claimed quantity is a
  multi-exposure aggregate; sparse latents are bounded by block medians
  (>=1000 px), the 5-sigma clips and the bright-dilation variant; a
  direct preceding-exposure pixel pairing is NOT run (NOT CHECKED,
  reason: aggregate measurement — stated in the entry).
- Known-object/archive checks: not applicable (no objects or positions
  claimed); stated as such in the entry.

## Decision rules (frozen thresholds)
A (filt, det) group is SEGMENT-STEP-PATTERN iff ALL:
  1. A_seg > 2 x median(A_seg_sh)            [above the shuffle floor]
  2. r_split >= 0.5 AND r_split > p95(r_sh)  [visit-split consistency]
  3. A_seg > 2 x A_rowseg                    [rotated fake-boundary control]
Classification (for every SEGMENT-STEP-PATTERN group):
  - DETECTOR-SPECIFIC if r_split - r_xdet >= 0.2
  - FIELD-COMMON if r_xdet >= r_split - 0.05
  - ORIGIN-UNRESOLVED otherwise
FILTER-COMMON flag if r_xfilt >= 0.5. PIXEL-VERIFIED flag if the
pixel-level pass reproduces the step profile (corr >= 0.5 AND amplitude
ratio [0.5, 2.0]) AND the shifted-boundary control holds on the same
frames (A_seg_real > 2 x A_seg_shifted). A single boundary step is
SIGNIFICANT-STEP iff |s_c| > 4 x SE_c (reported for every group; expected
Gaussian false-positive count over 31x144 = 4464 tests ~ 0.03, and the
C1 shuffle gives the empirical tail). Program-level (1054) statement:
the bulge shows a reproducible per-amplifier segment-step pattern if
>= 5 of 18 detectors are SEGMENT-STEP-PATTERN in >= 2 filters. Everything
not SEGMENT-STEP-PATTERN is a quantified null: A_seg with its shuffle
floor, r_split vs r_sh p95, A_rowseg ratio, per-step s_c +- SE_c upper
limits (the quoted sensitivity is the median per-step SE and the planted
recovery ratio).

## Claim discipline (frozen)
- Measured vs inferred kept separate; any pattern is a "candidate"
  instrument residual; no cause (gain error, bias offset, flat residual,
  refpix correction) is attributed beyond what a named control shows.
- The detector-level whole-detector pattern context is QUOTED from
  muse_bulgeskyflat / PR1428, never re-measured here.
- No astrophysical/diffuse claim; UNKNOWN-OBJECTS table expected empty.
- Roll discrimination is weak (~1.8 deg spans): detector-vs-sky
  attribution rests on the multi-degree pointing changes; classifications
  carried plainly.

## Amendment M1 (2026-12-14T14:50Z, mechanics only, dated BEFORE the corrected census run)
Trigger: the first census run's per-group shuffled-r p95 values were
degenerate (median -0.035, many negative) because the block-shuffle RNG
was seeded with (SEED + frame index) ONLY — the realisation index was
missing, so all 20 realisations per frame were identical copies of one
permutation. The prior-agent implementation this control mirrors
(muse_skyflat / muse_bulgeskyflat 03_analyze) seeds
default_rng(SEED + 1000 * frame_index + realisation). Fix: seed =
20261214 + 1000 * frame_index + realisation_index. No threshold,
sample, estimator, gate or real-data statistic changes; only the
control distributions (A_seg_sh, r_sh, their medians/p95/max and the
shuffle false-positive calibration) are recomputed. The real-data
census values (A_seg, A_rowseg, r_split, steps, SEs) are unaffected
(they do not use the shuffle seeds); the first-run control columns are
superseded and were never used for any verdict before this amendment
was written (the first-run verdicts are recomputed below with the
corrected controls; the amendment is recorded before that rerun).

## Machine discipline (frozen)
1 computing worker; start only while 1-min load < 27, start nothing at
load >= 32 (PLAN_BACKGROUND gate; superseded values in AGENTS_COMMON are
not used); nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR = 1 in shell
AND at the top of every script before numpy import; verify after launch
that no own process exceeds ~100% CPU; no frame or catalogue retained on
disk (range reads, in-memory only); retained footprint in
work/muse_bulgegain/ <= 2 GB (expected ~50 MB).

## Deliverables (frozen)
Scripts in code/muse_bulgegain/ (00_audit, 01_census, 02_pixels, 03_figs,
04_make_entry, l3io copy, run_all.sh, run_gated.sh, stage script);
outputs in work/muse_bulgegain/; PNG figures verified by size + numeric
tables ONLY (this agent does NOT view images; the coordinator views them
via scp — stated in the entry and HANDOFF); HANDOFF.md in
work/muse_bulgegain/ updated at each stage with real-vs-control numbers;
draft Skydex entry in skydex/muse_bulgegain/<slug>/ with claim:,
reproduce: naming EVERY staged file, images.figure (viewer figure);
specific identifiers (headline (filt, det, boundary) groups, not generic
program strings); batch_count omitted or >=2; staging <=95 files, <4 MB
total, <=500 KB per file, <=150 KB per image, enforced by the stage script
with an if-grep-then-exit leftover-path test (never `! grep` under set
-e), proved with a planted bad file in a scratch dry run; offline
validator (scripts/check_finding.py --offline) run in a scratch copy
under my skydex folder (never /tmp clones), exit 0; minor tables
concatenated with ### headers if needed. Credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao and
Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao, Anna Cao
and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent)
on the public products". Progress line appended to progress-muse.md at
each major stage. No git/PR/publishing by this agent.
