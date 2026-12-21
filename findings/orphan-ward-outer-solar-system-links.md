---
id: orphan-ward-outer-solar-system-links
name: Orphan Ward links for 12 outer Solar System objects
short_description: Ten objects gain earlier or later sightings. Two more may already have older designations.
claim: I propose 41 isolated observations for ten known objects and two pairs of designations for single bodies. Joint fits span
  0.88 to 27.23 years.
claim_type: candidate linkage
kind: Outer Solar System recoveries and identifications
status: candidate
uat:
- Trans-Neptunian objects
- Astrometry
moving: true
discoverer: James Mifflin (@JM12344321)
discovered_date: '2026-12-20'
viewer: solar-orbit
batch_count: 12
identifiers:
- 2025 OH736
- 2013 AX158
- 2026 EV129
- 2025 MZ387
- 2016 SL56
- 2017 CD60
- 2017 BG237
- 2017 CT58
- 2025 NA193
- 2016 SS57
- 2015 KN419
- 2017 BS254
- 2017 BU236
- 91133 (1998 HK151)
viewer_data:
  orbits:
  - label: 2025 OH736
    a: 40.67396060431177
    e: 0.2186233132182696
    i: 15.933991999357564
    node: 188.20099548630768
    peri: 114.90323931604406
  - label: 2013 AX158
    a: 20.121279852301484
    e: 0.6420258485472575
    i: 12.62860122376384
    node: 233.0168657138061
    peri: 216.82272954890144
  - label: 2026 EV129
    a: 48.01048547144016
    e: 0.1483085594125527
    i: 19.05228667606547
    node: 15.091516973064534
    peri: 182.46670142536308
  - label: 2025 MZ387
    a: 39.17768619936042
    e: 0.2251227796148152
    i: 5.948370637732615
    node: 50.32398833801518
    peri: 180.4505994631348
  - label: 2016 SL56
    a: 39.2320214041132
    e: 0.1417152447980618
    i: 25.78831659400443
    node: 59.87667933132243
    peri: 218.32252390687157
  - label: 2017 CD60
    a: 42.161509359958885
    e: 0.0534783888382068
    i: 12.675811602978929
    node: 216.0588339842313
    peri: 50.95467586000283
  - label: 2017 BG237
    a: 61.65672450368472
    e: 0.4308239739637298
    i: 12.388766126712463
    node: 278.10963007820976
    peri: 223.80026481443895
  - label: 2017 CT58
    a: 90.50683829342547
    e: 0.5110132638016879
    i: 11.5278646634868
    node: 254.05954068852463
    peri: 218.53097524558
  - label: 2025 NA193
    a: 57.007644783396735
    e: 0.3547600796378596
    i: 7.979702595212821
    node: 291.6174212758857
    peri: 52.309876186164615
  - label: 2016 SS57
    a: 39.19470572770647
    e: 0.2367061851673808
    i: 13.336665574727444
    node: 142.30447170235516
    peri: 238.74131202312063
  - label: 2015 KN419
    a: 40.78380021064863
    e: 0.0469989648104773
    i: 28.03535193796609
    node: 191.1083654638374
    peri: 302.43938843911263
  - label: 2017 BS254
    a: 44.88927245176747
    e: 0.1304149459557295
    i: 12.276163399071804
    node: 192.19558385491695
    peri: 9.755344244985716
summary_rows:
- label: Isolated observations
  value: 41 for ten objects
  dim: Original stations and report IDs are in the table
- label: Possible aliases
  value: Two pairs
  dim: 10.04 and 27.23 years of observations
- label: Largest joint RMS
  value: 0.286″
  dim: Radial offset per observation
credit:
  observed_by: Original teams at Subaru (T09), Maunakea (568), Kitt Peak McGraw-Hill (697), Lowell Discovery Telescope (G37), CTIO
    DECam (W84) and Vera C. Rubin Observatory (X05).
  measured_by: The original MPC reporters identified by station, observation ID and source label in positions.csv.
  found_by: James Mifflin, Orphan Ward. AI assistance included OpenAI Codex for comparison, orbit fitting and writing.
data:
  survey: MPC designated observations and isolated tracklets
  release: Observations from 1998 to 2026. Status checked 21 December 2026 UTC.
  usage_rules: Credit to the original observing teams, the MPC and the JPL ephemeris service. We acknowledge the cultural significance
    of Maunakea to Native Hawaiians.
known_check:
  date: '2026-12-21'
  sources:
  - MPC get-obs and WAMO
  - MPC Isolated Tracklet File
  - JPL Small-Body Database orbital elements
  - SkyDex entries and public astrometry
  result: The 41 proposed measurements were isolated. The two pairs had distinct MPC records. The search found no earlier SkyDex
    report of these associations. Private and pending links may exist.
