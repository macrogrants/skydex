# muse_eclipticskyflat — large-scale sky-flat residual measurement, ecliptic fields 1020/1083 — FROZEN RULES

Frozen 2026-12-14 (UTC, kurn clock), BEFORE any background/residual
statistic was computed for this search. What had been done at freeze
time: read AGENTS_COMMON.md, PLAN_BACKGROUND.md, progress-muse.md tail
(incl. muse_skyflat completion and PR1428 publication); read
code/muse_skyflat/RULES.md and HANDOFF.md and its published entry in
full; file-inventory only for 1020/1083 (keys.tsv counts, the
exposures_full.csv inventory built by muse_eclipticpersistence from L4
schema metadata, segment/pointing/exptime/date patterns, roll ranges).
No L2 pixel values, block grids, RMS, correlation or any statistic of
the analysis sample has been computed or viewed. Skyflat deep-field
scripts were copied read-only to adapt the estimator; no deep-field
values are reused (no skyslope grids exist for 1020/1083).

## Novelty gate (checked first, 2026-12-14) — PASS, duplicate stop NOT triggered
- muse_skyflat (PR1428, 1049/1062/1084 deep fields): post-plane 2D
  pattern reproducibility per (program,filter,detector). This search is
  the ecliptic counterpart for programs 1020/1083 ONLY; no deep-field
  program is measured or pooled here. Dedup statement frozen here.
- muse_skybg (PR921) scalar levels and muse_skyslope (PR1054) plane
  slopes: deep-field/1018 terms, first-order only; not re-measured.
- muse_eclipticpersistence (PR1417): latent/decay measurement on
  1020/1083 predecessor targets; its exposures_full.csv is reused here
  as INVENTORY ONLY (metadata), no measurements reused.
- muse_eclipticcosmic, muse_eclipticbrightflux, ecliptic movers/flare/
  var/pm/NSS/213/agn agents: different observables (cosmic jumps,
  saturated flux loss, sources/variables). None measures a post-plane
  sky-flat residual pattern. Folder sweep of code/muse_ecliptic* done.
- Skydex findings listing contains PR1428 (deep) and no ecliptic
  sky-flat entry (findings grep "flat" checked 2026-12-14).
If the coordinator judges this duplicative of PR1428 beyond the
frozen ecliptic-only scope, the STOP rule applies.

## Question (frozen)
After masking sources in L2 ecliptic exposures and removing each
detector-exposure scalar level and plane, is there a reproducible
large-scale (arcminute-to-detector/focal-plane) residual background
PATTERN per (program, filter, exposure-time class, detector) in
programs 1020 and 1083 — repeating across independent exposures in the
DETECTOR frame — and is it consistent across detectors/filters?
Exposure-time classes are NEVER pooled in primary statistics:
1020 has 120.17387 s and 306.75962 s classes; 1083 has 294.10974 s.
A detector-frame pattern repeating while pointings step by arcminutes
cannot be sky-fixed. No astrophysical claim; no source claimed;
UNKNOWN-OBJECTS expected empty. Headline = per-group verdict table.

## Exposure-time classes and epoch structure (frozen, from inventory)
- P1020_T307 (306.75962 s): dates 2026-09-15, 10-24, 10-25, 11-01
  (4 epochs), 7 filters (F062,F087,F106,F129,F158,F184,F213).
- P1020_T120 (120.17387 s): single date 2026-11-29, 7 filters.
  Epoch count = 1. Reproducibility units are strip positions along the
  2026-11-29 strip (pointings step ~473 arcsec), NOT epochs. Stated in
  every table/entry line; never described as cross-epoch.
- P1083_T294 (294.10974 s): strip segments (3 exposures each) on
  2026-10-08, 5 filters (F062,F106,F146,F158,F213). Epoch count = 1.
  Units are strip positions, NOT epochs.
