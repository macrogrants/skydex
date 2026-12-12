# Amendment 2 (2026-12-12, after the primary run, before any sky value was
# measured for the affected frames): crowded-field supplementary pass.

Finding: in the deep (66.4 s) program-1018 exposures the L4 catalogue has
~110,000 rows per detector. Under the frozen primary mask (magnitude discs
united with expanded bounding boxes) those discs cover 100.0000% of the
pixels: 26 detector-exposures have exactly zero usable pixels and 4 more
have 2-92. The primary estimator therefore crashed on an empty sample
(percentile of zero pixels) for those frames; no sky value was produced
for them. The 19 s exposure in the same sample has only ~5,900 catalogue
rows per detector and passes the primary mask normally.

Action (no change to the primary mask, estimators, sample, or aggregates):
1. A guard so a zero-usable-pixel frame is recorded as a BADQ row with
   NaN estimators instead of crashing (the frozen BADQ flag, usable
   fraction < 0.20, already covers it).
2. A supplementary pass, applied ONLY to frames whose primary usable
   fraction is < 0.20 (in this sample: 30 program-1018 frames; every deep
   field frame is >= 0.49 and is untouched), using a bbox-only catalogue
   mask (source bounding boxes expanded by 2 px, no magnitude discs),
   all other steps identical. Rows are written to frames_crowded.csv with
   mask_variant=crowded and are summarised separately; they never enter
   the primary aggregates.

Reason in one line: the primary mask is inapplicable at LMC source
densities, and the entry reports the primary outcome (zero source-free
pixels) as a result in its own right alongside the labelled supplementary
measurement. Detector discs in the deep fields are unaffected.
