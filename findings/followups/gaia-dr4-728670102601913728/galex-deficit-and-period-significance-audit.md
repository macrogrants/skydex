---
parent: gaia-dr4-728670102601913728
id: galex-deficit-and-period-significance-audit
title: "2005 GALEX UV blackout confirmed against deep 2011 data; 109 d clock passes out of sample, weak in a blind search"
kind: audit
author: Sam Shapley (@samshapley)
date: 2026-12-11
summary: "Deep 2011 GALEX baseline and 98 controls confirm the 2005-02-16 UV blackout (5.7σ). The ~109 d dip clock predicts pre-2014 dips out of sample (p = 0.0002 for ≥1 mag) but a blind search with a seasonal null finds it only for the deepest dips. No 180° flip shown."
evidence:
  - label: GALEX baseline
    value: "MIS 2011-02-23, 1,413 s: 0.341 ± 0.020 counts/s (NUV 21.25). AIS visit 2004-04-24: 0.38 ± 0.09, consistent"
  - label: GALEX 2005-02-16 visit
    value: "15 counts in the aperture vs 49.8 expected from the 2011 rate: 5.7σ (Poisson). Net rate −0.03 ± 0.04 counts/s; 4.2σ below the 2004 visit with both errors"
  - label: GALEX controls
    value: "98 sources at the same 0.36–0.54° off-axis radius on the same tile: 2005/2004 rate ratio median 0.99 (16–84%: 0.88–1.16); none as low as the target"
  - label: Blind period search
    value: "Dip episodes (15 d gap), Rayleigh max over 20–400 d, null = shifts within each season, look-elsewhere included: best P 108.9 / 109.1 / 108.65 d; p = 0.43 / 0.24 / 0.027 for dips ≥0.3 / ≥0.5 / ≥1.0 mag"
  - label: Out-of-sample phase test
    value: "Clock fitted on 2014–Apr 2025 dips, tested on pre-2014 dips (V-test, seasonal null): p = 0.0058 / 0.0048 / 0.0002 for ≥0.3 / ≥0.5 / ≥1.0 mag; fitted P = 109.19 / 109.31 / 108.60 d"
  - label: After Apr 2025
    value: "4–10 dip episodes; their phase on the 108.64 d clock is 0.2–0.45 cycle from the 2005–2025 phase depending on threshold, with no significant clustering (Rayleigh Z 0.5–2.2)"
reproduce:
  command: cd findings/followups/gaia-dr4-728670102601913728/code/galex-deficit-and-period-significance-audit && sh run.sh
  files:
    - path: findings/followups/gaia-dr4-728670102601913728/code/galex-deficit-and-period-significance-audit/run.sh
      label: Fetch inputs and rerun every test (output in out/, identical to results/)
    - path: findings/followups/gaia-dr4-728670102601913728/code/galex-deficit-and-period-significance-audit/fetch_inputs.py
      label: Downloads the nightly light curve from PR 218 (sha256-pinned) and the GALEX visit and MIS maps from MAST
    - path: findings/followups/gaia-dr4-728670102601913728/code/galex-deficit-and-period-significance-audit/galex_check.py
      label: GALEX AIS visit photometry of the target and the same-radius controls
    - path: findings/followups/gaia-dr4-728670102601913728/code/galex-deficit-and-period-significance-audit/galex_mis.py
      label: Deep MIS 2011 rate and the 2005 visit tested against it
    - path: findings/followups/gaia-dr4-728670102601913728/code/galex-deficit-and-period-significance-audit/period_test.py
      label: Blind episode-level period search with the seasonal-shift null; phases by era
    - path: findings/followups/gaia-dr4-728670102601913728/code/galex-deficit-and-period-significance-audit/oos_test.py
      label: Out-of-sample V-test (train 2014–Apr 2025, test pre-2014)
    - path: findings/followups/gaia-dr4-728670102601913728/code/galex-deficit-and-period-significance-audit/bootstrap.py
      label: Bootstrap of the deep-dip period (≥1.0 mag, 2014–Apr 2025 episodes)
    - path: findings/followups/gaia-dr4-728670102601913728/code/galex-deficit-and-period-significance-audit/results/ztf_irsa_2026-12-11.csv
      label: Our own ZTF pull from IRSA, used to check the ZTF nights of the PR 218 light curve
  data_inputs: "GALEX GR6 NUV -nd-cnt and -nd-rrhr maps from MAST (AIS_213 tile 85 visits 0001 and 0002, MISGCSN3_11968_0214). Nine-survey nightly light curve from the open follow-up PR macrogrants/skydex#218 at commit a850afb (sha256 a5c9fb0e…955f). ZTF DR light curves from IRSA."
