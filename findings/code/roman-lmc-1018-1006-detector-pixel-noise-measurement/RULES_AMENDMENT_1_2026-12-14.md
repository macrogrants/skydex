# muse_lmcreadnoise Amendment 1 - 2026-12-14 (timing mechanics, before any aggregate)

Written after timing the first 3 processed frames only (elapsed-time log
lines and frame counts in measure.log; no sigma, correlation, err or
var_poisson value was looked at, and no aggregate, per-detector,
per-filter or epoch value had been computed). The 3 processed frames
(1018 epochA first sampled exposure, wfi01-wfi03) are discarded and
recomputed under this amendment; frames.csv/bands.csv are restarted.

Evidence (timing only): frame elapsed deltas were 60.1 s (including
startup), 91.7 s and 87.5 s under the machine load at launch (load1
12.5-19, many sibling workers fetching concurrently; the bulge-1054
sibling showed the same ~80-90 s/frame pace in its log at the same
time). At ~88 s/frame the frozen 372-detector-exposure sample would
take ~9 hours of continuous single-worker time.

Amendment (mechanics only; estimators, masks, thresholds, controls,
anomaly rules and deliverables unchanged):
- Program 1018 sampled exposures per epoch change from 5 to 3: after
  dropping the first exposure of each epoch, take the exposures at
  sorted-order indices round(k*(N-1)/2), k=0..2 (first, middle, last
  of the remaining pool), all 18 detectors. 1018 total becomes
  6 exposures x 18 = 108 detector-exposures (was 180).
- Program 1006 sample is unchanged (192 detector-exposures).
- New total: 300 detector-exposures in 20 exposures (was 372 in 26).
Stated consequence (not a threshold change): the 1018 per-detector
epoch comparison (E2/D1) now rests on 3 frames per detector per epoch
before BADQ exclusions; the D1 permutation null requires >=3 good
frames per epoch per detector and is NaN where BADQ leaves fewer.
Pooled E1 epoch medians rest on up to 54 frames per epoch.