- 1083 stare segments (single pointing 303.187,-19.973; segment lengths
  24/48/48 exposures in F146/F106/F158) are EXCLUDED from the primary
  sample: at one pointing, sky-fixed and detector-fixed structure are
  confounded. Exclusion is by the frozen algorithm below (segments
  with >3 exposures excluded), recorded before measurement.

## Sample (frozen algorithm; source inventory read-only)
Inventory: work/muse_eclipticpersistence/exposures_full.csv (660
exposures: 1020 420, 1083 240), cross-checked: 1020 counts agree with
data/index/exposures_1020.csv (420) and with keys.tsv L2 cal counts
(1020: 7560 det-exposures; 1083: 4320).
- P1020_T307: per (filter, date) the SECOND exposure in start order
  (mirrors muse_skyflat epoch rule). 7x4 = 28 exposures.
- P1020_T120: per filter, 2026-11-29 exposures sorted by start form 10
  segments (suffixes 0001,0002). Take suffix _0001 of segments at
  sorted positions 1,4,7,10 (1-indexed). 7x4 = 28 exposures.
- P1083_T294 strip: exclude segments with >3 exposures (the stare).
  Per filter, strip segments (8) sorted by start; take suffix _0001
  of segments at sorted positions 1,3,5,7. 5x4 = 20 exposures.
- Detectors: all 18 (wfi01..wfi18).
- Expected: 76 exposures = 1368 detector-exposures, all newly
  range-read (no reused grids). The manifest script lists exactly
  what the algorithm selects; deviations reported, not patched.
- Frame quality (mechanical, as muse_skyflat): BADQ if usable
  fraction after masking (pre-clip) < 0.20, or kept blocks < 100, or
  conversion metadata missing. No frame excluded for residual values.

## Per-frame estimator (frozen; identical to muse_skyflat/skyslope)
- L2 _cal.asdf range read (data, dq, dq2) via copied l3io.py; L4
  bucket catalogue in memory. Nothing retained but 32x32 grids.
- Usable: finite, dq==0 and dq2==0, outside catalogue mask
  (magnitude discs m<17:20, <18:12, <19:8, <20:5, <21:3, <22:2,
  <24:1.2, else 0.8 arcsec, UNION bbox expanded 2 px; 1 arcsec =
  1/0.1092 px); then two symmetric 5-sigma robust clipping passes.
- Blocks: 128 px edges (0,128,...,4088; last 120 px), block value =
  median of clipped usable pixels, kept if >=1000 usable px AND
  >=50% of block. Grid G (32x32) in the skyslope convention
  G = data * SB (SB = 1e15/206264.806^2), conversion_megajanskys
  recorded not applied (per-frame scalar; all analysis quantities are
  fractional f = R/a so it cancels exactly; muse_skyflat Amend. M1).
- Plane: OLS equal weights on kept blocks, G = a + bx*u + by*v,
  u=(x_c-2043.5)/2043.5, v likewise; residual R = G - plane;
  fractional f = R/a.
- Bright-mask variant: disc radii x2 for AB<19 sources (grid Gb, own
  plane/intercept).
- Stored per frame: G, Gb, C, Cb (npz work/muse_eclipticskyflat/
  grids/), frames_new.csv row incl. prog, filt, texp_class, unit_id,
  unit_type (epoch|strip), epoch_count, date, exp, det, start,
  mjd_mid, exptime, roll_ref, conversion, frac_usable0, nblocks, a,
  bx, by, a_b, bx_b, by_b, badq, status.

## Per-group statistics (frozen; group = prog,filt,texp_class,det)
Adapted from muse_skyflat 03_analyze with texp_class added to every
grouping key; no pooling across texp classes anywhere in primary stats.
- Unit set for a group: its selected units (epochs for P1020_T307,
  strip positions for single-epoch classes) with a non-BADQ frame.
- Arcminute map: 8x8 bins; bin = median of its (up to 16) valid
  128-px sub-blocks f values, valid if >=8 valid; cross-unit-valid
  iff valid on ALL used units. Unit-mean map = mean over units.
