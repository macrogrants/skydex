---
id: roman-wfi-25-vetted-tns-transients
name: 'Roman WFI: 25 Vetted WIS-TNS Transient Discoveries (Dec 2026)'
batch_count: 25
short_description: 25 vetted Roman WFI NIR transients on WIS-TNS (5 PSN, 20 Other; PFAC, EDFS/HLTDS &
  COSMOS)
claim: We consolidate 25 vetted near-infrared transient candidates from public Nancy Grace Roman Space
  Telescope WFI commissioning imaging (PFAC, EDFS/HLTDS, and COSMOS fields) registered on WIS-TNS between
  2026-12-16 and 2026-12-19 UTC (5 PSN, 20 Other; Report Nos. 337208-337885). This entry consolidates
  the 17-object Roman catalog and 8 formerly standalone single-AT Roman entries into one unified catalog,
  excluding the 4 standalone multi-epoch Roman transient entries (AT 2026anzr, aobl, aobm, aobn). All
  25 candidates remain unclassified pending spectroscopy.
claim_type: new discovery
status: candidate
kind: transient-candidate
uat:
- Supernovae
- Transient sources
- Infrared astronomy
moving: false
discoverer: Phuong M. Cao (@pmcao), Anna Cao, Alex Cao, Ayan Mitra
discovered_date: '2026-12-19'
viewer: data-plot
coords:
  ra_deg: 265.29299
  dec_deg: 73.23812
identifiers:
- AT 2026anne
- AT 2026annf
- AT 2026anng
- AT 2026annh
- AT 2026anni
- AT 2026annj
- AT 2026annm
- AT 2026annn
- AT 2026anno
- AT 2026annp
- AT 2026annq
- AT 2026anyf
- AT 2026anyg
- AT 2026anyh
- AT 2026anyl
- AT 2026anyn
- AT 2026anyo
- AT 2026aobp
- AT 2026aobq
- AT 2026aobr
- AT 2026aobt
- AT 2026aobx
- AT 2026aoci
- AT 2026aock
- AT 2026aoem
reported_to: WIS-TNS (Report Nos. 337208-337885)
reproduce:
  files:
  - path: findings/code/roman-wfi-25-vetted-tns-transients/roman_tns_25_catalog.csv
    label: Catalog of 25 Roman WFI WIS-TNS transients (coords, photometry, URLs, vetting notes)
  data_inputs: Public Nancy Grace Roman Space Telescope WFI Level-2/3 imaging (PFAC, EDFS/HLTDS, COSMOS);
    WIS-TNS discovery certificates.
viewer_data:
  plot:
    title: '25 Vetted Roman WFI WIS-TNS Transients: Peak AB Mag vs Baseline Arc'
    x_label: Observed Arc (days)
    y_label: Peak Brightness (AB mag, brighter up)
    y_invert: true
    series:
    - label: Other (n=20)
      mode: markers
      color: '#0570b0'
      points:
      - - 30.91
        - 22.612
      - - 5.87
        - 24.25
      - - 30.89
        - 23.553
      - - 30.9
        - 25.698
      - - 5.86
        - 24.397
      - - 5.89
        - 25.814
      - - 5.91
        - 25.923
      - - 38.47
        - 24.182
      - - 28.22
        - 24.301
      - - 30.75
        - 26.179
      - - 5.87
        - 25.823
      - - 5.89
        - 24.955
      - - 0.08
        - 26.473
      - - 5.73
        - 25.798
      - - 58.33
        - 24.161
      - - 66.52
        - 21.94
      - - 12.65
        - 24.73
      - - 5.86
        - 25.658
      - - 44.68
        - 21.987
      - - 0.11
        - 24.645
    - label: PSN (n=5, incl. lead AT 2026annm)
      mode: markers
      color: '#d95f02'
      points:
      - - 5.92
        - 24.59
      - - 5.93
        - 24.509
      - - 5.9
        - 25.554
      - - 44.59
        - 24.167
      - - 5.91
        - 23.372
---

## Summary

This consolidated catalog combines **25 vetted Roman WFI near-infrared transient candidates** registered on WIS-TNS between **2026-12-16 and 2026-12-19 UTC** (Report Nos. `337208`–`337885`) across **COSMOS** (`1`), **EDFS/HLTDS** (`3`), **PFAC** (`21`). It unifies the prior 17-object Roman catalog (`#2650`) with the 8 single-AT Roman entries (`AT 2026anyn, aobq, aobr, aobt, aobx, aoci, aock, aoem`) into a single `batch_count: 25` record. The sample comprises **5 `PSN`** (`AT 2026annm, annn, anno, annp, annq`, led by `AT 2026annm` at `0.22"` north of an extended source) and **20 `Other`**, spanning **`21.94`–`26.47` AB** at peak and **`0.08`–`66.52` d** in observed arc. Four separately detailed multi-epoch Roman transient entries (`AT 2026anzr`, `AT 2026aobl`, `AT 2026aobm`, `AT 2026aobn`) remain standalone findings.

