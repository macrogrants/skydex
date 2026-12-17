---
id: roman-1092-binaries
name: Ten Uncataloged Short-Period Eclipsing and Contact Binaries Beyond Gaia DR4 in NASA Roman Program 1092
short_description: Blind 18-detector (167,318-source) 15.62 hr Roman F184 stare discovery of ten raw L2-verified short-period...
claim: First Discovery & Multi-Cycle Characterization
claim_type: new discovery
kind: short-period-eclipsing-contact
uat:
- Eclipsing binary stars
- Contact binary stars
- Variable stars
moving: false
discoverer: Wilson Ching Wai Fung (@wilsoncwfung)
discovered_date: '2026-12-11'
viewer: figure
images:
  figure: findings/assets/roman-1092-binaries/figure1.webp
  figure_caption: Multi-panel verification figure for ROMAN-1092-B01..B10 (AAS84963).
  survey: auto
coords:
  ra_deg: 138.796999
  dec_deg: -70.535909
identifiers:
- ROMAN-1092-B01..B10
- AAS84963
summary_rows:
- label: RNAAS / Registry
  value: AAS84963
  dim: '2026-12-11'
- label: detectors scanned
  value: '18'
- label: exposures per chip
  value: '104'
- label: total sources
  value: '167318'
- label: eligible stars
  value: '96901'
- label: baseline hr
  value: '15.62'
reproduce:
  files:
  - path: findings/code/roman-1092-binaries/summary.json
    label: Derived measurements, metrics & prior-art audit JSON
  data_inputs: NASA Roman Space Telescope WFI Commissioning (Public Commissioning S3 Archive (stpubdata.s3.amazonaws.com/roman/public/))
credit:
  observed_by: NASA Roman Space Telescope / STScI Commissioning Team
  measured_by: Wilson Ching Wai Fung
  found_by: Wilson Ching Wai Fung (@wilsoncwfung)
data:
  survey: NASA Roman Space Telescope WFI Commissioning
  release: Public Commissioning S3 Archive (stpubdata.s3.amazonaws.com/roman/public/)
  usage_rules: Public non-embargoed archival data
known_check:
  date: '2026-12-11'
  sources:
  - Gaia DR4 (vari_classifier + vari_eb)
  - Gaia DR3 Variability
  - SIMBAD (826 field objects)
  - AAVSO VSX (15" API)
  - ASAS-SN (107 field variables)
  result: 0 / 10 (9 undetected, B07 NON_VARIABLE at G=20.96)
reported_to: Submitted to Research Notes of the AAS (RNAAS) on 2026-12-11, AAS84963 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
batch_count: 10
---

## Plain-language summary
First Discovery & Multi-Cycle Characterization.

## Submission & Priority Record
- **Original discovery & submission date:** `2026-12-11`
- **Formal submission record:** Submitted to Research Notes of the AAS (RNAAS) on 2026-12-11, AAS84963 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
- **Author:** Wilson Ching Wai Fung (ORCID `0009-0008-2810-6612`, `@wilsoncwfung`).

## Methods & Results
A blind near-infrared time-series search of 167,318 sources (96,901 eligible stars) across all 18 Wide Field Instrument detectors in NASA Roman Space Telescope commissioning Program 1092 (CAR-218; 104 306.8 s F184 exposures over 15.62 hr on 2026 Nov 12–13) achieved 7.6–14.6 mmag ensemble-detrended repeatability at F184 = 18–22 AB. The pipeline blindly recovered 14 known Gaia DR3/DR4 variables (validating orbital periods to 0.13–1.3% for P < 7 hr) and uncovered ten uncataloged short-period eclipsing and contact binary candidates (ROMAN-1092-B01 through B10; F184 = 20.10–24.20 AB) beyond the Gaia DR4 variability limit (nine undetected in Gaia DR4, B07 flagged NON_VARIABLE at G = 20.96). Six are continuous periodic systems (P_orb = 6.04–13.58 hr, including the 24.20 AB outer-halo system B09 and red M-dwarf candidate B08), and four are detached multi-eclipse binaries (B02–B05, P_orb ≈ 7.7 to ≥15.8 hr). Every system is confirmed in raw Level-2 Out−In pixel differences (+8.9σ to +237.3σ) with sub-pixel centroid locks (Δc ≤ 0.036″; 0.010″ on B07 after 0.03 px registration).

| Metric | Value |
| --- | --- |
| `detectors_scanned` | 18 |
| `exposures_per_chip` | 104 |
| `total_sources` | 167318 |
| `eligible_stars` | 96901 |
| `baseline_hr` | 15.62 |
| `repeatability_floor_18_22` | 7.6 – 14.6 mmag |
| `gaia_controls_recovered` | 14 (0.13–1.3% P match) |
| `new_binaries_count` | 10 |

## Prior-Art Audit & Caveats
- **Gaia DR4 (vari_classifier + vari_eb):** 0 / 10 (9 undetected, B07 NON_VARIABLE at G=20.96)
- **Gaia DR3 Variability:** 0 / 10 (14 known controls recovered separately)
- **SIMBAD (826 field objects):** 0 / 10
- **AAVSO VSX (15" API):** 0 / 10

**Caveats:** Because the commissioning parallel baseline spans 15.62 hr with a 2.62 hr split interruption (5.11–7.73 hr), B02/B04 have one gap-truncated eclipse and B05 has both eclipses truncated (P ≥ 15.8 hr if circular); B03–B05 carry P vs. P/2 (or eccentric) degeneracies pending multi-night follow-up. For nearly sinusoidal B06/B07 (P_LS ≈ 3.02–3.03 hr) and negatively skewed B09 (P/2 = 3.70 hr, d ~ 70–110 kpc if F-type EW), single-period fast rotators, SX Phe/HADS pulsators, or sdB+dM reflection binaries remain viable alternatives. Provisional Level-4 commissioning zero-points match archival SEDs within ~0.05 mag.
