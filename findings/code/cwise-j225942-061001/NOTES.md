# Notes: ultracool companions to Gaia stars within 100 pc (CatWISE2020 x Gaia DR3)

Produced with AI assistance (Claude Code). All objects are candidates. Dates are UTC, 2026-12-10.

## What was run

Same scripts and `THRESHOLDS.txt` as the white-dwarf pass; nothing was tuned. Primaries: Gaia DR3, parallax S/N > 10,
total proper motion > 80 mas/yr, 5/6-parameter solutions, white dwarfs already searched removed. Blocks of 3,000
primaries in descending proper motion; CatWISE cones were deleted after each block.

| Pass | Primaries with cones | Blocks | Proper-motion range | Control tests |
|---|---|---|---|---|
| Within 50 pc | 31,955 | 11 of 11 | all > 80 mas/yr | 95,818 |
| 50-100 pc shell | 89,840 | 31 of 43 (stopped at a time limit) | >= 104 mas/yr | 269,480 |

## Real vs control

Control: each primary's motion, parallax and radius tested against the CatWISE cone of another primary 1-8 deg away
(3 per primary), area-weighted, divided by 3.

| Stage | 50 pc real | 50 pc control | Shell real | Shell control |
|---|---|---|---|---|
| Stage 1 | 979 | 885.8 | 1,347 | 1,338.2 |
| Final proper-motion cut | 413 | 360.5 | 534 | 543.3 |
| No Gaia DR3 source with G < 20 | 272 | 240.2 | 414 | 408.5 |
| Colour-magnitude test F1 | 49 | 28.8 | 70 | 59.3 |
| Second-epoch motion test F2 | 32 | 8.5 | 37 | 15.7 |
| F1 and F2 | 16 | 4.4 | 21 (19 distinct sources) | 6.4 |

Control passes are real ultracool movers that also match an unrelated primary with a similar motion. The control
keeps each source at its true separation from its own cone's primary, so it measures how often the motion test is
satisfied by accident; it does not measure how often an unrelated source lands close to a primary. Follow-up
lookups that failed (not checked, never "no counterpart"): shell real 7, shell control 21; 50 pc real 0, control 2.

## Outcome of the passes

- 50 pc: 16 sources pass, all already in SIMBAD. Two unclassified leads (near HD 344709 and UPM J1442-5937) were
  vetted with UKIDSS GPS and VVV and rejected as stationary, reddened background stars.
- Shell: 19 distinct sources pass (`catalog.csv`): 14 known, 3 not claimed after vetting, 1 unconfirmed lead
  (CWISE J054858.80+501859.0), 1 reported as a candidate (CWISE J225942.22-061001.2).

## Blind recovery

Truth list: 89 CWISE companions from Rothermich et al. 2024 (J/AJ/167/253) and 55 from Deacon et al. 2014 table 12
(J/ApJ/792/119). 85 of the 144 fall in the cone of a Gaia star passing the primary cuts; 28 of 85 (33%) are returned
through the proper-motion stage (Rothermich 20 of 52, Deacon 8 of 33). 55 of the 57 misses are outside the designed
selection; inside it the recovery is 28 of 30. Reasons per object: `recall.csv`. Known companions also fail the
follow-up tests at a noticeable rate (for example Wolf 1130 B, BD+06 2986B, LP 261-75 B in the 50 pc pass).

## Novelty log for CWISE J225942.22-061001.2

Run together with five other targets and three positive controls (LSPM J1336+2541B, LSPM J0241+2553B,
CWISE J002029.72-153527.5).

| Time (UTC) | Path | Target | Controls | Verdict |
|---|---|---|---|---|
| 18:46 | SIMBAD, CfA mirror TAP: cone along the track 1995-2026 and identifier lookup | 0 objects | 3 of 3 found | no match |
| 19:04 | SIMBAD 30 arcsec cone; primary's references (GALAH DR3, Gaia Catalogue of Nearby Stars, SDSS DR17) | only the primary; no companion paper | - | no match |
| 18:46 | Local lists: UltracoolSheet v2.1.0, Cepeda-Arroita & Rebolo (arXiv:2611.37777), Honaker et al. (arXiv:2612.08216), Schneider et al. 2026 table 1, 12 arXiv source texts | not found | found (UltracoolSheet, Honaker et al.); another target of this batch was found in Schneider et al. | no match |
| 18:47-18:52 | VizieR, CfA mirror: 9 of 9 chunks answered, 274 catalogues / 796 tables named in the replies | rows only in Gaia DR3, 2MASS, SDSS DR16 | 3 of 3 in literature tables; two other targets matched Hartman & Lepine 2020 | no match |
| 19:04 | Gaia DR3 and DR4 (ESA archive), 25 arcsec cone | DR3: position only; DR4: full astrometry, motion equal to the primary's | primary returned by the same query | in Gaia as a source |
| 19:04 | arXiv API: 3 designations of the source, 2 names of the primary | 0 hits | "Ross 458" 3 hits; "LSPM J1336+2541" 0 hits | no match for names; designations not validated |
| 19:04 | Skydex repository at commit 51f063c (text search), pull-request search (all states) | no match | PR #75 returned for its own designation | no match |
| - | NASA ADS full text; CDS Strasbourg; Gaia DR4-based binary catalogues; Backyard Worlds internal lists | - | - | not checked |

A VizieR answer was counted only when the reply text named the table. El-Badry et al. 2021 (J/MNRAS/506/2269) was
named in the replies and has no row for this pair; the companion had no proper motion in Gaia EDR3, so that
catalogue could not have contained it.

## What a reviewer should check

1. NASA ADS full text for "UCAC4 420-148341" and "2259-0610".
2. Whether a Gaia DR4 wide-binary or 100 pc catalogue already lists source 2634959451095193344 as a companion.
3. The blink: the source moves about 1.2 arcsec east per decade; the object 5 arcsec west does not.

## Repository validator (advisory, 19:10 UTC, run in a scratch clone; nothing pushed)

`scripts/check_finding.py` exit 0. Internal dedup clear against 145 findings. It reports: the primary in SIMBAD at
17 arcsec; the Gaia DR3 position-only entry of the source; a Gaia non-single-star orbital solution for the primary
(period 568 d in DR3, 572 d in DR4); the primary as a rotational variable in AAVSO VSX; two ZTF alert objects with
1-2 detections at 1.5 and 9.2 arcsec; the 2MASS entry of the source in NED (catalogue row, no classification
retrieved). Gaia DR4 black-hole and exoplanet tables and OpenAlex did not answer (timeouts, HTTP 429): not checked.
