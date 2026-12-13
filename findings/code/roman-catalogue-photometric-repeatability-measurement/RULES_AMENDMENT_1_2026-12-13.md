# muse_photrepeat Amendment A1 -- 2026-12-13, frozen BEFORE any scatter measurement
Reason: compute/memory only; no statistic had been computed. 1018 d1 has 648
exposures/date/detector, so full consecutive-pair volume is ~50M pairs per
detector-date. A1 freezes a deterministic computational subsample for 1018:
stars with sid % 20 == 0 (reference-catalogue index), all consecutive pairs
and all group-chi2 detections for those stars. 1062/1084 use all stars.
1018 per-exposure offsets are estimated from the same sid%20 ensemble.
Scrambled wrong-star control: permute second detection within
(program, epoch/visit, filter, detector) x 0.1-mag bins of group-median mag
(RNG seed 20261213), guaranteeing pair mag difference <=0.10 mag.
All else in RULES.md (2026-12-13) unchanged.
