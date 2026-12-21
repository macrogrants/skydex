# 4XMM J181817.3−155910: short forensic report

Prepared 21 December 2026. Every timing number comes from `results.json`, written by `reproduce.py`.

## Verdict

The 45.94 s pulse is secure and recurs. The source was already known. The compact object, the companion and the spin-down are all undetermined.

## Checks that passed

| Check | Result |
|---|---|
| April 2018 period | 45.9389 s, power 55.6, 1,361 cycles, 1,029 source-aperture photons, 346 expected background |
| MOS1, MOS2, pn separately | powers 15.1, 26.0, 20.2; phases 0.189, 0.221, 0.160 |
| First and second half | powers 37.4 and 21.0, phases 0.182 and 0.191 |
| Energy bands 0.5–1.5, 1.5–2.5, 2.5–4.5 keV | powers 27.2, 21.6, 8.8 |
| 4.5–10 keV | power 0.1, no pulse detected |
| Search noise away from the signal | median power 1.39, against 1.39 for pure counting noise |
| Background annulus at the same period | power 2.2 |
| Four later visits at the fixed period | summed power 66.4; 0, 0, 0 exceedances in 100,000 trials with 2, 10 and 50 cycle blocks |
| One period for all five visits | 45.9410 s (45.9393–45.9427 s) |

## Limits

- All five visits took part in the original search. The comparison test is retrospective.
- An earlier phase study found many equally good cycle counts between visits. Its period derivative was consistent with zero, between −3.4 and +7.4 × 10⁻¹¹ s/s.
- April 2020 is the weakest of the later visits and is sensitive to background flares.

## From earlier local analysis, not recomputed by this script

- Position error is 1.41″ (95% radius), including an assumed 0.5″ shared systematic term.
- **Optical and infrared object.** A faint object lies about 0.4″ away, with J near 19.6 (Vega), g near 23.4 and r near 23.2. The chance of an unrelated object within 0.4″ is about 6% for the J detection, 1.1–1.5% when J, g and r are required together, and 12–15% anywhere inside the 1.41″ circle. An earlier report that said there was no counterpart is out of date.
- The bright star Gaia DR3 4098064760837584768 is 4.73″ away and is disfavored.
- **Swift.** A prediction from the XMM-Newton visits gave p = 0.0033. Without the Swift visit that overlaps XMM-Newton, p = 0.040. Only about six fully predictable photons contribute.
- A possible iron excess near 6.4–7 keV shows no pulse. Its reality depends on the background model.
