# roman-1083-deep-stack-tno-candidates: code and tables

Pixel-level shift-and-stack of Roman WFI program 1083, pass 01 (120 exposures, 13.8 h, 18 detectors).

- `catalog.csv`: the 20 candidates in this entry (one row each), every number quoted in the entry.
- `summary.json`: aggregate counts and ranges (built from the same table by the run that made the entry).
- `skydex_crossmatch.py`: cross-match against every moving-object track already on Skydex; writes `crosscheck_skydex.csv`.
  Run from the repo root: `python3 findings/code/roman-1083-deep-stack-tno-candidates/skydex_crossmatch.py --repo .`
- `pipeline/`: the stages in order: prep.py (2x2 binning, ePSF), psf.py, build.py (known-mover masking, fake injection, template),
  stack_fast.py (matched-filter stack over the rate grid; modes real, shuffle, reverse), vet.py (control threshold, halves, filters,
  single-frame share), final.py (grades, known-object cross-check), stamps.py (stack stamps).
  The scripts read intermediate tables from the working directory used for this run (a /workspace layout with Orbit Lab detection
  tables, not committed); edit the paths to rebuild. Bulk intermediates (binned frames, matched-filter maps) are not committed.

Public data: s3://stpubdata/roman/public/1083/ (L2 calibrated images). Not committed: the list of weaker (grade B and C) peaks from the same run.
