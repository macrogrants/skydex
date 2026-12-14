# muse_lmcflatpix — per-pixel flat-field gain maps, LMC 1018+1006 — FROZEN RULES

Frozen 2026-12-14T16:08Z (kurn clock), BEFORE any per-pixel gain statistic
(split-half covariance/correlation, gain-map RMS, band reproducibility)
was computed for this search. What had been done at freeze time: read
AGENTS_COMMON.md, PLAN_BACKGROUND.md (kurn copy), progress-muse.md tail
(kurn), and in full the muse_lmcskyflat RULES.md/HANDOFF.md (kurn) and
the muse_skyflat RULES.md (PR1428 method, kurn), the muse_starflat
RULES.md novelty/estimator sections (kurn), and the muse_lmcgain
RULES.md relation-to-grids section (kurn). Mechanics-only pilot before
freezing (2 frames, 1006 F146 wfi07 + 1018 F146 wfi07, no gain statistic
computed or viewed): frame shape 4088x4088, per-frame segment timings
(data ~2.4-3.8 s, dq+dq2 ~0.7 s, catalogue columns ~0.6-3.4 s, bbox mask
~1.1-1.4 s incl. a diff-array closing-corner bug found and fixed in the
pilot before any statistic; corrected usable fractions 0.459/0.491,
consistent with muse_lmcskyflat Amendment C1), per-frame data median /
MAD levels used only to set the covariance-based gate form below.
Novelty/dedup checks below. Exposure metadata only from the existing
muse_lmcskyflat sample/frames tables (read-only reuse, no new sample
selection from sky images).

