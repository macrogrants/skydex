---
parent: els25a
id: els25a-independent-check
title: "Independent check: real retrograde Centaur confirmed; 2014-2018 precoveries and present 1:-1 libration not reproduced"
kind: audit
author: Sam Shapley (@samshapley)
date: 2026-12-11
summary: "Our own fit confirms ELS25A's retrograde orbit from Rubin and DECam 2025-26 data. In 19 DES frames the finder did not use, the stack on their orbit gives S 2.4 against 6.7 expected; none of 64 clones librates in 1:-1 today."
evidence:
  - label: Orbit refit
    value: "Own N-body fit (DE440s, light-time), 70 obs, rms 0.146\": bary a 29.947, e 0.3365, i 136.320, q 19.871 AU, matching the finding. Rubin-only orbit predicts the 14 DECam 2025-26 positions to 0.0-0.5\"; DECam-only predicts all 47 Rubin alerts to 0.05-0.4\""
  - label: 2014-2018 arc
    value: "The 2025-26 data alone place the 2014-2018 positions to +-15-54\" (1 sigma); the reported positions lie within 1 sigma. Each is a single 90 s DES exposure at the finder's own logSNR 0.48-0.71"
  - label: Blind stack, 26 DES frames
    value: "69,497 orbits over the 3-sigma region of the 2025-26-only orbit: best S 6.33, on the finder's orbit (all frames within 0.2\"), but p = 0.06 against 200 misaligned-frame nulls (median 4.84, 99% 6.99)"
  - label: Frames the finder did not use
    value: "19 DES frames interleaved with theirs: S 2.4 on their orbit. Injected sources at their magnitudes (r 24.28/24.16, their colours) give 6.7 (16-84%: 5.2-7.8); 0 of 40 as low. Their 7 frames: 6.1 measured, 5.2 injected"
  - label: Sep 2026 frames
    value: "Public frames reach r 22.5 / z 22.7 (5 sigma) for an object near r 23.7. Forced S at the reported positions 3.0 (r) and 2.3 (z), below the random-sky 99th percentile (4.0, 5.6): no independent information"
  - label: 1:-1 resonance
    value: "64 clones (REBOUND MERCURIUS; IAS15 for the nominal): phi* = M - w + Omega - lambda_N circulates through the present, one cycle per ~27 kyr (the synodic period for P 163.8 vs 164.8 yr). Three other published angle forms circulate too. No clone above a 30.2 AU in the last 300 kyr"
  - label: Long-term
    value: "32/32 clones survive +-50 Myr, no prograde flips, no Jupiter-crossers (q 9.0-31.6 AU, i 120-180 deg), in line with the finding. Clones librate 21% of the time over +-2 Myr (finding: 16%)"
  - label: Status
    value: "MPC WAMO 11 Dec 2026: all 10 submitted W84 positions still in the processing queue. Not in the MPC distant-object catalogue or the ITF (11 Dec)"
reproduce:
  command: cd findings/followups/els25a/code/els25a-independent-check && sh run.sh
  files:
    - path: findings/followups/els25a/code/els25a-independent-check/run.sh
      label: Every step, from the finding's ADES files and public archive frames
    - path: findings/followups/els25a/code/els25a-independent-check/orb.py
      label: Orbit model (DE440s, light-time, topocentric) and least-squares fit
    - path: findings/followups/els25a/code/els25a-independent-check/fit_all.py
      label: Full fit, station and opposition hold-outs
    - path: findings/followups/els25a/code/els25a-independent-check/stack_search.py
      label: Blind shift-and-stack of the 2013-2018 DES frames over the 2025-26-only orbit region, with misaligned nulls
    - path: findings/followups/els25a/code/els25a-independent-check/inject.py
      label: Injection-recovery at the finder's magnitudes in the same frames
    - path: findings/followups/els25a/code/els25a-independent-check/sep2026_measure.py
      label: Pre-registered forced measurement of the public Sep 2026 frames
    - path: findings/followups/els25a/code/els25a-independent-check/dyn.py
      label: Clone integrations (REBOUND) and the 1:-1 resonant angle
    - path: findings/followups/els25a/code/els25a-independent-check/pixmeasure.py
      label: Frame resampling, matched filter, Legacy Surveys DR10 masking (vendored from Interstellar Architect)
---

## Summary

We checked ELS25A independently, using our own orbit fitter, integrator and pixel measurements. We confirm the main
result: a real object on a retrograde (i = 136.3°) orbit with q ≈ 19.9 AU. The Rubin alerts alone establish it, and the
DECam 2025-26 positions agree with them to about 0.1″. Congratulations to Nassim Louissi on the find, made from public
Rubin alerts.

Two parts of the finding did not reproduce for us.

**The 2014-2018 precoveries.** The DES frames the finder used do show a weak signal on their orbit. But 19 other
DES frames from the same seasons, at similar depth, do not show the object at the reported brightness: S = 2.4 where
injected sources give 6.7, and none of 40 injections came out that low. A blind stack over every orbit allowed by
the 2025-26 data peaks on the finder's orbit, but not significantly (p = 0.06). So the old positions may be noise peaks
picked near a prediction, or the object may be about a magnitude fainter than reported. We would treat the orbit as a
one-opposition orbit until new data arrive. The two Sep 2026 positions are about 3σ in shallow frames and cannot be
checked independently.

**Present-day 1:-1 libration.** In our integrations the resonant angle circulates, about once per 27 kyr, through
the present for every clone. We see no capture between −88 and +104 kyr and no earlier orbit at a ≈ 33.4 AU. We did not
run the finding's C integrator. Comparing the two angle time series directly would show where the difference arises.
The long-term picture agrees with the finding: survival for 50 Myr in both directions, and recurrent temporary
libration about a fifth of the time.

We'd welcome a comparison: the finder's C-integrator angle series beside ours, and per-frame photometry for the
2014-2018 positions. Either could explain the differences, and we may have missed something.

## Data and credit
- **Rubin:** Vera C. Rubin Observatory alerts (X05), via Fink, as linked by the finder.
- **DECam (W84):**

  | Data | Programme |
  |---|---|
  | 2014-2018 | Dark Energy Survey, 2012B-0001 |
  | Oct 2025 – Jan 2026 positions | 2024B-763968 |
  | Sep 2026 positions | 2025B-240381 |
  | 30 Aug 2026 frame | 2026B-483149 (public since 27 Nov 2026) |

  All frames come from the NOIRLab Astro Data Archive and were public when used. Several later DECam programmes covering
  this field are still proprietary (into 2027-2028). We used none of them.
- **A suggestion for the finding:** its ADES `# observers` block lists DES members for all 23 DECam positions. Sixteen
  of them come from 2024B-763968 and 2025B-240381, which deserve their own credit.

## Reproduce
`sh run.sh` in the code folder. It needs public archive access and about 2 GB of temporary space.