reported_to: MPC reports recorded on 10 December 2026 for 2025 OH736 and 2013 AX158 only. Acceptance unverified. No new MPC filing
  with this release.
reproduce:
  command: python3 findings/code/orphan-ward-outer-solar-system-links/replay.py de440s.bsp findings/code/orphan-ward-outer-solar-system-links
  files:
  - path: findings/code/orphan-ward-outer-solar-system-links/catalog.csv
    label: Object list, source counts, date spans and fitted orbital elements
  - path: findings/code/orphan-ward-outer-solar-system-links/positions.csv
    label: Measured positions, UTC times, observatory codes and source identifiers
  - path: findings/code/orphan-ward-outer-solar-system-links/tests.csv
    label: How well each orbit predicts observations held out of the fit
  - path: findings/code/orphan-ward-outer-solar-system-links/residuals.csv
    label: East, north and radial residuals by observation and test
  - path: findings/code/orphan-ward-outer-solar-system-links/design.json
    label: Initial states, observatory constants and test definitions
  - path: findings/code/orphan-ward-outer-solar-system-links/replay.py
    label: Refit the orbits and check the saved residuals
  - path: findings/code/orphan-ward-outer-solar-system-links/notes.txt
    label: Provenance, method, column definitions and limitations
  data_inputs: Run from the root of a SkyDex checkout with JPL de440s.bsp, Python 3.11+, NumPy, SciPy, astropy, astropy-iers-data,
    pyerfa, jplephem and a C compiler. Uses gravity.c from mifflin-decam-subaru-links.
---

## Plain-language summary

Two objects seen by Rubin may have been observed years before they received their current names. I also found 41 measurements that appear to extend the records of ten other objects, including a Centaur seen for only three days in 2013.

## Introduction

Orphan Ward searches for observations that the Minor Planet Center (MPC) has yet to connect to an orbit. A short arc can fit several different trajectories. The most useful test is whether adding one night explains the motion on other dates.

## Methods

I screened the project’s 2,754 hypotheses, prioritizing named objects with multiple candidate tracks, two separate designations, or close predictions for a single track. I checked the observation IDs and times, compared against SkyDex and the MPC, and fitted each candidate orbit. The catalog records the selections. The test table reports the errors when observations are withheld.

## Results

**2026 EV129 may be 2017 BU236.** The 23 Subaru positions alone miss the 2026 Rubin observations by 67.9″ RMS. Add the first Rubin point and the orbit predicts the other 12 to **0.131″ RMS**. All 36 positions fit to 0.139″ over ten years.

**2025 MZ387 may be (91133) 1998 HK151.** The 31 older positions alone miss the 2025 observations by 131.1″ RMS. Adding the first Rubin point predicts the other 15 to **0.302″ RMS**. All 47 fit to 0.243″ over 27 years.

The remaining ten links use measurements already reported by the original observers. Each row shows how much time the proposed addition covers beyond the published record.

| Object | Isolated labels | Added year | Positions added | Span in days | Joint RMS |
|---|---|---|---:|---:|---:|
| 2025 OH736 | LA6670 + t915000 | 2022, 2023 | 5 | 41 → 1098 | 0.144″ |
| 2013 AX158 | DoyR1JW + DpAP1Iv | 2015 | 6 | 3 → 776 | 0.098″ |
| 2016 SL56 | H414919 | 2015 | 5 | 107 → 411 | 0.199″ |
| 2017 CD60 | H291078 | 2018 | 5 | 96 → 361 | 0.192″ |
| 2017 BG237 | H269877 | 2018 | 3 | 99 → 418 | 0.286″ |
| 2017 CT58 | H319994 | 2018 | 3 | 91 → 356 | 0.223″ |
| 2025 NA193 | t870404 | 2023 | 2 | 136 → 825 | 0.200″ |
| 2016 SS57 | S025199 | 2013 | 3 | 107 → 1146 | 0.122″ |
| 2015 KN419 | H456162 | 2016 | 3 | 56 → 323 | 0.165″ |
| 2017 BS254 | H240076 | 2019 | 6 | 71 → 774 | 0.229″ |

## Discussion

The **2013 AX158** link extends a three-day record to 776 days. With either 2015 date omitted, the other predicts it to within 0.21″ per position. The eight single-date additions are less secure. The largest miss before fitting those tracks is 11.88″ for 2015 KN419. These are proposed associations. Independent astrometry at another opposition or an MPC identification would test them further.
