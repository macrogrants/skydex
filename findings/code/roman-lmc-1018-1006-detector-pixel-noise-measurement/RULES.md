# muse_lmcreadnoise - LMC (1018/1006) read-noise / correlated-noise measurement - FROZEN RULES

Frozen 2026-12-14, BEFORE any pixel-noise sigma, lag correlation, err or
var_poisson value was computed for programs 1018/1006 in this search. No
noise statistic of the LMC analysis sample had been looked at when this
file was written. A coverage-only pilot (00_pilot_coverage.py: L4 catalogue
counts, mask fractions and block coverage on 10 detector catalogues, no L2
pixel values read, no noise statistic computed) was run before freezing to
size the crowded-field mask; its outcomes are recorded under Audit outcome.

Read at freeze time: AGENTS_COMMON.md (kurn), progress-muse.md tail
(2026-12-14: wave 28 launch of muse_lmcreadnoise, "yours LMC 1018/1006
only"), PLAN_BACKGROUND.md (1 worker/agent; gates wait at load >=40,
never start at >=48; own folders; house credit; staging limits;
claim:/reproduce:/images.figure requirements), and in full the PR1084
read-noise work (code/muse_readnoise/RULES.md + Amendment 1 + HANDOFF;
entry skydex/muse_readnoise/roman-commissioning-detector-pixel-noise-measurement/)
and its crowded-field adaptation code/muse_bulgereadnoise/RULES.md +
Amendment 1 + scripts (wave 27, bulge 1054), plus the epoch-stability
designs in code/muse_kepreadnoise/RULES.md (E1-E3) and
code/muse_m13readnoise/RULES.md (D1 permutation).

## Novelty gate (checked first, 2026-12-14)
- Skydex index (work/skydex_index/findings.csv): grep for
  readnoise/read-noise/pixel-noise => no hit. skydex_repo/findings file
  names: no read-noise entry besides the PR1084 deep-field entry; no
  LMC noise entry. The only "noise" entries in the index are the
  astrometric-noise telemetry entry (unrelated estimator and data).
- gh PR title searches (macrogrants/skydex): "read-noise" returns only
  PR1084 (Detector pixel noise in 1049/1062/1084); "pixel-noise" and
  "lmc noise" return no PR.
- code/muse_*: read-noise folders are muse_readnoise (PR1084, programs
  1049/1062/1084) and the wave-27 siblings muse_bulgereadnoise (1054),
  muse_kepreadnoise (1087), muse_m13readnoise (1055). No muse_lmcreadnoise
  folder existed (wave-28 launch note in progress-muse.md: folders
  verified absent). Nearest LMC neighbours, explicitly NOT duplicates:
  muse_lmcskyflat (large-scale post-plane sky-flat residual patterns,
  1018+1006; mean pattern, not pixel-scale covariance), muse_skybg
  (PR921: scalar sky levels, 1018 deep frames all BADQ under its primary
  mask - see skybg Amendment 2), muse_lmcpersistence (latent fluxes of
  individual stars, different observable), muse_lmchotpixels (static
  defects), muse_lmccosmic (sharp-pixel cosmic rate).
DEDUP VERDICT: this search is the LMC 1018/1006 adaptation only.
Programs 1049/1062/1084 (PR1084) and 1054/1087/1055 (wave-27 siblings)
are NOT re-measured; no number is pooled with them. STOP-if-duplicate
NOT triggered.

## Audit outcome (schema/coverage only, before freezing)
- 00_audit.py (headers only, no pixel values) on one 1018 F146 and one
  1006 F146 L2 _cal.asdf: arrays data/dq/dq2/err/var_poisson/chisq/dumo
  at 4088x4088, amp33 ([5,4096,128]), border-ref arrays; no var_rnoise;
  conversion_megajanskys 0.21521180868148804 and exposure_time present;
  no documented amplifier mapping to the cal grid. Identical schema
  conclusion to PR1084: within-exposure estimators primary; row/column
  bands are spatial bands only, never amplifiers; cross-exposure same-sky
  pixel differences NOT used (1006 pointings differ between exposures;
  1018 epochs differ by a 12.8 deg roll change, so detector-pixel
  differences across epochs would mix displaced sky structure).
- Coverage pilot (00_pilot_coverage.py, 10 detector catalogues:
  1018 epoch A wfi01/09/18 + epoch B wfi01; 1006 F146/F062/F213
  wfi01/09; 67k-171k catalogue rows per detector, median psf mag
  21.6-22.6): the PR1084 arcsec-disc mask (united with bbox+2) masks
  100.0000% of trimmed pixels on every pilot catalogue (0 usable blocks)
  - at LMC source densities blank-sky masking at deep-field radii is
  impossible, exactly as the muse_skybg Amendment 2 finding for 1018.
  The bulge pixel-halo mask (below) masks 29.6-48.4% of pixels with
  100% of 128-px blocks at >=25% coverage and >=1000 usable px on every
  pilot catalogue (71-97% of blocks even at >=50% coverage).
  => Frozen adaptation: bulge pixel-halo primary mask + core-only
  sensitivity tier + pixel persistence discs + clipping on 128-px block
  residuals, block coverage >=0.25 frozen from the start (pilot-sized,
  not tuned on noise values). Halo mask construction took 3-8 s per
  pilot catalogue.