## Novelty gate (checked first, 2026-12-14) — PASS, stop-and-report NOT triggered
DISTINCTION (the point of this entry): the skyflat series
(muse_skyflat PR1428 deep fields; muse_lmcskyflat LMC 1018+1006;
bulge/kep/m13/ecliptic/1043/1061/1007 siblings) measures LARGE-SCALE
(arcminute, 8x8-bin / 128-px-block) post-plane residual background
PATTERNS per (program,filter,detector). This entry measures PER-PIXEL
(pixel-to-pixel) flat-field GAIN: the detector-frame stack of
plane-normalised, source-masked sky pixels at native 4088x4088
resolution, per detector, and its split-half reproducibility at pixel
level and per pixel-coordinate-prefix band. No 128-px block, no
arcminute bin and no plane-residual pattern is the observable here;
the per-frame plane (from the published muse_lmcskyflat block grids)
is used only as the normalisation that removes the large-scale term
so the pixel-to-pixel term is what remains.
- muse_starflat (PR1076, the closest neighbour): multiplicative
  point-source sensitivity from L4 CATALOGUE fluxes of repeat stars,
  in 8x8 bins of 511 px (its RULES: "catalogue level, not pixel
  stamps"; "Pixel level is therefore NOT used"), deep fields
  1049/1062/1084 only. Not per-pixel, not sky-pixel stacks, not LMC.
- muse_*gain series (deep/bulge/kep/m13/lmc/1043/ecliptic/1007/1026):
  per-amplifier SEGMENT level steps (32 channels x 128 columns) from
  the skyflat block grids and pixel strip means. Segment means, not
  pixel-to-pixel gain; the LMC member (muse_lmcgain) reuses the
  muse_lmcskyflat grids read-only and quotes their 2D patterns.
- muse_lmcreadnoise: per-pixel NOISE (high-pass sigma, lag-1 rho) and
  row/column bands in LMC 1018/1006. Noise scatter, explicitly "bands
  are spatial bands only, never amplifiers"; no gain/flat quotient,
  no stacked response map.
- muse_lmcskyflat (same fields, same exposures pool): 128-px block
  medians -> 8x8 arcminute post-plane patterns, 0/162 reproducible.
  Its per-pixel content is nil by construction (block medians).
  Quoted here only as the plane source and sample pool; its A8/r
  values are NOT re-measured or pooled into any gain statistic.
- Skydex index on kurn (work/skydex_index/findings.csv, 1003 rows,
  CSV-parsed): no entry with flat/gain in id or name (the sole "gain"
  substring hit is "Capricornus" in an unrelated tracklet entry);
  program-1018 rows are catalogue/transient/variable topics, none a
  flat or gain product. skydex_repo/findings/ file names: no
  flat/gain entry. Whole-tree targeted greps for "per-pixel flat /
  pixel-to-pixel / flat-field gain / gain map" in the skyflat,
  starflat and lmcgain code: no hits. Folders code/muse_lmcflatpix,
  work/muse_lmcflatpix, skydex/muse_lmcflatpix verified absent before
  this task.
- If a per-pixel flat-field gain product for Roman LMC 1018/1006 (or
  any-field equivalent at native pixel resolution from stacked sky
  exposures) exists in a source not reachable above, this entry is a
  duplicate and the coordinator should stop it; no such product was
  found in any of the checks recorded here.
This is a non-positional instrument measurement; no cone search
applies and the Skydex index was NOT rebuilt (read-only parse of the
existing index, recorded here).

## Question (frozen)
Stacking source-masked, plane-normalised sky pixels from dithered /
multi-epoch L2 exposures of LMC programs 1018 and 1006 in the
DETECTOR frame, is there a reproducible PER-PIXEL gain pattern
(pixel-to-pixel response, gain map = 1 + mean fractional deviation)
per (program,filter,detector) — i.e. does the same detector pixel
sit high/low relative to its neighbours in independent exposure
halves taken at different pointings (1006 scan) or, for 1018, in the
two epochs separated by 12 days, 12.8 deg of roll and ~64 arcsec of
pointing? Passing groups are flat/gain MEASUREMENTS; no cause
(pixel QE, amplifier, crosstalk) is attributed under any outcome and
no astrophysical source is claimed. The UNKNOWN-OBJECTS table is
expected empty; the headline is the per-group verdict + reproducible
amplitude / sensitivity-floor table.

Stated discrimination limits (from muse_lmcskyflat RULES metadata):
- 1006 roll span is only ~0.93 deg per filter; reproducibility there
  rests on pointing (scan) changes between exposures (66-330 arcsec
  steps), which move sky structure by hundreds of pixels in the
  detector frame while a detector-pixel gain stays fixed. That is
  the separation the stacked-sky estimator uses.
- 1018 within an epoch is a same-pointing stare (centroid drift
  ~1 arcsec): within-epoch halves cannot separate detector-fixed
  gain from sky-fixed structure (unmasked wings repeat). The 1018
  split is therefore FROZEN as epoch A vs epoch B (chronological
  halves of the selected 3+3 are exactly the epochs), and only the
  cross-epoch covariance gates; within-epoch splits are not computed.
- Pilot levels (mechanics): per-pixel fractional scatter per frame is
  ~0.2 (MAD/median ~0.15-0.17 on the two pilot frames), so a single
  exposure's per-pixel gain signal (~<=1%) is far below per-pixel
  noise. Reproducibility is therefore judged on the split-half
  COVARIANCE over millions of pixels (cov = reproducible variance),
  NOT on r_split >= 0.5 as in the arcminute series (there each bin
  averages ~16k pixels; here it does not). r_split is reported per
  group and band; the frozen gates below are covariance gates with
  shuffle/independence floors, set from the pilot noise level BEFORE
  any covariance was computed.

## Sample (frozen algorithm, from the muse_lmcskyflat tables only)
Read-only reuse of work/muse_lmcskyflat/sample.csv (60 exposures,
selected and frozen there) and frames_new.csv (per-frame plane
coefficients a,bx,by in G=data*SB units, conversion, BADQ/status).
Sub-selection for this product (timing mechanics from the pilot;
minimises re-reads at fixed group coverage — every
(program,filter,detector) group of muse_lmcskyflat is retained):
- 1006 (8 filters x 6 sample exposures, chronological): select
  indices [0,2,3,5] per filter (4 exposures; early half = first 2
  selected, late half = last 2 selected).
- 1018 F146 (epoch A 6 sample exposures, epoch B 6): select indices
  [0,2,4] within each epoch (6 exposures; early half = epoch A,
  late half = epoch B).
- Expected total: (8x4 + 6) = 38 exposures x 18 detectors = 684
  detector-exposures; groups: (1018,F146,det) x18 + (1006,filt,det)
  x144 = 162 groups. Deviations (missing BADQ frames in
  frames_new.csv) are reported by the manifest script, not patched;
  a frame with status != OK or BADQ in frames_new.csv is excluded
  from its group stack and counted.
- Frame quality (mechanical): a detector-exposure is usable if its
  frames_new.csv row is OK/not BADQ and its re-read usable fraction
  is >= 0.10 (same crowded-field rule as muse_lmcskyflat). No frame
  is excluded because of its pixel values beyond the frozen clip.

## Per-frame estimator (frozen)
- L2 _cal.asdf range reads (data, dq, dq2) in memory only
  (code/muse_lmcflatpix/l3io.py, copied verbatim from
  muse_lmcskyflat; nothing retained). L4 catalogue via remote
  bbox columns only (catread.py, same copy), in memory only.
- Usable pixel: finite data, dq==0 and dq2==0, outside the catalogue
  bbox mask (bbox expanded by 2 px; the muse_lmcskyflat Amendment C1
  primary mask — magnitude discs saturate at LMC densities, measured
  there and in the pilot usable fractions 0.46-0.49); then two
  symmetric 5-sigma robust clipping passes (median +/- 5*1.4826*MAD
  over usable pixels, recomputed per pass, as muse_lmcskyflat).
- Normalisation: plane model from the SAME frame's muse_lmcskyflat
  block-plane coefficients (a,bx,by; G = data*SB, SB = 1e15/206264.806^2):
  P(x,y) = a + bx*u + by*v, u = (x-2043.5)/2043.5, v likewise (pixel
  centres, x = column index 0..4087). Fractional deviation
  f = data*SB/P - 1. Per-frame scalars cancel in f; no new plane is fit.
- Stacking: per (program,filter,detector) group, accumulate over the
  group's selected frames: sum and count of f over usable pixels,
  separately for early half, late half, and full; plus two
  roll-shuffled accumulators (below). Mean maps: early = sum_e/cnt_e
  (cnt_e>=1), late likewise, full = (sum_e+sum_l)/(cnt_e+cnt_l).
  Gain map (full) = 1 + full_mean_f. No frame, catalogue or full
  stack is retained except the three frozen exemplar crops (below).
  Accumulators are float32 sums / int16 counts in memory per group
  only, freed between groups.
- Pixel validity: split-valid = cnt_e>=1 AND cnt_l>=1. Primary-valid
  (1006) = cnt_total>=3 of 4; primary-valid (1018) = cnt_total>=4 of 6
  AND cnt_e>=1 AND cnt_l>=1 (both epochs contribute). All RMS /
  covariance statistics are over primary-valid pixels unless stated;
  split statistics over split-valid pixels. Counts and valid fractions
  are reported per group (a stated limit: dithered masks make the
  valid set frame-selection dependent at the margins).
- Exemplar crops (frozen): central 1024x1024 px crop (rows/cols
  1532:2556) of early/late/full mean-f maps saved for exactly three
  groups — (1006,F146,wfi07) [planted group], (1018,F146,wfi07),
  (1006,F062,wfi01) [first group] — as one npz in work/. Figures are
  drawn from these crops and the summary tables only.

## Per-group and per-band statistics (frozen)
Notation per group: E, L = early/late mean-f maps; F = full mean-f map;
S1, S2 = roll-shuffle full-stack mean-f maps (below).
- A_pix = RMS of F about its median over primary-valid pixels.
- A_sh1/A_sh2 = RMS of S1/S2 about their medians over the same pixels
  (validity by each shuffle stack's own rolled counts >= the primary
  count rule applied to rolled halves; pixels where a shuffle map is
  undefined are excluded from that shuffle RMS only).
- cov_split = covariance(E, L) over split-valid pixels (means over
  that set); A_repro = sqrt(max(cov_split, 0)); r_split = Pearson(E, L)
  over split-valid pixels. var_e, var_l = variances of E, L over
  split-valid pixels; N_split = their count.
- Independence floor: sigma_cov = sqrt(var_e*var_l/N_split).
- Shuffle covariances: cov_roll_k = covariance(E_roll_k, L_roll_k),
  k=1,2, over pixels split-valid in that shuffle stack;
  cov_roll_med = median(|cov_roll_1|, |cov_roll_2|).
- Pixel-prefix bands (frozen): 16 tiles of 1022 px (edges
  0,1022,2044,3066,4088 both axes; tile index = rowband*4+colband,
  the coordinate prefix of the pixel), 8 row bands and 8 column bands
  of 511 px. Per band: N, cov_band, r_band, A_repro_band, A_pix_band
  (full-map RMS in band), all over the band's split-valid pixels
  (cov/r/A_repro) resp. primary-valid pixels (A_pix).
- Band floors: sigma_cov_band from that band's var_e/var_l/N.

## Shuffle nulls (frozen)
- C1 roll-shuffle (stack-level): for each frame, the f array (NaN
  where unusable) is rolled by a per-frame offset before accumulation
  into the shuffle stacks: S1 offset = (dy,dx) =
  ((frame_seed*7919) mod 2048 + 512, (frame_seed*104729) mod 2048 + 512)
  with frame_seed = a running index over the whole measurement in
  manifest order (deterministic; recorded in the code); S2 uses the
  negative offsets. Rolled counts accumulate identically (counting
  finite rolled f). A roll is a permutation of pixel values that
  destroys pixel identity across frames while preserving each
  frame's value distribution and within-frame spatial correlation;
  S1/S2 RMS and cov_roll are the operative noise floors.
- C2 post-hoc pixel permutation (correlation null, reported
  descriptively in analyze): on a deterministic subsample (every
  64th split-valid pixel in raster order) of each group's E/L maps —
  note maps are not retained, so C2 is computed INSIDE the stack pass
  per group: 20 permutations of L values over the subsample
  (seed 20261214+group_index), r_perm distribution recorded. (This is
  the only statistic computed per group beyond the frozen list.)
- Planted pixel-gain recovery (frozen): pattern P = per-pixel
  Gaussian, clipped at +/-5 sigma, centred, scaled to RMS exactly
  0.01 over all 4088x4088 pixels (rng seed 20261214). For the planted
  group (1006,F146,wfi07) (first measurable group in sorted order if
  it is unmeasurable), re-stack its selected frames twice in one
  pass — real data, and data multiplied by (1+P) before
  normalisation (same masks, clips recomputed per version, same
  plane) — and compare D = mean_f_planted - mean_f_real over the
  planted stack's primary-valid pixels. PASS iff corr(D, P) >= 0.9
  AND RMS(D)/RMS(P over those pixels) in [0.5, 2.0]. Null plant P=0
  reported (D identically 0 by construction; operative null is C1).
  Planted failure voids any REPRODUCIBLE-PIXEL-GAIN claim.
- Median-stack pixel verification (threshold frozen HERE): for each
  group passing all gates, re-stack its frames with the per-pixel
  MEDIAN over frames (same masks/clips/plane; stack held in memory
  for that group only) and PASS iff corr(median full map, mean full
  map F) >= 0.5 over primary-valid pixels. Groups failing are
  reported FAIL and excluded from the headline pass count.
- Latent/persistence: the claimed quantity is a multi-exposure
  detector-frame aggregate; sparse latents are bounded by the
  source mask + 5-sigma clip and, for 1018, by the cross-epoch split
  (latents fall on different detector pixels after the roll/offset).
  A direct preceding-exposure pairing is NOT run (NOT CHECKED,
  reason: aggregate measurement as in muse_lmcskyflat).
  Satellite trails are not explicitly masked (stated limitation);
  trail pixels are single-frame and enter at most one half, so they
  dilute rather than create split covariance.
- Known-object/archive checks: not applicable (no objects/positions
  claimed); stated in the entry.

## Decision rules (frozen thresholds)
A group is MEASURABLE iff >=2 selected frames per half are OK/usable,
N_split >= 1,000,000 and primary-valid pixels >= 1,000,000.
A measurable group is REPRODUCIBLE-PIXEL-GAIN iff ALL:
  1. Covariance gate: cov_split > 10 * max(cov_roll_med, sigma_cov)
     (variance ratio; amplitude ratio > ~3.2 against both floors).
  2. Band breadth: >= 12 of 16 tiles have cov_band > 0, AND the
     median tile A_repro_band > 0.
  3. Correlation gate: r_split > 5/sqrt(N_split) (the independence
     null scale; reported with r_perm p95 from C2).
  4. (1018) the split IS the cross-epoch split by construction
     (gate 1 is the epoch gate; no separate within-epoch claim).
Everything else is reported as a measured amplitude/limit:
A_pix with its shuffle RMS floors, and A_repro (or its floor
sqrt(max(cov_roll_med, sigma_cov)) when cov_split <= 0) as the
per-group sensitivity to reproducible pixel gain. Counts at each
gate are reported. No ensemble/majority claim is frozen (162 groups
are reported individually; any >=5/18-detector pattern in a
(program,filter) is described, not gated).

## Machine discipline (frozen)
kurn only, NO Mac compute (scripts authored in the synced tree,
scp'd, every execution on kurn; only viewing of kurn-produced
figures on the Mac). 1 computing worker. Gates: wait while 1-min
load >= 40, NEVER start at load >= 48. nice -n 19 ionice -c3;
OMP/OPENBLAS/MKL/NUMEXPR = 1 in shell AND at top of every script
before numpy import. No frame/catalogue/full stack retained; work
footprint <= 2 GB. Own folders only: code/muse_lmcflatpix/,
work/muse_lmcflatpix/, skydex/muse_lmcflatpix/. No git/PR/publishing.

## Deliverables (frozen)
Scripts in code/muse_lmcflatpix/ (00_manifest, 01_stack, 02_analyze,
03_planted, 04_pixelcheck, 05_figs, 06_make_entry, l3io+catread
copies, pilot_mechanics, run_all.sh, run_gated.sh); outputs in
work/muse_lmcflatpix/; PNG figures <=150 KB each (sizes checked;
figures viewed by the agent on the Mac after scp from kurn);
HANDOFF.md in work/muse_lmcflatpix/ updated at each stage; draft
entry in skydex/muse_lmcflatpix/<slug>/ with claim:, reproduce:
naming EVERY staged file, images.figure (viewer figure); staging
<=95 files, <4 MB total, <=500 KB/file, <=150 KB/image enforced by
the stage script with if-grep-then-exit leftover-path test, proved
with a planted bad file in a scratch dry run; offline validator
(scripts/check_finding.py --offline) in a scratch copy, exit 0;
tables concatenated with ### headers. Credit exactly: discoverer
"@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao and Alex
Cao, with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao, Anna Cao
and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI
agent) on the public products". Progress line appended to
progress-muse.md on kurn at major stages (own line only).

