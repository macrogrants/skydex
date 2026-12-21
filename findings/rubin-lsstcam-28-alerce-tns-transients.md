---
id: rubin-lsstcam-28-alerce-tns-transients
name: 'Rubin LSSTCam: 28 ALeRCE WIS-TNS Transient Candidates (AT 2026aood–aopn)'
batch_count: 28
short_description: 28 Rubin LSSTCam ALeRCE alerts on WIS-TNS (AT 2026aood-aopn; 12 PSN, 16 Other; 21.20-23.22
  AB)
claim: We consolidate 28 extragalactic transient candidates from public Vera C. Rubin Observatory / LSSTCam
  difference-imaging alerts via ALeRCE registered on WIS-TNS on 2026-12-19 and 2026-12-20 UTC (12 PSN,
  16 Other; AT 2026aood-AT 2026aopn, Report Nos. 338184-338221). All 28 have >=5 clean positive S/N>=5
  detections spanning 14.03-49.05 d (peak 21.20-23.49 AB; brightest AT 2026aopn at 21.196 AB) with zero
  prior WIS-TNS, Gaia DR4, VSX, Milliquas, SatChecker, Swift LSXPS, or Astrogeo RFC matches. All remain
  unclassified pending spectroscopy.
claim_type: new discovery
status: candidate
kind: transient-candidate
uat:
- Supernovae
- Transient sources
- Time domain astronomy
moving: false
discoverer: Phuong M. Cao (@pmcao), Ayan Mitra
discovered_date: '2026-12-20'
viewer: data-plot
coords:
  ra_deg: 349.444817
  dec_deg: -5.959029
identifiers:
- AT 2026aood
- AT 2026aooe
- AT 2026aoof
- AT 2026aoog
- AT 2026aooh
- AT 2026aooi
- AT 2026aooj
- AT 2026aook
- AT 2026aool
- AT 2026aoom
- AT 2026aoon
- AT 2026aooo
- AT 2026aoop
- AT 2026aooz
- AT 2026aopa
- AT 2026aopb
- AT 2026aopc
- AT 2026aopd
- AT 2026aope
- AT 2026aopf
- AT 2026aopg
- AT 2026aoph
- AT 2026aopi
- AT 2026aopj
- AT 2026aopk
- AT 2026aopl
- AT 2026aopm
- AT 2026aopn
reported_to: WIS-TNS (Report Nos. 338184-338221)
reproduce:
  files:
  - path: findings/code/rubin-lsstcam-28-alerce-tns-transients/rubin_tns_28_catalog.csv
    label: Catalog of 28 Rubin LSSTCam ALeRCE WIS-TNS transients (coords, photometry, URLs)
  data_inputs: Public Vera C. Rubin Observatory / LSSTCam alert stream via ALeRCE; Legacy Survey DR10;
    WIS-TNS discovery certificates.
viewer_data:
  plot:
    title: '28 Rubin LSSTCam ALeRCE WIS-TNS Transients: Peak AB Mag vs Baseline Arc'
    x_label: Observed Arc (days)
    y_label: Peak Brightness (AB mag, brighter up)
    y_invert: true
    series:
    - label: PSN (n=12)
      mode: markers
      color: '#d7301f'
      points:
      - - 47.95
        - 21.998
      - - 28.95
        - 22.673
      - - 31.94
        - 22.643
      - - 29.94
        - 23.093
      - - 37.96
        - 22.703
      - - 14.03
        - 22.871
      - - 38.93
        - 23.493
      - - 15.97
        - 21.81
      - - 31.94
        - 23.054
      - - 16.01
        - 22.105
      - - 38.98
        - 22.633
      - - 15.97
        - 21.539
    - label: Other (n=16)
      mode: markers
      color: '#0570b0'
      points:
      - - 47.95
        - 22.191
      - - 49.05
        - 22.789
      - - 27.08
        - 22.544
      - - 31.94
        - 22.997
      - - 49.03
        - 22.371
      - - 31.94
        - 22.618
      - - 27.1
        - 22.532
      - - 39.01
        - 22.773
      - - 15.96
        - 22.116
      - - 47.9
        - 22.58
      - - 24.96
        - 23.413
      - - 45.97
        - 23.177
      - - 15.96
        - 21.976
      - - 16.01
        - 22.54
      - - 15.99
        - 22.854
      - - 15.94
        - 21.196
---

## Summary

This consolidated entry combines **28 Rubin Observatory / LSSTCam extragalactic transient candidates** mined from public difference-imaging alerts via ALeRCE and registered on WIS-TNS between **2026-12-19 and 2026-12-20 UTC** (`AT 2026aood`–`AT 2026aopn`, Report Nos. `338184`–`338221`). It complements the companion consolidated Rubin catalogs (`rubin-lsstcam-20-vetted-tns-transients` and `rubin-lsstcam-8-wave78-tns-transients`) with zero designation overlap. The sample comprises **12 `PSN`** and **16 `Other`** candidates with `5`–`43` clean detections (`S/N >= 5`) spanning **`14.03`–`49.05` d** and peaking at **`21.20`–`23.49` AB**.

