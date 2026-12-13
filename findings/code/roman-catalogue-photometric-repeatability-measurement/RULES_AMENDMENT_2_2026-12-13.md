# muse_photrepeat Amendment A2 -- 2026-12-13, before rerun of 01/02/03 (reporting/fix only)
Reason: (1) 03_make_entry crashed on a literal % from sid%20 in a %-format string
(code fault, no entry written; 01/02 tables unaffected). (2) Split-half control as
frozen (lab parity) is degenerate for the 1018 sid%20 subsample (all even, half1
empty in run 1). A2 fixes the split-half parity for 1018 to (lab//20)%2, i.e.
subsample-index parity; 1062/1084 keep lab%2. (3) Reporting additions only:
median fractional reported error per pair bin, and raw-vs-corrected k printed
side by side. No estimator, cut, bin, sample or control definition changes.
Run-1 tables are superseded by the A2 rerun; run-1 log retained in gated_chain.log.
