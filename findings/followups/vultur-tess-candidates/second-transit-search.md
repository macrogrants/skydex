---
parent: vultur-tess-candidates
id: second-transit-search
title: "Second-event search of the VULTUR singles: one on-target repeat, three periods traced to binaries"
kind: follow-up
author: "Tim Lantin (@timlantin)"
date: 2026-12-09
summary: "All public TESS products for 16 VULTUR singles: TIC 447447071 shows a second on-target dip 1044.615 d later (15 period aliases left); TIC 438342844, 259117607 and 307717272 repeat at 28.81, 28.83 and 40.42 d as off-target or binary eclipses."
evidence:
  - label: Data checked
    value: "MAST, accessed 2026-12-09: SPOC 2-min, TESS-SPOC, QLP (SAP and detrended) and TGLC light curves, 6-20 sectors per target, plus TESScut pixels for 9 sector gaps and all centroid checks"
  - label: TIC 447447071
    value: "Dips at BTJD 3115.856 (sector 66) and 4160.471 (sector 103), both within 3.2 arcsec of the target; allowed P = 1044.615 d / k, k in {1-9, 11, 14, 18, 21, 23, 28}"
  - label: TIC 438342844
    value: "5 eclipses, P = 28.8136 d; difference images sit 34-40 arcsec from the target, 1.0 arcsec from TIC 438357439 (Tmag 13.56)"
  - label: TIC 259117607
    value: "P = 28.8328 d with a secondary eclipse 3.94 d after primary; difference images sit 45 arcsec away, 5 arcsec from TIC 259117651"
  - label: TIC 307717272
    value: "The VULTUR dip is the 0.4% secondary of a 40.416-d eclipsing binary with a 7% primary, within 6 arcsec of the target"
  - label: Pipeline controls
    value: "Blind recovery of TOI-4406 b (30.081 vs 30.0835 d) and TOI-3362 b (18.093 vs 18.0953 d); the centroid code reproduces the published 18.5-arcsec offset of TIC 462454008"
  - label: Non-TESS archives
    value: "ZTF has no coverage (Dec -55 to -75); SuperWASP DR1 holds at most 335 points per target; ASAS-SN not searched"
reported_to: "not yet"
reproduce:
  command: "python3 findings/followups/vultur-tess-candidates/code/second-transit-search/fetch.py findings/followups/vultur-tess-candidates/code/second-transit-search/targets.csv data && python3 findings/followups/vultur-tess-candidates/code/second-transit-search/search.py findings/followups/vultur-tess-candidates/code/second-transit-search/targets.csv data out --inject 200"
  files:
    - path: findings/followups/vultur-tess-candidates/code/second-transit-search/search.py
      label: Matched-filter search, inverted-flux control, injection test and window function
    - path: findings/followups/vultur-tess-candidates/code/second-transit-search/stslib.py
      label: Shared light-curve loading and detrending
    - path: findings/followups/vultur-tess-candidates/code/second-transit-search/fetch.py
      label: MAST inventory and download
    - path: findings/followups/vultur-tess-candidates/code/second-transit-search/ephem.py
      label: Ephemeris fit and alias test
    - path: findings/followups/vultur-tess-candidates/code/second-transit-search/tcut.py
      label: TESScut aperture photometry
    - path: findings/followups/vultur-tess-candidates/code/second-transit-search/diffimg.py
      label: Difference-image centroids
    - path: findings/followups/vultur-tess-candidates/code/second-transit-search/targets.csv
      label: Targets with the parent's epochs, depths and durations
    - path: findings/followups/vultur-tess-candidates/code/second-transit-search/targets_real.csv
      label: Depths and durations re-measured here for the six reproduced events
    - path: findings/followups/vultur-tess-candidates/code/second-transit-search/events_parent_params.csv
      label: Every candidate event found, searching with the parent's parameters
    - path: findings/followups/vultur-tess-candidates/code/second-transit-search/events_remeasured_params.csv
      label: Candidate and inverted-flux control events, searching with re-measured parameters
    - path: findings/followups/vultur-tess-candidates/code/second-transit-search/summaries.json
      label: Per-target coverage, injection recovery and surviving period aliases
    - path: findings/followups/vultur-tess-candidates/code/second-transit-search/diffimg_results.csv
      label: Difference-image centroid offsets
    - path: findings/followups/vultur-tess-candidates/code/second-transit-search/null_coverage_parent_params.csv
      label: Per-target phase coverage and excluded period fractions
    - path: findings/followups/vultur-tess-candidates/code/second-transit-search/ctl_toi.csv
      label: Blind-recovery controls on TOI-4406 b and TOI-3362 b
    - path: findings/followups/vultur-tess-candidates/code/second-transit-search/lit_checks.txt
      label: Catalogue cross-match log, 2026-12-09
    - path: findings/followups/vultur-tess-candidates/code/second-transit-search/plot_events.py
      label: Plot of repeat events
    - path: findings/followups/vultur-tess-candidates/code/second-transit-search/plot_parent.py
      label: Plot of each parent event in every product
    - path: findings/followups/vultur-tess-candidates/code/second-transit-search/clusters.py
      label: Event clustering across products
    - path: findings/followups/vultur-tess-candidates/code/second-transit-search/neigh.py
      label: Neighbour lookup for centroid positions
    - path: findings/followups/vultur-tess-candidates/code/second-transit-search/controls.csv
      label: Control target list
