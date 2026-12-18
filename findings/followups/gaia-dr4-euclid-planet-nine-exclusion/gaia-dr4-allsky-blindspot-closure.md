---
parent: gaia-dr4-euclid-planet-nine-exclusion
id: gaia-dr4-allsky-blindspot-closure
title: "Rescanning all 1,062 crowded Gaia DR4 tiles closes 100% of the sky for G ≤ 20.68 dwarf planets (r = 25–150 AU)"
kind: follow-up
author: "Nikhil Vinay Sharma (@nnnvs)"
affiliation: "Independent Researcher"
orcid: "0009-0007-9457-0096"
date: "2026-12-18"
summary: "Rescanning all 1,062/1,062 crowded Gaia DR4 tiles (14,261.3 deg², 20.66M orphans) closes 3,072/3,072 all-sky coverage (100.00%, r=25–150 AU, G≤20.68), recovering DTN0001 (new, 28 det) and 2026 ED138 (in parent 23, n=7) for 24 unique bodies and 0 new 500+ km worlds."
evidence:
  - label: Blind-spot closure
    value: "1,062 / 1,062 crowded tiles (14,261.3 deg², 34.57% sky: 11 timeout_zeroed + 140 bulge_rerun_2062 + 911 dense_no_bright_p9) -> 3,072 / 3,072 all-sky (100.00% = 41,253.0 deg²)"
  - label: Orphans & triage
    value: "20,659,421 single-semester AllSourceAstrometry orphans (matched_transits_sso = 0, 16.5 ≤ G ≤ 20.68); 760 priority chains triaged (750 resolved via EpochPhotometry; 10 Pass-1 no_ep; 0 unidentified verified movers)"
  - label: Blind recovery (DTN0001)
    value: "New beyond parent 23: 5 visits / 28 det in tiles 2607 & 2616 (1,522.59 d, 2015–2019, b = +3.50° at V3); 8-planet Gaia-L2 2D RMS 0.0738″; blind 6-epoch DECam W84 RMS 0.259″; 0 rev-L2-parallax (2,218.54″) & 0/60 time-shuffled nulls"
  - label: Blind recovery (2026 ED138)
    value: "Independent crowded-tile recovery overlapping parent 23 (tile 2642, b = -3.39°, H = 2.86, ~1,000 km, r = 46.2 AU, Δ = 45.5 AU): n = 7 (2016-07-24, dt = 19.79 h, G = 19.68, rms_lin = 0.068″, |dv/dt| = 0.00151″/hr²), matching 10-yr MPC Gaia-L2 N-body to mean 0.254″ (0.353″ max)"
  - label: All-sky union & null
    value: "24 unique outer-SS bodies across 3,072 tiles (23 parent incl. 2026 ED138 + 1 new DTN0001); 90 stationary-point MBAs separated (13/13 low-acc n = 3 matched to MPCORB at 0.35″–6.38″); 0 new uncataloged 500+ km dwarf planets"
images:
  figure: findings/followups/gaia-dr4-euclid-planet-nine-exclusion/assets/gaia-dr4-allsky-blindspot-closure/allsky_closure.webp
  figure_caption: "Equatorial Mollweide map of all 3,072 HEALPix Nside=16 Gaia DR4 tiles showing West-Roberts (2026) uncapped tiles (2,010, gray) and all 1,062 rescanned blind-spot tiles across three disjoint passes (438 blue, 139 green, 485 orange; 3,072/3,072 = 100.00% = 41,253.0 deg²). Gold and pink stars mark the blind Galactic-plane recoveries DTN0001 (newly recovered beyond parent 23) and 2026 ED138 (independent crowded-tile recovery overlapping parent 23); cyan triangles mark the 90 separated stationary-point main-belt asteroids."
reproduce:
  repo: null
  command: python3 -I -W error findings/followups/gaia-dr4-euclid-planet-nine-exclusion/code/gaia-dr4-allsky-blindspot-closure/verify.py
  data_inputs: "Parent gaia_dr4_tiles_3072.csv and recovered_outer_ss_23.csv; ESA Gaia DR4 AllSourceAstrometry and EpochPhotometry (ESA TAP/DataLink and CDN77 Parquet mirror); JPL Horizons DE440s and Gaia L2 (-139479) ephemerides; MPCORB.DAT.gz, MPC Distant.txt, and IMCCE SkyBoT as of 2026-12-18."
  files:
    - path: findings/followups/gaia-dr4-euclid-planet-nine-exclusion/code/gaia-dr4-allsky-blindspot-closure/verify.py
      label: "Zero-dependency stdlib verifier checking exact 3,072-tile partition, parent 24-body deduplication, source_id>>51 indexing, kinematics, and MBA matches"
    - path: findings/followups/gaia-dr4-euclid-planet-nine-exclusion/code/gaia-dr4-allsky-blindspot-closure/blindspot_tiles_1062.csv
      label: "All 1,062 rescanned blind-spot HEALPix tiles with West-Roberts tier, pass assignment, orphan counts, and raw chains"
    - path: findings/followups/gaia-dr4-euclid-planet-nine-exclusion/code/gaia-dr4-allsky-blindspot-closure/detections_dtn0001_ed138.csv
      label: "All 35 blind Gaia DR4 detections (28 DTN0001 + 7 2026 ED138) with epochs, coordinates, G magnitudes, and source_ids"
    - path: findings/followups/gaia-dr4-euclid-planet-nine-exclusion/code/gaia-dr4-allsky-blindspot-closure/low_acc_mba_matches_13.csv
      label: "Exact 8-planet Gaia-L2 N-body MPCORB identifications for all 13 low-acceleration n = 3 main-belt asteroids"