- Primary amplitude A8 = RMS of unit-mean arcmin map over
  cross-unit-valid bins (1e-3 units). Secondary A32 likewise at 32x32.
- Split-half reproducibility: units in chronological/strip order;
  early half = first ceil(n/2), late half = rest; r_split = Pearson
  of the two half-mean arcmin maps over cross-unit-valid bins.
- Cross-detector control C2: median Pearson(mean_map_i, mean_map_j)
  over other detectors j of same (prog,filt,texp_class).
- Cross-filter control C3: median Pearson over other filters g of
  same (prog,texp_class) with both maps measurable. Never across texp.
- Cross-texp descriptive D-XT (1020 only, NOT a gate, never pooled):
  Pearson between P1020_T307 and P1020_T120 mean maps for same
  (filt,det), reported separately and labelled cross-exptime-class.
- Rotation control C4: Pearson(mean_map, rot180 mean_map).
- Roll spread per (prog,filt,texp): max-min roll_ref over used units.
- Focal-plane observable: per frame delta = mean f over valid blocks.
  Slot coordinates: per (prog,texp_class), medians of ra/dec per
  detector from that class's FIRST selected exposure L4 catalogue
  (bucket fetch in analyze step is avoided: slot coords instead from
  the _wcs.asdf-free nominal detector layout is NOT available, so the
  slot plane fit uses catalogue medians fetched once per class, 3
  fetches, at analyze time; documented in code). Per
  (prog,filt,texp_class): cross-unit coherence C_fp = mean pairwise
  Pearson of 18-element delta vectors; null = 1000 permutations of
  detector labels within each unit (seed 20261214), real vs null p99;
  plus plane fit of unit-mean delta pattern on slot plane vs same null.

## Controls and planted tests (frozen, all computed/reported)
- C1 block-shuffle: per frame permute kept G values among kept block
  positions (seed 20261214 + global frame index), refit plane,
  recompute f, rerun IDENTICAL pipeline. 20 realisations per group ->
  A8_sh distribution, r_sh distribution; false-positive calibration
  count (realisations passing gates 1+2).
- C2 cross-detector, C3 cross-filter (within texp class), C4 rotation,
  C5 bright-mask dilation (full pipeline on Gb), C6 leave-one-detector
  -out on program-class ensemble medians.
- Planted recovery: P(u,v)=1e-3*(u^2-v^2)/2 added to f grids of ALL
  units of ONE group = first measurable in sorted
  (prog,texp_class,filt,det) order; rerun identical aggregation;
  PASS iff corr(recovered differential mean map, P) >= 0.9 AND
  RMS ratio in [0.5,2.0]. Null plant P=0 on second measurable group.
  Planted failure voids any reproducible-pattern claim.
- Latent/persistence: no single-date source claimed (multi-unit
  aggregate); bounded by block medians + 5-sigma clip + dilation
  variant; direct preceding-exposure pairing NOT RUN (NOT CHECKED,
  reason stated; muse_eclipticpersistence PR1417 measures that term
  separately on these programs).
- Satellite trails: not explicitly masked (limitation); trail-driven
  structure expected to fail split-half.
- Known-object/archive checks: not applicable (no objects/positions).

## Decision rules (frozen thresholds; identical numbers to muse_skyflat)
MEASURABLE iff n_units >= 2 and >=40/64 arcmin bins cross-unit-valid.
REPRODUCIBLE-PATTERN iff ALL:
  1. A8 > 2 x median(A8_sh)
  2. r_split >= 0.5 AND r_split > p95(r_sh)
  3. A8_bright/A8 >= 0.5 AND r_split_bright >= 0.5, bright measurable
Classification per REPRODUCIBLE-PATTERN map:
  DETECTOR-SPECIFIC if r_split - r_xdet >= 0.2
  FIELD-COMMON if r_xdet >= r_split - 0.05
  ORIGIN-UNRESOLVED otherwise
  SYMMETRIC flag if r_rot >= r_split
