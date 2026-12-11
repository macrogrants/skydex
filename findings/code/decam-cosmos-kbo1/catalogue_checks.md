# Identification checks for CKB1301

The public data checked on **11 December 2026** yielded no compatible counterpart. The searches cover limited dates, catalogues and sky regions. Identification and discovery credit remain open.

## SkyBoT and MPC orbits

The SkyBoT cones used a 5′ radius and `-filter=0`. All six returned objects were inconsistent with the proposed distant track. The MPC columns give the nearest angular separation after approximate two-body propagation of 9,554 Distant and 43,411 Unusual entries.

| Date / observer | JD UTC | RA, Dec (deg) | SkyBoT count | Distant | Unusual |
|---|---:|---|---:|---:|---:|
| 12 Feb 2013 · W84 | 2456335.638889 | 150.001537, +2.044678 | 1 | 60.79′ | 34.96′ |
| 15 Feb 2019 · 309 | 2458529.774676 | 161.710684, +3.588589 | 2 | 30.36′ | 26.28′ |
| 22 Jan 2020 · T09 | 2458870.960150 | 164.103198, +3.600596 | 3 | 54.95′ | 24.51′ |

Paranal (309) served as a geometric proxy for the February VST search. These are historical search centres. Only W84 and T09 contribute to the orbit.

## Unidentified observations

The 11 December MPC Isolated Tracklet File contained 8,960,910 lines. A 12 December replay used the 29-position orbit and a geocentric prediction sampled every six hours, interpolated to each measurement. The screen retained standard optical rows from 2013–2026 in RA hours 09–12, skipped continuation records and prefiltered within 1.5° of the daily prediction per coordinate. No selected position lay within 60″. The nearest was 152.4″ overall and 198.04″ during the Subaru season. This screen cannot rule out unpublished observations or unlinked tracklets outside those cuts.

Snapshot SHA-256 `e7ec6b356dbb367d2928780950c0451283aa9c7c6a3f332620103f6bd3e5a3e2`.

## Other checks

The [original DECam check log](https://github.com/macrogrants/skydex/blob/0e9c01cccb31d515916e52d12ef4ce767df9b4af/findings/code/decam-cosmos-kbo1/catalogue_checks.md) preserves the MPChecker, JPL, Gaia, comet, observed-position and four-night tracklet searches, including positive controls.

The offline SkyDex check flagged six entries near the 2013 position in COSMOS. At their own observation times all were more than 20° from the predicted track. The comparison used the available spacecraft positions for Euclid and Roman CT1, and geocentric approximations for two JWST tracks, the brown dwarf and the Roman jump trail. The offline checker skips external catalogues.
