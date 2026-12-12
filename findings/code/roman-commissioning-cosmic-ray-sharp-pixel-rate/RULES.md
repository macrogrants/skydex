# muse_cosmicrate RULES - FROZEN 2026-12-12T20:50Z (before main census counting)
Amendments after this file must be dated with reason; pilot/calibration data below are EXCLUDED from census counts.

## Novelty check (first, 2026-12-12)
grep -i cosmic over README.md, progress-muse.md, skydex/, skydex_repo/ findings:
no Roman cosmic-ray rate/census entry exists. Only anecdotal CR mentions
(single-pixel artefacts, jump-flag examples). Proceed; scoped to searched
exposures only, no full-release claim.

## Pilot/calibration set (excluded from all rates)
- P1: 1018 r0101801003001001001_0001 wfi01 F146 66.41s (+L4 cat)
- P2: 1084 r0108408002001001001_0001 wfi01 F158 294.11s (+L4 cat)
Pilot findings that set the cuts below: catalogue stars (psf_flux>2e4,
sig>=12, n=2930 LMC + 154 deep) have sum3_ratio median 3.0-3.2, 5th pct
2.47; ZERO pass sum3<=1.90. Saturated/bright stars have neigh_max_ratio
median 0.55-0.72. DQ HOT (2048) and WARM (4096) pixel sets are identical
in P1 and P2 (81190 and 129620 px, Jaccard 1.0): static reference maps.
JUMP_DET (4) sets overlap only 1.9 percent between P1/P2: per-exposure.
95 percent of deep pilot JUMP-flagged candidate pixels also carry
DO_NOT_USE, so DO_NOT_USE is NOT an exclusion in this census (it would
remove the very pixels whose flag recovery is being measured).
1018 rejected as a headline high-cadence field: in P1, 12186 clean
(not HOT/WARM) candidate pixels/det-exp vs 368 inverted; 7x7 stamps of
random far-from-catalogue candidates are faint PSF-like sources
(neighbours elevated, nearest catalogue source 5-10 px). Crowded-field
faint-star contamination dominates; the 1018 pilot apparent density is
reported in the entry only as a caution, not a CR rate.

## Frozen main sample (exact exposures, inventory before counting)
Deep mosaic: program 1084, F158, exptime 294.10974s
  2026-10-14 r0108408002001001001_0001 dets 1-9
  2026-10-14 r0108408002001001001_0002 dets 10-18
  2026-10-29 r0108409001001001001_0001 dets 10-18
  2026-10-29 r0108409001001001001_0002 dets 1-9
  (36 det-exp; every detector twice, once per date)
High-cadence: program 1049, F158, exptime 60.08694s, 2026-12-08 visit
(about 1.7 min cadence, 8 mosaic steps; first 6 used)
  r0104903003001002001_0001 dets 1-6
  r0104903003001002001_0002 dets 7-12
  r0104903003001002001_0003 dets 13-18
  r0104903003001002001_0004 dets 1-6
  r0104903003001002002_0001 dets 7-12
  r0104903003001002002_0002 dets 13-18
  (36 det-exp; every detector twice)
Total 72 det-exp. Each _cal.asdf about 215 MB downloaded sequentially,
parsed, deleted. Retained: per-det-exp cluster/seed tables only.

## Frozen detector-pixel CR-like event definition (L2 SCI, DQ-blind peaks)
Arrays: roman/data (SCI), roman/err, roman/dq, 4088x4088.
Valid pixel: finite SCI and ERR, ERR>0, interior (2 px border excluded).
No DQ-bit exclusion at candidate stage (DQ read afterwards), except the
hot-pixel exclusion below applied to peaks/clusters and area.
Maps: neigh_med = median of 8 neighbours; bg128 = median of 128x128 block;
excN = SCI-neigh_med; excB = SCI-bg128.
Peak pixel must have ALL of:
  local maximum in 3x3; excN/ERR >= 12; excB/ERR >= 12;
  neigh_max_ratio = (max neighbour-neigh_med)/excN <= 0.35;
  sum3_ratio = (3x3 sum of excB)/excB_peak <= 1.90;
  sum5_ratio = (5x5 sum of excB)/excB_peak <= 2.40.
