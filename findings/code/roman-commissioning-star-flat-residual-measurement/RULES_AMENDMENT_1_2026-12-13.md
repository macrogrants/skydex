# muse_starflat RULES AMENDMENT 1 -- 2026-12-13 (after first measure run, before any entry)

Reasons are code/convergence faults found on review of the first run, not
result-dependent tuning. No sample cut, binning, measurability rule, flag
threshold, control definition or seed changes. The first run's tables are
superseded in full and are not used in the entry.

1. Iteration cap discrepancy + convergence. RULES froze "up to 40 iterations,
   stop at max|S change| < 1e-6 mag"; the code used a cap of 60. A
   convergence test on one block (1084 epoch 9 F158, work/muse_starflat/
   test_converge.py) showed max|S change| still 9.2e-05 mag at iteration 60,
   and RMS difference between the 60- and 300-iteration maps of 0.0019 mag
   (max bin difference 0.0074 mag). Amendment: cap raised to 300 iterations,
   tolerance unchanged at 1e-6 mag, applied identically to primary, shuffle,
   split-half, planted and 4x4 solves. Blocks hitting the cap are reported
   (iters field in block_summary.csv).
2. Planted evaluation corrected to differential. The first implementation
   compared the planted-block map (real pattern + added pattern) directly
   against the added pattern alone, conflating the real pattern present in
   the block; the zero plant likewise reported the block noise RMS. Amendment:
   planted recovery is ΔS = S(planted mags) - S(original mags) for the same
   block and identical solve (including its clipped refit); plane
   peak-to-peak, post-plane RMS and correlation are computed on ΔS and
   compared with the injected pattern. Absolute (non-differential) numbers
   from run 1 are superseded and not quoted.
3. Shuffle weights clarified (no change): position-shuffle realisations rerun
   the whole pipeline including crossing-star counts and SEs, exactly as
   RULES control 1 states ("whole pipeline rerun per realisation").

Everything else in RULES.md (2026-12-13) stands unchanged, including the
flag rule. The rerun under this amendment is the sole source of entry numbers.
