## skydex check summary

### `findings/tic-845715917-eclipse-characterization.md` (`id: tic-845715917-eclipse-characterization`, `kind: candidate eclipsing stellar system`, `sha256:ada34499c300b2ff…`)

| Check | Result | Detail |
| --- | --- | --- |
| Internal skydex dedup | **CLEAR** | 0 matches across 478 existing finding(s) |
| Viewer schema | **CLEAR** | `viewer: data-plot` (1 series, 26 real points) |
| Code & calculations | **CLEAR** | 6 file(s) attached (27 KB total) |
| SIMBAD (host / object class) | **UNAVAILABLE** | SIMBAD timeout/error: HTTP Error 404: Not Found |
| Gaia DR3 (all-sky star / blend) | **UNAVAILABLE** | Gaia DR3 timeout/error: The read operation timed out |
| Gaia DR4 BH candidates (126) | **CLEAR** | 0 of 126 Gaia DR4 BH candidates (`gaiadr4.bh_two_body_orbit`) within 20" |
| Gaia DR3 & DR4 NSS orbits | **CLEAR** | 0 Gaia DR3 NSS two-body orbits within 15" (DR4: The read operation timed out) |
| Gaia DR4 exoplanets (9,595) | **UNAVAILABLE** | Gaia DR4 exoplanets TAP error: The read operation timed out |
| NASA Exoplanet Archive | **CLEAR** | 0 confirmed exoplanets within 30" |
| AAVSO VSX (variable stars) | **CLEAR** | 0 AAVSO VSX variables within 20" |
| ALeRCE / ZTF (transients/alerts) | **CLEAR** | 0 ZTF/ALeRCE alert objects within 15" |
| NED (extragalactic / lenses / AGN) | **MATCH_FOUND** | WISEA J095950.94-660433.1 (Extragalactic) @ 1.4" |
| Literature (OpenAlex / arXiv) | **CLEAR** | 0 indexed works in OpenAlex/arXiv for exact phrase `TIC 845715917`, `TIC 845715911` |
| IMCCE SkyBoT (Solar System at epoch) | **SKIPPED** | stationary entry (`moving: false`) |

> **Scope note:** External checks above are advisory context only (never hard-fail CI). `HOST_CATALOGUED` means the host star is in the survey catalogue as expected, not that the claimed companion or phenomenon was already reported. Automated queries cover only the specific catalogues listed in this table (they do not exhaustively search full-text papers under alternate designations or unpublished survey queues); domain-specific checks belong in `known_check:`.