---

## Findings

This follow-up addresses the parent's open question, "a second transit for any of the 18 singles would fix its period". It builds on work by Gilang Adam (@bO-05), who reported the events, and by Rob Sneiderman (@Robby955), who had already fixed two of the 18 in `vultur-eclipse-periods`: HD 144343 (TIC 297958526, 23.112 d) and the TIC 462454008 aperture (12.1977 d, on neighbour TIC 462454007). Those two are not redone here except as blind controls. The same code returns 23.110 d and 12.197 d as their shortest surviving periods. Analysis was produced with AI assistance (Claude Code) and has not been independently reviewed.

The parent scan used one sector per star, followed by a QLP-only box search for second events. This search used every light-curve product at MAST for the remaining 16 targets, a running-median detrend, and a box matched filter at 0.5, 1 and 2 times the reported duration. An event counts only if it appears in every sensitive product that covers it.

**One candidate second transit, on target.**

- **TIC 447447071.** The sector 66 event (BTJD 3115.856, 0.7% deep, 2.5 h, V-shaped) is present in SPOC 2-min, TESS-SPOC and QLP. A matching dip occurs at BTJD 4160.471 in sector 103 (QLP 200-s data and TESScut pixels), 0.5-0.6% deep. [Both dips (PNG)](https://raw.githubusercontent.com/macrogrants/skydex/main/findings/followups/vultur-tess-candidates/assets/second-transit-search/ev_447447071.png) Difference-image centroids fall 0.7 and 3.2 arcsec from the target. The separation is 1044.615 d. After removing every alias whose predicted transits fall on clean data without a dip, 15 periods remain: 1044.61, 522.31, 348.21, 261.15, 208.92, 174.10, 149.23, 130.58, 116.07, 94.97, 74.62, 58.03, 49.74, 45.42 and 37.31 d. The period is not yet fixed. The V shape and depth are also consistent with a grazing eclipsing binary. The second event claimed and then rejected by the parent (BTJD 3830.11) falls at a data-gap edge and is not used.

**Three periods fixed, none of them a planet on the target.**

| TIC | Period (d) | Events | Where the light is lost | Reading |
|---|---|---|---|---|
| 438342844 | 28.8136 | 5 (sectors 38, 64, 65, 99, 101) | 34-40 arcsec from target, 1.0 arcsec from TIC 438357439 (Tmag 13.56) | Candidate eclipsing binary on the neighbour. Half the period is excluded by 5 clean non-detections. No VSX, Gaia DR3 or SIMBAD variable entry at that position. |
| 259117607 | 28.8328 | 4 primaries (2 shallower ones in sectors 101-102), secondaries 3.94 d later | 45 arcsec from target, 5 arcsec from TIC 259117651 (Tmag 13.31) | Eccentric eclipsing binary on the neighbour. IJspeert et al. list both TIC numbers as candidates. Rob Sneiderman had matched the parent event to their 28.8439-d entry. |
| 307717272 | 40.4160 | 4 primaries (7%), 11 secondaries (0.4%) | 3-6 arcsec from target | The VULTUR event is the secondary eclipse, 4.50 d before each primary. IJspeert et al. list 80.80 d, twice this value. |

[TIC 438342844 eclipses (PNG)](https://raw.githubusercontent.com/macrogrants/skydex/main/findings/followups/vultur-tess-candidates/assets/second-transit-search/ev_438342844.png). For TIC 438342844 a period fitted to the first three eclipses predicts the sector 99 and 101 eclipses to within the 22-minute search grid. The QLP depth varies from 1.2% to 0.35% between sectors as the aperture changes, which is expected for an off-target source.

**TIC 329538966** repeats every 12.7218 d (at least 8 primary eclipses in sectors 11-101, with secondaries near phase 0.59), close to the 12.7126-d SPOC TCE the parent lists. The source is unresolved here: the difference images peak 33 arcsec away, beside the known 0.4395-d eclipsing binary Gaia DR3 5843098290890587520, whose own variability contaminates them.

**TIC 89408968** shows a real dip in SPOC, TESS-SPOC and QLP SAP flux, but it is about 0.12% deep and 18 h long, far from the reported 417 ppm and 6 h. Its single difference image peaks 38 arcsec from the target, 1.2 arcsec from TIC 89408965 (Tmag 12.45). The target is Tmag 6.5 and saturated, so this offset is tentative. No repeat appears in both the SPOC-family and QLP products across 11 sectors.

**Nine reported events were not reproduced here, so no period search is meaningful for them.** In each case the listed product was inspected at the reported epoch. These readings were made by eye from plots of the public light curves, backed by box depths. They were not made with the parent's own code or flux column, so the parent pipeline may have seen something these products do not show:

| TIC | What the data show at the reported epoch |
|---|---|
| 208411530 | QLP cadences are quality-flagged and SAP flux is unstable. TESScut photometry is flat to about 0.2%, against a reported 2.06% dip. |
| 230981701 | A 0.35% brightening immediately precedes the "dip" in all four products. |
| 235013992 | First cadences after the sector 1 orbit gap (SPOC 2-min ramp only). |
| 262708210 | End of sector 6 orbit 1, inside a steep scattered-light ramp. |
| 282090844 | Inside the sector 6 orbit gap. No product has data within 0.2 d. |
| 291436895 | An isolated data island inside the gap, on a star with 0.4% rotational modulation. |
| 314001570 | A 2% brightening lasting 0.3 d begins at the reported epoch. No dip is present. |
| 327669298 | At the sector 68 orbit gap. QLP SAP flux shows no dip. |
| 341731802 | First cadences after the sector 7 gap. TESS-SPOC is flat there. |

**TIC 359278618** (Tmag 3.95) is ambiguous: a 0.15% feature exists in SPOC and QLP but not TGLC, amid 0.1% variability on similar timescales.

## Checks and limits

- Controls: with one transit supplied as the "single", the search recovered 6 further transits of TOI-4406 b and 8 of TOI-3362 b at the published ephemerides. Inverted-flux searches gave 0-1 events at SNR 6 or more for the targets with repeats. Injected boxes at the reference depth were recovered in all 122-280 trials per target in sensitive light curves for the six reproduced events.
- Events present only in QLP SAP flux while SPOC data covering the same times showed nothing were rejected. This removed an apparent 8.04-d series on TIC 307717272 and several dips on TIC 89408968.
- The alias list for TIC 447447071 assumes strict periodicity and a constant depth of at least half the reference 0.5%. Sector 12 has pixels but no pipeline light curve and was searched only in simple-aperture TESScut photometry.
- Centroids come from 15x15-pixel TESScut difference images (out-of-transit minus in-transit) with 21-arcsec pixels. They separate sources tens of arcseconds apart, not close companions.
- Per-target coverage, period-exclusion fractions and event tables are in the attached files. For targets whose event was not reproduced those numbers describe the data, not a constraint on a real companion.
- CDS Strasbourg was unavailable on 2026-12-09, so VizieR and SIMBAD checks used the Harvard mirrors. None of the 18 was in the TOI or ExoFOP CTOI tables on that date. ASAS-SN was not queried. ADS and arXiv full text, Gaia DR4 tables and TNS were not searched, so the TIC 438357439 eclipsing-binary candidate and the TIC 447447071 second event are new only with respect to the catalogues listed.

## Data and reproduction

Scripts: `fetch.py` (MAST inventory and download), `search.py` (search, controls, window function), `ephem.py` (ephemeris fit and alias test), `tcut.py` and `diffimg.py` (TESScut photometry and centroids). Credit: NASA TESS, the SPOC, TESS-SPOC, MIT QLP and TGLC teams, MAST and TESScut, the NASA Exoplanet Archive, SuperWASP, AAVSO VSX, Gaia DPAC, IJspeert et al. (2024), lightkurve, astropy and astroquery.
