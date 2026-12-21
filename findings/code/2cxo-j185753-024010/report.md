# 2CXO J185753.6+024010: short forensic report

Prepared 21 December 2026. Timing numbers come from `results.json` (`reproduce.py`) and `archive_results.json` (`archive_checks.py`).

## Verdict

The 305.4 s modulation is secure in Suzaku. ASCA and early Swift data support it. The full Swift data set does not. The source was already known, and the kind of object is not established.

## Suzaku checks

| Check | Result |
|---|---|
| Period, November 2011 | 305.38 s, power 149.2, 248 cycles, 1,905 source-aperture photons, 656 expected background |
| XIS0, XIS1, XIS3 separately | powers 59.6, 35.2, 56.4; phases 0.622, 0.603, 0.622 |
| First and second half | powers 61.6 and 86.8, phases 0.615 and 0.620 |
| Energy bands 0.5–2, 2–4, 4–6, 6–10 keV | powers 18.0, 56.8, 66.9, 19.8 |
| Twice the period | power 0.7 |
| Next highest peak | power 45.9 at 290.0 s, one satellite-orbit alias of the signal |
| Background region at the same period | power 1.0 |

## Other telescopes

The fixed value is 305.40 s, from the first Suzaku extraction. It was set before these data were tested. The extraction in this packet gives 305.38 s, inside the same error range. Repeating the tests there is a sensitivity check and is not used for any claim.

| Data | Photons | p at 305.40 s (quoted) | p at 305.38 s (sensitivity) |
|---|---:|---:|---:|
| ASCA GIS 1998, best of 20 cuts | 113 | 0.00019 | 0.00021 |
| Swift March 2007 | 40 | 0.00065 | 0.00007 |
| Swift 2008–2023 | 88 | 0.346 | 0.898 |
| Swift, all, coherent | 128 | 0.542 | 0.128 |
| Swift, all, sum of visit powers | 128 | 0.0152 | 0.0148 |
| Chandra 2007 | 44 | 0.231 | 0.231 |

## Limits

- March 2007 is a subset of the Swift data and was not chosen blindly. It should not be quoted without the combined result.
- The epochs cannot be joined by a unique cycle count, so no spin change is measured.

## From earlier local analysis, not recomputed by this script

- The first Suzaku extraction gave 305.404 s with power 159.6 and semi-amplitude 0.601 ± 0.048.
- A UKIDSS entry with K near 13.6 lies 0.59″ from the Chandra position. It is blended with a brighter neighbor and its link to the X-ray source is not secure.
- The evidence for iron emission (p near 0.002) changes with the choice of camera. The absorbed 2–10 keV flux is about 10⁻¹² erg cm⁻² s⁻¹.