## Vetting & Known-Object Checks

Candidates were vetted in public Roman L2/L3 multi-band imaging (`F062`–`F184`) using multi-detector / roll-angle verification, predecessor-persistence checks where applicable (e.g., `AT 2026aobp` and `AT 2026aoem`: `0/96` persistence across dithered visits), and archival screening against **WIS-TNS** (`15"` live cone prior to filing), **Gaia**, **PS1/Legacy DR10**, and **ZTF**.

## Catalog Table

| Designation | Report | Field | RA (deg) | Dec (deg) | Cat | Filters | N | Arc (d) | Peak AB |
| --- | ---: | --- | ---: | ---: | --- | --- | ---: | ---: | ---: |
| [AT 2026anne](https://www.wis-tns.org/object/2026anne) | [337208](https://www.wis-tns.org/object/2026anne/discovery-cert) | PFAC | 264.49020 | +73.15300 | Other | `F087,F129,F158` | 6 | 30.91 | 22.612 |
| [AT 2026annf](https://www.wis-tns.org/object/2026annf) | [337209](https://www.wis-tns.org/object/2026annf/discovery-cert) | PFAC | 263.42405 | +72.96947 | Other | `F087,F106,F129,F158` | 5 | 5.87 | 24.250 |
| [AT 2026anng](https://www.wis-tns.org/object/2026anng) | [337210](https://www.wis-tns.org/object/2026anng/discovery-cert) | PFAC | 263.94728 | +73.04346 | Other | `F087,F106,F129,F158` | 7 | 30.89 | 23.553 |
| [AT 2026annh](https://www.wis-tns.org/object/2026annh) | [337211](https://www.wis-tns.org/object/2026annh/discovery-cert) | PFAC | 265.25390 | +73.00720 | Other | `F087,F106,F129,F158` | 5 | 30.90 | 25.698 |
| [AT 2026anni](https://www.wis-tns.org/object/2026anni) | [337212](https://www.wis-tns.org/object/2026anni/discovery-cert) | PFAC | 263.49472 | +73.04999 | Other | `F106,F129,F158` | 4 | 5.86 | 24.397 |
| [AT 2026annj](https://www.wis-tns.org/object/2026annj) | [337213](https://www.wis-tns.org/object/2026annj/discovery-cert) | PFAC | 263.96940 | +73.30372 | Other | `F106,F158` | 3 | 5.89 | 25.814 |
| [AT 2026annm](https://www.wis-tns.org/object/2026annm) | [337221](https://www.wis-tns.org/object/2026annm/discovery-cert) | PFAC | 265.29299 | +73.23812 | PSN | `F087,F106,F129,F158` | 5 | 5.92 | 24.590 |
| [AT 2026annn](https://www.wis-tns.org/object/2026annn) | [337222](https://www.wis-tns.org/object/2026annn/discovery-cert) | PFAC | 265.01015 | +73.06952 | PSN | `F087,F106,F158` | 4 | 5.93 | 24.509 |
| [AT 2026anno](https://www.wis-tns.org/object/2026anno) | [337223](https://www.wis-tns.org/object/2026anno/discovery-cert) | PFAC | 264.21876 | +72.97449 | PSN | `F087,F106,F129,F158` | 5 | 5.90 | 25.554 |
| [AT 2026annp](https://www.wis-tns.org/object/2026annp) | [337224](https://www.wis-tns.org/object/2026annp/discovery-cert) | PFAC | 264.49527 | +73.28759 | PSN | `F106,F129` | 4 | 44.59 | 24.167 |
| [AT 2026annq](https://www.wis-tns.org/object/2026annq) | [337225](https://www.wis-tns.org/object/2026annq/discovery-cert) | PFAC | 265.26410 | +73.10703 | PSN | `F087,F106,F129,F158` | 5 | 5.91 | 23.372 |
| [AT 2026anyf](https://www.wis-tns.org/object/2026anyf) | [337593](https://www.wis-tns.org/object/2026anyf/discovery-cert) | PFAC | 265.45138 | +73.12868 | Other | `F087,F106,F158,F184` | 5 | 5.91 | 25.923 |
| [AT 2026anyg](https://www.wis-tns.org/object/2026anyg) | [337594](https://www.wis-tns.org/object/2026anyg/discovery-cert) | PFAC | 263.92649 | +73.22339 | Other | `F087,F106,F129,F158` | 9 | 38.47 | 24.182 |
| [AT 2026anyh](https://www.wis-tns.org/object/2026anyh) | [337595](https://www.wis-tns.org/object/2026anyh/discovery-cert) | PFAC | 264.99753 | +73.26864 | Other | `F087,F106,F158,F184` | 10 | 28.22 | 24.301 |
| [AT 2026anyl](https://www.wis-tns.org/object/2026anyl) | [337599](https://www.wis-tns.org/object/2026anyl/discovery-cert) | PFAC | 264.27240 | +73.42007 | Other | `F158` | 4 | 30.75 | 26.179 |
| [AT 2026anyn](https://www.wis-tns.org/object/2026anyn) | [337601](https://www.wis-tns.org/object/2026anyn/discovery-cert) | PFAC | 263.02211 | +72.98182 | Other | `F087,F106,F129,F158` | 4 | 5.87 | 25.823 |
| [AT 2026anyo](https://www.wis-tns.org/object/2026anyo) | [337602](https://www.wis-tns.org/object/2026anyo/discovery-cert) | PFAC | 263.63565 | +73.29479 | Other | `F087,F106,F129,F158,F184` | 6 | 5.89 | 24.955 |
| [AT 2026aobp](https://www.wis-tns.org/object/2026aobp) | [337795](https://www.wis-tns.org/object/2026aobp/discovery-cert) | EDFS/HLTDS | 58.80825 | -49.31905 | Other | `F087,F129,F158` | 3 | 0.08 | 26.473 |
| [AT 2026aobq](https://www.wis-tns.org/object/2026aobq) | [337797](https://www.wis-tns.org/object/2026aobq/discovery-cert) | PFAC | 264.34379 | +73.12831 | Other | `F158` | 2 | 5.73 | 25.798 |
| [AT 2026aobr](https://www.wis-tns.org/object/2026aobr) | [337798](https://www.wis-tns.org/object/2026aobr/discovery-cert) | PFAC | 262.43654 | +73.22782 | Other | `F129,F158,F184` | 9 | 58.33 | 24.161 |
| [AT 2026aobt](https://www.wis-tns.org/object/2026aobt) | [337800](https://www.wis-tns.org/object/2026aobt/discovery-cert) | PFAC | 264.63609 | +73.13283 | Other | `F087,F106,F129,F146,F158,F184` | 10 | 66.52 | 21.940 |
| [AT 2026aobx](https://www.wis-tns.org/object/2026aobx) | [337805](https://www.wis-tns.org/object/2026aobx/discovery-cert) | EDFS/HLTDS | 59.11586 | -49.34341 | Other | `F129,F158` | 4 | 12.65 | 24.730 |
| [AT 2026aoci](https://www.wis-tns.org/object/2026aoci) | [337819](https://www.wis-tns.org/object/2026aoci/discovery-cert) | PFAC | 264.41389 | +72.94443 | Other | `F129,F158` | 2 | 5.86 | 25.658 |
| [AT 2026aock](https://www.wis-tns.org/object/2026aock) | [337821](https://www.wis-tns.org/object/2026aock/discovery-cert) | COSMOS | 149.88291 | +2.37934 | Other | `F062,F158` | 6 | 44.68 | 21.987 |
| [AT 2026aoem](https://www.wis-tns.org/object/2026aoem) | [337885](https://www.wis-tns.org/object/2026aoem/discovery-cert) | EDFS/HLTDS | 59.30730 | -49.57055 | Other | `F062,F087,F106` | 3 | 0.11 | 24.645 |

## Caveats & Follow-up

- **No spectroscopy:** All 25 sources remain photometrically selected candidates without spectroscopic confirmation or host redshifts.
- **Short-arc entries:** Several `Other` candidates (e.g., `AT 2026aobp` at `0.08 d`, `AT 2026aoem` at `0.11 d`, `AT 2026aobq` and `AT 2026aoci` with `N = 2` epochs) have minimal temporal baselines and require additional epochs to distinguish extragalactic transients from faint variables or artifacts.
- **Data access:** Full catalog metadata, certificate links, and per-object vetting notes are stored in `findings/code/roman-wfi-25-vetted-tns-transients/roman_tns_25_catalog.csv`.