## Question and claim discipline
Per-detector/program pixel-to-pixel robust sigma in source-masked regions
of the crowded LMC fields (128-px block-detrended sigma_hp, PR1084
definitions), lag-1/lag-2 row/column correlations, robust pair-difference
sigmas, row/column-band tables, scaling with filter/exposure time, the
pipeline err/var_poisson comparison, and - the new 1018 question - the
stability of the per-detector estimators between the two 1018 stare
epochs (2026-11-17 vs 2026-11-29/30, about 12 days apart, same filter
F146, same exposure time 66.41188 s, roll differs by 12.8 deg).
Instrumental measurement ONLY. The total pixel sigma in crowded pixels
contains sky photon noise, unresolved/undetected faint-star flux and PSF
wings beyond the masks, and any pipeline correlation; it is NOT equated
with electronic read noise. No amplifier claim (no mapping documented).
No astrophysical claim. Per-detector differences are confounded by the
LMC crowding structure (each detector tile sits at a different LMC
surface density, and 1006 pointings place different sky on a detector
from filter to filter); they are reported descriptively with mask
coverage, never attributed to hardware alone. No source is claimed, so
the latent-image source test does not apply as a source gate; the frozen
persistence mask below is still applied.

## Sample (frozen algorithm)
Programs 1018 and 1006 only. Imaging filters only (PRISM excluded; none
present in either index).
### Program 1018 (F146 stare; epoch stability)
Source: data/index/exposures_1018.csv, filt F146, quality OK,
exptime > 60 s (the 66.41188 s stare; the single 18.97482 s OK exposure
is thereby excluded, recorded, never sampled), dither NONE (all).
Epoch A = start date 2026-11-17 (216 exposures). Epoch B = start
>= 2026-11-29 (648 exposures of 2026-11-29/30). Per epoch: drop the
chronologically first OK exposure of the epoch (mechanical guard), then
take 5 exposures at sorted-order indices round(k*(N-1)/4), k=0..4, of the
remaining pool (Kep design; start order only - no pixel, pointing or
noise property enters). All 18 detectors (wfi01..wfi18) at every sampled
exposure. Tier labels: epochA / epochB. Expected 10 exposures x 18 = 180
detector-exposures.
### Program 1006 (8-filter mosaic survey; PR1084 design)
Source: work/transients/followup/CT1_third_roman_visits.csv rows with
prog==1006, de-duplicated by exp (744 exposures, 2026-11-09..10; the
same index muse_lmcpersistence and muse_lmcskyflat used). Columns used:
exp, filt, start, mjd_mid, exptime. No quality column exists in that
list (the 03_exposure_index builder was deliberately NOT run: it
downloads 744 headers with a wide thread pool, incompatible with this
brief's 1-worker rule), so no quality screen is applied and the absence
is a stated limitation (as in muse_kepreadnoise). Filters: f062, f087,
f106, f129, f146, f158, f184, f213 (exptime 66.41188 s except F146
60.08694 s, taken per exposure from the index). Per filter: earliest
date = 2026-11-09, latest date = 2026-11-10; per (filter,date) drop the
chronologically first exposure (mechanical guard), then take the first
remaining. Earliest tier: all 18 detectors. Latest tier: frozen subset
wfi01,wfi04,wfi07,wfi10,wfi13,wfi16 (PR1084 design). Tier labels:
earliest / latest. Expected 8 filters x (18+6) = 192 detector-exposures.
### Totals
Expected 372 detector-exposures in 26 exposures. 01_manifest.py
implements exactly this algorithm and lists any deviation; nothing is
patched silently after seeing noise values. date = start date of the
exposure; exptime always from the index/header per exposure.

## Units (frozen; PR1084/skybg Amendment 3)
SB [nJy/arcsec^2] = data_cal * conversion_megajanskys * 1e15/206264.806^2
per frame (conversion from that frame header); err by the same factor,
var_poisson by its square. Raw-frame exptime and conversion tabulated
per frame.

## Masking (frozen; bulge crowded-field adaptation, pilot-sized)
Base (both programs, both tiers): data finite; dq==0 and dq2==0.
Catalogue mag from psf_flux: m = 31.4 - 2.5*log10(psf_flux) where positive.
- PRIMARY (halo) mask: union over catalogue sources of (a) bbox expanded
  by 1 px, and (b) disc of pixel radius by mag: m<15:40, 15<=m<16:25,
  16<=m<17:15, 17<=m<18:9, 18<=m<19:5, m>=19 or non-finite mag:3.
- CORE (sensitivity) mask: union of bbox+1 and a 3-px disc for every
  catalogue source. The core tier is a sensitivity rung on the same
  frame, not a second sample.
- Persistence: preceding same-program exposure on the same detector
  (largest start before this exposure in the program index - exposures_
  1018.csv for 1018, the CT1 list for 1006 - any filter): discs radius
  9 px around m<17 sources and 5 px around 17<=m<19 sources in that
  catalogue, applied in both tiers. If unfetchable: persist_unknown flag,
  no discs, frame stays. Added-pixel count recorded.
- Residual clipping (adaptation replacing PR1084 global raw clipping):
  after a first 128-px block-median subtraction on the trimmed grid, two
  symmetric passes remove kept-block pixels with |residual - median| >
  5*1.4826*MAD (recomputed each pass); block medians and the kept-block
  set are then recomputed once on the clipped usable set.
Satellite trails not explicitly masked (clipping/coverage mitigation only).
BADQ (frozen): frac_base<0.20 (primary base usable fraction before
clipping) or kept primary blocks<100 or non-finite sigma_hp => listed
BADQ, excluded from group medians. No frame excluded for its noise value.
Per-frame mask fractions and kept-block counts are reported so coverage
selection can be audited. Block kept if usable coverage>=0.25 and
n>=1000 usable px (pilot: ~100% of blocks pass on every pilot catalogue).

## Estimators (frozen; PR1084 definitions unless stated)
Trim to 3968x3968 (31x128 blocks/side). Block = 128x128 px tiles from
origin. Residual = pixel - block median. Per frame and per tier
(primary fields carry the PR1084 names; core fields suffixed _core):
- sigma_global: whole-detector robust sigma of clipped usable pixels
  (diagnostic in crowded fields; not comparable to deep fields).
- sigma_hp: 1.4826*MAD of residuals over usable pixels in kept blocks.
- sigma_blockmed: median over kept blocks of block robust sigma.
- Lag-1 and lag-2 row/col: same-block neighbouring pairs (even-start
  stride-2 pair sample, PR1084 Amendment 1), Pearson rho on residual
  pairs and robust pair-difference sigma sigma_diff =
  1.4826*MAD(diff)/sqrt(2); rho_fromdiff1 derived, clipped to [-1,1].
- Bands (primary tier only): 8 row and 8 column bands (496 px each):
  sigma_hp, rho1 row/col, sigma_diff1 row/col per band.
- Pipeline (primary usable, every-4th-pixel grid): err_med,
  sqrt(median var_poisson), excess_var_paired =
  median(err_cal^2 - var_poisson_cal)*factor^2, implied excess sigma
  (signed excess variance kept as a column). Units verdict frozen:
  consistent only if the pooled median err_med/sigma_global lies in
  [0.8, 1.25]; otherwise the err comparison is reported as
  unit-inconsistent and no decomposition claimed.
Aggregation: medians/MADs over frames per (program,filter) and per
(program,filter,tier), per detector (within-exposure normalised:
frame value / median over detectors of the same exposure), never pooled
pixels. Scaling descriptive per (program,filter) group: median sigma_hp /
sigma_diff / rho vs exptime and vs median level, plus group-median
correlation with sqrt(level/exptime); no read+photon decomposition
claimed from scaling alone.

## Epoch stability (1018; frozen analysis, the new question)
Tier epochA (2026-11-17) vs epochB (2026-11-29/30), same F146/66.41188 s.
- E1 pooled: per-epoch medians/MADs (good frames) for sigma_hp,
  sigma_global, sigma_diff1 row/col, rho1 row/col, err_med, implied
  excess and median level; epochB/epochA ratios of medians tabulated.
- E2 per-detector paired: per-detector within-exposure-normalised
  sigma_hp median per epoch (n frames per detector per epoch stated);
  paired epochB-minus-epochA differences across the 18 detectors
  (median difference, count positive). A detector is flagged
  epoch-unstable (descriptive only) iff |norm_B - norm_A| > 0.10 (the
  PR1084/anomaly 10% scale).
- D1 epoch-label permutation (summary): per detector, epoch labels
  permuted among that detector's good 1018 frames 999x (seed 20261214);
  null distribution of |log10(median sigma_hp_norm epochB / median
  sigma_hp_norm epochA)|. A detector is flagged date-unstable iff its
  normalised epoch-median ratio is outside [0.9, 1.1] AND its observed
  |log10 ratio| exceeds the 99th percentile of its own permutation null.
  Descriptive flag only; all ratios tabulated regardless.
- D2 within-epoch trend (descriptive only, no gate): Pearson r between
  sampled-exposure order within the epoch and the per-exposure median
  sigma_hp over good detectors, per epoch; and versus median level.
E1-E2/D1/D2 are computed on program 1018 only. For 1006 the
earliest/latest tier split (C5) is tabulated per filter; its pointings
differ between tiers, so no same-pointing stability claim is made there.

## Controls (frozen; computed in the same pass where stated)
C1 Shuffled-pixel null (primary residuals, seed 20261214+17*frame+1):
   identical lag-1/diff estimators on permuted residuals. Expect |rho|~0.
C2 Synthetic white Gaussian field at measured sigma_hp on the same usable
   kept positions (seed +2): expect rho~0 and sigma_diff ~= sigma_hp.
C3 Detector-label permutation null (summary stage): within each
   (program,filter,tier) group, detector labels shuffled among frames
   999x (seed 20261214); spread (std of per-detector within-exposure-
   normalised medians) vs null, for sigma_hp_norm and rho1_row. A
   detector is flagged anomalous only if its pooled normalised-median
   deviation exceeds 10% from 1 AND the observed pooled spread exceeds
   the 99th percentile of the permutation null. Flags descriptive;
   crowding confounding stated wherever used.
C4 Planted synthetic fields through the identical estimator
   (03_planted.py, BEFORE the real measurement in run_all.sh):
   (i) white300: |rho1_row|,|rho1_col| <= 0.05 and sigma_diff ratios in
       [0.9, 1.1];
   (ii) smoothed (white300 convolved [1,2,1]/4 in both axes, twice):
       rho > 0.25 both axes, sigma_diff/sigma_hp < 0.9, shuffled |rho|<=0.05;
   (iii) crowded-white: white300 plus 1500 Gaussian stars (sigma 0.9 px,
       peak fluxes log-uniform 300..30000) on a 1024x1024 field, masked
       with the primary pixel-halo radii keyed to injected peak tiers
       (peak>=30000:15px, >=10000:9px, >=3000:5px, else 3px) plus the
       frozen residual-clipping path: PASS requires sigma_hp/300 in
       [0.8, 1.25], |rho1| <= 0.15 both axes, sigma_diff1/sigma_hp <= 1.1;
   (iv) crowded-smoothed: same stars on the smoothed field: PASS requires
       rho1 > 0.25 both axes.
   Failure of (i) or (ii) voids any correlation claim. Failure of (iii)
   voids any claim that the LMC rho/sigma are crowding-clean; the measured
   values are then reported as crowding-contaminated upper envelopes with
   the planted bias numbers stated. All outcomes are reported either way.
C5 Tier splits tabulated side by side: 1018 epochA/epochB (E1) and 1006
   earliest/latest per filter.

## Anomaly flags (frozen, descriptive only)
Frame: robust |z|>5 within its (program,filter,tier) group (median/MAD
over frames) for sigma_hp or rho1_row. Detector: C3 rule. 1018
epoch-unstable: E2 rule; date-unstable: D1 rule. No ad-hoc outlier removal.

## Machine discipline (brief overrides; kurn only)
NO Mac compute; all execution on kurn. 1 computing worker. Gates: wait
while 1-min load >=40 before a compute step; never start at >=48 (the
gated launcher re-reads load at launch and exits 75 if closed).
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR_NUM_THREADS=1 in shell
and at the top of every script before numpy import. No process >20 GB.
Range reads only for L2; no frames retained on disk; L4 catalogues read
in memory only and discarded. Own folders only: code/muse_lmcreadnoise/,
work/muse_lmcreadnoise/, skydex/muse_lmcreadnoise/. No git/PR/publishing.

## Deliverables
code/muse_lmcreadnoise/: 00_audit.py, 00_pilot_coverage.py, 01_manifest.py,
02_measure.py (frames.csv, bands.csv), 03_planted.py (planted.csv),
04_summary.py (per-(program,filter), tier/epoch, per-detector,
epoch-stability, permutation, coverage, scaling and control tables +
2 figures <=150KB each), 05_make_entry.py (draft entry with claim:,
reproduce: naming EVERY staged file, images.figure), l3io.py (copied
from muse_readnoise), RULES.md, run_all.sh, run_gated.sh, stage script
under skydex/muse_lmcreadnoise/. Draft entry slug:
roman-lmc-1018-1006-detector-pixel-noise-measurement, viewer data-plot,
images.figure set, coords null. Limits: <=95 files, <4 MB total,
<=500 KB/file, <=150 KB/image; stage script enforces them and the
leftover-path test in if-grep-then-exit form, proven with a planted bad
file in a scratch dry run; offline validator exit 0 required.
HANDOFF.md in work/muse_lmcreadnoise/ kept current.
Credit exactly: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