---

## Findings

In `gaia-dr4-euclid-planet-nine-exclusion`, Jacob West-Roberts (`@jwestrob`) completed `2,010` uncapped HEALPix `Nside = 16` Gaia DR4 tiles (`26,991.7 deg²`, `65.43%`), while `1,062 / 3,072` crowded tiles (`14,261.3 deg²`, `34.57%`) exceeded the 10,000-pair seed cap: `11` `timeout_zeroed` Galactic-center tiles, `140` `bulge_rerun_2062` tiles reprocessed only at `r = 150–1,550 AU`, and `911` truncated `dense_no_bright_p9` tiles.

We rescanned **all `1,062 / 1,062` (`100.00%`) blind-spot tiles** at `r = 25–150 AU`, `G ≤ 20.68` using `gaiadr4.all_source_astrometry` single-semester orphans (`in_gaia_source = False`, `matched_semesters = 1`, `matched_transits_sso = 0`, `16.5 ≤ G ≤ 20.68`), bright-star halo masks (`G < 7.5` scaled `1′–60′`; local `G < 13.5` within `15″`), collinear `n ≥ 3` micro-tracklets, `EpochPhotometry` triage, quadratic acceleration filtering (`|dv/dt| ≤ 0.025″/hr²`), and 8-planet Gaia-L2 N-body fitting. Requiring `matched_transits_sso = 0` excludes Gaia-DPAC-linked known bodies (e.g., `Quaoar`, `Mani`) while retaining unlinked outer-SS worlds. Three disjoint passes (`0` overlap) close **`3,072 / 3,072` tiles (`100.00%` = `41,253.0 deg²`)**, giving **`24` unique outer-SS bodies** combined and **`0` new uncataloged `500+ km` dwarf planets**.

|Component|Tiles|Area (`deg²`)|Sky `%`|Orphans|Triaged|Outer-SS|MBAs|New|
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
|West-Roberts (uncapped; all-sky*)|2,010|26,991.7|65.43%|—|—|23*|—|0|
|Pass 1 (`11` GC, `140` Bulge, `287` South)|438|5,881.8|14.26%|12,636,532|131|1 (`DTN0001`)|4|0|
|Pass 2 (Anticenter & North plane)|139|1,866.6|4.52%|1,062,608|33|0|0|0|
|Pass 3 (Remaining `dense_no_bright_p9`)|485|6,512.9|15.79%|6,960,281|596|1 (`2026 ED138`†)|86|0|
|**Blind-Spot Closure**|**1,062**|**14,261.3**|**34.57%**|**20,659,421**|**760**|**2**|**90**|**0**|
|**All-Sky Union (deduplicated)**|**3,072**|**41,253.0**|**100.00%**|—|—|**24**|—|**0**|

*\*West-Roberts's 23 recoveries include 3 crowded-tile bodies (`Mani`, `2026 ED138`, `Quaoar`). †`2026 ED138` overlaps West-Roberts's 23-body table; `DTN0001` is newly recovered (`23 + 1 = 24` unique).*

### Blind Positive Controls & Main-Belt Separation

- **`DTN0001` (tiles `2607`, `2616`; new beyond parent 23):** Blindly recovered across **5 visits / 28 detections (`1,522.59 d`, `2015–2019`, `b = +3.50°` at V3)**. Its 8-planet Gaia-L2 orbit yields **`2D RMS = 0.0738″`** (`max 0.1309″`), cold-start leave-one-opposition-out **mean `0.677″` (2015) and `0.227″` (2019)**, and **blind Gaia-only 6-epoch DECam (`W84`) RMS `0.259″`**, with `0` reversed-L2-parallax (`2,218.54″`, `~3.0 × 10⁴×`) and `0 / 60` time-shuffled nulls.
- **`2026 ED138` (tile `2642`, `b = -3.39°`, `H = 2.86`, `~1,000 km`, `r = 46.2 AU, Δ = 45.5 AU`):** Independent crowded-tile **`n = 7` recovery** (`2016-07-24`, `dt = 19.79 h`, `G = 19.68`, `rms_lin = 0.068″`, `|dv/dt| = 0.00151″/hr²`) overlapping parent row 8, matching 10-yr MPC Gaia-L2 N-body propagation to **mean `0.254″`** (`0.353″` max, `dv = 0.0077″/hr`).
- **MBAs:** `750 / 760` chains resolved via `EpochPhotometry` (`10` Pass-1 `no_ep`; `0` unidentified verified movers); all **`90` stationary-point MBAs** separated, including **`13 / 13` low-acceleration `n = 3` movers** matched to numbered MPCORB MBAs (`0.35″–6.38″`).

### Scope, Caveats & Credit

- **Scope:** Intra-visit `2.5″–24″` micro-tracklets target `r = 25–150 AU` dwarf planets (`0.25″–7.5″/hr`). Slower `r > 150 AU` Planet Nine orbits in the `11` `timeout_zeroed` tiles remain outside this search; West-Roberts's `10.90%` v3.0 exclusion stands unchanged.
- **Caveats:** Efficiency drops near `G_50 = 20.45` / `G ≤ 20.68` (`G ≤ 20.25` in dense `timeout_zeroed` cores), excludes `matched_transits_sso > 0` DPAC-linked bodies, `n ≤ 2` / `verified_transits = 0` `Sedna`-like detections, and bright-star masks, and leaves `10` Pass-1 `no_ep` chains without `EpochPhotometry`.
- **Credit:** ESA Gaia DPAC (`Gaia DR4`), Jacob West-Roberts (`@jwestrob`), Jiapeng Gao (`DTN0001`), and MPC contributors.