Clusters: 8-connected candidate pixels; keep size 1-6 px; peak = max excB.
Hot-pixel exclusion (frozen): a cluster is excluded if ANY of its pixels
is (a) DQ HOT(2048) or WARM(4096) in that exposure, or (b) stack-persistent:
seed pixel (local max, excN/ERR>=10, valid) in >=3 of the 4 main-sample
exposures of that detector (detector coordinates, both programs pooled).
Excluded area per det-exp = valid pixels minus per-detector union of
HOT/WARM (static) and persistent pixels (overlap with invalid pixels
neglected, effect <0.1 percent of area).
Controls (same code/params): inverted SCI (sign=-1) per det-exp;
catalogue-star control from pilots (above); shifted-catalogue control
for the catalogue-rows test (+50,+50 px).

## DQ recovery (frozen definitions)
For kept clusters: recovery_jump_any = any cluster pixel DQ&4 (JUMP_DET);
also peak-pixel-only version. Report also DQ&1 (DO_NOT_USE) fraction.
There is no explicit CR bit in roman pixel DQ; JUMP_DET is the ramp
jump/CR flag. OUTLIER(128)/PERSISTENCE(32) fractions reported too.

## Rates (frozen)
Primary: clean clusters per det-exp and per cm2/s. cm2 conversion uses
NOMINAL 10 um pixel pitch (1e-6 cm2/px; file pixel_area is angular sr
only, pitch not in meta - labelled nominal wherever used). Also report
per 1e6 pixel-s (assumption-free). Errors: Poisson sqrt(N) on counts;
headline net rate subtracts inverted counts (same area/exposure),
error sqrt(N_real+N_inv). Groups: deep, high-cadence, per detector (18),
per exposure (time variation: deep 2 dates; high-cadence 6 exposures,
chi2 vs constant rate). Planted-CR recovery on pilot P2 (single/pair/
triple shapes, sig 12/20/40) reported separately, NOT folded into
headline rate (which is explicitly the rate ABOVE the frozen sig>=12
sharp-event threshold).

## Catalogue-rows caveat (frozen subsample)
L4 cats for 1084 2026-10-14 exp _0001 (all 18 dets) + 1049 2026-12-08
_0001 (all 18 dets): fraction of rows with a kept cluster within 2 px
and within 5 px of (x_psf,y_psf); shifted (+50,+50) control same radii.

## Amendment A1 - 2026-12-12 (before any main-sample counting; pilot evidence only)
Pilot P2 inverted control with the frozen cuts: 1299 not-HOT/WARM inverted
clusters vs 248 real. 99.2 percent of the inverted peaks carry DO_NOT_USE
(97.4 percent LOW_QE): static bad pixels (127153 px in wfi01 DO_NOT_USE in
both pilots) make sharp dips and are not searchable area. Excluding
static-DNU peaks gives real 215 vs inverted 18 (all sig 12-20).
Amendment: searchable-area exclusion union per detector adds
(d) static-DNU: DQ&1 in >=3 of the 4 main exposures of that detector.
A cluster is excluded if any pixel is in (a) HOT/WARM now, or in the
per-detector union of (a),(b) static-DNU,(c) persistent-seed. Per-exposure
DO_NOT_USE without static repetition remains searchable (jump-flagged CR
pixels typically acquire per-exposure DO_NOT_USE; excluding those would
bias the recovery fraction being measured). All other frozen definitions
unchanged. Also clarified: catalogue-rows subsample uses the census
det-exps of the first cycle (1084 Oct14 _0001 det1-9 + _0002 det10-18;
1049 Dec08 _0001 det1-6 + _0002 det7-12 + _0003 det13-18), since those are
the det-exps with kept clusters.
