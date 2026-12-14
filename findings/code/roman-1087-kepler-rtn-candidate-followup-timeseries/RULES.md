# muse_rtnkep RULES - FROZEN 2026-12-14 before follow-up counting

Amendments after this file must be dated with reason. Pilot substrates are
excluded from census counts. No git/PRs by this agent. No Mac compute:
every script runs on kurn only (1 worker, gates below).

## Topic and dedup
RTN-like candidate FOLLOW-UP time-series census, Kepler tile, program 1087.
Input list is read-only from muse_kephotpix (PR1410 entry
roman-1087-kepler-static-defect-census): work/muse_kephotpix/rtn_candidates.csv
(12,499 pixels, detector coordinates, patterns (2,0)/(0,2) over its 4 frozen
exposures). Those pixels are candidates ONLY there and remain candidates
here. This entry makes NO new candidate claim beyond that list and no new
candidate search: it measures a frozen subsample of that list (plus frozen
control pixels) in a frozen subsample of program 1087 exposures, compressing
the 988-exposure universe to that subsample, and reports per-candidate
amplitude/state statistics. No pooled rate with any other program.

## Gates (task brief)
1 worker at a time on kurn. Wait while 1-min load >= 40; never start a unit
at >= 48 (exit 3 = wait/rerun, exit 4 = never-start; chunks resume).
Thread vars =1 set before numpy import in every script; nice -n 19 and
ionice -c3 where present (run_all.sh).

## Frozen stamp estimator (same statistic as kephotpix seed, stamp form)
For a tracked detector pixel (y,x) in one _cal.asdf frame
(roman/data SCI, roman/err, roman/dq):
- valid: finite SCI and ERR at centre, ERR>0, 2px border excluded,
  and at least 5 of 8 neighbours finite.
- neigh_med = median of the finite neighbours among the 8 surrounding pixels.
- sig = (SCI - neigh_med)/ERR at centre (continuous, unthresholded);
  exc = SCI - neigh_med (counts, same units as SCI).
- localmax: centre SCI >= every finite neighbour.
- seed: valid AND localmax AND sig >= 10 (the frozen kephotpix seed rule;
  stamp neighbour handling differs from seedlib.py only where a neighbour
  is non-finite, in which case seedlib block-fill is NOT used here).
- DQ HOT(2048), WARM(4096), DO_NOT_USE(1) read at centre AFTER the stamp.
DQ plays no part in seed/state definitions.
Inverted pixels use the same sig (negative for a dark defect).

## Frozen candidate/control subsample (kephotpix products only)
Selection uses ONLY kephotpix outputs (rtn_candidates.csv,
static_pixels.csv, and the 72 chunk .npz seed/DQ lists of its 4 exposures).
No new-exposure data enters selection. Note 2026-12-14 (pre-execution):
the kurn copy of the parent chunks is incomplete, so the parent CSVs,
main_sample.csv and 72 chunks were copied read-only into
work/muse_rtnkep/parent/ as the selection input (01_select prefers that
folder, falling back to work/muse_kephotpix/).
- RTN candidates: strata = detector (18) x pattern (A2B0, A0B2) = 36.
  Within a stratum sort by (y,x); take up to 20 evenly spaced
  (index floor((j+0.5)*N/20), j=0..19; all if N<20). Target 720.
- Static controls: static_pixels.csv (k>=3), per detector sort by (y,x),
  up to 10 evenly spaced. Target 180.
- Quiet controls: from kephotpix chunks, pixels with seedcnt==0,
  invcnt==0, hotcnt==0, warmcnt==0, dnucnt==0 over the 4 exposures,
  interior; per detector sort by (y,x), up to 10 evenly spaced. Target 180.
- Inverted-static controls: invcnt>=3 in kephotpix chunks, per detector
  sort by (y,x), up to 5 evenly spaced.
Pixel_id order: candidates, static, quiet, inverted (each by det,y,x).

## Frozen exposure subsample (compressed from 988)
00_inventory re-lists the public 1087 L2 bucket: all exposure IDs sorted
lexicographically (count recorded; expected 988). Stride picks:
index floor((i+0.5)*N/32) for i=0..31, PLUS the 4 original kephotpix
exposures (r0108701001001001001_0001/_0002 epoch A;
r0108702029001001012_0001/_0002 epoch B), deduplicated.
Sizing clause: a timing pilot (one detector-exposure, discarded, not
counted) may switch the stride denominator 32 -> 24 -> 16 (same formula)
only to keep projected full-fetch time <= ~3 h; the choice is recorded in
a dated amendment BEFORE census stamps are counted. No other change.
Selected exposures are ordered by wcs start_time (wfi01 headers fetched);
an exposure whose header is not F146 at 28.46223 s is dropped, counted and
reported, with no replacement. Every selected exposure is measured on all
18 detectors (detector-coordinate time series; sky pointing differs).