## Vetting & Known-Object Checks

Every object passed positive difference-flux filtering (`S/N >= 5`, zero negative/dipole/pixel/glint/Solar-System flags), visual host inspection against Legacy Survey DR10 (`15"` FOV), and live pre-submission cone searches against **WIS-TNS** (`15"`), **Gaia DR4** (`3–5"`), **AAVSO VSX** (`15"`), **Milliquas/BZCAT** (`15"`), **IAU CPS SatChecker** (`0.1 deg`), **Swift LSXPS** (`30"`), and **Astrogeo RFC** (`15"`), yielding zero prior counterparts.

## Catalog Table

| Designation | Report | Cat | RA, Dec (J2000 deg) | Filters | Dets | Arc (d) | Peak AB (Flux Ratio) |
| --- | ---: | --- | --- | --- | ---: | ---: | --- |
| [AT 2026aood](https://www.wis-tns.org/object/2026aood) | [338184](https://www.wis-tns.org/object/2026aood/discovery-cert) | PSN | `7.70376, -45.18282` | `g,i,r,z` | 31 | 47.95 | 21.998 (11.19x) |
| [AT 2026aooe](https://www.wis-tns.org/object/2026aooe) | [338185](https://www.wis-tns.org/object/2026aooe/discovery-cert) | PSN | `9.96670, -45.01768` | `g,i,r,z` | 24 | 28.95 | 22.673 (7.26x) |
| [AT 2026aoof](https://www.wis-tns.org/object/2026aoof) | [338186](https://www.wis-tns.org/object/2026aoof/discovery-cert) | PSN | `9.80549, -43.78438` | `g,i,r,z` | 19 | 31.94 | 22.643 (4.12x) |
| [AT 2026aoog](https://www.wis-tns.org/object/2026aoog) | [338187](https://www.wis-tns.org/object/2026aoog/discovery-cert) | Other | `10.07724, -44.54390` | `g,i,r,z` | 43 | 47.95 | 22.191 (3.92x) |
| [AT 2026aooh](https://www.wis-tns.org/object/2026aooh) | [338188](https://www.wis-tns.org/object/2026aooh/discovery-cert) | PSN | `59.61896, -48.82617` | `g,i,r,z` | 10 | 29.94 | 23.093 (4.27x) |
| [AT 2026aooi](https://www.wis-tns.org/object/2026aooi) | [338189](https://www.wis-tns.org/object/2026aooi/discovery-cert) | Other | `60.75763, -48.47718` | `g,i,r,z` | 24 | 49.05 | 22.789 (3.77x) |
| [AT 2026aooj](https://www.wis-tns.org/object/2026aooj) | [338190](https://www.wis-tns.org/object/2026aooj/discovery-cert) | Other | `58.13796, -47.66918` | `g,i,r,z` | 11 | 27.08 | 22.544 (3.10x) |
| [AT 2026aook](https://www.wis-tns.org/object/2026aook) | [338191](https://www.wis-tns.org/object/2026aook/discovery-cert) | Other | `11.22187, -44.37389` | `g,i,r,z` | 31 | 31.94 | 22.997 (2.51x) |
| [AT 2026aool](https://www.wis-tns.org/object/2026aool) | [338192](https://www.wis-tns.org/object/2026aool/discovery-cert) | PSN | `54.60333, -27.68894` | `i,r,z` | 23 | 37.96 | 22.703 (2.11x) |
| [AT 2026aoom](https://www.wis-tns.org/object/2026aoom) | [338193](https://www.wis-tns.org/object/2026aoom/discovery-cert) | PSN | `62.03943, -48.91258` | `i,r,z` | 14 | 14.03 | 22.871 (3.67x) |
| [AT 2026aoon](https://www.wis-tns.org/object/2026aoon) | [338194](https://www.wis-tns.org/object/2026aoon/discovery-cert) | Other | `58.59510, -47.67489` | `g,i,r,z` | 28 | 49.03 | 22.371 (2.04x) |
| [AT 2026aooo](https://www.wis-tns.org/object/2026aooo) | [338195](https://www.wis-tns.org/object/2026aooo/discovery-cert) | Other | `9.66027, -43.24797` | `g,i,r` | 10 | 31.94 | 22.618 (2.17x) |
| [AT 2026aoop](https://www.wis-tns.org/object/2026aoop) | [338196](https://www.wis-tns.org/object/2026aoop/discovery-cert) | PSN | `58.33882, -50.10717` | `g,i,r` | 5 | 38.93 | 23.493 (3.18x) |
| [AT 2026aooz](https://www.wis-tns.org/object/2026aooz) | [338207](https://www.wis-tns.org/object/2026aooz/discovery-cert) | Other | `59.24114, -48.87116` | `i,r` | 9 | 27.10 | 22.532 (2.51x) |
| [AT 2026aopa](https://www.wis-tns.org/object/2026aopa) | [338208](https://www.wis-tns.org/object/2026aopa/discovery-cert) | PSN | `347.34644, -3.80274` | `i,r,z` | 8 | 15.97 | 21.810 (2.48x) |
| [AT 2026aopb](https://www.wis-tns.org/object/2026aopb) | [338209](https://www.wis-tns.org/object/2026aopb/discovery-cert) | PSN | `8.47897, -44.44987` | `g,i,r` | 12 | 31.94 | 23.054 (2.01x) |
| [AT 2026aopc](https://www.wis-tns.org/object/2026aopc) | [338210](https://www.wis-tns.org/object/2026aopc/discovery-cert) | PSN | `337.75682, -7.59579` | `i,r,z` | 6 | 16.01 | 22.105 (1.95x) |
| [AT 2026aopd](https://www.wis-tns.org/object/2026aopd) | [338211](https://www.wis-tns.org/object/2026aopd/discovery-cert) | Other | `59.48897, -48.37125` | `g,i,r` | 10 | 39.01 | 22.773 (2.06x) |
| [AT 2026aope](https://www.wis-tns.org/object/2026aope) | [338212](https://www.wis-tns.org/object/2026aope/discovery-cert) | PSN | `53.83745, -28.43514` | `i,r` | 26 | 38.98 | 22.633 (1.98x) |
| [AT 2026aopf](https://www.wis-tns.org/object/2026aopf) | [338213](https://www.wis-tns.org/object/2026aopf/discovery-cert) | PSN | `346.75482, -6.20774` | `i,r` | 8 | 15.97 | 21.539 (2.44x) |
| [AT 2026aopg](https://www.wis-tns.org/object/2026aopg) | [338214](https://www.wis-tns.org/object/2026aopg/discovery-cert) | Other | `346.45859, -3.63078` | `i,r,z` | 8 | 15.96 | 22.116 (1.62x) |
| [AT 2026aoph](https://www.wis-tns.org/object/2026aoph) | [338215](https://www.wis-tns.org/object/2026aoph/discovery-cert) | Other | `52.09824, -26.84620` | `i,r,z` | 20 | 47.90 | 22.580 (1.61x) |
| [AT 2026aopi](https://www.wis-tns.org/object/2026aopi) | [338216](https://www.wis-tns.org/object/2026aopi/discovery-cert) | Other | `11.51299, -44.37477` | `g,i,r` | 5 | 24.96 | 23.413 (2.88x) |
| [AT 2026aopj](https://www.wis-tns.org/object/2026aopj) | [338217](https://www.wis-tns.org/object/2026aopj/discovery-cert) | Other | `7.91368, -45.52907` | `g,i,r` | 9 | 45.97 | 23.177 (1.47x) |
| [AT 2026aopk](https://www.wis-tns.org/object/2026aopk) | [338218](https://www.wis-tns.org/object/2026aopk/discovery-cert) | Other | `345.88636, -3.92631` | `i,r` | 6 | 15.96 | 21.976 (2.34x) |
| [AT 2026aopl](https://www.wis-tns.org/object/2026aopl) | [338219](https://www.wis-tns.org/object/2026aopl/discovery-cert) | Other | `332.24109, -9.22310` | `i,r,z` | 6 | 16.01 | 22.540 (1.52x) |
| [AT 2026aopm](https://www.wis-tns.org/object/2026aopm) | [338220](https://www.wis-tns.org/object/2026aopm/discovery-cert) | Other | `335.87871, -10.59431` | `i,r,z` | 5 | 15.99 | 22.854 (1.44x) |
| [AT 2026aopn](https://www.wis-tns.org/object/2026aopn) | [338221](https://www.wis-tns.org/object/2026aopn/discovery-cert) | Other | `349.44482, -5.95903` | `i,z` | 6 | 15.94 | 21.196 (2.24x) |

## Caveats & Follow-up

- **Unclassified:** None of the 28 candidates have spectroscopic classifications or host redshifts yet.
- **Host/difference stamps:** Visual host verification used archival Legacy Survey DR10 cutouts rather than Rubin difference-image stamps; follow-up imaging/spectroscopy is required to confirm supernova vs. nuclear/AGN variability.
- **Data access:** Complete metadata and WIS-TNS certificate links are archived in `findings/code/rubin-lsstcam-28-alerce-tns-transients/rubin_tns_28_catalog.csv`.
