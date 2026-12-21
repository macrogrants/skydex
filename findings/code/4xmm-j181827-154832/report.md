# 4XMM J181827.1−154832: short forensic report

Prepared 21 December 2026. Every timing number comes from `results.json`, written by `reproduce.py`.

## Verdict

The 652.2 s modulation is secure in the 2018 visit. The 2003 visit supports it. The source was already known, and the kind of object is not established.

## Checks that passed

| Check | Result |
|---|---|
| April 2018 period | 652.18 s, power 112.3, 96 cycles, 1,857 source-aperture photons, 561 expected background |
| MOS2 and pn separately | powers 70.0, 53.8; phases 0.988 and 0.022 (errors 0.019, 0.022) |
| First and second half | powers 49.0 and 63.4, phases 1.000 and 0.013 |
| Energy bands 0.5–2, 2–4.5, 4.5–10 keV | semi-amplitudes 0.99 ± 0.22, 0.58 ± 0.07, 0.34 ± 0.07 |
| Next highest peak, 200–2,000 s | power 14.7 |
| Search noise away from the signal | median power 1.54, against 1.39 for pure counting noise |
| Background annulus at the same period | power 2.1 |
| April 2003 at the fixed period | power 24.5; 6, 43 and 242 exceedances in 100,000 trials with 1, 2 and 4 cycle blocks |

## Limits

- MOS1 has no usable extraction in 2018, so the main visit rests on two cameras.
- The 2003 visit has about 13 cycles. With 4 cycle blocks only a few blocks remain, so that null test is coarse. The chance estimate ranges from 0.00007 to 0.0024 with block length.
- Both visits were searched before this period was singled out. The 2003 result is retrospective.
- Power at twice the period is 7.8. This is weak and does not favor a 1,304 s period.

## From earlier local analysis, not recomputed by this script

- The photon index is 0.49–0.51 and iron emission is not conclusive.
- The Gaia-registered position is 3.18″ from the nearest listed Gaia star. A 2MASS star with Ks near 10.5 lies about 4″ away. Neither is a secure counterpart.
