---
id: roman-1084-nep-transient
name: Discovery of a 61-Day Five-Band Extragalactic Transient (ROMAN-1084-T1) in Public NASA Roman Commissioning Data of the North
short_description: 5-band (F087–F184), 43-visit extragalactic transient (peak F158 = 25.24 AB; +108% L3 diff, 29×MAD; 0 archival hits)
claim: Uncataloged 61-day five-band extragalactic transient discovered across 135 multi-epoch NASA Roman PID 1084 NEP skycells (561,175 sources), verified by direct raw L3 pixel subtraction (+108.0% flux gain, 29x empirical neighbor MAD, 46σ blank-sky / 27σ...
claim_type: new discovery
kind: extragalactic-transient-sn-tde
uat:
- Transient sources
- Supernovae
- Near infrared astronomy
moving: false
discoverer: Wilson Ching Wai Fung (@wilsoncwfung)
discovered_date: '2026-12-11'
viewer: figure
images:
  figure: findings/assets/roman-1084-nep-transient/figure1.webp
  figure_caption: Multi-panel verification figure for ROMAN-1084-T1 (Project Wren / AAS84925 (ms_id=162142)).
  survey: auto
coords:
  ra_deg: 263.02828
  dec_deg: 73.15693
identifiers:
- ROMAN-1084-T1
- AAS84925 (ms_id=162142)
summary_rows:
- label: RNAAS / Registry
  value: AAS84925 (ms_id=162142)
  dim: '2026-12-11'
- label: Program
  value: NASA Roman PID 1084 (CAR-917 NEP)
- label: Skycell
  value: 261p72x42y67 (also 261p72x67y58)
- label: Cadence
  value: 43 visits · 61 days (Oct 1 – Dec 1)
- label: Bands
  value: F087, F106, F129, F158, F184
- label: Pre-Onset Host
  value: F158 = 25.18 ± 0.01 AB (resolved)
reproduce:
  files:
  - path: findings/code/roman-1084-nep-transient/summary.json
    label: Derived measurements, metrics & prior-art audit JSON
  data_inputs: NASA Roman Space Telescope WFI Commissioning (Public Commissioning S3 Archive (stpubdata.s3.amazonaws.com/roman/public/))
credit:
  observed_by: NASA Roman Space Telescope / STScI Commissioning Team
  measured_by: Wilson Ching Wai Fung (Project Wren)
  found_by: Wilson Ching Wai Fung (@wilsoncwfung)
data:
  survey: NASA Roman Space Telescope WFI Commissioning
  release: Public Commissioning S3 Archive (stpubdata.s3.amazonaws.com/roman/public/)
  usage_rules: Public non-embargoed archival data
known_check:
  date: '2026-12-11'
  sources:
  - status
  - summary
  result: novel_roman_nep_transient
reported_to: Research Notes of the AAS (RNAAS), submitted 2026-12-11, AAS84925 (ms_id=162142) — Under review at RNAAS (intake acknowledged 2026-12-14; CC BY 4.0 license signed 2026-12-15)
---

## Plain-language summary
Uncataloged 61-day five-band extragalactic transient discovered across 135 multi-epoch NASA Roman PID 1084 NEP skycells (561,175 sources), verified by direct raw L3 pixel subtraction (+108.0% flux gain, 29x empirical neighbor MAD, 46σ blank-sky / 27σ....

## Submission & Priority Record
- **Original discovery & submission date:** `2026-12-11`
- **Formal submission record:** Research Notes of the AAS (RNAAS), submitted 2026-12-11, AAS84925 (ms_id=162142) — Under review at RNAAS (intake acknowledged 2026-12-14; CC BY 4.0 license signed 2026-12-15)
- **Author:** Wilson Ching Wai Fung (ORCID `0009-0008-2810-6612`, `@wilsoncwfung`), Project Wren.

- Priority & cross-link note: Originally discovered and received by RNAAS on `2026-12-10` (`AAS84925`, `ms_id=162142`), two days prior to the independent Skydex report `roman-pfac-changing-sources-2026` (`2026-12-12` by `@pmcao`, where this source corresponds to lead transient `P1084_F07`). Cross-linked here to preserve both independent multi-band analyses.

## Methods & Results
ROMAN-1084-T1 (RA = 263.02828 deg, Dec = +73.15693 deg, Draco / North Ecliptic Pole) is an uncataloged near-infrared extragalactic transient discovered in a blind 61-day variability sweep across 135 multi-epoch skycells (561,175 unmasked sources; 2026 October 1 to December 1) of NASA Nancy Grace Roman Space Telescope commissioning Program 1084 (CAR-917: PFAC Deep Field). Monitored across 43 coadded visits in five WFI bands (F087, F106, F129, F158, F184), it rises from a flat, resolved compact pre-onset host galaxy (F158 = 25.18 ± 0.01 AB, extended relative to field stars) between October 7 and 10, peaks near October 29 at host-subtracted F158 = 25.24 ± 0.02 AB and F184 = 25.36 ± 0.05 AB, and declines smoothly by +0.56 ± 0.07 mag over 32.7 d through December 1 while reddening in F129 − F184. Direct raw Level-3 pixel subtraction isolates a clean circular point source in F158, F184, and F129 against 80 magnitude-matched neighbor controls (MAD = 3.5%), with zero counterparts in SIMBAD, NED, VizieR, Pan-STARRS, WISE, TNS, or Legacy DR10 (r > 25.9).

| Metric | Value |
| --- | --- |
| `Program` | NASA Roman PID 1084 (CAR-917 NEP) |
| `Skycell` | 261p72x42y67 (also 261p72x67y58) |
| `Cadence` | 43 visits · 61 days (Oct 1 – Dec 1) |
| `Bands` | F087, F106, F129, F158, F184 |
| `Pre-Onset Host` | F158 = 25.18 ± 0.01 AB (resolved) |
| `Host-Sub Peak` | F158 = 25.24 AB · F184 = 25.36 AB |
| `Post-Peak Fade` | +0.56 ± 0.07 mag / 32.7 d (F158) |
| `Raw L3 Gain` | +107% (F158) · +93% (F184) · +84% (F129) |

## Prior-Art Audit & Caveats
- **status:** novel_roman_nep_transient
- **summary:** Zero counterparts in SIMBAD (10"), NED (10"), VizieR (3"), Pan-STARRS DR1 (5"), AllWISE/CatWISE2020 (5"), and TNS (10"). Legacy Survey DR10 forced photometry shows only a marginal 3.2σ g~26.4 detection and r > 25.87, z > 24.31 (3σ).

**Caveats:** No spectroscopic redshift is available; while the rise time, decline rate, cooling F129 − F184 color evolution, and small (~12–25 mas) sub-pixel host offset are consistent with a z ~ 0.8–1.5 Type Ia or core-collapse supernova, a nuclear tidal disruption event (TDE) or compact AGN flare cannot be excluded without spectroscopy or continued fading. A 15-day sampling gap between October 14 and October 29 limits the exact peak-epoch precision, and resampled 0.055"/px L3 coadds have correlated pixel noise (which makes empirical neighbor-control MAD the primary significance metric).
