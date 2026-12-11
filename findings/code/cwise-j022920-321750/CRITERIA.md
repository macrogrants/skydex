# 100–150 pc shell: selection criteria

Written 2026-12-10 ~15:36 EST (chain started 15:40), before any CatWISE2020 data for this shell was fetched and before any candidate list
existed. Code is a copy of the 50–100 pc pipeline (`code/`, unchanged except where an amendment below says so); the
50–100 pc thresholds are in `code/THRESHOLDS.txt` and apply unless replaced here.

## Primaries
- Gaia DR3 `gaia_source` (IRSA mirror): 6.6667 < parallax <= 10 mas (100–150 pc), parallax_over_error >= 10
  (query uses > 10, as in the earlier shells), 5/6-parameter solution (astrometric_params_solved > 3).
- Proper-motion floor: total PM > 80 mas/yr, unchanged. Reason: the floor is set by the detectability rule of the
  matcher, not by distance. The PM match requires mean(sigma_ra, sigma_dec) <= mu_primary/4 with
  sigma >= FLOOR = 20 mas/yr, so no primary below 80 mas/yr can ever produce a match. Scaling by tangential velocity
  (80 mas/yr at 50–100 pc is 19–38 km/s; the same velocities at 100–150 pc are 27–80 mas/yr) would only add primaries
  the matcher cannot use. Consequence: at 100–150 pc this selects tangential velocities > 38–57 km/s (kinematically
  hotter, older primaries on average).
- White dwarfs are not removed (the earlier WD search covered < 100 pc only).
- Sorted by descending total PM, blocks of 3000 primaries (as 01f); highest-PM blocks processed first.

## Cone
- Projected separation <= 10,000 AU at the primary distance (same AU radius as before), i.e. 66.7–100 arcsec;
  the 300 arcsec cap is never reached. Inner limit >= 6 arcsec from the primary, unchanged.

## CatWISE / matching / photometry / veto / control
- Identical to `code/THRESHOLDS.txt`: sigpm < 60 mas/yr (query), w2snr_pm >= 5, ab_flags 00, cc_flags W1/W2 "0"
  (blank accepted), two-stage PM zero point (FLOOR = 20 mas/yr, 2.5 sigma per axis, 4-sigma detectability,
  |dmu| <= 0.35 mu), M_W2 windows at the primary parallax (late-M/L 9.6–12.8 if W1-W2 < 0.8; T 11.5–15.5),
  Gaia DR3 veto (no G < 20 source within 2.5 arcsec + PM x dt).
- Control: same swapped-cone control (each primary tested against the CatWISE cones of 3 other primaries 1–8 deg
  away, area-weighted), run on every block, with follow-up tests applied identically.
- Follow-up tests F1 (colour–magnitude on the UltracoolSheet sequence) and F2 (non-WISE motion) unchanged
  (`10_evaluate.py`, `ucd_sequence.json`).

## Expected depth (stated in advance)
- Distance modulus 5.0–5.9. CatWISE2020 W2 with w2snr >= 5 reaches about W2 = 16.5–17 (deeper near the ecliptic poles).
  So: late-M (M_W2 ~ 9–10) at W2 14.0–15.9; early/mid-L (M_W2 10–11) at 15–16.9; late-L/T (M_W2 >= 12) mostly
  below the limit. Effective reach: late-M to about L3; T dwarfs essentially out of reach.
- Motion precision: faint sources (W2 ~ 16) have CatWISE sigpm ~ 25–50 mas/yr, so sigma ~ 40–77 mas/yr and the
  4-sigma rule needs mu_primary ~ 160–300 mas/yr. Most matches will come from the highest-PM blocks.
- Gaia veto bites harder: a late-M companion (M_G ~ 15–16) at 100–150 pc has G ~ 20–22, so M7–M9 companions
  brighter than G = 20 are vetoed by design (they are Gaia pairs, El-Badry+ 2021 territory).

## Recovery test
- Same truth list builder (`04_truth.py` inputs: Rothermich+ 2024, Deacon+ 2014 t12) with `01d` primary cuts changed
  to the 100–150 pc parallax range; `06_recall.py` unchanged.

## Run constraints
- One chain, nice'd, single-threaded; raw CatWISE cones deleted after each block; no new blocks started after
  22:30 EST 2026-12-10; stop if free disk < 2 GB.

## Amendments
(Any later change, with time; applied to real and control alike.)
- 2026-12-10 16:40 EST: both SIMBAD TAP endpoints (CfA mirror: no answer in 60 s; Strasbourg: "Page unavailable")
  were down, and `11_simbad.py` (an informational step, not a selection test) was stalling the chain. My copy now
  probes the mirror first and writes every row as "error" (not checked) when it does not answer. The hung call for
  block 00 was killed. SIMBAD is re-run for every passer at vetting. No selection threshold changed.
- 2026-12-10 15:55 EST: recovery test. The base truth list (144 entries) has only 13 companions in this shell's
  footprint, so dal Ponte et al. 2020 (J/MNRAS/499/5302 table1, 259 rows, companion positions) was added as a
  supplementary truth set (`04b_truth_dalponte.py`, `01i_truth_primaries_150pc_ext.py`); results are reported per
  list. Test only; nothing in the selection changed.
- 2026-12-10 16:45 EST: block 01's CatWISE download failed (IRSA TAP "502 Proxy Error") and the original chain script
  marked the block done with no data. The chain was stopped and `shell.sh` changed to retry the download up to
  3 times and to skip (not mark done) a block whose download never completes. Block 01 is re-run. Plumbing only.
- 2026-12-10 21:17 EST: chain reniced to 19 (machine in interactive use). Scheduling only.
- 2026-12-10 21:30 EST: the chain stopped itself before block 47 because free disk on the machine fell below the 2 GB limit (to ~0.95 GB, not from this work folder, which was ~0.1 GB). Blocks 47-58 (the lowest-PM 33,547 primaries, 80-89 mas/yr) were not run.
