---
id: roman-wfi-commissioning-archival-null-and-crossmatch-limits
name: 'Roman WFI Commissioning: 11 Archival Null Searches & Gaia DR4 / OGLE Cross-Match Censuses'
batch_count: 11
short_description: 11 Roman WFI commissioning archival null searches and Gaia DR4 / OGLE cross-match censuses
claim: 'We consolidate 11 Roman WFI commissioning archival searches and external-catalog cross-match studies
  originally submitted across PRs #2390-#2406: 5 strict null-result searches (COSMOS+Kepler planetary
  nebulae, COSMOS Hickson-style compact galaxy groups, COSMOS smoothed LSB dwarfs, Kepler-field globular
  clusters beyond known NGC 6791, and LMC Gaia DR4-new foreground candidates) plus 6 Gaia DR4 / OGLE disposition
  and variability censuses (Kepler DR4 variables, 25 Kepler DR4 XP classification outliers, Program 1007
  DR4 NSS orbital systems, Program 1043 F158-F213 color-change sources, 335 Program 1054 bulge microlensing
  events, and Program 1018 OGLE LMC eclipsing binaries).'
claim_type: null-result
status: candidate
kind: archival-null-and-crossmatch
uat:
- Infrared astronomy
- Sky surveys
- Astrometry
- Gravitational microlensing
moving: false
discoverer: Phuong M. Cao (@pmcao), Anna Cao, Alex Cao
discovered_date: '2026-12-13'
reproduce:
  files:
  - path: findings/code/roman-wfi-commissioning-archival-null-and-crossmatch-limits/archival_null_and_crossmatch_11.csv
    label: All 11 Roman WFI archival null searches and Gaia DR4 / OGLE cross-match censuses
  data_inputs: Public Nancy Grace Roman Space Telescope WFI commissioning catalogs (COSMOS, Kepler, LMC,
    Bulge, 1007, 1043), Gaia DR4, and OGLE.
---

## Summary

This entry consolidates **11 Roman WFI commissioning archival null searches and Gaia DR4 / OGLE cross-match censuses** originally submitted across PRs `#2390`–`#2406`. Five studies establish **calibrated null results** (zero surviving candidates past frozen selection and randomized/shifted control gates), while six report **cross-match dispositions, variability limits, and archival recoveries** across the COSMOS (`1049`), Kepler (`1007`, `1087`), LMC (`1018`), Bulge (`1054`), and `1043` commissioning footprints.

## Consolidated Catalog of Searches & Censuses

| Type | Programs | Study | Key Result / Limit |
| --- | --- | --- | --- |
| `measurement` | `1007` | **Gaia DR4 NSS orbital systems in the Roman program-1007 footprint: disposition and characterization** | Gaia DR4 NSS orbital systems in Roman 1007 footprint: disposition and one-night characterization |
| `measurement` | `1043` | **F158-F213 colour-changing sources in Roman program 1043** | F158-F213 colour-change search in Roman program 1043: gated epoch colours, repeat floors, pixel-vetted finalists |
| `measurement` | `1054` | **Roman 1054 known bulge microlensing events x Gaia DR4: per-event source characterization and gated anomalies** | 335 known 2026 bulge microlens groups x Gaia DR4 sources: Tier-A verdicts, shifted controls, planted test |
| `measurement` | `1087` | **Gaia DR4 variables in the Roman Kepler tile (program 1087): counterparts, unexplained subset and Roman verification limits** | DR4 variables x Kepler tile 1087: 748,618 primary matches vs <=1,843 shifted; no variable survives verification |
| `null-result` | `1049` | **Roman COSMOS (program 1049): Hickson-style compact galaxy group (N>=4) search and its limits** | COSMOS compact groups (extended, colour-concordant): no significant excess over randomised-colour controls; limits only |
| `null-result` | `1087` | **Roman Kepler-field tile (program 1087): globular-cluster search and its limits** | Kepler tile point-source density scan: top excess is known NGC 6791; no new cluster candidate |
| `null-result` | `multiple` | **Roman COSMOS and Kepler tile fields: planetary-nebula colour/morphology search, and its limits** | COSMOS+Kepler PN colour/morphology search: no excess, Kepler PN recovery 0/6; no candidates |
| `null-result` | `multiple` | **Roman COSMOS: smoothed low-surface-brightness dwarf search and its limits** | COSMOS smoothed LSB dwarf search: no candidate passes frozen checks |
| `null-result` | `multiple` | **Roman LMC Gaia DR4-new match search: limits** | 151653 Roman LMC sources newly matched in Gaia DR4; no foreground candidate survives frozen gates |
| `recovery` | `1018` | **Roman program 1018: OGLE LMC eclipsing-binary saturated-tier two-epoch recovery vs ephemeris (measurement)** | 1018 OGLE eclipsing binaries: F146 two-epoch vs ephemeris; SAT k=1.01+/-0.30, UNSAT k=0.70+/-0.10 |
| `stellar-classification-candidates` | `1087` | **Roman Kepler tile: Gaia DR4 XP classification of bright point sources in program 1087, and its limits** | 25 pixel-verified claimed XP outliers in Kepler tile; census in tables |

## Methodology & Controls

- **Null-calibration gates:** Every search compared primary detections against shifted-coordinate or randomized-color control fields and planted/known-object recovery checks (e.g., recovering `NGC 6791` in the Kepler cluster density scan while finding no new cluster; measuring `0/6` known Kepler PN recovery to calibrate survey sensitivity).
- **Cross-match vetting:** Gaia DR4 NSS orbits, variable stars, XP spectral outliers (`25` pixel-verified candidates in Program `1087`), and `335` known 2026 bulge microlens groups in Program `1054` were cross-matched with shifted-sky false-match controls and saturation/crowding gates.

## Caveats & Data Access

- **Commissioning completeness:** Search limits reflect early Roman WFI commissioning depths, footprints, and saturation floors (including bright-star saturation in crowded Bulge and LMC fields).
- **Machine-readable archive:** Complete quantitative claims and metadata for all 11 studies are preserved in `findings/code/roman-wfi-commissioning-archival-null-and-crossmatch-limits/archival_null_and_crossmatch_11.csv`.