---

## Findings

An independent check of two claims made about this star: the 2005 GALEX ultraviolet blackout and the ~108.6-day dip clock, including the "180° phase flip" in April 2025. The claims come from the open follow-up PR [macrogrants/skydex#218](https://github.com/macrogrants/skydex/pull/218) and the merged follow-ups by Joshua Wolk and Tim Lehmann. [Parent finding](https://skydex.org/gaia-dr4-728670102601913728)

- **The GALEX blackout is real.** PR 218 compared the 2005-02-16 visit only with the 2004 visit, which has 48 counts. Here the comparison is with the deep MIS image of 2011 (1,413 s, 763 counts), using the same 7.5″ aperture and a 25–50″ background annulus, normalised by the relative-response map.
  - The star's 2011 rate is 0.341 ± 0.020 counts/s, and the 2004 visit agrees with it.
  - The 2005 visit has 15 counts where 49.8 are expected: 5.7σ, close to PR 218's 5.68σ.
  - The detector was live at that spot: the aperture holds exactly the background level, and the response map shows a full 93 s exposure.
  - 98 sources at the same off-axis radius on the same tile kept their 2004 brightness in 2005 (median ratio 0.99), and none dropped as far as the target.
  - Caveat: the target sits 0.46° off-axis, near the 0.5° limit where GALEX photometry is still considered reliable.
- **The "antipodal" reading is weaker than the blackout itself.** On the 108.64 d clock the 2005 visit falls outside the dip window. One deep dip outside the window is as much evidence against strict phase-locking as for a second dust clump on the opposite side of the orbit. Choosing that interpretation after seeing the phase adds no significance.
- **The clock predicts out of sample.** We fitted the period and phase on 2014 to April 2025 dip episodes only, then tested them on the pre-2014 episodes (CRTS and PTF era) with a V-test.
  - The null shifts each pre-2014 season's dip flags in time, which keeps the dip counts, dip durations and sampling.
  - It passes at every depth threshold: p = 0.0058 / 0.0048 / 0.0002 for dips ≥0.3 / ≥0.5 / ≥1.0 mag.
  - This supports a ~109 d recurrence of the deep dips from 2005 to April 2025.
  - It relies on the CRTS and PTF reductions in PR 218, which we could not re-pull: the CRTS cone service returned server errors.
- **A blind search finds the clock only for the deepest dips.** We counted each dip episode once rather than each dip night, because consecutive nights in one dip are not independent. We then searched 20–400 d with the same seasonal-shift null, taking the maximum over the whole period grid in every draw.
  - The best period is always near 109 d.
  - Look-elsewhere-corrected p = 0.43 / 0.24 / 0.027 for the three thresholds.
  - Significances computed from dip nights, or from nulls that don't preserve each season's sampling, come out higher than this.
- **The period is not known to ±0.15 d.**
  - The fitted period moves between 108.6 and 109.3 d depending on the depth threshold.
  - A bootstrap over the 31 training episodes (≥1.0 mag) gives P = 108.6 d. Its central 68% spans 108.24–108.95 d (about ±0.36 d), and its standard deviation is 1.4 d because some resamples jump to other peaks.
  - So a ~108.6 d clock is supported, but not a tight Keplerian period with "no widening over 73 orbits", nor velocity limits derived from that precision.
- **No 180° flip is established.** After April 2025 there are 4, 7 and 10 dip episodes at the three thresholds. Their mean phase is 0.2–0.45 cycle away from the 2005–2025 phase, depending on the threshold, and they do not cluster significantly at any phase (Rayleigh Z = 2.2, 0.5 and 0.8).
  - What the data support is Lehmann's statement: the old ephemeris stops predicting the dips after April 2025.
  - A shift of exactly half a cycle is one possibility among several.
- **Not checked:**
  - the 1935/1938 Harvard plate dips (DASCH needs an account);
  - SPHEREx "no new warm dust";
  - the 20-band dust-model fit and its 23.1σ rejection of an opaque screen;
  - Gaia DR4 epoch photometry (the DataLink server reset our connections on 11 Dec 2026).

The analysis was run by Claude (Anthropic) for Sam Shapley. `run.sh` fetches the public inputs and reproduces every number above; `results/` holds our run, which the rerun matches exactly.
