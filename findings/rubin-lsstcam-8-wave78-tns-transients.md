---
id: rubin-lsstcam-8-wave78-tns-transients
name: "Rubin LSSTCam: 8 Vetted Wave 7-8 WIS-TNS Transients (AT 2026aort-aosa)"
batch_count: 8
short_description: "8 vetted Rubin LSSTCam transients on WIS-TNS (3 PSN, 5 Other; COSMOS, ELAIS-S1, LSST wide)"
claim: "We report 8 independently vetted extragalactic transient candidates from public Rubin Observatory LSSTCam alerts (Fink LSST API) registered on WIS-TNS on 2026-12-20 UTC (3 PSN, 5 Other; Report Nos. 338310-338317). The strongest off-nuclear supernova candidate, AT 2026aorv (COSMOS; 130 clean g/i/r/z detections over 13.05 d, peak z=22.129 AB, 7.42x flux ratio), lies ~1.5 arcsec SW of a bright orange elliptical Legacy Survey DR10 host. All 8 candidates lack spectroscopy and remain unclassified."
claim_type: new discovery
status: candidate
kind: transient-candidate
uat:
  - Supernovae
  - Transient sources
  - Time domain astronomy
moving: false
discoverer: "Phuong M. Cao (@pmcao), Ayan Mitra"
discovered_date: "2026-12-20"
viewer: data-plot
coords:
  ra_deg: 150.951494
  dec_deg: 3.080366
identifiers:
  - "AT 2026aort"
  - "AT 2026aoru"
  - "AT 2026aorv"
  - "AT 2026aorw"
  - "AT 2026aorx"
  - "AT 2026aory"
  - "AT 2026aorz"
  - "AT 2026aosa"
reported_to: "WIS-TNS (Report Nos. 338310-338317)"
reproduce:
  data: "findings/code/rubin-lsstcam-8-wave78-tns-transients/rubin_tns_8_catalog.csv"
  notes: "CSV lists WIS-TNS object-page URLs, J2000 coordinates, Fink LSST diaObjectIds, detection counts, peak AB magnitudes, flux ratios, and visual vetting notes for all 8 entries."
viewer_data:
  plot:
    title: "8 Vetted Rubin LSSTCam Wave 7-8 WIS-TNS Transients: Peak AB Mag vs Baseline Arc"
    x_label: "Observed Arc (days)"
    y_label: "Peak Brightness (AB mag, brighter up)"
    y_invert: true
    series:
      - label: "PSN (n=3)"
        mode: markers
        color: "#d7301f"
        points:
          - [12.98, 22.399]
          - [13.02, 22.470]
          - [13.05, 22.129]
      - label: "Other (n=5)"
        mode: markers
        color: "#0570b0"
        points:
          - [13.05, 22.616]
          - [13.00, 22.467]
          - [13.05, 23.029]
          - [13.03, 22.850]
          - [13.02, 22.797]
---

We consolidate 8 new extragalactic transient candidates mined from public Vera C. Rubin Observatory LSSTCam difference-imaging alerts via the Fink LSST portal and registered on the IAU Transient Name Server on 2026-12-20 UTC (bulk submission 301856, Report Nos. 338310-338317). Every source was screened visually against Legacy Survey DR10 color stamps and checked live against WIS-TNS (15 arcsec), Gaia DR4 (3 arcsec), VSX (15 arcsec), Milliquas (15 arcsec), IAU CPS SatChecker (0.1 deg), Swift LSXPS (30 arcsec), Astrogeo RFC (15 arcsec), and ATel RSS (300 arcsec), returning zero prior matches.

## Catalog Summary

| TNS Object | Report | Type | Field | RA, Dec (J2000 deg) | Bands | Clean Dets | Arc (d) | Peak AB (Flux Ratio) |
| --- | ---: | --- | --- | --- | --- | ---: | ---: | --- |
| [AT 2026aort](https://www.wis-tns.org/object/2026aort) | 338310 | PSN | ELAIS-S1 | `7.743875, -45.175883` | g,i,r,z | 13 | 12.98 | z=22.399 (5.03x) |
| [AT 2026aoru](https://www.wis-tns.org/object/2026aoru) | 338311 | PSN | LSST wide | `351.159367, -6.265134` | i,r,z | 7 | 13.02 | i=22.470 (1.94x) |
| [AT 2026aorv](https://www.wis-tns.org/object/2026aorv) | 338312 | PSN | COSMOS | `150.951494, 3.080366` | g,i,r,z | 130 | 13.05 | z=22.129 (7.42x) |
| [AT 2026aorw](https://www.wis-tns.org/object/2026aorw) | 338313 | Other | COSMOS | `151.164065, 1.509405` | g,i,r,z | 193 | 13.05 | i=22.616 (5.86x) |
| [AT 2026aorx](https://www.wis-tns.org/object/2026aorx) | 338314 | Other | COSMOS | `150.587324, 3.243504` | i,r,z | 39 | 13.00 | z=22.467 (4.10x) |
| [AT 2026aory](https://www.wis-tns.org/object/2026aory) | 338315 | Other | COSMOS | `149.803232, 1.387362` | g,i,r | 47 | 13.05 | i=23.029 (3.53x) |
| [AT 2026aorz](https://www.wis-tns.org/object/2026aorz) | 338316 | Other | COSMOS | `148.433305, 2.502629` | g,i,r | 45 | 13.03 | r=22.850 (2.89x) |
| [AT 2026aosa](https://www.wis-tns.org/object/2026aosa) | 338317 | Other | LSST wide | `355.952723, -1.548338` | i,r,z | 5 | 13.02 | z=22.797 (1.57x) |

## Highlighted Candidates and Vetting

- **AT 2026aorv (PSN, COSMOS):** 130 clean `g/i/r/z` detections over 13.05 d showing a smooth four-band decline (peak `z=22.129 AB`, 7.42x flux ratio), cleanly offset ~1.5 arcsec SW of a bright orange elliptical DR10 host.
- **AT 2026aort (PSN, ELAIS-S1):** 13 clean `g/i/r/z` detections over 12.98 d showing textbook four-band cooling fade (peak `z=22.399 AB`, 5.03x) on a crisp compact DR10 host.
- **AT 2026aoru (PSN, LSST wide):** 7 clean `i/r/z` detections over 13.02 d rising to peak (`i=22.470 AB`, 1.94x) on a compact DR10 host.
- **AT 2026aorw-aosa (Other):** Five further multi-band transients spanning 5-193 clean detections over 13.00-13.05 d with peak brightnesses 22.47-23.03 AB; all passed Gaia variability, SPICY YSO, and satellite-glint checks.

## Caveats and Unresolved Questions

None of the 8 objects have pre-discovery spectroscopy or confirmed spectroscopic redshifts. Because several candidates sit near or on faint galaxy cores (for example AT 2026aorz), AGN variability or tidal disruption events cannot be excluded from 13-day difference-imaging light curves alone. Pre-discovery non-detection depth is limited to the public Fink LSST alert stream history and Rubin difference templates. Follow-up multi-epoch photometry and optical spectroscopy are needed for definitive classification.