## Amendment H1 (dated 2026-12-14T16:12Z, BEFORE any further group statistic; estimator-definition correction)
Trigger (seen on kurn, stack log line 1 only): the first completed
group (1006,F062,wfi01) printed A_pix=0.22981, A_repro=0.03188,
r_split=0.0071 at 44 s/group. No other group's statistic had been
computed or viewed when the stack was stopped (log had exactly one
completed group; the second was in progress and was discarded with
the first group's outputs, stack restarted clean).
Diagnosis (definition, not a threshold): the frozen covariance over
raw mean-f maps mixes spatial scales. The 128-px-block residual
structure of the crowded LMC fields (muse_lmcskyflat A32 values are
~4e-2 fractional) is spatially correlated over ~10^4 pixels, so even
a small early/late alignment of block-scale residuals contributes
covariance ~ (3e-2)^2, swamping a <=1e-2 pixel-to-pixel gain
covariance while r stays ~0.007. The question frozen above is
pixel-to-pixel response, so the gated covariance must be formed on
the high-pass (pixel-to-pixel) component only.
Amendment (no gate NUMBER changes; the same three gates are applied
to the high-pass statistics):
- High-pass operator H8: for a mean-f map M with validity mask V,
  divide the detector into aligned 8x8-px blocks (4088 = 8*511
  exactly); block mean = mean of M over V-pixels in the block
  (block valid iff >=32 of 64 pixels valid); H8(M) = M - blockmean,
  defined on V-pixels in valid blocks. Subtracting the 64-pixel
  local mean attenuates an independent per-pixel gain variance by
  only the known factor (1 - 1/64) in expectation; no correction is
  applied (conservative, stated).
- Gated statistics use H8 maps: cov_split, r_split, A_repro,
  var/sigma floors, both roll-shuffle covariances and RMS floors,
  and all tile/row/col band covariances are computed on H8(E),
  H8(L), H8(F) and the H8 roll maps respectively. split-valid_h =
  split-valid AND H8-valid in both halves; primary-valid_h =
  primary-valid AND H8-valid in full and both halves. MEASURABLE
  thresholds unchanged, applied to the _h counts.
- Raw (all-scale) covariance/r/A_repro/RMS are still recorded per
  group as *_raw descriptive fields (they describe the block-scale
  term already measured by muse_lmcskyflat; they gate nothing).
- Planted test and median-stack verification (below) are unchanged:
  the plant is per-pixel white by construction, so its H8 component
  is the plant minus its 8x8 block means (RMS 0.01*sqrt(63/64) =
  0.00992); the planted PASS criteria are evaluated on D vs P as
  frozen (corr is scale-free; the ratio tolerance [0.5,2] absorbs
  the 0.8% attenuation). The pixelcheck corr (median vs mean full
  maps) is likewise evaluated on the raw maps as frozen, since both
  maps share the same block-scale term; the corr of their H8 maps
  is also recorded.
- The first completed group is discarded and the stack restarted
  from group 1 under H1; its printed log line above is the only
  statistic seen before this amendment.

## Amendment P1 (dated 2026-12-14, after the frozen planted run; diagnostic only, headline verdict unchanged)
Seen before this amendment: the frozen planted run (03_planted.py,
independent 5-sigma clips recomputed per version) on
(1006,F146,wfi07), 4 frames, 4,210,165 valid pixels:
corr(D,P) = 0.82728, RMS(D) = 0.012480, RMS(P) = 0.009995,
ratio = 1.2486 — FAIL against the frozen corr >= 0.9 (ratio PASS).
Per the frozen rule, this failure voids any
REPRODUCIBLE-PIXEL-GAIN claim; that consequence stands regardless
of this amendment and is the headline planted verdict
(planted.csv). Diagnosis: with clips recomputed per version,
pixels near the 5-sigma boundary enter one stack and not the
other, so D contains frame-subset noise (per-frame fractional
scatter ~0.3) unrelated to the plant — a differential-design
mechanics flaw in the test, not evidence about the pipeline's
ability to stack a gain pattern. A diagnostic rerun
(03b_planted_commonclip.py) holds the real-data usable mask/clip
fixed for both versions (the design muse_skyflat used by adding
its plant to masked grids), with thresholds unchanged. Its result
is reported alongside v1 in tables.txt and diagnoses the failure
mode; it does NOT retroactively pass the frozen planted test and
no group is claimed on its basis.

## Amendment log
H1 above (2026-12-14T16:12Z); P1 above (2026-12-14, diagnostic
only). Later amendments will be dated here with reason and a
statement of what had been seen, before any gate value changes.
