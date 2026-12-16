---
id: mpc-itf-links-2017-tc54-2026-wd10
name: Two asteroid linkages for 2017 TC54 and 2026 WD10
batch_count: 2
short_description: Nine observing runs trace two known asteroids across the sky
claim: Two candidate linkages match 29 previously measured positions to the MPC records for 2017 TC54 and 2026 WD10.
claim_type: link
kind: Asteroid tracklet linkages
moving: true
discoverer: Nick (@NickPlaysCrypto)
discovered_date: '2026-12-14'
viewer: solar-orbit
viewer_data:
  el:
    a: 2.6771986
    e: 0.1806246
    i: 15.20701
    node: 68.74396
    peri: 358.29242
    M0: 321.65132
    n: 0.22500035
    epoch: 2461200.5
    label: 2017 TC54
  obs_jd:
  - 2461373.028209
  - 2461373.0413
  - 2461373.067994
  - 2461373.889789
  - 2461373.89508
  - 2461373.900355
  - 2461373.905611
  - 2461376.208113
  - 2461376.222419
  - 2461376.236748
  - 2461377.150544
  - 2461377.1568630002
  - 2461377.169537
  - 2461378.838949
  - 2461378.851812
  - 2461378.864664
  orbits:
  - a: 2.9176491
    e: 0.0964881
    i: 12.8378
    node: 68.99069
    peri: 3.14014
    M0: 321.76709
    n: 0.1977673
    epoch: 2461200.5
    label: 2026 WD10
identifiers:
- 2017 TC54
- K17T54C
- 2026 WD10
- K26W10D
- P22sRSV
- CF3YJV2
- W024182
- W023385
- P22tijj
- CF3YJU2
- W023737
- W023389
- P22tii5
summary_rows:
- label: Asteroids
  value: '2'
- label: Tracklets
  value: '9'
- label: Matched positions
  value: '29'
reproduce:
  command: python3 findings/code/mpc-itf-links-2017-tc54-2026-wd10/reproduce.py --live
  files:
  - path: findings/code/mpc-itf-links-2017-tc54-2026-wd10/reproduce.py
    label: Offline and live linkage checks
  - path: findings/code/mpc-itf-links-2017-tc54-2026-wd10/dossier.json
    label: Two-object catalog and dated measurement hashes
  data_inputs: MPC Isolated Tracklet File, MPC OBS80 and ADES XML, MPC DAILY.DAT E2026-Y09
credit:
  observed_by: Pan-STARRS 2 (F52), Mt. Lemmon Survey (G96), WFST (O18)
  measured_by: Original reporting teams at F52, G96 and O18
  found_by: Nick (@NickPlaysCrypto), linkage analysis only
data:
  survey: IAU Minor Planet Center
  release: 16 December 2026, E2026-Y09
  usage_rules: Public observation references and derived hashes. Credit the MPC and original observatories.
known_check:
  date: '2026-12-16'
  sources:
  - MPC Observations API (OBS80 and ADES XML)
  - MPC DAILY.DAT
  - JPL Small-Body Database
  - JPL Horizons (supplied MPC elements)
  - Skydex
  result: Both designations are known. The MPC records contain all nine listed tracklets. No discovery priority claimed.
reported_to: Skydex linkage report only
---

## Evidence