FILTER-COMMON flag if r_xfilt >= 0.5 (within texp class).
Pixel-level verification (frozen here, BEFORE any finalist exists):
for each REPRODUCIBLE-PATTERN group, re-range-read its L2 frames with
an independent estimator (256-px blocks, per-block 3-pass 4-sigma
clipped MEAN, same mask, own plane, fractional, 2x2-binned to 8x8);
PASS iff corr(verification map, frozen mean map) >= 0.5 over common
valid bins. Applied only to gate passers; changes no threshold above.
Ensemble statement per (prog,texp_class): >=5 of 18 detectors
REPRODUCIBLE-PATTERN in >=2 filters of that class. Epoch claims:
cross-epoch reproducibility is claimable ONLY for P1020_T307;
single-epoch classes are reported as strip-position reproducibility
on one date. FP-PATTERN per (prog,filt,texp) iff C_fp > null p99
with >=2 units.

## Claim discipline (frozen)
Measured vs inferred separate; patterns are "candidate" detector-fixed
residuals; no cause attributed beyond named controls. No EBL/diffuse
claim. Cross-texp D-XT is descriptive only. 1083 stare not measured.

## Machine discipline (frozen)
1 computing worker. Gates per task brief: start only while 1-min load
< 40; never start at >= 48. nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/
NUMEXPR=1 in shell AND top of every script before numpy import; check
own processes <= ~100% CPU after launch. No frame/catalogue retained
(range reads, in memory); retained footprint in
work/muse_eclipticskyflat/ <= 2 GB. kurn only; no Mac compute.

## Deliverables (frozen)
Scripts code/muse_eclipticskyflat/ (01_manifest, 02_measure,
03_analyze, 04_planted, 05_figs, 06_make_entry, 07_pixelcheck, l3io,
run_all.sh, run_gated.sh), outputs work/muse_eclipticskyflat/, figs
PNG <=150 KB each (agent is text-only: figures NOT viewed by agent,
stated plainly; coordinator views via scp — recorded deviation from
muse_skyflat frozen wording, decided here before measurement).
Draft entry skydex/muse_eclipticskyflat/<slug>/ with claim:,
reproduce: naming EVERY staged file, images.figure (viewer figure),
UNKNOWN-OBJECTS explicit; staging <=95 files, <4 MB, <=500 KB/file,
<=150 KB/image enforced by stage script with if-grep-then-exit
leftover-path test, proved with planted bad file in scratch dry run;
offline validator exit 0 in scratch copy. Credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao
and Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao,
Anna Cao and Alex Cao, with the analysis carried out by Muse Ember
1.1 (AI agent) on the public products". No git/PR/publishing.

## Amendment T1 (2026-12-14, timing mechanics only, BEFORE measurement)
Pilot timing on one frame (00_pilot.py, mechanics only; no residual
pattern statistic seen): 9.0-9.6 s per detector-exposure. At the frozen
76 exposures (1368 frames) measurement would take ~3.4 h single-worker.
Single-epoch strip classes are therefore reduced from 4 to 3 units
each (split-half becomes 2-vs-1 units for those classes; all gates and
thresholds unchanged; sensitivity honestly lower for strip classes and
stated in the entry):
- P1020_T120: suffix _0001 of segments at sorted positions 1,5,9
  (was 1,4,7,10): 7x3 = 21 exposures.
- P1083_T294 strip: suffix _0001 of segments at sorted positions 1,4,7
  (was 1,3,5,7): 5x3 = 15 exposures.
- P1020_T307 unchanged: 4 epochs x7 filters = 28 exposures.
New expected total: 64 exposures = 1152 detector-exposures.
Mechanics optimisation verified by pilot PASS (corr 1.000000000,
median|dG|/a 0.0, identical finite mask): clipped() operates on the
usable-values vector; block medians computed in float32. Estimator
semantics unchanged.