## Per-pixel estimators (frozen; over valid stamps only)
n_meas, frac_seed (seed rule above), frac_sig10 (sig>=10 regardless of
localmax), frac_low (sig<5), median_sig, p10_sig, p90_sig, iqr_sig,
median_exc, frac_hot, frac_warm (DQ bit fractions over valid stamps),
transitions (count of high(seed)->low(sig<5) or low->high state changes
in chronological valid sequence, ignoring intermediate stamps; mid stamps
do not reset state).
Classification (mutually exclusive, priority order):
1. persistent-high: frac_seed >= 0.75
2. two-state-flip: 0.15 <= frac_seed <= 0.85 AND frac_low >= 0.20
   AND (p90_sig - p10_sig) >= 15
3. never-seed: frac_seed == 0
4. rare-seed: 0 < frac_seed < 0.15
5. near-threshold: 5 <= median_sig < 20
6. other-intermediate: remainder
Labels are descriptive statistics of the subsample series, NOT defect
identifications: every kephotpix candidate remains a candidate.
Original-epoch reproduction: in the 4 original exposures (re-measured as
stamps), the (2,0)/(0,2) pattern match fraction for the candidate
subsample is reported as a validation (not a cut).

## Aggregates (frozen primary products)
Per group (candidates / static / quiet / inverted): classification counts,
seedfrac histogram (bins 0, (0,.25), [.25,.75), [.75,1), 1 combined as
exact-zero / exact-one reported separately), median-sig distribution
summaries (quartiles over pixels).
For candidates additionally: by pattern (A2B0 vs A0B2), by detector
(per-detector table is primary; pooled shown as sum), and by original
kephotpix hotcnt/warmcnt class. Real-vs-control counts at every class.

## Planted state-flip validation (frozen; wfi01, 12 frames)
Substrate: the first 12 chronological selected exposures, wfi01 frames
fetched in memory; planted substrate excluded from census counts.
Positions: deterministic grid scan (step 97 px from (12,12)) taking pixels
with |baseline sig| < 3 in all 12 frames (stamp estimator), >14 px apart
from each other; 30 per cell, cells filled in order below.
Cells (amplitude in units of the pixel ERR in that exposure):
- flip_half: +30 in exposures 1-6, 0 in 7-12 (expect two-state-flip)
- flip_scatter: +30 in exposures 1,4,7,10 only (expect two-state-flip)
- static30: +30 all 12 (expect persistent-high)
- static12: +12 all 12 (expect persistent-high/near-threshold boundary)
- null: 0 all 12 (expect never-seed)
- neg30: -30 all 12 (expect never-seed with median_sig ~ -30)
Recovery = the same stamp estimator + classification applied to the
modified frames at the planted pixel; report per-cell class counts and
median seedfrac/median_sig. Planted frames are never counted as census.

## Controls and limitations pre-stated
- Static/quiet/inverted controls bound sky leakage and noise: a sky source
  hits a given detector pixel in at most a few pointings, so persistent
  detector-coordinate behaviour over many tiles is the discriminant;
  occasional single-exposure sky seeds remain possible inside any series.
- Only the frozen exposure subsample of the 988 is measured; no
  full-tile rate, no other program/filter, no sub-exposure (read-level)
  telegraph timing is claimed. Sampling is sparse in time.
- Candidate subsample is evenly spaced within det x pattern strata of the
  kephotpix list; it is representative of that list by construction, not
  a new detection sample. Detector heterogeneity is reported per detector.
- Latent-image test N/A (no sky source claimed; detector census).
- Stamp neighbour-nonfinite handling differs from seedlib.py only at
  non-finite neighbours; the original-epoch reproduction check measures
  its effect on the candidate patterns.

## Amendment 2026-12-14 (timing pilot, before census counting)
Pilot (02_pilot.py, first selected exposure wfi01, 65 tracked pixels,
discarded): slice reads 15.05 s vs full fetch 15.34 s per detector-exposure;
max abs sig difference slice-vs-full 3.4e-6; projected census time at
denom 32 (36 exposures x 18 detectors = 648 det-exp) 2.76 h (full) /
2.71 h (slice). Both under the ~3 h sizing threshold, so the stride
denominator stays 32 and fetch mode is full (slice not >3x faster).
Selection counts: 1170 pixels (720 candidates, 180 static, 180 quiet,
90 inverted), 0 det-y-x duplicates. No census stamps were counted
before this amendment.