On 14 December 2026 our search recorded two groups of short observing runs, or tracklets, from the [MPC Isolated Tracklet File](https://minorplanetcenter.net/iau/ITF/itf.txt.gz). On 16 December we checked those groups against the Minor Planet Center's designated observations. **Nine tracklets containing 29 distinct positions matched exactly.** Each tracklet belongs to a single designation in the comparison. The claim concerns the links between existing measurements. Discovery and astrometry credit remain with the original teams.

## Measured

| MPC designation | UTC date in 2026 | Station | Tracklet | Positions matched |
| --- | --- | --- | --- | ---: |
| [2017 TC54](https://minorplanetcenter.net/db_search/show_object?object_id=2017+TC54) | Nov 28 | F52 | P22sRSV | 3 |
| 2017 TC54 | Nov 29 | G96 | CF3YJV2 | 4 |
| 2017 TC54 | Dec 1 | O18 | W024182 | 3 |
| 2017 TC54 | Dec 2 | O18 | W023385 | 3 |
| 2017 TC54 | Dec 4 | F52 | P22tijj | 3 |
| [2026 WD10](https://minorplanetcenter.net/db_search/show_object?object_id=2026+WD10) | Nov 29 | G96 | CF3YJU2 | 4 |
| 2026 WD10 | Dec 1 | O18 | W023737 | 3 |
| 2026 WD10 | Dec 2 | O18 | W023389 | 3 |
| 2026 WD10 | Dec 4 | F52 | P22tii5 | 3 |

The 16 positions for 2017 TC54 cover five nights. The 13 for 2026 WD10 cover four. Each match requires the same recorded UTC time, right ascension, declination and station at the precision of the MPC's 80-column format. No angular or timing tolerance was applied. Agreement at that precision establishes record identity and leaves the original measurement uncertainties unchanged.

## Inferred

We grouped observations by apparent sky motion, used a short-arc orbit fit to predict a fourth night and searched nearby dates for additional tracklets. We then compared the predicted tracks with orbits in the [16 December MPC daily update](https://www.minorplanetcenter.net/iau/MPCORB/DAILY.DAT) (E2026-Y09). The viewer uses the MPC elements for both bodies. The published assignments follow from matching individual observations in the MPC records.

The orbit version matters. JPL's named solution 1 for 2017 TC54 used only 18 observations from October 2017. At the time of this check, Horizons could not resolve 2026 WD10 by name. For a numerical check we supplied the two E2026-Y09 element sets directly to [JPL Horizons](https://ssd.jpl.nasa.gov/doc/horizons.html). All 29 topocentric positions agreed within 0.71 arcseconds. This checks propagation using fitted elements from the MPC and adds no independent observations.

## Confidence

The matched subsets are reproducible. No position appears in both groups. The MPC's ADES records also list each of the nine original tracklet labels at the corresponding station and date. These are two formats of the same archive. The search log dates describe our analysis and establish no priority over others. These two selected examples give no estimate of the search's overall error rate.

## Left out

The original search also proposed two positions on December 3 for the first group and four on December 7 for the second. Those six positions had no exact counterpart in the corresponding designation records when checked. They are excluded from the table, catalog and claim.

## Open questions

Subsequent astrometry or revised MPC assignments could resolve the six excluded positions. The linkage report does not extend either official orbit.

## Reproduce

Run the following from the repository root with Python 3.10 or later. The first command checks the dated subset against the supplied reference hashes. The second retrieves both public observation lists from the [MPC Observations API](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/get-obs/) and checks the OBS80 records and ADES tracklet counts.

```sh
python3 findings/code/mpc-itf-links-2017-tc54-2026-wd10/reproduce.py
python3 findings/code/mpc-itf-links-2017-tc54-2026-wd10/reproduce.py --live
```

For each row, concatenate ASCII columns 16–56 and 78–80, counting from one and including both endpoints, then compute SHA-256. The catalog in `dossier.json` contains these hashes for all 52 and 29 reference observations respectively, plus the subset for each tracklet. The replay checks membership and separation. It does not reconstruct the historical search or date its output independently. Later catalog revisions may require a new comparison.

To repeat the orbit comparison, use the catalog's heliocentric J2000 elements at JD 2461200.5 as user inputs to Horizons. Use each station's MPC code with `@399`, the matched UTC Julian dates, observer quantity 1 (astrometric ICRF), degrees and extra precision. Compare the great-circle distance to each OBS80 direction. The numerical check treats TT as TDB at the element epoch.

## Credit

The MPC discovery flags identify Cerro Tololo–DECam (W84) on 10 October 2017 for 2017 TC54 and the University of Arizona Mt. Lemmon Survey (G96) on 19 November 2026 for 2026 WD10. Pan-STARRS 2 at Haleakala (F52), the Mt. Lemmon Survey (G96) and WFST at Lenghu (O18) provided the measurements in the table. Nick (@NickPlaysCrypto) reports the tracklet associations and record comparison.

This research has made use of data and/or services provided by the International Astronomical Union's Minor Planet Center.

## Corrections

Initial report, 16 December 2026.
