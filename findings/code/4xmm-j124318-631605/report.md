# 4XMM J124318.3−631605: short forensic report

Prepared 21 December 2026. Every timing number comes from `results.json`, written by `reproduce.py`.

## Verdict

The 450 s modulation is secure in data from 2002 to 2007. It is not detected in 2019. The source was already known, and the kind of object is not established.

## Checks that passed

| Check | Result |
|---|---|
| January 2003 period | 450.16 s, power 120.2, 106 cycles, 1,274 source-aperture photons, 78 expected background |
| MOS1, MOS2, pn separately | powers 25.5, 40.8, 55.9; phases 0.728, 0.722, 0.750 |
| First and second half | powers 73.3 and 49.8, phases 0.736 and 0.736 |
| Energy bands 0.5–2, 2–4.5, 4.5–10 keV | semi-amplitudes 0.80 ± 0.10, 0.63 ± 0.06, 0.08 ± 0.07 |
| Twice the period | power 0.2 |
| Next highest peak, 150–1,500 s | power 16.6 |
| Search noise away from the signal | median power 1.42, against 1.39 for pure counting noise |
| Background annulus at the same period | power 3.4 |
| Four other visits at the fixed period | summed power 111.9; 0, 0, 0 exceedances in 100,000 trials with 1, 2 and 4 cycle blocks |

## Limits

- The 2019 visit has power 0.7 and semi-amplitude 0.13 ± 0.15. That is low compared with 0.47 ± 0.04 in January 2003, but the photon count is small.
- The January 2003 period and the five-visit period differ by 0.33 s, about 1.5 times the January error. This is not evidence of a period change.
- An earlier local analysis quoted 450.279 s for the same visit without background subtraction. That value lies inside the interval given here.
- The source sits near the edge of a detector chip in the January 2003 pn image. The agreement of three cameras argues against a detector origin.
- The comparison test is conditional on this source and period. The source came from a larger list of searched targets.

## From earlier local analysis, not recomputed by this script

- A spectral fit to about 2,900 net counts gave a column near 1.5 × 10²² cm⁻², a photon index near 0.76 and iron line equivalent widths of about 92, 157 and 166 eV.
- Candidate counterparts are a DECaPS2 star at 0.58″ (r near 22.6), Gaia DR3 5862944170848085120 at 1.27″ (G near 20.6) and two VVV stars at 1.55″ and 1.76″ (Ks 15.6 and 15.7). None is secure.
