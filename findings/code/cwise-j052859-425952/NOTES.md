# Notes: white-dwarf ultracool companion search (CatWISE2020 x Gaia DR3)

Produced with AI assistance (Claude Code). All objects are candidates. Dates are UTC.

## What was run

- Primaries: 10,797 white dwarfs (Gentile Fusillo et al. 2021, Pwd > 0.75, parallax > 10 mas with S/N > 10,
  total proper motion > 80 mas/yr). 10,793 have CatWISE2020 rows in their cone; 1,443,414 CatWISE rows in total.
- Thresholds: `THRESHOLDS.txt`, written before any candidate list existed. One change after that, recorded there:
  the proper-motion error floor went from 10 to 20 mas/yr after calibration on the primaries' own CatWISE motions.
- The search was run twice. A first run rejected sources with a blank CatWISE `cc_flags` field because of a
  table-reading bug, which contradicted the written threshold ("blank cc_flags accepted"). The run reported here
  follows the written threshold. Both runs return the same five sources after all tests.
- The planned extension to all 170,883 Gaia DR3 stars within 100 pc with proper motion > 80 mas/yr was started and
  not finished. Nothing from it is used.

## Counts, real match vs control

Control: each white dwarf's motion, parallax and search radius tested against the CatWISE cone of another white
dwarf 1-8 deg away, 3 cones per white dwarf, 32,379 tests, area-weighted; "per realisation" is the weighted count
divided by 3.

| Stage | Real | Control, raw | Control, weighted | Control per realisation |
|---|---|---|---|---|
| Stage 1 (provisional zero point, loose tolerance) | 155 | 287 | 440.3 | 146.8 |
| Final proper-motion cut | 65 | 101 | 157.5 | 52.5 |
| No Gaia DR3 source with G < 20 | 47 | 69 | 109.3 | 36.4 |
| Colour-magnitude test F1 | 9 | | 18.59 | 6.2 |
| Second-epoch motion test F2 | 6 | | 1.47 | 0.5 |
| F1 and F2 | **5** | 0 | 0.0 | **0 (95% upper limit 1.0)** |

The proper-motion match by itself shows no excess over chance (47 real vs 36.4 expected). The excess appears only
after the two follow-up tests. Control sources that pass: none in this run. An earlier run, which drew different control cones and wrongly rejected blank `cc_flags`, had one (CWISE J033049.26+273537.0, weight 1.0, i.e. 0.33 per realisation). A control "pass" is a real moving
ultracool-looking source that happens to match the motion of an unrelated white dwarf.

Follow-up lookups that failed (counted as not checked, never as "no counterpart"): real 0, control 0.

Of the 47 real survivors: 5 pass both tests, 24 fail at least one, 18 had no near-IR or
optical counterpart retrieved and stay unclassified (`catalog.csv`, column `status`).

## The five that pass

| CatWISE2020 | Outcome |
|---|---|
| J002029.72-153527.5 | known: M9 companion in Rothermich et al. 2024. Dropped. |
| J014952.92-612908.0 | known: 2MASS J01495291-6129055, a Gaia DR3 G = 20.6 source already paired with its white dwarf in El-Badry et al. 2021. Dropped. |
| J024151.49+255342.6 | known: LSPM J0241+2553B (L1), Deacon et al. 2014. Dropped. |
| J133624.82+254037.2 | known: LSPM J1336+2541B (L4), Deacon et al. 2014; in the UltracoolSheet. Dropped. |
| J052859.23+425952.5 | no match in any working lookup. Reported as a candidate. |

Known and dropped: 4. New candidates: 1.

Two more published objects are among the 47 survivors and did not pass the automated tests: the T8 dwarf
CWISE J005559.92+594744.3 (F1 passed; F2 failed because the wrong optical counterpart was picked) and the L8
companion CWISE J060202.17-462447.8 (no near-IR or optical counterpart retrieved). SIMBAD (CfA mirror) was queried
along the track of all 47 (`survivors_simbad.tsv`); the other 40 have no SIMBAD object on their track, and were not
checked further because they are not claimed.

## Blind recovery of published companions

Truth list: 89 CWISE companions from Rothermich et al. 2024 (J/AJ/167/253) plus 55 companions with positions from
Deacon et al. 2014 table 12 (J/ApJ/792/119), 144 in all. For each, every Gaia DR3 star passing the primary cuts
within 300 arcsec was taken as a primary (141 primaries) and the pipeline was run with no knowledge of the companion.

- 85 of the 144 fall inside the search cone of such a primary ("in footprint").
- **28 of 85 recovered (33%)** through the proper-motion cut and Gaia veto: Rothermich et al. 20 of 52, Deacon et al. 8 of 33.
- Of the 57 misses, 55 lie outside the selection the search was designed for; 2 are inside it and fail the
  proper-motion tolerance. Inside the design selection the recovery is 28 of 30.
- Miss reasons (`recall.csv`): 15 have no CatWISE source with motion error < 60 mas/yr at the position; 12 carry a
  CatWISE contamination flag and nothing else; 9 have a motion error too large for a 4-sigma test of the primary's
  motion; 14 fall outside the pre-set WISE colour / absolute-magnitude window (9 of them brighter than
  M_W2 = 9.6, earlier than about M9), some with other flags as well; 5 fail the W2 S/N, artefact flag or
  6 arcsec inner limit; 2 fail the proper-motion tolerance.
- This test covers the proper-motion stage. The follow-up tests F1/F2 were exercised on the white-dwarf sample
  only: of the 5 published companions among the 47 survivors, 4 pass and 1 (CWISE J060202.17-462447.8, L8) had no
  near-IR or optical counterpart retrieved and could not be tested.

The search is therefore incomplete by a large factor. No statement about the frequency of such companions follows from it.

## Novelty log for CWISE J052859.23+425952.5 (all 2026-12-10)

Every path was run with positive controls (three known companions recovered by this pipeline) in the same call.
A path whose controls did not come back is listed as not validated, and counts as not checked.

| Time (UTC) | Path | Target | Controls | Verdict |
|---|---|---|---|---|
| 04:15-04:20 | SIMBAD, CfA mirror TAP: cone along the proper-motion track 1990-2026 plus identifier lookup | 0 objects | 3 of 3 found | no match |
| 04:20 | SIMBAD bibliography of the white dwarf (13 papers) | all are white-dwarf catalogues or the 40 pc sample; none mention a companion | - | no match |
| 04:20-04:35 | VizieR, CfA mirror: 274 catalogues / 796 tables (ultracool, wide-binary, white-dwarf, proper-motion lists) | only 2MASS and AllWISE rows | 3 of 3 found in literature tables | no match |
| 04:36 | El-Badry et al. 2021 wide-binary catalogue (J/MNRAS/506/2269) | no pair for the white dwarf | 2 of 2 known pairs found | no match |
| 04:38 | Local lists: UltracoolSheet v2.1.0 (Main 3,890; In Progress 3,957), Cepeda-Arroita & Rebolo (arXiv:2611.37777) catalogue (976) and known list (596), Honaker et al. (arXiv:2612.08216) (200), Schneider et al. 2026 table 1 (3,086), source text of 12 arXiv e-prints | no match | found (2 in UltracoolSheet, 1 in Honaker et al.) | no match |
| 04:26 | Gaia DR3 (IRSA and ESA) and Gaia DR4 (ESA) cone, 11 arcsec | no source | three field stars at 11-15 arcsec and the white dwarf returned by the same services | not in Gaia |
| 04:29 | Skydex repository at commit 7878f91 (text search of findings), pull-request search (all states) | no match | existing brown-dwarf findings and PRs returned | no match |
| 04:40 | arXiv API, 10 designation strings | 0 hits | 0 hits for the controls too | **not validated** |
| 04:42-04:48 | OpenAlex full text, 10 strings | 0 hits for 9, 1 error | all 4 controls HTTP 429, twice | **not validated** |
| 05:25 | Repository validator `scripts/check_finding.py` (run in a scratch clone, nothing pushed): internal dedup against 64 findings, SIMBAD 30 arcsec, Gaia DR3, Gaia DR4 black-hole / orbit / exoplanet tables, NASA Exoplanet Archive, AAVSO VSX, ALeRCE/ZTF, NED | clear, except Gaia DR3 field stars at 11.4 and 13.7 arcsec and NED rows for the AllWISE and 2MASS catalogue entries themselves (no type, no redshift, no literature reference) | the validator has no controls of its own | no match (advisory) |
| - | NASA ADS full text | - | - | not checked (needs a token) |
| - | CDS Strasbourg SIMBAD / VizieR / TAPVizieR | - | - | not checked (service down; mirrors used) |
| - | Backyard Worlds: Planet 9 internal candidate lists | - | - | not checked (not public) |

Raw tables: `novelty/`.

## What a reviewer should check

1. Search NASA ADS full text for "0528+4259" and "UCAC4 666-038250".
2. Look at the blink in the page viewer or WiseView at 82.2468, +42.9980: the source should move about 1.1 arcsec
   south per decade.
3. Decide whether a 1.8-sigma high NEOWISE parallax (50.7 +/- 12.6 mas vs 27.84 mas for the white dwarf) is
   acceptable; a foreground L dwarf at about 20 pc is the alternative reading. At 20 pc the source would have
   M_J = 14.7 with J-Ks = 1.82.
4. The white dwarf's total age is not derived here.
